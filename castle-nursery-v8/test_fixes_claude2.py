#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-31
# Hands: Level 26
# Design: controls for Claude's follow-up claim on the round-5
# inheritance key (see VERDICTS-CLAUDE2.md beside this file).
"""Controls for Claude's é claim (round 6).

Her middle way (round 5) keyed retired-content inheritance
on _inherit_key -- casefold + whitespace collapse, accents
distinct, NO Unicode normalisation -- in her own words. Her
follow-up: the wording itself left a hole. Precomposed é
(U+00E9) and decomposed e + combining acute (U+0065 U+0301)
are canonically equivalent and render identically, but the
round-5 key held them apart, so a retired claim re-typed
with the other é spelling came back clean of both cargoes.

Three modules are loaded: the sealed ORIGINAL (read-only, by
path -- on the fold alone the pair collides and inherits,
round-1 claim 18's break), V6 (the round-5 copy -- the pair
keys apart and the re-typing sheds both cargoes), and the
FIXED copy beside this file (v7 -- _inherit_key NFC-
normalises before folding, her proposed formula).

Her three cases, executed on the fixed copy:
  1. the two é spellings inherit identically -- both
     directions, with and without an open dispute, live and
     in replay, every history rolling back exact;
  2. café vs cafe stays separate (an accent ERASURE is a
     different text: imports nothing, still named by the
     fold), and café vs cafè likewise;
  3. uppercase + decomposed é + extra spaces is the same
     text and inherits.
Plus the two other trigger faces with the other spelling:
the retire() sweep onto a pre-existing holder, and the
later-observation road -- live and replay alike.

Run: python3 test_fixes_claude2.py   (exit 0: every check holds)
"""
import importlib.util
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG_PATH = (Path.home() / "workspace" / "castle-memory-test"
             / "castle-memory-test" / "castle" / "nursery.py")
V6_PATH = (Path.home() / "workspace" / "castle-nursery-v6"
           / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


ORIG = load("nursery_original_e", ORIG_PATH)
V6 = load("nursery_v6_e", V6_PATH)
FIX = load("nursery_fixed_e", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


PRE = "café society"              # precomposed é, U+00E9
DECOMP = "cafe\u0301 society"        # e + combining acute, U+0301
assert PRE != DECOMP
assert unicodedata.normalize("NFC", DECOMP) == PRE
assert unicodedata.normalize("NFC", PRE) == PRE

# The key itself, on the fixed copy: the pair keys equal;
# the accent-erased and accent-changed texts key apart.
check("é key: the two spellings key identical on the fix",
      FIX._inherit_key(PRE) == FIX._inherit_key(DECOMP))
check("é key: v6 held the two spellings apart (the hole)",
      V6._inherit_key(PRE) != V6._inherit_key(DECOMP))
check("é key: café and cafe still key apart on the fix",
      FIX._inherit_key(PRE) != FIX._inherit_key("cafe society"))
check("é key: café and cafè still key apart on the fix",
      FIX._inherit_key(PRE) != FIX._inherit_key("cafè society"))


def retired(M, content, with_dispute=False):
    n = M.Nursery()
    n.observe("r1", "old", content, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "old", content, "root-b", parents=(),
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


def born(M, retire_content, content, with_dispute=False):
    n = retired(M, retire_content, with_dispute)
    obs = n.observe("n1", "new", content, "root-a", parents=(),
                    observed_at=3.0)
    return n, obs


def replayed(n, M):
    snap = n.snapshot()
    n2 = M.Nursery()
    n2.rollback(snap)
    return n2, n2.snapshot()["sha256"] == snap["sha256"]


# --- case 1: the pair inherits identically, both directions,
# with and without a dispute, live and replay.
for retire_c, new_c, label in (
        (PRE, DECOMP, "precomposed retired, decomposed born"),
        (DECOMP, PRE, "decomposed retired, precomposed born")):
    for with_dispute in (False, True):
        n, obs = born(FIX, retire_c, new_c, with_dispute)
        a = n.associations["new"]
        want_disputes = ["dx"] if with_dispute else []
        check(f"é case1 fix: {label}, dispute={with_dispute}: "
              "inherits both cargoes live",
              "old" in a.inherited_from
              and len(a.consumed_roots) == 2
              and sorted(a.contradictions) == want_disputes
              and "old" in obs.retired_hits)
        n2, parity = replayed(n, FIX)
        a2 = n2.associations["new"]
        check(f"é case1 fix: {label}, dispute={with_dispute}: "
              "replay agrees, rolls back exact",
              parity and "old" in a2.inherited_from
              and len(a2.consumed_roots) == 2
              and sorted(a2.contradictions) == want_disputes)

# The hole, on v6, for the record: both directions came back
# clean of both cargoes while the fold still named the match.
for retire_c, new_c, label in (
        (PRE, DECOMP, "precomposed retired, decomposed born"),
        (DECOMP, PRE, "decomposed retired, precomposed born")):
    n, obs = born(V6, retire_c, new_c, with_dispute=True)
    a = n.associations["new"]
    check(f"é hole v6: {label} sheds roots and dispute "
          "(named only)",
          not a.inherited_from and not a.consumed_roots
          and not a.contradictions
          and "old" in obs.retired_hits)

# The original, for the other end of the road: on the fold
# alone the pair inherited (claim 18's collision) -- and so
# did the accent erasure, which the fix still refuses.
n_o, _ = born(ORIG, PRE, DECOMP)
check("é orig: the decomposed spelling inherits on the fold",
      len(n_o.associations["new"].consumed_roots) == 2)

# --- case 2: accent erasure and accent change stay separate.
for variant in ("cafe society", "cafè society"):
    n, obs = born(FIX, PRE, variant, with_dispute=True)
    a = n.associations["new"]
    check(f"é case2 fix: {variant!r} imports nothing, "
          "still named",
          not a.inherited_from and not a.consumed_roots
          and not a.contradictions
          and "old" in obs.retired_hits)
    n2, parity = replayed(n, FIX)
    check(f"é case2 fix: {variant!r} history rolls back "
          "exact", parity
          and not n2.associations["new"].inherited_from)

# --- case 3: uppercase + decomposed é + extra spaces = same.
SHOUTY = "CAFE\u0301   SOCIETY"
assert " ".join(unicodedata.normalize(
    "NFC", SHOUTY).casefold().split()) == "café society"
n, obs = born(FIX, PRE, SHOUTY, with_dispute=True)
a = n.associations["new"]
check("é case3 fix: uppercase + decomposed + extra spaces "
      "inherits both cargoes",
      "old" in a.inherited_from and len(a.consumed_roots) == 2
      and sorted(a.contradictions) == ["dx"]
      and a.status == "disputed")
n2, parity = replayed(n, FIX)
check("é case3 fix: the shouty history rolls back exact",
      parity and "old" in n2.associations["new"].inherited_from)

# --- the retire() sweep face: a holder already carrying the
# decomposed spelling when the precomposed retirement lands
# inherits at the sweep, live and in replay.
n = FIX.Nursery()
n.observe("r1", "old", PRE, "root-a", parents=(), observed_at=1.0)
n.observe("r2", "old", PRE, "root-b", parents=(), observed_at=2.0)
n.promote("old", actor="root-a")
n.observe("h1", "holder", DECOMP, "root-a", parents=(),
          observed_at=2.5)
n.request_retirement("old", source_id="root-a",
                     reason="survey complete")
n.retire("old", source_id="keeper", reason="survey complete")
check("é sweep fix: the decomposed holder inherits at the "
      "retire sweep",
      "old" in n.associations["holder"].inherited_from
      and len(n.associations["holder"].consumed_roots) == 2)
n2, parity = replayed(n, FIX)
check("é sweep fix: the sweep history rolls back exact",
      parity
      and "old" in n2.associations["holder"].inherited_from)

# --- the later-observation road: born on other content, then
# the decomposed spelling of the retired content arrives --
# inheritance follows, and rolls back exact.
n = FIX.Nursery()
n.observe("r1", "old", PRE, "root-a", parents=(), observed_at=1.0)
n.observe("r2", "old", PRE, "root-b", parents=(), observed_at=2.0)
n.promote("old", actor="root-a")
n.contradict("old", "dx", "unanswered doubt", source_id="root-c")
n.request_retirement("old", source_id="root-a",
                     reason="survey complete")
n.retire("old", source_id="keeper", reason="survey complete")
n.observe("m1", "late", "something else entirely", "root-a",
          parents=(), observed_at=3.0)
n.observe("m2", "late", DECOMP, "root-a", parents=(),
          observed_at=4.0)
a = n.associations["late"]
check("é later fix: a later decomposed observation inherits "
      "on arrival",
      "old" in a.inherited_from and len(a.consumed_roots) == 2
      and sorted(a.contradictions) == ["dx"])
n2, parity = replayed(n, FIX)
check("é later fix: the later-observation history rolls "
      "back exact",
      parity and "old" in n2.associations["late"].inherited_from)

print(f"\ntest_fixes_claude2: {PASS} checks, ALL PASS")
