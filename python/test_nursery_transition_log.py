# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Transition log (Nursery joint 1, Dec 24, 2026): every status
transition is signed -- kind, actor, reason, per-claim version.

The habit comes from ChatGPT's recovered Nursery specification
(Dec 14, 2026 room, filed Dec 24), graded in the comparison paper
of Dec 24, 2026: the spec logged actor + reason + version on every
transition; ours logged almost nothing. What did NOT come across:
the spec's default actor name. An unsigned transition here records
actor=None -- the log shows the absence; it never invents a signer.

Pins: signed promotion, contradiction / resolution /
supersession entries, per-claim versions, snapshot carriage, the
pre-log snapshot clearing rule, and canonical-hash neutrality
(the log is audit, not state). Unsigned entries remain where
the mechanism itself acts (the margin veto signs actor=None);
an unattributed promotion is no longer an act that exists --
promotion requires standing (supersede fence, fix round 4).
"""
from nursery import Nursery

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def seeded():
    n = Nursery()
    n.observe("a1", "alpha", "alpha", "root-a", observed_at=0.0,
              vector=(1.0, 0.0), cues=("shared", "alpha-cue"),
              parents=())
    n.observe("b1", "beta", "beta", "root-b", observed_at=0.0,
              vector=(0.0, 1.0), cues=("shared",), parents=())
    n.observe("a12", "alpha", "alpha", "root-z", observed_at=12.0,
              vector=(0.99, 0.01), cues=("alpha-cue",), parents=())
    return n


# 1. Promotion is a signed act now. (Amended for the supersede
# fence, fix round 4: this section pinned unsigned promotion
# succeeding and logging actor=None. The house call -- promotion
# requires standing, the keeper's or a birth root's -- supersedes
# that premise: an unattributed promote is refused and writes
# nothing. What survives of the original pin, restated where it
# still lives: a signed promotion logs its signer, and an
# unsigned transition still records its unsignedness where the
# mechanism itself acts -- the margin veto signs actor=None and
# names itself in the reason. The log shows the absence; it
# never invents a signer.)
n = seeded()
check("unsigned promote refused", not n.promote("alpha")["eligible"])
check("the refusal leaves no entry", n.transitions("alpha") == [])
check("eligible", n.promote("alpha", actor="root-a")["eligible"])
log = n.transitions("alpha")
check("one entry", len(log) == 1)
check("kind promote", log[0]["kind"] == "promote")
check("signed actor is the birth root", log[0]["actor"] == "root-a")
check("signed reason empty", log[0]["reason"] == "")
check("first version is 1", log[0]["version"] == 1)
n.observe("r1", "rival", "rival", "root-q", observed_at=3.0,
          vector=(1.0, 0.001), cues=(), parents=())
log = n.transitions("alpha")
check("margin demotion logged", log[-1]["kind"] == "demote_margin")
check("unsigned actor is None", log[-1]["actor"] is None)
check("mechanism named in the reason", log[-1]["reason"] != "")

# 2. Signed promotion records the signature.
n = seeded()
n.promote("alpha", actor="keeper", reason="two roots, margin clear")
log = n.transitions("alpha")
check("signed actor", log[0]["actor"] == "keeper")
check("signed reason", log[0]["reason"] == "two roots, margin clear")

# 3. Contradiction and resolution are signed by their own machinery.
n.contradict("alpha", "c1", "a witness recanted", source_id="root-a")
log = n.transitions("alpha")
check("contradict logged", log[-1]["kind"] == "contradict")
check("contradict actor is the contradictor",
      log[-1]["actor"]
      == n.associations["alpha"].contradictions["c1"]["source_id"])
check("contradict reason carried",
      log[-1]["reason"] == "a witness recanted")
check("version increments per claim", log[-1]["version"] == 2)
n.resolve("alpha", "c1", source_id="root-a",
          disposition="false_alarm")
log = n.transitions("alpha")
check("resolve logged", log[-1]["kind"] == "resolve")
check("resolve reason is the disposition",
      log[-1]["reason"] == "false_alarm")
check("version 3", log[-1]["version"] == 3)

# 4. Supersession signs the tombstone. (Amended for the
# supersede fence, Dec 25, 2026: the keeper's execution travels
# on root-a's standing request for the pair.)
n.request_supersession("alpha", "beta", source_id="root-a",
                       reason="alpha was a draft of beta")
n.supersede("alpha", "beta", source_id="keeper",
            reason="alpha was a draft of beta")
log = n.transitions("alpha")
check("supersede logged", log[-1]["kind"] == "supersede")
check("supersede actor", log[-1]["actor"] == "keeper")
check("supersede reason", log[-1]["reason"]
      == "alpha was a draft of beta")
check("beta has its own version line",
      all(e["version"] >= 1 for e in n.transitions("beta")))

# 5. Snapshot carriage: the log rides and restores.
snap = n.snapshot()
check("snapshot carries the log",
      snap["transition_log"] == n.transition_log)
before = [dict(e) for e in n.transition_log]
n.rollback(snap)
check("rollback restores the log", n.transition_log == before)

# 6. A pre-log snapshot (no key) restores with an empty log.
old_style = {"sha256": snap["sha256"], "state": snap["state"]}
n.rollback(old_style)
check("pre-log snapshot clears the log", n.transition_log == [])

# 7. The log is audit, not state: signatures never move the
# canonical hash. (Amended for fix round 4: x's promotion is
# signed by the birth root where it was unsigned -- the
# comparison is signature against signature, which is the
# pin's subject.)
x, y = seeded(), seeded()
x.promote("alpha", actor="root-a")
y.promote("alpha", actor="keeper", reason="signed")
check("canonical hash ignores signatures",
      x.canonical_hash() == y.canonical_hash())

print(f"ALL PASS ({PASS} checks)")
