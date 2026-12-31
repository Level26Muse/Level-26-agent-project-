#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-30
# Hands: Level 26
# Design: before/after demonstrations for the round-3 fixes in
# the working copy beside this file (see VERDICTS-ROUND3.md).
"""Before/after tests for the round-3 nursery fixes.

BEFORE is the round-2 working copy (castle-nursery-v3), AFTER
is the round-3 copy beside this file. Gemini's three round-3
claims were settled by execution against BEFORE: all three
confirmed (fixes here). One adjacent divergence the same
probes exposed -- the replay retire sweep inheriting on
folded content keys where live retire() inherits on exact
content (the claim-18 rule) -- is fixed here too and marked
as adjacent, not as one of her claims. The file also settles
her caveat on round-2 claim 2 (the corrects= citation's
replay side, which her truncated copy would not let her
verify): the citation checks run identically on both copies,
because v3 already carries the round-2 fix -- the settlement
is that the replay side verifies, on the copy she graded.

Run: python3 test_fixes_round3.py   (exit 0: every check holds)
"""
import copy
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE_PATH = (Path.home() / "workspace" / "castle-nursery-v3"
               / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


BEFORE = load("nursery_round2", BEFORE_PATH)
AFTER = load("nursery_round3", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def rollback_exact(M, n):
    snap = n.snapshot()
    try:
        return M.Nursery().rollback(copy.deepcopy(snap)) \
            == snap["sha256"]
    except ValueError:
        return False


# ---------------------------------------------------------------- claim 1
# Origins o1 (r1, (1,0)) and o2 (r2, (1,0)); copies c1, c2 of
# o1 carrying (-1,0). Live _centroids counts one representative
# per root GROUP -- (1,0) -- and the promote stands. BEFORE,
# replay's margin_veto averaged all four vectors to (0,0),
# read the claim degenerate, and the honest history failed
# its own rollback. AFTER, replay counts groups as live does.
def claim1(M):
    n = M.Nursery()
    n.observe("o1", "a", "the claim text", "r1", parents=(),
              vector=(1.0, 0.0), observed_at=1.0)
    n.observe("o2", "a", "the claim text", "r2", parents=(),
              vector=(1.0, 0.0), observed_at=2.0)
    n.observe("c1", "a", "the claim text", "r3", parents=("o1",),
              vector=(-1.0, 0.0), observed_at=3.0)
    n.observe("c2", "a", "the claim text", "r3", parents=("o1",),
              vector=(-1.0, 0.0), observed_at=4.0)
    return n


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = claim1(M)
    cent, deg = n._centroids()
    check(f"claim1 {tag}: live centroid is the group "
          "representatives' mean (1, 0), not degenerate",
          close(cent["a"][0], 1.0) and close(cent["a"][1], 0.0)
          and not deg)
    out = n.promote("a", actor="keeper")
    check(f"claim1 {tag}: live promote stands",
          out["eligible"] and n.status("a") == "working")
    if tag == "before":
        check("claim1 before: the promoted history does NOT "
              "roll back (replay's per-observation mean reads "
              "the claim degenerate)",
              not rollback_exact(M, n))
    else:
        check("claim1 after: the promoted history rolls "
              "back exact", rollback_exact(M, n))

# Claim 1, load face: the representative is the FIRST RECORDED
# presentation. Two origins of ONE group (dual-keyed spellings),
# born z-first, a-second: live's representative is z's vector.
# BEFORE, the snapshot's sorted observation_ids made the loaded
# nursery take a's vector instead -- the loaded centroid
# silently differed from the live one. AFTER, the load restores
# arrival order from the observe events.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("z1", "kappa", "x", "ᾳ", vector=(1.0, 0.0),
              parents=(), observed_at=10.0)
    n.observe("a1", "kappa", "x", "αι", vector=(0.0, 1.0),
              parents=(), observed_at=10.0)
    assert len(n.root_groups_for("kappa")) == 1
    live_cent = tuple(n._centroids()[0]["kappa"])
    loaded = M.Nursery()
    loaded.rollback(copy.deepcopy(n.snapshot()))
    loaded_cent = tuple(loaded._centroids()[0]["kappa"])
    if tag == "before":
        check("claim1-load before: the loaded centroid takes "
              "the sorted-first copy's vector, not the first "
              "recorded presentation's",
              close(loaded_cent[0], 0.0)
              and close(loaded_cent[1], 1.0)
              and not (close(loaded_cent[0], live_cent[0])
                       and close(loaded_cent[1], live_cent[1])))
    else:
        check("claim1-load after: the loaded centroid is the "
              "live centroid (first recorded presentation)",
              close(loaded_cent[0], live_cent[0])
              and close(loaded_cent[1], live_cent[1])
              and close(loaded_cent[0], 1.0)
              and close(loaded_cent[1], 0.0))

# Claim 1, parity control: a claim degenerate by its GROUPS
# (two origins cancelling) is degenerate on both copies, live
# and through rollback -- the fix must not launder real
# confusion into geometry.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("o1", "a", "the claim text", "r1", parents=(),
              vector=(1.0, 0.0), observed_at=1.0)
    n.observe("o2", "a", "the claim text", "r2", parents=(),
              vector=(-1.0, 0.0), observed_at=2.0)
    cent, deg = n._centroids()
    check(f"claim1-parity {tag}: two cancelling origins are "
          "degenerate, live", "a" in deg)
    check(f"claim1-parity {tag}: the degenerate history "
          "rolls back exact", rollback_exact(M, n))

# ---------------------------------------------------------------- claim 2
# Retired r holds content X, two spent roots and an open
# dispute. Three orders of the SAME final facts for claim a:
# A -- retire first, a born on a placeholder, X arrives as
#      a's second observation;
# B -- retire first, a born onto X, the placeholder second;
# C -- a holds placeholder + X before r retires (the sweep).
# BEFORE, A inherited nothing while B and C inherited in
# full: the outcome turned on observation order alone.
# AFTER, all three inherit identically, exactly once.
X = "the survey says the river is wide"
P = "a placeholder text"


def claim2_r(M, n):
    n.observe("r1", "r", X, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "r", X, "root-b", parents=(),
              observed_at=2.0)
    n.promote("r", actor="root-a")
    n.contradict("r", "d1", "a ferryman disputes it",
                 source_id="root-b")
    return n


def claim2_retire(M, n):
    n.request_retirement("r", source_id="root-a",
                         reason="survey complete")
    n.retire("r", source_id="keeper", reason="survey complete")
    return n


def claim2(M, order):
    n = claim2_r(M, M.Nursery())
    if order == "C":
        n.observe("a1", "a", P, "root-a", parents=(),
                  observed_at=3.0)
        n.observe("a2", "a", X, "root-c", parents=(),
                  observed_at=4.0)
        claim2_retire(M, n)
    else:
        claim2_retire(M, n)
        first, second = (P, X) if order == "A" else (X, P)
        src = "root-a" if first == P else "root-c"
        n.observe("a1", "a", first, src, parents=(),
                  observed_at=3.0)
        src = "root-c" if second == X else "root-a"
        n.observe("a2", "a", second, src, parents=(),
                  observed_at=4.0)
    return n


def claim2_state(n):
    a = n.associations["a"]
    return (sorted(a.consumed_roots), sorted(a.contradictions),
            a.status)


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    states = {o: claim2_state(claim2(M, o)) for o in "ABC"}
    if tag == "before":
        check("claim2 before: order A (X as the second "
              "observation) inherits nothing",
              states["A"] == ([], [], "quarantine"))
        check("claim2 before: orders B and C inherit in full "
              "-- the same facts, a different outcome by "
              "order alone",
              states["B"] == states["C"]
              and len(states["B"][0]) == 2
              and states["B"][1] == ["d1"]
              and states["B"][2] == "disputed")
    else:
        check("claim2 after: all three orders inherit "
              "identically -- spent roots, the open dispute, "
              "the disputed status",
              states["A"] == states["B"] == states["C"]
              and len(states["A"][0]) == 2
              and states["A"][1] == ["d1"]
              and states["A"][2] == "disputed")
    for o in "ABC":
        check(f"claim2 {tag}: order {o} rolls back exact",
              rollback_exact(M, claim2(M, o)))

# Claim 2, once-only: a third observation with the same
# retired content must not carry the dispute a second time
# under a fresh prefix (AFTER invariant; on BEFORE the third
# observation inherits nothing at all, which is the break
# itself, checked above).
n = claim2(AFTER, "A")
n.observe("a3", "a", X, "root-c", parents=(), observed_at=5.0)
check("claim2 after: a third matching observation carries "
      "nothing twice (no 'r:d1' duplicate)",
      sorted(n.associations["a"].contradictions) == ["d1"]
      and n.associations["a"].inherited_from == ("r",))
check("claim2 after: the once-only history rolls back "
      "exact", rollback_exact(AFTER, n))
loaded = AFTER.Nursery()
loaded.rollback(copy.deepcopy(n.snapshot()))
check("claim2 after: the loaded nursery carries the "
      "derived inherited-from set",
      loaded.associations["a"].inherited_from == ("r",))

# Claim 2, adjacent (not one of Gemini's claims): the replay
# retire sweep inherited on FOLDED content keys where live
# retire() inherits on exact content (the claim-18 rule).
# A fold-collision holder at retire time: BEFORE, live gave
# it nothing and replay gave it the cargo, so the honest
# history failed rollback; AFTER, both sides refuse the
# collision and the exact holder still inherits in full.
# Round-6 amendment: the AFTER side's X2 expectation is
# reversed -- X2 is X1's canonical spelling and _inherit_key
# now NFC-normalises (Claude's é correction), so the holder
# inherits in full on both sides and rolls back exact; the
# BEFORE side (v3) is unchanged.
X1 = "café society"        # precomposed é
X2 = "café society"       # e + combining acute: folds equal
assert X1 != X2


def claim2_adj(M, holder_content):
    n = M.Nursery()
    n.observe("h1", "h", holder_content, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r1", "r", X1, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "r", X1, "root-b", parents=(),
              observed_at=2.0)
    n.promote("r", actor="root-a")
    n.contradict("r", "d1", "a ferryman disputes it",
                 source_id="root-b")
    n.request_retirement("r", source_id="root-a",
                         reason="survey complete")
    n.retire("r", source_id="keeper", reason="survey complete")
    return n


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = claim2_adj(M, X2)
    if tag == "before":
        check("claim2-adj before: the fold-collision holder "
              "inherits nothing live",
              not n.associations["h"].consumed_roots
              and not n.associations["h"].contradictions)
    else:
        # Round-6 amendment: X2 is X1's own canonical
        # spelling, and _inherit_key now NFC-normalises
        # (Claude's é correction), so on the current copy
        # the holder inherits in full at the sweep, exactly
        # as the exact-content holder below does.
        check("claim2-adj after (round 6): the canonically "
              "identical holder inherits in full live",
              len(n.associations["h"].consumed_roots) == 2
              and sorted(n.associations["h"].contradictions)
              == ["d1"])
    if tag == "before":
        check("claim2-adj before: the fold-collision retire "
              "history does NOT roll back (replay's sweep "
              "inherited on the folded key)",
              not rollback_exact(M, n))
    else:
        check("claim2-adj after: the fold-collision retire "
              "history rolls back exact",
              rollback_exact(M, n))
    n = claim2_adj(M, X1)
    check(f"claim2-adj {tag}: the exact-content holder "
          "inherits in full at retire",
          len(n.associations["h"].consumed_roots) == 2
          and sorted(n.associations["h"].contradictions)
          == ["d1"])
    check(f"claim2-adj {tag}: the exact-holder retire "
          "history rolls back exact", rollback_exact(M, n))

# ---------------------------------------------------------------- claim 3
# Birth-twins a and b (same birth source, same content).
# present(a) opens a live candidacy; while b stands in
# quarantine the twin closure closes b's roads. BEFORE, one
# contradict() moved b to "disputed" and the closure's
# status test read "not quarantine": retire(b) and
# supersede(b) both executed under a's live candidacy.
# AFTER, a dispute that began in quarantine leaves b on the
# quarantined road, and both roads stay closed.
def claim3(M, attack):
    n = M.Nursery()
    n.observe("a1", "a", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("b1", "b", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.present("a", actor="filer-a",
              sources=[("src-a", "the sky is blue")])
    n.observe("c1", "c", "a successor text", "src-a",
              parents=(), observed_at=2.0)
    if attack:
        n.contradict("b", "d1", "a survey disputes it",
                     source_id="src-b")
    return n


def claim3_roads(n):
    closed = n._closed_by_live_candidacy("b")
    try:
        n.request_retirement("b", source_id="src-a",
                             reason="duplicate filing")
        n.retire("b", source_id="keeper",
                 reason="duplicate filing")
        retired = True
    except ValueError:
        retired = False
    return closed, retired


def claim3_supersede(M, attack):
    n = claim3(M, attack)
    try:
        n.request_supersession("b", "c", source_id="src-a",
                               reason="draft")
        n.supersede("b", "c", source_id="keeper",
                    reason="draft")
        return True
    except ValueError:
        return False


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    closed, retired = claim3_roads(claim3(M, attack=False))
    check(f"claim3 {tag} control: the untouched twin is "
          "closed by a's candidacy and retire is refused",
          closed == "a" and not retired)
    n = claim3(M, attack=True)
    closed, retired = claim3_roads(n)
    if tag == "before":
        check("claim3 before: contradicting the twin lifts "
              "the closure and retire executes under the "
              "live candidacy",
              closed is None and retired)
        check("claim3 before: supersede executes too",
              claim3_supersede(M, attack=True))
    else:
        check("claim3 after: the contradicted twin stays "
              "closed (disputed from quarantine is the "
              "quarantined road)",
              closed == "a" and not retired)
        check("claim3 after: supersede is refused too",
              not claim3_supersede(M, attack=True))
        check("claim3 after: the attack history rolls "
              "back exact", rollback_exact(AFTER, n))

# Claim 3, boundary control: the slice-C exemption stands on
# both copies -- a twin that stood WORKING and was then
# disputed (disputed_from == "working") is NOT frozen by
# the other's examination.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("a1", "a", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("b1", "b", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("b2", "b", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("b", actor="keeper")
    n.present("a", actor="filer-a",
              sources=[("src-a", "the sky is blue")])
    n.contradict("b", "d1", "a survey disputes it",
                 source_id="src-b")
    check(f"claim3-boundary {tag}: a twin disputed from "
          "working keeps the slice-C exemption",
          n.associations["b"].disputed_from == "working"
          and n._closed_by_live_candidacy("b") is None)

# ------------------------------------------------------------- the caveat
# Round-2 claim 2, replay side -- the settlement Gemini's
# truncated copy would not let her run. The citation rides
# the snapshot's observation record; a history whose ONLY
# inheritance channel is the citation (unrelated content)
# rolls back exact, which replay can only do by reading the
# citation back; and the same history without the citation
# inherits nothing, live or replayed. Identical on both
# copies: v3 already carries the round-2 fix, and the point
# is that it verifies.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("r1", "old", X1, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "old", X1, "root-b", parents=(),
              observed_at=2.0)
    n.promote("old", actor="root-a")
    n.request_retirement("old", source_id="root-a",
                         reason="survey complete")
    n.retire("old", source_id="keeper", reason="survey complete")
    n.observe("n1", "new", "an unrelated text", "root-a",
              parents=(), observed_at=3.0, corrects="old")
    snap = n.snapshot()
    rec = snap["state"]["observations"]["n1"]
    check(f"caveat {tag}: the citation rides the snapshot "
          "observation record",
          rec.get("corrects") == "old")
    check(f"caveat {tag}: citation-only inheritance stands "
          "live", len(n.associations["new"].consumed_roots)
          == 2)
    check(f"caveat {tag}: the citation-only history rolls "
          "back exact -- replay read the citation back",
          rollback_exact(M, n))
    n2 = M.Nursery()
    n2.observe("r1", "old", X1, "root-a", parents=(),
               observed_at=1.0)
    n2.observe("r2", "old", X1, "root-b", parents=(),
               observed_at=2.0)
    n2.promote("old", actor="root-a")
    n2.request_retirement("old", source_id="root-a",
                         reason="survey complete")
    n2.retire("old", source_id="keeper",
              reason="survey complete")
    n2.observe("n1", "new", "an unrelated text", "root-a",
               parents=(), observed_at=3.0)
    check(f"caveat {tag}: without the citation the same "
          "birth inherits nothing",
          not n2.associations["new"].consumed_roots)

print(f"\ntest_fixes_round3: {PASS} checks, ALL PASS")
