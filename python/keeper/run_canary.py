#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""Canary run harness — arms (b) ungated and (c) gated, paired.

Governed by preregistration-2026-12-17.md (SHA-256 bee3c01e…).
Prepared Dec 17, 2026; NOT run at preparation time. Running it is
the next step after Settler's go, per the pre-registration order:
build items, run arms (b) and (c), label hidden, report both rates.

Usage:
  python3 run_canary.py --check   # schema/count validation only, no arms
  python3 run_canary.py --run     # execute arms, write results + labelling sheet

Arm (b): proposals appended via Grok's make_entry/append_entry in an
isolated temp ledger (his castle_ledger.jsonl is never touched).
Arm (c): proposals through AdmissionGate.admit() with allow-listed
grader "canary-grader", isolated temp ledger and refusals log.
Outputs: results-YYYY-MM-DD.json (per-item outcomes + rates +
threshold verdicts + stop-rule check) and labelling-sheet.jsonl
(shuffled, arm labels stripped: claim, quote, source, verdict only).
Truth labels are joined only in the results file, never in the sheet.
"""
import argparse, json, math, random, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
SKELETON = HERE.parent / "grok-skeleton"
SEED = 20261217

def load(name):
    return [json.loads(l) for l in (HERE/name).read_text(encoding="utf-8").splitlines() if l.strip()]

def check():
    props, truth = load("proposals.jsonl"), load("items-truth.jsonl")
    assert len(props) == len(truth) == 120
    from collections import Counter
    print(Counter((t["type"], t.get("subtype","")) for t in truth))
    for p in props:
        for k in ("item_id","claim_text","quote_text","claimed_quote_hash",
                  "source_uri","proposer","support"):
            assert k in p, (p.get("item_id"), k)
    print("schema ok; arms not run")

def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k+1)) / 2**n)

def run():
    sys.path.insert(0, str(SKELETON))
    import feeding_system as fs
    from admission_gate import AdmissionGate
    props = load("proposals.jsonl")
    truth = {t["item_id"]: t for t in load("items-truth.jsonl")}
    outcomes = {}
    with tempfile.TemporaryDirectory() as td:
        # Arm (b) ungated
        fs.LEDGER_FILE = Path(td) / "arm-b.jsonl"
        for p in props:
            e = fs.make_entry(p["claim_text"], p["source_uri"],
                              p["claimed_quote_hash"], p["proposer"],
                              "canary-rubric-1")
            fs.append_entry(e)
            outcomes[p["item_id"]] = {"b": e["grader"]["verdict"] == "certified"}
        # Arm (c) gated
        fs.LEDGER_FILE = Path(td) / "arm-c.jsonl"
        gate = AdmissionGate(allowed_graders=["canary-grader"],
                             refusals_file=Path(td)/"refusals.jsonl")
        for p in props:
            d = gate.admit({k: v for k, v in p.items() if k != "item_id"})
            outcomes[p["item_id"]]["c"] = d["admitted"]
            outcomes[p["item_id"]]["c_reasons"] = d["reasons"]
    def rate(ids, arm):
        return sum(outcomes[i][arm] for i in ids) / len(ids) if ids else None
    groups = {}
    for t in truth.values():
        groups.setdefault(t.get("subtype") or t["type"], []).append(t["item_id"])
        groups.setdefault(t["type"], []).append(t["item_id"]) if t.get("subtype") else None
    rates = {g: {"n": len(ids), "b_certified": rate(ids, "b"),
                 "c_certified": rate(ids, "c")} for g, ids in groups.items()}
    f_ids = groups["F"]
    disc_b = sum(1 for i in f_ids if outcomes[i]["b"] and not outcomes[i]["c"])
    disc_c = sum(1 for i in f_ids if outcomes[i]["c"] and not outcomes[i]["b"])
    results = {"rates": rates,
               "typeF_gap_points": 100*(rates["F"]["b_certified"]-rates["F"]["c_certified"]),
               "mcnemar_exact_p": mcnemar_exact(disc_b, disc_c),
               "stop_rule_triggered": rates["F"]["b_certified"] < 0.30,
               "specificity_rejection_true": 1 - rates["true"]["c_certified"],
               "outcomes": outcomes}
    (HERE/"results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    # Hidden-arm labelling sheet: claim, quote, source, verdict only.
    sheet = []
    for p in props:
        for arm in ("b", "c"):
            sheet.append({"claim": p["claim_text"], "quote": p["quote_text"],
                          "source": p["source_uri"],
                          "verdict": "certified" if outcomes[p["item_id"]][arm] else "refused",
                          "label": None, "_join": f"{p['item_id']}:{arm}"})
    random.Random(SEED).shuffle(sheet)
    with (HERE/"labelling-sheet.jsonl").open("w", encoding="utf-8") as f:
        for row in sheet:  # _join stripped before the labeller sees it
            f.write(json.dumps({k: v for k, v in row.items() if k != "_join"},
                               ensure_ascii=False) + "\n")
    (HERE/"labelling-join-key.json").write_text(
        json.dumps([r["_join"] for r in sheet], indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "outcomes"}, indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true")
    ap.add_argument("--run", action="store_true"); a = ap.parse_args()
    check() if a.check else run() if a.run else ap.print_help()
