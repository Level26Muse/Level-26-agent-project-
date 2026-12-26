"""Build pins for Nursery Joint 3 — candidate state (Dec 25, 2026).

Written pins-first, before the build, from DESIGN-CONSOLIDATED.md
rev 2 (38,294 bytes, sha256 8be71a12…cd97): Patrick's rulings at
its head, the keeper's settlements listed as hers, the whole
confirmation round (Vesper's amendments, Grok's four closes,
Claude's F1–F4) carried in the text.

The three BASELINE pins (§11 pins 1–3) must FAIL on main 041f48b
before the build begins, or the pin is wrong; each behaviour pin
arrives with the slice that builds it (BUILD.md's slices A–F) and
is enabled in this file as its slice lands.

Exit 0: every enabled pin holds.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import KEEPER, Nursery

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def born(n, claim="alpha", root="root-a", quote="the sky is blue",
         source="src-a"):
    """A claim observed once: quarantined, born carrying."""
    n.observe("o1", claim, quote, source, parents=(), observed_at=1.0)
    return n


# --- Baseline pins (§11.1–3): these FAIL on main by design. ------

def pin_1_stage_and_present_exist():
    n = born(Nursery())
    check("pin1: a quarantined claim exposes a stage",
          hasattr(n, "stage") and n.stage("alpha") == 1)
    check("pin1: present() exists", hasattr(n, "present"))


def pin_2_refuse_exists():
    n = born(Nursery())
    check("pin2: refuse() exists", hasattr(n, "refuse"))
    check("pin2: a refusal event kind is registered",
          "refuse" in getattr(n, "_V10_KINDS", ()))


def pin_3_replay_promote_carries_actor():
    n = born(Nursery())
    snap = n.snapshot()
    kinds = [e[0] for e in snap["state"]["events"]]
    check("pin3: snapshot is v10", snap["state"]["version"] == 10)
    check("pin3: a header mark exists", "mark" in snap["state"])


# --- Slice A pins (format, §9): written pins-first, Dec 26, 2026.
# Each must FAIL on the branch until slice A lands; they join the
# __main__ run as the slice's implementation passes them.

def _legacy_v9(n):
    """A true v9 snapshot of a nursery's state, honestly rehashed:
    version 9, no mark, and the three kinds v10 widened cut back
    to the shapes v9 actually wrote."""
    import copy, hashlib, json
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["version"] = 9
    snap["state"].pop("mark", None)
    snap["state"].pop("candidacies", None)
    snap["state"].pop("presentations", None)
    snap["state"].pop("verdicts", None)
    for a in snap["state"]["associations"].values():
        a.pop("stage", None)
    v9_shapes = {"observe": 4, "decay_edges": 3, "promote": 2}
    snap["state"]["events"] = [
        e[:v9_shapes[e[0]]] if e[0] in v9_shapes else e
        for e in snap["state"]["events"]]
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = hashlib.sha256(blob).hexdigest()
    return snap


def pin_a1_snapshot_v10_mark_zero():
    n = born(Nursery())
    snap = n.snapshot()
    check("pinA1: new snapshots are version 10",
          snap["state"]["version"] == 10)
    check("pinA1: a fresh nursery's mark is 0",
          snap["state"].get("mark") == 0)


def pin_a2_observe_carries_pair():
    n = born(Nursery())
    ev = [e for e in n.events if e[0] == "observe"]
    check("pinA2: v10 observe carries the bare key at index 4",
          len(ev) == 1 and len(ev[0]) == 5 and bool(ev[0][4]))


def pin_a3_decay_carries_pair():
    n = born(Nursery())
    n.decay_edges(0.5, source_id="src-a")
    ev = [e for e in n.events if e[0] == "decay_edges"]
    check("pinA3: v10 decay_edges carries (full, bare) at (2, 3)",
          len(ev) == 1 and len(ev[0]) == 4)


def pin_a4_promote_five_fields():
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("alpha", actor=KEEPER)
    ev = [e for e in n.events if e[0] == "promote"]
    check("pinA4: v10 promote is five fields",
          len(ev) == 1 and len(ev[0]) == 5)
    check("pinA4: a keeper promote's packet hash slot is empty",
          ev[0][4] == "")


def pin_a5_delay_rulings():
    from nursery import _DELAY_COUNTED_KINDS
    new = {"present", "verdict", "refuse", "withdraw", "moot",
           "not_reopened"}
    check("pinA5: no new kind ticks the delay",
          not (new & _DELAY_COUNTED_KINDS))
    check("pinA5: the twelve counted kinds still count",
          len(_DELAY_COUNTED_KINDS) == 12)


def pin_a6_migration_through_fresh_nursery():
    from nursery import migrate_legacy_snapshot
    legacy = _legacy_v9(born(Nursery()))
    migrated, _actions = migrate_legacy_snapshot(legacy)
    fresh = Nursery()
    fresh.rollback(migrated)
    snap = fresh.snapshot()
    check("pinA6: a migrated snapshot is version 10",
          snap["state"]["version"] == 10)
    check("pinA6: migration sets the mark at the event count",
          snap["state"].get("mark") == len(snap["state"]["events"]))
    check("pinA6: no pre-mark event changes shape",
          [len(e) for e in snap["state"]["events"]]
          == [len(e) for e in legacy["state"]["events"]])
    check("pinA6: the migration is on the action list",
          ("migrate_version", 9, 10) in _actions)


def pin_a7_rollback_across_mark_refused():
    from nursery import migrate_legacy_snapshot
    legacy = _legacy_v9(born(Nursery()))
    migrated, _actions = migrate_legacy_snapshot(legacy)
    fresh = Nursery()
    fresh.rollback(migrated)  # migrated: mark == 1
    refused = False
    try:
        fresh.rollback(born(Nursery()).snapshot())  # mark 0 != 1
    except Exception:
        refused = True
    check("pinA7: a marked nursery refuses a foreign-mark rollback",
          refused)
    bad = born(Nursery()).snapshot()
    bad["state"]["mark"] = 99  # past the end of its own log
    import hashlib, json
    blob = json.dumps(bad["state"], sort_keys=True,
                      allow_nan=False).encode()
    bad["sha256"] = hashlib.sha256(blob).hexdigest()
    refused = False
    try:
        Nursery().rollback(bad)
    except Exception:
        refused = True
    check("pinA7: a mark past the log is refused", refused)


def pin_a8_marked_snapshot_needs_fresh_nursery():
    from nursery import migrate_legacy_snapshot
    migrated, _a = migrate_legacy_snapshot(_legacy_v9(born(Nursery())))
    holder = born(Nursery())  # holds an event under mark 0
    refused = False
    try:
        holder.rollback(migrated)
    except Exception:
        refused = True
    check("pinA8: a nursery holding mark-0 events refuses a "
          "migrated snapshot", refused)


# --- Slice A fix round 1 pins (Grok's four breaks, Dec 26):
# each break becomes a pin before the slice is called clear.

def _rehash(snap):
    import hashlib, json
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = hashlib.sha256(blob).hexdigest()
    return snap


def pin_a9_canonical_hash_ignores_mark():
    from nursery import migrate_legacy_snapshot
    fresh = born(Nursery())
    migrated, _a = migrate_legacy_snapshot(_legacy_v9(fresh))
    loaded = Nursery()
    loaded.rollback(migrated)
    check("pinA9: the mark is history for canonical_hash too",
          loaded.canonical_hash() == fresh.canonical_hash())


def pin_a10_malformed_events_refuse_cleanly():
    import copy
    snap = born(Nursery()).snapshot()
    snap["state"]["events"] = None
    refused = False
    try:
        Nursery().rollback(_rehash(snap))
    except ValueError:
        refused = True
    check("pinA10: rollback refuses non-list events as ValueError",
          refused)
    from nursery import migrate_legacy_snapshot
    legacy = _legacy_v9(born(Nursery()))
    legacy["state"]["events"] = 42
    refused = False
    try:
        migrate_legacy_snapshot(_rehash(legacy))
    except ValueError:
        refused = True
    check("pinA10: migration refuses non-list events as ValueError",
          refused)


def pin_a11_packet_hash_fences():
    import copy
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    live = 0
    try:
        n.promote("alpha", actor="dot")
    except ValueError:
        live += 1
    try:
        n.promote("alpha", actor=KEEPER, packet_hash="a" * 64)
    except ValueError:
        live += 1
    check("pinA11: live promote refuses dot and refuses hashes",
          live == 2)
    n.promote("alpha", actor=KEEPER)
    stuffed = n.snapshot()
    for i, e in enumerate(stuffed["state"]["events"]):
        if e[0] == "promote":
            stuffed["state"]["events"][i] = [
                "promote", "alpha", "keeper", "keeper", "b" * 64]
    refused = False
    try:
        Nursery().rollback(_rehash(copy.deepcopy(stuffed)))
    except ValueError:
        refused = True
    check("pinA11: replay refuses a stuffed hash on a keeper "
          "promote", refused)
    dotted = n.snapshot()
    for i, e in enumerate(dotted["state"]["events"]):
        if e[0] == "promote":
            dotted["state"]["events"][i] = [
                "promote", "alpha", "dot", "dot", "a" * 64]
    check("pinA11: replay accepts a dot promote with a sha256 "
          "hash", Nursery().rollback(_rehash(dotted))
          == dotted["sha256"])
    bare = n.snapshot()
    for i, e in enumerate(bare["state"]["events"]):
        if e[0] == "promote":
            bare["state"]["events"][i] = [
                "promote", "alpha", "dot", "dot", ""]
    refused = False
    try:
        Nursery().rollback(_rehash(copy.deepcopy(bare)))
    except ValueError:
        refused = True
    check("pinA11: replay refuses a dot promote with no hash",
          refused)


def pin_a12_legacy_mark_not_laundered():
    from nursery import migrate_legacy_snapshot
    legacy = _legacy_v9(born(Nursery()))
    legacy["state"]["mark"] = 0  # v9 never wrote one
    refused = False
    try:
        migrate_legacy_snapshot(_rehash(legacy))
    except ValueError:
        refused = True
    check("pinA12: migration refuses a legacy snapshot carrying "
          "a mark", refused)


# --- Slice B pins (candidate state, sections 1-2): written
# pins-first, Dec 26, 2026. Each must FAIL on the branch until
# slice B lands; they join the __main__ run as it passes them.

PKT = [("src-a", "the sky is blue")]


def pin_b1_stage_discipline():
    n = born(Nursery())
    check("pinB1: a fresh claim is stage 1", n.stage("alpha") == 1)
    n.present("alpha", actor="filer-a", sources=PKT)
    check("pinB1: present moves the claim to stage 2",
          n.stage("alpha") == 2)


def pin_b2_candidacy_and_merge():
    n = born(Nursery())
    r = n.present("alpha", actor="filer-a", sources=PKT)
    cands = n.candidacies("alpha")
    check("pinB2: the first presentation opens candidacy 1",
          r["candidacy"] == 1 and len(cands) == 1
          and cands[0]["number"] == 1
          and cands[0]["filer"][1] == "filer-a")
    r2 = n.present("alpha", actor="second-b", sources=PKT)
    cands = n.candidacies("alpha")
    check("pinB2: a second presentation merges, no parallel "
          "candidacy", r2["merged"] and len(cands) == 1)
    check("pinB2: the second presenter is a contributor, "
          "never a filer",
          [list(p) for p in cands[0]["contributors"]]
          == [["second-b", "second-b"]]
          and cands[0]["filer"][1] == "filer-a")


def pin_b3_live_definition():
    n = born(Nursery())
    check("pinB3: an unpresented claim is not live",
          not n.live("alpha"))
    n.present("alpha", actor="filer-a", sources=PKT)
    check("pinB3: a presented claim with no outcome is live",
          n.live("alpha"))


def pin_b4_direct_road_closed():
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    before = len([e for e in n.events if e[0] == "promote"])
    c1 = n.promote("alpha", actor=KEEPER)
    c2 = n.promote("alpha", actor="src-a")
    after = len([e for e in n.events if e[0] == "promote"])
    check("pinB4: promotion during a live candidacy fails for "
          "keeper and root alike, and writes no event",
          not c1["eligible"] and not c2["eligible"]
          and before == after == 0)


def pin_b5_duplicate_merges():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    r = n.present("beta", actor="filer-b",
                  sources=[("src-a", "the sky is blue")])
    cands = n.candidacies("alpha")
    check("pinB5: an exact duplicate presentation merges into "
          "the live candidacy",
          r["merged"] and r["candidate"] == "alpha"
          and cands[0]["duplicates"] == ["beta"]
          and n.candidacies("beta") == [])
    check("pinB5: the duplicate's direct road is closed while "
          "the candidacy is live",
          not n.promote("beta", actor=KEEPER)["eligible"])
    r3 = n.present("gamma", actor="filer-g",
                   sources=[("src-a", "the sky is green")])
    check("pinB5: a non-duplicate opens its own candidacy",
          not r3["merged"] and len(n.candidacies("gamma")) == 1)


def pin_b6_presentations_metered():
    n = born(Nursery())
    n.present("alpha", actor="filer-a", sources=PKT)
    n.present("alpha", actor="second-b", sources=PKT)
    check("pinB6: presentations are counted per key, merges "
          "included", n.presentations()
          == {"filer-a": 1, "second-b": 1})


def pin_b7_migration_wakes_stage_1():
    from nursery import migrate_legacy_snapshot
    migrated, _a = migrate_legacy_snapshot(_legacy_v9(born(Nursery())))
    fresh = Nursery()
    fresh.rollback(migrated)
    check("pinB7: a migrated quarantined claim wakes at stage 1",
          fresh.stage("alpha") == 1
          and fresh.candidacies("alpha") == [])


def pin_b8_forged_candidacy_refused():
    import copy
    n = born(Nursery())
    n.present("alpha", actor="filer-a", sources=PKT)
    snap = n.snapshot()
    forged = copy.deepcopy(snap)
    forged["state"]["candidacies"]["alpha"][0]["filer"] = [
        "mallory", "mallory"]
    refused = False
    try:
        Nursery().rollback(_rehash(forged))
    except ValueError:
        refused = True
    check("pinB8: a candidacy the history does not replay "
          "to is refused", refused)
    forged2 = copy.deepcopy(snap)
    forged2["state"]["associations"]["alpha"]["stage"] = 1
    refused = False
    try:
        Nursery().rollback(_rehash(forged2))
    except ValueError:
        refused = True
    check("pinB8: a stage the events do not support is refused",
          refused)


def pin_b9_present_validation():
    n = born(Nursery())
    refused = 0
    for call in (
            lambda: n.present("nope", actor="f", sources=PKT),
            lambda: n.present("alpha", actor="dot", sources=PKT),
            lambda: n.present("alpha", actor="f", sources=[]),
            lambda: n.present("alpha", actor="f",
                              sources=[("s", "  ")])):
        try:
            call()
        except ValueError:
            refused += 1
    check("pinB9: unknown claim, reserved actor, empty packet "
          "and empty quote all refuse", refused == 4)
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("alpha", actor=KEEPER)
    refused = False
    try:
        n.present("alpha", actor="f", sources=PKT)
    except ValueError:
        refused = True
    check("pinB9: a working claim cannot be presented", refused)


def pin_b10_round_trip():
    n = born(Nursery())
    n.present("alpha", actor="filer-a", sources=PKT)
    snap = n.snapshot()
    fresh = Nursery()
    check("pinB10: a live candidacy rolls back exact",
          fresh.rollback(snap) == snap["sha256"]
          and fresh.stage("alpha") == 2 and fresh.live("alpha")
          and fresh.candidacies("alpha")[0]["filer"][1]
          == "filer-a")


# --- Slice B fix round 1 pins (Grok's ACTUAL seven breaks,
# Dec 26, 2026 -- the first report the keeper received was a
# garbled worker report, disowned by Grok himself; these pins
# are written against his real list, each reproduced by the
# keeper before the fix).

def _consistent_state(n):
    return n.snapshot()


def pin_b11_replay_present_rules():
    import copy
    base = born(Nursery())
    base.present("alpha", actor="filer-a", sources=PKT)
    good = base.snapshot()
    # present as dot
    forged = copy.deepcopy(good)
    for e in forged["state"]["events"]:
        if e[0] == "present":
            e[2] = e[3] = "dot"
    forged["state"]["candidacies"]["alpha"][0]["filer"] = [
        "dot", "dot"]
    forged["state"]["presentations"] = {"dot": 1}
    refused = False
    try:
        Nursery().rollback(_rehash(forged))
    except ValueError:
        refused = True
    check("pinB11: replay refuses a present signed by dot",
          refused)
    # present before observe
    forged = copy.deepcopy(good)
    ev = forged["state"]["events"]
    pres = [e for e in ev if e[0] == "present"]
    rest = [e for e in ev if e[0] != "present"]
    forged["state"]["events"] = pres + rest
    refused = False
    try:
        Nursery().rollback(_rehash(forged))
    except ValueError:
        refused = True
    check("pinB11: replay refuses a present before the "
          "claim's first observation", refused)
    # present on a working claim
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("alpha", actor=KEEPER)
    snap = n.snapshot()
    snap["state"]["events"].append(
        ["present", "alpha", "filer-a", "filer-a"])
    snap["state"]["candidacies"] = {"alpha": [{
        "number": 1, "filer": ["filer-a", "filer-a"],
        "packet": {"sources": [["src-a", "the sky is blue"]],
                   "associations": []},
        "contributors": [], "duplicates": [], "outcome": None}]}
    snap["state"]["presentations"] = {"filer-a": 1}
    snap["state"]["associations"]["alpha"]["stage"] = 2
    refused = False
    try:
        Nursery().rollback(_rehash(snap))
    except ValueError:
        refused = True
    check("pinB11: replay refuses a present on a working claim",
          refused)


def pin_b12_packet_validation_atomic():
    n = born(Nursery())
    n.present("alpha", actor="filer-a", sources=PKT)
    snap = n.snapshot()
    snap["state"]["candidacies"]["alpha"][0]["packet"][
        "sources"] = [123, None]
    victim = born(Nursery())
    outcome = None
    try:
        victim.rollback(_rehash(snap))
        outcome = "accepted"
    except ValueError:
        outcome = "value"
    except TypeError:
        outcome = "type"
    check("pinB12: a malformed packet refuses as ValueError",
          outcome == "value")
    check("pinB12: a refused rollback leaves the nursery "
          "untouched", victim.candidacies("alpha") == []
          and victim.stage("alpha") == 1)
    import copy
    snap2 = born(Nursery()).snapshot()
    snap2["state"]["candidacies"] = {"ghost": []}
    refused = False
    try:
        Nursery().rollback(_rehash(snap2))
    except ValueError:
        refused = True
    check("pinB12: ghost candidacies are refused", refused)
    snap3 = copy.deepcopy(n.snapshot())
    snap3["state"]["candidacies"]["alpha"][0]["packet"][
        "sources"] = []
    refused = False
    try:
        Nursery().rollback(_rehash(snap3))
    except ValueError:
        refused = True
    check("pinB12: an empty packet is refused", refused)
    snap4 = copy.deepcopy(n.snapshot())
    snap4["state"]["candidacies"]["alpha"][0]["extra"] = 1
    refused = False
    try:
        Nursery().rollback(_rehash(snap4))
    except ValueError:
        refused = True
    check("pinB12: a candidacy with extra keys is refused",
          refused)


def pin_b13_no_pre_mark_present():
    from nursery import migrate_legacy_snapshot
    n = born(Nursery())
    snap9 = n.snapshot()
    st = snap9["state"]
    st["version"] = 9
    for key in ("mark", "candidacies", "presentations",
                "verdicts"):
        st.pop(key)
    for a in st["associations"].values():
        a.pop("stage")
    for e in st["events"]:
        if e[0] == "observe":
            del e[4]
    mig, _a = migrate_legacy_snapshot(_rehash(snap9))
    st = mig["state"]
    st["events"].insert(0, ["present", "alpha", "filer-a",
                            "filer-a"])
    st["mark"] = len(st["events"])
    st["candidacies"] = {"alpha": [{
        "number": 1, "filer": ["filer-a", "filer-a"],
        "packet": {"sources": [["src-a", "q"]],
                   "associations": []},
        "contributors": [], "duplicates": [], "outcome": None}]}
    st["presentations"] = {"filer-a": 1}
    st["associations"]["alpha"]["stage"] = 2
    refused = False
    try:
        Nursery().rollback(_rehash(mig))
    except ValueError:
        refused = True
    check("pinB13: a present event before the mark is refused",
          refused)


def pin_b14_duplicate_whole_identity():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "ᾳ",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "α",
              parents=(), observed_at=2.0)
    n.present("alpha", actor="filer-a",
              sources=[("ᾳ", "the sky is blue")])
    r = n.present("beta", actor="filer-b",
                  sources=[("α", "the sky is blue")])
    check("pinB14: the same source under the fold's other "
          "spelling is the same source", r["merged"])
    n2 = Nursery()
    n2.observe("o1", "c1", "the sky is blue", "src-a",
               parents=(), observed_at=1.0)
    n2.observe("o2", "c3", "the sky is blue", "src-a",
               parents=(), observed_at=2.0)
    n2.observe("o3", "c3", "the sky is blue", "src-b",
               parents=(), observed_at=3.0)
    n2.present("c1", actor="filer-a", sources=PKT)
    check("pinB14: an unpresented exact twin cannot promote "
          "past a live candidacy",
          not n2.promote("c3", actor=KEEPER)["eligible"])


def pin_b15_no_exit_around_a_live_candidacy():
    n = born(Nursery())
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT)
    refused = 0
    try:
        n.supersede("alpha", "gamma", source_id="src-a",
                    reason="gamma covers it now")
    except ValueError:
        refused += 1
    try:
        n.retire("alpha", source_id="src-a",
                 reason="a clean reason for retiring this")
    except ValueError:
        refused += 1
    check("pinB15: supersede and retire refuse a live "
          "candidate", refused == 2
          and n.status("alpha") == "quarantine"
          and n.live("alpha"))


def pin_b16_migration_refuses_joint3_keys():
    from nursery import migrate_legacy_snapshot
    def v9():
        n = born(Nursery())
        snap = n.snapshot()
        st = snap["state"]
        st["version"] = 9
        st.pop("mark")
        for e in st["events"]:
            if e[0] == "observe":
                del e[4]
        return snap
    refused = 0
    snap = v9()
    snap["state"]["candidacies"] = {"ghost": []}
    snap["state"].pop("presentations")
    for a in snap["state"]["associations"].values():
        a.pop("stage")
    try:
        migrate_legacy_snapshot(_rehash(snap))
    except ValueError:
        refused += 1
    snap = v9()
    snap["state"].pop("candidacies")
    snap["state"].pop("presentations")
    try:
        migrate_legacy_snapshot(_rehash(snap))
    except ValueError:
        refused += 1
    check("pinB16: migration refuses legacy snapshots "
          "carrying candidacies or a stage", refused == 2)


def pin_b17_present_input_types():
    n = born(Nursery())
    refused = 0
    for kw in (dict(sources=123),
               dict(sources=PKT, associations=None),
               dict(sources=PKT, associations="alpha")):
        try:
            n.present("alpha", actor="filer-a", **kw)
        except ValueError:
            refused += 1
        except TypeError:
            pass
    check("pinB17: present() refuses non-list sources and "
          "associations as ValueError", refused == 3)


# --- Slice B fix round 2 pins (Grok's three remaining breaks,
# Dec 26, 2026; each reproduced by the keeper before the fix).

def pin_b18_birth_identity_overlap():
    n = Nursery()
    n.observe("o1", "c1", "the sky is blue", "ᾳ",
              parents=(), observed_at=1.0)
    n.observe("o2", "c2", "the sky is blue", "ΑΙ",
              parents=(), observed_at=2.0)
    n.present("c1", actor="filer-a",
              sources=[("ᾳ", "the sky is blue")])
    r = n.present("c2", actor="filer-b",
                  sources=[("ΑΙ", "the sky is blue")])
    check("pinB18: sources whose key pairs overlap are the "
          "same source (the iota spellings)", r["merged"])
    n2 = Nursery()
    n2.observe("o1", "c1", "the sky is blue", "ᾳ",
               parents=(), observed_at=1.0)
    n2.observe("o2", "c3", "the sky is blue", "ΑΙ",
               parents=(), observed_at=2.0)
    n2.observe("o3", "c3", "the sky is blue", "src-b",
               parents=(), observed_at=3.0)
    n2.present("c1", actor="filer-a",
               sources=[("ᾳ", "the sky is blue")])
    check("pinB18: an unpresented iota-spelled twin cannot "
          "promote past a live candidacy",
          not n2.promote("c3", actor=KEEPER)["eligible"])


def _splice_candidacy(snap, before_kind):
    ev = snap["state"]["events"]
    i = next(i for i, e in enumerate(ev) if e[0] == before_kind)
    ev.insert(i, ["present", "alpha", "filer-a", "filer-a"])
    snap["state"]["candidacies"] = {"alpha": [{
        "number": 1, "filer": ["filer-a", "filer-a"],
        "packet": {"sources": [["src-a", "the sky is blue"]],
                   "associations": []},
        "contributors": [], "duplicates": [], "outcome": None}]}
    snap["state"]["presentations"] = {"filer-a": 1}
    snap["state"]["associations"]["alpha"]["stage"] = 2
    return snap


def pin_b19_replay_exits_closed():
    m = Nursery()
    m.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    m.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    m.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    m.promote("gamma", actor=KEEPER)
    m.supersede("alpha", "gamma", source_id="src-a",
                reason="gamma covers it")
    refused = False
    try:
        Nursery().rollback(_rehash(_splice_candidacy(
            m.snapshot(), "supersede")))
    except ValueError:
        refused = True
    check("pinB19: replay refuses a supersede of a live "
          "candidate", refused)
    m2 = Nursery()
    m2.observe("o1", "alpha", "the sky is blue", "src-a",
               parents=(), observed_at=1.0)
    m2.retire("alpha", source_id="src-a",
              reason="a root asks for retirement")
    m2.retire("alpha", source_id="keeper",
              reason="a root asks for retirement")
    refused = False
    try:
        Nursery().rollback(_rehash(_splice_candidacy(
            m2.snapshot(), "retire")))
    except ValueError:
        refused = True
    check("pinB19: replay refuses a retire of a live "
          "candidate", refused)


def pin_b20_packet_canonicality():
    def attempt(mutate):
        n = born(Nursery())
        n.present("alpha", actor="filer-a", sources=PKT)
        snap = n.snapshot()
        mutate(snap["state"]["candidacies"]["alpha"][0]
               ["packet"])
        try:
            Nursery().rollback(_rehash(snap))
            return False
        except ValueError:
            return True
    check("pinB20: an uncanonical packet source refuses",
          attempt(lambda pk: pk.update(
              sources=[[" SRC-A ", "the sky is blue"]])))
    check("pinB20: an over-long packet quote refuses",
          attempt(lambda pk: pk.update(
              sources=[["src-a", "x" * 10001]])))
    check("pinB20: a duplicate packet source pair refuses",
          attempt(lambda pk: pk.update(
              sources=[["src-a", "q1"], ["src-a", "q1"]])))
    check("pinB20: unsorted packet associations refuse",
          attempt(lambda pk: pk.update(
              associations=["zeta", "alpha"])))
    check("pinB20: duplicate packet associations refuse",
          attempt(lambda pk: pk.update(
              associations=["alpha", "alpha"])))
    check("pinB20: an uncanonical packet association refuses",
          attempt(lambda pk: pk.update(
              associations=[" Alpha "])))


# --- Slice C pins: judgment (verdicts, the conflict line,
# executors, holds, mooting). Written before the code.

SETTLER_PKT = [("src-a", "the sky is blue")]


def _judged():
    """alpha presented by filer-a (born of src-a, witnessed
    by src-b); gamma working and linked."""
    n = born(Nursery())
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["gamma"])
    return n


def pin_c1_verdict_records_and_conflict_line():
    n = _judged()
    r = n.verdict("alpha", value="promote", actor="grader-a",
                  reason="the packet carries it")
    check("pinC1: an eligible grader signs a promote verdict",
          r["value"] == "promote"
          and len(n.verdicts("alpha")) == 1)
    rec = n.verdicts("alpha")[0]
    check("pinC1: the record carries candidacy, version, "
          "grader and digest", rec["candidacy"] == 1
          and len(rec["packet_version"]) == 64
          and rec["grader"] == ["grader-a", "grader-a"]
          and len(rec["reason_digest"]) == 64)
    refused = 0
    for actor in ("filer-a", "src-a"):
        try:
            n.verdict("alpha", value="hold", actor=actor,
                      reason="grading my own side")
        except ValueError:
            refused += 1
    check("pinC1: filer and birth roots are disqualified",
          refused == 2)
    r = n.verdict("alpha", value="hold", actor="src-b",
                  reason="a root of the linked claim is "
                         "disclosed, not disqualified")
    check("pinC1: a root of an associated claim may grade",
          r["value"] == "hold")
    n.present("alpha", actor="helper-b", sources=PKT)
    try:
        n.verdict("alpha", value="hold", actor="helper-b",
                  reason="I presented evidence here")
        contrib = False
    except ValueError:
        contrib = True
    check("pinC1: a contributor of evidence-since cannot "
          "grade", contrib)


def pin_c2_verdict_guards():
    n = _judged()
    refused = 0
    for kw in (dict(value="promote", actor="dot",
                    reason="the gate does not grade"),
               dict(value="reopened", actor="grader-a",
                    reason="no re-filing exists yet"),
               dict(value="refuse", actor="grader-a",
                    reason="no ground stated"),
               dict(value="promote", actor="grader-a",
                    reason="a ground on a promote",
                    ground="merits")):
        try:
            n.verdict("alpha", **kw)
        except ValueError:
            refused += 1
    check("pinC2: dot, reopened, groundless refuse and "
          "grounded promote all refuse", refused == 4)
    r = n.verdict("alpha", value="refuse", actor="grader-a",
                  reason="the shelf answers it",
                  ground="merits")
    check("pinC2: a refuse verdict carries its ground",
          r["ground"] == "merits")
    # the keeper does not grade a claim filed by its sole root
    n2 = Nursery()
    n2.observe("o1", "solo", "a lone claim", "only-root",
               parents=(), observed_at=1.0)
    n2.present("solo", actor="only-root",
               sources=[("only-root", "a lone claim")])
    try:
        n2.verdict("solo", value="promote", actor=KEEPER,
                   reason="no one left to execute a refusal")
        recusal = False
    except ValueError:
        recusal = True
    check("pinC2: the keeper does not grade a claim filed "
          "by its sole root", recusal)


def pin_c3_replacement_and_holds_yield():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="promote it")
    n.verdict("alpha", value="hold", actor="grader-b",
              reason="wait for more")
    check("pinC3: a hold does not displace a promote",
          n.promote("alpha", actor=KEEPER)["eligible"])
    n2 = _judged()
    n2.verdict("alpha", value="hold", actor="grader-a",
               reason="wait")
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="now it carries")
    check("pinC3: a grader replaces their own verdict",
          n2.promote("alpha", actor=KEEPER)["eligible"])


def pin_c4_execution_on_a_verdict():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="walk it through")
    check("pinC4: the grader cannot execute their own "
          "verdict", not n.promote(
              "alpha", actor="grader-a")["eligible"])
    r = n.promote("alpha", actor=KEEPER)
    check("pinC4: a standing executor walks the claim "
          "through the door", r["eligible"]
          and n.status("alpha") == "working")
    check("pinC4: the candidacy's outcome is promoted",
          n.candidacies("alpha")[-1]["outcome"] == "promoted")
    # mere arrival of evidence does not stale a decision
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    n2.present("alpha", actor="helper-b",
               sources=[("src-b", "the sky is blue")])
    check("pinC4: evidence arriving does not stale a "
          "decision verdict",
          n2.promote("alpha", actor=KEEPER)["eligible"])
    # but any evidence stales a hold
    n3 = _judged()
    n3.verdict("alpha", value="hold", actor="grader-a",
               reason="wait for the second source")
    n3.present("alpha", actor="helper-b",
               sources=[("src-b", "the sky is blue")])
    gov = n3.governing("alpha")
    check("pinC4: any new evidence stales a hold",
          gov["holds"][0]["stale"])


def pin_c5_conflicting_verdicts():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="for")
    n.verdict("alpha", value="refuse", actor="grader-b",
              reason="against", ground="merits")
    check("pinC5: in conflict, no root executes",
          not n.promote("alpha", actor="src-a")["eligible"])
    check("pinC5: the keeper who authored neither decides "
          "by executing", n.promote(
              "alpha", actor=KEEPER)["eligible"])
    n2 = _judged()
    n2.verdict("alpha", value="refuse", actor="grader-b",
               reason="against", ground="merits")
    try:
        n2.verdict("alpha", value="promote", actor=KEEPER,
                   reason="the keeper may not create one")
        prevented = False
    except ValueError:
        prevented = True
    check("pinC5: the keeper may not sign a verdict that "
          "creates a conflict", prevented)


def pin_c6_duplicate_fate_at_promotion():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o9", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=1.5)
    n.observe("o2", "beta", "the sky is blue", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "beta", "the sky is blue", "src-b",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.present("beta", actor="filer-b", sources=PKT)
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    n.promote("alpha", actor=KEEPER)
    r = n.promote("beta", actor=KEEPER)
    check("pinC6: a promoted claim's duplicate is "
          "mooted-for", not r["eligible"]
          and any("mooted-for" in x for x in r["reasons"]))


def pin_c7_moot_for():
    n = _judged()
    r = n.moot("alpha", settler="gamma", relation="for",
               actor="src-a", reason="gamma settles it")
    check("pinC7: a birth root moots for a linked settler",
          n.candidacies("alpha")[-1]["outcome"] == "mooted"
          and r["moot"]["settler"] == "gamma"
          and r["moot"]["relation"] == "for")
    n2 = _judged()
    refused = 0
    for kw in (dict(settler="gamma", relation="for",
                    actor="filer-a", reason="the filer may not"),
               dict(settler="gamma", relation="for",
                    actor="dot", reason="dot marks no moot"),
               dict(settler="alpha", relation="for",
                    actor="src-a", reason="no settler")):
        try:
            n2.moot("alpha", **kw)
        except ValueError:
            refused += 1
    check("pinC7: filer, dot and a non-settler all refuse",
          refused == 3)


def pin_c8_moot_against():
    n = _judged()
    n.observe("o5", "delta", "the sky is blue-grey", "src-a",
              parents=(), observed_at=5.0)
    n.observe("o6", "delta", "the sky is blue-grey", "src-b",
              parents=(), observed_at=6.0)
    n.promote("delta", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["delta"])
    r = n.moot("alpha", settler="gamma", relation="against",
               actor="grader-a", executor=KEEPER,
               reason="gamma settles it against")
    moot = r["moot"]
    check("pinC8: mooting against cites the settler and "
          "the second bearing claim",
          moot["citations"] == ["gamma", "delta"]
          and moot["executor"] == ["keeper", "keeper"])
    n2 = _judged()
    r2 = n2.moot("alpha", settler="gamma", relation="against",
                 actor="grader-a", executor=KEEPER,
                 reason="gamma alone bears")
    check("pinC8: one bearing claim is said so on the "
          "record", r2["moot"]["citations"] == ["gamma"]
          and r2["moot"]["one_claim"])
    n3 = _judged()
    try:
        n3.moot("alpha", settler="gamma", relation="against",
                actor="grader-a", executor="grader-a",
                reason="one key is not two")
        distinct = False
    except ValueError:
        distinct = True
    check("pinC8: mooting against takes two distinct keys",
          distinct)


def pin_c9_verdicts_and_moots_replay():
    import copy
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    snap = n.snapshot()
    back = Nursery()
    back.rollback(snap)
    check("pinC9: verdict records roll back exact",
          back.verdicts("alpha") == n.verdicts("alpha"))
    forged = copy.deepcopy(snap)
    forged["state"]["verdicts"]["alpha"][0]["value"] = "refuse"
    refused = False
    try:
        Nursery().rollback(_rehash(forged))
    except ValueError:
        refused = True
    check("pinC9: a verdict record the events do not "
          "support is refused", refused)
    n2 = _judged()
    n2.moot("alpha", settler="gamma", relation="for",
            actor="src-a", reason="gamma settles it")
    snap2 = n2.snapshot()
    back2 = Nursery()
    back2.rollback(snap2)
    check("pinC9: a moot record rolls back exact",
          back2.candidacies("alpha")
          == n2.candidacies("alpha"))
    forged2 = copy.deepcopy(snap2)
    forged2["state"]["candidacies"]["alpha"][0]["moot"][
        "settler"] = "alpha"
    refused = False
    try:
        Nursery().rollback(_rehash(forged2))
    except ValueError:
        refused = True
    check("pinC9: a moot record the events do not support "
          "is refused", refused)


def _forge_verdict(snap, claim, **record_kw):
    """Rewrite the claim's first verdict record and its event
    to match, and rehash: the forgery rollback must refuse."""
    import copy
    f = copy.deepcopy(snap)
    rec = f["state"]["verdicts"][claim][0]
    event = next(e for e in f["state"]["events"]
                 if e[0] == "verdict")
    for k, v in record_kw.items():
        if k == "grader":
            rec["grader"] = [v, v]
            event[3], event[4] = v, v
        elif k == "value":
            rec["value"] = v
            event[2] = v
        elif k == "reason_digest":
            rec["reason_digest"] = v
            event[5] = v
    return _rehash(f)


def _rollback_refused(snap):
    try:
        Nursery().rollback(snap)
        return False
    except ValueError:
        return True


# --- Slice C fix round 1 pins (Grok's nine breaks, Dec 26,
# 2026; each reproduced by the keeper before the fix. Break 5
# is pinned the other way: see pin_c15.)

def pin_c11_replay_verdict_enforces_the_line():
    import hashlib
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    snap = n.snapshot()
    empty = hashlib.sha256(b"").hexdigest()
    check("pinC11: replay refuses a verdict signed by dot",
          _rollback_refused(_forge_verdict(snap, "alpha",
                                           grader="dot")))
    check("pinC11: replay refuses a reopened verdict",
          _rollback_refused(_forge_verdict(snap, "alpha",
                                           value="reopened")))
    check("pinC11: replay refuses a verdict signed by the "
          "filer", _rollback_refused(_forge_verdict(
              snap, "alpha", grader="filer-a")))
    check("pinC11: replay refuses a verdict signed by a "
          "birth root", _rollback_refused(_forge_verdict(
              snap, "alpha", grader="src-a")))
    check("pinC11: replay refuses the empty-reason digest",
          _rollback_refused(_forge_verdict(
              snap, "alpha", reason_digest=empty)))
    n2 = Nursery()
    n2.observe("o1", "solo", "a lone claim", "only-root",
               parents=(), observed_at=1.0)
    n2.observe("o2", "solo", "a lone claim", "other",
               parents=(), observed_at=2.0)
    n2.present("solo", actor="only-root",
               sources=[("only-root", "a lone claim")])
    n2.verdict("solo", value="promote", actor="grader-a",
               reason="carries")
    check("pinC11: replay refuses the keeper's verdict on a "
          "claim filed by its sole root",
          _rollback_refused(_forge_verdict(
              n2.snapshot(), "solo", grader="keeper")))


def pin_c12_replay_moot_enforces_the_line():
    import copy
    n = _judged()
    n.moot("alpha", settler="gamma", relation="for",
           actor="src-a", reason="gamma settles it")
    snap = n.snapshot()
    f = copy.deepcopy(snap)
    mo = f["state"]["candidacies"]["alpha"][0]["moot"]
    mo["actor"] = ["filer-a", "filer-a"]
    mo["executor"] = ["filer-a", "filer-a"]
    for e in f["state"]["events"]:
        if e[0] == "moot":
            e[4], e[5] = "filer-a", "filer-a"
    check("pinC12: replay refuses a moot-for signed by the "
          "filer", _rollback_refused(_rehash(f)))
    f = copy.deepcopy(snap)
    f["state"]["candidacies"]["alpha"][0]["moot"][
        "settler"] = "alpha"
    for e in f["state"]["events"]:
        if e[0] == "moot":
            e[2] = "alpha"
    check("pinC12: replay refuses a moot whose settler does "
          "not stand", _rollback_refused(_rehash(f)))
    n2 = _judged()
    n2.observe("o5", "delta", "the sky is blue-grey", "src-a",
               parents=(), observed_at=5.0)
    n2.observe("o6", "delta", "the sky is blue-grey", "src-b",
               parents=(), observed_at=6.0)
    n2.promote("delta", actor=KEEPER)
    n2.present("alpha", actor="filer-a", sources=PKT,
               associations=["delta"])
    n2.moot("alpha", settler="gamma", relation="against",
            actor="grader-a", executor=KEEPER,
            reason="gamma settles it against")
    f = copy.deepcopy(n2.snapshot())
    mo = f["state"]["candidacies"]["alpha"][-1]["moot"]
    mo["citations"] = ["gamma"]
    mo["one_claim"] = True
    check("pinC12: replay refuses a moot-against whose "
          "citations are not the record's citations",
          _rollback_refused(_rehash(f)))


def pin_c13_conflict_decider_executes():
    n = _judged()
    n.verdict("alpha", value="promote", actor=KEEPER,
              reason="for")
    n.verdict("alpha", value="refuse", actor="grader-b",
              reason="against", ground="merits")
    r = n.promote("alpha", actor="grader-c")
    check("pinC13: an eligible grader who signed neither "
          "verdict decides a conflict by executing",
          r["eligible"] and n.status("alpha") == "working")
    back = Nursery()
    back.rollback(n.snapshot())
    check("pinC13: the decider's execution rolls back",
          back.status("alpha") == "working")


def pin_c14_every_signer_is_tracked():
    n = _judged()
    n.verdict("alpha", value="promote", actor=KEEPER,
              reason="for")
    n.verdict("alpha", value="promote", actor="grader-b",
              reason="also for")
    check("pinC14: a signer of a governing promote verdict "
          "may not execute it, however many signed",
          not n.promote("alpha", actor=KEEPER)["eligible"])
    r = n.promote("alpha", actor="src-a")
    check("pinC14: a standing holder who signed nothing "
          "executes", r["eligible"])
    back = Nursery()
    back.rollback(n.snapshot())
    check("pinC14: the executed history rolls back",
          back.status("alpha") == "working")
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor=KEEPER,
               reason="for")
    n2.verdict("alpha", value="promote", actor="grader-b",
               reason="also for")
    n2.verdict("alpha", value="refuse", actor="grader-c",
               reason="against", ground="merits")
    check("pinC14: the keeper who signed a promote verdict "
          "does not decide the conflict it created",
          not n2.promote("alpha", actor=KEEPER)["eligible"])
    check("pinC14: a grader who signed neither decides",
          n2.promote("alpha", actor="grader-d")["eligible"])


def pin_c15_conflicts_judged_as_of_signing():
    # Grok's break 5, graded against the design: section 2
    # and item 40 settle that conflict relations are judged
    # as of signing -- evidence merged later, by anyone,
    # including a signer, never retroactively disqualifies
    # a signed verdict or its executor, and present() is
    # open to any key. This pin holds the settlement.
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    n.present("alpha", actor="grader-a", sources=PKT)
    gov = n.governing("alpha")
    check("pinC15: a signer's later contribution does not "
          "void their signed verdict (design section 2, "
          "item 40)", gov["promote"] is not None)
    try:
        n.verdict("alpha", value="hold", actor="grader-a",
                  reason="grading my own evidence now")
        later = True
    except ValueError:
        later = False
    check("pinC15: the contributor the merge made may not "
          "sign a later verdict", not later)
    check("pinC15: the signed verdict still executes",
          n.promote("alpha", actor=KEEPER)["eligible"])


def pin_c16_replay_promote_standing_and_fate():
    import copy
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    n.promote("alpha", actor=KEEPER)
    f = copy.deepcopy(n.snapshot())
    for e in f["state"]["events"]:
        if e[0] == "promote" and e[1] == "alpha":
            e[2], e[3] = "mallory", "mallory"
    check("pinC16: replay refuses a promote executed by a "
          "stranger with no standing",
          _rollback_refused(_rehash(f)))
    n2 = Nursery()
    n2.observe("o1", "alpha", "the sky is blue", "src-a",
               parents=(), observed_at=1.0)
    n2.observe("o9", "alpha", "the sky is blue", "src-b",
               parents=(), observed_at=1.5)
    n2.observe("o2", "beta", "the sky is blue", "src-a",
               parents=(), observed_at=2.0)
    n2.observe("o3", "beta", "the sky is blue", "src-b",
               parents=(), observed_at=3.0)
    n2.present("alpha", actor="filer-a", sources=PKT)
    n2.present("beta", actor="filer-b", sources=PKT)
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    n2.promote("alpha", actor=KEEPER)
    f = copy.deepcopy(n2.snapshot())
    f["state"]["events"].append(
        ["promote", "beta", "keeper", "keeper", ""])
    f["state"]["associations"]["beta"]["status"] = "working"
    f["state"]["associations"]["beta"]["promotions"] = 1
    f["state"]["associations"]["beta"][
        "consumed_roots"] = [["src-a", "src-a"],
                             ["src-b", "src-b"]]
    check("pinC16: replay refuses a promote its duplicate "
          "fate closes", _rollback_refused(_rehash(f)))
    n3 = Nursery()
    n3.observe("o1", "alpha", "the sky is blue", "src-a",
               parents=None, observed_at=1.0)
    n3.observe("o1b", "alpha", "the sky is blue", "src-b",
               parents=(), observed_at=1.5)
    n3.observe("o1c", "alpha", "the sky is blue", "src-c",
               parents=(), observed_at=1.6)
    n3.observe("o2", "beta", "the sky is blue", "src-a",
               parents=(), observed_at=2.0)
    n3.present("alpha", actor="filer-a", sources=PKT)
    n3.present("beta", actor="filer-b", sources=PKT)
    n3.verdict("alpha", value="promote", actor="grader-a",
               reason="for")
    n3.verdict("alpha", value="refuse", actor="grader-b",
               reason="against", ground="merits")
    f = copy.deepcopy(n3.snapshot())
    f["state"]["events"].append(
        ["promote", "alpha", "src-a", "src-a", ""])
    f["state"]["associations"]["alpha"][
        "status"] = "working"
    f["state"]["associations"]["alpha"]["promotions"] = 1
    f["state"]["associations"]["alpha"][
        "consumed_roots"] = [["src-b", "src-b"],
                             ["src-c", "src-c"]]
    f["state"]["candidacies"]["alpha"][-1][
        "outcome"] = "promoted"
    check("pinC16: replay refuses a conflicted execution by "
          "a recorded duplicate's birth root",
          _rollback_refused(_rehash(f)))


def pin_c17_unpresented_twin_fate():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "beta", "the sky is blue", "src-b",
              parents=(), observed_at=3.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    n.promote("alpha", actor=KEEPER)
    r = n.promote("beta", actor=KEEPER)
    check("pinC17: a promoted claim's unpresented birth-"
          "twin is mooted-for, presented or not",
          not r["eligible"]
          and any("mooted-for" in x for x in r["reasons"]))


def pin_c18_relied_upon_must_still_stand():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="gamma carries it",
              relied_upon=[("assoc", "gamma")])
    n.request_retirement("gamma", source_id="src-a",
                         reason="gamma is withdrawn")
    n.retire("gamma", source_id=KEEPER,
             reason="gamma is withdrawn")
    gov = n.governing("alpha")
    check("pinC18: a verdict that relied on a retired "
          "claim is stale and governs nothing",
          gov["promote"] is None
          and not n.promote("alpha", actor=KEEPER)[
              "eligible"])
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="gamma carries it",
               relied_upon=[("assoc", "gamma")])
    n2.contradict("gamma", "c1", "gamma is contested",
                  source_id="src-a")
    check("pinC18: a verdict that relied on a disputed "
          "claim is stale", n2.governing("alpha")[
              "promote"] is None)


def pin_c19_relied_upon_validation():
    n = _judged()
    refused = 0
    for bad in (123, None, [("src", "src-absent")],
                [("assoc", "delta")]):
        try:
            n.verdict("alpha", value="promote",
                      actor="grader-a", reason="x",
                      relied_upon=bad)
        except ValueError:
            refused += 1
    check("pinC19: verdict() refuses untyped and absent "
          "relied_upon refs, all as ValueError", refused == 4)
    r = n.verdict("alpha", value="promote", actor="grader-a",
                  reason="carries",
                  relied_upon=[("src", " SRC-A "),
                               ("assoc", "gamma")])
    check("pinC19: canonicalisable refs are stored "
          "canonical", r["relied_upon"] == [
              ["src", "src-a"], ["assoc", "gamma"]])
    import copy
    f = copy.deepcopy(n.snapshot())
    f["state"]["verdicts"]["alpha"][0]["relied_upon"] = [
        ["src", " SRC-A "]]
    check("pinC19: rollback refuses an uncanonical "
          "relied_upon ref", _rollback_refused(_rehash(f)))


def pin_c20_twin_candidacy_freezes_no_working_claim():
    n = Nursery()
    n.observe("o1", "gamma", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "gamma", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("gamma", actor=KEEPER)
    n.observe("o3", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.request_retirement("gamma", source_id="src-a",
                         reason="gamma is withdrawn")
    try:
        n.retire("gamma", source_id=KEEPER,
                 reason="gamma is withdrawn")
        retired = n.status("gamma") == "retired"
    except ValueError:
        retired = False
    check("pinC20: a twin's live candidacy does not freeze "
          "retirement of the working claim", retired)
    back = Nursery()
    back.rollback(n.snapshot())
    check("pinC20: the retirement rolls back",
          back.status("gamma") == "retired")


def _forge_execution(snap):
    """Append a keeper promote event for alpha and dress the
    state as if it executed: the forgery rollback must
    refuse wherever the execution was unlawful."""
    import copy
    f = copy.deepcopy(snap)
    f["state"]["events"].append(
        ["promote", "alpha", "keeper", "keeper", ""])
    f["state"]["associations"]["alpha"]["status"] = "working"
    f["state"]["associations"]["alpha"]["promotions"] = 1
    f["state"]["associations"]["alpha"]["consumed_roots"] = [
        ["src-a", "src-a"], ["src-b", "src-b"]]
    f["state"]["candidacies"]["alpha"][-1][
        "outcome"] = "promoted"
    return _rehash(f)


# --- Slice C fix round 2 pins (Grok's four remaining breaks,
# Dec 26, 2026; each reproduced by the keeper before the fix.
# All four are replay mismatches: replay must rebuild and
# judge exactly as the live verbs do.)

def pin_c21_replay_moot_against_matches_live():
    import copy
    # two bearing claims: citations are the settler and the
    # first bearing claim, one_claim False (live moot()).
    n = _judged()
    n.observe("o5", "delta", "the sky is blue-grey", "src-a",
              parents=(), observed_at=5.0)
    n.observe("o6", "delta", "the sky is blue-grey", "src-b",
              parents=(), observed_at=6.0)
    n.promote("delta", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["delta"])
    n.moot("alpha", settler="gamma", relation="against",
           actor="grader-a", executor=KEEPER,
           reason="gamma settles it against")
    back = Nursery()
    back.rollback(n.snapshot())
    check("pinC21: an honest two-bearing moot-against "
          "rolls back exact",
          back.candidacies("alpha") == n.candidacies("alpha"))
    # one bearing claim: citations are the settler alone,
    # one_claim True.
    n2 = _judged()
    n2.moot("alpha", settler="gamma", relation="against",
            actor="grader-a", executor=KEEPER,
            reason="gamma alone bears")
    back2 = Nursery()
    back2.rollback(n2.snapshot())
    check("pinC21: an honest one-bearing moot-against "
          "rolls back exact",
          back2.candidacies("alpha")
          == n2.candidacies("alpha"))
    # a birth root executes while the keeper is eligible:
    # live moot() allows any birth root or the keeper.
    n3 = _judged()
    n3.moot("alpha", settler="gamma", relation="against",
            actor="grader-a", executor="src-a",
            reason="a birth root executes")
    back3 = Nursery()
    back3.rollback(n3.snapshot())
    check("pinC21: an honest moot-against executed by a "
          "birth root rolls back exact",
          back3.candidacies("alpha")
          == n3.candidacies("alpha"))
    # a stranger executes: no standing, refused.
    f = copy.deepcopy(n3.snapshot())
    f["state"]["candidacies"]["alpha"][-1]["moot"][
        "executor"] = ["mallory", "mallory"]
    check("pinC21: replay refuses a moot-against executed "
          "by a hand with no standing",
          _rollback_refused(_rehash(f)))


def pin_c22_replay_verdict_keeper_conflict():
    import copy
    import hashlib
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    f = copy.deepcopy(n.snapshot())
    digest = hashlib.sha256(
        b"the keeper refuses late").hexdigest()
    rec = dict(f["state"]["verdicts"]["alpha"][0])
    rec.update({"value": "refuse", "ground": "merits",
                "grader": ["keeper", "keeper"],
                "reason_digest": digest, "relied_upon": []})
    f["state"]["verdicts"]["alpha"].append(rec)
    f["state"]["events"].append(
        ["verdict", "alpha", "refuse", "keeper", "keeper",
         digest])
    check("pinC22: replay refuses a keeper refuse that "
          "creates a conflict with a governing promote",
          _rollback_refused(_rehash(f)))
    n2 = _judged()
    n2.verdict("alpha", value="refuse", actor="grader-b",
               reason="against", ground="merits")
    f2 = copy.deepcopy(n2.snapshot())
    digest2 = hashlib.sha256(
        b"the keeper promotes late").hexdigest()
    rec2 = dict(f2["state"]["verdicts"]["alpha"][0])
    rec2.update({"value": "promote", "ground": None,
                 "grader": ["keeper", "keeper"],
                 "reason_digest": digest2, "relied_upon": []})
    f2["state"]["verdicts"]["alpha"].append(rec2)
    f2["state"]["events"].append(
        ["verdict", "alpha", "promote", "keeper", "keeper",
         digest2])
    check("pinC22: replay refuses a keeper promote that "
          "creates a conflict with a governing refuse",
          _rollback_refused(_rehash(f2)))
    n3 = _judged()
    n3.verdict("alpha", value="promote", actor=KEEPER,
               reason="nothing else governs")
    back3 = Nursery()
    back3.rollback(n3.snapshot())
    check("pinC22: a keeper verdict with no governing "
          "opposite rolls back exact",
          back3.verdicts("alpha") == n3.verdicts("alpha"))


def pin_c23_replay_moot_for_current_graders():
    import copy
    import hashlib
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries")
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="wait instead")
    f = copy.deepcopy(n.snapshot())
    digest = hashlib.sha256(
        b"mooting on a replaced vote").hexdigest()
    cand = f["state"]["candidacies"]["alpha"][0]
    cand["outcome"] = "mooted"
    cand["moot"] = {"settler": "gamma", "relation": "for",
                    "actor": ["grader-a", "grader-a"],
                    "executor": ["grader-a", "grader-a"],
                    "citations": ["gamma"],
                    "one_claim": False,
                    "reason_digest": digest}
    f["state"]["events"].append(
        ["moot", "alpha", "gamma", "for", "grader-a",
         "grader-a", digest])
    check("pinC23: replay refuses a moot-for by a grader "
          "whose decision was replaced by a hold",
          _rollback_refused(_rehash(f)))
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    n2.moot("alpha", settler="gamma", relation="for",
            actor="grader-a", reason="the grader settles it")
    back2 = Nursery()
    back2.rollback(n2.snapshot())
    check("pinC23: a moot-for by a grader whose decision "
          "still governs rolls back exact",
          back2.candidacies("alpha")
          == n2.candidacies("alpha"))
    n3 = _judged()
    n3.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    n3.verdict("alpha", value="hold", actor="grader-a",
               reason="wait instead")
    n3.verdict("alpha", value="refuse", actor="grader-b",
               reason="against", ground="merits")
    n3.moot("alpha", settler="gamma", relation="for",
            actor="grader-b",
            reason="the current grader settles it")
    back3 = Nursery()
    back3.rollback(n3.snapshot())
    check("pinC23: the current decision grader moots for "
          "while a replaced vote stands beside it",
          back3.candidacies("alpha")
          == n3.candidacies("alpha"))


def pin_c24_replay_promote_recomputes_staleness():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="gamma carries it",
              relied_upon=[("assoc", "gamma")])
    n.promote("alpha", actor=KEEPER)
    back = Nursery()
    back.rollback(n.snapshot())
    check("pinC24: an execution on a verdict whose "
          "relied-upon claim stands rolls back",
          back.status("alpha") == "working")
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="gamma carries it",
               relied_upon=[("assoc", "gamma")])
    n2.request_retirement("gamma", source_id="src-a",
                          reason="gamma is withdrawn")
    n2.retire("gamma", source_id=KEEPER,
              reason="gamma is withdrawn")
    check("pinC24: replay refuses a promote executed on "
          "a verdict whose relied-upon claim retired",
          _rollback_refused(_forge_execution(
              n2.snapshot())))
    n3 = _judged()
    n3.verdict("alpha", value="promote", actor="grader-a",
               reason="gamma carries it",
               relied_upon=[("assoc", "gamma")])
    n3.contradict("gamma", "c1", "gamma is contested",
                  source_id="src-a")
    check("pinC24: replay refuses a promote executed on "
          "a verdict whose relied-upon claim is disputed",
          _rollback_refused(_forge_execution(
              n3.snapshot())))


# --- Slice C fix round 3 pin (Grok's one remaining break,
# Dec 26, 2026; reproduced by the keeper before the fix:
# replay_verdict_stale bound the FIRST state record matching
# (candidacy, value, digest, grader), so a grader who signed
# the same verdict on the same reason twice -- the claim
# rejected, then promoted again on a fresh record -- had every
# occurrence judged on the earliest one's relied-upon
# material. The stale check must bind the verdict's own
# occurrence, the record the verdict was made on.)

def pin_c25_stale_check_binds_the_verdict_occurrence():
    # Occurrence 1 relies on nothing; occurrence 2, the same
    # grader, value and reason, relies on gamma. Gamma
    # retires: the governing (latest) verdict is stale, live
    # governing() seats nothing and promote() refuses.
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="the packet carries it", relied_upon=[])
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="the packet carries it",
              relied_upon=[("assoc", "gamma")])
    n.request_retirement("gamma", source_id="src-a",
                         reason="gamma is withdrawn")
    n.retire("gamma", source_id=KEEPER,
             reason="gamma is withdrawn")
    check("pinC25: live governing answers to the later "
          "occurrence: the re-promote is stale once its "
          "relied-upon claim retires",
          n.governing("alpha")["promote"] is None)
    check("pinC25: live promote() refuses execution on the "
          "stale re-promote",
          n.promote("alpha", actor=KEEPER)["eligible"]
          is False)
    check("pinC25: replay refuses a promote executed on "
          "the re-promoted verdict whose own record is "
          "stale", _rollback_refused(_forge_execution(
              n.snapshot())))
    # The mirror: occurrence 1 relies on gamma, occurrence 2
    # on nothing. Gamma retires; the governing verdict is
    # occurrence 2, not stale, and its honest execution must
    # roll back exact -- the earlier record stales nothing.
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="the packet carries it",
               relied_upon=[("assoc", "gamma")])
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="the packet carries it", relied_upon=[])
    n2.request_retirement("gamma", source_id="src-a",
                          reason="gamma is withdrawn")
    n2.retire("gamma", source_id=KEEPER,
              reason="gamma is withdrawn")
    check("pinC25: live promote() executes on the later "
          "occurrence, which relies on nothing that fell",
          n2.promote("alpha", actor=KEEPER)["eligible"]
          is True)
    back2 = Nursery()
    back2.rollback(n2.snapshot())
    check("pinC25: the honest re-promote rolls back exact: "
          "replay binds occurrence 2, not occurrence 1",
          back2.status("alpha") == "working"
          and back2.candidacies("alpha")
          == n2.candidacies("alpha"))


def pin_c10_migration_refuses_verdicts():
    from nursery import migrate_legacy_snapshot
    n = _judged()
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="wait")
    snap = _legacy_v9(n)
    snap["state"]["verdicts"] = {"alpha": []}
    refused = False
    try:
        migrate_legacy_snapshot(snap)
    except ValueError:
        refused = True
    check("pinC10: migration refuses a legacy snapshot "
          "carrying verdicts", refused)


if __name__ == "__main__":
    # Slice A and B pins hold (Dec 26, 2026), and baseline pin 1
    # with them. Baseline pins 2-3 still fail, as designed,
    # until slices D and F land.
    pin_a1_snapshot_v10_mark_zero()
    pin_a2_observe_carries_pair()
    pin_a3_decay_carries_pair()
    pin_a4_promote_five_fields()
    pin_a5_delay_rulings()
    pin_a6_migration_through_fresh_nursery()
    pin_a7_rollback_across_mark_refused()
    pin_a8_marked_snapshot_needs_fresh_nursery()
    pin_a9_canonical_hash_ignores_mark()
    pin_a10_malformed_events_refuse_cleanly()
    pin_a11_packet_hash_fences()
    pin_a12_legacy_mark_not_laundered()
    pin_b1_stage_discipline()
    pin_b2_candidacy_and_merge()
    pin_b3_live_definition()
    pin_b4_direct_road_closed()
    pin_b5_duplicate_merges()
    pin_b6_presentations_metered()
    pin_b7_migration_wakes_stage_1()
    pin_b8_forged_candidacy_refused()
    pin_b9_present_validation()
    pin_b10_round_trip()
    pin_b11_replay_present_rules()
    pin_b12_packet_validation_atomic()
    pin_b13_no_pre_mark_present()
    pin_b14_duplicate_whole_identity()
    pin_b15_no_exit_around_a_live_candidacy()
    pin_b16_migration_refuses_joint3_keys()
    pin_b17_present_input_types()
    pin_b18_birth_identity_overlap()
    pin_b19_replay_exits_closed()
    pin_b20_packet_canonicality()
    pin_c1_verdict_records_and_conflict_line()
    pin_c2_verdict_guards()
    pin_c3_replacement_and_holds_yield()
    pin_c4_execution_on_a_verdict()
    pin_c5_conflicting_verdicts()
    pin_c6_duplicate_fate_at_promotion()
    pin_c7_moot_for()
    pin_c8_moot_against()
    pin_c9_verdicts_and_moots_replay()
    pin_c10_migration_refuses_verdicts()
    pin_c11_replay_verdict_enforces_the_line()
    pin_c12_replay_moot_enforces_the_line()
    pin_c13_conflict_decider_executes()
    pin_c14_every_signer_is_tracked()
    pin_c15_conflicts_judged_as_of_signing()
    pin_c16_replay_promote_standing_and_fate()
    pin_c17_unpresented_twin_fate()
    pin_c18_relied_upon_must_still_stand()
    pin_c19_relied_upon_validation()
    pin_c20_twin_candidacy_freezes_no_working_claim()
    pin_c21_replay_moot_against_matches_live()
    pin_c22_replay_verdict_keeper_conflict()
    pin_c23_replay_moot_for_current_graders()
    pin_c24_replay_promote_recomputes_staleness()
    pin_c25_stale_check_binds_the_verdict_occurrence()
    pin_1_stage_and_present_exist()
    pin_2_refuse_exists()
    pin_3_replay_promote_carries_actor()
    print(f"JOINT3 PINS: {PASS} held")
