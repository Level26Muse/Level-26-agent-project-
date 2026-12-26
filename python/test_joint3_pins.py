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
    pin_1_stage_and_present_exist()
    pin_2_refuse_exists()
    pin_3_replay_promote_carries_actor()
    print(f"JOINT3 PINS: {PASS} held")
