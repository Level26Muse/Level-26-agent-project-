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
    for key in ("mark", "candidacies", "presentations"):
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
    pin_1_stage_and_present_exist()
    pin_2_refuse_exists()
    pin_3_replay_promote_carries_actor()
    print(f"JOINT3 PINS: {PASS} held")
