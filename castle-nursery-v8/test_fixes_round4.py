#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-30
# Hands: Level 26
# Design: controls for the round-4 settlement in the working
# copy beside this file (see VERDICTS-ROUND4.md).
"""Controls for the round-4 nursery settlement.

Gemini's round-4 claim: promotion requires no unresolved
contradiction, yet (she claimed) superseding a disputed claim
c1 onto a rooted successor c2 and then promoting c2 earns c2
working standing while c1's contradiction d1 stands
unresolved -- the dispute laundered through supersession.

Settled by execution against BEFORE (the round-3 working
copy, castle-nursery-v4): NOT CONFIRMED. Supersession
migrates the ancestor's open contradictions onto the
successor and marks it disputed, on every fence path the
module allows, live and in replay; promotion_check then
refuses the successor on the contradiction term. There is
no fix: AFTER (this folder's copy) differs from BEFORE only
in its header, and every scenario below is a control that
must behave IDENTICALLY on both copies -- the dispute rides,
promotion is refused, and the design's own road (answer the
carried doubt on the head, then promote or be restored)
works exactly as the design text states.

Run: python3 test_fixes_round4.py   (exit 0: every check holds)
"""
import copy
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE_PATH = (Path.home() / "workspace" / "castle-nursery-v4"
               / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


BEFORE = load("nursery_round3", BEFORE_PATH)
AFTER = load("nursery_round4", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def rollback_exact(M, n):
    snap = n.snapshot()
    try:
        return M.Nursery().rollback(copy.deepcopy(snap)) \
            == snap["sha256"]
    except ValueError:
        return False


def rooted(n, key, sources, vec=(1.0, 0.0), at=1.0):
    for i, s in enumerate(sources):
        n.observe(f"{key}-o{i}", key, f"content of {key}", s,
                  parents=(), vector=vec, observed_at=at + i)


def dispute_rides_and_blocks(M, n, head):
    """The settlement in one shape: the head carries d1, stands
    disputed, and promotion is refused on the contradiction."""
    a = n.associations[head]
    chk = n.promotion_check(head)
    out = n.promote(head, actor="keeper")
    return (sorted(a.contradictions) == ["d1"]
            and a.status == "disputed"
            and not chk["eligible"]
            and any("unresolved contradiction" in r
                    for r in chk["reasons"])
            and not out["eligible"]
            and n.associations[head].status != "working")


# ------------------------------------------------------------ claim 1, A
# Her trigger, verbatim shape: c1 rooted (s1, s2; aligned
# vectors), c2 pre-rooted (s4, s5); contradict c1 (d1, by s3);
# supersede c1 -> c2 by the keeper (on s1's standing request,
# the fence's path (a) -- the keeper alone, with eligible
# roots standing, is refused: control A2); promote c2.
def trigger_a(M):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"])
    rooted(n, "c2", ["s4", "s5"])
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    r = n.supersede("c1", "c2", source_id="keeper",
                    reason="move")
    assert r == "c2"
    return n


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = trigger_a(M)
    check(f"claim1 {tag}: the supersede executes and the "
          "dispute rides to the successor (c2 disputed, "
          "carrying d1)",
          n.associations["c1"].status == "superseded"
          and dispute_rides_and_blocks(M, n, "c2"))
    check(f"claim1 {tag}: the trigger history rolls back "
          "exact", rollback_exact(M, n))

# Control A2: the trigger as literally written -- keeper
# supersede with NO root request while eligible roots stand --
# is refused by the fence itself; nothing moves.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"])
    rooted(n, "c2", ["s4", "s5"])
    n.contradict("c1", "d1", "doubt", source_id="s3")
    try:
        n.supersede("c1", "c2", source_id="keeper", reason="move")
        refused = False
    except ValueError:
        refused = True
    check(f"claim1 {tag} control: keeper-alone supersession "
          "with eligible roots standing is refused, and c2 "
          "is untouched",
          refused and n.associations["c2"].status == "quarantine"
          and not n.associations["c2"].contradictions)

# ------------------------------------------------------------ claim 1, B
# Variant: c2 brought to min_roots only AFTER the supersede.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"])
    n.observe("c2-o0", "c2", "content of c2", "s4", parents=(),
              vector=(1.0, 0.0), observed_at=1.0)
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    n.supersede("c1", "c2", source_id="keeper", reason="move")
    n.observe("c2-o1", "c2", "content of c2", "s5", parents=(),
              vector=(1.0, 0.0), observed_at=2.0)
    check(f"claim1 {tag} variant B: roots landing after the "
          "supersede change nothing -- the dispute rides "
          "and promotion is refused",
          dispute_rides_and_blocks(M, n, "c2"))
    check(f"claim1 {tag} variant B: history rolls back exact",
          rollback_exact(M, n))

# ----------------------------------------------------------- claim 1, C2
# Variant: c2 already WORKING before the supersede
# (orthogonal geometry, so c2's own graduation is honest).
# The carried dispute demotes it; promotion is refused; the
# design's road -- the contradictor's false-alarm resolution
# ON THE HEAD -- restores it to working WITHOUT
# re-graduation (promotions count unmoved), as the design
# text's restoration rule states.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"], vec=(1.0, 0.0))
    rooted(n, "c2", ["s4", "s5"], vec=(0.0, 1.0))
    first = n.promote("c2", actor="keeper")
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    n.supersede("c1", "c2", source_id="keeper", reason="move")
    a = n.associations["c2"]
    demoted = (a.status == "disputed"
               and a.disputed_from == "working"
               and a.demotions == 1
               and sorted(a.contradictions) == ["d1"])
    blocked = not n.promote("c2", actor="keeper")["eligible"]
    n.resolve("c2", "d1", source_id="s3",
              disposition="false_alarm", reason="withdrawn")
    a = n.associations["c2"]
    check(f"claim1 {tag} variant C: a working successor is "
          "demoted by the carried dispute, promotion is "
          "refused, and the false-alarm answer on the head "
          "restores (not re-graduates) it",
          first["eligible"] and demoted and blocked
          and a.status == "working" and a.promotions == 1
          and not a.contradictions)
    check(f"claim1 {tag} variant C: history rolls back exact",
          rollback_exact(M, n))

# ------------------------------------------------------------ claim 1, K
# Variant: the ANCESTOR stood working when contradicted
# (keeper path (a) again): the dispute still rides.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"], vec=(1.0, 0.0))
    n.promote("c1", actor="keeper")
    rooted(n, "c2", ["s4", "s5"], vec=(0.0, 1.0))
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    n.supersede("c1", "c2", source_id="keeper", reason="move")
    check(f"claim1 {tag} variant K: a promoted ancestor's "
          "dispute rides the same way",
          dispute_rides_and_blocks(M, n, "c2"))
    check(f"claim1 {tag} variant K: history rolls back exact",
          rollback_exact(M, n))

# ----------------------------------------------------------- claim 1, D2
# Variant: fence path (b) -- all promotion-time roots
# together (s1 requests, s2 executes). No keeper hand.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"], vec=(1.0, 0.0))
    n.promote("c1", actor="keeper")
    rooted(n, "c2", ["s4", "s5"], vec=(0.0, 1.0))
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    r = n.supersede("c1", "c2", source_id="s2", reason="move")
    check(f"claim1 {tag} variant D: the all-roots path "
          "executes and the dispute rides it too",
          r == "c2" and dispute_rides_and_blocks(M, n, "c2"))
    check(f"claim1 {tag} variant D: history rolls back exact",
          rollback_exact(M, n))

# ------------------------------------------------------------ claim 1, I
# Variant: fence path (c) -- a rootless c1 (undeclared
# lineage), the keeper alone on her own standing request
# after the public delay (200 counted events).
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("c1-o0", "c1", "content of c1", "s1",
              parents=None, vector=(1.0, 0.0), observed_at=1.0)
    n.observe("c1-o1", "c1", "content of c1", "s2",
              parents=None, vector=(1.0, 0.0), observed_at=2.0)
    rooted(n, "c2", ["s4", "s5"], vec=(0.0, 1.0))
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="keeper",
                           reason="move")
    try:
        n.supersede("c1", "c2", source_id="keeper",
                    reason="move")
        early = True
    except ValueError:
        early = False
    for i in range(210):
        n.observe(f"pad-o{i}", "pad", "padding", "sp",
                  parents=(), vector=(1.0, 0.0),
                  observed_at=10.0 + i)
    r = n.supersede("c1", "c2", source_id="keeper",
                    reason="move")
    check(f"claim1 {tag} variant I: the delayed keeper path "
          "refuses early, executes after the delay, and the "
          "dispute rides it too",
          not early and r == "c2"
          and dispute_rides_and_blocks(M, n, "c2"))
    check(f"claim1 {tag} variant I: history rolls back exact",
          rollback_exact(M, n))

# ----------------------------------------------------------- claim 1, E/F
# Variant: the narrow sole-author door. A disputed claim is
# not "quarantine", so the door never opens on one -- whose-
# ever the doubt is. The call degrades to a filed request;
# nothing executes, nothing is carried.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    for doubter, dtag in (("s3", "another hand's"),
                          ("s1", "the author's own")):
        n = M.Nursery()
        n.observe("c1-o0", "c1", "content of c1", "s1",
                  parents=(), vector=(1.0, 0.0), observed_at=1.0)
        n.observe("c2-o0", "c2", "content of c2", "s1",
                  parents=(), vector=(1.0, 0.0), observed_at=1.0)
        n.contradict("c1", "d1", "doubt", source_id=doubter)
        r = n.supersede("c1", "c2", source_id="s1",
                        reason="move")
        check(f"claim1 {tag} variant E: the sole-author door "
              f"does not execute under {dtag} open doubt "
              "(a request is filed instead)",
              isinstance(r, tuple) and r[0] == "supersede_request"
              and n.associations["c1"].status == "disputed"
              and not n.associations["c2"].contradictions)

# ------------------------------------------------------------ claim 1, G
# Variant: a chain of two supersessions. The dispute rides
# both hops and blocks the final head.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"])
    rooted(n, "c2", ["s4", "s5"])
    rooted(n, "c3", ["s6", "s7"])
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    n.supersede("c1", "c2", source_id="keeper", reason="move")
    n.request_supersession("c2", "c3", source_id="s4",
                           reason="move again")
    n.supersede("c2", "c3", source_id="keeper",
                reason="move again")
    check(f"claim1 {tag} variant G: the dispute rides a "
          "two-hop chain to the final head",
          dispute_rides_and_blocks(M, n, "c3"))
    check(f"claim1 {tag} variant G: history rolls back exact",
          rollback_exact(M, n))

# ------------------------------------------------------------ claim 1, J
# Variant: id collision -- c2 holds its OWN "d1"; the
# carried copy is prefixed ("c1:d1"), never overwritten,
# and both block.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    rooted(n, "c1", ["s1", "s2"], vec=(1.0, 0.0))
    rooted(n, "c2", ["s4", "s5"], vec=(0.0, 1.0))
    n.contradict("c2", "d1", "c2's own doubt", source_id="s6")
    n.contradict("c1", "d1", "doubt", source_id="s3")
    n.request_supersession("c1", "c2", source_id="s1",
                           reason="move")
    n.supersede("c1", "c2", source_id="keeper", reason="move")
    chk = n.promotion_check("c2")
    check(f"claim1 {tag} variant J: a colliding carried "
          "doubt is prefixed, kept, and both doubts block",
          sorted(n.associations["c2"].contradictions)
          == ["c1:d1", "d1"] and not chk["eligible"]
          and any("2 unresolved contradiction" in r
                  for r in chk["reasons"]))
    check(f"claim1 {tag} variant J: history rolls back exact",
          rollback_exact(M, n))

# ------------------------------------------------------------ claim 1, H
# The design's own road, on her trigger's shape: answer the
# carried doubt on the head (the contradictor's false-alarm
# withdrawal), and only then does the successor graduate --
# on its own roots, with the dispute answered, not shed.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = trigger_a(M)
    n.resolve("c2", "d1", source_id="s3",
              disposition="false_alarm", reason="withdrawn")
    out = n.promote("c2", actor="keeper")
    check(f"claim1 {tag} control H: standing comes only "
          "after the carried dispute is answered on the "
          "head -- then promotion passes on the merits",
          out["eligible"]
          and n.associations["c2"].status == "working"
          and not n.associations["c2"].contradictions)
    check(f"claim1 {tag} control H: history rolls back "
          "exact", rollback_exact(M, n))

# ------------------------------------------------------------ claim 1, L
# Replay face, inspected directly: roll the trigger history
# into a fresh nursery and re-judge there. The replayed
# successor carries the dispute and refuses promotion
# identically; the hash matches.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = trigger_a(M)
    snap = n.snapshot()
    fresh = M.Nursery()
    h = fresh.rollback(copy.deepcopy(snap))
    a = fresh.associations["c2"]
    chk = fresh.promotion_check("c2")
    check(f"claim1 {tag} replay L: the replayed successor "
          "carries the dispute and refuses promotion "
          "identically",
          h == snap["sha256"] and a.status == "disputed"
          and sorted(a.contradictions) == ["d1"]
          and not chk["eligible"])

print(f"\ntest_fixes_round4: {PASS} checks, ALL PASS")
