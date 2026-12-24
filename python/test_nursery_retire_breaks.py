"""Breaks-first pins for Nursery joint 2, RETIREMENT (Dec 24, 2026).

Tests only, written against the design summary before any build:
retire() does not exist yet, so every case below is expected to fail
today, and to fail for that one reason. Which design sentence each
case pins, and where the design could not be pinned as written, is
in docs/claude-joint2-breaks-2026-12-24.md.

Exit codes, so that an absent feature and a broken test are never
the same result:
  0  every case passes: the feature is here and holds
  1  every case reached retire() and found it absent (today)
  2  anything else: a case failed on its merits, or its own set-up
     no longer stands

Each case builds its set-up on the existing Nursery and asserts it
with given() before it calls retire(). given() checks are fixtures,
not pins, and are not counted.

Two questions are open in the design and are not tested either way:
whether rank/retrieve exclude or flag a retired claim, and how the
ledger names what it retracts.

WITHDRAW if: anyone but the keeper or a direct key-holder retires a
claim; a retired claim changes status, takes evidence or doubt, or
is superseded; retiring frees a spent root or deletes anything; a
snapshot loses, invents or contradicts a retirement; or the act goes
unsigned in the transition log.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import Nursery

PASS = 0
CASES = []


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


def refused(call, *kinds):
    """True if the call is refused, False if it is accepted. Only
    the named refusal counts (ValueError unless given); a missing
    method or a crash is raised on, never read as a refusal."""
    try:
        call()
    except kinds or (ValueError,):
        return True
    return False


def refused_clean(n, call, *kinds):
    """Refused, and the refusal left no trace: state, events and
    transition log are all exactly as they were."""
    before = n.snapshot()
    return refused(call, *kinds) and n.snapshot() == before


def seeded(**vectors):
    """alpha on root-a + root-z, beta on root-b + root-c."""
    n = Nursery()
    for oid, claim, source in (("a1", "alpha", "root-a"),
                               ("a2", "alpha", "root-z"),
                               ("b1", "beta", "root-b"),
                               ("b2", "beta", "root-c")):
        n.observe(oid, claim, claim, source, parents=(),
                  observed_at=1.0, vector=vectors.get(claim, ()))
    return n


def working():
    n = seeded()
    given("alpha graduates", n.promote("alpha")["eligible"])
    return n


def rehashed(snapshot):
    """The snapshot with its hash recomputed over its state: a
    forger can always do this, so the state itself must refuse."""
    blob = json.dumps(snapshot["state"], sort_keys=True,
                      allow_nan=False).encode()
    snapshot["sha256"] = hashlib.sha256(blob).hexdigest()
    return snapshot


def carried(snapshot):
    return json.loads(json.dumps(snapshot))


WHY = "the instrument was miscalibrated"


# -- who may retire, and with what on the record -----------------------
@case
def reason_is_mandatory():
    n = seeded()
    for label, bad in (("empty", ""), ("blank", " \t\n"),
                       ("10001 chars", "x" * 10001),
                       ("None", None), ("a list", ["why"])):
        check(f"reason refused: {label}", refused_clean(
            n, lambda: n.retire("alpha", source_id="root-a",
                                reason=bad)))
    check("reason cannot be left out", refused_clean(
        n, lambda: n.retire("alpha", source_id="root-a"), TypeError))
    check("source cannot be left out", refused_clean(
        n, lambda: n.retire("alpha", reason=WHY), TypeError))
    n.retire("alpha", source_id="root-a", reason="x" * 10000)
    check("10000 chars is still a reason",
          n.status("alpha") == "retired")


@case
def stranger_is_refused():
    n = working()
    check("stranger refused, no trace", refused_clean(
        n, lambda: n.retire("alpha", source_id="stranger",
                            reason=WHY)))
    check("claim still working", n.status("alpha") == "working")
    n.retire("alpha", source_id="keeper", reason=WHY)
    check("the same act by the keeper stands",
          n.status("alpha") == "retired")


@case
def rival_cannot_clear_a_margin():
    # beta sits inside alpha's margin, so beta's author gains from
    # alpha's removal -- and holds no root of alpha.
    n = seeded(alpha=(1.0, 0.0), beta=(0.99, 0.14))
    given("beta is blocked by alpha's margin", any(
        "Hopfield margin" in r
        for r in n.promotion_check("beta")["reasons"]))
    for rival in ("root-b", "root-c"):
        check(f"rival author {rival} refused, no trace", refused_clean(
            n, lambda: n.retire("alpha", source_id=rival, reason=WHY)))
    check("the margin still blocks beta",
          not n.promotion_check("beta")["eligible"])


@case
def authority_needs_a_direct_key():
    # α and ΑΙ meet only through ᾳ, which stands on another claim.
    # A bridge counts witnesses; it hands nobody a claim.
    n = Nursery()
    n.observe("o1", "sky", "x", "α", parents=())
    n.observe("o2", "sea", "x", "ᾳ", parents=())
    check("bridged spelling refused, no trace", refused_clean(
        n, lambda: n.retire("sky", source_id="ΑΙ", reason=WHY)))
    n.retire("sky", source_id="ᾳ", reason=WHY)
    check("directly shared key accepted", n.status("sky") == "retired")
    n = seeded()
    n.retire(" ALPHA ", source_id="ROOT-Z", reason=WHY)
    check("any one root of the claim may retire it, in any spelling",
          n.status("alpha") == "retired")


@case
def unknown_claim_is_refused():
    n = seeded()
    check("unknown claim refused, no trace, none created",
          refused_clean(n, lambda: n.retire(
              "never-seen", source_id="keeper", reason=WHY),
              ValueError, KeyError))


@case
def double_retire_is_refused():
    n = seeded()
    n.retire("alpha", source_id="root-a", reason=WHY)
    for actor in ("root-a", "root-z", "keeper"):
        check(f"second retire by {actor} refused, no trace",
              refused_clean(n, lambda: n.retire(
                  "alpha", source_id=actor, reason="another reason")))
    check("the first reason stands",
          n.associations["alpha"].retired_reason == WHY)


@case
def retire_after_supersede_is_refused():
    n = seeded()
    n.supersede("alpha", "beta", source_id="root-a", reason="restated")
    for actor in ("root-a", "keeper"):
        check(f"retiring a tombstone refused to {actor}, no trace",
              refused_clean(n, lambda: n.retire(
                  "alpha", source_id=actor, reason=WHY)))
    check("the tombstone still points at its head",
          n.canonical_head("alpha") == "beta")


# -- terminal: nothing moves a retired claim ---------------------------
@case
def promotion_is_closed():
    n = seeded()
    given("alpha is eligible", n.promotion_check("alpha")["eligible"])
    n.retire("alpha", source_id="root-a", reason=WHY)
    before = n.snapshot()
    result = n.promote("alpha", actor="keeper", reason="try again")
    check("promote reports ineligible", result["eligible"] is False)
    check("the check names the status", result["status"] == "retired")
    check("the retirement reason is shown",
          any(WHY in r for r in result["reasons"]))
    check("a refused promote leaves no trace", n.snapshot() == before)


@case
def observation_is_closed():
    for n in (seeded(), working()):
        was = n.status("alpha")
        n.retire("alpha", source_id="root-a", reason=WHY)
        for source in ("root-new", "root-a", "keeper"):
            check(f"retired from {was}: observe by {source} refused, "
                  "no trace", refused_clean(n, lambda: n.observe(
                      "a9", "alpha", "alpha", source, parents=(),
                      observed_at=9.0)))


@case
def contradiction_is_closed():
    n = working()
    n.retire("alpha", source_id="root-a", reason=WHY)
    for source in ("stranger", "keeper"):
        check(f"contradict by {source} refused, no trace",
              refused_clean(n, lambda: n.contradict(
                  "alpha", "c1", "doubt", source_id=source)))


@case
def resolution_is_closed():
    n = working()
    n.contradict("alpha", "c1", "doubt", source_id="root-q")
    given("alpha is disputed", n.status("alpha") == "disputed")
    doubts = copy.deepcopy(n.associations["alpha"].contradictions)
    n.retire("alpha", source_id="keeper", reason=WHY)
    for source, how in (("root-q", "false_alarm"),
                        ("keeper", "false_alarm"),
                        ("keeper", "sustained")):
        check(f"resolve {how} by {source} refused, no trace",
              refused_clean(n, lambda: n.resolve(
                  "alpha", "c1", source_id=source, disposition=how)))
    check("the standing doubt is still readable",
          n.associations["alpha"].contradictions == doubts)


@case
def supersession_is_closed_on_both_sides():
    n = seeded()
    n.retire("alpha", source_id="root-a", reason=WHY)
    check("retired claim cannot be superseded", refused_clean(
        n, lambda: n.supersede("alpha", "beta", source_id="keeper",
                               reason="restated")))
    check("nothing is superseded into a retired claim", refused_clean(
        n, lambda: n.supersede("beta", "alpha", source_id="keeper",
                               reason="restated")))


@case
def margins_never_demote_it():
    def rival_arrives(n):
        for oid, source in (("b1", "root-b"), ("b2", "root-c")):
            n.observe(oid, "beta", "beta", source, parents=(),
                      observed_at=2.0, vector=(1.0, 0.0))

    def alone():
        n = Nursery()
        for oid, source in (("a1", "root-a"), ("a2", "root-z")):
            n.observe(oid, "alpha", "alpha", source, parents=(),
                      vector=(1.0, 0.0))
        given("alpha graduates", n.promote("alpha")["eligible"])
        return n

    twin = alone()
    rival_arrives(twin)
    given("a live twin is margin-demoted",
          twin.status("alpha") == "quarantine"
          and twin.associations["alpha"].margin_demoted)
    n = alone()
    n.retire("alpha", source_id="root-a", reason=WHY)
    held = copy.deepcopy(n.associations["alpha"])
    rival_arrives(n)
    check("an arriving rival changes nothing on a retired claim",
          n.associations["alpha"] == held)
    check("no margin event names it", not any(
        e[0] == "demote_margin" and e[1] == "alpha" for e in n.events))


@case
def margins_never_restore_it():
    def demoted():
        n = Nursery()
        for oid, source in (("a1", "root-a"), ("a2", "root-z")):
            n.observe(oid, "alpha", "alpha", source, parents=(),
                      vector=(1.0, 0.0))
        given("alpha graduates", n.promote("alpha")["eligible"])
        n.observe("g1", "gamma", "gamma", "root-g", parents=(),
                  vector=(0.0, 1.0))
        n.observe("b1", "beta", "beta", "root-b", parents=(),
                  vector=(1.0, 0.0))
        given("alpha is margin-demoted",
              n.associations["alpha"].margin_demoted)
        return n

    def rival_leaves(n):
        n.supersede("beta", "gamma", source_id="root-b",
                    reason="restated")

    twin = demoted()
    rival_leaves(twin)
    given("a live twin is restored", twin.status("alpha") == "working")
    n = demoted()
    n.retire("alpha", source_id="root-a", reason=WHY)
    held = copy.deepcopy(n.associations["alpha"])
    rival_leaves(n)
    check("returning separation does not raise a retired claim",
          n.associations["alpha"] == held
          and n.status("alpha") == "retired")
    check("no margin event restores it", not any(
        e[0] == "restore_margin" and e[1] == "alpha"
        for e in n.events))


# -- nothing deleted, nothing refunded ---------------------------------
@case
def nothing_is_deleted():
    n = working()
    n.contradict("alpha", "c1", "doubt", source_id="root-q")
    observations = copy.deepcopy(n.observations)
    events, log = list(n.events), n.transitions()
    old = copy.deepcopy(n.associations["alpha"])
    n.retire("alpha", source_id="root-a", reason=WHY)
    now = n.associations["alpha"]
    check("every observation stands", n.observations == observations)
    check("the claim keeps its observations, doubts and counts",
          (now.observation_ids, now.contradictions, now.promotions,
           now.demotions) == (old.observation_ids, old.contradictions,
                              old.promotions, old.demotions))
    check("earlier events are untouched",
          n.events[:len(events)] == events)
    check("earlier log entries are untouched",
          n.transitions()[:len(log)] == log)


@case
def spent_roots_stay_spent():
    n = working()
    spent = n.associations["alpha"].consumed_roots
    shown = n.promotion_check("alpha")["consumed_roots"]
    given("graduating spent both roots", shown == ["root-a", "root-z"])
    n.retire("alpha", source_id="root-a", reason=WHY)
    check("spent roots survive retirement",
          n.associations["alpha"].consumed_roots == spent)
    result = n.promotion_check("alpha")
    check("the check still shows them spent, none fresh",
          result["consumed_roots"] == shown
          and result["fresh_roots"] == [])
    m = Nursery()
    m.rollback(carried(n.snapshot()))
    check("and they are still spent after rollback",
          m.associations["alpha"].consumed_roots == spent)


# -- the record --------------------------------------------------------
@case
def the_act_is_one_event_and_a_stored_reason():
    n = seeded()
    given("no retirement yet",
          not any(e[0] == "retire" for e in n.events))
    n.retire("alpha", source_id="root-a", reason=WHY)
    acts = [e for e in n.events if e[0] == "retire"]
    check("exactly one retire event, naming the claim",
          len(acts) == 1 and "alpha" in acts[0][1:])
    check("the reason is stored on the association",
          n.associations["alpha"].retired_reason == WHY)
    check("the other claim is not retired", n.status("beta")
          == "quarantine" and not n.associations["beta"].retired_reason)


@case
def the_transition_log_signs_it():
    n = working()
    version = n.transitions("alpha")[-1]["version"]
    n.retire("alpha", source_id="ROOT-A", reason=WHY)
    entries = [e for e in n.transitions() if e["kind"] == "retire"]
    check("exactly one retire entry", len(entries) == 1)
    check("it names the claim", entries[0]["claim_key"] == "alpha")
    check("it names the actor, folded as every label is",
          entries[0]["actor"] == "root-a")
    check("it carries the reason", entries[0]["reason"] == WHY)
    check("it takes the claim's next version",
          entries[0]["version"] == version + 1)


# -- snapshot, rollback, replay ----------------------------------------
def retired_nursery():
    n = working()
    n.contradict("alpha", "c1", "doubt", source_id="root-q")
    n.retire("alpha", source_id="keeper", reason=WHY)
    return n


@case
def a_retired_claim_round_trips():
    n = retired_nursery()
    snap = carried(n.snapshot())
    m = Nursery()
    check("rollback into a fresh nursery returns the same hash",
          m.rollback(copy.deepcopy(snap)) == snap["sha256"])
    check("the whole snapshot is reproduced", m.snapshot() == snap)
    check("status and reason survive", m.status("alpha") == "retired"
          and m.associations["alpha"].retired_reason == WHY)
    check("the signed entry survives",
          [e["kind"] for e in m.transitions("alpha")][-1] == "retire")
    check("it is still terminal", refused_clean(
        m, lambda: m.retire("alpha", source_id="keeper", reason=WHY))
        and refused_clean(m, lambda: m.observe(
            "a9", "alpha", "alpha", "root-new", parents=(),
            observed_at=9.0)))


@case
def replay_refuses_a_forged_history():
    n = retired_nursery()
    honest = carried(n.snapshot())
    acts = [i for i, e in enumerate(honest["state"]["events"])
            if e[0] == "retire"]
    check("the honest snapshot holds one retire event", len(acts) == 1)
    at = acts[0]
    target = Nursery()
    target.rollback(copy.deepcopy(honest))

    def forged(edit):
        snap = copy.deepcopy(honest)
        edit(snap["state"])
        return refused_clean(
            target, lambda: target.rollback(rehashed(snap)))

    def revive(state):
        state["associations"]["alpha"].update(
            status="disputed", disputed_from="working",
            retired_reason="")

    check("a retired status whose event was erased is refused",
          forged(lambda s: s["events"].pop(at)))
    check("a retire event whose claim was revived is refused",
          forged(revive))
    check("a claim retired twice in history is refused",
          forged(lambda s: s["events"].insert(at, s["events"][at])))
    check("a promote event after retirement is refused",
          forged(lambda s: s["events"].append(["promote", "alpha"])))
    check("a doubt recorded after retirement is refused", forged(
        lambda s: (s["events"].append(
            ["contradict", "alpha", "c2", "root-q", "root-q"]),
            s["associations"]["alpha"]["contradictions"].update(
                c2={"reason": "late", "source_id": "root-q",
                    "source_keys": ["root-q", "root-q"]}))))
    check("a retired claim with a blank reason is refused",
          forged(lambda s: s["associations"]["alpha"].update(
              retired_reason=" ")))
    check("a retired claim with no reason key is refused",
          forged(lambda s: s["associations"]["alpha"].pop(
              "retired_reason")))
    check("a reason of the wrong type is refused, not crashed on",
          forged(lambda s: s["associations"]["alpha"].update(
              retired_reason=["why"])))
    check("the honest snapshot still loads after all of that",
          target.rollback(copy.deepcopy(honest)) == honest["sha256"])


@case
def replay_refuses_a_revival():
    # The strongest forgery: history says retired, then promoted, and
    # every count agrees with it. Only "nothing promotes a retired
    # claim", asked inside replay, can refuse this one.
    n = seeded()
    given("alpha is eligible", n.promotion_check("alpha")["eligible"])
    n.retire("alpha", source_id="root-a", reason=WHY)
    honest = carried(n.snapshot())
    target = Nursery()
    for label, reason in (("its reason wiped", ""),
                          ("its reason still worn", WHY)):
        snap = copy.deepcopy(honest)
        snap["state"]["events"].append(["promote", "alpha"])
        snap["state"]["associations"]["alpha"].update(
            status="working", promotions=1, retired_reason=reason,
            consumed_roots=[["root-a", "root-a"], ["root-z", "root-z"]])
        check(f"a retired claim promoted back to working, {label}, is "
              "refused", refused_clean(
                  target, lambda: target.rollback(rehashed(snap))))
    check("the honest snapshot loads",
          target.rollback(copy.deepcopy(honest)) == honest["sha256"])


@case
def replay_refuses_life_after_retirement():
    # Self-consistent forgeries again: evidence that arrives after
    # the retirement, and a retired claim turned into a tombstone.
    n = seeded()
    n.retire("alpha", source_id="root-a", reason=WHY)
    honest = carried(n.snapshot())
    target = Nursery()

    def forged(edit):
        snap = copy.deepcopy(honest)
        edit(snap["state"])
        return refused_clean(
            target, lambda: target.rollback(rehashed(snap)))

    def late_evidence(state):
        state["observations"]["a9"] = dict(
            state["observations"]["a1"], source_id="root-new",
            source_keys=["root-new", "root-new"],
            roots=[["root-new", "root-new"]], observed_at=9.0)
        state["associations"]["alpha"]["observation_ids"].append("a9")
        state["events"].append(["observe", "a9", "alpha", "root-new"])

    def superseded(reason):
        def edit(state):
            state["associations"]["alpha"].update(
                status="superseded", superseded_by="beta",
                retired_reason=reason)
            state["associations"]["beta"]["supersedes"] = ["alpha"]
            state["events"].append(["supersede", "alpha", "beta",
                                    "keeper", "keeper", "restated"])
        return edit

    check("an observation recorded after retirement is refused",
          forged(late_evidence))
    check("a supersession after retirement is refused, its reason "
          "wiped", forged(superseded("")))
    check("a supersession after retirement is refused, its reason "
          "still worn", forged(superseded(WHY)))
    check("the honest snapshot loads",
          target.rollback(copy.deepcopy(honest)) == honest["sha256"])


# Written by main 17f4ec8, before this joint, and frozen here so that
# no later build can rewrite what a pre-joint snapshot looks like:
# alpha working, delta disputed, old superseded by head.
PRE_JOINT = json.loads(
    '{"sha256":"c5efe2a640a36efba4d938a5583ef550cb808f8236d2f864d6ab0ce'
    'ec2a3cf2b","state":{"associations":{"alpha":{"consumed_roots":[["r'
    'oot-a","root-a"],["root-z","root-z"]],"contradictions":{},"demotio'
    'ns":0,"disputed_from":"","margin_demoted":false,"observation_ids":'
    '["a1","a2"],"promotions":1,"status":"working","superseded_by":"","'
    'supersedes":[]},"delta":{"consumed_roots":[],"contradictions":{"c1'
    '":{"reason":"a witness recanted","source_id":"root-q","source_keys'
    '":["root-q","root-q"]}},"demotions":0,"disputed_from":"quarantine"'
    ',"margin_demoted":false,"observation_ids":["d1"],"promotions":0,"s'
    'tatus":"disputed","superseded_by":"","supersedes":[]},"head":{"con'
    'sumed_roots":[],"contradictions":{},"demotions":0,"disputed_from":'
    '"","margin_demoted":false,"observation_ids":["h1"],"promotions":0,'
    '"status":"quarantine","superseded_by":"","supersedes":["old"]},"ol'
    'd":{"consumed_roots":[],"contradictions":{},"demotions":0,"dispute'
    'd_from":"","margin_demoted":false,"observation_ids":["o1"],"promot'
    'ions":0,"status":"superseded","superseded_by":"head","supersedes":'
    '[]}},"config":{"alpha":0.5,"beta":8.0,"decay":0.5,"edge_cap":1.0,"'
    'fan_strength":2.0,"margin_threshold":0.05,"min_roots":2,"noise":0.'
    '4,"oja_eta":0.1,"tau":0.0},"edge_sources":[],"edges":[],"events":['
    '["observe","a1","alpha","root-a"],["observe","a2","alpha","root-z"'
    '],["promote","alpha"],["observe","d1","delta","root-d"],["contradi'
    'ct","delta","c1","root-q","root-q"],["observe","o1","old","root-o"'
    '],["observe","h1","head","root-h"],["supersede","old","head","root'
    '-o","root-o","restated"]],"observations":{"a1":{"claim_key":"alpha'
    '","content":"a","cues":[],"independent":false,"observed_at":0.0,"p'
    'arents":[],"roots":[["root-a","root-a"]],"source_id":"root-a","sou'
    'rce_keys":["root-a","root-a"],"vector":[1.0,0.0]},"a2":{"claim_key'
    '":"alpha","content":"a","cues":[],"independent":false,"observed_at'
    '":0.0,"parents":[],"roots":[["root-z","root-z"]],"source_id":"root'
    '-z","source_keys":["root-z","root-z"],"vector":[1.0,0.0]},"d1":{"c'
    'laim_key":"delta","content":"d","cues":[],"independent":false,"obs'
    'erved_at":0.0,"parents":[],"roots":[["root-d","root-d"]],"source_i'
    'd":"root-d","source_keys":["root-d","root-d"],"vector":[]},"h1":{"'
    'claim_key":"head","content":"h","cues":[],"independent":false,"obs'
    'erved_at":0.0,"parents":[],"roots":[["root-h","root-h"]],"source_i'
    'd":"root-h","source_keys":["root-h","root-h"],"vector":[]},"o1":{"'
    'claim_key":"old","content":"o","cues":[],"independent":false,"obse'
    'rved_at":0.0,"parents":[],"roots":[["root-o","root-o"]],"source_id'
    '":"root-o","source_keys":["root-o","root-o"],"vector":[]}},"retrie'
    'vals":0,"version":8},"transition_log":[{"actor":"keeper","claim_ke'
    'y":"alpha","kind":"promote","reason":"two roots","seq":1,"version"'
    ':1},{"actor":"root-q","claim_key":"delta","kind":"contradict","rea'
    'son":"a witness recanted","seq":2,"version":1},{"actor":"root-o","'
    'claim_key":"old","kind":"supersede","reason":"restated","seq":3,"v'
    'ersion":1}]}'
)


@case
def a_pre_joint_snapshot_still_loads():
    given("the fixture predates the joint", not any(
        "retired_reason" in a
        for a in PRE_JOINT["state"]["associations"].values()))
    n = Nursery()
    n.rollback(copy.deepcopy(PRE_JOINT))
    given("its statuses come back", [n.status(k) for k in (
        "alpha", "delta", "old", "head")] == [
        "working", "disputed", "superseded", "quarantine"])
    n.retire("alpha", source_id="root-a", reason=WHY)
    check("a claim from before the joint can be retired",
          n.status("alpha") == "retired"
          and n.associations["alpha"].retired_reason == WHY)
    check("no other claim gains a reason", not any(
        n.associations[k].retired_reason
        for k in ("delta", "old", "head")))
    m = Nursery()
    snap = carried(n.snapshot())
    check("and the result round-trips",
          m.rollback(copy.deepcopy(snap)) == snap["sha256"])


def main():
    absent, broken = [], []
    for fn in CASES:
        try:
            fn()
        except AttributeError as exc:
            if exc.name == "retire" and isinstance(exc.obj, Nursery):
                absent.append(fn.__name__)
                print(f"ABSENT {fn.__name__}: Nursery.retire() does "
                      "not exist")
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
            print("NOT AS EXPECTED: some cases never reached retire()")
            return 2
        print(f"FEATURE ABSENT: all {len(CASES)} cases reached "
              f"retire() and stopped there ({PASS} checks passed)")
        return 1
    print(f"test_nursery_retire_breaks ALL PASS ({PASS} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
