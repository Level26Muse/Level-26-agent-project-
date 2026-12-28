# Provenance — House: Level 26 (the keep) · Written: 2026-12-25
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Build pins for Nursery joint 2 (Dec 24, 2026): the fourth pin
set, written with the build. Claude's 62 breaks-first cases live in
her three harness files; these pins cover what the brief named
beside them -- the authority edges of design section 2, the delay
in its replay-provable form, the dependents rules, and the
supersede fence.

THE SUPERSEDE FENCE (design section 8) WAS THE NAMED OPEN DOOR.
It was aligned on Dec 25, 2026 (the supersede fence build): the
request mechanism the design lacked now exists (the
supersede_request event kind, request_supersession), supersede's
execution runs the same (a)/(b)/(c) discipline as retirement,
and a narrow sole-author door covers an unpromoted claim. Pin 4
below is amended to pin the aligned fence; its stranger-refusal
and supersession-is-not-retirement checks stand as written.

Exit 0: every pin holds. Anything else is a failure on the merits.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import KEEPER, Nursery, _event_actor

PASS = 0
WHY = "the instrument was miscalibrated"


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def refused(call):
    try:
        call()
    except ValueError:
        return True
    return False


def promoted(claim="alpha", *roots):
    n = Nursery()
    roots = roots or ("root-a", "root-z")
    for i, root in enumerate(roots):
        n.observe(f"o{i}", claim, claim, root, parents=(),
                  observed_at=1.0)
    # Amended (fix round 4): the setup promote names the
    # claim's birth root (the first root observed) -- promotion
    # requires standing, and an unattributed setup call no
    # longer promotes.
    n.promote(claim, actor=roots[0])
    return n


def retire_as_keeper(n, claim, root, reason=WHY):
    n.request_retirement(claim, source_id=root, reason=reason)
    return n.retire(claim, source_id=KEEPER, reason=reason)


def rehashed(snapshot):
    blob = json.dumps(snapshot["state"], sort_keys=True,
                      allow_nan=False).encode()
    snapshot["sha256"] = hashlib.sha256(blob).hexdigest()
    return snapshot


# 1. The keeper retires alone: refused, and no trace.
n = promoted()
before = n.snapshot()
check("keeper-alone retirement is refused",
      refused(lambda: n.retire("alpha", source_id=KEEPER, reason=WHY)))
check("and leaves no trace: no event, no request, no log entry",
      n.snapshot() == before and n.retirement_requests("alpha") == [])

# 2. Recusal: a root may not execute on the keeper's request where
# the keeper holds a stake; the keeper executing on the root's
# request is the road that stays open.
n = Nursery()
n.observe("o1", "staked", "staked", "keeper", parents=(),
          observed_at=1.0)
n.observe("o2", "staked", "staked", "root-a", parents=(),
          observed_at=1.0)
# Amended (fix round 3): "staked" is born to the keeper, so its
# promotion is the keeper's act under the house call on Grok's
# break #4 -- the setup promotes as the keeper. The recusal
# shapes pinned below are unchanged.
n.promote("staked", actor="keeper")
n.request_retirement("staked", source_id=KEEPER, reason=WHY)
act = n.retire("staked", source_id="root-a", reason=WHY)
check("recusal: the root cannot execute on the keeper's request "
      "where the keeper is a root of the claim",
      act[0] == "retire_request" and n.status("staked") == "working")
n.retire("staked", source_id=KEEPER, reason=WHY)
check("the keeper executes on the root's standing request instead",
      n.status("staked") == "retired")

# 3. An unanswered request is visible, and survives rollback.
n = promoted()
n.request_retirement("alpha", source_id="root-a", reason=WHY)
snap = copy.deepcopy(n.snapshot())
m = Nursery()
m.rollback(snap)
standing = m.retirement_requests("alpha")
check("an unanswered request survives rollback, signed",
      len(standing) == 1 and standing[0]["actor"] == "root-a"
      and standing[0]["reason"] == WHY)
check("and the claim it names is still live on the audit path",
      m.audit("alpha")["status"] == "working")

# 4. The supersede fence, aligned (Dec 25, 2026): supersession
# travels retirement's fence -- a root's request, the keeper's
# execution -- and the narrow sole-author door covers the
# unpromoted claim. Supersession is still not retirement.
n = Nursery()
n.observe("o1", "old", "old", "root-o", parents=(), observed_at=1.0)
n.observe("o2", "new", "new", "root-n", parents=(), observed_at=1.0)
check("a stranger cannot supersede",
      refused(lambda: n.supersede("old", "new", source_id="mallory",
                                  reason="revised")))
check("nor file the request the fence executes on",
      refused(lambda: n.request_supersession(
          "old", "new", source_id="mallory", reason="revised")))
check("the keeper alone supersedes nothing either",
      refused(lambda: n.supersede("old", "new", source_id=KEEPER,
                                  reason="revised")))
n.request_supersession("old", "new", source_id="root-o",
                       reason="revised")
n.supersede("old", "new", source_id=KEEPER, reason="revised")
check("on a root's request the keeper supersedes, and "
      "supersession is not retirement",
      n.status("old") == "superseded"
      and n.audit("old")["status"] == "superseded"
      and n.canonical_head("old") == "new"
      and n.status("new") == "quarantine")
n2 = Nursery()
n2.observe("o1", "old", "old", "root-o", parents=(), observed_at=1.0)
# Amended Dec 25, 2026 (fix round 2, Grok break #5): the narrow
# door now requires the caller's standing on the target too, so
# the door's target here is the author's own claim; the pin's
# substance -- a sole author superseding alone through the door
# -- is unchanged.
n2.observe("o2", "new", "new", "root-o", parents=(), observed_at=1.0)
n2.supersede("old", "new", source_id="root-o", reason="author")
check("the sole author of an unpromoted claim supersedes "
      "through the narrow door",
      n2.status("old") == "superseded")
retire_as_keeper(n, "new", "root-n")
check("the head a supersession points at is retired by "
      "retirement's own road, not by the supersession",
      n.status("new") == "retired")

# 5. Roots packed before promotion (the known limit): the keeper
# rooted beside root-a before promotion; the retirement executes
# on root-a's request and the act is attributed to the keeper in
# the event and the log. The limit pinned is attribution, not a
# refusal.
n = Nursery()
n.observe("o1", "alpha", "alpha", "keeper", parents=(),
          observed_at=1.0)
n.observe("o2", "alpha", "alpha", "root-a", parents=(),
          observed_at=1.0)
# Amended (fix round 3): "alpha" is born to the keeper, so its
# promotion is the keeper's act under the house call on Grok's
# break #4 -- the setup promotes as the keeper. The packed-roots
# attribution pinned below is unchanged.
n.promote("alpha", actor="keeper")
n.request_retirement("alpha", source_id="root-a", reason=WHY)
receipt = n.retire("alpha", source_id=KEEPER, reason=WHY)
check("packed roots: the retirement executes (no refusal)",
      n.status("alpha") == "retired")
check("and the co-signature is attributed: the retire event and "
      "the log name the keeper as the actor",
      receipt[0] == "retire" and receipt[2] == KEEPER
      and [t for t in n.transitions("alpha")
           if t["kind"] == "retire"][0]["actor"] == KEEPER)

# 6. A dependent declared after the retirement cannot promote.
n = promoted()
retire_as_keeper(n, "alpha", "root-a")
for i, root in enumerate(("root-g", "root-h")):
    n.observe(f"g{i}", "gamma", "gamma", root, parents=(),
              observed_at=2.0)
n.rest_on("gamma", "alpha", source_id=KEEPER)
look = n.promotion_check("gamma")
check("a dependent declared after retirement cannot promote",
      look["eligible"] is False
      and any("support retired" in r and "alpha" in r
              for r in look["reasons"]))
n.promote("gamma")
check("and the refused promotion leaves it quarantined",
      n.status("gamma") == "quarantine")

# 7. An indirect dependent is blocked: gamma rests on beta, beta
# rests on alpha; retiring alpha blocks gamma through beta.
n = promoted()
for claim, roots in (("beta", ("root-b1", "root-b2")),
                     ("gamma", ("root-g", "root-h"))):
    for i, root in enumerate(roots):
        n.observe(f"{claim}{i}", claim, claim, root, parents=(),
                  observed_at=2.0)
n.rest_on("beta", "alpha", source_id=KEEPER)
n.rest_on("gamma", "beta", source_id=KEEPER)
retire_as_keeper(n, "alpha", "root-a")
look = n.promotion_check("gamma")
check("an indirect dependent is blocked through the chain",
      look["eligible"] is False
      and any("support retired" in r and "alpha" in r
              for r in look["reasons"]))

# 8. Re-entry does not shed disputes: a correction of a retired,
# disputed claim is born carrying the dispute.
n = promoted()
n.contradict("alpha", "c1", "doubt", source_id="root-q")
retire_as_keeper(n, "alpha", "root-a")
born = n.observe("n1", "alpha-again", "alpha", "root-new",
                 parents=(), observed_at=3.0, corrects="alpha")
check("the correction is born disputed, carrying the open doubt",
      n.status("alpha-again") == "disputed"
      and len(n.associations["alpha-again"].contradictions) == 1)
check("and it cannot promote while the inherited doubt stands",
      n.promotion_check("alpha-again")["eligible"] is False)

# 9. The stored reason must equal the retire event's reason.
n = promoted()
retire_as_keeper(n, "alpha", "root-a")
snap = copy.deepcopy(n.snapshot())
snap["state"]["associations"]["alpha"]["retired_reason"] = \
    "a different reason entirely"
check("a stored reason the event does not carry is refused",
      refused(lambda: Nursery().rollback(rehashed(snap))))

# 10. The public delay, in its replay-provable form: 200 events
# not attributed to the keeper, counted from the keeper's request.
n = Nursery()
n.observe("o1", "kept", "kept", "keeper", parents=(),
          observed_at=1.0)
n.request_retirement("kept", source_id=KEEPER, reason=WHY)
check("no eligible root and no delay: the keeper cannot execute",
      refused(lambda: n.retire("kept", source_id=KEEPER, reason=WHY)))
start = next(i for i, e in enumerate(n.events)
             if e[0] == "retire_request")


def delay_count():
    return sum(1 for e in n.events[start + 1:]
               if _event_actor(e) != KEEPER)


i = 0
while delay_count() < 199:
    n.observe(f"f{i}", f"filler-{i}", "filler", "root-x",
              parents=(), observed_at=2.0)
    i += 1
check("199 events not attributed to the keeper are not the delay",
      delay_count() == 199
      and refused(lambda: n.retire("kept", source_id=KEEPER,
                                   reason=WHY)))
n.observe(f"f{i}", f"filler-{i}", "filler", "root-x", parents=(),
          observed_at=2.0)
check("at 200 the keeper executes on the keeper's own request",
      delay_count() == 200
      and n.retire("kept", source_id=KEEPER, reason=WHY)[0]
      == "retire"
      and n.status("kept") == "retired")
snap = copy.deepcopy(n.snapshot())
m = Nursery()
check("and the delayed execution replays",
      m.rollback(snap) == snap["sha256"]
      and m.status("kept") == "retired")

print(f"test_joint2_build_pins ALL PASS ({PASS} checks)")
