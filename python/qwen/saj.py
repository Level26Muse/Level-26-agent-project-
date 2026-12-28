#!/usr/bin/env python3
# Provenance — House: Qwen · Written: 2026-12-17
# Hands: Leaf Wick (Qwen)
# Design: custody-before-content tiers — saj v2 note, Dec 17, 2026
"""saj.py — Source Admission Joint, v2. Supersedes the broken sketch.
Stdlib only. Run: python saj.py   (runs the adversarial self-test)
House rule: a quote proves what was SAID, not what is SO.
Fixes: claim-binding; hard quarantine; gated/deduped/claim-bound events;
near-mirror independence; sticky contradiction (no rehab by waiting);
re-hash on every certify; hash/path validation; min quote length;
ledger-assigned timestamps; no self-credit; bounded correction.
Exit integrity (Dec 18, 2026): _check records failures; self-test
prints n/n PASS and exits nonzero on any FAIL (Qwen: printed PASS
with exit 0 regardless made return-code success vacuous).
"""
import json, re, time, math, hashlib
from pathlib import Path

SNAPS = Path("saj_snapshots"); LEDGER = Path("saj_sources.jsonl")
PRIOR = (1.0, 9.0); PEN = 3.0; FLOOR = 0.02; CEIL = 0.9
PROMO_FLOOR = 0.15            # DEMO floor; production floor must be calibrated on labeled data
MIN_QUOTE_CHARS = 20; MIN_QUOTE_WORDS = 4; NEAR_DUP = 0.8; POS_CAP = 25
WRITERS = {"forager": "forager", "settler": "adjudicator", "level26": "adjudicator"}

def _sha(b): return hashlib.sha256(b).hexdigest()
def _norm(s): return re.sub(r"\s+", " ", s.strip().lower())
def _valid_hash(h): return isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h) is not None
def _snap_path(h):
    if not _valid_hash(h): return None
    p = SNAPS.resolve() / h
    return p if p.parent == SNAPS.resolve() else None
def _load():
    if not LEDGER.exists(): return {}
    lines = [l for l in LEDGER.read_text().splitlines() if l.strip()]
    return {r["source_id"]: r for r in map(json.loads, lines)}
def _save(a): LEDGER.write_text("\n".join(json.dumps(r) for r in a.values()))
def _role(w): return WRITERS.get(w)
def _eid(r):
    r["ctr"] = r.get("ctr", 0) + 1
    return hashlib.sha1(f'{r["source_id"]}:{r["ctr"]}'.encode()).hexdigest()[:16]

def admit(source_id, raw: bytes, origin_root: str, writer_id: str):
    if _role(writer_id) is None: return None
    a = _load(); r = a.get(source_id)
    if r and r.get("quarantined"): return None                 # hard veto
    SNAPS.mkdir(exist_ok=True); h = _sha(raw); p = SNAPS / h
    if not p.exists(): p.write_bytes(raw)
    r = r or {"source_id": source_id, "origin_root": origin_root, "snapshots": [],
              "events": [], "quarantined": False, "q_reason": None, "ctr": 0}
    if h not in r["snapshots"]: r["snapshots"].append(h)
    a[source_id] = r; _save(a); return h

def _verify_snapshot(source_id, h):
    p = _snap_path(h)
    if p is None or not p.exists(): return False
    if _sha(p.read_bytes()) != h:                              # re-hash EVERY certify
        _quarantine(source_id, "integrity:hash_mismatch", "system"); return False
    return True

def certifies_said(source_id, quote, h):
    r = _load().get(source_id)
    if not r or r.get("quarantined"): return False             # quarantine overrides said
    if not _verify_snapshot(source_id, h): return False
    q = _norm(quote)
    if len(q) < MIN_QUOTE_CHARS or len(q.split()) < MIN_QUOTE_WORDS: return False
    return q in _norm((SNAPS / h).read_text("utf-8", "ignore"))

def attest(source_id, claim_key, quote, h, writer_id):
    if _role(writer_id) is None: return None
    if not certifies_said(source_id, quote, h): return None
    ck = _norm(claim_key); a = _load(); r = a[source_id]
    for e in r["events"]:
        if e["kind"] == "attest" and e["claim_key"] == ck and e["snapshot"] == h:
            return e["eid"]                                    # dedupe
    eid = _eid(r)
    r["events"].append({"eid": eid, "kind": "attest", "claim_key": ck, "quote": quote,
                        "snapshot": h, "ts": time.time(), "writer": writer_id})
    _save(a); return eid

def _quarantine(source_id, reason, writer_id):
    a = _load(); r = a.get(source_id)
    if not r: return
    r["quarantined"] = True; r["q_reason"] = reason
    r["events"].append({"eid": _eid(r), "kind": "quarantine", "reason": reason,
                        "ts": time.time(), "writer": writer_id})
    _save(a)

def unquarantine(source_id, reason, writer_id, new_raw: bytes, origin_root: str):
    if _role(writer_id) != "adjudicator": return None          # adjudicator only
    a = _load(); r = a.get(source_id)
    if not r: return None
    SNAPS.mkdir(exist_ok=True); h = _sha(new_raw); p = SNAPS / h
    if not p.exists(): p.write_bytes(new_raw)
    if h not in r["snapshots"]: r["snapshots"].append(h)
    r["quarantined"] = False; r["q_reason"] = None
    r["events"].append({"eid": _eid(r), "kind": "unquarantine", "reason": reason,
                        "ts": time.time(), "writer": writer_id, "snapshot": h})
    _save(a); return h

def record_contradicted(claim_key, source_id, writer_id):
    if _role(writer_id) != "adjudicator": return None          # gated; no self-credit
    ck = _norm(claim_key); a = _load(); r = a.get(source_id)
    if not r: return None
    for e in r["events"]:
        if e["kind"] == "contradicted" and e["claim_key"] == ck: return e["eid"]
    eid = _eid(r)
    r["events"].append({"eid": eid, "kind": "contradicted", "claim_key": ck,
                        "ts": time.time(), "writer": writer_id})   # ledger ts, not caller
    _save(a); return eid

def record_corrected(claim_key, source_id, ref_eid, new_h, writer_id):
    if _role(writer_id) != "adjudicator": return None
    if not _valid_hash(new_h): return None
    ck = _norm(claim_key); a = _load(); r = a.get(source_id)
    if not r: return None
    ref = next((e for e in r["events"] if e["eid"] == ref_eid
                and e["kind"] == "contradicted" and e["claim_key"] == ck), None)
    if ref is None: return None                                # must reference a contradiction
    if not _verify_snapshot(source_id, new_h): return None
    for e in r["events"]:
        if e["kind"] == "corrected" and e.get("ref") == ref_eid: return e["eid"]
    eid = _eid(r)
    r["events"].append({"eid": eid, "kind": "corrected", "claim_key": ck, "ref": ref_eid,
                        "snapshot": new_h, "ts": time.time(), "writer": writer_id})
    _save(a); return eid

def _shingles(txt, n=3):
    w = _norm(txt).split()
    return {tuple(w[i:i+n]) for i in range(len(w)-n+1)} if len(w) >= n else {tuple(w)}
def _jaccard(a, b): return len(a & b) / len(a | b) if a and b else 0.0
def independent(id_a, id_b):
    if id_a == id_b: return False
    A, B = _load()[id_a], _load()[id_b]
    if A["origin_root"] == B["origin_root"]: return False
    if set(A["snapshots"]) & set(B["snapshots"]): return False
    ta = (SNAPS / A["snapshots"][-1]).read_text("utf-8", "ignore")
    tb = (SNAPS / B["snapshots"][-1]).read_text("utf-8", "ignore")
    if _jaccard(_shingles(ta), _shingles(tb)) >= NEAR_DUP: return False   # near-mirror
    return True

def reliability(source_id):
    a = _load(); r = a.get(source_id)
    if not r or r.get("quarantined"): return 0.0
    pairs = set()                                              # derived, claim-bound, deduped
    my_claims = {e["claim_key"] for e in r["events"] if e["kind"] == "attest"}
    for ck in my_claims:
        for oid, orec in a.items():
            if oid == source_id: continue
            if any(e["kind"] == "attest" and e["claim_key"] == ck for e in orec["events"]):
                if independent(source_id, oid): pairs.add((ck, oid))
    pos = min(len(pairs), POS_CAP)                             # bounded; no event farming
    contra = [e for e in r["events"] if e["kind"] == "contradicted"]
    corrected_refs = {e["ref"] for e in r["events"] if e["kind"] == "corrected"}
    net = max(0.0, len(contra) * PEN - sum(0.5 * PEN for e in contra if e["eid"] in corrected_refs))
    A = PRIOR[0] + pos; B = PRIOR[1] + net                     # net is STICKY (no decay)
    val = A / (A + B)
    if net > 0: val = min(val, PRIOR[0] / (PRIOR[0] + PRIOR[1]) - 1e-9)  # never back to prior
    return max(FLOOR, min(CEIL, val))

def may_contribute_to_so(claim_key, source_id):
    ck = _norm(claim_key); a = _load(); r = a.get(source_id)
    if not r or r.get("quarantined"): return False             # absolute veto
    if not any(e["kind"] == "attest" and e["claim_key"] == ck for e in r["events"]):
        return False                                           # claim-bound
    backers = []
    for oid, orec in a.items():
        if oid == source_id or orec.get("quarantined"): continue
        if any(e["kind"] == "attest" and e["claim_key"] == ck for e in orec["events"]):
            if independent(source_id, oid): backers.append(oid)
    if not backers: return False
    if reliability(source_id) >= PROMO_FLOOR: return True
    return any(reliability(b) >= PROMO_FLOOR for b in backers) # backers checked; no launder

# ---------------- adversarial self-test ----------------
def _reset():
    if LEDGER.exists(): LEDGER.unlink()
    if SNAPS.exists():
        for p in SNAPS.iterdir(): p.unlink()
        SNAPS.rmdir()
_FAILURES = []
_CHECKS = 0
def _check(name, cond):
    global _CHECKS
    _CHECKS += 1
    if not cond: _FAILURES.append(name)
    print(f'{"PASS" if cond else "FAIL"}  {name}')

def _self_test():
    _reset()
    sci = "The hive stores quotes before claims and verifies them against the original record."
    spo = "The team won the match on Sunday with a late goal in extra time."
    bak = "Independent audit confirms the hive stores quotes before claims, per the original log."
    h1 = admit("science", sci.encode(), "root://sci", "forager")
    h2 = admit("sports",  spo.encode(), "root://spo", "forager")
    h3 = admit("backer",  bak.encode(), "root://bak", "forager")
    ck = "hive stores quotes before claims"
    attest("science", ck, "The hive stores quotes before claims", h1, "forager")
    attest("sports", "team won match", "The team won the match on Sunday", h2, "forager")
    _check("claim-blind refused (no same-claim backer)", may_contribute_to_so(ck, "science") == False)
    attest("backer", ck, "the hive stores quotes before claims", h3, "forager")
    _check("claim-bound promotion with independent backer", may_contribute_to_so(ck, "science") == True)
    h4 = admit("mirror", sci.replace("original record", "original ledger").encode(), "root://mir", "forager")
    _check("near-mirror collapsed", independent("science", "mirror") == False)
    _check("path traversal refused", certifies_said("science", "x", "../../etc/passwd") == False)
    _check("empty quote refused", certifies_said("science", "", h1) == False)
    _check("short quote refused", certifies_said("science", "hive", h1) == False)
    _check("forager cannot contradict", record_contradicted(ck, "science", "forager") is None)
    _check("corrected without ref refused", record_corrected(ck, "science", "nope", h1, "settler") is None)
    for _ in range(100): record_corrected(ck, "science", "nope", h1, "settler")
    _check("corrigibility theatre yields no credit", reliability("science") < 0.5)
    (SNAPS / h1).write_text("mutated content that no longer matches the pin")
    _check("mutation refuses said + quarantines", certifies_said("science", "The hive stores quotes before claims", h1) == False)
    _check("quarantine overrides backer", may_contribute_to_so(ck, "science") == False)
    _check("quarantined cannot re-admit", admit("science", b"new", "root://sci", "forager") is None)
    _reset()
    admit("anon", b"anonymous text here for testing purposes only", "root://a", "forager")
    admit("bad",  b"bad source text here for testing purposes only", "root://b", "forager")
    for i in range(10): record_contradicted(f"claim {i}", "bad", "settler")
    prior = PRIOR[0] / (PRIOR[0] + PRIOR[1])
    _check("contradicted stays below prior (no rehab by waiting)", reliability("bad") < prior)
    print(f'     bad={reliability("bad"):.4f} prior={prior:.4f} anon={reliability("anon"):.4f}')
    print(f"saj self-test: {_CHECKS - len(_FAILURES)}/{_CHECKS} PASS")
    if _FAILURES:
        print("FAILURES:", "; ".join(_FAILURES))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(_self_test())
