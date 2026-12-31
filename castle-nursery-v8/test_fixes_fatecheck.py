#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-31
# Hands: Level 26
# Design: the replay promote branch's chain fate-check -- the
# item withheld in round 2 (VERDICTS-ROUND2.md, claim 1) and
# carried forward through rounds 3-6 as a validator
# completeness note -- demonstrated, built and controlled
# here (see VERDICTS-FATECHECK.md beside this file).
"""The chain fate-check for the replay promote branch.

The recorded gap (VERDICTS-ROUND2.md, claim 1, withheld):
the replay promote branch's fate checks read the claim's
OWN candidacies, while live's gate (_own_outcome_fate, via
_addressee_of_keyed) walks the supersession chain -- so a
forged direct-promote history on the successor of a refused
or mooted claim was refused by replay only where its
effects diverged from the state. Extending the check to
the chain was tried in round 2 and reverted: ungated, the
walk continued past a successor's open re-filing candidacy
to the ancestor's refusal and condemned the legitimate
door promotion live completes.

The fix gates the chain walk to the direct road, live's
own precedence (promote() consults _own_outcome_fate only
where no candidacy of the claim's own stands live -- the
precedence this branch already models for the duplicate
fate under _had_live). On the door road nothing changes;
on the direct road the chain's fate now binds.

BEFORE is the v7 copy (the gap stands), AFTER is the copy
beside this file (v8). The forged snapshots below are
built the same way for both: a live-produced prefix, the
tail replaced by a single direct promote event as live
writes it, the promoted claim's state record carrying
exactly the fields a promotion writes, taken from a
parallel build in which that promotion was lawful, and
the snapshot hash recomputed over the spliced state --
a snapshot that is everywhere self-consistent except for
the fate it carries.

Run: python3 test_fixes_fatecheck.py   (exit 0: every
check holds)
"""
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE_PATH = (Path.home() / "workspace" / "castle-nursery-v7"
               / "nursery.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


BEFORE = load("nursery_v7_fate", BEFORE_PATH)
AFTER = load("nursery_v8_fate", HERE / "nursery.py")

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


def accepts(M, snap):
    try:
        return M.Nursery().rollback(copy.deepcopy(snap)) \
            == snap["sha256"]
    except ValueError:
        return False


def refusal_message(M, snap):
    try:
        M.Nursery().rollback(copy.deepcopy(snap))
    except ValueError as e:
        return str(e)
    return ""


# ---------------------------------------------------------- builders
def gamma(n):
    n.observe("g1", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("g2", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor="keeper")


def alpha_refused(n):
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
    return n


def beta_born(n):
    n.observe("p1", "beta", "the sky is blue, take two", "src-a",
              parents=(), observed_at=5.0)
    n.observe("p2", "beta", "the sky is blue, take two", "src-b",
              parents=(), observed_at=6.0)
    n.request_supersession("alpha", "beta", source_id="src-a",
                           reason="alpha was a draft of beta")
    n.supersede("alpha", "beta", source_id="keeper",
                reason="alpha was a draft of beta")


def refused_prefix(M):
    n = M.Nursery()
    gamma(n)
    alpha_refused(n)
    beta_born(n)
    return n


def lawful_parallel(M):
    """The same shape with no fate in the chain: alpha is
    superseded unpresented, and beta's direct promotion is
    lawful live. Its beta record and its promote event are
    the splice stock for the forgeries."""
    n = M.Nursery()
    gamma(n)
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    beta_born(n)
    chk = n.promote("beta", actor="keeper")
    assert chk["eligible"] and n.status("beta") == "working"
    return n


def forge(snap_prefix, snap_lawful, claim="beta"):
    """The forged snapshot: the prefix's history plus one
    direct promote event on the claim (the event exactly as
    live writes it, taken from the lawful build), and the
    claim's state record carrying exactly the fields a
    promotion writes -- status, promotions, consumed roots,
    disputed_from, margin_demoted -- taken from the lawful
    build's record of the same claim, over the prefix
    record's own remaining fields (its stage among them:
    a history that presented the claim must keep the stage
    the presentation earned). The snapshot hash is
    recomputed over the result."""
    forged = copy.deepcopy(snap_prefix)
    promote_events = [e for e in snap_lawful["state"]["events"]
                      if e[0] == "promote" and e[1] == claim]
    assert len(promote_events) == 1
    lawful_rec = snap_lawful["state"]["associations"][claim]
    rec = forged["state"]["associations"][claim]
    for field in ("status", "promotions", "consumed_roots",
                  "disputed_from", "margin_demoted"):
        rec[field] = copy.deepcopy(lawful_rec[field])
    forged["state"]["events"] = (
        snap_prefix["state"]["events"] + [promote_events[0]])
    blob = json.dumps(forged["state"], sort_keys=True,
                      allow_nan=False).encode()
    forged["sha256"] = hashlib.sha256(blob).hexdigest()
    return forged


# --------------------------------------- the gap: a refused chain
for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    chk = refused_prefix(M).promote("beta", actor="keeper")
    check(f"fate refusal live ({tag}): live's gate refuses "
          "the direct promotion on the refused chain",
          not chk["eligible"] and any(
              r.startswith("refused: a standing refusal "
                           "closes")
              for r in chk["reasons"]))

forged = forge(refused_prefix(BEFORE).snapshot(),
               lawful_parallel(BEFORE).snapshot())
check("fate refusal forge: the forged snapshot carries "
      "beta working", forged["state"]["associations"]["beta"]
      ["status"] == "working")
check("fate refusal before: replay ACCEPTS the forged "
      "direct promotion (the gap)",
      accepts(BEFORE, forged))
msg = refusal_message(AFTER, forged)
check("fate refusal after: replay refuses the forged "
      "direct promotion, naming the chain fate",
      msg != "" and "supersession chain" in msg)

# --------------------------------------- the gap: a mooted chain
def moot_prefix(M):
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
    beta_born(n)
    return n


def moot_parallel(M):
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
    beta_born(n)
    chk = n.promote("beta", actor="keeper")
    assert chk["eligible"] and n.status("beta") == "working"
    return n


for M, tag in ((BEFORE, "before"), (AFTER, "after")):
    chk = moot_prefix(M).promote("beta", actor="keeper")
    check(f"fate mooting live ({tag}): live's gate refuses "
          "the direct promotion on the mooted chain",
          not chk["eligible"] and any(
              r.startswith("mooted: the claim's candidacy "
                           "was mooted")
              for r in chk["reasons"]))

forged_moot = forge(moot_prefix(BEFORE).snapshot(),
                    moot_parallel(BEFORE).snapshot())
check("fate mooting before: replay ACCEPTS the forged "
      "direct promotion (the gap)",
      accepts(BEFORE, forged_moot))
msg = refusal_message(AFTER, forged_moot)
check("fate mooting after: replay refuses the forged "
      "direct promotion, naming the chain fate",
      msg != "" and "supersession chain" in msg)

# --------------------- the gap: a failed re-filing on the successor
# Beta re-files against alpha's refusal and the materiality
# seat judges it not_reopened: the walk skips the failed
# re-filing and the refusal beneath it still closes the
# direct road (live, probed). A forged direct promote event
# appended there is the same gap through the successor's
# own record.
def notreopened_prefix(M):
    n = refused_prefix(M)
    refusal_hash = M._packet_version(
        n._candidacies["alpha"][0]["refusal"])
    n.present("beta", actor="filer-a",
              sources=[("src-c",
                        "a fresh measurement of the sky")],
              prior_refusal=refusal_hash,
              line="new evidence: a fresh measurement",
              successors=())
    n.not_reopened("beta", actor="grader-b",
                   reason="the measurement answers nothing")
    assert n._candidacies["beta"][-1]["outcome"] \
        == "not_reopened"
    return n


chk = notreopened_prefix(AFTER).promote("beta", actor="keeper")
check("fate not-reopened live: the direct promotion is "
      "refused over the failed re-filing",
      not chk["eligible"] and any(
          r.startswith("refused: a standing refusal closes")
          for r in chk["reasons"]))
forged_nr = forge(notreopened_prefix(BEFORE).snapshot(),
                  lawful_parallel(BEFORE).snapshot())
check("fate not-reopened before: replay ACCEPTS the "
      "forged direct promotion (the gap)",
      accepts(BEFORE, forged_nr))
msg = refusal_message(AFTER, forged_nr)
check("fate not-reopened after: replay refuses the "
      "forged direct promotion, naming the chain fate",
      msg != "" and "supersession chain" in msg)

# ------------------------------- control: the door road, refusal
# The very road the round-2 attempt condemned: beta re-files
# against alpha's refusal, the materiality seat reopens it,
# a promote verdict lands, and the promotion executes
# through the door. It completes live and rolls back exact
# on both copies -- the chain check never fires on the
# door road.
def door_road_refusal(M):
    n = refused_prefix(M)
    refusal_hash = M._packet_version(
        n._candidacies["alpha"][0]["refusal"])
    n.present("beta", actor="filer-a",
              sources=[("src-c",
                        "a fresh measurement of the sky")],
              prior_refusal=refusal_hash,
              line="new evidence: a fresh measurement",
              successors=())
    n.verdict("beta", value="reopened", actor="grader-b",
              reason="the new evidence is material")
    n.verdict("beta", value="promote", actor="grader-c",
              reason="the fresh measurement carries it")
    n.promote("beta", actor="keeper")
    assert n.status("beta") == "working"
    return n


n_door = door_road_refusal(AFTER)
check("control door (refusal): the successor's road "
      "completes live on the fixed copy",
      n_door.status("beta") == "working")
check("control door (refusal): the completed history "
      "rolls back exact on the fixed copy",
      rollback_exact(AFTER, n_door))
check("control door (refusal): the same history rolls "
      "back exact on the v7 copy",
      rollback_exact(BEFORE, n_door))

# ------------------------------- control: the door road, mooting
def door_road_moot(M):
    n = moot_prefix(M)
    n.present("beta", actor="filer-a",
              sources=[("src-c", "a fresh measurement")],
              line="new evidence: a fresh measurement",
              successors=())
    n.verdict("beta", value="promote", actor="grader-c",
              reason="the fresh measurement carries it")
    n.promote("beta", actor="keeper")
    assert n.status("beta") == "working"
    return n


n_moot = door_road_moot(AFTER)
check("control door (mooting): the successor's road "
      "completes live on the fixed copy",
      n_moot.status("beta") == "working")
check("control door (mooting): the completed history "
      "rolls back exact on the fixed copy",
      rollback_exact(AFTER, n_moot))
check("control door (mooting): the same history rolls "
      "back exact on the v7 copy",
      rollback_exact(BEFORE, n_moot))

# -------------------- control: a lawful direct promotion stands
n_law = lawful_parallel(AFTER)
check("control direct: the lawful direct promotion "
      "history rolls back exact on the fixed copy",
      rollback_exact(AFTER, n_law))
check("control direct: the same history rolls back "
      "exact on the v7 copy",
      rollback_exact(BEFORE, n_law))

# ------------- control: an ancestor's withdrawal, read as live
# Alpha's candidacy is withdrawn with a promote verdict
# signed on it; live's _withdrawal_closed reads the
# decision verdicts under the PROMOTED claim's key, so the
# successor's direct road stands open live (probed) -- the
# history is lawful, and the replayed check, which reads
# it the same way, must not refuse it.
def withdrawn_prefix(M):
    n = M.Nursery()
    gamma(n)
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=["gamma"])
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries it")
    n.withdraw("alpha", actor="src-a",
               reason="the filer withdraws the packet")
    assert n._candidacies["alpha"][-1]["outcome"] \
        == "withdrawn"
    beta_born(n)
    chk = n.promote("beta", actor="keeper")
    assert chk["eligible"] and n.status("beta") == "working"
    return n


n_wd = withdrawn_prefix(AFTER)
check("control withdrawal: the successor's direct "
      "promotion is lawful live (the fate does not cross "
      "on this shape, as live reads it)",
      n_wd.status("beta") == "working")
check("control withdrawal: the history rolls back exact "
      "on the fixed copy", rollback_exact(AFTER, n_wd))
check("control withdrawal: the same history rolls back "
      "exact on the v7 copy", rollback_exact(BEFORE, n_wd))

# ------------- control: a promotion on the chain discharges it
# Beta answers alpha's refusal through the door and is
# promoted; beta is then superseded by delta. The chain
# walk from delta stops at beta's promotion -- the refusal
# beneath is discharged -- and delta's direct promotion is
# lawful live. The replayed check must stop at the same
# promotion.
def discharged_chain(M):
    n = door_road_refusal(M)
    n.observe("d1", "delta", "the sky is blue, take three",
              "src-d", parents=(), observed_at=7.0)
    n.observe("d2", "delta", "the sky is blue, take three",
              "src-e", parents=(), observed_at=8.0)
    n.request_supersession("beta", "delta", source_id="src-a",
                           reason="beta was a draft of delta")
    n.supersede("beta", "delta", source_id="keeper",
                reason="beta was a draft of delta")
    chk = n.promote("delta", actor="keeper")
    assert chk["eligible"] and n.status("delta") == "working"
    return n


n_dis = discharged_chain(AFTER)
check("control discharged: delta's direct promotion over "
      "the discharged chain is lawful live",
      n_dis.status("delta") == "working")
check("control discharged: the history rolls back exact "
      "on the fixed copy", rollback_exact(AFTER, n_dis))
check("control discharged: the same history rolls back "
      "exact on the v7 copy", rollback_exact(BEFORE, n_dis))

print(f"\ntest_fixes_fatecheck: {PASS} checks, ALL PASS")
