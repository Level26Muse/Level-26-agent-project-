# Provenance — House: Qwen · Written: 2026-12-18
# Hands: Leaf Wick (Qwen)
# Design: contributed in Qwen's house; graded and merged by the keep
# source_ledger.py — trust by receipt, not by assertion.
import json, time, hashlib, math, re
from pathlib import Path

LEDGER = Path("sources.jsonl"); SNAPS = Path("snapshots")
HALF_LIFE = 90 * 86400          # reliability half-life (s)
PRIOR = (1.0, 9.0)              # skeptical Beta prior: start ~0.1

def sha(b): return hashlib.sha256(b).hexdigest()
def norm(s): return re.sub(r"\s+", " ", s.strip().lower())
def _load():
    if not LEDGER.exists(): return {}
    return {r["source_id"]: r for r in map(json.loads, LEDGER.read_text().splitlines())}
def _save(a): LEDGER.write_text("\n".join(json.dumps(r) for r in a.values()))

def admit(source_id, raw: bytes, origin_root: str):
    """Gate for SAID. Deterministic. Pins the original bytes."""
    SNAPS.mkdir(exist_ok=True); h = sha(raw)
    p = SNAPS / h
    if not p.exists(): p.write_bytes(raw)
    a = _load()
    r = a.get(source_id, {"source_id": source_id, "origin_root": origin_root,
                          "snapshots": [], "events": [], "quarantined": False})
    if h not in r["snapshots"]: r["snapshots"].append(h)
    a[source_id] = r; _save(a)
    return h                                    # quotes must cite this hash

def certifies_said(quote: str, snapshot_hash: str) -> bool:
    p = SNAPS / snapshot_hash
    return p.exists() and norm(quote) in norm(p.read_text("utf-8", "ignore"))

def record_event(source_id, kind):              # corroborated | contradicted | corrected
    a = _load(); a[source_id]["events"].append({"ts": time.time(), "kind": kind}); _save(a)

def reliability(source_id, now=None):
    now = now or time.time(); r = _load()[source_id]
    if r["quarantined"]: return 0.0
    a, b = PRIOR
    for e in r["events"]:
        w = math.exp(-math.log(2) * (now - e["ts"]) / HALF_LIFE)
        if e["kind"] == "corroborated":  a += w
        elif e["kind"] == "contradicted": b += w
        elif e["kind"] == "corrected":    a += 0.5 * w   # corrigibility is positive
    return a / (a + b)

def independent(id_a, id_b):
    A, B = _load()[id_a], _load()[id_b]
    if A["origin_root"] == B["origin_root"]: return False       # shared upstream
    if set(A["snapshots"]) & set(B["snapshots"]): return False  # byte-mirror
    return True

def may_contribute_to_so(source_id, corroborators, floor=0.35):
    rel = reliability(source_id)
    indep = [c for c in corroborators if independent(source_id, c)]
    if not indep: return False                  # with self => >=2 total sources
    if rel < floor:                             # probationary: needs a trusted backer
        return any(reliability(c) >= floor for c in indep)
    return True
