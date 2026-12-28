# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Breaks-first pins for joint 2 where its halves meet: a claim the
Nursery and the grade ledger disagree about is not served (Dec 24,
2026).

Tests only, written before any build, from the design checker's
ruling: "Nursery/ledger disagreement fails closed: nursery retired
while ledger reads supported (and the reverse) stops service either
way." DotRanker is the only place in the house that holds both a
Nursery and a ledger, so its rank() is what "service" means here. See
docs/claude-joint2-breaks-2026-12-24.md for what that leaves out.

Exit codes: 0 the feature is here and holds; 1 every case found it
absent (today); 2 anything else, a failure on the merits included.

WITHDRAW if: rank() serves a claim that either side has ended, stops
serving one that neither has, or forgets a retraction on restart.
"""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dot_ranking import DotRanker, Finding
from grade_ledger import GradeLedgerWriter
from nursery import Nursery

PASS = 0
CASES = []
WHY = "the instrument was miscalibrated"


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def given(name, condition):
    if not condition:
        raise RuntimeError(f"set-up no longer stands: {name}")


def case(fn):
    CASES.append(fn)
    return fn


def finding(fid, claim, text, quote, family, source):
    return Finding(fid, f"bee-{fid}", claim, text, quote,
                   f"plant://{fid}", f"hash-{fid}", family, source,
                   parents=(), relation="supports",
                   verdict="working-but-certified", observed_at=1.0,
                   vector=(), cues=(claim,))


def choke(folder):
    """sky on two independent supports, sea on one, both served."""
    dot = DotRanker(str(Path(folder) / "g.db"))
    dot.propose(finding("f1", "sky", "The sky is blue",
                        "The sky is blue on clear days", "weather",
                        "plant-a"))
    dot.propose(finding("f2", "sky", "The sky is blue",
                        "The sky is blue at noon", "satellite",
                        "sat-b"))
    dot.propose(finding("f3", "sea", "The sea is salt",
                        "The sea is salt everywhere", "ocean",
                        "buoy-c"))
    dot.select("b1", {f: ["gather", "sift"]
                      for f in ("f1", "f2", "f3")})
    given("both claims are served", served(dot) == ["sea", "sky"])
    given("the ledger supports sky on two families",
          dot.reader().corroboration("sky") == 2)
    return dot


def served(dot):
    return sorted(row["claim_key"] for row in dot.rank((), now=2.0))


def retract_all(dot, claim, limit=None):
    """Retract a claim's rows through the choke's own writer, the only
    ledger writer there is."""
    writer = dot._writer
    writer.retract
    hashes = [h for (h,) in writer.db.execute(
        "SELECT entry_hash FROM grade_ledger WHERE claim_id=? AND "
        "relation='supports' ORDER BY seq", (claim,))]
    for entry_hash in hashes[:limit]:
        writer.retract(dot._token, entry_hash=entry_hash,
                       claim_id=claim, grader="keeper", reason=WHY,
                       ts="t2")


def reads_retracted(dot, claim):
    return dot._writer.standing(claim) == "retracted"


@case
def retired_but_still_supported_is_not_served(folder):
    dot = choke(folder)
    # Amended to the settled design (section 2, path a): an
    # eligible root's standing request, then the keeper's act --
    # the keeper alone retires nothing. See
    # docs/joint2-build-notes-2026-12-24.md.
    dot.nursery.request_retirement("sky", source_id="plant-a",
                                   reason=WHY)
    dot.nursery.retire("sky", source_id="keeper", reason=WHY)
    given("the ledger still supports it",
          dot.reader().corroboration("sky") == 2
          and not reads_retracted(dot, "sky"))
    check("a claim only the Nursery has ended is not served",
          "sky" not in served(dot))
    check("the other claim still is", served(dot) == ["sea"])


@case
def retracted_but_still_live_is_not_served(folder):
    dot = choke(folder)
    retract_all(dot, "sky")
    given("the ledger has let it go", reads_retracted(dot, "sky"))
    given("the Nursery has not",
          dot.nursery.status("sky") == "quarantine")
    check("a claim only the ledger has ended is not served",
          "sky" not in served(dot))
    check("the other claim still is", served(dot) == ["sea"])
    again = DotRanker(str(Path(folder) / "g.db"), nursery=dot.nursery)
    check("a restarted choke has not forgotten",
          served(again) == ["sea"])


@case
def agreement_is_not_mistaken_for_a_disagreement(folder):
    dot = choke(folder)
    retract_all(dot, "sky", limit=1)
    check("a claim standing on its survivor is still served",
          served(dot) == ["sea", "sky"])
    retract_all(dot, "sea")
    dot.nursery.request_retirement("sea", source_id="buoy-c",
                                   reason=WHY)
    dot.nursery.retire("sea", source_id="keeper", reason=WHY)
    check("a claim both sides have ended is not served",
          served(dot) == ["sky"])


def main():
    absent, broken = [], []
    for fn in CASES:
        try:
            with tempfile.TemporaryDirectory() as folder:
                fn(folder)
        except AttributeError as exc:
            if exc.name == "retire" and isinstance(exc.obj, Nursery) \
                    or exc.name == "retract" \
                    and isinstance(exc.obj, GradeLedgerWriter):
                absent.append(fn.__name__)
                print(f"ABSENT {fn.__name__}: no {exc.name}()")
            else:
                broken.append(fn.__name__)
                print(f"FAIL {fn.__name__}: AttributeError: {exc}")
        except Exception as exc:
            broken.append(fn.__name__)
            print(f"FAIL {fn.__name__}: {type(exc).__name__}: {exc}")
    if broken:
        print(f"NOT AS EXPECTED: {len(broken)} of {len(CASES)} cases "
              f"failed on their merits, {len(absent)} found the "
              f"feature absent ({PASS} checks passed)")
        return 2
    if absent:
        if len(absent) < len(CASES):
            print("NOT AS EXPECTED: some cases never reached the "
                  "feature")
            return 2
        print(f"FEATURE ABSENT: all {len(CASES)} cases stopped there "
              f"({PASS} checks passed)")
        return 1
    print(f"test_joint2_service_breaks ALL PASS ({PASS} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
