#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-30
# Hands: Level 26
# Design: controls for Claude's two claims against the round-4
# working copy (see VERDICTS-CLAUDE.md beside this file).
"""Controls for Claude's claims A and B.

Three modules are loaded: the sealed ORIGINAL (read-only, by
path), the round-4 copy V5 (the copy Claude's claims describe),
and the FIXED copy beside this file (v6).

Claim A is a controls file in the round-4 sense: the behaviour
she describes is real on both copies and is the pinned design,
so the checks pin the design's own terms -- fix 9's same-id bar
holds, the new-doubt road stays open, the loop's only standing
consequence is the demotion while a doubt stands, and the
keeper's clearing road stays open.

Claim B is a before/after file: V5 (raw exact match) lets a
case or whitespace re-typing of retired content shed its
spent roots and open disputes; the fixed copy matches
inheritance on _inherit_key (case folded, whitespace
collapsed, accents distinct) -- the middle way Claude
proposed -- while the round-1 claim-18 protection (accent-
erased spellings import nothing) and folded naming
(retired_hits) stand unchanged. The ORIGINAL is shown for the
other end of the road: on the fold alone, case variants AND
accent collisions both inherited.

Round-6 amendment (this copy): _inherit_key now NFC-
normalises before folding (Claude's follow-up correction of
her own wording), so the combining-acute spelling -- the
same é, canonically identical -- inherits with the other
variants below instead of importing nothing; the accent-
erased and accent-changed spellings still import nothing.
Check count unchanged (38).

Run: python3 test_fixes_claude.py   (exit 0: every check holds)
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG_PATH = (Path.home() / "workspace" / "castle-memory-test"
             / "castle-memory-test" / "castle" / "nursery.py")
V5_PATH = (Path.home() / "workspace" / "castle-nursery-v5"
           / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


ORIG = load("nursery_original_c", ORIG_PATH)
V5 = load("nursery_v5_c", V5_PATH)
FIX = load("nursery_fixed_c", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def refused(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


# ------------------------------------------------------------ claim A
# Fix 9 bars the same hand re-filing the same doubt id after a
# resolution. Claude: a NEW id from the same hand still lands,
# indefinitely. Executed: it does -- on both copies -- and that
# is the design's stated, pinned term ("anyone may doubt";
# test_fixes claim 9 pins "a new doubt from the same hand still
# lands"). These checks pin the whole shape on V5 and FIX alike.
for M, tag in ((V5, "v5"), (FIX, "fix")):
    # fix 9 itself is intact: same id, same hand, after a
    # false_alarm withdrawal AND after a sustained resolution.
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    n.contradict("gamma", "d1", "doubted", source_id="root-b")
    n.resolve("gamma", "d1", source_id="root-b",
              disposition="false_alarm")
    check(f"claimA {tag}: same id re-filed after false_alarm "
          "is refused",
          refused(lambda: n.contradict(
              "gamma", "d1", "again", source_id="root-b")))
    n2 = M.Nursery()
    n2.observe("c1", "gamma", "the sky is green", "root-a",
               parents=(), observed_at=1.0)
    n2.contradict("gamma", "d1", "doubted", source_id="root-b")
    n2.resolve("gamma", "d1", source_id="keeper",
               disposition="sustained")
    check(f"claimA {tag}: same id re-filed after sustained "
          "is refused",
          refused(lambda: n2.contradict(
              "gamma", "d1", "again", source_id="root-b")))

    # (a) a new doubt from the same hand lands after each
    # withdrawal; the loop runs as long as the hand cares to
    # run it -- each filing a fresh, attributable act.
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    cycles = 0
    for i in range(1, 9):
        did = f"d{i}"
        n.contradict("gamma", did, f"doubt {i}",
                     source_id="root-b")
        assert n.status("gamma") == "disputed"
        n.resolve("gamma", did, source_id="root-b",
                  disposition="false_alarm")
        cycles += 1
    check(f"claimA {tag}: (a) 8 fresh-id contradict/withdraw "
          "cycles by one hand all complete", cycles == 8)

    # (a, standing) on a working claim each fresh doubt demotes
    # and each withdrawal restores; the demotions counter --
    # a record, nothing more -- counts the cycles.
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    n.observe("c2", "gamma", "the sky is green", "root-b",
              parents=(), observed_at=2.0)
    n.promote("gamma", actor="root-a")
    shape = []
    for i in range(1, 5):
        did = f"w{i}"
        n.contradict("gamma", did, "doubt", source_id="root-c")
        shape.append((n.status("gamma"),
                      n.associations["gamma"].demotions))
        n.resolve("gamma", did, source_id="root-c",
                  disposition="false_alarm")
        shape.append((n.status("gamma"),
                      n.associations["gamma"].demotions))
    check(f"claimA {tag}: (a) working claim demotes per fresh "
          "doubt and restores per withdrawal, demotions "
          "counting the record",
          shape == [("disputed", 1), ("working", 1),
                    ("disputed", 2), ("working", 2),
                    ("disputed", 3), ("working", 3),
                    ("disputed", 4), ("working", 4)])

    # (b) after a SUSTAINED resolution a new doubt from the
    # same hand lands on the quarantined claim.
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    n.observe("c2", "gamma", "the sky is green", "root-b",
              parents=(), observed_at=2.0)
    n.promote("gamma", actor="root-a")
    n.contradict("gamma", "d1", "real doubt", source_id="root-c")
    n.resolve("gamma", "d1", source_id="keeper",
              disposition="sustained")
    n.contradict("gamma", "d2", "another doubt",
                 source_id="root-c")
    check(f"claimA {tag}: (b) new doubt lands after sustained, "
          "disputed from quarantine",
          n.status("gamma") == "disputed"
          and n.associations["gamma"].disputed_from
          == "quarantine")

    # (c) no count or rate limit exists: 25 fresh doubts from
    # one hand stand open at once -- and the keeper's clearing
    # road over another hand's doubt stays open throughout.
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    for i in range(25):
        n.contradict("gamma", f"x{i}", "doubt",
                     source_id="root-b")
    n.resolve("gamma", "x0", source_id="keeper",
              disposition="false_alarm")
    check(f"claimA {tag}: (c) 25 stacked fresh doubts land; "
          "the keeper clears another hand's doubt",
          len(n.associations["gamma"].contradictions) == 24)

# ------------------------------------------------------------ claim B
X1 = "café society"            # precomposed é
COMB = "cafe\u0301 society"       # e + combining acute: folds equal
assert X1 != COMB


def retired(M, with_dispute=False):
    n = M.Nursery()
    n.observe("r1", "old", X1, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "old", X1, "root-b", parents=(),
              observed_at=2.0)
    n.promote("old", actor="root-a")
    if with_dispute:
        n.contradict("old", "dx", "unanswered doubt",
                     source_id="root-c")
    n.request_retirement("old", source_id="root-a",
                         reason="survey complete")
    n.retire("old", source_id="keeper",
             reason="survey complete")
    return n


def born(M, content, with_dispute=False):
    n = retired(M, with_dispute)
    obs = n.observe("n1", "new", content, "root-a", parents=(),
                    observed_at=3.0)
    return n, obs


# The original, on the fold alone: case variants inherited --
# and so did the accent collision (round-1 claim 18's break).
# (The original has no inherited_from field -- a round-3
# addition; its inheritance shows in the cargo itself.)
n_o, _ = born(ORIG, "Café Society")
check("claimB orig: a case variant inherits on the fold",
      len(n_o.associations["new"].consumed_roots) == 2)
n_o, _ = born(ORIG, COMB)
check("claimB orig: the accent collision inherits too "
      "(claim 18's break)",
      len(n_o.associations["new"].consumed_roots) == 2)

# V5, raw exact: only the identical string inherits; Claude's
# dodge is real -- case and whitespace re-typings come back
# clean of BOTH cargoes, though the fold still names the match.
n_5, obs_5 = born(V5, X1)
check("claimB v5: exact content inherits",
      "old" in n_5.associations["new"].inherited_from)
for variant in ("Café Society", "CAFÉ SOCIETY",
                "café  society", "café society ",
                " café society", "café\tsociety"):
    n_5, obs_5 = born(V5, variant, with_dispute=True)
    a = n_5.associations["new"]
    check(f"claimB v5: {variant!r} sheds roots and dispute "
          "(named only)",
          not a.inherited_from and not a.consumed_roots
          and not a.contradictions
          and "old" in obs_5.retired_hits)

# The fixed copy: the middle way. Case and whitespace variants
# inherit both cargoes; the canonically identical combining
# spelling inherits too (round 6: _inherit_key NFC-normalises);
# accent-erased spellings import nothing (claim 18's protection)
# but are still named; punctuation and unrelated texts are not
# the same content under any key here.
for variant in (X1, "Café Society", "CAFÉ SOCIETY",
                "café  society", "café society ",
                " café society", "café\tsociety", COMB):
    n_f, _ = born(FIX, variant, with_dispute=True)
    a = n_f.associations["new"]
    check(f"claimB fix: {variant!r} inherits spent roots and "
          "the open dispute",
          "old" in a.inherited_from
          and len(a.consumed_roots) == 2
          and sorted(a.contradictions) == ["dx"]
          and a.status == "disputed")
for variant in ("cafe society", "cafè society"):
    n_f, obs_f = born(FIX, variant, with_dispute=True)
    a = n_f.associations["new"]
    check(f"claimB fix: accent variant {variant!r} imports "
          "nothing, still named",
          not a.inherited_from and not a.consumed_roots
          and not a.contradictions
          and "old" in obs_f.retired_hits)
for variant in ("café society.", "café, society",
                "café societies"):
    n_f, obs_f = born(FIX, variant, with_dispute=True)
    a = n_f.associations["new"]
    check(f"claimB fix: {variant!r} is a different text: "
          "not named, nothing inherited",
          not a.inherited_from and not a.consumed_roots
          and "old" not in obs_f.retired_hits)

# The retire() sweep carries the same key: a claim already
# holding a case variant when the retirement lands inherits
# at the sweep, live and in replay.
n = FIX.Nursery()
n.observe("r1", "old", X1, "root-a", parents=(), observed_at=1.0)
n.observe("r2", "old", X1, "root-b", parents=(), observed_at=2.0)
n.promote("old", actor="root-a")
n.observe("h1", "holder", "Café Society", "root-a", parents=(),
          observed_at=2.5)
n.request_retirement("old", source_id="root-a",
                     reason="survey complete")
n.retire("old", source_id="keeper", reason="survey complete")
check("claimB fix: retire sweep inherits onto a case-variant "
      "holder",
      "old" in n.associations["holder"].inherited_from
      and len(n.associations["holder"].consumed_roots) == 2)
snap = n.snapshot()
n2 = FIX.Nursery()
n2.rollback(snap)
check("claimB fix: the sweep history rolls back exact",
      n2.snapshot()["sha256"] == snap["sha256"]
      and "old" in n2.associations["holder"].inherited_from)

# The later-observation road (round-3 claim 2's shape): born on
# other content, then a whitespace variant of the retired
# content arrives -- inheritance follows, and rolls back exact.
n = FIX.Nursery()
n.observe("r1", "old", X1, "root-a", parents=(), observed_at=1.0)
n.observe("r2", "old", X1, "root-b", parents=(), observed_at=2.0)
n.promote("old", actor="root-a")
n.contradict("old", "dx", "unanswered doubt", source_id="root-c")
n.request_retirement("old", source_id="root-a",
                     reason="survey complete")
n.retire("old", source_id="keeper", reason="survey complete")
n.observe("m1", "late", "something else entirely", "root-a",
          parents=(), observed_at=3.0)
n.observe("m2", "late", "café society ", "root-a", parents=(),
          observed_at=4.0)
a = n.associations["late"]
check("claimB fix: a later trailing-space variant inherits "
      "on arrival",
      "old" in a.inherited_from and len(a.consumed_roots) == 2
      and sorted(a.contradictions) == ["dx"])
snap = n.snapshot()
n2 = FIX.Nursery()
n2.rollback(snap)
check("claimB fix: the later-observation history rolls "
      "back exact",
      n2.snapshot()["sha256"] == snap["sha256"]
      and "old" in n2.associations["late"].inherited_from)

print(f"\ntest_fixes_claude: {PASS} checks, ALL PASS")
