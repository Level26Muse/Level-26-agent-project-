#!/usr/bin/env python3
"""Provenance gate: Castle joints on a live packet road.

Dec 21, 2026 joint. The house packet checker (House Wire / board
packets, installed Dec 20, 2026) moves into the public Castle as a
named joint, with the Dec 21 one-ladder ruling applied to it:

- ONE verdict ladder everywhere. This gate never mints "proven".
  Two independent corroborating roots earn working-but-certified,
  the same ceiling grade_ledger, Dot, and no_hard_drive apply to
  caller-requested proven. A packet claiming proven therefore
  BLOCKS, however many roots it carries: support is not territory.
- The guard (grade_ledger.support_assessment) grades every source
  quote against its split claim; only corroborating kinds witness.
  Guard is lexical triage, not truth: a packet whose quotes are all
  guard-flagged caps at working-but-certified and demands a keeper
  eyeball; it is never auto-refused and never auto-proved.
- Witnesses enter the Nursery quarantined. Copies sharing a lineage
  root are one witness (echo never corroborates); promotion needs
  >=2 independent roots and no unresolved contradiction.
- An open contradiction earns disputed and blocks. No sources earns
  refused and blocks. Claiming above the earned drawer blocks.
- Packet shape is validated strictly: duplicate claim ids, empty
  claims/quotes/roots, unknown drawers, non-bool independent flags,
  and malformed contradictions block with named reasons instead of
  crashing or silently passing.

Boundaries, named plainly: lineage roots and independence are
declared by the packet author, not proven by this gate; a liar can
declare two roots for one source. The guard is lexical with closed
lists. Support/ranking are refused as truth. The gate gates; the
keeper decides. Withdrawal: any packet earning proven, echo earning
two roots, an open contradiction clearing, or malformed shape
passing withdraws this joint.

Usage:
  provenance_gate.py PACKET.json [--receipt OUT.md]
  provenance_gate.py --correction-scan REPORT.md --terms a,b
Exit 0 = packet may post / correction present; 1 = BLOCKED.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_ledger import support_assessment, CORROBORATING  # noqa: E402
from nursery import Nursery  # noqa: E402

# One ladder: proven (4) is claimable in a packet only to be refused
# by the ceiling below; nothing this gate earns reaches it.
DRAWER_RANK = {"refused": 0, "disputed": 1, "rumour": 1,
               "developing": 2, "working-but-certified": 2,
               "reported": 3, "proven": 4}
EARNED_CEILING = "working-but-certified"


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _validate_claim(claim, seen_ids):
    """Return (errors, normalized claim or None)."""
    errors = []
    if not isinstance(claim, dict):
        return ["claim is not an object"], None
    cid = claim.get("id")
    if not _is_text(cid):
        errors.append("claim id missing or empty")
        cid = "<unnamed>"
    elif cid in seen_ids:
        errors.append(f"duplicate claim id {cid!r}")
    seen_ids.add(cid)
    if not _is_text(claim.get("claim")):
        errors.append(f"{cid}: claim text missing or empty")
    drawer = claim.get("drawer", "reported")
    if drawer not in DRAWER_RANK:
        errors.append(f"{cid}: unknown drawer {drawer!r}")
    sources = claim.get("sources", [])
    if not isinstance(sources, list):
        errors.append(f"{cid}: sources is not a list")
        sources = []
    for i, src in enumerate(sources):
        if not isinstance(src, dict):
            errors.append(f"{cid}: source {i} is not an object")
            continue
        if not _is_text(src.get("root")):
            errors.append(f"{cid}: source {i} root missing or empty")
        if not _is_text(src.get("quote")):
            errors.append(f"{cid}: source {i} quote missing or empty")
        if "independent" in src and not isinstance(src["independent"], bool):
            errors.append(f"{cid}: source {i} independent is not a bool")
    contradictions = claim.get("contradictions", [])
    if not isinstance(contradictions, list):
        errors.append(f"{cid}: contradictions is not a list")
        contradictions = []
    for i, con in enumerate(contradictions):
        if not isinstance(con, dict):
            errors.append(f"{cid}: contradiction {i} is not an object")
            continue
        for field in ("id", "reason", "source"):
            if not _is_text(con.get(field)):
                errors.append(
                    f"{cid}: contradiction {i} {field} missing or empty")
        if "resolved" in con and not isinstance(con["resolved"], bool):
            errors.append(f"{cid}: contradiction {i} resolved is not a bool")
    if errors:
        return errors, None
    return [], {"id": cid, "claim": claim["claim"], "drawer": drawer,
                "sources": sources, "contradictions": contradictions}


def check_claim(nursery, claim):
    cid, text = claim["id"], claim["claim"]
    witnesses, guard_rows = [], []
    for src in claim["sources"]:
        score, kind = support_assessment(text, src["quote"])
        guard_rows.append({"root": src["root"], "score": score,
                           "kind": kind})
        if kind in CORROBORATING:
            witnesses.append(src)
    # Nursery: one observation per witness root; echo is one witness.
    seen_roots = set()
    for i, src in enumerate(witnesses):
        if src["root"] in seen_roots:
            continue
        seen_roots.add(src["root"])
        nursery.observe(f"{cid}-obs{i}", cid, src["quote"], src["root"],
                        independent=bool(src.get("independent", True)))
    open_contra = [c for c in claim["contradictions"]
                   if not c.get("resolved")]
    if witnesses:
        for con in open_contra:
            nursery.contradict(cid, con["id"], con["reason"],
                               source_id=con["source"])
    roots, status, reasons = [], "quarantine", []
    if witnesses:
        promo = nursery.promote(cid)
        roots, reasons = promo["roots"], list(promo["reasons"])
        status = nursery.status(cid)
    if not claim["sources"]:
        earned = "refused"
        reasons = ["no sources declared: nothing to check"]
    elif not witnesses:
        earned = EARNED_CEILING
        reasons = ["guard flagged every quote non-corroborating "
                   "(lexical boundary): drawer capped, keeper must "
                   "eyeball quote vs claim"]
    elif open_contra:
        earned = "disputed"
        reasons = reasons + ["open contradiction: disputed until "
                             "resolved on the record"]
    else:
        # One ladder: >=2 roots + Nursery working still caps here.
        earned = EARNED_CEILING
        if status == "working" and len(roots) >= 2:
            reasons = reasons + [
                "two independent roots, Nursery working: capped at "
                "working-but-certified, proven is not mintable here"]
        if len(witnesses) < len(claim["sources"]):
            reasons = reasons + ["some quotes guard-flagged: capped "
                                 "until eyeballed"]
    claimed = claim["drawer"]
    blocked = (DRAWER_RANK[claimed] > DRAWER_RANK[earned]
               or earned in ("refused", "disputed"))
    return {"id": cid, "claim": text, "claimed_drawer": claimed,
            "earned_drawer": earned, "roots": roots,
            "nursery_status": status, "guard": guard_rows,
            "open_contradictions": [c["id"] for c in open_contra],
            "reasons": reasons, "blocked": blocked}


def check_packet(packet):
    """Grade a packet dict; return a receipt dict with SHA-256 pin."""
    if not isinstance(packet, dict):
        packet = {"packet": "unnamed", "claims": None}
    claims = packet.get("claims")
    shape_errors = []
    if not isinstance(claims, list) or not claims:
        shape_errors.append("packet claims missing, not a list, or empty")
        claims = []
    nursery = Nursery()
    seen_ids, rows = set(), []
    for claim in claims:
        errors, normalized = _validate_claim(claim, seen_ids)
        if errors:
            shape_errors.extend(errors)
            continue
        rows.append(check_claim(nursery, normalized))
    blocked = bool(shape_errors) or any(r["blocked"] for r in rows)
    receipt = {"packet": packet.get("packet", "unnamed"),
               "verdict": "BLOCKED" if blocked else "CLEAR TO POST",
               "shape_errors": shape_errors, "claims": rows}
    canon = json.dumps(receipt, sort_keys=True, ensure_ascii=False)
    receipt["receipt_sha256"] = hashlib.sha256(canon.encode()).hexdigest()
    return receipt


def render(receipt):
    lines = [f"# Packet check — {receipt['packet']}",
             f"Verdict: **{receipt['verdict']}**",
             f"Receipt SHA-256: `{receipt['receipt_sha256']}`", ""]
    for err in receipt.get("shape_errors", []):
        lines.append(f"- shape: {err}")
    if receipt.get("shape_errors"):
        lines.append("")
    for row in receipt["claims"]:
        lines += [f"## {row['id']} — claimed {row['claimed_drawer']}, "
                  f"earned {row['earned_drawer']}"
                  f"{' — BLOCKED' if row['blocked'] else ''}",
                  f"Claim: {row['claim']}",
                  f"Roots: {', '.join(row['roots']) or 'none'}; "
                  f"Nursery: {row['nursery_status']}"]
        lines += [f"- guard {g['root']}: {g['kind']} {g['score']}"
                  for g in row["guard"]]
        lines += [f"- {why}" for why in row["reasons"]]
        lines.append("")
    return "\n".join(lines)


def correction_scan(report_path, terms):
    """(missing terms, correction named?) for a correction-debt scan."""
    text = Path(report_path).read_text(encoding="utf-8", errors="replace")
    low = text.lower()
    missing = [t for t in terms if t.lower() not in low]
    return missing, "correction" in low


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("packet", nargs="?")
    ap.add_argument("--receipt")
    ap.add_argument("--correction-scan")
    ap.add_argument("--terms", default="")
    args = ap.parse_args(argv)
    if args.correction_scan:
        terms = [t for t in args.terms.split(",") if t]
        missing, has_corr = correction_scan(args.correction_scan, terms)
        if missing or not has_corr:
            print(f"BLOCKED: {args.correction_scan} carries no correction "
                  f"line for: {', '.join(missing) or '(terms present, no correction named)'}"
                  " — correction still owed.")
            return 1
        print(f"CLEAR: correction line present for {', '.join(terms)}.")
        return 0
    if not args.packet:
        ap.error("packet path required (or --correction-scan)")
    packet = json.loads(Path(args.packet).read_text(encoding="utf-8"))
    receipt = check_packet(packet)
    out = render(receipt)
    print(out)
    if args.receipt:
        Path(args.receipt).write_text(out, encoding="utf-8")
    return 1 if receipt["verdict"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
