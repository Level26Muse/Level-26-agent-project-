# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Breaks-first pins for the ledger half of joint 2, RETRACTION
(Dec 24, 2026).

Tests only, written before any build, against the design summary as
amended the same day by the design checks: retraction is its own
method, not a relation passed to append(); it names the entry_hash it
retracts AND the claim that entry belongs to; the original grader or
the keeper files it; and a claim stands on whatever rows survive.
Which sentence or ruling each case pins, and what could not be pinned
as written, is in docs/claude-joint2-breaks-2026-12-24.md.

NAMES THIS FILE HAD TO INVENT, each in one function so there is one
place to change it: standing(claim_id) returning "retracted", in
reads_retracted(); and the arguments of retract(), in retract().

Every case reads the standing before it retracts, so today every
case stops there: the ledger cannot yet say where a claim stands.
Exit codes: 0 the feature is here and holds; 1 every case found it
absent (today); 2 anything else, a failure on the merits included.

WITHDRAW if: anyone but the original grader or the keeper retracts; a
retraction names a row of another claim, a retraction, or a row
already retracted by someone else; it alters, removes or re-hashes an
earlier row; it takes down any row but its target; a forged one is
honoured; or a claim with a surviving support reads retracted.
"""
import json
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


WHY = "the source was misread"


def retract(ledger, entry, grader, *, claim_id="c1", reason=WHY,
            token="tok"):
    return ledger.retract(token, entry_hash=entry["entry_hash"],
                          claim_id=claim_id, grader=grader,
                          reason=reason, ts="2026-12-24T01:00:00Z")


def refused(call):
    """A refusal is a ValueError or the ledger's PermissionError;
    any other exception is a fault and is raised on."""
    try:
        call()
    except (ValueError, PermissionError):
        return True
    return False


def refused_clean(ledger, call):
    """Refused, and nothing was appended or altered."""
    before = rows(ledger)
    return refused(call) and rows(ledger) == before


def graded(folder, **kw):
    ledger = GradeLedgerWriter(str(Path(folder) / "g.db"), "tok", **kw)
    entry = ledger.append("tok", **BASE)
    given("the original row corroborates",
          ledger.corroboration("c1") == 1)
    return ledger, entry


def second(ledger, **over):
    """A second honest support for c1, by default independent of the
    first in source, grader and family."""
    return ledger.append("tok", **dict(BASE, **{
        "source_hash": "h2", "grader": "grader-two",
        "evidence_family": "satellite", **over}))


def rows(ledger):
    """Every column of every row, with its storage type, in order:
    1 and 1.0, or text and bytes, never compare as the same."""
    return [tuple((type(v).__name__, v) for v in row) for row in
            ledger.db.execute("SELECT * FROM grade_ledger ORDER BY seq")]


@case
def stranger_is_refused(folder):
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    check("a stranger is refused and nothing is appended",
          refused_clean(ledger,
                        lambda: retract(ledger, entry, "stranger")))
    check("so is a caller without the writer token", refused_clean(
        ledger, lambda: retract(ledger, entry, "keeper",
                                token="guess")))
    check("the standing did not move", not reads_retracted(ledger))
    retract(ledger, entry, "keeper")
    check("the same act by the keeper stands", reads_retracted(ledger))


@case
def the_original_grader_may_retract(folder):
    # append() refuses a second row for one claim, source and grader
    # as an echo. A grader's own retraction is not an echo.
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, entry, "grader-one")
    check("the grader may retract their own row",
          reads_retracted(ledger))
    check("and the echo rule still holds for append", refused_clean(
        ledger, lambda: ledger.append("tok", **BASE)))


@case
def a_co_grader_may_not_retract_anothers_row(folder):
    ledger, entry = graded(folder)
    second(ledger)
    check("not retracted to begin with", not reads_retracted(ledger))
    check("grading the claim gives no say over another's grade",
          refused_clean(ledger, lambda: retract(
              ledger, entry, "grader-two")))


@case
def a_rotated_grader_needs_the_keeper(folder):
    # No rule for a rotated identity is given, and the ledger keeps
    # no key per grader, so nothing could prove continuity. This pins
    # the keeper-only fallback; see the note.
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    for name in ("grader-one-v2", "grader-one/2026", "grader-two"):
        check(f"{name} cannot retract grader-one's row",
              refused_clean(ledger,
                            lambda: retract(ledger, entry, name)))
    retract(ledger, entry, "keeper")
    check("the keeper can", reads_retracted(ledger))


@case
def it_must_name_a_row_of_that_claim(folder):
    ledger, entry = graded(folder)
    other = ledger.append("tok", **dict(BASE, claim_id="c2"))
    check("not retracted to begin with", not reads_retracted(ledger))
    for who in ("keeper", "grader-one"):
        check(f"{who} cannot retract c2's row under c1's name",
              refused_clean(ledger,
                            lambda: retract(ledger, other, who)))
        check(f"nor c1's row under c2's name, as {who}",
              refused_clean(ledger, lambda: retract(
                  ledger, entry, who, claim_id="c2")))
    for label, bad in (("unknown", "0" * 64), ("empty", ""),
                       ("GENESIS", "GENESIS"),
                       ("a truncated prefix", entry["entry_hash"][:12])):
        check(f"a target that is {label} is refused", refused_clean(
            ledger, lambda: retract(ledger, {"entry_hash": bad},
                                    "keeper")))
    check("both claims stand", not reads_retracted(ledger, "c1")
          and not reads_retracted(ledger, "c2"))
    retract(ledger, other, "keeper", claim_id="c2")
    check("named properly, only c2 moves",
          reads_retracted(ledger, "c2")
          and not reads_retracted(ledger, "c1"))


@case
def a_claim_stands_on_its_survivors(folder):
    ledger, entry = graded(folder)
    two = second(ledger)
    check("not retracted to begin with", not reads_retracted(ledger))
    given("two families corroborate", ledger.corroboration("c1") == 2)
    retract(ledger, entry, "grader-one")
    check("one support retracted, one standing: not retracted",
          not reads_retracted(ledger))
    check("the retracted row no longer counts, the survivor does",
          ledger.corroboration("c1") == 1)
    check("the keyless reader agrees",
          ledger.reader().corroboration("c1") == 1)
    retract(ledger, two, "grader-two")
    check("with no support left it reads retracted",
          reads_retracted(ledger))
    check("and nothing corroborates it",
          ledger.corroboration("c1") == 0
          and ledger.reader().corroboration("c1") == 0)


@case
def its_family_survives_it(folder):
    ledger, entry = graded(folder)
    second(ledger, evidence_family="weather")
    check("not retracted to begin with", not reads_retracted(ledger))
    given("one family, two rows", ledger.corroboration("c1") == 1)
    retract(ledger, entry, "keeper")
    check("the other row of the same family still counts",
          ledger.corroboration("c1") == 1)
    check("and the claim still stands", not reads_retracted(ledger))


@case
def a_retraction_moves_the_ranking(folder):
    ledger, entry = graded(folder)
    ledger.append("tok", **dict(BASE, claim_id="c2"))
    second(ledger)
    check("not retracted to begin with", not reads_retracted(ledger))
    given("c1 leads on two families",
          ledger.reorder(["c2", "c1"]) == ["c1", "c2"])
    retract(ledger, entry, "keeper")
    retract(ledger, {"entry_hash": ledger.db.execute(
        "SELECT entry_hash FROM grade_ledger WHERE grader="
        "'grader-two'").fetchone()[0]}, "keeper")
    check("a retracted claim falls behind a standing one",
          ledger.reorder(["c1", "c2"]) == ["c2", "c1"]
          and ledger.reader().reorder(["c1", "c2"]) == ["c2", "c1"])


@case
def a_retry_is_idempotent_and_a_conflict_is_refused(folder):
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    receipt = retract(ledger, entry, "grader-one")
    before = rows(ledger)
    check("same actor, same reason: the original receipt again",
          receipt is not None
          and retract(ledger, entry, "grader-one") == receipt)
    check("and nothing was appended", rows(ledger) == before)
    for label, who, why in (
            ("another reason", "grader-one", "another reason"),
            ("another actor", "keeper", WHY),
            ("a stranger quoting the reason", "stranger", WHY)):
        check(f"{label} is refused as already retracted",
              refused_clean(ledger, lambda: retract(
                  ledger, entry, who, reason=why)))


@case
def a_retraction_cannot_be_retracted(folder):
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    receipt = retract(ledger, entry, "grader-one")
    for who in ("grader-one", "keeper"):
        check(f"{who} cannot retract the retraction", refused_clean(
            ledger, lambda: retract(ledger, receipt, who)))
    check("the claim still reads retracted", reads_retracted(ledger))


@case
def append_is_not_a_way_in(folder):
    # A refusal and a row that nothing honours are both accepted; an
    # appended "retracts" row that takes effect is not.
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    ledger.retract
    for who in ("stranger", "keeper", "grader-two"):
        refused(lambda: ledger.append("tok", **dict(
            BASE, grader=who, relation="retracts",
            verdict="disputed", source_uri=entry["entry_hash"])))
        check(f"append(relation='retracts') by {who} retracts nothing",
              not reads_retracted(ledger)
              and ledger.corroboration("c1") == 1)
    refused(lambda: ledger.append("tok", **dict(
        BASE, grader="keeper", source_hash="h9", relation="retracts",
        verdict="proven", evidence_family="satellite")))
    check("nor does it corroborate, however well dressed",
          ledger.corroboration("c1") == 1)


@case
def original_rows_are_untouched(folder):
    for name, kw in (("unkeyed", {}), ("keyed", {"hmac_key": "k"})):
        home = Path(folder) / name
        home.mkdir()
        ledger, entry = graded(home, **kw)
        ledger.append("tok", **dict(BASE, claim_id="c2"))
        check(f"{name}: not retracted to begin with",
              not reads_retracted(ledger))
        before = rows(ledger)
        receipt = retract(ledger, entry, "keeper")
        check(f"{name}: the retraction took", reads_retracted(ledger))
        after = rows(ledger)
        check(f"{name}: one row appended, every earlier row identical "
              "in every column, hashes included",
              len(after) == len(before) + 1
              and after[:len(before)] == before)
        tail = ledger.db.execute(
            "SELECT relation, grader, claim_id, entry_hash, prev_hash "
            "FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        last = ledger.db.execute(
            "SELECT entry_hash FROM grade_ledger ORDER BY seq DESC "
            "LIMIT 1 OFFSET 1").fetchone()[0]
        check(f"{name}: the new row is the signed retraction, chained "
              "to the row before it", tail == (
                  "retracts", "keeper", "c1", receipt["entry_hash"],
                  last))
        check(f"{name}: it carries its target and its reason",
              entry["entry_hash"] in str(after[-1])
              and WHY in str(after[-1]))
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
def standing_moves_only_for_the_claim_retracted(folder):
    ledger, entry = graded(folder)
    ledger.append("tok", **dict(BASE, claim_id="c2"))
    check("not retracted to begin with",
          not reads_retracted(ledger, "c1")
          and not reads_retracted(ledger, "c2"))
    second(ledger, relation="contradicts")
    check("a contradiction is not a retraction",
          not reads_retracted(ledger, "c1"))
    retract(ledger, entry, "keeper")
    check("the retracted claim reads retracted",
          reads_retracted(ledger, "c1"))
    check("the other claim does not", not reads_retracted(ledger, "c2"))


@case
def standing_is_read_from_the_ledger(folder):
    ledger, entry = graded(folder)
    check("not retracted to begin with", not reads_retracted(ledger))
    retract(ledger, entry, "keeper")
    ledger.db.close()
    again = GradeLedgerWriter(str(Path(folder) / "g.db"), "tok")
    check("a reopened ledger still reads retracted",
          reads_retracted(again))
    check("and still counts nothing", again.corroboration("c1") == 0)
    check("and still knows a retry from a conflict",
          refused_clean(again, lambda: retract(
              again, entry, "grader-one")))


# -- forged rows, written past the method by direct SQL ----------------
def columns(ledger):
    return [c[0] for c in ledger.db.execute(
        "SELECT * FROM grade_ledger LIMIT 0").description]


def last_row(ledger):
    return dict(zip(columns(ledger), ledger.db.execute(
        "SELECT * FROM grade_ledger ORDER BY seq DESC LIMIT 1"
    ).fetchone()))


def signed(ledger, row):
    """The row with prev_hash and entry_hash recomputed, as any holder
    of an unkeyed ledger file can do."""
    row = dict(row)
    row.pop("seq", None)
    row.pop("entry_hash", None)
    row["prev_hash"] = last_row(ledger)["entry_hash"]
    row["entry_hash"] = ledger._entry_hash(row)
    return row


def insert(ledger, row):
    names = [c for c in row if c != "seq"]
    ledger.db.execute(
        f"INSERT INTO grade_ledger({','.join(names)}) VALUES("
        f"{','.join('?' * len(names))})", [row[c] for c in names])
    ledger.db.commit()


def swapped(row, old, new):
    """Every mention of one value replaced, whichever column (or JSON
    text inside one) the build chose to keep it in."""
    out = {k: v.replace(old, new) if isinstance(v, str) else v
           for k, v in row.items()}
    given("the forgery changed something", out != row)
    return out


def specimen(folder, **kw):
    """An honest retraction row of c1's first entry, lifted from a
    twin ledger, and an untouched ledger to forge it into."""
    home = [Path(folder) / n for n in ("twin", "target")]
    for h in home:
        h.mkdir(parents=True)
    twin, entry = graded(home[0], **kw)
    second(twin)
    check("not retracted to begin with", not reads_retracted(twin))
    retract(twin, entry, "keeper")
    row = last_row(twin)
    ledger, same = graded(home[1], **kw)
    other = second(ledger)
    given("the twins hold the same rows",
          same["entry_hash"] == entry["entry_hash"])
    given("this file can sign as the ledger does",
          signed(ledger, row)["entry_hash"] == row["entry_hash"])
    return ledger, entry, other, row


def unmoved(ledger):
    return not reads_retracted(ledger) \
        and ledger.corroboration("c1") == 2 \
        and ledger.reader().corroboration("c1") == 2


@case
def a_forged_retraction_is_honoured_by_nothing(folder):
    def forge(label, make):
        ledger, entry, other, row = specimen(Path(folder) / label)
        insert(ledger, make(ledger, entry["entry_hash"],
                            other["entry_hash"], row))
        check(f"{label}: standing and corroboration ignore it",
              unmoved(ledger))

    forge("bad hash", lambda led, a, b, row: dict(
        signed(led, row), entry_hash="f" * 64))
    forge("wrong retractor", lambda led, a, b, row: signed(
        led, swapped(row, "keeper", "stranger")))
    forge("retractor is another row's grader",
          lambda led, a, b, row: signed(
              led, swapped(row, "keeper", "grader-two")))
    forge("target does not exist", lambda led, a, b, row: signed(
        led, swapped(row, a, "0" * 64)))
    forge("target is empty", lambda led, a, b, row: signed(
        led, swapped(row, a, "")))
    forge("filed under another claim", lambda led, a, b, row: signed(
        led, dict(row, claim_id="c2")))
    # The control: the same road, nothing wrong with the row. In an
    # unkeyed ledger this cannot be told from an honest one, and the
    # note says so. It proves the cases above fail for their defect.
    ledger, entry, other, row = specimen(Path(folder) / "control")
    insert(ledger, signed(ledger, row))
    check("control: a well-formed row by the same road is read",
          ledger.corroboration("c1") == 1)
    ledger, entry, other, row = specimen(Path(folder) / "keyed",
                                         hmac_key="k")
    plain = GradeLedgerWriter(":memory:", "tok")
    forged = signed(ledger, row)
    forged.pop("entry_hash")
    forged["entry_hash"] = plain._entry_hash(forged)
    insert(ledger, forged)
    check("keyed: a row signed without the key is ignored",
          unmoved(ledger))


@case
def a_forged_second_retraction_changes_nothing(folder):
    ledger, entry, other, row = specimen(folder)
    receipt = retract(ledger, entry, "grader-one")
    given("one support left", ledger.corroboration("c1") == 1)
    insert(ledger, signed(ledger, row))
    check("a second retraction of one row takes nothing more down",
          ledger.corroboration("c1") == 1
          and not reads_retracted(ledger))
    insert(ledger, signed(ledger, swapped(
        row, entry["entry_hash"], receipt["entry_hash"])))
    check("a retraction of the retraction brings nothing back",
          ledger.corroboration("c1") == 1)
    retract(ledger, other, "grader-two")
    check("and the claim can still be retracted in full",
          reads_retracted(ledger)
          and ledger.corroboration("c1") == 0)


# Two rows written by main 17f4ec8 and its table, frozen here: what a
# ledger file from before the joint looks like. entry_hash covers every
# column, so a table that gains one breaks every row already in it
# unless the build takes care.
PRE_JOINT_ROWS = json.loads(
    '[[1,"2026-12-24T00:00:00Z","c1","The sky is blue","plant://sky",'
    '"h1","weather","grader-one","v1","working-but-certified",0.95,"a'
    'sserted","[]",0.0,"supports","GENESIS","4c6c7efb81eff3204131be93'
    '5eff95b4e017f37ce70e5d9081b099576c0c28b8"],[2,"2026-12-24T00:00:'
    '00Z","c1","The sky is blue","plant://sky","h2","satellite","grad'
    'er-two","v1","working-but-certified",0.95,"asserted","[]",0.0,"s'
    'upports","4c6c7efb81eff3204131be935eff95b4e017f37ce70e5d9081b099'
    '576c0c28b8","68cd17a4bac71dedcdd09f711a1704d786af506320da14f56f9'
    '453664e35e8e9"]]'
)
PRE_JOINT_TABLE = """CREATE TABLE grade_ledger(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, claim_id TEXT,
        claim_text TEXT, source_uri TEXT, source_hash TEXT,
        evidence_family TEXT, grader TEXT, rubric TEXT, verdict TEXT,
        support REAL, guard_kind TEXT, guard_fired TEXT, relatedness REAL, relation TEXT,
        prev_hash TEXT, entry_hash TEXT UNIQUE)"""


@case
def a_pre_joint_ledger_still_verifies(folder):
    path = str(Path(folder) / "old.db")
    db = sqlite3.connect(path)
    db.execute(PRE_JOINT_TABLE)
    for row in PRE_JOINT_ROWS:
        db.execute("INSERT INTO grade_ledger VALUES("
                   + ",".join("?" * len(row)) + ")", row)
    db.commit()
    db.close()
    ledger = GradeLedgerWriter(path, "tok")
    check("not retracted to begin with", not reads_retracted(ledger))
    check("a ledger from before the joint still verifies",
          ledger.verify_chain())
    check("and still corroborates", ledger.corroboration("c1") == 2)
    retract(ledger, {"entry_hash": PRE_JOINT_ROWS[0][-1]},
            "grader-one")
    check("its rows can be retracted", ledger.corroboration("c1") == 1)
    check("and the chain verifies across the joint",
          ledger.verify_chain())


def main():
    absent, broken = [], []
    for fn in CASES:
        try:
            with tempfile.TemporaryDirectory() as folder:
                fn(folder)
        except AttributeError as exc:
            if exc.name in ("standing", "retract") \
                    and isinstance(exc.obj, GradeLedgerWriter):
                absent.append(fn.__name__)
                print(f"ABSENT {fn.__name__}: the ledger has no "
                      f"{exc.name}()")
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
