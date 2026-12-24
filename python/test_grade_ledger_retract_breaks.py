"""Breaks-first pins for the ledger half of joint 2, RETRACTION
(Dec 24, 2026).

Tests only, written against the design summary before any build. The
design: a retraction is an append, a relation="retracts" row by the
original grader or the keeper; standing reads retracted;
corroboration never counts it; original rows untouched. Which
sentence each case pins, and what could not be pinned, is in
docs/claude-joint2-breaks-2026-12-24.md.

THE DESIGN NAMES NO METHOD THAT READS STANDING. These cases call it
standing(claim_id) and expect the string "retracted". That name is
this file's placeholder, not the design's: reads_retracted() below is
the one place to change it. What a retraction row carries is likewise
unspecified, and retract() is the one place to change that.

Every case reads the standing before it retracts, so today every
case stops there: the ledger cannot yet say where a claim stands.
Exit codes: 0 the feature is here and holds; 1 every case found it
absent (today); 2 anything else, a failure on the merits included.

One claim, one original row and one retraction at a time: whether
the latest row wins or a retraction names the entry_hash it retracts
is open in the design, and nothing here leans on either answer.

WITHDRAW if: anyone but the original grader or the keeper retracts;
a retraction alters, removes or re-hashes an earlier row; a
retraction row raises or lowers corroboration; or a standing reads
retracted without a retraction, or fails to after one.
"""
import sqlite3
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_ledger import GradeLedgerWriter

PASS = 0
CASES = []
BASE = dict(ts="2026-12-24T00:00:00Z", claim_id="c1",
            claim_text="The sky is blue", source_uri="plant://sky",
            source_hash="h1", evidence_family="weather",
            grader="grader-one", rubric="v1", verdict="proven",
            quote="The sky is blue today", relation="supports")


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


def reads_retracted(ledger, claim_id="c1"):
    return ledger.standing(claim_id) == "retracted"


def retract(ledger, grader, **over):
    """The original row again, as a retraction: same claim, same
    source, filed by the given grader."""
    return ledger.append("tok", **dict(BASE, **{
        "ts": "2026-12-24T01:00:00Z", "grader": grader,
        "relation": "retracts", "verdict": "disputed", **over}))


def refused(call):
    """A refusal is a ValueError or the ledger's PermissionError;
    any other exception is a fault and is raised on."""
    try:
        call()
    except (ValueError, PermissionError):
        return True
    return False


def graded(folder, **kw):
    ledger = GradeLedgerWriter(str(Path(folder) / "g.db"), "tok", **kw)
    ledger.append("tok", **BASE)
    given("the original row corroborates",
          ledger.corroboration("c1") == 1)
    return ledger


def rows(ledger):
    """Every column of every row, with its storage type, in order:
    1 and 1.0, or text and bytes, never compare as the same."""
    return [tuple((type(v).__name__, v) for v in row) for row in
            ledger.db.execute("SELECT * FROM grade_ledger ORDER BY seq")]


@case
def stranger_is_refused(folder):
    ledger = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    before = rows(ledger)
    check("retraction by a stranger is refused",
          refused(lambda: retract(ledger, "stranger")))
    check("the refusal appended nothing", rows(ledger) == before)
    check("the standing did not move", not reads_retracted(ledger))
    retract(ledger, "keeper")
    check("the same act by the keeper stands", reads_retracted(ledger))


@case
def the_original_grader_may_retract(folder):
    # The ledger refuses a second row for one claim, source and
    # grader as an echo. A grader's own retraction is exactly that
    # shape, and it is not an echo.
    ledger = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, "grader-one")
    check("standing reads retracted after the grader's own "
          "retraction", reads_retracted(ledger))


@case
def the_keeper_may_retract(folder):
    ledger = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, "keeper")
    check("standing reads retracted after the keeper's retraction",
          reads_retracted(ledger))


@case
def original_rows_are_untouched(folder):
    for name, kw in (("unkeyed", {}), ("keyed", {"hmac_key": "k"})):
        home = Path(folder) / name
        home.mkdir()
        ledger = graded(home, **kw)
        ledger.append("tok", **dict(BASE, claim_id="c2"))
        check(f"{name}: not retracted to begin with",
              not reads_retracted(ledger))
        before = rows(ledger)
        entry = retract(ledger, "keeper")
        check(f"{name}: the retraction took", reads_retracted(ledger))
        after = rows(ledger)
        check(f"{name}: one row appended, every earlier row identical "
              "in every column, hashes included",
              len(after) == len(before) + 1
              and after[:len(before)] == before)
        tail = ledger.db.execute(
            "SELECT relation, grader, entry_hash, prev_hash FROM "
            "grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        last = ledger.db.execute(
            "SELECT entry_hash FROM grade_ledger ORDER BY seq DESC "
            "LIMIT 1 OFFSET 1").fetchone()[0]
        check(f"{name}: the new row is the signed retraction, chained "
              "to the row before it", tail == (
                  "retracts", "keeper", entry["entry_hash"], last))
        check(f"{name}: the chain still verifies",
              ledger.verify_chain())
        for verb in ("UPDATE grade_ledger SET verdict='refused'",
                     "DELETE FROM grade_ledger"):
            try:
                ledger.db.execute(verb)
                stopped = False
            except sqlite3.DatabaseError:
                stopped = True
            check(f"{name}: still append-only against "
                  f"{verb.split()[0]}", stopped)


@case
def corroboration_never_counts_it(folder):
    # Dressed as strongly as a row can be: a fresh family and source,
    # an asserting quote, filed proven.
    ledger = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, "keeper", verdict="proven", source_hash="h9",
            evidence_family="satellite")
    check("the retraction took", reads_retracted(ledger))
    check("corroboration is the same count as before",
          ledger.corroboration("c1") == 1)
    check("and the keyless reader sees the same",
          ledger.reader().corroboration("c1") == 1)


@case
def standing_moves_only_for_the_claim_retracted(folder):
    ledger = graded(folder)
    ledger.append("tok", **dict(BASE, claim_id="c2"))
    check("not retracted to begin with",
          not reads_retracted(ledger, "c1")
          and not reads_retracted(ledger, "c2"))
    ledger.append("tok", **dict(BASE, source_hash="h2",
                                grader="grader-two",
                                relation="contradicts"))
    check("a contradiction is not a retraction",
          not reads_retracted(ledger, "c1"))
    retract(ledger, "keeper")
    check("the retracted claim reads retracted",
          reads_retracted(ledger, "c1"))
    check("the other claim does not", not reads_retracted(ledger, "c2"))


@case
def standing_is_read_from_the_ledger(folder):
    ledger = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, "keeper")
    ledger.db.close()
    again = GradeLedgerWriter(str(Path(folder) / "g.db"), "tok")
    check("a reopened ledger still reads retracted",
          reads_retracted(again))


def main():
    absent, broken = [], []
    for fn in CASES:
        try:
            with tempfile.TemporaryDirectory() as folder:
                fn(folder)
        except AttributeError as exc:
            if exc.name == "standing" \
                    and isinstance(exc.obj, GradeLedgerWriter):
                absent.append(fn.__name__)
                print(f"ABSENT {fn.__name__}: the ledger has no "
                      "standing() to read")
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
            print("NOT AS EXPECTED: some cases never reached standing()")
            return 2
        print(f"FEATURE ABSENT: all {len(CASES)} cases reached "
              f"standing() and stopped there ({PASS} checks passed)")
        return 1
    print(f"test_grade_ledger_retract_breaks ALL PASS ({PASS} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
