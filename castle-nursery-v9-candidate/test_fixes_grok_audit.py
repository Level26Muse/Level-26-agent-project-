"""Fix pins for Grok's GitHub audit, Part 2 (the governing
re-capture, Dec 31, 2026): the Nursery replay holes,
breaks 1, 2, 4, 5 and 6, settled by execution.

BEFORE is the v8 copy (the holes stand), AFTER is the
copy beside this file (the v9 candidate). Every forgery
below is accepted by BEFORE and refused by AFTER; every
honest history rolls back exact on AFTER, so a refusal
is attributable to the fix and not to a build that
never stood. Paths resolve relative to this file, on
the discipline break 7 states.

Break 3 (the reversed promote pair) is main-only and
already correct in this lineage -- AFTER's replay
promote branch reads [e[3], e[2]] under its FIX
(claim 8) comment -- so it carries no pin here; the
reproduction report holds its behavioural verdict
against v8 (refused: "conflicted execution by a
verdict's own signer").
"""
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE_PATH = HERE.parent / "castle-nursery-v8" / "nursery.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


BEFORE = load("nursery_v8_grok", BEFORE_PATH)
AFTER = load("nursery_v9_grok", HERE / "nursery.py")

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def rehash(snap):
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = hashlib.sha256(blob).hexdigest()
    return snap


def rollback_exact(M, n):
    snap = n.snapshot()
    try:
        return M.Nursery().rollback(copy.deepcopy(snap)) \
            == snap["sha256"]
    except ValueError:
        return False


def accepts(M, snap):
    try:
        return M.Nursery().rollback(copy.deepcopy(snap)) \
            == snap["sha256"]
    except ValueError:
        return False


def loaded(M, snap):
    n = M.Nursery()
    n.rollback(copy.deepcopy(snap))
    return n


def refusal_message(M, snap):
    try:
        M.Nursery().rollback(copy.deepcopy(snap))
    except ValueError as e:
        return str(e)
    return ""


# ---------------------------------------------------------- break 1
# The contests pointer: live contest() refuses the
# reserved name at the door, but ("dot", "dot") is its
# own key pair, so the pair checks in the shape walk
# and in replay passed a snapshot whose contest event
# was rewritten to it.
def two_claims(M):
    n = M.Nursery()
    n.observe("o1", "c1", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "c2", "the sky is green", "src-b",
              parents=(), observed_at=2.0)
    n.contest("c1", "c2", actor="ada")
    return n


def forged_contest(M):
    snap = two_claims(M).snapshot()
    for e in snap["state"]["events"]:
        if e[0] == "contest":
            e[3] = "dot"
            e[4] = "dot"
    return rehash(snap)


check("break1 control: the honest contest history rolls "
      "back exact (after)", rollback_exact(AFTER, two_claims(AFTER)))
_forged = forged_contest(BEFORE)
check("break1 before: the dot/dot contest forgery is "
      "accepted, contests() naming the reserved name",
      accepts(BEFORE, _forged)
      and loaded(BEFORE, _forged).contests("c1")[0]["actor"]
      == "dot")
check("break1 after: the dot/dot contest forgery is "
      "refused", not accepts(AFTER, forged_contest(AFTER)))

# ---------------------------------------------------------- break 2
# The receipted discharge: the walk priced only the
# receipt event's shape, so a receipt naming no
# candidacy that ever fell under a discharge -- "dot"
# in the candidacy number's field, "{}" where the
# sets, the anchor and the line references ride --
# stood in the log of a claim that was never even
# presented. The honest builders are the joint-3
# pins' own (_fg_refused_twin / _fg_refiling_live).
def refused_twin(M, ground):
    n = M.Nursery()
    n.observe("s0", "shelf", "water is wet", "eve",
              parents=(), observed_at=0.1)
    n.observe("s0b", "shelf", "water is wet", "frank",
              parents=(), observed_at=0.2)
    n.promote("shelf", actor="eve")
    n.observe("s1", "twin-s", "fire is hot", "wrong-src",
              parents=(), observed_at=1.0)
    n.present("twin-s", actor="stranger",
              sources=[("wrong-src", "fire is hot")],
              associations=["shelf"] if ground == "merits"
              else ())
    if ground == "inadmissibility":
        n.record_mechanics(
            "twin-s", check="containment", result="fail",
            actor="checker-1", code="mech-v1",
            canon="fold-v1")
    n.verdict("twin-s", value="refuse", actor="grader-a",
              ground=ground, reason="it does not stand")
    ref = n.refuse("twin-s", actor="keeper")["refusal"]
    return n, ref


def refiling_live(M, n, ref, mechanics, actor="checker-1"):
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=M._packet_version(ref),
              line="the same words, from the source "
                   "that holds them")
    for check_name, result in mechanics:
        receipt = {}
        if result == "pass":
            receipt = {
                "source": "real-src",
                "source_version": "real-src-v1",
                "location": "real-src, the quoted "
                            "passage"}
        n.record_mechanics(
            "twin-h", check=check_name, result=result,
            actor=actor, code="mech-v1", canon="fold-v1",
            **receipt)
    return n


def discharged(M):
    n, ref = refused_twin(M, "inadmissibility")
    refiling_live(M, n, ref,
                  (("containment", "pass"),
                   ("fidelity", "pass")))
    assert n.candidacies("twin-h")[-1]["materiality"] \
        == "discharged"
    return n


check("break2 control: the honest discharged history "
      "rolls back exact (before)",
      rollback_exact(BEFORE, discharged(BEFORE)))
check("break2 control: the honest discharged history "
      "rolls back exact (after)",
      rollback_exact(AFTER, discharged(AFTER)))


def grok_receipt(M):
    n = M.Nursery()
    n.observe("o1", "c1", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    snap = n.snapshot()
    snap["state"]["events"].append(
        ["discharge_receipt", "c1", "dot", "a" * 64,
         "b" * 64, "inadmissibility", "{}", "{}", "{}",
         "{}"])
    return rehash(snap)


check("break2 before: Grok's forged receipt is "
      "accepted", accepts(BEFORE, grok_receipt(BEFORE)))
check("break2 after: Grok's forged receipt is refused",
      not accepts(AFTER, grok_receipt(AFTER)))

_mut = discharged(AFTER).snapshot()
for e in _mut["state"]["events"]:
    if e[0] == "discharge_receipt":
        e[6] = "{}"
rehash(_mut)
_msg = refusal_message(AFTER, _mut)
check("break2 after: an honest receipt with '{}' "
      "substituted for its root set is refused at the "
      "walk, on the payload schema",
      _msg.endswith("discharge_receipt event malformed"))

# ---------------------------------------------------------- break 4
# The contradict re-filing bar: live contradict()
# refuses a hand re-filing a doubt it already filed
# once a resolve stands (claim 9); replay kept no such
# memory, so the forged re-filing -- the duplicate
# event appended after the resolve, the association
# state spliced to match -- rolled back accepted.
def contra(M):
    n = M.Nursery()
    n.observe("o1", "a", "the claim text", "src-a",
              parents=(), observed_at=1.0)
    n.contradict("a", "x1", "a ferryman disputes it",
                 source_id="ada")
    return n


def resolved(M):
    n = contra(M)
    n.resolve("a", "x1", source_id="keeper",
              disposition="false_alarm")
    return n


def forged_refiling(M):
    s1 = contra(M).snapshot()
    s2 = resolved(M).snapshot()
    dup = [list(e) for e in s1["state"]["events"]
           if e[0] == "contradict"][0]
    s2["state"]["events"].append(dup)
    a1 = s1["state"]["associations"]["a"]
    a2 = s2["state"]["associations"]["a"]
    a2["status"] = a1["status"]
    a2["disputed_from"] = a1["disputed_from"]
    a2["contradictions"] = a1["contradictions"]
    return rehash(s2)


check("break4 control: the resolved history rolls "
      "back exact (after)",
      rollback_exact(AFTER, resolved(AFTER)))
try:
    resolved(AFTER).contradict(
        "a", "x1", "the same doubt again",
        source_id="ada")
    _live_refile = False
except ValueError:
    _live_refile = True
check("break4 live: the same hand's re-filing is "
      "refused at the door (after)", _live_refile)
_forged = forged_refiling(BEFORE)
check("break4 before: the forged re-filing is "
      "accepted, the doubt standing again",
      accepts(BEFORE, _forged)
      and loaded(BEFORE, _forged).status("a")
      == "disputed")
check("break4 after: the forged re-filing is refused",
      not accepts(AFTER, forged_refiling(AFTER)))
_newhand = resolved(AFTER)
_newhand.contradict("a", "x1", "a second look",
                    source_id="bob")
check("break4 control: a new hand's honest re-filing "
      "after a resolve rolls back exact (after)",
      rollback_exact(AFTER, _newhand))

# ---------------------------------------------------------- break 5
# The inherited-from sets: round 3 made the replay
# derivation authoritative and the load replaced the
# record with it, silently -- a forged set was
# accepted and rewritten away, and the restored state
# no longer matched the snapshot under its own hash.
X = "the survey says the river is wide"


def inheritance(M):
    n = M.Nursery()
    n.observe("r1", "r", X, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "r", X, "root-b", parents=(),
              observed_at=2.0)
    n.promote("r", actor="root-a")
    n.request_retirement("r", source_id="root-a",
                         reason="survey complete")
    n.retire("r", source_id="keeper",
             reason="survey complete")
    n.observe("a1", "a", X, "root-c", parents=(),
              observed_at=3.0)
    return n


check("break5 control: the honest inheritance "
      "history rolls back exact (before)",
      rollback_exact(BEFORE, inheritance(BEFORE)))
check("break5 control: the honest inheritance "
      "history rolls back exact (after)",
      rollback_exact(AFTER, inheritance(AFTER)))
_ghost = inheritance(BEFORE).snapshot()
assert _ghost["state"]["associations"]["a"][
    "inherited_from"] == ["r"]
_ghost["state"]["associations"]["a"][
    "inherited_from"] = ["ghost_claim_999"]
rehash(_ghost)
_loaded = loaded(BEFORE, _ghost)
check("break5 before: the ghost inherited_from is "
      "accepted and silently rewritten",
      _loaded.associations["a"].inherited_from == ("r",)
      and _loaded.snapshot()["sha256"]
      != _ghost["sha256"])
_ghost = inheritance(AFTER).snapshot()
_ghost["state"]["associations"]["a"][
    "inherited_from"] = ["ghost_claim_999"]
rehash(_ghost)
check("break5 after: the ghost inherited_from is "
      "refused", not accepts(AFTER, _ghost))
_erased = inheritance(AFTER).snapshot()
del _erased["state"]["associations"]["a"][
    "inherited_from"]
rehash(_erased)
check("break5 after: an erased inherited_from is "
      "refused", not accepts(AFTER, _erased))

# ---------------------------------------------------------- break 6
# The corrects= citation: live observe() requires it
# to name a retired claim on the record; the snapshot
# checks priced only its type, so junk citations rode
# in wherever the inheritance credit they feed was
# not load-bearing. The correcting claim here carries
# the predecessor's content too, so the content-key
# channel credits its consumed roots independently --
# acceptance isolates the citation itself.
def corrects_build(M):
    n = M.Nursery()
    n.observe("r1", "pred", X, "root-a", parents=(),
              observed_at=1.0)
    n.observe("r2", "pred", X, "root-b", parents=(),
              observed_at=2.0)
    n.promote("pred", actor="root-a")
    n.request_retirement("pred", source_id="root-a",
                         reason="superseded by a "
                                "correction")
    n.retire("pred", source_id="keeper",
             reason="superseded by a correction")
    n.observe("n1", "new", X, "root-c", parents=(),
              corrects="pred", observed_at=3.0)
    return n


check("break6 control: the honest corrects history "
      "rolls back exact (after)",
      rollback_exact(AFTER, corrects_build(AFTER)))
for _junk in ("nonexistent_claim", " "):
    _s = corrects_build(BEFORE).snapshot()
    _s["state"]["observations"]["n1"]["corrects"] = _junk
    rehash(_s)
    check(f"break6 before: corrects={_junk!r} is "
          "accepted", accepts(BEFORE, _s))
    _s = corrects_build(AFTER).snapshot()
    _s["state"]["observations"]["n1"]["corrects"] = _junk
    rehash(_s)
    check(f"break6 after: corrects={_junk!r} is "
          "refused", not accepts(AFTER, _s))
# The empty citation is its own shape of the hole:
# BEFORE does not refuse it either, but the load
# carries it as falsy and the restored snapshot omits
# the key -- accepted, and silently dropped, the
# round trip not exact.
_s = corrects_build(BEFORE).snapshot()
_s["state"]["observations"]["n1"]["corrects"] = ""
rehash(_s)
check("break6 before: corrects='' is not refused, "
      "and the empty citation is silently dropped "
      "on load (round trip not exact)",
      refusal_message(BEFORE, _s) == ""
      and not accepts(BEFORE, _s))
_s = corrects_build(AFTER).snapshot()
_s["state"]["observations"]["n1"]["corrects"] = ""
rehash(_s)
check("break6 after: corrects='' is refused",
      not accepts(AFTER, _s))

print(f"test_fixes_grok_audit: {PASS} checks, ALL PASS")
