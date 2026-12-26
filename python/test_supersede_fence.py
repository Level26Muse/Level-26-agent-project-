"""Pins for the supersede fence (Dec 25, 2026): Grok's nine breaks
(S1-S5, R1-R4) reproduced as failing tests against main 09c219a,
plus the new pins of the settled spec (SPEC.md in
~/workspace/castle-fence-verification-2026-12-25/).

THE RULE PINNED HERE: supersede() executes under the same
(a)/(b)/(c) discipline as retire() -- promotion-time roots, a
standing request, recusal that reads history -- with one narrow
door beside it: a sole author may supersede their own unpromoted,
quarantined, debt-free, undisputed-by-others claim alone.

Exit codes, so an absent feature and a broken pin are never the
same result:
  0  every case passes
  1  at least one case found the feature absent (AttributeError)
  2  anything else: a case failed on its merits
"""
import copy
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import KEEPER, Nursery

PASS = 0
CASES = []


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def case(fn):
    CASES.append(fn)
    return fn


def refused(call):
    try:
        call()
    except ValueError:
        return True
    return False


def seeded():
    n = Nursery()
    for oid, claim, source in (("a1", "alpha", "root-a"),
                               ("a2", "alpha", "root-z"),
                               ("b1", "beta", "root-b"),
                               ("b2", "beta", "root-c")):
        n.observe(oid, claim, claim, source, parents=(),
                  observed_at=1.0, vector=())
    return n


def working():
    n = seeded()
    assert n.promote("alpha")["eligible"], "setup: alpha promotes"
    return n


def supersede_as_keeper(n, old, new, root, reason="restated"):
    """The fenced road (path a): an eligible root's standing
    request, then the keeper's act."""
    n.request_supersession(old, new, source_id=root, reason=reason)
    return n.supersede(old, new, source_id=KEEPER, reason=reason)


def fill_delay(n, count=200, actor="root-x"):
    for i in range(count):
        n.observe(f"fill-{actor}-{i}-{len(n.events)}", "filler",
                  "filler", actor, parents=(), observed_at=9.0,
                  vector=())


WHY = "the instrument was miscalibrated"


# -- S1: a stranger's observe() buys no supersession power ----------
@case
def s1_stranger_eviction_refused():
    n = working()
    n.observe("j1", "junk", "junk", "mallory", parents=(),
              observed_at=1.0, vector=())
    n.observe("m1", "alpha", "alpha", "mallory", parents=(),
              observed_at=1.0, vector=())
    check("S1: the stranger's supersede is refused",
          refused(lambda: n.supersede("alpha", "junk",
                                      source_id="mallory",
                                      reason=WHY)))
    check("S1: the stranger cannot even file a request",
          refused(lambda: n.request_supersession(
              "alpha", "junk", source_id="mallory", reason=WHY)))
    check("S1: alpha stands, still working",
          n.status("alpha") == "working")


# -- S2: one root of several cannot evict alone ----------------------
@case
def s2_minority_root_files_only():
    n = working()
    out = n.supersede("alpha", "beta", source_id="root-a", reason=WHY)
    check("S2: one root's call files a request, nothing more",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("alpha") == "working")
    n.request_supersession("alpha", "beta", source_id="root-z",
                           reason=WHY)
    out = n.supersede("alpha", "beta", source_id="root-a", reason=WHY)
    check("S2: all roots together execute (path b)",
          out == "beta" and n.status("alpha") == "superseded")


# -- S3: recusal on the supersede door, both directions --------------
@case
def s3_keeper_recused():
    n = seeded()
    n.observe("g1", "gamma", "gamma", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("g2", "gamma", "gamma", "root-a", parents=(),
              observed_at=1.0, vector=())
    assert n.promote("gamma")["eligible"], "setup: gamma promotes"
    check("S3: the keeper alone is refused on a claim she roots",
          refused(lambda: n.supersede("gamma", "beta",
                                      source_id=KEEPER, reason=WHY)))
    n.request_supersession("gamma", "beta", source_id=KEEPER,
                           reason=WHY)
    out = n.supersede("gamma", "beta", source_id="root-a", reason=WHY)
    check("S3: a root cannot execute on the keeper's request "
          "where the keeper holds a stake",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("gamma") == "working")
    out = n.supersede("gamma", "beta", source_id=KEEPER, reason=WHY)
    check("S3: the keeper executes on the root's standing request",
          out == "beta" and n.status("gamma") == "superseded")


# -- S4: a bridge spelling holds no power -----------------------------
@case
def s4_bridge_actor_refused():
    n = Nursery()
    n.observe("o1", "sky", "sky is blue", "ᾳ", parents=(),
              observed_at=1.0, vector=())
    n.observe("o2", "sky2", "sky2", "root-b", parents=(),
              observed_at=1.0, vector=())
    check("S4: the bridge spelling's supersede is refused",
          refused(lambda: n.supersede("sky", "sky2",
                                      source_id="ΑΙ", reason=WHY)))
    check("S4: and it cannot file a request",
          refused(lambda: n.request_supersession(
              "sky", "sky2", source_id="ΑΙ", reason=WHY)))
    check("S4: sky stands", n.status("sky") == "quarantine")


# -- S5: the sink route is dead ---------------------------------------
@case
def s5_sink_route_dead():
    n = working()
    n.observe("s1", "sink", "sink", "keeper", parents=(),
              observed_at=1.0, vector=())
    check("S5: the keeper's first hop is refused -- no request "
          "stands from any eligible root",
          refused(lambda: n.supersede("alpha", "sink",
                                      source_id=KEEPER, reason=WHY)))
    check("S5: alpha stands, still working",
          n.status("alpha") == "working")
    supersede_as_keeper(n, "alpha", "sink", "root-a")
    check("S5: a fenced supersession into the sink is legitimate",
          n.status("alpha") == "superseded"
          and n.canonical_head("alpha") == "sink")
    check("S5: but the sink itself does not retire on the keeper's "
          "word alone -- its own fence, its own delay",
          refused(lambda: n.retire("sink", source_id=KEEPER,
                                   reason=WHY))
          and n.status("sink") != "retired")


# -- R1: the public delay counts attributed acts only -----------------
@case
def r1_retrieve_delay_worthless():
    n = Nursery()
    n.observe("k1", "kept", "kept", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.request_retirement("kept", source_id=KEEPER, reason=WHY)
    for _ in range(200):
        n.retrieve((1.0,))
    check("R1: 200 retrieve() calls are not the public delay",
          refused(lambda: n.retire("kept", source_id=KEEPER,
                                   reason=WHY)))
    fill_delay(n)
    check("R1: 200 attributed acts by another hand are",
          n.retire("kept", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("kept") == "retired")
    # The same counter guards the supersede door (path c).
    n = Nursery()
    n.observe("k1", "kept2", "kept2", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("k2", "kept3", "kept3", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.request_supersession("kept2", "kept3", source_id=KEEPER,
                           reason=WHY)
    for _ in range(200):
        n.retrieve((1.0,))
    check("R1: nor do retrieves open the supersede delay",
          refused(lambda: n.supersede("kept2", "kept3",
                                      source_id=KEEPER, reason=WHY)))
    fill_delay(n)
    check("R1: attributed acts open it",
          n.supersede("kept2", "kept3", source_id=KEEPER,
                      reason=WHY) == "kept3")


# -- R2: roots attached after creation buy no eligibility -------------
@case
def r2_attached_root_buys_nothing():
    n = Nursery()
    n.observe("k1", "solo2", "solo2", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("m9", "solo2", "solo2", "mallory", parents=(),
              observed_at=1.0, vector=())
    n.observe("x1", "kept-x", "kept-x", "keeper", parents=(),
              observed_at=1.0, vector=())
    check("R2: the attached stranger cannot file a supersede "
          "request on a claim she did not create",
          refused(lambda: n.request_supersession(
              "solo2", "kept-x", source_id="mallory", reason=WHY)))
    n.request_retirement("solo2", source_id=KEEPER, reason=WHY)
    fill_delay(n, actor="root-b")
    check("R2: the keeper's path (c) survives the attachment -- "
          "creation roots govern eligibility",
          n.retire("solo2", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("solo2") == "retired")


# -- R3: the single-eligible-root shape is a two-key door -------------
@case
def r3_two_key_shape():
    def one_claim():
        n = Nursery()
        n.observe("r1", "one", "one", "root-a", parents=(),
                  observed_at=1.0, vector=())
        n.observe("r2", "one", "one", "keeper", parents=(),
                  observed_at=1.0, vector=())
        assert n.promote("one")["eligible"], "setup: one promotes"
        n.observe("r3", "one-v2", "one-v2", "root-a", parents=(),
                  observed_at=1.0, vector=())
        return n

    n = one_claim()
    check("R3: keeper alone retires nothing",
          refused(lambda: n.retire("one", source_id=KEEPER,
                                   reason=WHY)))
    out = n.retire("one", source_id="root-a", reason=WHY)
    check("R3: the sole root's retire files a request only",
          out[0] == "retire_request" and n.status("one") == "working")
    check("R3: together they retire it",
          n.retire("one", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("one") == "retired")

    n = one_claim()
    check("R3: keeper alone supersedes nothing",
          refused(lambda: n.supersede("one", "one-v2",
                                      source_id=KEEPER, reason=WHY)))
    out = n.supersede("one", "one-v2", source_id="root-a",
                      reason=WHY)
    check("R3: the sole root's supersede files a request only",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("one") == "working")
    check("R3: together they supersede it",
          n.supersede("one", "one-v2", source_id=KEEPER,
                      reason=WHY) == "one-v2"
          and n.status("one") == "superseded")


# -- R4: the recusal fact reads history -------------------------------
@case
def r4_stake_survives_resolution():
    n = working()
    n.contradict("alpha", "c1", "keeper doubts it",
                 source_id="keeper")
    n.request_retirement("alpha", source_id=KEEPER, reason=WHY)
    n.resolve("alpha", "c1", source_id="keeper",
              disposition="false_alarm", reason=WHY)
    out = n.retire("alpha", source_id="root-a", reason=WHY)
    check("R4: resolving her own doubt does not clear the "
          "keeper's stake -- the root cannot execute on her "
          "request", out[0] == "retire_request"
          and n.status("alpha") == "working")
    check("R4: the keeper executes on the root's request instead",
          n.retire("alpha", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("alpha") == "retired")


# -- successor-side stake: no steering onto a claim she holds ---------
@case
def successor_stake_blocks_steering():
    n = working()
    n.observe("h1", "shiny", "shiny", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.request_supersession("alpha", "shiny", source_id=KEEPER,
                           reason=WHY)
    out = n.supersede("alpha", "shiny", source_id="root-a",
                      reason=WHY)
    check("a root cannot execute on the keeper's request onto a "
          "successor the keeper herself holds",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("alpha") == "working")
    check("the root's own request opens the keeper's road",
          n.supersede("alpha", "shiny", source_id=KEEPER,
                      reason=WHY) == "shiny"
          and n.status("alpha") == "superseded")


# -- the narrow door (spec section 4) ----------------------------------
@case
def narrow_door_clean_claim():
    n = Nursery()
    n.observe("n1", "note", "note", "root-a", parents=(),
              observed_at=1.0, vector=())
    n.observe("n2", "note2", "note2", "root-a", parents=(),
              observed_at=1.0, vector=())
    check("narrow door: a sole author corrects her own "
          "unpromoted claim alone",
          n.supersede("note", "note2", source_id="root-a",
                      reason=WHY) == "note2"
          and n.status("note") == "superseded")


@case
def narrow_door_needs_sole_authorship():
    n = Nursery()
    n.observe("d1", "duo", "duo", "root-a", parents=(),
              observed_at=1.0, vector=())
    n.observe("d2", "duo", "duo", "root-b", parents=(),
              observed_at=1.0, vector=())
    n.observe("d3", "duo2", "duo2", "root-a", parents=(),
              observed_at=1.0, vector=())
    out = n.supersede("duo", "duo2", source_id="root-a", reason=WHY)
    check("narrow door: two creator roots -- one files only",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("duo") == "quarantine")
    check("and the fence completes it",
          n.supersede("duo", "duo2", source_id=KEEPER,
                      reason=WHY) == "duo2")


@case
def narrow_door_blocked_by_inherited_debts():
    n = Nursery()
    n.observe("p1", "old", "old", "root-p", parents=(),
              observed_at=1.0, vector=(1.0, 0.0))
    n.observe("p2", "old", "old", "root-q", parents=(),
              observed_at=1.0, vector=(1.0, 0.0))
    assert n.promote("old")["eligible"], "setup: old promotes"
    n.observe("h1", "heir", "heir", "root-a", parents=(),
              observed_at=1.0, vector=(0.0, 1.0))
    supersede_as_keeper(n, "old", "heir", "root-p")
    assert n.associations["heir"].consumed_roots, \
        "setup: the heir carries the old claim's spent roots"
    n.observe("h2", "heir2", "heir2", "root-a", parents=(),
              observed_at=1.0, vector=(0.0, 1.0))
    out = n.supersede("heir", "heir2", source_id="root-a",
                      reason=WHY)
    check("narrow door: inherited debts close it -- the sole "
          "author files only",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("heir") == "quarantine")
    check("and the fence completes it",
          n.supersede("heir", "heir2", source_id=KEEPER,
                      reason=WHY) == "heir2")


@case
def narrow_door_blocked_by_foreign_contradiction():
    n = Nursery()
    n.observe("n1", "note", "note", "root-a", parents=(),
              observed_at=1.0, vector=())
    n.observe("n2", "note2", "note2", "root-a", parents=(),
              observed_at=1.0, vector=())
    n.contradict("note", "c1", "a stranger's doubt",
                 source_id="mallory")
    n.resolve("note", "c1", source_id="mallory",
              disposition="false_alarm")
    out = n.supersede("note", "note2", source_id="root-a",
                      reason=WHY)
    check("narrow door: another actor's contradiction, even "
          "resolved, closes it -- history counts",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("note") == "quarantine")


# -- requests are record: visible, idempotent, replayed ----------------
@case
def requests_are_record():
    n = working()
    first = n.request_supersession("alpha", "beta",
                                   source_id="root-a", reason=WHY)
    again = n.request_supersession("alpha", "beta",
                                   source_id="root-a", reason=WHY)
    check("filing the same request twice is the same request",
          first == again)
    standing = n.supersession_requests("alpha")
    check("a standing request is visible on the audit path",
          len(standing) == 1 and standing[0]["actor"] == "root-a"
          and standing[0]["target"] == "beta"
          and standing[0]["reason"] == WHY)
    n.supersede("alpha", "beta", source_id=KEEPER, reason=WHY)
    snap = copy.deepcopy(n.snapshot())
    m = Nursery()
    check("the fenced history replays exact",
          m.rollback(snap) == snap["sha256"]
          and m.status("alpha") == "superseded")
    forged = copy.deepcopy(snap)
    forged["state"]["events"] = [
        e for e in forged["state"]["events"]
        if e[0] != "supersede_request"]
    blob = json.dumps(forged["state"], sort_keys=True,
                      allow_nan=False).encode()
    forged["sha256"] = hashlib.sha256(blob).hexdigest()
    check("a supersession without its request is refused in "
          "replay", refused(lambda: Nursery().rollback(forged)))


def main():
    absent, failed = [], []
    for fn in CASES:
        try:
            fn()
        except AttributeError as exc:
            absent.append(fn.__name__)
            print(f"ABSENT {fn.__name__}: {exc}")
        except AssertionError as exc:
            failed.append(fn.__name__)
            print(f"FAIL {fn.__name__}: {exc}")
        except Exception as exc:  # a crash is a failure on the merits
            failed.append(fn.__name__)
            print(f"ERROR {fn.__name__}: {type(exc).__name__}: {exc}")
    print(f"test_supersede_fence: {PASS} checks passed; "
          f"{len(CASES) - len(absent) - len(failed)}/{len(CASES)} "
          f"cases pass")
    if absent:
        return 1
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
