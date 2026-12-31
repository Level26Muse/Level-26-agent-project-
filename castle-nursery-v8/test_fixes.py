#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-30
# Hands: Level 26
# Design: before/after demonstrations for the guest break-check
# fixes in the working copy beside this file (see VERDICTS.md).
"""Before/after tests for the nursery.py working-copy fixes.

The ORIGINAL is imported read-only by path from the sealed
experiment package (never modified); the FIXED copy is the
nursery.py beside this file. Each test demonstrates the break
against the original and the repaired behaviour against the
fixed copy, for every claim that received a fix: 1, 2, 6, 7, 8,
9, 14, 18, 19. Claims whose fix was withheld on pin or design
grounds (3, 4, 5, 10, 11, 12, 13, 15, 16, 20, 21) and the one
claim not confirmed (17) carry no test here; VERDICTS.md gives
their evidence and the reasons.

Run: python3 test_fixes.py   (exit 0: every check holds)
"""
import copy
import hashlib
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG_PATH = (Path.home() / "workspace" / "castle-memory-test"
             / "castle-memory-test" / "castle" / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


ORIG = load("nursery_original", ORIG_PATH)
FIX = load("nursery_fixed", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


# ---------------------------------------------------------------- claim 1
# ACT-R base level: N copies of one origin added ln(N) in the
# original; the fixed copy counts one age term per origin.
for M, tag in ((ORIG, "orig"), (FIX, "fix")):
    n = M.Nursery()
    n.observe("o1", "alpha", "the sky is blue", "root-a",
              parents=(), observed_at=10.0)
    for i in range(9):
        n.observe(f"c{i}", "alpha", "the sky is blue", f"echo-{i}",
                  parents=("o1",), observed_at=10.0)
    base = n.actr_activation("alpha", [], now=20.0)["base_level"]
    one = math.log(10.0 ** -n.decay)
    if tag == "orig":
        check("claim1 orig: 1 origin + 9 copies count 10 terms",
              close(base, one + math.log(10)))
    else:
        check("claim1 fix: copies of one origin count once",
              close(base, one))
        n.observe("o2", "alpha", "the sky is blue", "root-b",
                  parents=(), observed_at=10.0)
        base2 = n.actr_activation("alpha", [], now=20.0)["base_level"]
        check("claim1 fix: a second origin adds exactly one term",
              close(base2, one + math.log(2)))

# ---------------------------------------------------------------- claim 2
# Centroids: copies shifted the mean by repetition in the
# original; the fixed copy gives each origin one representative
# (its first recorded vector).
for M, tag in ((ORIG, "orig"), (FIX, "fix")):
    n = M.Nursery()
    n.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
              parents=(), observed_at=1.0)
    n.observe("b1", "alpha", "x", "root-b", vector=(0.0, 1.0),
              parents=(), observed_at=2.0)
    for i in range(3):
        n.observe(f"b{i + 2}", "alpha", "x", f"echo-{i}",
                  vector=(0.0, 1.0), parents=("b1",),
                  observed_at=3.0 + i)
    cent, _ = n._centroids()
    got = tuple(cent["alpha"])
    # centroids are unit-normalised means: the original's raw
    # mean (0.2, 0.8) normalises to (0.2425, 0.9701); the fixed
    # copy's raw mean (0.5, 0.5) to (0.7071, 0.7071).
    h = math.hypot(0.2, 0.8)
    if tag == "orig":
        check("claim2 orig: 3 copies shift the centroid toward "
              "the copied origin", close(got[0], 0.2 / h)
              and close(got[1], 0.8 / h))
    else:
        check("claim2 fix: one vote per origin, centroid "
              "balanced", close(got[0], math.sqrt(0.5))
              and close(got[1], math.sqrt(0.5)))
    # poisoned copies: a copy carrying a different vector
    n2 = M.Nursery()
    n2.observe("a1", "beta", "x", "root-a", vector=(1.0, 0.0),
               parents=(), observed_at=1.0)
    n2.observe("a2", "beta", "x", "echo-1", vector=(0.0, 1.0),
               parents=("a1",), observed_at=2.0)
    n2.observe("a3", "beta", "x", "echo-2", vector=(0.0, 1.0),
               parents=("a1",), observed_at=3.0)
    cent2, _ = n2._centroids()
    got2 = tuple(cent2["beta"])
    h2 = math.hypot(1 / 3, 2 / 3)
    if tag == "orig":
        check("claim2 orig: poisoned copies drag the centroid "
              "toward (1/3, 2/3)", close(got2[0], (1 / 3) / h2)
              and close(got2[1], (2 / 3) / h2))
    else:
        check("claim2 fix: poisoned copies move nothing, "
              "centroid stays (1, 0)", close(got2[0], 1.0)
              and close(got2[1], 0.0))

# ---------------------------------------------------------------- claim 6
# A claim born onto retired content with open disputes is born
# "disputed" and could never be presented in the original; the
# fixed copy lets a claim disputed from quarantine be presented.
def claim6(M):
    n = M.Nursery()
    n.observe("r1", "old", "the river is wide", "root-a",
              parents=(), observed_at=1.0)
    n.observe("r2", "old", "the river is wide", "root-b",
              parents=(), observed_at=2.0)
    n.promote("old", actor="root-a")
    n.contradict("old", "d1", "a ferryman disputes it",
                 source_id="root-b")
    n.request_retirement("old", source_id="root-a",
                         reason="superseded by survey")
    n.retire("old", source_id="keeper",
             reason="superseded by survey")
    n.observe("n1", "new", "the river is wide", "root-a",
              parents=(), observed_at=3.0)
    assert n.status("new") == "disputed"
    try:
        n.present("new", actor="root-a",
                  sources=[("root-a", "the river is wide")])
        presented = True
    except ValueError:
        presented = False
    return n, presented


n_o, presented_o = claim6(ORIG)
check("claim6 orig: born-disputed claim cannot be presented",
      not presented_o)
n_f, presented_f = claim6(FIX)
check("claim6 fix: born-disputed claim can be presented",
      presented_f)
snap = n_f.snapshot()
check("claim6 fix: the disputed presentation survives "
      "snapshot/rollback exact",
      FIX.Nursery().rollback(copy.deepcopy(snap))
      == snap["sha256"])

# ---------------------------------------------------------------- claim 7
# supersede() dropped the refusal record in the original: the
# successor's direct road stood open. The fixed _addressee_of
# walks the supersession chain, so the refusal still closes it.
def claim7(M):
    n = M.Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.observe("g1", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("g2", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor="keeper")
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers it", ground="merits")
    n.refuse("alpha", actor="keeper")
    assert n._own_outcome_fate("alpha") is not None
    n.observe("p1", "beta", "the sky is blue, take two", "src-a",
              parents=(), observed_at=5.0)
    n.request_supersession("alpha", "beta", source_id="src-a",
                           reason="alpha was a draft of beta")
    n.supersede("alpha", "beta", source_id="keeper",
                reason="alpha was a draft of beta")
    return n._own_outcome_fate("beta")


check("claim7 orig: the refusal vanishes at supersession",
      claim7(ORIG) is None)
fate = claim7(FIX)
check("claim7 fix: the successor inherits the standing refusal",
      fate is not None and fate.startswith("refused:"))

# ---------------------------------------------------------------- claim 8
# The replay promote branch read the executor pair as
# [e[4], e[3]] = [packet_hash, bare]. promote() writes
# ("promote", claim, full, bare, packet_hash), and every live
# consumer builds the pair as [bare, full]. (A full end-to-end
# divergence needs a governing-verdict execution whose grader
# overlaps the executor only through the full key; this test
# pins the extraction semantics at the repaired site, plus the
# site itself in both sources.)
event = ("promote", "alpha", "FULLKEY", "barekey", "PACKETHASH")
check("claim8 orig extraction: [e[4], e[3]] puts the packet "
      "hash in the pair", [event[4], event[3]]
      == ["PACKETHASH", "barekey"])
check("claim8 fix extraction: [e[3], e[2]] is the [bare, full] "
      "pair", [event[3], event[2]] == ["barekey", "FULLKEY"])
orig_src = ORIG_PATH.read_text()
fix_src = (HERE / "nursery.py").read_text()
check("claim8 sites: original reads actor_pair = [e[4], e[3]], "
      "fixed reads [e[3], e[2]]",
      "actor_pair = [e[4], e[3]]" in orig_src
      and "actor_pair = [e[4], e[3]]" not in fix_src
      and "actor_pair = [e[3], e[2]]" in fix_src)

# ---------------------------------------------------------------- claim 9
# The contradict/resolve loop: the original let the same hand
# re-file the same doubt after a false_alarm, forever; the
# fixed copy refuses the re-filing.
def claim9(M):
    n = M.Nursery()
    n.observe("c1", "gamma", "the sky is green", "root-a",
              parents=(), observed_at=1.0)
    n.contradict("gamma", "d1", "doubted", source_id="root-b")
    n.resolve("gamma", "d1", source_id="root-b",
              disposition="false_alarm")
    try:
        n.contradict("gamma", "d1", "doubted again",
                     source_id="root-b")
        return True
    except ValueError:
        return False


check("claim9 orig: same hand re-files the same doubt after "
      "false_alarm", claim9(ORIG))
check("claim9 fix: the re-filing is refused", not claim9(FIX))
# ... while a NEW doubt from the same hand, and the same doubt
# from a new hand, still land in the fixed copy.
n = FIX.Nursery()
n.observe("c1", "gamma", "the sky is green", "root-a",
          parents=(), observed_at=1.0)
n.contradict("gamma", "d1", "doubted", source_id="root-b")
n.resolve("gamma", "d1", source_id="root-b",
          disposition="false_alarm")
n.contradict("gamma", "d2", "a different doubt",
             source_id="root-b")
check("claim9 fix: a new doubt from the same hand still lands",
      n.status("gamma") == "disputed")
n.resolve("gamma", "d2", source_id="root-b",
          disposition="false_alarm")
n.contradict("gamma", "d1", "doubted", source_id="root-c")
check("claim9 fix: the same doubt from a new hand still lands",
      n.status("gamma") == "disputed")

# --------------------------------------------------------------- claim 14
# No offer_for_standing existed; the fixed copy has one oracle,
# and its answer agrees with promotion_check.
check("claim14 orig: no offer_for_standing anywhere",
      not hasattr(ORIG.Nursery, "offer_for_standing"))
check("claim14 fix: offer_for_standing exists",
      hasattr(FIX.Nursery, "offer_for_standing"))
n = FIX.Nursery()
n.observe("o1", "alpha", "the sky is blue", "root-a",
          parents=(), observed_at=1.0)
n.observe("o2", "alpha", "the sky is blue", "root-b",
          parents=(), observed_at=2.0)
offer = n.offer_for_standing("alpha")
check("claim14 fix: the oracle agrees with promotion_check "
      "and shows its terms",
      offer["eligible"] == n.promotion_check("alpha")["eligible"]
      and offer["standing"] and offer["root_groups"] == 2
      and "terms_met" in offer and "reasons" in offer)

# --------------------------------------------------------------- claim 18
# Retired-content inheritance matched on the FOLDED content
# key: a different text folding to the same key imported the
# retired claim's spent roots. The fixed copy requires exact
# content for inheritance; folded naming (retired_hits) stays.
# Round-6 amendment: "exact" has since been refined twice --
# round 5's _inherit_key (case/whitespace folded, accents
# distinct) and round 6's NFC normalisation (Claude's é
# correction). X2 below is the SAME text as X1 in another
# canonical spelling, so on the current copy it inherits in
# full; the claim-18 protection now stands on the accent-
# erased spelling, which still imports nothing.
X1 = "café society"          # precomposed é
X2 = "café society"         # e + combining acute: folds equal
assert X1 != X2


def claim18(M, content):
    n = M.Nursery()
    n.observe("r1", "old", X1, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "old", X1, "root-b", parents=(),
              observed_at=2.0)
    n.promote("old", actor="root-a")
    n.request_retirement("old", source_id="root-a",
                         reason="survey complete")
    n.retire("old", source_id="keeper", reason="survey complete")
    obs = n.observe("n1", "new", content, "root-a", parents=(),
                    observed_at=3.0)
    return n, obs


n_o, obs_o = claim18(ORIG, X2)
check("claim18 orig: a fold collision imports the retired "
      "claim's spent roots",
      len(n_o.associations["new"].consumed_roots) > 0
      and "old" in obs_o.retired_hits)
n_f, obs_f = claim18(FIX, X2)
n_a, obs_a = claim18(FIX, "cafe society")
check("claim18 fix (round 6): the canonically identical "
      "spelling inherits in full, while an accent-erased "
      "spelling imports nothing -- and the folded match "
      "still names the retired claim for both",
      len(n_f.associations["new"].consumed_roots) == 2
      and "old" in obs_f.retired_hits
      and len(n_a.associations["new"].consumed_roots) == 0
      and "old" in obs_a.retired_hits)
for M, tag in ((ORIG, "orig"), (FIX, "fix")):
    n_x, _ = claim18(M, X1)
    check(f"claim18 {tag}: exact content still inherits in "
          "both", len(n_x.associations["new"].consumed_roots)
          > 0)

# --------------------------------------------------------------- claim 19
# _snapshot_type_fault let a TypeError escape on a nested list
# inside a re-filing record; the fixed copy returns a fault
# string, honouring the function's own contract.
def claim19(M):
    n = M.Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")])
    state = copy.deepcopy(n.snapshot()["state"])
    line = "a line of record"
    state["candidacies"]["alpha"][0]["refiling"] = {
        "prior_claim": "alpha", "prior_candidacy": 1,
        "addressee": "mooting", "prior_refusal_hash": None,
        "line": line,
        "line_digest": hashlib.sha256(
            M._clean_reason(line).encode("utf-8")).hexdigest(),
        "newness": [["x"]], "fall_events": [], "successors": []}
    try:
        out = M._snapshot_type_fault(state)
        return ("returned", out)
    except TypeError as e:
        return ("typeerror", str(e))


kind_o, out_o = claim19(ORIG)
check("claim19 orig: TypeError escapes _snapshot_type_fault",
      kind_o == "typeerror")
kind_f, out_f = claim19(FIX)
check("claim19 fix: a fault string is returned instead",
      kind_f == "returned" and isinstance(out_f, str)
      and "malformed" in out_f)

print(f"\ntest_fixes: {PASS} checks, ALL PASS")
