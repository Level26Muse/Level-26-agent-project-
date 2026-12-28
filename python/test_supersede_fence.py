# Provenance — House: Level 26 (the keep) · Written: 2026-12-26
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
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
    # Amended (fix round 4): the setup promote names alpha's
    # birth root -- promotion requires standing, and an
    # unattributed setup call no longer promotes.
    assert n.promote("alpha", actor="root-a")["eligible"], \
        "setup: alpha promotes"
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
    # Amended (fix round 3): gamma is born to the keeper, so its
    # promotion is the keeper's act under the house call on
    # Grok's break #4 -- the setup promotes as the keeper. The
    # recusal shapes pinned below are unchanged.
    assert n.promote("gamma", actor="keeper")["eligible"], \
        "setup: gamma promotes"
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
        # Amended (fix round 4): setup promote names a birth
        # root of "one" (root-a) -- promotion requires standing.
        assert n.promote("one", actor="root-a")["eligible"], \
            "setup: one promotes"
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
    # Amended (fix round 3, the house call on Grok's break #4):
    # as first staged, the second root arrived by a later
    # observe() and counted as a co-author. The call rules that
    # an attacher is not an author: standing on an unpromoted
    # claim reads its BIRTH roots, so that staging's premise is
    # superseded (the attacher's true weight is pinned in
    # r4a_attachment_buys_no_standing). The substance -- shared
    # authorship closes the door; the fence is the road -- is
    # preserved where shared standing genuinely stands: both
    # roots observed before promotion, so the promotion-time
    # root set is shared, and no door exists for either.
    n = Nursery()
    n.observe("d1", "duo", "duo", "root-a", parents=(),
              observed_at=1.0, vector=())
    n.observe("d2", "duo", "duo", "root-b", parents=(),
              observed_at=1.0, vector=())
    # Amended (fix round 4): setup promote names a birth root
    # of "duo" (root-a) -- promotion requires standing.
    assert n.promote("duo", actor="root-a")["eligible"], \
        "setup: duo promotes"
    n.observe("d3", "duo2", "duo2", "root-a", parents=(),
              observed_at=1.0, vector=())
    out = n.supersede("duo", "duo2", source_id="root-a", reason=WHY)
    check("narrow door: two roots share the claim -- one files "
          "only", isinstance(out, tuple)
          and out[0] == "supersede_request"
          and n.status("duo") == "working")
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
    # Amended (fix round 4): setup promote names a birth root
    # of "old" (root-p) -- promotion requires standing.
    assert n.promote("old", actor="root-p")["eligible"], \
        "setup: old promotes"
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


# -- Round 2 (Grok's review of 43f5a64): four of his five new -----
# -- breaks, as pins. Break #4 (the R2 freeze vs stranger ---------
# -- observe()+promote()) was NOT pinned in round 2: it awaited ---
# -- the house call. Round 3, below, is that call, pinned. --------

# -- #1: a filed supersede_request carries the canonical reason ----
@case
def filed_request_reason_is_canonical():
    n = working()
    out = n.supersede("alpha", "beta", source_id="root-a",
                      reason="line1\nline2")
    check("#1: the root's call files its request",
          isinstance(out, tuple) and out[0] == "supersede_request")
    check("#1: the filed reason is the cleaned text, control "
          "characters stripped before the event is written",
          out[5] == "line1line2")
    snap = copy.deepcopy(n.snapshot())
    m = Nursery()
    check("#1: the snapshot of the filed request rolls back "
          "exact -- no corruption on a non-canonical reason",
          m.rollback(snap) == snap["sha256"])
    n2 = working()
    n2.request_supersession("alpha", "beta", source_id="root-a",
                            reason=WHY)
    n2.supersede("alpha", "beta", source_id=KEEPER,
                 reason="exec\tuted")
    ev = [e for e in n2.events if e[0] == "supersede"][-1]
    check("#1: an executed supersession's stored reason is "
          "canonical too", ev[5] == "executed")
    snap2 = copy.deepcopy(n2.snapshot())
    check("#1: and its snapshot rolls back exact",
          Nursery().rollback(snap2) == snap2["sha256"])


# -- #2: the path (c) delay is bound to its target ------------------
@case
def delay_binds_to_the_target():
    n = Nursery()
    for oid, claim in (("k1", "kc"), ("k2", "decoy-a"),
                       ("k3", "secret-b")):
        n.observe(oid, claim, claim, "keeper", parents=(),
                  observed_at=1.0, vector=())
    n.request_supersession("kc", "decoy-a", source_id=KEEPER,
                           reason=WHY)
    fill_delay(n)
    n.request_supersession("kc", "secret-b", source_id=KEEPER,
                           reason=WHY)
    check("#2: the decoy's aged delay does not open a fresh "
          "request for a different target",
          refused(lambda: n.supersede("kc", "secret-b",
                                      source_id=KEEPER, reason=WHY))
          and n.status("kc") == "quarantine")
    forged = copy.deepcopy(n.snapshot())
    forged["state"]["events"].append(
        ["supersede", "kc", "secret-b", "keeper", "keeper", WHY])
    blob = json.dumps(forged["state"], sort_keys=True,
                      allow_nan=False).encode()
    forged["sha256"] = hashlib.sha256(blob).hexdigest()
    check("#2: replay refuses the same swap written as history",
          refused(lambda: Nursery().rollback(forged)))
    fill_delay(n)
    check("#2: the target's own delay, honestly waited, opens it",
          n.supersede("kc", "secret-b", source_id=KEEPER,
                      reason=WHY) == "secret-b")
    snap = copy.deepcopy(n.snapshot())
    check("#2: the bound history replays exact",
          Nursery().rollback(snap) == snap["sha256"])


# -- #3: recusal follows a keeper contradiction across supersession -
@case
def inherited_contradiction_keeps_recusal():
    def build(with_contradiction):
        n = Nursery()
        n.observe("a1", "old", "old", "root-a", parents=(),
                  observed_at=1.0, vector=())
        n.observe("a2", "old", "old", "root-z", parents=(),
                  observed_at=1.0, vector=())
        # Amended (fix round 4): setup promote names a birth
        # root of "old" (root-a) -- promotion requires standing.
        assert n.promote("old", actor="root-a")["eligible"], \
            "setup: old promotes"
        n.observe("n1", "new", "new", "root-a", parents=(),
                  observed_at=1.0, vector=())
        if with_contradiction:
            n.contradict("old", "c1", "keeper doubts it",
                         source_id="keeper")
        supersede_as_keeper(n, "old", "new", "root-a")
        if with_contradiction:
            n.resolve("new", "c1", source_id="keeper",
                      disposition="false_alarm", reason=WHY)
        n.request_retirement("new", source_id=KEEPER, reason=WHY)
        return n

    n = build(True)
    out = n.retire("new", source_id="root-a", reason=WHY)
    check("#3: the keeper's contradiction, carried onto the "
          "successor and resolved there, still recuses her -- "
          "the root cannot execute on her request",
          out[0] == "retire_request"
          and n.status("new") != "retired")
    check("#3: the keeper executes on the root's standing "
          "request instead",
          n.retire("new", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("new") == "retired")

    # Replay judges the same: a snapshot in which the bypass
    # act (the root executing on the keeper's request, the
    # retire event transplanted from the twin history where no
    # contradiction ever stood) is refused at rollback.
    twin = build(False)
    twin.retire("new", source_id="root-a", reason=WHY)
    bypass = [e for e in twin.events
              if e[0] == "retire" and e[1] == "new"][-1]
    forged_n = build(True)
    forged = copy.deepcopy(forged_n.snapshot())
    forged["state"]["events"].append(list(bypass))
    blob = json.dumps(forged["state"], sort_keys=True,
                      allow_nan=False).encode()
    forged["sha256"] = hashlib.sha256(blob).hexdigest()
    check("#3: replay refuses the transplanted bypass retire",
          refused(lambda: Nursery().rollback(forged)))


# -- #5: the narrow door needs standing on the target too -----------
@case
def narrow_door_needs_target_standing():
    n = Nursery()
    n.observe("j1", "alice-junk", "alice-junk", "alice",
              parents=(), observed_at=1.0, vector=())
    n.observe("b1", "bob-draft", "bob-draft", "bob", parents=(),
              observed_at=1.0, vector=())
    n.observe("b2", "bob-new", "bob-new", "bob", parents=(),
              observed_at=1.0, vector=())
    n.observe("j2", "alice-new", "alice-new", "alice", parents=(),
              observed_at=1.0, vector=())
    out = n.supersede("alice-junk", "bob-draft", source_id="alice",
                      reason=WHY)
    check("#5: the door does not open onto another author's "
          "claim -- the call files a request only",
          isinstance(out, tuple) and out[0] == "supersede_request"
          and n.status("alice-junk") == "quarantine")
    check("#5: the target is untouched -- no supersedes entry "
          "poisoning its author's own door",
          n.associations["bob-draft"].supersedes == [])
    check("#5: the target's author keeps his own narrow door",
          n.supersede("bob-draft", "bob-new", source_id="bob",
                      reason=WHY) == "bob-new")
    check("#5: and the caller's door still opens onto her own "
          "claim", n.supersede("alice-junk", "alice-new",
                               source_id="alice", reason=WHY)
          == "alice-new")
    n.observe("j3", "alice-junk2", "alice-junk2", "alice",
              parents=(), observed_at=1.0, vector=())
    n.observe("s1", "shared-new", "shared-new", "alice",
              parents=(), observed_at=1.0, vector=())
    n.observe("s2", "shared-new", "shared-new", "carol",
              parents=(), observed_at=1.0, vector=())
    check("#5: an eligible fence root of the target also holds "
          "standing for the door",
          n.supersede("alice-junk2", "shared-new",
                      source_id="alice", reason=WHY) == "shared-new")


# -- Round 3 (the house call on Grok's break #4): standing on an --
# -- unpromoted claim belongs to its creators alone -- attachment --
# -- buys no fence standing, and a keeper-born claim's freeze -----
# -- survives a stranger's promotion of it. ------------------------

# -- #4a: attachment to an unpromoted claim buys no standing -------
@case
def r4a_attachment_buys_no_standing():
    n = Nursery()
    n.observe("d1", "draft", "draft", "alice", parents=(),
              observed_at=1.0, vector=())
    n.contradict("draft", "c1", "alice doubts her own draft",
                 source_id="alice")
    n.observe("m1", "draft", "draft", "mallory", parents=(),
              observed_at=1.0, vector=())
    n.observe("j1", "junk", "junk", "mallory", parents=(),
              observed_at=1.0, vector=())
    n.observe("n1", "alice-new", "alice-new", "alice", parents=(),
              observed_at=1.0, vector=())
    check("#4a: the attacher cannot file a supersession request "
          "on a claim she did not create",
          refused(lambda: n.request_supersession(
              "draft", "junk", source_id="mallory", reason=WHY)))
    check("#4a: the attacher's own supersede call is refused",
          refused(lambda: n.supersede("draft", "junk",
                                      source_id="mallory",
                                      reason=WHY)))
    check("#4a: and the keeper cannot execute a supersession "
          "for her -- no eligible root has asked",
          refused(lambda: n.supersede("draft", "junk",
                                      source_id=KEEPER, reason=WHY))
          and n.status("draft") != "superseded")
    req = n.retire("draft", source_id="mallory", reason=WHY)
    check("#4a: the attacher's retire call files a request only",
          req[0] == "retire_request"
          and n.status("draft") != "retired")
    check("#4a: the keeper cannot retire on the attacher's "
          "request -- she holds no fence standing to act on",
          refused(lambda: n.retire("draft", source_id=KEEPER,
                                   reason=WHY))
          and n.status("draft") != "retired")
    n.resolve("draft", "c1", source_id="alice",
              disposition="false_alarm")
    check("#4a: the birth author's narrow door survives the "
          "attachment -- she corrects her own unpromoted claim "
          "alone", n.supersede("draft", "alice-new",
                               source_id="alice", reason=WHY)
          == "alice-new" and n.status("draft") == "superseded")


# -- Probe A (Grok's verification of round 2): attachment buys ---
# -- no TARGET standing either --------------------------------------
@case
def probe_a_attachment_buys_no_target_standing():
    n = Nursery()
    n.observe("j1", "alice-junk", "alice-junk", "alice",
              parents=(), observed_at=1.0, vector=())
    n.observe("b1", "bob-draft", "bob-draft", "bob", parents=(),
              observed_at=1.0, vector=())
    n.observe("b2", "bob-new", "bob-new", "bob", parents=(),
              observed_at=1.0, vector=())
    # The two-call poisoning: alice attaches herself to bob's
    # claim, then walks her junk through the narrow door onto
    # it, riding the target standing the attachment bought.
    n.observe("a9", "bob-draft", "bob-draft", "alice",
              parents=(), observed_at=1.0, vector=())
    out = n.supersede("alice-junk", "bob-draft", source_id="alice",
                      reason=WHY)
    check("Probe A: the door does not open onto a claim the "
          "caller merely attached herself to -- the call files "
          "a request only", isinstance(out, tuple)
          and out[0] == "supersede_request"
          and n.status("alice-junk") == "quarantine")
    check("Probe A: the target is untouched -- no supersedes "
          "entry poisoning its author's own door",
          n.associations["bob-draft"].supersedes == [])
    check("Probe A: bob's own narrow door survives alice's "
          "attachment", n.supersede("bob-draft", "bob-new",
                                    source_id="bob", reason=WHY)
          == "bob-new")


# -- #4b: a keeper-born claim is promoted by the keeper alone ------
@case
def r4b_keeper_born_promotion_is_the_keepers_act():
    n = Nursery()
    n.observe("k1", "kc", "kc", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("s1", "kc", "kc", "stranger", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("kc", actor="stranger")
    check("#4b: a stranger's promote does not promote a "
          "keeper-born claim", out["eligible"] is False
          and n.status("kc") == "quarantine")
    out = n.promote("kc")
    check("#4b: nor does an unattributed promote",
          out["eligible"] is False
          and n.status("kc") == "quarantine")
    n.request_retirement("kc", source_id=KEEPER, reason=WHY)
    fill_delay(n)
    check("#4b: the keeper's path (c) survives the stranger's "
          "attachment -- no veto was handed over",
          n.retire("kc", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("kc") == "retired")
    snap = copy.deepcopy(n.snapshot())
    check("#4b: the history replays exact",
          Nursery().rollback(snap) == snap["sha256"])
    # The keeper's own promotion is hers to make, and it
    # re-roots the fence at promotion time, as the design
    # always ruled.
    n = Nursery()
    n.observe("k1", "kc", "kc", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("s1", "kc", "kc", "stranger", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("kc", actor="keeper")
    check("#4b: the keeper promotes her own claim",
          out["eligible"] is True and n.status("kc") == "working")
    n.request_retirement("kc", source_id=KEEPER, reason=WHY)
    fill_delay(n)
    check("#4b: after her promotion the fence reads the "
          "promotion-time roots -- path (c) is closed",
          refused(lambda: n.retire("kc", source_id=KEEPER,
                                   reason=WHY))
          and n.status("kc") == "working")


# -- Round 4: promotion requires standing (the house call, -------
# -- extended one hop: promotion is the act that converts ---------
# -- attachment into standing, so promotion requires standing) ----

@case
def promote_gate_attachment_converts_nothing():
    # Grok's round-3 break 1, first half: mallory attaches to
    # alice's draft and promotes it herself; the promotion
    # freezes her attachment into the fence, and the hijack
    # completes downstream. The gate must refuse the promote
    # itself: mallory is neither the keeper nor a birth root.
    n = Nursery()
    n.observe("d1", "draft", "draft", "alice", parents=(),
              observed_at=1.0, vector=())
    n.observe("m1", "draft", "draft", "mallory", parents=(),
              observed_at=1.0, vector=())
    n.observe("j1", "junk", "junk", "mallory", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("draft", actor="mallory")
    check("R4-promote: the attacher's promote refuses -- "
          "attachment is not standing", out["eligible"] is False
          and n.status("draft") == "quarantine"
          and ("promote", "draft") not in n.events)
    out = n.promote("draft")
    check("R4-promote: an unattributed promote refuses too -- "
          "it shows no standing", out["eligible"] is False
          and n.status("draft") == "quarantine"
          and ("promote", "draft") not in n.events)
    out = n.promote("draft", actor="carol")
    check("R4-promote: a third party who is no birth root "
          "refuses as well", out["eligible"] is False
          and n.status("draft") == "quarantine")
    check("R4-promote: the downstream hijack stays dead -- "
          "the attacher cannot file on the unpromoted draft",
          refused(lambda: n.request_supersession(
              "draft", "junk", source_id="mallory", reason=WHY)))
    out = n.promote("draft", actor="alice")
    check("R4-promote: the birth root promotes her own claim",
          out["eligible"] is True
          and n.status("draft") == "working")
    # The keeper's arm, on a fresh staging of the same shape.
    n = Nursery()
    n.observe("d1", "draft", "draft", "alice", parents=(),
              observed_at=1.0, vector=())
    n.observe("m1", "draft", "draft", "mallory", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("draft", actor="keeper")
    check("R4-promote: the keeper may promote another author's "
          "claim", out["eligible"] is True
          and n.status("draft") == "working")


@case
def probe_a_promotion_road_closed():
    # Grok's round-3 break 1, second half: Probe A reopened by
    # promotion. Alice attaches to bob_draft and promotes it;
    # the promotion freezes her attachment into bob's fence,
    # and her narrow-door supersede onto it then passes the
    # target-standing arm and poisons bob's claim. With the
    # promote refused, the whole road stays closed.
    n = Nursery()
    n.observe("j1", "alice-junk", "alice-junk", "alice",
              parents=(), observed_at=1.0, vector=())
    n.observe("b1", "bob-draft", "bob-draft", "bob", parents=(),
              observed_at=1.0, vector=())
    n.observe("b2", "bob-new", "bob-new", "bob", parents=(),
              observed_at=1.0, vector=())
    n.observe("a9", "bob-draft", "bob-draft", "alice",
              parents=(), observed_at=1.0, vector=())
    out = n.promote("bob-draft", actor="alice")
    check("Probe A/promote: the attacher cannot promote "
          "another author's claim -- promotion would freeze "
          "her attachment into standing",
          out["eligible"] is False
          and n.status("bob-draft") == "quarantine"
          and ("promote", "bob-draft") not in n.events)
    out = n.supersede("alice-junk", "bob-draft",
                      source_id="alice", reason=WHY)
    check("Probe A/promote: with the promotion refused, the "
          "narrow door stays shut -- the call files a request "
          "only", isinstance(out, tuple)
          and out[0] == "supersede_request"
          and n.status("alice-junk") == "quarantine")
    check("Probe A/promote: bob's claim is unpoisoned",
          n.associations["bob-draft"].supersedes == [])
    check("Probe A/promote: bob's own narrow door survives",
          n.supersede("bob-draft", "bob-new", source_id="bob",
                      reason=WHY) == "bob-new")


@case
def promote_gate_keeper_born_parents_none():
    # Grok's round-3 break 2: the keeper births a claim with
    # parents=None -- lineage undeclared, birth roots EMPTY,
    # so round 3's gate (which read birth roots == the
    # keeper's pair) never fires, and a stranger's promote
    # re-roots the fence and closes path (c). A keeper-sourced
    # parents=None birth counts as keeper-born: the claim is
    # the keeper's, and its fence population is the keeper
    # alone.
    n = Nursery()
    n.observe("k1", "kc", "kc", "keeper", parents=None,
              observed_at=1.0, vector=())
    n.observe("k2", "kc", "kc", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("s1", "kc", "kc", "stranger", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("kc", actor="stranger")
    check("R4-none: a stranger cannot promote a keeper-born "
          "claim whose birth declared no roots",
          out["eligible"] is False
          and n.status("kc") == "quarantine"
          and ("promote", "kc") not in n.events)
    out = n.promote("kc")
    check("R4-none: nor can an unattributed call",
          out["eligible"] is False
          and n.status("kc") == "quarantine"
          and ("promote", "kc") not in n.events)
    n.request_retirement("kc", source_id=KEEPER, reason=WHY)
    fill_delay(n)
    check("R4-none: the fence population stayed the keeper "
          "alone -- path (c) opens after the honest delay",
          n.retire("kc", source_id=KEEPER, reason=WHY)[0]
          == "retire" and n.status("kc") == "retired")
    snap = copy.deepcopy(n.snapshot())
    check("R4-none: the history replays exact",
          Nursery().rollback(snap) == snap["sha256"])
    # The keeper's own promotion of the claim is hers to make.
    n = Nursery()
    n.observe("k1", "kc", "kc", "keeper", parents=None,
              observed_at=1.0, vector=())
    n.observe("k2", "kc", "kc", "keeper", parents=(),
              observed_at=1.0, vector=())
    n.observe("s1", "kc", "kc", "stranger", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("kc", actor="keeper")
    check("R4-none: the keeper promotes her own claim",
          out["eligible"] is True
          and n.status("kc") == "working")


@case
def promote_gate_empty_birth_roots_keeper_alone():
    # The empty-birth-roots arm of the call, for a claim NOT
    # born to the keeper: a parents=None birth mints no root
    # for anyone -- not for its own source, and not for roots
    # that arrive later. Such a claim may be promoted by the
    # keeper alone.
    n = Nursery()
    n.observe("a1", "orphan", "orphan", "alice", parents=None,
              observed_at=1.0, vector=())
    n.observe("a2", "orphan", "orphan", "alice", parents=(),
              observed_at=1.0, vector=())
    n.observe("b1", "orphan", "orphan", "bob", parents=(),
              observed_at=1.0, vector=())
    out = n.promote("orphan", actor="alice")
    check("R4-empty: the birth's own source holds no root "
          "from a parents=None birth -- her promote refuses",
          out["eligible"] is False
          and n.status("orphan") == "quarantine"
          and ("promote", "orphan") not in n.events)
    out = n.promote("orphan", actor="bob")
    check("R4-empty: a later root is not a birth root -- "
          "refused", out["eligible"] is False
          and n.status("orphan") == "quarantine")
    out = n.promote("orphan")
    check("R4-empty: an unattributed promote refuses",
          out["eligible"] is False
          and n.status("orphan") == "quarantine")
    out = n.promote("orphan", actor="keeper")
    check("R4-empty: the keeper alone promotes a claim born "
          "without roots", out["eligible"] is True
          and n.status("orphan") == "working")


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
