# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Breaks-first pins for Nursery joint 2, RETIREMENT (Dec 24, 2026).

Tests only, written before any build: retire() does not exist yet,
so every case below is expected to fail today, and to fail for that
one reason. Written against the design summary, then amended the same
day by the design checks. Which sentence or ruling each case pins, and
what could not be pinned as written, is in
docs/claude-joint2-breaks-2026-12-24.md.

THE AUTHORITY RULE PINNED HERE: the keeper retires a claim, or all of
its roots together do. One root of several records its own withdrawal
and nothing more. Observing a claim never buys the power to end it.

NAMES THIS FILE HAD TO INVENT. The rulings ask for behaviour with no
method named for it. Each invented name sits in one function under
"placeholders" below, and that is the one place to change it.

Exit codes, so that an absent feature and a broken test are never
the same result:
  0  every case passes: the feature is here and holds
  1  every case reached retire() and found it absent (today)
  2  anything else: a case failed on its merits, or its own set-up
     no longer stands

Each case builds its set-up on the existing Nursery and asserts it
with given() before it calls retire(). given() checks are fixtures,
not pins, and are not counted.

WITHDRAW if: anyone but the keeper, or all of a claim's roots
together, retires it; a retired claim is served, or vanishes without
being counted; its sources graduate the same content under a new
name; a retired claim changes status, takes evidence or doubt, or
is superseded; retiring frees a spent root or deletes anything; a
snapshot loses, invents or contradicts a retirement; or the act goes
unsigned in the transition log.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nursery
from nursery import Association, Nursery, migrate_legacy_snapshot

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
    # Amended (fix round 4): setup promotes in this file name
    # the claim's birth root -- promotion requires standing,
    # and an unattributed setup call no longer promotes.
    given("alpha graduates",
          n.promote("alpha", actor="root-a")["eligible"])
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


def retire_as_keeper(n, claim, root, reason=WHY):
    """Execute a retirement the settled way (design section 2,
    path a): an eligible root's standing request, then the
    keeper's act. The harness as written called retire() with the
    keeper alone, encoding the rule the design superseded before
    the build; amended 2026-12-24 -- see
    docs/joint2-build-notes-2026-12-24.md."""
    n.request_retirement(claim, source_id=root, reason=reason)
    return n.retire(claim, source_id="keeper", reason=reason)


# -- placeholders: behaviour the rulings require, names they do not ---
# Each touches n.retire first, so an absent feature is reported as the
# absent feature and never as a missing placeholder.
def rests_on(n, dependent, base):
    """Declare that one claim rests on another. NOTHING ON MAIN CAN
    SAY THIS: observe() refuses a parent from another claim."""
    n.retire
    n.rest_on(dependent, base, source_id="keeper")


def audited(n, claim):
    """The explicit audit path: {"status", "retired_reason",
    "contradictions": {id: {"standing": ...}}}."""
    n.retire
    return n.audit(claim)


def excluded_count(found):
    """retrieve() already returns a dict; the count rides in it."""
    return found["excluded_retired"]


def retrieve_hits(found):
    return found["retired_hits"]


def observe_hits(observation):
    return observation.retired_hits


MOOT = "moot-by-retirement"


def served(found):
    return [row["claim_key"] for row in found["ranked"]]


def ranked(n, **kw):
    return [row["claim_key"] for row in n.rank((), now=9.0, **kw)]


def restored(n):
    """A fresh Nursery that loaded n's snapshot, itself reproduced."""
    snap = carried(n.snapshot())
    m = Nursery()
    given("the hash comes back",
          m.rollback(copy.deepcopy(snap)) == snap["sha256"])
    given("the snapshot comes back whole", m.snapshot() == snap)
    return m


def migrated(snapshot):
    return migrate_legacy_snapshot(copy.deepcopy(snapshot))[0]


# -- who may retire, and with what on the record -----------------------
@case
def reason_is_mandatory():
    n = seeded()
    for label, bad in (("empty", ""), ("blank", " \t\n"),
                       ("10001 chars", "x" * 10001),
                       ("None", None), ("a list", ["why"])):
        check(f"reason refused: {label}", refused_clean(
            n, lambda: n.retire("alpha", source_id="keeper",
                                reason=bad)))
    check("reason cannot be left out", refused_clean(
        n, lambda: n.retire("alpha", source_id="keeper"), TypeError))
    check("source cannot be left out", refused_clean(
        n, lambda: n.retire("alpha", reason=WHY), TypeError))
    retire_as_keeper(n, "alpha", "root-a", reason="x" * 10000)
    check("10000 chars is still a reason",
          n.status("alpha") == "retired")


@case
def stranger_is_refused():
    n = working()
    check("stranger refused, no trace", refused_clean(
        n, lambda: n.retire("alpha", source_id="stranger",
                            reason=WHY)))
    check("claim still working", n.status("alpha") == "working")
    retire_as_keeper(n, "alpha", "root-a")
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
    n.observe("a3", "alpha", "alpha", "root-b", parents=(),
              observed_at=2.0, vector=(1.0, 0.0))
    refused(lambda: n.retire("alpha", source_id="root-b", reason=WHY))
    check("nor after observing the claim to become one of its roots",
          n.status("alpha") == "quarantine")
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
    # Amended to the settled design: the directly shared key is
    # what files the root group's request; the keeper executes on
    # it (path a). The bare-key identity is the pin.
    req = n.retire("sky", source_id="ᾳ", reason=WHY)
    check("a directly shared key files the root's request",
          req[0] == "retire_request" and req[2] == "αι"
          and req[3] == "α" and n.status("sky") == "quarantine")
    n.retire("sky", source_id="keeper", reason=WHY)
    check("and the keeper executes on it (path a)",
          n.status("sky") == "retired")
    # Two hops, on one claim: ΑΙ shares a key with ᾳ and ᾳ with α.
    # The three count as one root, but ΑΙ is not α, so "all roots
    # together" is not an act ΑΙ can perform by itself.
    n = Nursery()
    n.observe("o1", "sky", "x", "α", parents=())
    n.observe("o2", "sky", "x", "ᾳ", parents=())
    given("the spellings count as one root",
          len(n.roots_for("sky")) == 1)
    refused(lambda: n.retire("sky", source_id="ΑΙ", reason=WHY))
    check("a caller two hops from one root does not retire the claim",
          n.status("sky") == "quarantine")


@case
def unknown_claim_is_refused():
    n = seeded()
    check("unknown claim refused, no trace, none created",
          refused_clean(n, lambda: n.retire(
              "never-seen", source_id="keeper", reason=WHY),
              ValueError, KeyError))


@case
def a_retry_is_idempotent_and_a_conflict_is_refused():
    n = seeded()
    receipt = retire_as_keeper(n, "alpha", "root-a")
    check("retiring returns a receipt", receipt is not None)
    before = n.snapshot()
    check("same actor, same reason: the original receipt again",
          n.retire("alpha", source_id="keeper", reason=WHY) == receipt)
    check("in any spelling the labels fold to",
          n.retire(" ALPHA ", source_id="KEEPER", reason=WHY)
          == receipt)
    check("and the retries wrote nothing", n.snapshot() == before)
    for label, actor, reason in (
            ("another reason", "keeper", "another reason"),
            ("another actor", "root-a", WHY),
            ("a stranger quoting the reason", "stranger", WHY),
            ("another actor and reason", "root-z", "another reason")):
        check(f"{label} is refused as a conflict, no trace",
              refused_clean(n, lambda: n.retire(
                  "alpha", source_id=actor, reason=reason)))
    check("a blank reason is no retry", refused_clean(
        n, lambda: n.retire("alpha", source_id="keeper", reason=" ")))
    check("the first reason stands",
          n.associations["alpha"].retired_reason == WHY)


@case
def one_root_of_many_only_withdraws():
    n = seeded()
    log = len(n.transitions("alpha"))
    n.retire("alpha", source_id="root-a", reason=WHY)
    check("one of two roots does not retire the claim",
          n.status("alpha") == "quarantine")
    signed = n.transitions("alpha")[log:]
    check("its withdrawal is on the record, signed and explained",
          len(signed) == 1 and signed[0]["actor"] == "root-a"
          and signed[0]["reason"] == WHY)
    check("the claim carries no retirement reason",
          not n.associations["alpha"].retired_reason)
    check("and is still served", "alpha" in ranked(n))
    refused(lambda: n.retire("alpha", source_id="ROOT-A", reason=WHY))
    refused(lambda: n.retire("alpha", source_id="root-a",
                             reason="asked again, louder"))
    check("one root asking three times is still one root",
          n.status("alpha") == "quarantine")
    check("the other claim is untouched",
          n.transitions("beta") == [] and n.status("beta")
          == "quarantine")


@case
def all_roots_together_retire():
    # Amended (fix round 3, the house call on Grok's break #4):
    # as first staged this ran on the unpromoted claim, where
    # the second root's standing came from its later observe().
    # The call rules that attachment buys no fence standing --
    # an unpromoted claim's fence reads its birth roots alone --
    # so "all roots together" is staged here on the promoted
    # claim, over the promotion-time roots path (b) speaks of.
    # The substance is unchanged: one root alone cannot retire;
    # all of them together can.
    n = working()
    n.retire("alpha", source_id="root-a", reason=WHY)
    n = restored(n)
    check("a lone withdrawal survives rollback as one",
          n.status("alpha") == "working")
    n.retire("alpha", source_id="root-z", reason=WHY)
    check("the last root to withdraw retires the claim",
          n.status("alpha") == "retired"
          and n.associations["alpha"].retired_reason == WHY)
    check("and that round-trips",
          restored(n).status("alpha") == "retired")
    n = Nursery()
    n.observe("o1", "solo", "solo", "root-s", parents=())
    # Amended: section 2(b) executes only with at least two
    # distinct eligible roots; a sole root's act files its
    # request and the keeper executes on it (path a).
    req = n.retire("solo", source_id="root-s", reason=WHY)
    check("a sole root's act files its request",
          req[0] == "retire_request"
          and n.status("solo") == "quarantine")
    n.retire("solo", source_id="keeper", reason=WHY)
    check("the keeper executes on the sole root's request",
          n.status("solo") == "retired")


@case
def attaching_as_a_root_buys_nothing():
    # The two-call assassination: observe the target as an origin,
    # then retire it as "a root". A refusal and a withdrawal that
    # changes nothing are both accepted here; a retirement is not.
    def solo():
        n = Nursery()
        n.observe("a1", "alpha", "alpha", "root-a", parents=())
        return n

    for label, make in (("quarantined", seeded), ("working", working),
                        ("single-root", solo)):
        n = make()
        was = n.status("alpha")
        for i, source in enumerate(("killer", "killer-2", "killer-3")):
            n.observe(f"k{i}", "alpha", "alpha", source, parents=(),
                      observed_at=2.0)
        for source in ("killer", "killer-2", "killer-3"):
            refused(lambda: n.retire("alpha", source_id=source,
                                     reason="hostile"))
        check(f"{label}: three attached roots cannot retire it",
              n.status("alpha") == was)
        check(f"{label}: it is still served", "alpha" in ranked(n))
        check(f"{label}: nor after rollback",
              restored(n).status("alpha") == was)
        retire_as_keeper(n, "alpha", "root-a")
        check(f"{label}: the keeper still can, on a root's request",
              n.status("alpha") == "retired")


@case
def retire_after_supersede_is_refused():
    n = seeded()
    # Amended for the supersede fence (Dec 25, 2026): the
    # supersession itself now travels the fence -- root-a's
    # request, the keeper's execution. The pin's substance (a
    # tombstone retires for no one) is unchanged.
    n.request_supersession("alpha", "beta", source_id="root-a",
                           reason="restated")
    n.supersede("alpha", "beta", source_id="keeper",
                reason="restated")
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
    retire_as_keeper(n, "alpha", "root-a")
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
        retire_as_keeper(n, "alpha", "root-a")
        for source in ("root-new", "root-a", "keeper"):
            check(f"retired from {was}: observe by {source} refused, "
                  "no trace", refused_clean(n, lambda: n.observe(
                      "a9", "alpha", "alpha", source, parents=(),
                      observed_at=9.0)))


@case
def contradiction_is_closed():
    n = working()
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
        given("alpha graduates",
              n.promote("alpha", actor="root-a")["eligible"])
        return n

    twin = alone()
    rival_arrives(twin)
    given("a live twin is margin-demoted",
          twin.status("alpha") == "quarantine"
          and twin.associations["alpha"].margin_demoted)
    n = alone()
    retire_as_keeper(n, "alpha", "root-a")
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
        given("alpha graduates",
              n.promote("alpha", actor="root-a")["eligible"])
        n.observe("g1", "gamma", "gamma", "root-g", parents=(),
                  vector=(0.0, 1.0))
        n.observe("b1", "beta", "beta", "root-b", parents=(),
                  vector=(1.0, 0.0))
        given("alpha is margin-demoted",
              n.associations["alpha"].margin_demoted)
        return n

    def rival_leaves(n):
        # Amended Dec 25, 2026 (fix round 2, Grok break #5):
        # beta's author holds no standing on gamma, so the
        # rival's exit travels the fence (request + keeper)
        # instead of the narrow door; the case's substance --
        # the rival leaves by supersession and separation
        # returns -- is unchanged.
        n.request_supersession("beta", "gamma", source_id="root-b",
                               reason="restated")
        n.supersede("beta", "gamma", source_id="keeper",
                    reason="restated")

    twin = demoted()
    rival_leaves(twin)
    given("a live twin is restored", twin.status("alpha") == "working")
    n = demoted()
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
    n.request_retirement("alpha", source_id="root-a", reason=WHY)
    version = n.transitions("alpha")[-1]["version"]
    n.retire("alpha", source_id=" KEEPER ", reason=WHY)
    entries = [e for e in n.transitions() if e["kind"] == "retire"]
    check("exactly one retire entry", len(entries) == 1)
    check("it names the claim", entries[0]["claim_key"] == "alpha")
    check("it names the actor, folded as every label is",
          entries[0]["actor"] == "keeper")
    check("it carries the reason", entries[0]["reason"] == WHY)
    check("it takes the claim's next version",
          entries[0]["version"] == version + 1)


# -- snapshot, rollback, replay ----------------------------------------
def retired_nursery():
    n = working()
    n.contradict("alpha", "c1", "doubt", source_id="root-q")
    retire_as_keeper(n, "alpha", "root-a")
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
    m.retire("alpha", source_id="keeper", reason=WHY)
    check("a retry after rollback still writes nothing",
          m.snapshot() == snap)
    check("a conflict after rollback is still refused", refused_clean(
        m, lambda: m.retire("alpha", source_id="root-a", reason=WHY)))
    check("it is still terminal", refused_clean(m, lambda: m.observe(
            "a9", "alpha", "alpha", "root-new", parents=(),
            observed_at=9.0)))
    check("migration leaves an honest current snapshot alone",
          migrate_legacy_snapshot(copy.deepcopy(snap)) == (snap, []))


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
    retire_as_keeper(n, "alpha", "root-a")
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
    retire_as_keeper(n, "alpha", "root-a")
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
    given("the fixture predates the joint", PRE_JOINT["state"][
        "version"] == 8 and not any(
        "retired_reason" in a
        for a in PRE_JOINT["state"]["associations"].values()))
    n = Nursery()
    n.retire
    check("a pre-joint version is not loaded as if it were current",
          refused_clean(n, lambda: n.rollback(
              copy.deepcopy(PRE_JOINT))))
    snap, actions = migrate_legacy_snapshot(copy.deepcopy(PRE_JOINT))
    check("migration converts it, and says so", (
        "migrate_version", 8, nursery.SNAPSHOT_VERSION) in actions)
    n.rollback(snap)
    check("its statuses come back", [n.status(k) for k in (
        "alpha", "delta", "old", "head")] == [
        "working", "disputed", "superseded", "quarantine"])
    check("its audit log comes back",
          n.transitions() == PRE_JOINT["transition_log"])
    retire_as_keeper(n, "alpha", "root-a")
    check("a claim from before the joint can be retired",
          n.status("alpha") == "retired"
          and n.associations["alpha"].retired_reason == WHY)
    check("no other claim gains a reason", not any(
        n.associations[k].retired_reason
        for k in ("delta", "old", "head")))
    check("and the result round-trips",
          restored(n).status("alpha") == "retired")


# -- check-driven amendments -------------------------------------------
@case
def ordinary_reads_never_serve_it():
    n = seeded(alpha=(1.0, 0.0), beta=(0.0, 1.0))
    given("alpha is served first", served(n.retrieve((1.0, 0.0)))[0]
          == "alpha" and "alpha" in ranked(n))
    retire_as_keeper(n, "alpha", "root-a")
    found = n.retrieve((1.0, 0.0))
    check("retrieve does not serve a retired claim, even at its own "
          "address", served(found) == ["beta"])
    check("rank does not serve it", ranked(n) == ["beta"])
    check("nor when the rank is seeded from a live claim",
          ranked(n, seed_claims=("beta",)) == ["beta"])
    row = audited(n, "alpha")
    check("the audit path returns it, flagged and explained",
          row["status"] == "retired" and row["retired_reason"] == WHY)
    check("the audit path flags no live claim",
          audited(n, "beta")["status"] == "quarantine")


@case
def an_empty_result_is_not_a_clean_slate():
    n = seeded(alpha=(1.0, 0.0), beta=(0.0, 1.0))
    n.retire
    check("nothing retired, nothing counted",
          excluded_count(n.retrieve((1.0, 0.0))) == 0)
    retire_as_keeper(n, "beta", "root-b")
    check("one exclusion is counted beside a served claim",
          excluded_count(n.retrieve((1.0, 0.0))) == 1)
    retire_as_keeper(n, "alpha", "root-a")
    found = n.retrieve((1.0, 0.0))
    check("with everything retired the lookup abstains",
          found["abstain"] is True and served(found) == [])
    check("and says two were withheld", excluded_count(found) == 2)


@case
def re_proposing_retired_content_is_not_silent():
    n = seeded(alpha=(1.0, 0.0), beta=(0.0, 1.0))
    retire_as_keeper(n, "alpha", "root-a")
    check("retrieve at the retired content names the retired claim",
          "alpha" in retrieve_hits(n.retrieve((1.0, 0.0))))
    seen = n.observe("n1", "alpha-again", "alpha", "root-new",
                     parents=(), observed_at=3.0)
    check("observing its content under a new key names it too",
          "alpha" in observe_hits(seen))
    fresh = n.observe("n2", "other", "something else entirely",
                      "root-new", parents=(), observed_at=3.0)
    check("unrelated content raises no signal",
          not observe_hits(fresh))


def rekeyed(n, claim="alpha-2", **kw):
    for i, source in enumerate(("root-a", "root-z")):
        n.observe(f"r{i}", claim, "alpha", source, parents=(),
                  observed_at=5.0, **kw)


@case
def a_new_name_does_not_launder_it():
    # Same content, same sources, new key. The promoted claim leaves
    # spent roots behind; the disputed one leaves a doubt as well.
    for label, disputed in (("spent", False),
                            ("spent and disputed", True)):
        for shape, kw in (("no vectors", {}),
                          ("vectors", {"vector": (1.0, 0.0)})):
            for when in ("after", "before"):
                if when == "before" and not kw:
                    continue  # already graduates on main; see the note
                n = seeded(**({"alpha": (1.0, 0.0),
                               "beta": (0.0, 1.0)} if kw else {}))
                given("alpha graduates",
                      n.promote("alpha", actor="root-a")["eligible"])
                if disputed:
                    n.contradict("alpha", "c1", "doubt",
                                 source_id="root-q")
                if when == "before":
                    rekeyed(n, **kw)
                    given("the margin holds the copy back",
                          not n.promotion_check("alpha-2")["eligible"])
                retire_as_keeper(n, "alpha", "root-a")
                if when == "after":
                    rekeyed(n, **kw)
                n.promote("alpha-2", actor="root-a")
                check(f"{label}, {shape}, renamed {when} the "
                      "retirement: the copy does not graduate",
                      n.status("alpha-2") != "working")
                check(f"{label}, {shape}, renamed {when} the "
                      "retirement: nor after rollback", not
                      restored(n).promotion_check("alpha-2")[
                          "eligible"])
    n = seeded()
    given("alpha graduates",
          n.promote("alpha", actor="root-a")["eligible"])
    retire_as_keeper(n, "alpha", "root-a")
    for i, source in enumerate(("root-a", "root-z")):
        n.observe(f"s{i}", "unrelated", "a different finding", source,
                  parents=(), observed_at=5.0)
    check("the same sources may still graduate a different claim",
          n.promotion_check("unrelated")["eligible"])


@case
def replay_refuses_a_laundered_name():
    n = seeded()
    given("alpha graduates",
          n.promote("alpha", actor="root-a")["eligible"])
    retire_as_keeper(n, "alpha", "root-a")
    rekeyed(n)
    snap = carried(n.snapshot())
    snap["state"]["events"].append(["promote", "alpha-2"])
    snap["state"]["associations"]["alpha-2"].update(
        status="working", promotions=1,
        consumed_roots=[["root-a", "root-a"], ["root-z", "root-z"]])
    target = Nursery()
    check("a history that graduates the renamed copy is refused",
          refused_clean(target, lambda: target.rollback(
              rehashed(snap))))


def with_dependent():
    """gamma rests on alpha; beta rests on nothing."""
    n = working()
    for oid, source in (("g1", "root-g"), ("g2", "root-h")):
        n.observe(oid, "gamma", "gamma", source, parents=(),
                  observed_at=1.0)
    rests_on(n, "gamma", "alpha")
    given("the dependent graduates",
          n.promote("gamma", actor="root-g")["eligible"])
    return n


@case
def retiring_a_working_claim_flags_its_dependents():
    n = with_dependent()
    retire_as_keeper(n, "alpha", "root-a")
    check("a working claim is retirable", n.status("alpha")
          == "retired")
    check("its dependent is left standing",
          n.status("gamma") == "working")

    def flagged(m):
        look = m.promotion_check("gamma")
        return look["eligible"] is False and any(
            "alpha" in r for r in look["reasons"])

    check("but is flagged, naming the retired claim", flagged(n))
    check("an independent claim is not flagged",
          n.promotion_check("beta")["eligible"])
    event = [e for e in n.events if e[0] == "retire"][-1]
    check("the retire event lists the dependent",
          any("gamma" in part for part in event[1:]))
    check("and lists no claim that does not rest on it",
          not any("beta" in part for part in event[1:]))
    check("the flag survives rollback", flagged(restored(n)))


@case
def a_dependent_cannot_be_re_promoted():
    twin, n = with_dependent(), with_dependent()
    retire_as_keeper(n, "alpha", "root-a")
    for m in (twin, n):
        m.contradict("gamma", "c1", "doubt", source_id="root-q")
        m.resolve("gamma", "c1", source_id="keeper",
                  disposition="sustained")
        m.observe("g3", "gamma", "gamma", "root-new", parents=(),
                  observed_at=3.0)
    given("a twin with a live base re-graduates",
          twin.promote("gamma", actor="root-g")["eligible"])
    n.promote("gamma", actor="root-g")
    check("with its base retired, the dependent does not",
          n.status("gamma") == "quarantine")


@case
def retirement_moots_its_own_doubts():
    n = working()
    n.contradict("alpha", "c1", "doubt", source_id="root-q")
    retire_as_keeper(n, "alpha", "root-a")
    doubts = audited(n, "alpha")["contradictions"]
    check("the doubt is still there to read", list(doubts) == ["c1"])
    check("and reads as moot by retirement",
          doubts["c1"]["standing"] == MOOT)
    check("nothing calls it unresolved", not any(
        "unresolved" in r
        for r in n.promotion_check("alpha")["reasons"]))
    m = restored(n)
    check("it reads the same after rollback",
          audited(m, "alpha")["contradictions"]["c1"]["standing"]
          == MOOT)


@case
def retirement_clears_no_other_claims_doubt():
    # A doubt alpha's own source raised against beta, filed under
    # alpha's name. Retiring alpha must not lift it off beta.
    n = seeded()
    n.contradict("beta", "alpha", "alpha contradicts this",
                 source_id="root-a")
    given("beta is blocked", not n.promotion_check("beta")["eligible"])
    retire_as_keeper(n, "alpha", "root-a")
    n.promote("beta", actor="root-b")
    check("beta is still disputed", n.status("beta") == "disputed")
    check("by the same doubt",
          list(n.associations["beta"].contradictions) == ["alpha"])
    check("which its audit does not call moot",
          audited(n, "beta")["contradictions"]["alpha"]["standing"]
          != MOOT)
    check("and rollback agrees",
          restored(n).status("beta") == "disputed")
    # Amended to the settled design (section 4): resolving a
    # dispute that names a retired claim takes the co-action and
    # a reason that answers the dispute's substance.
    n.request_resolution("beta", "alpha", source_id="root-b",
                         reason="the doubt deserves an answer")
    n.resolve("beta", "alpha", source_id="keeper",
              reason="the witness statement was re-read in full; "
                     "it does not touch beta's finding")
    check("resolving it is what lifts it",
          n.promote("beta", actor="root-b")["eligible"])


@case
def retire_leaves_no_margin_stale():
    # beta was working until alpha arrived inside its margin. Whether
    # alpha's geometry leaves with it is not ruled; that everyone's
    # margin is settled by the time retire() returns is.
    n = Nursery()
    for oid, source in (("b1", "root-b"), ("b2", "root-c")):
        n.observe(oid, "beta", "beta", source, parents=(),
                  vector=(0.99, 0.14))
    given("beta graduates",
          n.promote("beta", actor="root-b")["eligible"])
    n.observe("g1", "gamma", "gamma", "root-g", parents=(),
              vector=(0.0, 1.0))
    n.observe("a1", "alpha", "alpha", "root-a", parents=(),
              vector=(1.0, 0.0))
    given("alpha demoted beta", n.associations["beta"].margin_demoted)
    retire_as_keeper(n, "alpha", "root-a")
    snap = carried(n.snapshot())
    m = Nursery()
    check("a snapshot taken straight after retire() replays",
          m.rollback(copy.deepcopy(snap)) == snap["sha256"]
          and m.snapshot() == snap)
    n._recheck_margins()
    check("a second recheck finds nothing left to change",
          n.snapshot() == snap)


@case
def no_edge_reaches_a_retired_claim():
    n = seeded()
    n.observe("g1", "gamma", "gamma", "root-g", parents=())
    n.consolidate("alpha", "beta", source_id="s1")
    n.consolidate("beta", "gamma", source_id="s1")
    retire_as_keeper(n, "alpha", "root-a")
    for a, b in (("alpha", "beta"), ("gamma", "alpha")):
        check(f"consolidate {a}-{b} is refused, no trace",
              refused_clean(n, lambda: n.consolidate(
                  a, b, source_id="s2")))

    def split(edges):
        return ({k: w for k, w in edges.items() if "alpha" in k},
                {k: w for k, w in edges.items() if "alpha" not in k})

    held, live = split(n.edges)
    n.decay_edges(0.5, source_id="keeper")
    held_after, live_after = split(n.edges)
    check("decay still reaches the live edges", live_after == {
        k: w * 0.5 for k, w in live.items()} and live)
    check("and moves no edge of the retired claim",
          held_after == held)
    check("and the history replays", restored(n).edges == n.edges)


@case
def no_chain_ends_in_a_retired_claim():
    n = seeded()
    n.observe("o1", "old", "old", "root-o", parents=())
    # Amended Dec 25, 2026 (fix round 2, Grok break #5): old's
    # author holds no standing on alpha, so the supersession
    # travels the fence (request + keeper) instead of the
    # narrow door; the case's substance -- a chain whose head
    # retires -- is unchanged.
    n.request_supersession("old", "alpha", source_id="root-o",
                           reason="restated")
    n.supersede("old", "alpha", source_id="keeper", reason="restated")
    given("alpha is the live head", n.canonical_head("old") == "alpha")
    retire_as_keeper(n, "alpha", "root-a")
    for key in ("old", "alpha"):
        try:
            head = n.canonical_head(key)
        except ValueError:
            head = None
        check(f"canonical_head({key!r}) offers no retired claim",
              head is None or n.status(head) != "retired")
    check("observing the ancestor is still refused", refused_clean(
        n, lambda: n.observe("o2", "old", "old", "root-o",
                             parents=())))
    check("the history replays",
          restored(n).status("alpha") == "retired")


@case
def retirement_wins_a_race_with_promotion():
    # The interleaving, not the threads: retire() lands after
    # promote() has read its gate and before it writes. Terminal
    # means retirement wins, whichever order they started in.
    n = seeded()
    n.request_retirement("alpha", source_id="root-a", reason=WHY)
    gate, landed = n.promotion_check, []

    def slow_gate(claim_key):
        answer = gate(claim_key)
        if not landed:
            landed.append(answer["eligible"])
            n.retire("alpha", source_id="keeper", reason=WHY)
        return answer

    n.promotion_check = slow_gate
    refused(lambda: n.promote("alpha"))
    del n.promotion_check
    given("the gate had said yes when the retirement landed",
          landed == [True])
    check("the claim ends retired", n.status("alpha") == "retired")
    check("the late promotion spent nothing and left no event",
          not n.associations["alpha"].consumed_roots
          and n.associations["alpha"].promotions == 0
          and not any(e[0] == "promote" for e in n.events))
    check("the log does not claim a promotion", [
        e["kind"] for e in n.transitions("alpha")]
        == ["retire_request", "retire"])
    check("and the history replays",
          restored(n).status("alpha") == "retired")


@case
def a_retired_claim_without_a_reason_cannot_exist():
    n = seeded()
    retire_as_keeper(n, "alpha", "root-a")
    for label, kw in (("no reason", {}),
                      ("empty", {"retired_reason": ""}),
                      ("blank", {"retired_reason": " \n"}),
                      ("None", {"retired_reason": None})):
        check(f"the record itself refuses to be built: {label}",
              refused(lambda: Association("x", status="retired",
                                          **kw)))
    check("with a reason it builds", Association(
        "x", status="retired", retired_reason=WHY).retired_reason
        == WHY)
    # A pre-joint snapshot doctored to say "retired": migration must
    # refuse it, and never fill the missing reason in by default.
    for label, extra in (("no reason key", {}),
                         ("an empty reason", {"retired_reason": ""}),
                         ("even a reason", {"retired_reason": WHY})):
        snap = copy.deepcopy(PRE_JOINT)
        snap["state"]["associations"]["alpha"].update(
            status="retired", **extra)
        check("migration refuses a pre-joint claim marked retired "
              f"with {label}",
              refused(lambda: migrated(rehashed(snap))))
    snap = carried(n.snapshot())
    for label, value in (("empty", ""), ("blank", " ")):
        forged = copy.deepcopy(snap)
        forged["state"]["associations"]["alpha"][
            "retired_reason"] = value
        check(f"neither rollback nor migration accepts one: {label}",
              refused(lambda: Nursery().rollback(
                  copy.deepcopy(rehashed(forged))))
              and refused(lambda: migrated(rehashed(forged))))
        # Blank in the history as well, so that nothing disagrees: the
        # reason itself has to be asked for. Then the same relabelled
        # as an older version, with the key gone, to tempt a default.
        for event in forged["state"]["events"]:
            event[:] = [value if part == WHY else part
                        for part in event]
        given("the history no longer holds the reason",
              WHY not in json.dumps(forged["state"]["events"]))
        check(f"nor one whose history is {label} too",
              refused(lambda: Nursery().rollback(
                  copy.deepcopy(rehashed(forged))))
              and refused(lambda: migrated(rehashed(forged))))
        forged["state"]["version"] = 8
        forged["state"]["associations"]["alpha"].pop("retired_reason")
        check(f"nor the same dressed as a version 8 snapshot: {label}",
              refused(lambda: migrated(rehashed(forged))))


FROZEN = Path(__file__).resolve().parent / "frozen" \
    / "nursery_17f4ec8.py"
FROZEN_SHA = ("000e856f589ad9d7c1cd95df793f45ce"
              "3624c0f5d2e1d0a977330f560b26c9a5")


def pre_joint_module():
    given("the frozen validator is main 17f4ec8's, byte for byte",
          hashlib.sha256(FROZEN.read_bytes()).hexdigest()
          == FROZEN_SHA)
    spec = importlib.util.spec_from_file_location(
        "nursery_17f4ec8", FROZEN)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@case
def an_old_validator_refuses_a_new_snapshot():
    old = pre_joint_module()
    n = old.Nursery()
    n.rollback(copy.deepcopy(PRE_JOINT))
    given("the old validator still works", n.status("alpha")
          == "working")
    new = retired_nursery()
    snap = carried(new.snapshot())
    check("the joint raised the snapshot version",
          type(nursery.SNAPSHOT_VERSION) is int
          and nursery.SNAPSHOT_VERSION > old.SNAPSHOT_VERSION
          and snap["state"]["version"] == nursery.SNAPSHOT_VERSION)
    check("the old validator refuses the new snapshot, and is left "
          "as it was", refused_clean(
              n, lambda: n.rollback(copy.deepcopy(snap))))
    check("the old migration refuses it too", refused(
        lambda: old.migrate_legacy_snapshot(copy.deepcopy(snap))))
    snap["state"]["version"] = old.SNAPSHOT_VERSION
    check("and it is refused even relabelled as an old one",
          refused_clean(n, lambda: n.rollback(
              copy.deepcopy(rehashed(snap)))))


@case
def every_event_kind_is_handled_everywhere():
    # Read from the source, so a kind added later is held to it too.
    Nursery().retire
    tree = ast.parse(Path(nursery.__file__).read_text())
    functions = {f.name: f for f in ast.walk(tree)
                 if isinstance(f, ast.FunctionDef)}

    def strings(node):
        return {c.value for c in ast.walk(node)
                if isinstance(c, ast.Constant)
                and isinstance(c.value, str)}

    def kinds(node, function):
        """The event kinds an expression can be: a tuple's first
        element, through concatenation and local names."""
        if isinstance(node, ast.BinOp):
            return kinds(node.left, function)
        if isinstance(node, ast.Tuple) \
                and isinstance(node.elts[0], ast.Constant):
            return {node.elts[0].value}
        if isinstance(node, ast.Name):
            return {k for a in ast.walk(function)
                    if isinstance(a, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == node.id
                        for t in a.targets)
                    for k in kinds(a.value, function)}
        return set()

    written = set()
    for function in functions.values():
        for call in ast.walk(function):
            if isinstance(call, ast.Call) \
                    and isinstance(call.func, ast.Attribute) \
                    and call.func.attr == "append" \
                    and isinstance(call.func.value, ast.Attribute) \
                    and call.func.value.attr == "events":
                found = kinds(call.args[0], function)
                check(f"{function.name} writes an event whose kind "
                      "this scan can read", found)
                written |= found
    given("the scan sees the kinds main already writes",
          {"observe", "promote", "supersede", "retrieve"} <= written)
    check("retire is an event kind", "retire" in written)
    for site in ("rollback", "_replay_events",
                 "_migrate_legacy_snapshot"):
        missing = sorted(written - strings(functions[site]))
        check(f"{site} handles every kind that is written"
              + (f"; missing {missing}" if missing else ""),
              not missing)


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
