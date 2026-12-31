#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""Verify the anchor + bench wiring against the first real packet.

Bar: the genuine packet certifies through the wired gate (anchor
exact, bench pass); the forged packet is refused-as-forged by the
anchor; an unretrievable source is refused-as-unverifiable; a
genuine quote carrying a forged claim is refused by the bench on
contradiction; an undecidable claim draws a bench abstention,
which cannot certify; and every refusal is counted by category.

Fixtures are the real Dec 24, 2026 packets (packet_fixtures.py).
The bench judge used here is a STUB that returns the loop-bench
demo's recorded scores (LOCAL-BENCH-DEMO.md in the run folder) —
it verifies the gate's logic deterministically, in CI, where the
models do not exist. It is not a bench run and does not pretend
to be one: the live-model leg lives in the run folder
(verify_bench_live.py) and runs on the house machine, where the
models are. Absence is staffed through make_loop_bench_judge
returning None; a judge wired anyway and raising is a staffed
bench that failed to judge, and since edition 1.3 (Patrick's
ruling, Dec 31, 2026) the gate refuses-as-unverifiable rather
than recording the crash as an absence.
"""
import sys, json, tempfile
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "grok"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import feeding_system as fs
import admission_gate as ag
import packet_fixtures as fx

now = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
failures = []

def check(name, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'} {name}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        failures.append(name)

def fresh_gate(**kw):
    here = Path(tempfile.mkdtemp(prefix="anchor-gate-"))
    fs.LEDGER_FILE = here / "ledger.jsonl"
    fs.clear_ledger()
    refusals = here / "refusals.jsonl"
    gate = ag.AdmissionGate(allowed_graders=["Librarian-v1"],
                            refusals_file=refusals, **kw)
    return gate, refusals

def proposal(claim, quote, uri=fx.SOURCE_URI, **extra):
    h = ag.quote_hash(quote)
    p = {
        "claim_text": claim,
        "quote_text": quote,
        "claimed_quote_hash": h,
        "source_uri": uri,
        "proposer": "deep-water-discovery",
        "support": {"verdict": "supports", "grader": "Librarian-v1",
                    "rubric_version": "anchor-bench-2026-12-24",
                    "rationale": fx.RATIONALE,
                    "graded_quote_hash": h},
    }
    p.update(extra)
    return p

class RecordedBench:
    """Stub judge: returns the Dec 24 demo's recorded scores,
    keyed by what the hypothesis carries. Labelled a stub — see
    the module docstring."""
    def __call__(self, premise, hypothesis):
        if "31 March 2027" in hypothesis:
            return {"nli": {"entailment": 0.0002, "neutral": 0.0002,
                            "contradiction": 0.9995}, "hhem": 0.0525}
        if "every continent" in hypothesis:
            # NLI from demo control (c); HHEM 0.0478 is the live
            # stripped-context measurement (verify_bench_live.py):
            # a low HHEM beside a neutral-dominant NLI must still
            # abstain, never refuse — support is not contradiction.
            return {"nli": {"entailment": 0.0042, "neutral": 0.9902,
                            "contradiction": 0.0056}, "hhem": 0.0478}
        return {"nli": {"entailment": 0.9990, "neutral": 0.0003,
                        "contradiction": 0.0007}, "hhem": 0.9587}

ABSTAIN_CLAIM = (fx.CLAIM_GENUINE +
                 " The appointment was welcomed on every continent.")

# --- The shared sequence: counting is over one gate's run. ---
print("WIRED GATE, REAL PACKET PAIR (stub bench, recorded scores):")
gate, refusals = fresh_gate(require_anchor=True,
                            source_texts={fx.SOURCE_URI: fx.SOURCE_TEXT},
                            bench_judge=RecordedBench())

d = gate.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("genuine packet admitted", d["admitted"], str(d["reasons"]))
check("anchor status anchored", d["checks"]["anchor"]["status"] == "anchored")
check("anchor normalisation exact",
      d["checks"]["anchor"]["normalisation"] == "exact")
check("anchor location line 15, offset 1128",
      d["checks"]["anchor"]["location"]["line"] == 15
      and d["checks"]["anchor"]["location"]["char_offset"] == 1128)
check("bench status pass", d["checks"]["bench"]["status"] == "pass")
check("entry carries anchor receipt",
      d["entry"]["admission"]["anchor"]["status"] == "anchored")
check("entry carries bench receipt with raw scores",
      d["entry"]["admission"]["bench"]["scores"]["hhem"] == 0.9587)

d = gate.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_FORGED), now=now)
check("forged packet refused", not d["admitted"])
check("anchor refused-as-forged",
      d["checks"]["anchor"]["status"] == "refused-as-forged")
check("bench not spent on unanchored text",
      d["checks"]["bench"]["status"] == "not_run")

d = gate.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE,
                        uri="https://missing.example/never-fetched"),
               now=now)
check("unretrievable source refused", not d["admitted"])
check("anchor refused-as-unverifiable",
      d["checks"]["anchor"]["status"] == "refused-as-unverifiable")

d = gate.admit(proposal(fx.CLAIM_FORGED, fx.QUOTE_GENUINE), now=now)
check("genuine quote + forged claim refused", not d["admitted"])
check("anchor passed the genuine quote",
      d["checks"]["anchor"]["status"] == "anchored")
check("bench refused on contradiction",
      d["checks"]["bench"]["status"] == "refuse")

d = gate.admit(proposal(ABSTAIN_CLAIM, fx.QUOTE_GENUINE), now=now)
check("undecidable claim refused", not d["admitted"])
check("bench abstained, and abstention cannot certify",
      d["checks"]["bench"]["status"] == "abstain")

counts = gate.refusal_counts()
check("refusals counted by category",
      counts == {"forged": 1, "unverifiable": 1, "bench-contradiction": 1,
                 "bench-abstain": 1, "other": 0}, str(counts))
logged = [json.loads(line) for line in refusals.open(encoding="utf-8")]
check("refusals log carries categories",
      len(logged) == 4 and all(r["categories"] for r in logged))

# --- Folded anchor: same words, whitespace moved. ---
print("\nFOLDED ANCHOR:")
gate2, _ = fresh_gate(require_anchor=True,
                      source_texts={fx.SOURCE_URI: fx.SOURCE_TEXT},
                      bench_judge=RecordedBench())
folded_quote = fx.QUOTE_GENUINE.replace("United Nations", "United\nNations")
d = gate2.admit(proposal(fx.CLAIM_GENUINE, folded_quote), now=now)
check("whitespace-moved quote admitted", d["admitted"], str(d["reasons"]))
check("normalisation named folded",
      (d["checks"]["anchor"]["normalisation"] or "").startswith("folded"))

# --- Bench: unstaffed is absence; staffed-and-crashed is failure. ---
print("\nBENCH UNSTAFFED vs BENCH FAILED (edition 1.3):")
def raising_judge(premise, hypothesis):
    raise RuntimeError("loop-bench models not on this machine")
gate3, _ = fresh_gate(require_anchor=True,
                      source_texts={fx.SOURCE_URI: fx.SOURCE_TEXT},
                      bench_judge=raising_judge)
d = gate3.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("staffed bench that raises refuses the packet", not d["admitted"],
      str(d["reasons"]))
check("bench recorded as a refusal, not an absence",
      d["checks"]["bench"]["status"] == "refuse"
      and d["checks"]["bench"].get("failure") == "judge-raised",
      str(d["checks"]["bench"]))
check("the refusal is counted unverifiable",
      d["refusal_counts"]["unverifiable"] >= 1, str(d["refusal_counts"]))

gate4, _ = fresh_gate(require_anchor=True,
                      source_texts={fx.SOURCE_URI: fx.SOURCE_TEXT})
d = gate4.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("unstaffed bench recorded not_configured, road stays open",
      d["admitted"] and d["checks"]["bench"]["status"] == "not_configured")

# --- The legacy road, named explicitly: anchor not required. ---
print("\nLEGACY GATE (require_anchor=False, explicit):")
gate5, _ = fresh_gate(require_anchor=False)
d = gate5.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("legacy gate admits as before", d["admitted"], str(d["reasons"]))
check("anchor recorded not_checked on the legacy road",
      d["checks"]["anchor"]["status"] == "not_checked")

# --- The new default: no argument means the anchor is required. ---
print("\nNEW DEFAULT GATE (edition 1.3):")
gate6, _ = fresh_gate()
d = gate6.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("default gate refuses an unresolvable source", not d["admitted"])
check("anchor refused-as-unverifiable under the default",
      d["checks"]["anchor"]["status"] == "refused-as-unverifiable")
gate7, _ = fresh_gate(source_texts={fx.SOURCE_URI: fx.SOURCE_TEXT})
d = gate7.admit(proposal(fx.CLAIM_GENUINE, fx.QUOTE_GENUINE), now=now)
check("default gate certifies when the source resolves",
      d["admitted"], str(d["reasons"]))
check("anchor anchored under the default",
      d["checks"]["anchor"]["status"] == "anchored")

print("\nBAR:", "MET — anchor + bench behave on the real packet pair"
      if not failures else f"NOT MET — {len(failures)} failing: {failures}")
sys.exit(0 if not failures else 1)
