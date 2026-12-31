#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-30
# Hands: Level 26
# Design: before/after demonstrations for the round-2 fixes in
# the working copy beside this file (see VERDICTS-ROUND2.md).
"""Before/after tests for the round-2 nursery fixes.

BEFORE is the round-1 working copy (castle-nursery-v2), AFTER
is the round-2 copy beside this file. Gemini's five round-2
claims were settled by execution against BEFORE: claims 1, 2
and 5 confirmed (fixes here), claims 3 and 4 not confirmed
(controls here -- the behaviour is identical on both copies,
and the record in VERDICTS-ROUND2.md says why each claim
fails). Rollback parity is part of claims 1 and 2: both fixes
had a replay face, and both are exercised here.

Run: python3 test_fixes_round2.py   (exit 0: every check holds)
"""
import copy
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE_PATH = (Path.home() / "workspace" / "castle-nursery-v2"
               / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


BEFORE = load("nursery_round1", BEFORE_PATH)
AFTER = load("nursery_round2", HERE / "nursery.py")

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
# A re-filing on the successor of a REFUSED claim: BEFORE
# recorded it under the successor's key with the ancestor's
# candidacy number, and the materiality verdict died on
# KeyError: 'refusal'. AFTER names the ancestor, the verdict
# lands, the road completes, and the history rolls back exact.
def claim1(M):
    n = M.Nursery()
    n.observe("g1", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("g2", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor="keeper")
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers it", ground="merits")
    n.refuse("alpha", actor="keeper")
    refusal_hash = M._packet_version(
        n._candidacies["alpha"][0]["refusal"])
    n.observe("p1", "beta", "the sky is blue, take two", "src-a",
              parents=(), observed_at=5.0)
    n.observe("p2", "beta", "the sky is blue, take two", "src-b",
              parents=(), observed_at=6.0)
    n.request_supersession("alpha", "beta", source_id="src-a",
                           reason="alpha was a draft of beta")
    n.supersede("alpha", "beta", source_id="keeper",
                reason="alpha was a draft of beta")
    n.present("beta", actor="filer-a",
              sources=[("src-c", "a fresh measurement of the sky")],
              prior_refusal=refusal_hash,
              line="new evidence: a fresh measurement",
              successors=())
    return n


n_b = claim1(BEFORE)
rec_b = n_b._candidacies["beta"][-1]["refiling"]
check("claim1 before: the re-filing is recorded under the "
      "successor's key", rec_b["prior_claim"] == "beta")
try:
    n_b.verdict("beta", value="reopened", actor="grader-b",
                reason="the new evidence is material")
    raised_b = None
except KeyError as e:
    raised_b = e
check("claim1 before: the materiality verdict dies on "
      "KeyError: 'refusal'", raised_b is not None
      and raised_b.args == ("refusal",))
check("claim1 before: the history does not roll back",
      not rollback_exact(BEFORE, claim1(BEFORE)))

n_a = claim1(AFTER)
rec_a = n_a._candidacies["beta"][-1]["refiling"]
check("claim1 after: the re-filing names the ancestor that "
      "holds the candidacy", rec_a["prior_claim"] == "alpha"
      and rec_a["prior_candidacy"] == 1)
n_a.verdict("beta", value="reopened", actor="grader-b",
            reason="the new evidence is material")
check("claim1 after: the materiality verdict lands",
      n_a._candidacies["beta"][-1]["materiality"] == "reopened")
n_a.verdict("beta", value="promote", actor="grader-c",
            reason="the fresh measurement carries it")
n_a.promote("beta", actor="keeper")
check("claim1 after: the successor's road completes to "
      "working", n_a.status("beta") == "working")
check("claim1 after: the completed road rolls back exact",
      rollback_exact(AFTER, n_a))

# ------------------------------------------------------- claim 1 (mooting)
# The mooted variant carried the same mis-keyed record; the
# mooting-for road has no materiality seat, so nothing crashed
# -- the record itself was the break.
def claim1_moot(M):
    n = M.Nursery()
    n.observe("s1", "settler", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("s2", "settler", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("settler", actor="keeper")
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=["settler"])
    n.moot("alpha", settler="settler", relation="for",
           actor="src-a",
           reason="the settler carries the point")
    n.observe("p1", "beta", "the sky is blue, take two", "src-a",
              parents=(), observed_at=5.0)
    n.request_supersession("alpha", "beta", source_id="src-a",
                           reason="alpha was a draft of beta")
    n.supersede("alpha", "beta", source_id="keeper",
                reason="alpha was a draft of beta")
    n.present("beta", actor="filer-a",
              sources=[("src-c", "a fresh measurement")],
              line="new evidence: a fresh measurement",
              successors=())
    return n._candidacies["beta"][-1]["refiling"]


check("claim1-moot before: record keyed to the successor",
      claim1_moot(BEFORE)["prior_claim"] == "beta")
check("claim1-moot after: record keyed to the ancestor",
      claim1_moot(AFTER)["prior_claim"] == "alpha")

# ---------------------------------------------------------------- claim 2
# Explicit corrects= on a fold collision: BEFORE inherited
# nothing (the claim-18 fix's hits-membership guard swallowed
# the citation); AFTER inherits in full. And the replay faces:
# BEFORE, no corrects= history and no fold-collision birth
# could roll back at all; AFTER, both roll back exact.
X1 = "café society"        # precomposed é
X2 = "café society"       # e + combining acute: folds equal
assert X1 != X2


def claim2(M, content, use_corrects):
    n = M.Nursery()
    n.observe("r1", "old", X1, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "old", X1, "root-b", parents=(),
              observed_at=2.0)
    n.promote("old", actor="root-a")
    n.request_retirement("old", source_id="root-a",
                         reason="survey complete")
    n.retire("old", source_id="keeper", reason="survey complete")
    kw = {"corrects": "old"} if use_corrects else {}
    n.observe("n1", "new", content, "root-a", parents=(),
              observed_at=3.0, **kw)
    return n


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    spent = claim2(M, X2, True).associations["new"].consumed_roots
    if tag == "before":
        check("claim2 before: corrects= on a fold collision "
              "inherits nothing", len(spent) == 0)
    else:
        check("claim2 after: corrects= on a fold collision "
              "inherits the spent roots", len(spent) == 2)
    for content, uc, label in (
            (X2, False, "fold collision, no citation"),
            (X1, True, "exact content + citation"),
            ("an unrelated text", True,
             "unrelated content + citation")):
        got = claim2(M, content, uc).associations[
            "new"].consumed_roots
        # Round-6 amendment: on the current copy the X2 cell
        # inherits 2 without a citation -- X2 is X1's own
        # canonical spelling (NFC-normalised _inherit_key,
        # Claude's é correction), no longer a stranger's
        # collision. The BEFORE copy (v2) still inherits 0.
        want = 0 if (content is X2 and not uc
                     and tag == "before") else 2
        check(f"claim2 {tag}: {label} inherits {want}",
              len(got) == want)
check("claim2 before: a corrects= history does not roll back",
      not rollback_exact(BEFORE, claim2(BEFORE,
                                         "an unrelated text", True)))
check("claim2 before: a fold-collision birth does not roll "
      "back", not rollback_exact(BEFORE, claim2(BEFORE, X2,
                                                False)))
check("claim2 after: a corrects= history rolls back exact",
      rollback_exact(AFTER, claim2(AFTER, "an unrelated text",
                                   True)))
check("claim2 after: a fold-collision birth rolls back exact",
      rollback_exact(AFTER, claim2(AFTER, X2, False)))
check("claim2 after: the fold-collision corrects= birth rolls "
      "back exact",
      rollback_exact(AFTER, claim2(AFTER, X2, True)))

# ---------------------------------------------------------------- claim 3
# NOT CONFIRMED (control): contradict() takes no roots in
# either copy, and the inheritance path carries the spent
# roots with the consuming gate intact -- a claim born onto a
# retired claim cannot re-spend its roots. Identical on both.
def claim3(M):
    n = M.Nursery()
    n.observe("a1", "c1", "the river is wide", "root-a",
              parents=(), observed_at=1.0)
    n.observe("a2", "c1", "the river is wide", "root-b",
              parents=(), observed_at=2.0)
    n.promote("c1", actor="root-a")
    n.contradict("c1", "d1", "a ferryman disputes it",
                 source_id="root-b")
    n.request_retirement("c1", source_id="root-a",
                         reason="superseded by survey")
    n.retire("c1", source_id="keeper",
             reason="superseded by survey")
    n.observe("b1", "c2", "the river is wide", "root-a",
              parents=(), observed_at=3.0)
    n.observe("b2", "c2", "the river is wide", "root-b",
              parents=(), observed_at=4.0)
    n.resolve("c2", "d1", source_id="root-b",
              disposition="false_alarm")
    out = n.promote("c2", actor="root-a")
    return out["eligible"], n.status("c2")


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    eligible, status = claim3(M)
    check(f"claim3 {tag}: the inherited spent roots still "
          "gate re-graduation (no second spend)",
          not eligible and status == "quarantine")
check("claim3: contradict() has no roots parameter in either "
      "copy", "roots" not in
      BEFORE.Nursery.contradict.__code__.co_varnames
      and "roots" not in
      AFTER.Nursery.contradict.__code__.co_varnames)

# ---------------------------------------------------------------- claim 4
# NOT CONFIRMED (control): the source's superseded state IS
# checked; a second supersede of the same source is refused
# on both copies -- the chain does not fork.
def claim4(M):
    n = M.Nursery()
    n.observe("o1", "c", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "c", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.observe("p1", "c1", "take two", "src-a", parents=(),
              observed_at=3.0)
    n.observe("p2", "c2", "take three", "src-a", parents=(),
              observed_at=4.0)
    n.request_supersession("c", "c1", source_id="src-a",
                           reason="draft")
    n.supersede("c", "c1", source_id="keeper", reason="draft")
    try:
        n.supersede("c", "c2", source_id="keeper",
                    reason="second fork")
        return False
    except ValueError:
        return True


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    check(f"claim4 {tag}: the second supersede of one source "
          "is refused", claim4(M))

# --------------------------------------------------------------- claim 5a
# Dual-keyed spellings of one witness: the pairs (α, αι) and
# (αι, αι) are ONE root group (root_groups_for counts one),
# but BEFORE's raw-pair signatures counted the witness twice
# in ACT-R and gave it two centroid votes. AFTER counts the
# group once in both.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("k1", "kappa", "x", "ᾳ", vector=(1.0, 0.0),
              parents=(), observed_at=10.0)
    n.observe("k2", "kappa", "x", "αι", vector=(0.0, 1.0),
              parents=(), observed_at=10.0)
    assert len(n.root_groups_for("kappa")) == 1
    base = n.actr_activation("kappa", [], now=20.0)["base_level"]
    one = math.log(10.0 ** -n.decay)
    cent, _ = n._centroids()
    got = tuple(cent["kappa"])
    if tag == "before":
        check("claim5a before: one group, two ACT-R terms",
              close(base, one + math.log(2)))
        check("claim5a before: one group, two centroid votes",
              close(got[0], math.sqrt(0.5))
              and close(got[1], math.sqrt(0.5)))
    else:
        check("claim5a after: one group, one ACT-R term",
              close(base, one))
        check("claim5a after: one group, one centroid vote "
              "(the first presentation's vector)",
              close(got[0], 1.0) and close(got[1], 0.0))

# --------------------------------------------------------------- claim 5b
# A multi-parent copy: BEFORE, its union root set was a third
# signature -- a third ACT-R term and a third centroid vote
# for two origins. AFTER, it speaks for its parents' groups
# and mints nothing.
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    n = M.Nursery()
    n.observe("a1", "mu", "x", "root-a", vector=(1.0, 0.0),
              parents=(), observed_at=10.0)
    n.observe("b1", "mu", "x", "root-b", vector=(0.0, 1.0),
              parents=(), observed_at=10.0)
    n.observe("m1", "mu", "x", "echo", vector=(1.0, 0.0),
              parents=("a1", "b1"), observed_at=10.0)
    base = n.actr_activation("mu", [], now=20.0)["base_level"]
    one = math.log(10.0 ** -n.decay)
    cent, _ = n._centroids()
    got = tuple(cent["mu"])
    if tag == "before":
        check("claim5b before: the copy mints a third ACT-R "
              "term", close(base, one + math.log(3)))
        check("claim5b before: the copy drags the centroid",
              close(got[0], 2 / math.sqrt(5))
              and close(got[1], 1 / math.sqrt(5)))
    else:
        check("claim5b after: two origins, two ACT-R terms",
              close(base, one + math.log(2)))
        check("claim5b after: the centroid stays balanced",
              close(got[0], math.sqrt(0.5))
              and close(got[1], math.sqrt(0.5)))

print(f"\ntest_fixes_round2: {PASS} checks, ALL PASS")
