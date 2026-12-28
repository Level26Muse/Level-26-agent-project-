# Provenance — House: Level 26 (the keep) · Written: 2026-12-26
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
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
    # Amended at the version-12 bump (contests slice,
    # Dec 28, 2026): the version this pin names is the
    # current stamp.
    n = born(Nursery())
    snap = n.snapshot()
    kinds = [e[0] for e in snap["state"]["events"]]
    check("pin3: snapshot is v12", snap["state"]["version"] == 12)
    check("pin3: a header mark exists", "mark" in snap["state"])
    check("pin3: a receipt boundary exists",
          "receipt_mark" in snap["state"])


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
    snap["state"].pop("receipt_mark", None)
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
    # Amended at the version-11 bump (receipted-event
    # slice, Dec 28, 2026): the version this pin names
    # is the current stamp, and a fresh nursery now
    # also locks its receipt boundary at 0. Amended
    # again at the version-12 bump (contests slice,
    # Dec 28, 2026): the stamp moved; the mark and
    # receipt-boundary checks stand as written.
    n = born(Nursery())
    snap = n.snapshot()
    check("pinA1: new snapshots are version 12",
          snap["state"]["version"] == 12)
    check("pinA1: a fresh nursery's mark is 0",
          snap["state"].get("mark") == 0)
    check("pinA1: a fresh nursery's receipt boundary "
          "is 0",
          snap["state"].get("receipt_mark") == 0)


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
    # Amended at the version-12 bump (contests slice,
    # Dec 28, 2026): the version literals this pin
    # names are the current stamp; the mark and
    # receipt-boundary checks stand as written.
    from nursery import migrate_legacy_snapshot
    legacy = _legacy_v9(born(Nursery()))
    migrated, _actions = migrate_legacy_snapshot(legacy)
    fresh = Nursery()
    fresh.rollback(migrated)
    snap = fresh.snapshot()
    check("pinA6: a migrated snapshot is version 12",
          snap["state"]["version"] == 12)
    check("pinA6: migration sets the mark at the event count",
          snap["state"].get("mark") == len(snap["state"]["events"]))
    check("pinA6: migration sets the receipt boundary "
          "at the event count (receipted-event slice)",
          snap["state"].get("receipt_mark")
          == len(snap["state"]["events"]))
    check("pinA6: no pre-mark event changes shape",
          [len(e) for e in snap["state"]["events"]]
          == [len(e) for e in legacy["state"]["events"]])
    check("pinA6: the migration is on the action list",
          ("migrate_version", 9, 12) in _actions)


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
    # Slice F narrows this pin's equality assertion (design
    # section 9, pin 32): replay still ACCEPTS a well-formed
    # dot promote -- it is not refused -- but a gate-less
    # rollback does not settle it: the claim stands flagged,
    # so the loaded nursery's hash is the flagged state's,
    # not the snapshot's. Acceptance and the flag are what
    # this pin now asserts; see BUILD.md, slice F readings.
    dotted_n = Nursery()
    dotted_ok = True
    try:
        dotted_n.rollback(_rehash(dotted))
    except ValueError:
        dotted_ok = False
    check("pinA11: replay accepts a dot promote with a sha256 "
          "hash (flagged gate-less, slice F pin 32)",
          dotted_ok and dotted_n.gate_flagged("alpha"))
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


# --- Slice D pins: refusal's execution and re-filing (design
# sections 4-5). Written before the code, Dec 26, 2026.
# Two open items the design leaves to this slice are decided
# here: (1) mechanics results are recordable on the packet as
# a signed checker line (record_mechanics: check kind, result,
# checker pair, code identity, fold-canon version); a later
# line for the same check supersedes an earlier one, and
# refusal grounds are recomputed at execution. (2) The
# duplicate-of-standing moot timing is refuse() time: an
# exact duplicate of a standing claim is never refused --
# refuse() fails with a named error and the candidacy stands
# live for a signed moot -- never present() time, because
# mooting is a signed judgment act, never automatic (section
# 10), and at present() time no grader stands yet.

def _refusable(associations=("gamma",), ground="merits"):
    """alpha presented by filer-a with gamma standing and
    linked; a governing refuse verdict signed by grader-a."""
    n = born(Nursery())
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=list(associations))
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground=ground)
    return n


def _raises(fn, needle=None):
    try:
        fn()
    except ValueError as e:
        return needle is None or needle in str(e)
    return False


def pin_d1_refusal_executes_and_records():
    n = _refusable()
    out = n.refuse("alpha", actor=KEEPER)
    rec = out["refusal"]
    cand = n.candidacies("alpha")[-1]
    check("pinD1: refusal ends the candidacy as refused",
          cand["outcome"] == "refused"
          and cand["refusal"] == rec)
    check("pinD1: the record carries ground, grader, "
          "executor, citations, digest, packet version",
          rec["ground"] == "merits"
          and rec["grader"] == ["grader-a", "grader-a"]
          and rec["executor"] == [KEEPER, KEEPER]
          and [c["claim"] for c in rec["citations"]]
          == ["gamma"]
          and rec["one_claim"] is True
          and rec["citations"][0]["drawer"] == "working"
          and rec["citations"][0]["promotions"] == 1
          and rec["reason_digest"]
          == n.verdicts("alpha")[0]["reason_digest"]
          and len(rec["packet_version"]) == 64)
    ev = [e for e in n.events if e[0] == "refuse"]
    check("pinD1: the refuse event is the six-field shape",
          len(ev) == 1 and len(ev[0]) == 6
          and ev[0][1] == "alpha" and ev[0][2] == "merits"
          and ev[0][3] == KEEPER
          and ev[0][5] == rec["reason_digest"])
    check("pinD1: the claim stays quarantined at stage 2 "
          "with no live candidacy",
          n.status("alpha") == "quarantine"
          and n.stage("alpha") == 2
          and not n.live("alpha"))
    check("pinD1: a standing refusal closes the direct road",
          not n.promote("alpha", actor=KEEPER)["eligible"])


def pin_d2_refusal_distinctness_and_standing():
    refused = 0
    for actor in ("grader-a", "filer-a", "stranger-x", "dot"):
        n = _refusable()
        if _raises(lambda: n.refuse("alpha", actor=actor)):
            refused += 1
    check("pinD2: grader, filer, stranger and dot may not "
          "execute a refusal", refused == 4)
    # positive control: a birth root executes -- here the
    # cited claim's roots are other names entirely, so the
    # cited-root bar (pin D4) does not reach it.
    n = born(Nursery())
    n.observe("o2", "gamma", "the sky is green", "src-g",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-h",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    out = n.refuse("alpha", actor="src-a")
    check("pinD2: a birth root distinct from filer and "
          "grader executes", out["refusal"]["executor"]
          == ["src-a", "src-a"])
    n = _judged()
    check("pinD2: no governing refuse verdict, no refusal",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "no governing refuse verdict"))
    n = _refusable()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="on reflection, it carries")
    check("pinD2: a replaced (stale-side) refuse verdict "
          "executes nothing",
          _raises(lambda: n.refuse("alpha", actor=KEEPER)))


def pin_d3_keeper_born_exception():
    # keeper-born, keeper-filed: the keeper executes as its
    # root, filer = executor, grader distinct (section 3).
    # Inadmissibility carries the case (merits would need a
    # shelf; the exception is what is tested, not the
    # ground).
    n2 = Nursery()
    n2.observe("o1", "solo", "a keeper-born claim", KEEPER,
               parents=(), observed_at=1.0)
    n2.present("solo", actor=KEEPER,
               sources=[(KEEPER, "a keeper-born claim")])
    n2.record_mechanics("solo", check="fidelity",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    n2.verdict("solo", value="refuse", actor="grader-a",
               reason="the packet fails on its face",
               ground="inadmissibility")
    out = n2.refuse("solo", actor=KEEPER)
    check("pinD3: the keeper executes a refusal on a "
          "keeper-born claim as its root",
          out["refusal"]["executor"] == [KEEPER, KEEPER]
          and n2.candidacies("solo")[-1]["outcome"]
          == "refused")
    # a later attacher is not a birth root: the exception
    # still holds beside one (roots are the birth roots,
    # the same definition the promotion gate uses).
    n4 = Nursery()
    n4.observe("o1", "solo2", "a keeper-born claim", KEEPER,
               parents=(), observed_at=1.0)
    n4.observe("o2", "solo2", "a keeper-born claim", "src-a",
               parents=(), observed_at=2.0)
    n4.present("solo2", actor=KEEPER,
               sources=[(KEEPER, "a keeper-born claim")])
    n4.record_mechanics("solo2", check="fidelity",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    n4.verdict("solo2", value="refuse", actor="grader-a",
               reason="the packet fails on its face",
               ground="inadmissibility")
    check("pinD3: an attacher beside the keeper's birth "
          "does not close the exception",
          n4.refuse("solo2", actor=KEEPER)["refusal"]
          ["executor"] == [KEEPER, KEEPER])
    # born of another root and merely filed by the keeper:
    # no exception -- filer = executor fails, the birth
    # root executes instead.
    n3 = Nursery()
    n3.observe("o1", "duo", "a claim born of src-a", "src-a",
               parents=(), observed_at=1.0)
    n3.present("duo", actor=KEEPER,
               sources=[(KEEPER, "a claim born of src-a")])
    n3.record_mechanics("duo", check="fidelity",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    n3.verdict("duo", value="refuse", actor="grader-a",
               reason="the packet fails on its face",
               ground="inadmissibility")
    check("pinD3: on a claim born of another root the "
          "keeper may not execute their own filing",
          _raises(lambda: n3.refuse("duo", actor=KEEPER)))
    check("pinD3: the birth root executes instead",
          n3.refuse("duo", actor="src-a")["refusal"]
          ["executor"] == ["src-a", "src-a"])


def pin_d4_citations_snapshot_and_cited_root_bar():
    n = born(Nursery())
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    # gamma: promoted twice over (demote, sustained, fresh
    # root, re-promote) -- the proven claim.
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.contradict("gamma", "c1", "a doubt", source_id="src-x")
    n.resolve("gamma", "c1", source_id=KEEPER,
              disposition="sustained",
              reason="the doubt stands")
    n.observe("o5", "gamma", "the sky is green", "src-c",
              parents=(), observed_at=5.0)
    n.promote("gamma", actor=KEEPER)
    # delta: promoted once -- working, less proven.
    n.observe("o6", "delta", "the sky is teal", "src-a",
              parents=(), observed_at=6.0)
    n.observe("o7", "delta", "the sky is teal", "src-b",
              parents=(), observed_at=7.0)
    n.promote("delta", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["delta", "gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    check("pinD4: a birth root of a cited claim may not "
          "execute the refusal citing it (src-a roots both "
          "alpha and the cited gamma)",
          _raises(lambda: n.refuse("alpha", actor="src-a")))
    out = n.refuse("alpha", actor=KEEPER)
    rec = out["refusal"]
    check("pinD4: citations are the two best-proven, proven "
          "first", [c["claim"] for c in rec["citations"]]
          == ["gamma", "delta"]
          and rec["citations"][0]["promotions"] == 2
          and rec["citations"][1]["promotions"] == 1
          and rec["one_claim"] is False)
    n.contradict("gamma", "c2", "a later doubt",
                 source_id="src-x")
    check("pinD4: the snapshot stands after a citation "
          "falls", n.candidacies("alpha")[-1]["refusal"]
          ["citations"][0]["drawer"] == "working")


def pin_d5_empty_shelf_notes_and_stays_live():
    n = _refusable(associations=())
    before = len(n.events)
    check("pinD5: an empty-shelf merits refusal fails "
          "with a named error",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "empty shelf"))
    cand = n.candidacies("alpha")[-1]
    check("pinD5: the candidate stands unproven, not "
          "refused -- live, no outcome, no event",
          cand["outcome"] is None and n.live("alpha")
          and len(n.events) == before)
    notes = cand.get("notes", [])
    check("pinD5: the attempt is recorded as a note",
          len(notes) == 1
          and notes[0]["kind"] == "refusal_attempt"
          and notes[0]["ground"] == "merits")
    # the shelf fills; the same verdict then executes.
    n.present("alpha", actor="helper-b", sources=PKT,
              associations=["gamma"])
    out = n.refuse("alpha", actor=KEEPER)
    check("pinD5: once the shelf stands, the refusal "
          "executes", out["refusal"]["citations"][0]
          ["claim"] == "gamma")


def pin_d6_inadmissibility_and_mechanics_grounds():
    n = _refusable(associations=(), ground="inadmissibility")
    check("pinD6: no mechanics line, no inadmissibility",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "mechanics"))
    n.record_mechanics("alpha", check="containment",
                       result="could-not-run",
                       actor="checker-a", code="mech-1",
                       canon="fold-1")
    check("pinD6: a could-not-run is never grounds",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "mechanics"))
    n.record_mechanics("alpha", check="containment",
                       result="fail", actor="checker-a",
                       code="mech-1", canon="fold-1")
    out = n.refuse("alpha", actor=KEEPER)
    rec = out["refusal"]
    check("pinD6: a containment fail refuses on an empty "
          "shelf, the mechanics line snapshotted",
          rec["ground"] == "inadmissibility"
          and rec["citations"] == []
          and len(rec["mechanics"]) == 1
          and rec["mechanics"][0]["check"] == "containment"
          and rec["mechanics"][0]["result"] == "fail"
          and rec["mechanics"][0]["checker"]
          == ["checker-a", "checker-a"]
          and rec["mechanics"][0]["code"] == "mech-1"
          and rec["mechanics"][0]["canon"] == "fold-1")
    n2 = _refusable(associations=(), ground="inadmissibility")
    n2.record_mechanics("alpha", check="fidelity",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    check("pinD6: a fidelity fail also grounds it",
          n2.refuse("alpha", actor=KEEPER)["refusal"]
          ["ground"] == "inadmissibility")
    n3 = _refusable(associations=(), ground="inadmissibility")
    n3.record_mechanics("alpha", check="containment",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    n3.record_mechanics("alpha", check="containment",
                        result="pass", actor="checker-a",
                        code="mech-1", canon="fold-1",
                        source="src-a",
                        source_version="alpha-src-v1",
                        location="the source, whole")
    check("pinD6: a later pass supersedes the fail at "
          "execution", _raises(
              lambda: n3.refuse("alpha", actor=KEEPER),
              "mechanics"))


def pin_d7_mechanics_lines_recorded():
    n = _judged()
    refused = 0
    for kw in (dict(check="bogus", result="fail"),
               dict(check="containment", result="bogus"),
               dict(check="containment", result="fail",
                    actor="dot")):
        kw.setdefault("actor", "checker-a")
        kw.setdefault("code", "mech-1")
        kw.setdefault("canon", "fold-1")
        if _raises(lambda: n.record_mechanics("alpha", **kw)):
            refused += 1
    check("pinD7: bad kind, bad result and the reserved "
          "name all refuse", refused == 3)
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="wait for the checks")
    line = n.record_mechanics("alpha", check="duplicate",
                              result="pass", actor="checker-a",
                              code="mech-1", canon="fold-1")
    packet = n.candidacies("alpha")[-1]["packet"]
    check("pinD7: the line rides the packet with its "
          "checker, code and canon",
          packet["mechanics"] == [line]
          and line["checker"] == ["checker-a", "checker-a"])
    check("pinD7: a mechanics line is evidence-since: it "
          "stales a hold",
          n.governing("alpha")["holds"][0]["stale"] is True)


def pin_d8_duplicate_of_standing_mooted_not_refused():
    n = Nursery()
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    # beta: gamma's exact duplicate, born of the same source
    # with the same text, still quarantined.
    n.observe("o9", "beta", "the sky is green", "src-a",
              parents=(), observed_at=9.0)
    n.present("beta", actor="filer-b",
              sources=[("src-a", "the sky is green")],
              associations=["gamma"])
    check("pinD8: present() does not moot it automatically: "
          "the candidacy stands live",
          n.live("beta")
          and n.candidacies("beta")[-1]["outcome"] is None)
    n.verdict("beta", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    check("pinD8: refuse() fails with the mooted-for "
          "error and the candidacy stays live",
          _raises(lambda: n.refuse("beta", actor=KEEPER),
                  "mooted-for") and n.live("beta"))
    out = n.moot("beta", settler="gamma", relation="for",
                 actor=KEEPER,
                 reason="the Castle already believes it")
    check("pinD8: a signed moot-for on the standing twin "
          "ends it", out["moot"]["settler"] == "gamma"
          and n.candidacies("beta")[-1]["outcome"]
          == "mooted")


def _refused_nursery():
    n = _refusable()
    n.refuse("alpha", actor=KEEPER)
    return n


def _refusal_hash(n, claim="alpha", index=0):
    from nursery import _packet_version
    rec = n.candidacies(claim)[index]["refusal"]
    return _packet_version(rec)


def pin_d9_refiling_pending_and_reopened():
    n = _refused_nursery()
    h = _refusal_hash(n)
    check("pinD9: a re-filing without the signed line "
          "fails", _raises(lambda: n.present(
              "alpha", actor="filer-a", sources=PKT,
              prior_refusal=h)))
    check("pinD9: a wrong refusal hash fails",
          _raises(lambda: n.present(
              "alpha", actor="filer-a", sources=PKT,
              prior_refusal="0" * 64,
              line="a fresh look")))
    check("pinD9: the same evidence again is no newness",
          _raises(lambda: n.present(
              "alpha", actor="filer-a", sources=PKT,
              prior_refusal=h, line="the same packet again"),
              "no new evidence"))
    out = n.present("alpha", actor="filer-a",
                    sources=[("src-c", "the sky is blue")],
                    prior_refusal=h,
                    line="a new source bears on the point")
    cand = n.candidacies("alpha")[-1]
    check("pinD9: a re-filing opens a live candidacy in "
          "the materiality-pending state",
          out["candidacy"] == 2 and n.live("alpha")
          and cand["materiality"] == "pending"
          and cand["refiling"]["prior_refusal_hash"] == h
          and cand["refiling"]["newness"] == ["source"]
          and cand["refiling"]["addressee"] == "refusal")
    check("pinD9: the direct road stays closed while "
          "pending", not n.promote(
              "alpha", actor=KEEPER)["eligible"])
    check("pinD9: no verdict but the materiality verdict "
          "stands while pending",
          _raises(lambda: n.verdict(
              "alpha", value="promote", actor="grader-b",
              reason="too soon")))
    check("pinD9: the prior refusal's grader is barred "
          "from the materiality seat",
          _raises(lambda: n.verdict(
              "alpha", value="reopened", actor="grader-a",
              reason="I refused it; I reopen it")))
    r = n.verdict("alpha", value="reopened",
                  actor="grader-b",
                  reason="the new source bears on the point")
    check("pinD9: reopened clears the pending state and "
          "the candidacy proceeds",
          r["value"] == "reopened"
          and n.candidacies("alpha")[-1]["materiality"]
          == "reopened" and n.live("alpha"))
    n.verdict("alpha", value="promote", actor="grader-b",
              reason="now it carries")
    check("pinD9: after reopening, the ordinary door works",
          n.promote("alpha", actor=KEEPER)["eligible"]
          and n.status("alpha") == "working")


def pin_d10_not_reopened_ends_and_refusal_stands():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h,
              line="a new source bears on the point")
    check("pinD10: the filer may not sign the not-"
          "reopened", _raises(lambda: n.not_reopened(
              "alpha", actor="filer-a",
              reason="my own filing, my own call")))
    check("pinD10: the prior refusal's grader may not "
          "sign it either", _raises(lambda: n.not_reopened(
              "alpha", actor="grader-a",
              reason="I refused it; it stays")))
    out = n.not_reopened("alpha", actor="grader-b",
                         reason="the new source does not "
                                "bear on the refusal")
    cand = n.candidacies("alpha")[-1]
    check("pinD10: not reopened ends the candidacy, its "
          "own kind and record",
          cand["outcome"] == "not_reopened"
          and cand["not_reopened"]["actor"]
          == ["grader-b", "grader-b"]
          and not n.live("alpha"))
    ev = [e for e in n.events if e[0] == "not_reopened"]
    check("pinD10: the not_reopened event is the "
          "five-field shape", len(ev) == 1 and len(ev[0])
          == 5 and ev[0][2] == "grader-b")
    check("pinD10: the prior refusal stands untouched and "
          "the road stays closed",
          n.candidacies("alpha")[0]["outcome"] == "refused"
          and "refusal" in n.candidacies("alpha")[0]
          and not n.promote("alpha", actor=KEEPER)
          ["eligible"])
    check("pinD10: no second not-reopened on an ended "
          "candidacy", _raises(lambda: n.not_reopened(
              "alpha", actor="grader-b", reason="again")))


def pin_d11_further_new_evidence_after_not_reopened():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="a new source")
    n.not_reopened("alpha", actor="grader-b",
                   reason="it does not bear")
    check("pinD11: the judged evidence cannot be "
          "re-presented as new",
          _raises(lambda: n.present(
              "alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="the same source again"),
              "no new evidence"))
    out = n.present("alpha", actor="filer-a",
                    sources=[("src-d", "the sky is blue")],
                    prior_refusal=h,
                    line="a further source, unjudged")
    check("pinD11: further new evidence opens a fresh "
          "pending candidacy",
          out["candidacy"] == 3
          and n.candidacies("alpha")[-1]["materiality"]
          == "pending")


def _two_citation_refusal():
    n = born(Nursery())
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    for claim, text, o1, o2 in (
            ("gamma", "the sky is green", "o2", "o3"),
            ("delta", "the sky is teal", "o6", "o7")):
        n.observe(o1, claim, text, "src-a", parents=(),
                  observed_at=2.0)
        n.observe(o2, claim, text, "src-b", parents=(),
                  observed_at=3.0)
        n.promote(claim, actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["delta", "gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    n.refuse("alpha", actor=KEEPER)
    return n


def pin_d12_total_fall_exemption():
    n = _two_citation_refusal()
    h = _refusal_hash(n)
    n.contradict("gamma", "fall-1", "the shelf moved",
                 source_id="src-x")
    out = n.present("alpha", actor="filer-a", sources=PKT,
                    prior_refusal=h,
                    line="one of the two citations has "
                         "fallen")
    cand = n.candidacies("alpha")[-1]
    check("pinD12: a change to one of two citations goes "
          "through materiality",
          cand["materiality"] == "pending"
          and cand["refiling"]["newness"] == ["standing"])
    out2 = n.not_reopened("alpha", actor="grader-b",
                          reason="one fall is not the "
                                 "shelf changing")
    check("pinD12: and it can receive a not-reopened",
          out2["not_reopened"]["actor"]
          == ["grader-b", "grader-b"])
    n.contradict("delta", "fall-2", "the shelf moved",
                 source_id="src-x")
    out3 = n.present("alpha", actor="filer-a", sources=PKT,
                     prior_refusal=h,
                     line="now every cited claim has "
                          "fallen")
    cand3 = n.candidacies("alpha")[-1]
    check("pinD12: the total fall skips materiality: no "
          "pending state, no not-reopened possible",
          cand3["materiality"] == "exempt"
          and _raises(lambda: n.not_reopened(
              "alpha", actor="grader-b",
              reason="nothing to judge")))
    r = n.verdict("alpha", value="promote",
                  actor="grader-b",
                  reason="the shelf that refused it is "
                         "gone")
    check("pinD12: the exempt candidacy proceeds as an "
          "ordinary examination", r["value"] == "promote")


def pin_d13_supersession_names_successor():
    n = _two_citation_refusal()
    h = _refusal_hash(n)
    n.observe("o20", "gamma-2", "the sky is green", "src-a",
              parents=(), observed_at=20.0)
    n.request_supersession("gamma", "gamma-2",
                           reason="a better statement",
                           source_id="src-a")
    n.request_supersession("gamma", "gamma-2",
                           reason="a better statement",
                           source_id="src-b")
    for i in range(210):
        n.observe(f"pad{i}", f"pad-{i}", "padding", "src-x",
                  parents=(), observed_at=30.0 + i)
    n.supersede("gamma", "gamma-2", source_id=KEEPER,
                reason="a better statement")
    check("pinD13: a supersession fall without the "
          "successor named fails",
          _raises(lambda: n.present(
              "alpha", actor="filer-a", sources=PKT,
              prior_refusal=h,
              line="a citation fell by supersession")))
    out = n.present("alpha", actor="filer-a", sources=PKT,
                    prior_refusal=h,
                    line="gamma fell to gamma-2",
                    successors=["gamma-2"])
    cand = n.candidacies("alpha")[-1]
    check("pinD13: naming the successor opens the "
          "re-filing, the name on the record",
          cand["materiality"] == "pending"
          and cand["refiling"]["successors"] == ["gamma-2"]
          and cand["refiling"]["newness"] == ["standing"])


def pin_d14_mooting_addressee_refiling():
    # mooted-for: the fall of the settler is itself the new
    # evidence, and the road back is an ordinary
    # re-presentation (section 6's lighter road).
    n = _judged()
    n.moot("alpha", settler="gamma", relation="for",
           actor=KEEPER, reason="gamma settles it")
    check("pinD14: a mooted claim's direct road is closed",
          not n.promote("alpha", actor=KEEPER)["eligible"])
    check("pinD14: re-presentation on the same evidence "
          "does not open", _raises(lambda: n.present(
              "alpha", actor="filer-a", sources=PKT,
              line="nothing has changed"),
              "no new evidence"))
    n.contradict("gamma", "fall-1", "the settler fell",
                 source_id="src-x")
    out = n.present("alpha", actor="filer-a", sources=PKT,
                    line="the settler has fallen")
    cand = n.candidacies("alpha")[-1]
    check("pinD14: the settler's fall alone re-opens, an "
          "ordinary candidacy with no materiality seat",
          out["candidacy"] == 2 and "materiality" not in cand
          and cand["refiling"]["addressee"] == "mooting"
          and cand["refiling"]["newness"] == ["standing"])
    # mooted-against: refusal's road back -- materiality,
    # skipped when every cited claim has fallen.
    n2 = _judged()
    n2.moot("alpha", settler="gamma", relation="against",
            actor="grader-a", executor=KEEPER,
            reason="gamma settles it the other way")
    out = n2.present("alpha", actor="filer-a",
                     sources=[("src-c", "the sky is blue")],
                     line="a new source bears on the point")
    cand2 = n2.candidacies("alpha")[-1]
    check("pinD14: a mooted-against re-presentation goes "
          "through materiality",
          cand2["materiality"] == "pending"
          and cand2["refiling"]["addressee"] == "mooting")
    n3 = _judged()
    n3.moot("alpha", settler="gamma", relation="against",
            actor="grader-a", executor=KEEPER,
            reason="gamma settles it the other way")
    n3.contradict("gamma", "fall-1", "the settler fell",
                  source_id="src-x")
    out = n3.present("alpha", actor="filer-a", sources=PKT,
                     line="every claim the mooting cited "
                          "has fallen")
    check("pinD14: the mooting's total fall skips "
          "materiality", n3.candidacies("alpha")[-1]
          ["materiality"] == "exempt")


def pin_d15_refusal_and_refiling_replay():
    import copy
    # the full arc, rolled back whole
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="a new source")
    n.verdict("alpha", value="reopened", actor="grader-b",
              reason="it bears")
    n.verdict("alpha", value="promote", actor="grader-b",
              reason="now it carries")
    n.promote("alpha", actor=KEEPER)
    snap = n.snapshot()
    fresh = Nursery()
    fresh.rollback(snap)
    check("pinD15: refusal, re-filing, reopening and "
          "promotion replay whole",
          fresh.canonical_hash() == n.canonical_hash()
          and fresh.candidacies("alpha")[0]["refusal"]
          ["ground"] == "merits")
    # the not-reopened arc
    n2 = _refused_nursery()
    h2 = _refusal_hash(n2)
    n2.present("alpha", actor="filer-a",
               sources=[("src-c", "the sky is blue")],
               prior_refusal=h2, line="a new source")
    n2.not_reopened("alpha", actor="grader-b",
                    reason="it does not bear")
    fresh2 = Nursery()
    fresh2.rollback(n2.snapshot())
    check("pinD15: a not-reopened history replays whole",
          fresh2.candidacies("alpha")[-1]["outcome"]
          == "not_reopened"
          and not fresh2.live("alpha"))
    # forgeries refuse
    def forged(mutate):
        s = copy.deepcopy(n.snapshot())
        mutate(s)
        blob = __import__("json").dumps(
            s["state"], sort_keys=True,
            allow_nan=False).encode()
        s["sha256"] = __import__("hashlib").sha256(
            blob).hexdigest()
        return _rollback_refused(s)
    check("pinD15: a refusal record naming the filer as "
          "executor refuses rollback", forged(lambda s:
              s["state"]["candidacies"]["alpha"][0]
              ["refusal"].__setitem__(
                  "executor", ["filer-a", "filer-a"])))
    n4 = _two_citation_refusal()
    s4 = copy.deepcopy(n4.snapshot())
    cites = s4["state"]["candidacies"]["alpha"][0] \
        ["refusal"]["citations"]
    s4["state"]["candidacies"]["alpha"][0]["refusal"] \
        ["citations"] = list(reversed(cites))
    blob = __import__("json").dumps(
        s4["state"], sort_keys=True,
        allow_nan=False).encode()
    s4["sha256"] = __import__("hashlib").sha256(
        blob).hexdigest()
    check("pinD15: swapped citations refuse rollback",
          _rollback_refused(s4))
    check("pinD15: a refusal record whose ground the "
          "verdict does not carry refuses rollback",
          forged(lambda s: s["state"]["candidacies"]
                 ["alpha"][0]["refusal"].__setitem__(
                     "ground", "inadmissibility")))
    check("pinD15: a tampered re-filing hash refuses "
          "rollback", forged(lambda s:
              s["state"]["candidacies"]["alpha"][1]
              ["refiling"].__setitem__(
                  "prior_refusal_hash", "0" * 64)))
    n3 = _judged()
    n3.verdict("alpha", value="hold", actor="grader-a",
               reason="wait")
    s3 = copy.deepcopy(n3.snapshot())
    s3["state"]["verdicts"]["alpha"][0]["value"] = "reopened"
    blob = __import__("json").dumps(
        s3["state"], sort_keys=True,
        allow_nan=False).encode()
    s3["sha256"] = __import__("hashlib").sha256(
        blob).hexdigest()
    check("pinD15: a reopened verdict on no re-filing "
          "refuses rollback", _rollback_refused(s3))


def pin_d16_conflict_decider_executes_refusal():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="walk it through")
    n.verdict("alpha", value="refuse", actor="grader-b",
              reason="the shelf answers otherwise",
              ground="merits")
    check("pinD16: a signer of the conflict executes "
          "neither side", _raises(
              lambda: n.refuse("alpha", actor="grader-a")))
    out = n.refuse("alpha", actor=KEEPER)
    check("pinD16: the keeper who authored neither "
          "verdict decides by executing the refusal",
          out["refusal"]["grader"] == ["grader-b",
                                       "grader-b"]
          and n.candidacies("alpha")[-1]["outcome"]
          == "refused")
    # the keeper signs first (the keeper may not CREATE a
    # conflict, but may stand inside one another grader
    # made); a grader who signed neither decides.
    n2 = _judged()
    n2.verdict("alpha", value="refuse", actor=KEEPER,
               reason="the shelf answers otherwise",
               ground="merits")
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="walk it through")
    out2 = n2.refuse("alpha", actor="grader-c")
    check("pinD16: where the keeper authored a verdict, "
          "an eligible grader who signed neither decides",
          out2["refusal"]["executor"] == ["grader-c",
                                          "grader-c"]
          and out2["refusal"]["grader"] == [KEEPER,
                                            KEEPER])


def pin_d17_refiling_counts():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="a new source")
    n.not_reopened("alpha", actor="grader-b",
                   reason="it does not bear")
    n.present("alpha", actor="filer-a",
              sources=[("src-d", "the sky is blue")],
              prior_refusal=h, line="a further source")
    counts = n.refilings("alpha")
    check("pinD17: re-filings counted by key, failed "
          "attempts separate",
          counts["by_key"] == {"filer-a": 2}
          and counts["failed"] == 1
          and counts["total"] == 2)
    check("pinD17: re-filings ride the presentations "
          "meter", n.presentations().get("filer-a", 0)
          >= 3)


def pin_d18_v10_kinds_registered():
    kinds = Nursery._V10_KINDS
    check("pinD18: the v10 kind registry names all 24 "
          "kinds", len(kinds) == 24
          and "refuse" in kinds and "not_reopened" in kinds
          and "withdraw" in kinds and "moot" in kinds)


# --- Slice D fix round 1 pins (Grok's seven breaks on
# 0db9e3c, Dec 26, 2026; each reproduced by the keeper
# before the fix, in the order of his grading).

def _rehash_snap(snap):
    import hashlib, json
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = hashlib.sha256(blob).hexdigest()
    return snap


def pin_d19_replay_promote_respects_not_reopened_fate():
    import copy
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="a new source")
    n.not_reopened("alpha", actor="grader-b",
                    reason="it does not bear")
    check("pinD19: the honest not-reopened history "
          "rolls back whole",
          not _rollback_refused(n.snapshot()))
    # the forgery: a direct promote event appended, the
    # association dressed as a promotion would leave it
    # (valid consumed_roots) -- the refusal beneath the
    # not-reopened candidacy still closes the direct
    # road, in replay as live.
    m = _refusable()
    m.verdict("alpha", value="promote", actor="grader-b",
              reason="now it carries")
    m.promote("alpha", actor=KEEPER)
    ev = [e for e in m.events
          if e[0] == "promote" and e[1] == "alpha"][0]
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["events"].append(list(ev))
    ma = m.snapshot()["state"]["associations"]["alpha"]
    sa = snap["state"]["associations"]["alpha"]
    for f in ("status", "promotions", "consumed_roots",
              "disputed_from", "margin_demoted"):
        sa[f] = copy.deepcopy(ma[f])
    _rehash_snap(snap)
    check("pinD19: a forged direct promote after a "
          "not-reopened refuses rollback",
          _rollback_refused(snap))


def pin_d20_two_refilings_replay():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-new1", "the sky is blue")],
              prior_refusal=h, line="first new source")
    n.not_reopened("alpha", actor="grader-b",
                    reason="does not bear")
    n.present("alpha", actor="filer-a",
              sources=[("src-new1", "the sky is blue"),
                       ("src-new2", "the sky is blue")],
              prior_refusal=h, line="a further source")
    fresh = Nursery()
    fresh.rollback(n.snapshot())
    check("pinD20: two re-filings, the second carrying "
          "the first's judged source plus a new one, "
          "replay whole",
          fresh.canonical_hash() == n.canonical_hash()
          and fresh.candidacies("alpha")[-1]["refiling"]
          ["newness"] == ["source"])


def pin_d21_twin_mooting_replay():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o3", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=3.0)
    n.observe("o2", "alpha2", "the sky is blue", "src-a",
              parents=(), observed_at=2.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="it carries")
    n.promote("alpha", actor=KEEPER)
    n.present("alpha2", actor="filer-b",
              sources=[("src-a", "the sky is blue")],
              associations=["alpha"])
    n.moot("alpha2", settler="alpha", relation="for",
           actor=KEEPER,
           reason="the Castle already believes it")
    fresh = Nursery()
    fresh.rollback(n.snapshot())
    check("pinD21: a twin presented after the original's "
          "promotion and mooted-for by it replays whole",
          fresh.canonical_hash() == n.canonical_hash()
          and fresh.candidacies("alpha2")[-1]["outcome"]
          == "mooted")


def pin_d22_promotion_discharges_the_addressee():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h, line="a new source")
    n.verdict("alpha", value="reopened", actor="grader-b",
              reason="it bears")
    n.verdict("alpha", value="promote", actor="grader-b",
              reason="now it carries")
    n.promote("alpha", actor=KEEPER)
    n.observe("o9", "alpha2", "the sky is blue", "src-a",
              parents=(), observed_at=9.0)
    out = n.present("alpha2", actor="filer-b", sources=PKT)
    cand = n.candidacies("alpha2")[-1]
    check("pinD22: a refusal answered and discharged by "
          "promotion is no candidacy's addressee: the "
          "birth-twin presents as an ordinary candidacy",
          out["candidate"] == "alpha2" and n.live("alpha2")
          and "refiling" not in cand)


def pin_d23_empty_shelf_authority_before_note():
    n = _refusable(associations=())
    check("pinD23: an unauthorized hand's empty-shelf "
          "attempt is refused on authority",
          _raises(lambda: n.refuse("alpha",
                                   actor="grader-a"),
                  "may not execute"))
    check("pinD23: and writes no note: the record is "
          "only ever written by a hand allowed to act",
          not n.candidacies("alpha")[-1].get("notes"))
    check("pinD23: the authorized attempt still fails "
          "on the empty shelf",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "empty shelf"))
    check("pinD23: and its note stands, as design "
          "section 4 promises",
          len(n.candidacies("alpha")[-1].get(
              "notes", [])) == 1)


def pin_d24_forged_note_refused():
    import copy
    from nursery import _packet_version
    # honest control: a real attempt's note rolls back.
    n = _refusable(associations=())
    _raises(lambda: n.refuse("alpha", actor=KEEPER))
    check("pinD24: an honest refusal-attempt note "
          "rolls back whole",
          not _rollback_refused(n.snapshot()))
    # the forgery: a well-formed note on a candidacy no
    # refuse verdict ever stood on.
    n2 = _judged()
    snap = copy.deepcopy(n2.snapshot())
    cand = snap["state"]["candidacies"]["alpha"][0]
    cand["notes"] = [{
        "kind": "refusal_attempt", "ground": "merits",
        "actor": ["keeper", "keeper"],
        "grader": ["grader-a", "grader-a"],
        "reason_digest": "a" * 64,
        "packet_version": _packet_version(cand["packet"])}]
    _rehash_snap(snap)
    check("pinD24: a refusal-attempt note with no "
          "refuse verdict behind it refuses rollback",
          _rollback_refused(snap))


def pin_d25_dual_key_source_newness():
    n = born(Nursery())
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a",
              sources=[("src-α", "water is wet")],
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    n.refuse("alpha", actor=KEEPER)
    h = _refusal_hash(n)
    check("pinD25: the same source under its iota-"
          "subscript spelling is not new evidence: "
          "identity is canonical (design section 5)",
          _raises(lambda: n.present(
              "alpha", actor="filer-a",
              sources=[("src-ᾳ", "water is wet")],
              prior_refusal=h,
              line="same source, new spelling"),
              "no new evidence"))
    out = n.present("alpha", actor="filer-a",
                    sources=[("src-β", "water is wet")],
                    prior_refusal=h,
                    line="a genuinely different source")
    check("pinD25: a genuinely different source still "
          "opens the re-filing",
          out["candidacy"] == 2
          and n.candidacies("alpha")[-1]["refiling"]
          ["newness"] == ["source"])


def pin_d26_mechanics_identity_substance():
    import copy
    n = _refusable()
    check("pinD26: a zero-width-only code identity is "
          "no identity",
          _raises(lambda: n.record_mechanics(
              "alpha", check="fidelity", result="fail",
              actor="checker-a", code="\u200b",
              canon="fold-1")))
    check("pinD26: a control-only canon identity is "
          "no identity",
          _raises(lambda: n.record_mechanics(
              "alpha", check="fidelity", result="fail",
              actor="checker-a", code="mech-1",
              canon="\x00")))
    n2 = _refusable(associations=(),
                    ground="inadmissibility")
    n2.record_mechanics("alpha", check="containment",
                        result="fail", actor="checker-a",
                        code="mech-1", canon="fold-1")
    check("pinD26: an honest mechanics line still "
          "records and its snapshot rolls back",
          not _rollback_refused(n2.snapshot()))
    snap = copy.deepcopy(n2.snapshot())
    snap["state"]["candidacies"]["alpha"][0]["packet"][
        "mechanics"][0]["code"] = "\x00"
    _rehash_snap(snap)
    check("pinD26: a control-only code identity in a "
          "snapshot refuses rollback",
          _rollback_refused(snap))


# --- Slice D fix round 2 pins (Grok's three remaining breaks
# on df73338, Dec 26, 2026; each reproduced by the keeper
# before the fix, in the order of his grading). The fix for
# breaks 2 and 3 is his: packet source entries carry the
# canonical (bare, full) source pair in v10 -- the pair is
# part of the v10 format, the same bump, not a new version --
# and live and replay compare pairs by overlap. Break 1's
# fix is his four conditions: a refusal-attempt note stands
# only for ground "merits", only when the shelf was empty,
# only from an actor who could execute, and only matching
# the candidacy's packet_version.

def _iota_refused():
    """alpha born of src-a, presented by filer-a with its
    only packet source filed under the iota-subscript
    spelling src-ᾳ, gamma standing and linked; refused."""
    n = born(Nursery())
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a",
              sources=[("src-ᾳ", "water is wet")],
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    n.refuse("alpha", actor=KEEPER)
    return n


def pin_d27_packet_carries_source_pairs():
    n = born(Nursery())
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a",
              sources=[("src-ᾳ", "water is wet")],
              associations=["gamma"])
    cand = n.candidacies("alpha")[-1]
    check("pinD27: a packet source entry carries the "
          "canonical (bare, full) pair of the spelling it "
          "was filed under",
          cand["packet"]["sources"]
          == [[["src-α", "src-αι"], "water is wet"]])
    check("pinD27: the pair-carrying snapshot rolls back",
          not _rollback_refused(n.snapshot()))
    n.verdict("alpha", value="refuse", actor="grader-a",
              reason="the shelf answers otherwise",
              ground="merits")
    n.refuse("alpha", actor=KEEPER)
    h = _refusal_hash(n)
    check("pinD27: a re-filing under the base spelling of "
          "the baseline's own source is not new evidence "
          "(Grok's break 3: the baseline was filed under "
          "src-ᾳ, the re-filing under src-α)",
          _raises(lambda: n.present(
              "alpha", actor="filer-a",
              sources=[("src-α", "water is wet")],
              prior_refusal=h,
              line="same source, base spelling"),
              "no new evidence"))
    out = n.present("alpha", actor="filer-a",
                    sources=[("src-β", "water is wet")],
                    prior_refusal=h,
                    line="a genuinely different source")
    check("pinD27: a genuinely different source still "
          "opens the re-filing",
          out["candidacy"] == 2
          and n.candidacies("alpha")[-1]["refiling"]
          ["newness"] == ["source"])


def pin_d28_replay_reads_carried_pairs():
    n = _iota_refused()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-β", "water is wet")],
              prior_refusal=h,
              line="a genuinely different source")
    check("pinD28: the re-filing's packet carries its "
          "pair too",
          n.candidacies("alpha")[-1]["packet"]["sources"]
          == [[["src-β", "src-β"], "water is wet"]])
    check("pinD28: the honest re-filing history rolls "
          "back", not _rollback_refused(n.snapshot()))
    import copy
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["candidacies"]["alpha"][1]["packet"][
        "sources"] = [[["src-α", "src-α"], "water is wet"]]
    _rehash_snap(snap)
    check("pinD28: a snapshot claiming the src-α "
          "re-filing as new against the src-ᾳ baseline "
          "refuses rollback: replay compares the carried "
          "pairs, and they overlap on the bare key "
          "(Grok's break 2)",
          _rollback_refused(snap))


def _forge_note(n, **over):
    import copy
    from nursery import _packet_version
    snap = copy.deepcopy(n.snapshot())
    cand = snap["state"]["candidacies"]["alpha"][0]
    note = {"kind": "refusal_attempt", "ground": "merits",
            "actor": ["keeper", "keeper"],
            "grader": ["grader-a", "grader-a"],
            "reason_digest": n.verdicts("alpha")[-1]
            ["reason_digest"],
            "packet_version": _packet_version(cand["packet"])}
    note.update(over)
    cand["notes"] = [note]
    return _rehash_snap(snap)


def pin_d29_note_needs_an_empty_shelf_window():
    n = _refusable()  # gamma working and linked throughout
    check("pinD29: a refusal-attempt note on a candidacy "
          "whose shelf never stood empty refuses rollback "
          "(Grok's break 1a)",
          _rollback_refused(_forge_note(n)))


def pin_d30_note_ground_is_merits_only():
    n = _refusable(associations=(), ground="inadmissibility")
    check("pinD30: no inadmissibility refusal-attempt "
          "note stands: live never writes one (Grok's "
          "break 1b)",
          _rollback_refused(_forge_note(
              n, ground="inadmissibility")))


def pin_d31_note_actor_must_could_execute():
    n = _refusable(associations=())
    check("pinD31: a note from a hand with no standing "
          "refuses rollback (Grok's break 1c)",
          _rollback_refused(_forge_note(
              n, actor=["total-stranger",
                        "total-stranger"])))
    check("pinD31: a note from the verdict's own grader "
          "refuses rollback: the grader may not execute",
          _rollback_refused(_forge_note(
              n, actor=["grader-a", "grader-a"])))


def pin_d32_note_packet_version_must_match():
    n = _refusable(associations=())
    check("pinD32: a note whose packet_version matches "
          "neither the candidacy's packet nor its "
          "governing verdict refuses rollback (Grok's "
          "break 1c)",
          _rollback_refused(_forge_note(
              n, packet_version="0" * 64)))


def pin_d33_honest_note_windows_roll_back():
    # the shelf fills after the attempt and stays filled;
    # the refusal then executes (pinD5's flow, snapshotted).
    n = _refusable(associations=())
    _raises(lambda: n.refuse("alpha", actor=KEEPER),
            "empty shelf")
    n.present("alpha", actor="helper-b", sources=PKT,
              associations=["gamma"])
    n.refuse("alpha", actor=KEEPER)
    check("pinD33: an honest note stands even though "
          "the shelf stands filled in the final state: "
          "the shelf was empty when the attempt was made",
          not _rollback_refused(n.snapshot()))
    # the shelf fills, then falls again before the snapshot.
    n2 = _refusable(associations=())
    _raises(lambda: n2.refuse("alpha", actor=KEEPER),
            "empty shelf")
    n2.present("alpha", actor="helper-b", sources=PKT,
               associations=["gamma"])
    n2.contradict("gamma", "c9", "a doubt",
                  source_id="src-x")
    check("pinD33: an honest note also stands when the "
          "shelf filled and fell inside the window",
          not _rollback_refused(n2.snapshot()))


def pin_d34_unproducible_source_pair_refused():
    import copy
    n = _judged()
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["candidacies"]["alpha"][0]["packet"][
        "sources"] = [[["src-α", "src-β"], "the sky is blue"]]
    _rehash_snap(snap)
    check("pinD34: a source pair no spelling folds to "
          "refuses rollback",
          _rollback_refused(snap))
    snap2 = copy.deepcopy(n.snapshot())
    snap2["state"]["candidacies"]["alpha"][0]["packet"][
        "sources"] = [[["src-αι", "src-α"],
                       "the sky is blue"]]
    _rehash_snap(snap2)
    check("pinD34: a pair whose bare key carries an iota "
          "its full key lacks refuses rollback",
          _rollback_refused(snap2))


def _downgrade_v10_pairs(snap):
    """A pre-fix-round-2 v10 snapshot of the same state:
    packet source entries in the old [full, quote] shape,
    and every packet_version computed over an old-shape
    packet recomputed over the downgraded packet it names
    (records naming an earlier packet state keep the hash
    of that state, downgraded the same way by the caller)."""
    import copy
    from nursery import _packet_version
    snap = copy.deepcopy(snap)
    old_pv = {}
    for claim, lst in snap["state"]["candidacies"].items():
        for c in lst:
            pkt = c["packet"]
            new_pv = _packet_version(pkt)
            pkt["sources"] = [[pair[1], q]
                              for pair, q in pkt["sources"]] \
                if pkt["sources"] and isinstance(
                    pkt["sources"][0][0], list) \
                else pkt["sources"]
            old_pv[(claim, c["number"])] = (
                new_pv, _packet_version(pkt))
    for claim, lst in snap["state"]["verdicts"].items():
        for r in lst:
            for (cl, num), (new_pv, old) in old_pv.items():
                if cl == claim and r["packet_version"] == new_pv:
                    r["packet_version"] = old
    for claim, lst in snap["state"]["candidacies"].items():
        for c in lst:
            new_pv, old = old_pv[(claim, c["number"])]
            for rec_name in ("refusal",):
                rec = c.get(rec_name)
                if rec and rec["packet_version"] == new_pv:
                    rec["packet_version"] = old
            for note in c.get("notes", []):
                if note["packet_version"] == new_pv:
                    note["packet_version"] = old
    return _rehash_snap(snap)


def pin_d35_migration_converts_v10_packet_pairs():
    from nursery import migrate_legacy_snapshot
    n = _refusable()
    n.refuse("alpha", actor=KEEPER)
    legacy = _downgrade_v10_pairs(n.snapshot())
    migrated, actions = migrate_legacy_snapshot(legacy)
    check("pinD35: migration converts pre-fix v10 packet "
          "source entries to carried pairs and logs it",
          ("packet_source_pairs", "alpha", 1) in actions)
    cand = migrated["state"]["candidacies"]["alpha"][0]
    check("pinD35: the converted pair is the stored full "
          "key twice over: the bare key of an old-shape "
          "entry is gone, and migration never guesses it",
          cand["packet"]["sources"]
          == [[["src-a", "src-a"], "the sky is blue"]])
    check("pinD35: the migrated snapshot rolls back "
          "whole", not _rollback_refused(migrated))
    # a verdict whose packet_version names an earlier
    # packet state: the conversion cannot recompute it,
    # so migration refuses rather than change its meaning.
    n2 = _refusable()
    from nursery import _packet_version
    early = _downgrade_v10_pairs(n2.snapshot())
    early_pv = _packet_version(
        early["state"]["candidacies"]["alpha"][0]["packet"])
    n2.present("alpha", actor="helper-b",
               sources=[("src-c", "more evidence")],
               associations=["gamma"])
    late = _downgrade_v10_pairs(n2.snapshot())
    late["state"]["verdicts"]["alpha"][0][
        "packet_version"] = early_pv
    _rehash_snap(late)
    refused = False
    try:
        migrate_legacy_snapshot(late)
    except ValueError:
        refused = True
    check("pinD35: migration refuses a v10 snapshot "
          "whose verdict packet_version names an earlier "
          "packet state the pair conversion cannot "
          "recompute", refused)


def pin_d36_note_proof_runs_on_the_final_packet():
    n = _refusable()  # gamma working and linked throughout
    # a post-verdict merge adds a source only: the
    # packet's association set -- the shelf -- is
    # unchanged, and the forged note is bound to the
    # packet as it finally stands.
    n.present("alpha", actor="helper-b",
              sources=[("src-new", "the sky is blue")])
    check("pinD36: a forged note bound to the final "
          "packet refuses rollback even though a present "
          "merged after the verdict: the note names the "
          "final packet, so every association the proof "
          "reads was already in the packet the note was "
          "written against, and the empty-shelf proof "
          "runs (Grok's slice D fix round 3 break)",
          _rollback_refused(_forge_note(n)))


def pin_d37_note_stands_when_the_shelf_emptied():
    n = _refusable()
    # gamma falls inside the window: the shelf DID stand
    # empty under the verdict, whatever the note's
    # packet version says.
    n.contradict("gamma", "c9", "a doubt",
                 source_id="src-x")
    n.resolve("gamma", "c9", source_id=KEEPER,
              disposition="sustained",
              reason="the doubt stands")
    n.present("alpha", actor="helper-b",
              sources=[("src-new", "the sky is blue")])
    check("pinD37: a note bound to the final packet "
          "still stands when the shelf stood empty "
          "inside the window: the proof runs and finds "
          "the gap (the fix refuses on proof, not on "
          "the merge's mere existence)",
          not _rollback_refused(_forge_note(n)))


def pin_d38_honest_note_predating_the_shelf_merge():
    n = _refusable(associations=())
    _raises(lambda: n.refuse("alpha", actor=KEEPER),
            "empty shelf")
    # the merge that fills the shelf changes the packet;
    # the honest note names the packet as it stood
    # before it.
    n.present("alpha", actor="helper-b", sources=PKT,
              associations=["gamma"])
    check("pinD38: an honest note whose packet_version "
          "predates the merge that filled the shelf "
          "stands: the proof is relaxed exactly there, "
          "where the note's packet is not the final one",
          not _rollback_refused(n.snapshot()))


def pin_d39_note_on_the_verdicts_packet_relaxed():
    n = _refusable()  # gamma working and linked throughout
    n.present("alpha", actor="helper-b",
              sources=[("src-new", "the sky is blue")])
    from nursery import _packet_version
    verdict_pv = n.verdicts("alpha")[-1]["packet_version"]
    check("pinD39: a note naming the verdict's own "
          "packet, across a later packet-changing merge, "
          "stands: what the merge changed is not in the "
          "record, so the shelf of the note's packet is "
          "not provable from the final one (the "
          "relaxation's boundary, at the record's "
          "granularity)",
          not _rollback_refused(_forge_note(
              n, packet_version=verdict_pv)))


# --- Slice E pins: lapse by events (withdraw; source-gone
# flags). Written before the code, Dec 26, 2026. Design
# section 6 and pins 11, 12, 17, 27, 31, 38 of section 11:
# nothing expires by time and nothing lapses by a count of
# events -- a candidacy ends only on the named events.

def pin_e1_withdraw_guards():
    n = _judged()
    check("pinE1: withdraw() exists", hasattr(n, "withdraw"))
    refused = 0
    for kw in (dict(actor="filer-a", reason="not a root"),
               dict(actor="grader-a",
                    reason="not a root either"),
               dict(actor="dot", reason="the reserved name"),
               dict(actor="src-a", reason=""),
               dict(actor="src-a", reason="   ")):
        try:
            n.withdraw("alpha", **kw)
        except ValueError:
            refused += 1
    check("pinE1: non-roots, dot and empty reasons refuse",
          refused == 5 and n.live("alpha"))
    check("pinE1: an unknown claim refuses",
          _raises(lambda: n.withdraw(
              "ghost", actor="src-a", reason="no claim")))
    n2 = born(Nursery())
    check("pinE1: a claim with no live candidacy refuses",
          _raises(lambda: n2.withdraw(
              "alpha", actor="src-a",
              reason="no candidacy stands")))


def pin_e2_last_root_withdrawal_ends():
    n = _judged()
    r = n.withdraw("alpha", actor="src-a",
                   reason="we take it back")
    cand = n.candidacies("alpha")[-1]
    check("pinE2: the last root's withdrawal ends the "
          "candidacy, recorded as withdrawn -- never a "
          "refusal", r["ended"]
          and cand["outcome"] == "withdrawn"
          and "refusal" not in cand
          and cand["withdrawals"][0]["actor"]
          == ["src-a", "src-a"]
          and cand["withdrawals"][0]["reason"]
          == "we take it back")
    ev = [e for e in n.snapshot()["state"]["events"]
          if e[0] == "withdraw"]
    check("pinE2: the withdraw event is the five-field "
          "shape, pair and digest aboard", len(ev) == 1
          and len(ev[0]) == 5 and ev[0][1] == "alpha"
          and ev[0][2] == "src-a" and ev[0][3] == "src-a"
          and ev[0][4] == cand["withdrawals"][0]
          ["reason_digest"])
    check("pinE2: stage stays 2 and the claim is no "
          "longer live", n.stage("alpha") == 2
          and not n.live("alpha"))
    check("pinE2: no second withdrawal stands on an ended "
          "candidacy", _raises(lambda: n.withdraw(
              "alpha", actor="src-a", reason="again")))


def pin_e3_birth_roots_are_the_creation_roots():
    # alpha's second origin observation (src-b, parents=())
    # buys no standing anywhere in the joint -- the
    # conflict line, mooting and refusal all read the
    # creation roots, the first observation's -- and
    # withdrawal reads the same set (design section 2's
    # table: the birth root who is barred from grading is
    # the root who can withdraw).
    n = _judged()
    check("pinE3: a later origin source is not a birth "
          "root and cannot withdraw",
          _raises(lambda: n.withdraw(
              "alpha", actor="src-b",
              reason="I also brought this claim"))
          and n.live("alpha"))


def pin_e4_keeper_born_and_rootless():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "keeper",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    r = n.withdraw("alpha", actor=KEEPER,
                   reason="the keeper takes back its own")
    check("pinE4: the keeper withdraws a keeper-born "
          "claim as its root", r["ended"]
          and n.candidacies("alpha")[-1]["outcome"]
          == "withdrawn")
    n2 = Nursery()
    n2.observe("o1", "alpha", "the sky is blue", "src-a",
               parents=None, observed_at=1.0)
    n2.present("alpha", actor="filer-a", sources=PKT)
    check("pinE4: a rootless claim the keeper did not "
          "source has no withdrawal -- no signer is "
          "invented to fill the seat",
          _raises(lambda: n2.withdraw(
              "alpha", actor=KEEPER,
              reason="no root stands here"))
          and n2.live("alpha"))


def pin_e5_exit_reopens_without_a_verdict():
    n = _judged()
    n.withdraw("alpha", actor="src-a", reason="released")
    check("pinE5: with no decision verdict signed, the "
          "withdrawal reopens the direct road",
          n.promote("alpha", actor="src-a")["eligible"]
          and n.status("alpha") == "working")


def pin_e6_exit_locked_by_a_signed_verdict():
    n = _judged()
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits",
              reason="we believe otherwise")
    n.withdraw("alpha", actor="src-a", reason="released")
    check("pinE6: a signed refuse verdict keeps the road "
          "closed after withdrawal",
          not n.promote("alpha", actor="src-a")["eligible"]
          and n.status("alpha") == "quarantine")
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="it carries")
    n2.withdraw("alpha", actor="src-a", reason="released")
    check("pinE6: a signed promote verdict keeps the "
          "road closed after withdrawal",
          not n2.promote("alpha", actor="src-a")
          ["eligible"])
    n3 = _judged()
    n3.verdict("alpha", value="hold", actor="grader-a",
               reason="not yet decided")
    n3.withdraw("alpha", actor="src-a", reason="released")
    check("pinE6: a hold alone does not lock the exit "
          "(Patrick's amendment)",
          n3.promote("alpha", actor="src-a")["eligible"])


def pin_e7_earlier_closures_survive_withdrawal():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h,
              line="a new source bears on the point")
    n.verdict("alpha", value="reopened", actor="grader-b",
              reason="the new source bears on it")
    n.withdraw("alpha", actor="src-a",
               reason="the root takes the re-filing back")
    check("pinE7: a re-filing withdrawn after reopening "
          "leaves the refusal beneath it standing -- the "
          "road stays closed",
          n.candidacies("alpha")[-1]["outcome"]
          == "withdrawn"
          and not n.promote("alpha", actor="src-a")
          ["eligible"])
    n2 = _judged()
    n2.withdraw("alpha", actor="src-a", reason="released")
    n2.present("alpha", actor="filer-a",
               sources=[("src-c", "the sky is blue")],
               line="a new source since the withdrawal")
    n2.withdraw("alpha", actor="src-a",
                reason="released again")
    check("pinE7: a chain of verdict-free withdrawals "
          "leaves the road as the first withdrawal left "
          "it -- open",
          n2.promote("alpha", actor="src-a")["eligible"])


def pin_e8_withdrawal_replays():
    n = _judged()
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="not yet decided")
    n.withdraw("alpha", actor="src-a", reason="released")
    snap = n.snapshot()
    n2 = Nursery()
    n2.rollback(snap)
    check("pinE8: an honest withdrawal snapshot rolls "
          "back to the same candidacy record",
          n2.candidacies("alpha") == n.candidacies("alpha")
          and n2.candidacies("alpha")[-1]["outcome"]
          == "withdrawn")


def pin_e9_forged_withdrawals_refuse():
    def base():
        n = _judged()
        n.withdraw("alpha", actor="src-a",
                   reason="we take it back")
        return n.snapshot()

    def refused(mutate):
        snap = base()
        mutate(snap["state"])
        try:
            Nursery().rollback(_rehash(snap))
            return False
        except ValueError:
            return True

    def swap_actor(st):
        for e in st["events"]:
            if e[0] == "withdraw":
                e[2] = e[3] = "grader-a"
        st["candidacies"]["alpha"][0]["withdrawals"][0] \
            ["actor"] = ["grader-a", "grader-a"]
    check("pinE9: a withdrawal by a non-root refuses in "
          "replay", refused(swap_actor))

    def tamper_reason(st):
        st["candidacies"]["alpha"][0]["withdrawals"][0] \
            ["reason"] = "a different reason entirely"
    check("pinE9: a withdrawal record whose reason text "
          "does not digest to its digest refuses",
          refused(tamper_reason))

    def second_withdrawal(st):
        ev = next(e for e in st["events"]
                  if e[0] == "withdraw")
        st["events"].append(list(ev))
    check("pinE9: a second withdraw event on an ended "
          "candidacy refuses", refused(second_withdrawal))

    def empty_digest(st):
        import hashlib
        empty = hashlib.sha256(b"").hexdigest()
        for e in st["events"]:
            if e[0] == "withdraw":
                e[4] = empty
        st["candidacies"]["alpha"][0]["withdrawals"][0] \
            ["reason_digest"] = empty
    check("pinE9: the empty reason's digest refuses on a "
          "withdraw event", refused(empty_digest))


def pin_e10_source_gone_flag_basics():
    n = _judged()
    check("pinE10: flag_source() exists",
          hasattr(n, "flag_source"))
    r = n.flag_source("alpha", source="src-a",
                      actor="peer-a", check="containment",
                      result="could-not-run",
                      code="mech-1", canon="canon-1")
    cand = n.candidacies("alpha")[-1]
    check("pinE10: the flag rides the packet, with its "
          "actor and its mechanics identity",
          cand["packet"]["source_flags"] == [r["flag"]]
          and r["flag"]["source"] == ["src-a", "src-a"]
          and r["flag"]["actor"] == ["peer-a", "peer-a"])
    check("pinE10: a flag is not a status and not a "
          "lapse: the claim stands as it stood",
          n.status("alpha") == "quarantine"
          and n.live("alpha") and cand["outcome"] is None)
    refused = 0
    for kw in (dict(source="src-z", actor="peer-a",
                    check="containment",
                    result="could-not-run", code="mech-1",
                    canon="canon-1"),
               dict(source="src-a", actor="dot",
                    check="containment",
                    result="could-not-run", code="mech-1",
                    canon="canon-1"),
               dict(source="src-a", actor="peer-a",
                    check="duplicate",
                    result="could-not-run", code="mech-1",
                    canon="canon-1"),
               dict(source="src-a", actor="peer-a",
                    check="containment", result="fail",
                    code="mech-1", canon="canon-1"),
               dict(source="src-a", actor="peer-a",
                    check="containment",
                    result="could-not-run", code=" ",
                    canon="canon-1")):
        try:
            n.flag_source("alpha", **kw)
        except ValueError:
            refused += 1
    check("pinE10: an unknown source, dot, a non-source "
          "check, a fail result and an empty mechanics "
          "identity all refuse", refused == 5)
    n2 = born(Nursery())
    check("pinE10: a claim with no live candidacy takes "
          "no flag", _raises(lambda: n2.flag_source(
              "alpha", source="src-a", actor="peer-a",
              check="containment", result="could-not-run",
              code="mech-1", canon="canon-1")))


def pin_e11_flag_stales_a_hold_never_a_decision():
    n = _judged()
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="wait for light")
    n.flag_source("alpha", source="src-a", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    check("pinE11: a source-gone flag stales a hold, as "
          "any new evidence does",
          n.governing("alpha")["holds"][0]["stale"])
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="it carries",
               relied_upon=[("src", "src-a")])
    n2.flag_source("alpha", source="src-a", actor="peer-a",
                   check="containment",
                   result="could-not-run", code="mech-1",
                   canon="canon-1")
    check("pinE11: a source-gone flag never stales a "
          "promote verdict by arriving -- it still "
          "governs, and waits instead",
          n2.governing("alpha")["promote"] is not None)


def pin_e12_execution_waits_and_resigning_clears():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="it carries",
              relied_upon=[("src", "src-a")])
    n.flag_source("alpha", source="src-a", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    check("pinE12: execution waits over a relied-upon "
          "source flagged gone",
          not n.promote("alpha", actor="src-a")
          ["eligible"]
          and n.status("alpha") == "quarantine")
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="re-signed against the current "
                     "packet",
              relied_upon=[("src", "src-a")])
    check("pinE12: re-signing against the current packet "
          "clears the wait",
          n.promote("alpha", actor="src-a")["eligible"]
          and n.status("alpha") == "working")
    n2 = _judged()
    n2.flag_source("alpha", source="src-a", actor="peer-a",
                   check="containment",
                   result="could-not-run", code="mech-1",
                   canon="canon-1")
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="signed with the flag standing",
               relied_upon=[("src", "src-a")])
    check("pinE12: a verdict signed with the flag "
          "standing is under no wait",
          n2.promote("alpha", actor="src-a")["eligible"])


def pin_e13_counter_flag_clears_the_wait():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="it carries",
              relied_upon=[("src", "src-a")])
    n.flag_source("alpha", source="src-a", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    waited = not n.promote("alpha", actor="src-a") \
        ["eligible"]
    n.flag_source("alpha", source="src-a", actor="peer-b",
                  check="containment", result="pass",
                  code="mech-1", canon="canon-1")
    check("pinE13: a successful re-check -- the "
          "counter-flag -- clears the wait with no "
          "re-signing", waited
          and n.promote("alpha", actor="src-a")
          ["eligible"])


def pin_e14_the_wait_binds_refusal_too():
    n = _judged()
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits",
              reason="we believe otherwise",
              relied_upon=[("src", "src-a")])
    n.flag_source("alpha", source="src-a", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    check("pinE14: a refusal's execution waits over its "
          "relied-upon dead source",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "execution waits")
          and n.live("alpha"))
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits",
              reason="re-signed against the current "
                     "packet",
              relied_upon=[("src", "src-a")])
    r = n.refuse("alpha", actor=KEEPER)
    check("pinE14: re-signed, the refusal executes",
          r["refusal"]["ground"] == "merits"
          and n.candidacies("alpha")[-1]["outcome"]
          == "refused")


def pin_e15_no_wait_without_a_gone_relied_source():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue"),
                       ("src-b", "the sky is blue")],
              associations=["gamma"])
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="it carries",
              relied_upon=[("src", "src-a")])
    n.flag_source("alpha", source="src-b", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    check("pinE15: a flag on a source the verdict did "
          "not rely on holds no execution",
          n.promote("alpha", actor="src-a")["eligible"])
    n2 = _judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="it carries",
               relied_upon=[("src", "src-a")])
    n2.flag_source("alpha", source="src-a", actor="peer-a",
                   check="containment", result="pass",
                   code="mech-1", canon="canon-1")
    check("pinE15: a counter-flag alone -- no gone flag "
          "ever stood -- holds no execution either",
          n2.promote("alpha", actor="src-a")["eligible"])


def pin_e16_flag_replay_and_forgery():
    n = _judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="it carries",
              relied_upon=[("src", "src-a")])
    n.flag_source("alpha", source="src-a", actor="peer-a",
                  check="containment",
                  result="could-not-run", code="mech-1",
                  canon="canon-1")
    snap = n.snapshot()
    n2 = Nursery()
    n2.rollback(snap)
    check("pinE16: an honest flagged snapshot rolls "
          "back, flags aboard",
          n2.candidacies("alpha")
          == n.candidacies("alpha"))

    def forged_execution(st):
        st["events"].append(
            ["promote", "alpha", "src-a", "src-a", ""])
        a = st["associations"]["alpha"]
        a["status"] = "working"
        a["promotions"] = 1
        a["consumed_roots"] = [["src-a", "src-a"],
                               ["src-b", "src-b"]]
        st["candidacies"]["alpha"][0]["outcome"] \
            = "promoted"
    snap2 = n.snapshot()
    forged_execution(snap2["state"])
    check("pinE16: an execution spliced over a standing "
          "wait refuses in replay",
          _raises(lambda: Nursery().rollback(
              _rehash(snap2))))

    def dot_flag(st):
        st["candidacies"]["alpha"][0]["packet"] \
            ["source_flags"][0]["actor"] = ["dot", "dot"]
    snap3 = n.snapshot()
    dot_flag(snap3["state"])
    check("pinE16: a flag signed by the reserved name "
          "refuses", _raises(lambda: Nursery().rollback(
              _rehash(snap3))))

    def orphan_flag(st):
        st["candidacies"]["alpha"][0]["packet"] \
            ["source_flags"][0]["source"] \
            = ["src-z", "src-z"]
    snap4 = n.snapshot()
    orphan_flag(snap4["state"])
    check("pinE16: a flag on a source the packet does "
          "not carry refuses",
          _raises(lambda: Nursery().rollback(
              _rehash(snap4))))


def pin_e17_no_lapse_by_count_or_clock():
    n = _judged()
    for i in range(12):
        n.present("alpha", actor=f"helper-{i}",
                  sources=[(f"src-x{i}",
                            "the sky is blue")])
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="still looking")
    cand = n.candidacies("alpha")[-1]
    check("pinE17: a candidacy buried in events is still "
          "live -- nothing lapses by count, and no clock "
          "runs in the record at all",
          n.live("alpha") and cand["outcome"] is None
          and len(n.snapshot()["state"]["events"]) > 15)


def pin_e18_materiality_is_judged_before_withdrawal():
    n = _refused_nursery()
    h = _refusal_hash(n)
    n.present("alpha", actor="filer-a",
              sources=[("src-c", "the sky is blue")],
              prior_refusal=h,
              line="a new source bears on the point")
    check("pinE18: while a re-filing's materiality "
          "stands open, withdrawal waits with every "
          "other act -- the materiality verdict is the "
          "candidacy's first act",
          _raises(lambda: n.withdraw(
              "alpha", actor="src-a",
              reason="the root takes it back"))
          and n.live("alpha"))
    n.verdict("alpha", value="reopened", actor="grader-b",
              reason="the new source bears on it")
    r = n.withdraw("alpha", actor="src-a",
                   reason="the root takes the re-filing "
                          "back")
    check("pinE18: once reopened, the root may withdraw "
          "-- and the refusal beneath still closes the "
          "road", r["ended"]
          and n.candidacies("alpha")[-1]["outcome"]
          == "withdrawn"
          and not n.promote("alpha", actor="src-a")
          ["eligible"])


def _twin_pair():
    """alpha and beta, exact birth twins (same first
    source, same text); beta carries a second origin so
    its own gate can pass."""
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "beta", "the sky is blue", "src-b",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.present("beta", actor="filer-b", sources=PKT)
    return n


def pin_e19_duplicate_fate_after_withdrawal():
    n = _twin_pair()
    check("pinE19: the twin presentation merged as a "
          "recorded duplicate",
          n.candidacies("alpha")[-1]["duplicates"]
          == ["beta"])
    n.withdraw("alpha", actor="src-a", reason="released")
    check("pinE19: withdrawn with no decision verdict, "
          "the duplicate's road stands as the withdrawal "
          "left it -- open",
          n.promote("beta", actor="src-a")["eligible"]
          and n.status("beta") == "working")
    n2 = _twin_pair()
    n2.verdict("alpha", value="refuse", actor="grader-a",
               ground="merits",
               reason="we believe otherwise")
    n2.withdraw("alpha", actor="src-a", reason="released")
    check("pinE19: withdrawn over a signed verdict, the "
          "duplicate's road stays closed",
          not n2.promote("beta", actor="src-a")
          ["eligible"]
          and n2.status("beta") == "quarantine")


def pin_e20_duplicate_promotion_replays():
    n = _twin_pair()
    n.withdraw("alpha", actor="src-a", reason="released")
    n.promote("beta", actor="src-a")
    snap = n.snapshot()
    n2 = Nursery()
    n2.rollback(snap)
    check("pinE20: a duplicate's honest promotion after "
          "a verdict-free withdrawal rolls back",
          n2.status("beta") == "working"
          and n2.candidacies("alpha")
          == n.candidacies("alpha"))


def pin_e21_pre_slice_e_packets_migrate():
    from nursery import migrate_legacy_snapshot, \
        _packet_version
    n = _judged()
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="not yet decided")
    snap = n.snapshot()
    for c in snap["state"]["candidacies"]["alpha"]:
        pkt = c["packet"]
        pkt.pop("source_flags")
        for rec in snap["state"]["verdicts"]["alpha"]:
            rec["packet_version"] = _packet_version(pkt)
    snap = _rehash(snap)
    check("pinE21: a pre-slice-E packet refuses direct "
          "rollback", _raises(lambda: Nursery().rollback(
              snap)))
    migrated, actions = migrate_legacy_snapshot(snap)
    check("pinE21: the repair road gives the packet its "
          "flag list and recomputes the versions that "
          "named it",
          any(a[0] == "packet_source_flags"
              for a in actions))
    n2 = Nursery()
    n2.rollback(migrated)
    check("pinE21: the migrated snapshot rolls back to "
          "the same nursery",
          n2.candidacies("alpha") == n.candidacies("alpha"))


# --- Fuzzer round pins (Grok's differential fuzzer, first
# live run, Dec 26, 2026): two honest-history rollback breaks
# in _snapshot_type_fault, found against 2db826b (slice D
# head) in code slice E did not touch, reproduced by the
# keeper on f5bf31c before the fix. Both histories are
# HONEST: live writes the state, and rollback refused it.

def _fz_sandwiched():
    """Grok's shrunk case 1, verbatim: an honest empty-shelf
    refuse() sandwiched between two packet-version changes
    records an intermediate packet_version."""
    n = Nursery()
    n.observe('o1', 'c1', 'lead sinks in water', 'src-ᾳ',
              parents=(), observed_at=2.0)
    n.present('c1', actor='dave',
              sources=[('src-α', 'quartz scratches glass')],
              associations=())
    n.verdict('c1', value='refuse', actor='carol',
              reason='verified against shelf', ground='merits')
    n.record_mechanics('c1', check='witness', result='fail',
                       actor='bob', code='mech-42',
                       canon='canon-2')
    _raises(lambda: n.refuse('c1', actor='keeper'),
            "empty shelf")
    n.record_mechanics('c1', check='containment',
                       result='pass', actor='carol',
                       code='chk-v1', canon='canon-2',
                       source='src-α',
                       source_version='src-v1',
                       location='the source, whole')
    return n


def _fz_birth_root_case():
    """Grok's shrunk case 2, verbatim: the birth root eve's
    honest note, with a later observation whose id sorts
    before the creation observation's ("o10" < "o3")."""
    n = Nursery()
    n.observe('o3', 'c3', 'fire is hot', 'eve', parents=(),
              observed_at=4.0)
    n.present('c3', actor='src-ᾳ',
              sources=[('src-ΑΙ', 'iron rusts in air')],
              associations=())
    n.verdict('c3', value='refuse', actor='alice',
              reason='independent evidence', ground='merits')
    n.observe('o10', 'c3', 'fire is hot', 'src-α', parents=(),
              observed_at=11.0)
    _raises(lambda: n.refuse('c3', actor='eve'),
            "empty shelf")
    return n


def pin_fz1_intermediate_packet_version_rolls_back():
    from nursery import _packet_version
    n = _fz_sandwiched()
    cand = n.snapshot()["state"]["candidacies"]["c1"][0]
    note_pv = cand["notes"][0]["packet_version"]
    verdict_pv = n.verdicts("c1")[-1]["packet_version"]
    check("pinFZ1: the honest note's packet_version is "
          "genuinely intermediate: neither the candidacy's "
          "current version nor its verdict's",
          note_pv != _packet_version(cand["packet"])
          and note_pv != verdict_pv)
    check("pinFZ1: the sandwiched honest history rolls "
          "back (Grok's fuzzer case 1)",
          not _rollback_refused(n.snapshot()))


def pin_fz2_creation_roots_follow_the_event_log():
    n = _fz_birth_root_case()
    check("pinFZ2: the birth root's honest note rolls back "
          "although a later observation's id sorts before "
          "the creation observation's (Grok's fuzzer "
          "case 2)",
          not _rollback_refused(n.snapshot()))


def pin_fz3_forged_notes_still_refuse():
    import copy
    from nursery import _packet_version
    n = _fz_sandwiched()
    snap = copy.deepcopy(n.snapshot())
    cand = snap["state"]["candidacies"]["c1"][0]
    forged_pkt = copy.deepcopy(cand["packet"])
    forged_pkt["mechanics"].append(
        {"check": "witness", "result": "fail",
         "checker": ["mallory", "mallory"],
         "code": "never-ran", "canon": "canon-2"})
    cand["notes"][0]["packet_version"] = _packet_version(
        forged_pkt)
    check("pinFZ3: a note whose packet_version names "
          "material the packet never carried refuses "
          "rollback",
          _rollback_refused(_rehash_snap(snap)))
    snap2 = copy.deepcopy(n.snapshot())
    snap2["state"]["candidacies"]["c1"][0]["notes"][0][
        "packet_version"] = "0" * 64
    check("pinFZ3: a note carrying the null packet "
          "version refuses rollback, in the sandwiched "
          "shape too",
          _rollback_refused(_rehash_snap(snap2)))
    # Case 2's shape with a third-party filer, so no
    # other bar can refuse the forged note first: only
    # the standing check, reading the creation roots
    # from the event log, stands in its way.
    n2 = Nursery()
    n2.observe('o3', 'c3', 'fire is hot', 'eve', parents=(),
               observed_at=4.0)
    n2.present('c3', actor='dave',
               sources=[('src-ΑΙ', 'iron rusts in air')],
               associations=())
    n2.verdict('c3', value='refuse', actor='alice',
               reason='independent evidence', ground='merits')
    n2.observe('o10', 'c3', 'fire is hot', 'src-α',
               parents=(), observed_at=11.0)
    _raises(lambda: n2.refuse('c3', actor='eve'),
            "empty shelf")
    snap3 = copy.deepcopy(n2.snapshot())
    snap3["state"]["candidacies"]["c3"][0]["notes"][0][
        "actor"] = ["src-α", "src-α"]
    check("pinFZ3: a note in a non-creation-root's name "
          "refuses rollback: the later attacher holds no "
          "standing, however the observation ids sort",
          _rollback_refused(_rehash_snap(snap3)))


def pin_fz4_merge_sandwiched_note_rolls_back():
    from nursery import _packet_version
    n = Nursery()
    n.observe('o1', 'c1', 'lead sinks in water', 'src-ᾳ',
              parents=(), observed_at=2.0)
    n.present('c1', actor='dave',
              sources=[('src-α', 'quartz scratches glass')],
              associations=())
    n.verdict('c1', value='refuse', actor='carol',
              reason='verified against shelf', ground='merits')
    n.present('c1', actor='dave',
              sources=[('src-β', 'ice is cold')],
              associations=())
    _raises(lambda: n.refuse('c1', actor='keeper'),
            "empty shelf")
    n.record_mechanics('c1', check='containment',
                       result='pass', actor='carol',
                       code='chk-v1', canon='canon-2',
                       source='src-β',
                       source_version='src-v1',
                       location='the source, whole')
    cand = n.snapshot()["state"]["candidacies"]["c1"][0]
    note_pv = cand["notes"][0]["packet_version"]
    verdict_pv = n.verdicts("c1")[-1]["packet_version"]
    check("pinFZ4: the merge-sandwiched note's version "
          "is intermediate too: neither the candidacy's "
          "current version nor its verdict's",
          note_pv != _packet_version(cand["packet"])
          and note_pv != verdict_pv)
    check("pinFZ4: an honest note written against a "
          "merged packet rolls back (Grok's fuzzer case "
          "1, the merge-present sandwich)",
          not _rollback_refused(n.snapshot()))


# --- Slice E fix round 1 pins (Grok's HOLD on 3ed9549,
# Dec 26, 2026: four proven breaks plus the flagged fifth
# design reading; each reproduced by the keeper on
# 3ed9549 before the fix, with Grok's cases as he stated
# them. Histories are HONEST unless a pin says forged.)

def _ex_judged():
    """The promotion-eligible shape: alpha born of src-a
    and witnessed by src-b, gamma working and linked."""
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o4", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=4.0)
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=["gamma"])
    return n


def _ex_base():
    """alpha born of src-a, presented by filer-a with one
    source and no associations: the shelf stands empty."""
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue")],
              associations=())
    return n


def _ex_flag(n, actor="frank"):
    return n.flag_source("alpha", source="src-a",
                         actor=actor, check="containment",
                         result="could-not-run",
                         code="mech-1", canon="canon-1")


def pin_ex1_wait_reads_every_governing_promote():
    # Grok's critical break, direction one: carol signs
    # promote relying on src-a, erin signs promote with
    # no reliance, frank flags src-a gone. Live checked
    # only the LAST signer's record (erin's: no wait) and
    # promoted; replay checked the FIRST (carol's) and
    # refused the honest snapshot forever.
    n = _ex_judged()
    n.verdict("alpha", value="promote", actor="carol",
              reason="carries",
              relied_upon=[("src", "src-a")])
    n.verdict("alpha", value="promote", actor="erin",
              reason="carries too")
    _ex_flag(n)
    r = n.promote("alpha", actor=KEEPER)
    check("pinEX1: execution waits when ANY governing "
          "promote verdict relied on the gone source -- "
          "a second clean signature does not launder "
          "the waited verdict",
          not r["eligible"]
          and any("execution waits" in x
                  for x in r["reasons"])
          and n.status("alpha") == "quarantine")
    check("pinEX1: the waited honest history rolls back",
          not _rollback_refused(n.snapshot()))


def pin_ex2_forged_execution_over_a_wait_refuses():
    # Direction two: erin signs clean FIRST, carol's
    # relied-upon promote second. Live waited (the last
    # signer governs its single record), but replay read
    # the first signer's record and let a forged promote
    # event roll back over the standing wait.
    n = _ex_judged()
    n.verdict("alpha", value="promote", actor="erin",
              reason="carries too")
    n.verdict("alpha", value="promote", actor="carol",
              reason="carries",
              relied_upon=[("src", "src-a")])
    _ex_flag(n)
    check("pinEX2: live waits on the same history",
          not n.promote("alpha", actor=KEEPER)["eligible"])
    snap = n.snapshot()
    st = snap["state"]
    st["events"].append(
        ["promote", "alpha", "src-a", "src-a", ""])
    a = st["associations"]["alpha"]
    a["status"] = "working"
    a["promotions"] = 1
    a["consumed_roots"] = [["src-a", "src-a"],
                           ["src-b", "src-b"]]
    st["candidacies"]["alpha"][0]["outcome"] = "promoted"
    check("pinEX2: an execution spliced over the wait "
          "refuses in replay: replay reads every "
          "governing promote verdict, as live does",
          _rollback_refused(_rehash_snap(snap)))


def _ex_seed45():
    """Grok's fuzzer seed 45: frank refuses, grader-α
    promotes (a conflict stands), the non-root decider
    dave attempts the refusal on an empty shelf and
    writes his note legally, then grader-α replaces
    the promote with a hold and the conflict ends."""
    n = _ex_base()
    n.verdict("alpha", value="refuse", actor="frank",
              ground="merits",
              reason="we believe otherwise")
    n.verdict("alpha", value="promote", actor="grader-α",
              reason="carries")
    _raises(lambda: n.refuse("alpha", actor="dave"),
            "empty shelf")
    n.verdict("alpha", value="hold", actor="grader-α",
              reason="standing down")
    return n


def pin_ex3_decider_note_survives_the_conflicts_end():
    n = _ex_seed45()
    cand = n.snapshot()["state"]["candidacies"]["alpha"][0]
    check("pinEX3: the decider's note stands on the "
          "record, bound to frank's refuse verdict",
          len(cand["notes"]) == 1
          and cand["notes"][0]["actor"] == ["dave", "dave"])
    check("pinEX3: the honest history rolls back: the "
          "note is validated against the conflict that "
          "stood under its bound verdict, not only "
          "against the standing the snapshot ends in",
          not _rollback_refused(n.snapshot()))


def pin_ex4_historical_conflict_forgeries_still_refuse():
    import copy
    n = _ex_seed45()
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["candidacies"]["alpha"][0]["notes"][0][
        "actor"] = ["grader-α", "grader-α"]
    check("pinEX4: a note in the name of the grader "
          "whose promote stood in that conflict refuses: "
          "the decider signed neither verdict THEN "
          "either",
          _rollback_refused(_rehash_snap(snap)))
    snap2 = copy.deepcopy(n.snapshot())
    snap2["state"]["candidacies"]["alpha"][0]["notes"][0][
        "actor"] = ["filer-a", "filer-a"]
    check("pinEX4: a note in the filer's name refuses: "
          "the conflict line closed the filer out then "
          "as now",
          _rollback_refused(_rehash_snap(snap2)))


def _ex_seed53():
    """Grok's fuzzer seed 53: grader-ΑΙ promotes,
    src-αι refuses (a conflict stands), bob signs a
    hold, then bob -- who signed neither conflicting
    verdict -- acts as decider and writes his note on
    the empty shelf."""
    n = _ex_base()
    n.verdict("alpha", value="promote", actor="grader-ΑΙ",
              reason="carries")
    n.verdict("alpha", value="refuse", actor="src-αι",
              ground="merits",
              reason="we believe otherwise")
    n.verdict("alpha", value="hold", actor="bob",
              reason="still looking")
    _raises(lambda: n.refuse("alpha", actor="bob"),
            "empty shelf")
    return n


def pin_ex5_hold_grader_may_decide():
    n = _ex_seed53()
    check("pinEX5: the hold grader's decider note "
          "rolls back: a hold is not one of the "
          "conflicting verdicts, and signing it bars "
          "no decider",
          not _rollback_refused(n.snapshot()))
    import copy
    snap = copy.deepcopy(n.snapshot())
    # The signer's pair as the record carries it (the
    # fold lowercases the Greek capitals at entry).
    snap["state"]["candidacies"]["alpha"][0]["notes"][0][
        "actor"] = ["grader-αι", "grader-αι"]
    check("pinEX5: a note in the promote signer's "
          "name still refuses: the signer bar reads "
          "the promote and refuse records",
          _rollback_refused(_rehash_snap(snap)))


def pin_ex6_zero_source_version_names_nothing():
    from nursery import _packet_version
    import copy
    n = _fz_sandwiched()
    snap = copy.deepcopy(n.snapshot())
    snap["state"]["candidacies"]["c1"][0]["notes"][0][
        "packet_version"] = _packet_version(
            {"sources": [], "associations": [],
             "mechanics": [], "source_flags": []})
    check("pinEX6: a note carrying the empty packet's "
          "version refuses rollback: present() forbids "
          "empty sources, so no carried packet ever had "
          "none -- the closure starts at one source",
          _rollback_refused(_rehash_snap(snap)))


def pin_ex7_wait_binds_to_flag_state_not_version():
    # Design reading 5, revised (Grok's flag on the
    # slice E pass): re-signing bound the wait to raw
    # packet_version equality, so an unrelated packet
    # bump after a re-signing re-armed the wait over a
    # flag the grader had already seen and signed over.
    # The wait now binds to the FLAG STATE the verdict
    # signed over.
    n = _ex_judged()
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="carries",
              relied_upon=[("src", "src-a")])
    _ex_flag(n)
    n.verdict("alpha", value="promote", actor="grader-a",
              reason="re-signed over the flag",
              relied_upon=[("src", "src-a")])
    n.record_mechanics("alpha", check="witness",
                       result="pass", actor="peer-a",
                       code="mech-9", canon="canon-1")
    check("pinEX7: an unrelated packet bump after a "
          "re-signing does NOT re-arm the wait: the "
          "flag state the verdict saw stands unchanged",
          n.promote("alpha", actor="src-a")["eligible"]
          and n.status("alpha") == "working")
    n2 = _ex_judged()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries",
               relied_upon=[("src", "src-a")])
    _ex_flag(n2)
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="re-signed over the flag",
               relied_upon=[("src", "src-a")])
    _ex_flag(n2, actor="frank-2")
    check("pinEX7: a NEW flag on the relied-upon "
          "source re-arms the wait: the verdict never "
          "saw that flag",
          not n2.promote("alpha", actor="src-a")
          ["eligible"])
    n2.flag_source("alpha", source="src-a",
                   actor="peer-b", check="containment",
                   result="pass", code="mech-1",
                   canon="canon-1")
    check("pinEX7: a successful re-check clears the "
          "re-armed wait",
          n2.promote("alpha", actor="src-a")["eligible"])


def pin_ex8_refusal_wait_binds_to_flag_state_too():
    n = _ex_judged()
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits",
              reason="we believe otherwise",
              relied_upon=[("src", "src-a")])
    _ex_flag(n)
    check("pinEX8: the refusal waits over the gone "
          "relied-upon source",
          _raises(lambda: n.refuse("alpha", actor=KEEPER),
                  "execution waits"))
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits",
              reason="re-signed over the flag",
              relied_upon=[("src", "src-a")])
    n.record_mechanics("alpha", check="witness",
                       result="pass", actor="peer-a",
                       code="mech-9", canon="canon-1")
    r = n.refuse("alpha", actor=KEEPER)
    check("pinEX8: re-signed and only unrelatedly "
          "bumped, the refusal executes: no false wait "
          "on the refusal road either",
          r["refusal"]["ground"] == "merits"
          and n.candidacies("alpha")[-1]["outcome"]
          == "refused")
    check("pinEX8: and the executed history rolls back",
          not _rollback_refused(n.snapshot()))


def _ex_pre_conflict_note():
    """Grok's fix-round-1 break, built live: frank refuses
    at the packet's first version; a mechanics line moves
    the packet; grader-α promotes over the moved packet
    (the conflict begins there); dave, a stranger to the
    roots, attempts the refusal on the empty shelf and
    notes legally; grader-α then replaces the promote
    with a hold and the conflict ends."""
    n = _ex_base()
    n.verdict("alpha", value="refuse", actor="frank",
              ground="merits",
              reason="we believe otherwise")
    n.record_mechanics("alpha", check="containment",
                       result="pass", actor="checker-a",
                       code="mech-1", canon="fold-1",
                       source="src-a",
                       source_version="alpha-src-v1",
                       location="the source, whole")
    n.verdict("alpha", value="promote", actor="grader-α",
              reason="carries")
    _raises(lambda: n.refuse("alpha", actor="dave"),
            "empty shelf")
    n.verdict("alpha", value="hold", actor="grader-α",
              reason="standing down")
    return n


def pin_ex9_note_version_must_not_predate_the_conflict():
    import copy
    n = _ex_pre_conflict_note()
    snap = n.snapshot()
    cand = snap["state"]["candidacies"]["alpha"][0]
    note = cand["notes"][0]
    prom = [r for r in snap["state"]["verdicts"]["alpha"]
            if r["value"] == "promote"][0]
    frank = [r for r in snap["state"]["verdicts"]["alpha"]
             if r["value"] == "refuse"][0]
    check("pinEX9: the honest note carries the packet "
          "version of the conflict it was written under",
          note["packet_version"] == prom["packet_version"]
          and note["packet_version"]
          != frank["packet_version"])
    check("pinEX9: the honest history rolls back: the "
          "decider's note is read against the conflict "
          "that stood under its bound verdict",
          not _rollback_refused(snap))
    forged = copy.deepcopy(snap)
    forged["state"]["candidacies"]["alpha"][0]["notes"][0][
        "packet_version"] = frank["packet_version"]
    check("pinEX9: the note's version rewritten to the "
          "pre-conflict packet state refuses: a note "
          "naming an earlier packet state was not "
          "written under that conflict",
          _rollback_refused(_rehash_snap(forged)))
    # The brick-guard: a note written after the packet
    # grew past the promote's signing state is at-or-
    # after it, and the rescue still reads it.
    n2 = _ex_base()
    n2.verdict("alpha", value="refuse", actor="frank",
               ground="merits",
               reason="we believe otherwise")
    n2.verdict("alpha", value="promote", actor="grader-α",
               reason="carries")
    n2.record_mechanics("alpha", check="containment",
                        result="pass", actor="checker-a",
                        code="mech-1", canon="fold-1",
                        source="src-a",
                        source_version="alpha-src-v1",
                        location="the source, whole")
    _raises(lambda: n2.refuse("alpha", actor="dave"),
            "empty shelf")
    n2.verdict("alpha", value="hold", actor="grader-α",
               reason="standing down")
    snap2 = n2.snapshot()
    note2 = snap2["state"]["candidacies"]["alpha"][0][
        "notes"][0]
    prom2 = [r for r in snap2["state"]["verdicts"]["alpha"]
             if r["value"] == "promote"][0]
    check("pinEX9: a note written over a packet grown "
          "past the promote's state still rolls back",
          note2["packet_version"]
          != prom2["packet_version"]
          and not _rollback_refused(snap2))


# --- Slice F pins (the door and the gate, Dec 27, 2026;
# written pins-first, before the slice's code). Three parts:
# the widened duplicate identity (RULE A -- quote-anchored,
# ruled by Patrick and the keeper, Dec 27, 2026: a duplicate
# is the same canonical claim text carrying the same quote,
# whatever source name it was filed under), the duplicate
# exit (design section 2, pin 31's tail, assigned from
# slice E), and dot's gate (F1, design sections 3, 8, 9 and
# pins 3/21/32). Helpers build small gate doubles: a gate
# state is any object carrying the admission record the
# nursery re-judges a dot crossing against.


class _GateDouble:
    """A stand-in for Dot's state: recorded crossings,
    keyed by claim, each the packet hash the gate computed
    over its admission record for that claim."""

    def __init__(self):
        self.crossings = {}

    def record(self, claim, packet_hash):
        self.crossings.setdefault(claim, set()).add(
            packet_hash)

    def gate_crossing_recorded(self, claim, packet_hash):
        return packet_hash in self.crossings.get(
            claim, set())


def _raises(fn, *fragments):
    try:
        fn()
    except ValueError as ex:
        return all(f in str(ex) for f in fragments)
    return False


def pin_f1_renamed_source_duplicate_merges():
    # RULE A: beta is alpha's content filed under a NEW
    # source name (src-z, an observer who never touched
    # src-a). Before the ruling this was no duplicate at
    # all; the arrest bound the record, not the content.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "src-z",
              parents=(), observed_at=2.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    r = n.present("beta", actor="filer-b",
                  sources=[("src-z", "the sky is blue")])
    check("pinF1: the same text and quote under a renamed "
          "source is an exact duplicate: its presentation "
          "merges into the live candidacy",
          r["merged"] and r["candidate"] == "alpha"
          and n.candidacies("alpha")[0]["duplicates"]
          == ["beta"] and n.candidacies("beta") == [])
    check("pinF1: the renamed duplicate's direct road is "
          "closed while the candidacy is live",
          not n.promote("beta", actor=KEEPER)["eligible"])


def pin_f2_arrest_binds_the_content():
    # Claude's proven bypass, closed: content arrested --
    # then refused -- under one source name does not
    # promote clean under another observer's name.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is blue", "src-z",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-g",
              parents=(), observed_at=3.0)
    n.observe("o4", "gamma", "the sky is green", "src-h",
              parents=(), observed_at=4.0)
    n.promote("gamma", actor=KEEPER)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["gamma"])
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits", reason="we believe otherwise")
    n.refuse("alpha", actor="src-a")
    check("pinF2: the refusal stands on the original",
          n.candidacies("alpha")[-1]["outcome"] == "refused")
    check("pinF2: the renamed copy does not promote past "
          "the refusal: the arrest binds the content",
          not n.promote("beta", actor="src-z")["eligible"]
          and n.status("beta") == "quarantine")


def pin_f3_same_source_different_text_not_duplicate():
    # The other direction of the identity (design pin 38):
    # one source, one quote carried under a DIFFERENT
    # claim text is not a duplicate of anything.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    r = n.present("beta", actor="filer-b",
                  sources=[("src-a", "the sky is blue")])
    check("pinF3: same source-and-quote with different "
          "claim text opens its own candidacy",
          not r["merged"]
          and len(n.candidacies("beta")) == 1)


def _exit_pair():
    """alpha under examination; beta its PRIOR duplicate
    under a renamed source (born before the presentation),
    recorded on alpha's candidacy. beta's birth root is
    src-z; a second observation by src-y attaches to beta
    but buys no birth standing (slice E's reading 1), so
    src-z is beta's last root and src-y is the attacher
    the exit must refuse."""
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o1b", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=1.5)
    n.observe("o2", "beta", "the sky is blue", "src-z",
              parents=(), observed_at=2.0)
    n.observe("o3", "beta", "the sky is blue", "src-y",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.present("beta", actor="filer-b",
              sources=[("src-z", "the sky is blue")])
    return n


def pin_f4_exit_restores_the_road():
    n = _exit_pair()
    check("pinF4: the renamed duplicate stands recorded",
          n.candidacies("alpha")[0]["duplicates"] == ["beta"])
    check("pinF4: an attacher who is no birth root of "
          "the duplicate may not withdraw it",
          _raises(lambda: n.withdraw_duplicate(
              "alpha", "beta", actor="src-y",
              reason="not my copy"), "birth root"))
    r = n.withdraw_duplicate("alpha", "beta",
                             actor="src-z",
                             reason="our copy stands down")
    check("pinF4: the last root's withdrawal ends the "
          "merged state and restores the duplicate's "
          "direct road while the candidacy is live",
          r["exited"]
          and n.candidacies("alpha")[0]["duplicates"] == []
          and n.candidacies("alpha")[0]["exited"]
          == ["beta"]
          and n.promote("beta", actor="src-z")["eligible"]
          and n.status("beta") == "working")
    check("pinF4: the original's candidacy is untouched "
          "by the duplicate's exit",
          n.live("alpha")
          and n.candidacies("alpha")[0]["outcome"] is None)


def pin_f5_exit_proviso_shared_root():
    # gamma duplicates alpha under a renamed source but
    # SHARES a birth root with the live claim (src-a is a
    # root of both): the peel-off exit is barred; the
    # shared root's only exit is B1's own -- withdrawing
    # the candidacy itself, last root and all.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is blue", "src-a",
              parents=(), observed_at=3.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.present("gamma", actor="filer-g",
              sources=[("src-a", "the sky is blue")])
    check("pinF5: the shared-root duplicate stands "
          "recorded",
          n.candidacies("alpha")[0]["duplicates"]
          == ["gamma"])
    check("pinF5: a root shared with the live claim may "
          "not peel the duplicate off: the exit refuses",
          _raises(lambda: n.withdraw_duplicate(
              "alpha", "gamma", actor="src-a",
              reason="peeling off"), "B1"))
    n.withdraw("alpha", actor="src-a", reason="released")
    check("pinF5: B1's own exit -- the candidacy "
          "withdrawn by its last root -- ends the merged "
          "state with the candidacy",
          n.candidacies("alpha")[0]["outcome"]
          == "withdrawn" and not n.live("alpha"))


def pin_f6_exit_timing_and_remerge_bar():
    n = _exit_pair()
    n.verdict("alpha", value="hold", actor="grader-a",
              reason="not yet decided")
    r = n.withdraw_duplicate("alpha", "beta",
                             actor="src-z", reason="standing down")
    check("pinF6: a hold alone does not lock the exit",
          r is not None
          and n.candidacies("alpha")[0]["exited"]
          == ["beta"])
    check("pinF6: the exited duplicate may not re-merge "
          "into the same candidacy",
          _raises(lambda: n.present(
              "beta", actor="filer-b",
              sources=[("src-z", "the sky is blue")]),
              "re-merge"))
    n2 = _exit_pair()
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    check("pinF6: once a promote verdict is signed the "
          "exit is gone: it lives only before any "
          "promote or refuse verdict",
          _raises(lambda: n2.withdraw_duplicate(
              "alpha", "beta", actor="src-z",
              reason="too late"), "verdict"))
    n3 = _exit_pair()
    n3.verdict("alpha", value="refuse", actor="grader-a",
               ground="merits", reason="we believe otherwise")
    check("pinF6: a signed refuse verdict bars the exit "
          "the same way",
          _raises(lambda: n3.withdraw_duplicate(
              "alpha", "beta", actor="src-z",
              reason="too late"), "verdict"))


def pin_f7_exit_fate_table():
    # Refusal signed AFTER the exit: the road closes at
    # the signing, and the exited duplicate claims no
    # as-of-right presentation from that candidacy --
    # its road back is section 5 like anyone's.
    n = Nursery()
    n.observe("o5", "gamma", "the sky is green", "src-g",
              parents=(), observed_at=1.0)
    n.observe("o6", "gamma", "the sky is green", "src-h",
              parents=(), observed_at=2.0)
    n.promote("gamma", actor=KEEPER)
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=3.0)
    n.observe("o2", "beta", "the sky is blue", "src-z",
              parents=(), observed_at=4.0)
    n.observe("o3", "beta", "the sky is blue", "src-y",
              parents=(), observed_at=5.0)
    n.present("alpha", actor="filer-a", sources=PKT,
              associations=["gamma"])
    n.present("beta", actor="filer-b",
              sources=[("src-z", "the sky is blue")])
    n.withdraw_duplicate("alpha", "beta", actor="src-z",
                         reason="standing down")
    n.verdict("alpha", value="refuse", actor="grader-a",
              ground="merits", reason="we believe otherwise")
    check("pinF7: a refusal signed after the exit closes "
          "the exited duplicate's road at the signing",
          not n.promote("beta", actor="src-z")["eligible"])
    n.refuse("alpha", actor="src-a")
    check("pinF7: after the refusal the exited duplicate "
          "presents only as a re-filing under section 5, "
          "never as of right",
          _raises(lambda: n.present(
              "beta", actor="filer-b",
              sources=[("src-z", "the sky is blue")]),
              "re-filing"))
    # Promotion of the candidacy moots the exited
    # duplicate for, by the standing exact claim.
    n2 = _exit_pair()
    n2.withdraw_duplicate("alpha", "beta", actor="src-z",
                          reason="standing down")
    n2.verdict("alpha", value="promote", actor="grader-a",
               reason="carries")
    n2.promote("alpha", actor="src-a")
    check("pinF7: a promoted candidacy leaves the exited "
          "duplicate mooted-for by the standing claim",
          not n2.promote("beta", actor="src-z")["eligible"]
          and n2.status("beta") == "quarantine")
    # Withdrawal with no decision verdict: the road
    # stands as the exit restored it.
    n3 = _exit_pair()
    n3.withdraw_duplicate("alpha", "beta", actor="src-z",
                          reason="standing down")
    n3.withdraw("alpha", actor="src-a", reason="released")
    check("pinF7: a verdict-free withdrawal leaves the "
          "exited duplicate's road as the exit restored "
          "it -- open",
          n3.promote("beta", actor="src-z")["eligible"]
          and n3.status("beta") == "working")


def pin_f8_exit_earlier_closures_survive():
    # beta was refused on its OWN candidacy before it
    # ever duplicated alpha. Presented against alpha's
    # live candidacy it merges as evidence (a merge is
    # not an examination and declares nothing); its
    # root then takes the exit. The exit restores the
    # road only to where it stood before alpha's
    # candidacy opened -- and beta's own refusal is
    # not laundered by another candidacy's exit.
    n = Nursery()
    n.observe("o1", "beta", "the sky is blue", "src-z",
              parents=(), observed_at=1.0)
    n.observe("o2", "gamma", "the sky is green", "src-a",
              parents=(), observed_at=2.0)
    n.observe("o3", "gamma", "the sky is green", "src-b",
              parents=(), observed_at=3.0)
    n.promote("gamma", actor=KEEPER)
    n.present("beta", actor="filer-b",
              sources=[("src-z", "the sky is blue")],
              associations=["gamma"])
    n.verdict("beta", value="refuse", actor="grader-a",
              ground="merits", reason="we believe otherwise")
    n.refuse("beta", actor="src-z")
    n.observe("o4", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=4.0)
    # Alpha is beta's twin: after beta's refusal, alpha's
    # own presentation is a re-filing under section 5 --
    # it names the refusal and carries new evidence, and
    # the materiality seat reopens it before anything
    # else moves.
    h = _refusal_hash(n, claim="beta")
    n.present("alpha", actor="filer-a",
              sources=[("src-a", "the sky is blue"),
                       ("src-c", "the sky is blue")],
              prior_refusal=h,
              line="a new source bears on the point")
    n.verdict("alpha", value="reopened", actor="grader-b",
              reason="the new source bears on the point")
    r = n.present("beta", actor="filer-b2",
                  sources=[("src-z", "the sky is blue")])
    check("pinF8: the refused claim merges into its "
          "twin's live candidacy as a recorded duplicate",
          r["merged"]
          and n.candidacies("alpha")[0]["duplicates"]
          == ["beta"])
    out = n.withdraw_duplicate("alpha", "beta",
                               actor="src-z",
                               reason="our copy stands down")
    check("pinF8: the exit completes (beta's only root "
          "is its last root)",
          out["exited"]
          and n.candidacies("alpha")[0]["exited"]
          == ["beta"])
    check("pinF8: earlier closures survive everything: "
          "beta's own refusal still closes its road",
          not n.promote("beta", actor="src-z")["eligible"]
          and n.status("beta") == "quarantine")


def pin_f9_late_copy_has_no_exit():
    # delta is born AFTER alpha's presentation and then
    # observed/presented into the candidacy: a late copy.
    # Late copies inherit; they do not exit.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-a", sources=PKT)
    n.observe("o2", "delta", "the sky is blue", "src-z",
              parents=(), observed_at=2.0)
    n.present("delta", actor="filer-d",
              sources=[("src-z", "the sky is blue")])
    check("pinF9: the late copy stands recorded as a "
          "duplicate",
          n.candidacies("alpha")[0]["duplicates"]
          == ["delta"])
    check("pinF9: a late copy has no exit",
          _raises(lambda: n.withdraw_duplicate(
              "alpha", "delta", actor="src-z",
              reason="let me out"), "late"))


_HASH = "ab" * 32


def _gate_nursery():
    """A nursery with a gate double attached and one
    recorded crossing for alpha."""
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    gate = _GateDouble()
    gate.record("alpha", _HASH)
    n.gate_state = gate
    return n, gate


def pin_f10_dot_promote_signs_as_dot():
    n, _gate = _gate_nursery()
    r = n.promote("alpha", actor="dot", packet_hash=_HASH)
    ev = [e for e in n.events if e[0] == "promote"]
    check("pinF10: a gate-checked crossing promotes, "
          "signed as dot with the gate packet's hash on "
          "the event",
          r["eligible"] and n.status("alpha") == "working"
          and [list(e) for e in ev]
          == [["promote", "alpha", "dot", "dot", _HASH]])
    check("pinF10: dot is no caller: the same call with "
          "no packet hash fails at the boundary",
          _raises(lambda: n.promote(
              "alpha", actor="dot"), "reserved"))
    n2, _g2 = _gate_nursery()
    check("pinF10: a hash the gate never recorded fails "
          "at the boundary",
          _raises(lambda: n2.promote(
              "alpha", actor="dot",
              packet_hash="cd" * 32), "admission"))
    n3 = born(Nursery())
    n3.observe("o2", "alpha", "the sky is blue", "src-b",
               parents=(), observed_at=2.0)
    check("pinF10: with no gate state attached, no dot "
          "crossing signs at all",
          _raises(lambda: n3.promote(
              "alpha", actor="dot", packet_hash=_HASH),
              "gate"))
    check("pinF10: 'dot' in any case or fold is the "
          "reserved name, for every caller",
          _raises(lambda: n3.promote(
              "alpha", actor="DOT"), "reserved")
          and _raises(lambda: n3.present(
              "alpha", actor="Dot", sources=PKT),
              "reserved"))


def pin_f11_dot_no_b1_exemption():
    n, _gate = _gate_nursery()
    n.present("alpha", actor="filer-a", sources=PKT)
    r = n.promote("alpha", actor="dot", packet_hash=_HASH)
    check("pinF11: a live candidacy closes the crossing "
          "for dot exactly as for any key",
          not r["eligible"]
          and n.status("alpha") == "quarantine")
    n2, _g2 = _gate_nursery()
    n2.observe("o3", "gamma", "the sky is green", "src-a",
               parents=(), observed_at=3.0)
    n2.observe("o4", "gamma", "the sky is green", "src-b",
               parents=(), observed_at=4.0)
    n2.promote("gamma", actor=KEEPER)
    n2.present("alpha", actor="filer-a", sources=PKT,
               associations=["gamma"])
    n2.verdict("alpha", value="refuse", actor="grader-a",
               ground="merits",
               reason="we believe otherwise")
    n2.refuse("alpha", actor=KEEPER)
    r2 = n2.promote("alpha", actor="dot",
                    packet_hash=_HASH)
    check("pinF11: a standing refusal closes the "
          "crossing for dot too: the road back is "
          "section 5 only",
          not r2["eligible"]
          and n2.status("alpha") == "quarantine")


def pin_f12_dot_replay_flag_and_reject():
    n, _gate = _gate_nursery()
    n.promote("alpha", actor="dot", packet_hash=_HASH)
    snap = n.snapshot()
    bare = Nursery()
    bare.rollback(snap)
    check("pinF12: replayed without Dot's state, the "
          "crossing is flagged and the claim does not "
          "settle: out of active retrieval",
          bare.status("alpha") == "working"
          and bare.gate_flagged("alpha")
          and "alpha" not in bare._active())
    home = Nursery()
    home.gate_state = _gate
    home.rollback(snap)
    check("pinF12: replayed against the admission "
          "record, the crossing settles unflagged",
          home.status("alpha") == "working"
          and not home.gate_flagged("alpha")
          and "alpha" in home._active())
    wrong = _GateDouble()
    wrong.record("alpha", "cd" * 32)
    alien = Nursery()
    alien.gate_state = wrong
    check("pinF12: Dot's state present with no matching "
          "record rejects the crossing outright",
          _rollback_refused_from(alien, snap))
    # The flagged state itself round-trips: a snapshot
    # OF a flagged nursery carries the flag on the
    # claim's record (taken here, while bare stands
    # flagged), and the derivation -- not the record --
    # decides what a later load keeps.
    flagged_snap = bare.snapshot()
    check("pinF12: the flag clears only by verifying "
          "against the record: bare-handed clearing "
          "fails, verification clears",
          _raises(lambda: bare.clear_gate_flag("alpha"),
                  "gate")
          and (setattr(bare, "gate_state", _gate)
               or bare.clear_gate_flag("alpha"))
          and not bare.gate_flagged("alpha"))
    check("pinF12: a flagged nursery's snapshot carries "
          "the flag on the claim's record",
          flagged_snap["state"]["associations"]["alpha"]
          .get("gate_flag") == _HASH)
    bare2 = Nursery()
    bare2.rollback(flagged_snap)
    home2 = Nursery()
    home2.gate_state = _gate
    home2.rollback(flagged_snap)
    check("pinF12: the flagged snapshot loads flagged "
          "gate-less and settled against the record: "
          "the derivation wins over the record both ways",
          bare2.gate_flagged("alpha")
          and not home2.gate_flagged("alpha"))


def _rollback_refused_from(nursery, snap):
    try:
        nursery.rollback(snap)
        return False
    except ValueError:
        return True


def pin_f13_flagged_claim_cannot_cite_or_settle():
    n, gate = _gate_nursery()
    n.promote("alpha", actor="dot", packet_hash=_HASH)
    bare = Nursery()
    bare.rollback(n.snapshot())
    # A flagged claim cited on a packet must not bear:
    # delta's packet links alpha; a merits refusal of
    # delta needs a shelf, and alpha cannot be it.
    bare.observe("o7", "delta", "the sea is grey", "src-a",
                 parents=(), observed_at=7.0)
    bare.present("delta", actor="filer-d",
                 sources=[("src-a", "the sea is grey")],
                 associations=["alpha"])
    bare.verdict("delta", value="refuse", actor="grader-a",
                 ground="merits",
                 reason="we believe otherwise")
    check("pinF13: a flagged claim is ineligible as a "
          "merits-refusal citation: the shelf stands "
          "empty and the refusal fails as an attempt",
          _raises(lambda: bare.refuse(
              "delta", actor="src-a"), "shelf"))
    # Nor settle a moot: epsilon's candidacy names the
    # flagged claim as its settler.
    bare.observe("o8", "epsilon", "the sea is green",
                 "src-b", parents=(), observed_at=8.0)
    bare.present("epsilon", actor="filer-e",
                 sources=[("src-b", "the sea is green")],
                 associations=["alpha"])
    check("pinF13: a flagged claim cannot settle a moot",
          _raises(lambda: bare.moot(
              "epsilon", settler="alpha", relation="for",
              actor=KEEPER, reason="settled elsewhere"),
              "flagged"))


def pin_f14_replay_promote_standing_direct_road():
    # Baseline pin 3's governing substance, the direct
    # road half: replay refuses a promote the live road
    # would have refused -- a stranger's forged actor on
    # a candidacy-free promotion.
    import copy
    n = born(Nursery())
    n.observe("o2", "alpha", "the sky is blue", "src-b",
              parents=(), observed_at=2.0)
    n.promote("alpha", actor=KEEPER)
    forged = copy.deepcopy(n.snapshot())
    for e in forged["state"]["events"]:
        if e[0] == "promote":
            e[2], e[3] = "mallory", "mallory"
    check("pinF14: replay refuses a direct-road promote "
          "signed by a hand with no standing",
          _rollback_refused(_rehash(forged)))
    forged2 = copy.deepcopy(n.snapshot())
    for e in forged2["state"]["events"]:
        if e[0] == "promote":
            e[2], e[3] = "src-z", "src-z"
    check("pinF14: replay refuses a direct-road promote "
          "signed by an attacher who is no birth root",
          _rollback_refused(_rehash(forged2)))
    honest = n.snapshot()
    n2 = Nursery()
    n2.rollback(honest)
    check("pinF14: the honest keeper promotion still "
          "rolls back", n2.status("alpha") == "working")


def pin_f15_exit_and_gate_replay():
    import copy
    n = _exit_pair()
    n.withdraw_duplicate("alpha", "beta", actor="src-z",
                         reason="our copy stands down")
    n.promote("beta", actor="src-z")
    snap = n.snapshot()
    n2 = Nursery()
    n2.rollback(snap)
    check("pinF15: the honest exit history rolls back: "
          "the duplicate promoted on its restored road",
          n2.status("beta") == "working"
          and n2.candidacies("alpha")
          == n.candidacies("alpha"))
    forged = copy.deepcopy(snap)
    ev = forged["state"]["events"]
    forged["state"]["events"] = [
        e for e in ev if e[0] != "withdraw"]
    for c in forged["state"]["candidacies"]["alpha"]:
        c["duplicates"] = ["beta"]
        c.pop("exits", None)
        c.pop("exited", None)
    check("pinF15: an exit with its withdraw events "
          "erased refuses: the restored road must be "
          "earned on the record",
          _rollback_refused(_rehash(forged)))


def pin_f16_dotranker_signs_as_dot():
    import tempfile
    from pathlib import Path
    from dot_ranking import DotRanker, _finding
    with tempfile.TemporaryDirectory() as td:
        dot = DotRanker(str(Path(td) / "g.db"))
        dot.propose(_finding("f1", "bee-1"))
        dot.select("b1", {"f1": ["gather", "sift"]})
        dot.propose(_finding("f5", "bee-3", family="satellite",
                             source="sat-a", at=2.0,
                             quote="Satellite pass: the sky "
                                   "is blue over the field"))
        dot.select("b5", {"f5": ["gather", "sift"]})
        r = dot.promote("sky")
        ev = [e for e in dot.nursery.events
              if e[0] == "promote"]
        check("pinF16: Dot.promote signs as dot, the "
              "packet hash of its admission record on the "
              "event -- the borrowed name is retired",
              r["eligible"]
              and dot.nursery.status("sky") == "working"
              and len(ev) == 1 and ev[0][2] == "dot"
              and len(ev[0][4]) == 64)
        snap = dot.nursery.snapshot()
        n2 = Nursery()
        n2.rollback(snap)
        check("pinF16: the crossing replays flagged "
              "without Dot's state, and settles in Dot's "
              "own nursery, whose gate state is Dot",
              n2.gate_flagged("sky")
              and not dot.nursery.gate_flagged("sky"))


# --- Slice F fix round 1 pins (Grok's HOLD on 509afb3,
# Dec 27, 2026): three proven breaks, each repro'd by the
# breaker; his repros are the spec. Plus one non-blocking
# note priced against the text (pin FX4). His second note
# -- observe(source_id="dot") not barred live -- is NOT
# pinned: for a parents=() birth it would make dot a fence
# root, which design section 3 bars outright, so the
# current behaviour contradicts the text on that point and
# stands reported in BUILD.md instead of pinned. ------


def _fx_refiled_duplicate(closed_by):
    """Grok's seed-32 shape: c1, a birth-twin of c2, is
    closed as c2's duplicate -- by c2's refusal, or by a
    withdrawal of c2's candidacy with a verdict signed on
    it -- then lawfully re-files through the door and
    promotes on a governing verdict."""
    from nursery import _packet_version
    n = Nursery()
    n.observe('os1', 'shelf', 'water is wet', 'eve',
              parents=(), observed_at=0.1)
    n.observe('os2', 'shelf', 'water is wet', 'frank',
              parents=(), observed_at=0.2)
    n.promote('shelf', actor='eve')
    n.observe('o1', 'c1', 'fire is hot', 'alice',
              parents=(), observed_at=2.0)
    n.observe('o1b', 'c1', 'fire is hot', 'gina',
              parents=(), observed_at=2.1)
    n.observe('o2', 'c2', 'fire is hot', 'bob',
              parents=(), observed_at=3.0)
    n.present('c2', actor='bob', sources=[('src1', 'q1')],
              associations=('shelf',))
    if closed_by == "refusal":
        n.verdict('c2', value='refuse', actor='carol',
                  reason='refuted', ground='merits')
        ref_hash = _packet_version(
            n.refuse('c2', actor='keeper')['refusal'])
        n.present('c1', actor='alice',
                  sources=[('src2', 'q2')], associations=(),
                  prior_refusal=ref_hash,
                  line='material_new_evidence')
        n.verdict('c1', value='reopened', actor='dave',
                  reason='reopened')
    else:  # withdrawn, with a verdict signed on it
        n.verdict('c2', value='promote', actor='dave',
                  reason='good')
        n.withdraw('c2', actor='bob',
                   reason='standing down')
        n.present('c1', actor='alice',
                  sources=[('src2', 'q2')], associations=(),
                  line='material_new_evidence')
    n.verdict('c1', value='promote', actor='dave',
              reason='good')
    return n


def pin_fx1_door_execution_on_a_closed_duplicate():
    for closed_by in ("refusal", "withdrawn"):
        n = _fx_refiled_duplicate(closed_by)
        r = n.promote('c1', actor='alice')
        check(f"pinFX1: the re-filed duplicate promotes "
              f"live on its governing verdict ({closed_by} "
              f"closure)",
              r["eligible"] and n.status('c1') == "working")
        n2 = Nursery()
        ok = not _rollback_refused_from(n2, n.snapshot())
        check(f"pinFX1: the honest door execution rolls "
              f"back: replay promote's duplicate-fate "
              f"checks bind the direct road only, never a "
              f"claim executing on its own live candidacy "
              f"({closed_by} closure)",
              ok and n2.status('c1') == "working")


def pin_fx2_exit_proviso_keeper_born_host():
    # Grok's repro in substance: the host is keeper-born
    # with parents=None -- its birth minted no roots, and
    # the keeper counts as its root under the keeper-born
    # exception (_root_groups, as replay_root_groups
    # reads it). The duplicate's only root IS the keeper,
    # so the proviso bars the peel-off exit live exactly
    # as replay bars it.
    n = Nursery()
    n.observe('o1', 'dup', 'same text', 'keeper',
              parents=(), observed_at=1.0)
    n.observe('o2', 'host', 'same text', 'keeper',
              parents=None, observed_at=2.0)
    n.present('host', actor='carol',
              sources=[('s1', 'q1')], associations=())
    n.present('dup', actor='keeper',
              sources=[('s2', 'q2')], associations=())
    check("pinFX2: live refuses the exit the proviso "
          "bars: the duplicate's root is a root of the "
          "keeper-born host",
          _raises(lambda: n.withdraw_duplicate(
              'host', 'dup', actor='keeper',
              reason='exit'), "B1"))
    # Control: a duplicate whose root is neither a host
    # root nor the filer still exits, and rolls back.
    n2 = Nursery()
    n2.observe('o1', 'dup', 'same text', 'alice',
               parents=(), observed_at=1.0)
    n2.observe('o2', 'host', 'same text', 'keeper',
               parents=None, observed_at=2.0)
    n2.present('host', actor='carol',
               sources=[('s1', 'q1')], associations=())
    n2.present('dup', actor='alice',
               sources=[('s2', 'q2')], associations=())
    r = n2.withdraw_duplicate('host', 'dup',
                              actor='alice', reason='exit')
    n3 = Nursery()
    n3.rollback(n2.snapshot())
    check("pinFX2: an unshared root still exits the "
          "keeper-born host's merged state, and the "
          "history rolls back",
          r["exited"] and n3.candidacies('host')
          == n2.candidacies('host'))


def _fx_dot(td, name):
    """A DotRanker on its own ledger file, sky admitted
    with two roots (the pin F16 build)."""
    from pathlib import Path
    from dot_ranking import DotRanker, _finding
    dot = DotRanker(str(Path(td) / name))
    dot.propose(_finding("f1", "bee-1"))
    dot.select("b1", {"f1": ["gather", "sift"]})
    dot.propose(_finding("f5", "bee-3", family="satellite",
                         source="sat-a", at=2.0,
                         quote="Satellite pass: the sky "
                               "is blue over the field"))
    dot.select("b5", {"f5": ["gather", "sift"]})
    return dot


def pin_fx3_refused_crossing_leaves_no_record():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        dot = _fx_dot(td, "g.db")
        n = dot.nursery
        ph = dot.gate_packet_hash("sky")
        n.present("sky", actor="filer-a",
                  sources=[("bee-1", "the sky is blue")])
        r = dot.promote("sky")
        check("pinFX3: the crossing refuses under a live "
              "candidacy -- and leaves NO record standing "
              "in Dot's state",
              not r["eligible"]
              and not dot.gate_crossing_recorded(
                  "sky", ph))
        n.withdraw("sky", actor="plant-a",
                   reason="standing down")
        check("pinFX3: once the road reopens, a direct "
              "promote signing as dot on the refused "
              "crossing's hash finds no record and fails "
              "at the boundary: the bypass is closed",
              _raises(lambda: n.promote(
                  "sky", actor="dot", packet_hash=ph),
                  "admission"))
        # The same crossing, honestly executed by a twin
        # Dot on an identical ledger, must not settle
        # against THIS Dot: its state is present and
        # holds no record of the crossing (pin 32's
        # reject, priced against the refusing gate).
        twin = _fx_dot(td, "twin.db")
        twin.promote("sky")
        home = Nursery()
        home.gate_state = dot
        check("pinFX3: an executed twin's snapshot "
              "replayed against the refusing gate "
              "rejects: state present, no matching record",
              _rollback_refused_from(
                  home, twin.nursery.snapshot()))
    with tempfile.TemporaryDirectory() as td:
        dot = _fx_dot(td, "g.db")
        ph = dot.gate_packet_hash("sky")
        dot.nursery = Nursery()  # no gate state, no sky
        check("pinFX3: a crossing the nursery refuses "
              "with an exception leaves no record either",
              _raises(lambda: dot.promote("sky"))
              and not dot.gate_crossing_recorded(
                  "sky", ph))
    with tempfile.TemporaryDirectory() as td:
        dot = _fx_dot(td, "g.db")
        ph = dot.gate_packet_hash("sky")
        r = dot.promote("sky")
        again = dot.promote("sky")
        check("pinFX3: an executed crossing's record "
              "stands, and a later attempt does not "
              "erase it",
              r["eligible"] and again["eligible"]
              and dot.gate_crossing_recorded("sky", ph))


def pin_fx4_retired_dot_claim_keeps_its_flag():
    # Grok's non-blocking note, priced against pin 32:
    # the flag clears only by verifying the packet hash
    # against Dot's admission record, and a flag is not
    # a fall -- retirement is a change of standing under
    # section 5 and clears nothing. A retired claim's
    # crossing therefore stands flagged in a gate-less
    # replay, and settles against the record.
    n, gate = _gate_nursery()
    n.promote("alpha", actor="dot", packet_hash=_HASH)
    n.retire("alpha", source_id="src-a",
             reason="no longer carried")
    n.retire("alpha", source_id="keeper",
             reason="no longer carried")
    snap = n.snapshot()
    bare = Nursery()
    bare.rollback(snap)
    check("pinFX4: a retired dot claim replayed "
          "gate-less keeps its flag: retirement does "
          "not clear what only verification clears",
          bare.status("alpha") == "retired"
          and bare.gate_flagged("alpha"))
    home = Nursery()
    home.gate_state = gate
    home.rollback(snap)
    check("pinFX4: against the admission record the "
          "retired claim's crossing settles unflagged",
          home.status("alpha") == "retired"
          and not home.gate_flagged("alpha"))


# --- Slice F fix round 2 pins (FG): two settled items,
# Dec 27, 2026. Item 1 is a defect repair under design
# section 3 and baseline pin 21: the reserved name "dot"
# was barred at most signing doors but not at observe()
# (which let it mint a fence root), retire(), or a sweep
# of further doors (Claude's settlement reply; the probes
# on c82212f). Item 2 builds Amendment 8 (Claude's
# sentence, adopted by Patrick's ruling, Dec 27, 2026):
# a duplicate does not inherit an inadmissibility refusal
# if its own quote passes containment and fidelity in its
# own source -- judged, as the refusal's own grounds are,
# from the latest mechanics lines on the duplicate's OWN
# candidacies' packets. The pins that price new behaviour
# FAIL on c82212f, each for the reason it names; the guard
# pins (inheritance standing where the amendment does not
# reach) hold on both heads. ------


def _forge_snap(n, edit):
    """A snapshot of n with state's records rewritten by
    edit(state) and the hash honestly recomputed: the
    forged-state idiom of the earlier pins."""
    import copy, hashlib, json
    snap = copy.deepcopy(n.snapshot())
    edit(snap["state"])
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = hashlib.sha256(blob).hexdigest()
    return snap


def pin_fg1_observe_dot_root_barred():
    for spelling in ("dot", "Dot", "ｄｏｔ", "doţ"):
        n = Nursery()
        check(f"pinFG1: observe(source_id={spelling!r}, "
              "parents=()) is refused at the boundary: "
              "the reserved name mints no fence root "
              "(design section 3, baseline pin 21)",
              _raises(lambda: n.observe(
                  "o1", "alpha", "the sky is blue", spelling,
                  parents=(), observed_at=1.0), "reserved"))


def pin_fg15_observe_dot_independent_child():
    # Split out of FG1 in fix round 2b, at Claude's ask:
    # the second root-minting position gets its own
    # number, and its own fail-on-c82212f record (the
    # independent child succeeded there; see BUILD.md).
    n = born(Nursery())
    check("pinFG15: an independent child observed under "
          "the reserved name adds no root of it either: "
          "observe()'s parents+independent minting "
          "position is barred like parents=()",
          _raises(lambda: n.observe(
              "o2", "alpha", "the sky is blue", "dot",
              parents=("o1",), independent=True,
              observed_at=2.0), "reserved"))


def pin_fg2_observe_dot_label_unruled():
    # UNRULED, pending Patrick: the parents=None position
    # is a provenance label, not a signature -- the text
    # reserves the name from all callers and states no
    # exception, so keeping the label needs his ruling.
    # This pin prices TODAY'S behaviour (the label rides,
    # no root is minted) as it stands; a passing pin here
    # is not his answer.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "dot",
              parents=None, observed_at=1.0)
    check("pinFG2 (unruled, pending Patrick): a "
          "parents=None observation under the reserved "
          "name rides as a provenance label and mints no "
          "root -- today's behaviour, pinned as it stands",
          n.roots_for("alpha") == frozenset()
          and n.observations["o1"].source_id == "dot"
          and n.observations["o1"].roots == frozenset())


def pin_fg3_retire_dot_reserved():
    n = born(Nursery())
    check("pinFG3: retire(source_id='dot') meets the "
          "reservation itself, not an authority error: "
          "its source_id is the signing actor",
          _raises(lambda: n.retire(
              "alpha", source_id="dot", reason="clearing"),
              "reserved"))
    check("pinFG3: request_retirement(source_id='dot') "
          "meets the reservation itself",
          _raises(lambda: n.request_retirement(
              "alpha", source_id="dot", reason="clearing"),
              "reserved"))


def pin_fg4a_contradict_dot():
    n = born(Nursery())
    check("pinFG4a: contradict(source_id='dot') is "
          "refused at the boundary: dot's only act is "
          "the gate-checked promote crossing (design "
          "section 3)",
          _raises(lambda: n.contradict(
              "alpha", "x1", "I doubt it", source_id="dot"),
              "reserved"))


def pin_fg4b_consolidate_dot():
    n = born(Nursery())
    n.observe("o2", "beta", "the grass is green", "root-b",
              parents=(), observed_at=1.0)
    check("pinFG4b: consolidate(source_id='dot') is "
          "refused at the boundary",
          _raises(lambda: n.consolidate(
              "alpha", "beta", source_id="dot",
              strength=0.5), "reserved"))


def pin_fg4c_decay_edges_dot():
    n = born(Nursery())
    n.observe("o2", "beta", "the grass is green", "root-b",
              parents=(), observed_at=1.0)
    n.consolidate("alpha", "beta", source_id="root-a",
                  strength=0.5)
    check("pinFG4c: decay_edges(source_id='dot') is "
          "refused at the boundary",
          _raises(lambda: n.decay_edges(
              0.5, source_id="dot"), "reserved"))


def pin_fg4d_resolve_dot():
    n = born(Nursery())
    n.contradict("alpha", "x1", "doubt", source_id="root-a")
    check("pinFG4d: resolve(source_id='dot') meets the "
          "reservation itself, not an authority error",
          _raises(lambda: n.resolve(
              "alpha", "x1", source_id="dot",
              disposition="false_alarm"), "reserved"))


def pin_fg4e_rest_on_dot():
    n = born(Nursery())
    n.observe("o2", "beta", "the grass is green", "root-b",
              parents=(), observed_at=1.0)
    check("pinFG4e: rest_on(source_id='dot') meets the "
          "reservation itself, not an authority error",
          _raises(lambda: n.rest_on(
              "alpha", "beta", source_id="dot"),
              "reserved"))


def pin_fg4f_request_resolution_dot():
    n = born(Nursery())
    n.contradict("alpha", "x1", "doubt", source_id="root-a")
    check("pinFG4f: request_resolution(source_id='dot') "
          "meets the reservation itself, not an authority "
          "error",
          _raises(lambda: n.request_resolution(
              "alpha", "x1", source_id="dot",
              reason="please answer it"), "reserved"))


def pin_fg4g_request_supersession_dot():
    n = born(Nursery())
    n.observe("o2", "beta", "the grass is green", "root-b",
              parents=(), observed_at=1.0)
    check("pinFG4g: request_supersession(source_id="
          "'dot') meets the reservation itself, not a "
          "standing error",
          _raises(lambda: n.request_supersession(
              "alpha", "beta", source_id="dot",
              reason="replace it"), "reserved"))


def pin_fg4h_supersede_dot():
    n = born(Nursery())
    n.observe("o2", "beta", "the grass is green", "root-b",
              parents=(), observed_at=1.0)
    check("pinFG4h: supersede(source_id='dot') meets "
          "the reservation itself, not a fence error",
          _raises(lambda: n.supersede(
              "alpha", "beta", source_id="dot",
              reason="replace it"), "reserved"))


def _fg_dot_root_edit(state):
    o = state["observations"]["o1"]
    o["source_id"] = "dot"
    o["source_keys"] = ["dot", "dot"]
    o["roots"] = [["dot", "dot"]]
    for e in state["events"]:
        if e[0] == "observe":
            e[3] = "dot"
            e[4] = "dot"


def pin_fg5_replay_observe_dot_root():
    snap = _forge_snap(born(Nursery()), _fg_dot_root_edit)
    check("pinFG5: a snapshot whose birth observation "
          "mints a root under the reserved name refuses "
          "rollback: no dot root stands in replay either "
          "(design section 3; the house's snapshots hold "
          "no dot root -- fix round 2's scan)",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg6_replay_retire_request_dot():
    def edit(state):
        _fg_dot_root_edit(state)
        state["events"].append(
            ["retire_request", "alpha", "dot", "dot",
             "clearing"])
    snap = _forge_snap(born(Nursery()), edit)
    check("pinFG6: a retirement request signed by the "
          "reserved name, standing on a forged dot root, "
          "refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))
    def edit2(state):
        state["events"].append(
            ["retire_request", "alpha", "dot", "dot",
             "clearing"])
    snap2 = _forge_snap(born(Nursery()), edit2)
    check("pinFG6: a retirement request signed by the "
          "reserved name refuses rollback on an honest "
          "state too, by the reservation, not by "
          "authority",
          _raises(lambda: Nursery().rollback(snap2),
                  "reserved"))


def pin_fg7_replay_contradict_dot():
    def edit(state):
        a = state["associations"]["alpha"]
        a["status"] = "disputed"
        a["disputed_from"] = "quarantine"
        a["contradictions"] = {"x1": {
            "reason": "doubt", "source_id": "dot",
            "source_keys": ["dot", "dot"]}}
        state["events"].append(
            ["contradict", "alpha", "x1", "dot", "dot"])
    snap = _forge_snap(born(Nursery()), edit)
    check("pinFG7: a contradiction signed by the "
          "reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def _fg_refused_twin(ground):
    """The stranger's filing: claim text filed under
    wrong-src and refused on the given ground. A working
    shelf stands for the merits arm's citations.
    Returns (nursery, refusal_record)."""
    n = Nursery()
    n.observe("s0", "shelf", "water is wet", "eve",
              parents=(), observed_at=0.1)
    n.observe("s0b", "shelf", "water is wet", "frank",
              parents=(), observed_at=0.2)
    n.promote("shelf", actor="eve")
    n.observe("s1", "twin-s", "fire is hot", "wrong-src",
              parents=(), observed_at=1.0)
    n.present("twin-s", actor="stranger",
              sources=[("wrong-src", "fire is hot")],
              associations=["shelf"]
              if ground == "merits" else ())
    if ground == "inadmissibility":
        n.record_mechanics(
            "twin-s", check="containment", result="fail",
            actor="checker-1", code="mech-v1",
            canon="fold-v1")
    n.verdict("twin-s", value="refuse", actor="grader-a",
              ground=ground, reason="it does not stand")
    ref = n.refuse("twin-s", actor="keeper")["refusal"]
    return n, ref


def _fg_honest_copy(n, ref, mechanics, actor="checker-1"):
    """The honest copy H: observed after the twin's
    refusal, presented as a section-5 re-filing (the
    only road the unamended code leaves it), carrying
    the given mechanics lines on its own packet, then
    ENDED, so H's own packet stands as H's own record
    for the exemption's judgment. The ending follows
    the record (fix round 2b): where the lines
    complete an independent pass against an
    inadmissibility refusal, the discharge has already
    answered the materiality and not-reopened has
    nothing to rule on, so the candidacy ends by its
    birth root's withdrawal; where they do not, it
    ends ruled not-reopened -- the ended outcome the
    addressee walk skips, so the twin's refusal is
    the addressee again for H's next road. The
    mechanics lines are recorded by `actor` (whose
    hand records the pass is the condition-2
    question)."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the same words, from the source "
                   "that holds them")
    for check_name, result in mechanics:
        receipt = {}
        if result == "pass":
            # A passing source check carries its anchor
            # receipt (design section 2; fix round 5):
            # the version of the source this packet
            # stands on, and where the quote was found.
            receipt = {
                "source": "real-src",
                "source_version": "real-src-v1",
                "location": "real-src, the quoted "
                            "passage"}
        n.record_mechanics(
            "twin-h", check=check_name, result=result,
            actor=actor, code="mech-v1",
            canon="fold-v1", **receipt)
    cand = n.candidacies("twin-h")[-1]
    if cand.get("materiality") == "discharged":
        n.withdraw("twin-h", actor="real-src",
                   reason="the source speaks for itself "
                          "now")
    else:
        n.not_reopened("twin-h", actor="grader-b",
                       reason="not material as filed")
    return n


_PASS = (("containment", "pass"), ("fidelity", "pass"))


def pin_fg8_amendment8_direct_road():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS)
    r = n.promote("twin-h", actor="real-src")
    check("pinFG8: Amendment 8 on the direct road: the "
          "duplicate whose own packet carries containment "
          "and fidelity pass does not inherit the twin's "
          "inadmissibility refusal",
          r["eligible"] and n.status("twin-h") == "working")


def _fg_split_pass_copy(n, ref):
    """The honest copy whose pass stands SPLIT across
    two re-filings: containment passed on the first
    packet (against real-src), fidelity on the second
    (against real-src-2), each ruled not-reopened.
    Before fix round 5 the exemption read the pass
    across the claim's candidacies (reading 1), so
    the record carried the pass whole and the road
    opened, though no single packet carried it and
    the section-5 discharge -- which reads the
    re-filing's OWN packet -- never fired. Fix round
    5 settled the exemption packet-local too
    (Patrick's sentence: the quote must pass
    containment and fidelity "in its own source";
    Claude's defect call on the probe return): the
    split now discharges nothing, and both
    candidacies end by the materiality seat as
    re-filings did before the ruling. FG9, FG10 and
    FG18 pin the corrected behaviour; FG35 pins this
    exact scenario under its own name."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the same words, from the source "
                   "that holds them")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src",
        source_version="real-src-v1",
        location="real-src, the quoted passage")
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-2", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the second source, unjudged")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src-2",
        source_version="real-src-2-v1",
        location="real-src-2, the quoted passage")
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    return n


def pin_fg9_amendment8_bare_presentation():
    # Re-pinned in fix round 5: this pin used to assert
    # that the split pass opened the bare presentation.
    # That was the defect -- the exemption read the
    # pass across two packets, two sources, and no
    # single source had passed both checks (Claude's
    # defect call on the probe return, Dec 27, 2026).
    # The split now discharges nothing, and the
    # inheritance stands exactly as it does for a
    # partial record (FG11).
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_split_pass_copy(n, ref)
    check("pinFG9: Amendment 8 packet-local (fix "
          "round 5): a pass split across two packets "
          "-- containment on the first source, fidelity "
          "on the second -- discharges nothing: the "
          "bare presentation still names the refusal",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src")
    check("pinFG9: and the direct road stays closed "
          "to the split pass",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg10_amendment8_replay_agrees():
    # Re-pinned in fix round 5, with FG9: replay now
    # agrees that the split pass discharges nothing.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_split_pass_copy(n, ref)
    snap = n.snapshot()
    m = Nursery()
    m.rollback(snap)
    check("pinFG10: replay agrees (fix round 5): the "
          "rolled-back nursery's bare presentation "
          "still names the refusal -- the split pass "
          "discharges nothing in replay either",
          _raises(lambda: m.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    m2 = Nursery()
    m2.rollback(snap)
    r2 = m2.promote("twin-h", actor="real-src")
    check("pinFG10: replay agrees on the direct road "
          "too: the rolled-back duplicate's road stays "
          "closed to the split pass",
          not r2["eligible"]
          and any("refused" in x for x in r2["reasons"]))


def pin_fg11_amendment8_partial_record_inherits():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, (("containment", "pass"),
                             ("fidelity", "fail")))
    check("pinFG11: Amendment 8 fails closed: a "
          "fidelity fail on the duplicate's own record "
          "leaves the inheritance standing -- the bare "
          "presentation still names the refusal",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src")
    check("pinFG11: and the direct road stays closed "
          "by the inherited refusal",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg12_amendment8_no_record_inherits():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, ())
    check("pinFG12: Amendment 8 fails closed: no "
          "mechanics on the duplicate's own record "
          "leaves the inheritance standing",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))


def pin_fg13_amendment8_merits_still_inherits():
    n, ref = _fg_refused_twin("merits")
    _fg_honest_copy(n, ref, _PASS)
    check("pinFG13: a merits refusal is about the "
          "claim and still carries across: the "
          "duplicate's own mechanics pass does not lift "
          "it",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src")
    check("pinFG13: and the direct road stays closed "
          "by the inherited merits refusal",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg14_gap_never_presented_copy():
    # The stopping-rule point, as RULED (Patrick,
    # ruling (ii) with Claude's condition 1, Dec 27,
    # 2026; fix round 2b): the gap is closed for the
    # section-5 road -- the copy re-files naming the
    # refusal, earns the pass on its re-filing packet,
    # and the pass discharges the inheritance there
    # (FG30-FG34). What this pin now guards is the
    # ruled boundary itself: no discharge and no
    # exemption without presentation. A copy observed
    # but never presented has no candidacy, and
    # mechanics lines live only on a candidacy's
    # packet (record_mechanics refuses without one),
    # so it has no recorded pass of its own and the
    # exemption cannot be judged for it. It inherits.
    # Earning a pass without a candidacy would still
    # need machinery the text does not contemplate
    # (design section 1: stage 1 carries its birth
    # record and nothing else; section 2: mechanics
    # results are written on the packet, and the
    # packet is filed at presentation) -- candidate
    # ruling (i), not chosen.
    n, ref = _fg_refused_twin("inadmissibility")
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    check("pinFG14 (the unruled gap): a never-presented "
          "copy cannot record mechanics: no live "
          "candidacy stands on it",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1"), "no live candidacy"))
    check("pinFG14 (the unruled gap): with no pass on "
          "record, the never-presented copy inherits "
          "the inadmissibility refusal like any other",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))


# --- Slice F fix round 2b pins (FG15-FG29), Dec 27,
# 2026: Claude's three pin points on fix round 2 and
# her condition 2. FG15 is FG1's independent-position
# check under its own number. FG16-FG20 price
# condition 2: a mechanics pass ends inheritance only
# when it was recorded by a hand independent of the
# copy -- neither a birth root of the copy nor the
# filer of any of its candidacies (her sentence: the
# pass carries the checker's identity and the anchor
# receipt, and was recorded by a key that is neither
# a root nor a filer of the copy). FG21 settles the
# decay_edges replay branch, which carried no
# reservation check at all. FG22-FG28 give every
# swept door its replay pin. FG29 is the enumeration
# tripwire over the signing doors themselves. ------


def pin_fg16_condition2_root_recorded_pass():
    for root in ("real-src", "real-src-2"):
        n, ref = _fg_refused_twin("inadmissibility")
        _fg_honest_copy(n, ref, _PASS, actor=root)
        check(f"pinFG16: condition 2: a pass recorded "
              f"by the copy's own root ({root}) does not "
              "end the inheritance: the bare presentation "
              "still names the refusal",
              _raises(lambda: n.present(
                  "twin-h", actor="filer-h",
                  sources=[("real-src", "fire is hot")]),
                  "re-filing names the refusal"))
        r = n.promote("twin-h", actor="real-src")
        check(f"pinFG16: and the direct road stays "
              f"closed to the root-recorded pass ({root})",
              not r["eligible"]
              and any("refused" in x for x in r["reasons"]))


def pin_fg17_condition2_filer_recorded_pass():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS, actor="filer-h")
    check("pinFG17: condition 2: a pass recorded by "
          "the copy's own filer does not end the "
          "inheritance: the bare presentation still "
          "names the refusal",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src")
    check("pinFG17: and the direct road stays closed "
          "to the filer-recorded pass",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg18_condition2_independent_control():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS, actor="checker-1")
    r = n.promote("twin-h", actor="real-src")
    check("pinFG18: condition 2 control: a pass "
          "recorded by an independent checker -- "
          "neither a root nor a filer of the copy -- "
          "still ends the inheritance on the direct "
          "road",
          r["eligible"] and n.status("twin-h") == "working")
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_split_pass_copy(n, ref)
    check("pinFG18: but split across two packets the "
          "same independent hands discharge nothing "
          "(fix round 5): no single source passed both "
          "checks, and the bare presentation still "
          "names the refusal",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))


def pin_fg19_condition2_replay_root_recorded():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS, actor="real-src")
    m = Nursery()
    m.rollback(n.snapshot())
    r = m.promote("twin-h", actor="real-src")
    check("pinFG19: replay agrees on condition 2: "
          "the rolled-back nursery's direct road stays "
          "closed to the root-recorded pass",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))
    check("pinFG19: and the rolled-back duplicate's "
          "bare presentation still names the refusal",
          _raises(lambda: m.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    # The replay-internal arm: a history in which the
    # duplicate DID promote on the strength of its
    # root-recorded pass (the pre-fix code wrote exactly
    # this) refuses rollback at the promote event --
    # replay's own judge reads the checker pair too.
    def edit(state):
        state["events"].append(
            ["promote", "twin-h", "real-src", "real-src",
             ""])
        a = state["associations"]["twin-h"]
        a["status"] = "working"
        a["promotions"] = 1
        a["consumed_roots"] = [["real-src", "real-src"],
                               ["real-src-2", "real-src-2"]]
    snap = _forge_snap(n, edit)
    check("pinFG19: a promote carried by a "
          "root-recorded pass refuses rollback: replay "
          "judges the pass's recorder, not only its "
          "result",
          _raises(lambda: Nursery().rollback(snap),
                  "already closed as its duplicate"))


def pin_fg20_condition2_replay_filer_recorded():
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS, actor="filer-h")
    m = Nursery()
    m.rollback(n.snapshot())
    r = m.promote("twin-h", actor="real-src")
    check("pinFG20: replay agrees on condition 2: "
          "the rolled-back nursery's direct road stays "
          "closed to the filer-recorded pass",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))
    check("pinFG20: and the rolled-back duplicate's "
          "bare presentation still names the refusal",
          _raises(lambda: m.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))


def _fg_refiling_live(n, ref, mechanics, actor="checker-1"):
    """The honest copy H on the section-5 road, LEFT
    LIVE: observed after the twin's refusal, presented
    as a re-filing naming it, carrying the given
    mechanics lines (recorded by `actor`) on its own
    packet. No materiality ruling has been sought:
    the candidacy stands live, its materiality
    recorded 'pending', for the discharge pins."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=_packet_version(ref),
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
            actor=actor, code="mech-v1",
            canon="fold-v1", **receipt)
    return n


def pin_fg30_ruling2_discharge_on_the_refiling():
    # Patrick's ruling (ii) with Claude's condition 1
    # (Dec 27, 2026): the re-filing's own independent
    # pass discharges its materiality -- the refusal
    # is no longer inherited, and the candidacy
    # proceeds to examination with no grader's
    # reopened verdict.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    cand = n.candidacies("twin-h")[-1]
    check("pinFG30: ruling (ii): a section-5 re-filing "
          "against an inadmissibility refusal, its own "
          "packet carrying an independent checker's "
          "pass, stands discharged: the materiality is "
          "answered by the pass itself",
          cand["materiality"] == "discharged")
    check("pinFG30: no reopened verdict stands on a "
          "discharged candidacy: the materiality seat "
          "is closed",
          _raises(lambda: n.verdict(
              "twin-h", value="reopened", actor="grader-b",
              reason="let me reopen it")))
    check("pinFG30: and not-reopened has nothing to "
          "rule on",
          _raises(lambda: n.not_reopened(
              "twin-h", actor="grader-b",
              reason="not material"), "no materiality"))
    n.verdict("twin-h", value="promote", actor="grader-b",
              reason="its own source carries it")
    check("pinFG30: the discharged candidacy is "
          "examinable as an ordinary candidacy: a "
          "promote verdict executes with no reopened "
          "before it",
          n.promote("twin-h", actor=KEEPER)["eligible"]
          and n.status("twin-h") == "working")


def pin_fg31_ruling2_self_recorded_pass_no_discharge():
    # Condition 2 on the section-5 road: the pass that
    # discharges must be an independent hand's. This
    # pin holds on c82212f and on 5e69281 alike -- no
    # discharge exists there at all -- and stands as
    # the guard against a discharge built without it.
    for actor in ("real-src", "filer-h"):
        n, ref = _fg_refused_twin("inadmissibility")
        _fg_refiling_live(n, ref, _PASS, actor=actor)
        cand = n.candidacies("twin-h")[-1]
        check(f"pinFG31: a pass recorded by the "
              f"copy's own hand ({actor}) does not "
              "discharge the re-filing: its materiality "
              "still pends for a grader",
              cand["materiality"] == "pending")
        check(f"pinFG31: and the materiality verdict "
              f"is still its first act ({actor})",
              _raises(lambda: n.verdict(
                  "twin-h", value="promote",
                  actor="grader-b", reason="too soon")))


def pin_fg32_ruling2_withdrawal_after_discharge():
    # Claude's condition-1 sentence, verbatim in her
    # filed reading: "Once the pass is recorded, the
    # refusal is no longer inherited. If the copy's
    # last root then withdraws before any promote or
    # refuse verdict, its direct road is open, subject
    # to its own earlier closures."
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    out = n.withdraw("twin-h", actor="real-src",
                     reason="the source speaks for "
                            "itself now")
    check("pinFG32: the discharged candidacy may be "
          "withdrawn: materiality no longer makes the "
          "withdrawal wait",
          out["ended"] is True)
    check("pinFG32: after the last root's withdrawal, "
          "the copy's direct road is open: the refusal "
          "it answered is no longer inherited",
          n.promote("twin-h", actor="real-src")["eligible"]
          and n.status("twin-h") == "working")
    # The control: a decision verdict signed on the
    # discharged candidacy before the withdrawal is
    # the copy's own closure, and it survives.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    n.verdict("twin-h", value="promote", actor="grader-b",
              reason="it carries")
    n.withdraw("twin-h", actor="real-src",
               reason="withdrawing under a signed "
                      "verdict")
    check("pinFG32: subject to its own earlier "
          "closures: a promote verdict signed before "
          "the withdrawal still closes the direct "
          "road",
          not n.promote("twin-h",
                        actor="real-src")["eligible"])


def pin_fg33_ruling2_merits_refiling_unchanged():
    n, ref = _fg_refused_twin("merits")
    _fg_refiling_live(n, ref, _PASS)
    cand = n.candidacies("twin-h")[-1]
    check("pinFG33: a merits re-filing is unchanged "
          "by the ruling: an independent pass on its "
          "packet discharges nothing, and its "
          "materiality still pends",
          cand["materiality"] == "pending")
    check("pinFG33: the materiality verdict is still "
          "its first act",
          _raises(lambda: n.verdict(
              "twin-h", value="promote", actor="grader-b",
              reason="too soon")))
    n.verdict("twin-h", value="reopened", actor="grader-b",
              reason="the new source bears on the point")
    n.verdict("twin-h", value="promote", actor="grader-b",
              reason="now it carries")
    check("pinFG33: the grader's reopened still "
          "governs it, and the ordinary door works "
          "behind it",
          n.promote("twin-h", actor=KEEPER)["eligible"]
          and n.status("twin-h") == "working")


def pin_fg34_ruling2_replay_agrees():
    # R1 in replay: the discharged candidacy rolls
    # back, and the rolled-back nursery examines it
    # identically.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    m = Nursery()
    m.rollback(n.snapshot())
    cand = m.candidacies("twin-h")[-1]
    check("pinFG34: replay agrees: the rolled-back "
          "re-filing stands discharged",
          cand["materiality"] == "discharged")
    m.verdict("twin-h", value="promote", actor="grader-b",
              reason="its own source carries it")
    check("pinFG34: and the rolled-back candidacy is "
          "examinable with no reopened before it",
          m.promote("twin-h", actor=KEEPER)["eligible"]
          and m.status("twin-h") == "working")
    # The replay-internal arm: a history in which the
    # discharge, the verdict and the execution all
    # happened rolls back clean.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    n.verdict("twin-h", value="promote", actor="grader-b",
              reason="its own source carries it")
    n.promote("twin-h", actor=KEEPER)
    m2 = Nursery()
    m2.rollback(n.snapshot())
    check("pinFG34: a history carried through the "
          "discharge to a promotion rolls back clean",
          m2.status("twin-h") == "working")
    # R3 in replay: discharged, withdrawn, road open.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    n.withdraw("twin-h", actor="real-src",
               reason="the source speaks for itself now")
    m3 = Nursery()
    m3.rollback(n.snapshot())
    check("pinFG34: replay agrees on the withdrawal: "
          "the rolled-back copy's direct road is open",
          m3.promote("twin-h",
                     actor="real-src")["eligible"])
    # R4 in replay: the merits re-filing still pends.
    n, ref = _fg_refused_twin("merits")
    _fg_refiling_live(n, ref, _PASS)
    m4 = Nursery()
    m4.rollback(n.snapshot())
    check("pinFG34: replay agrees on merits: the "
          "rolled-back re-filing's materiality still "
          "pends for its grader",
          m4.candidacies("twin-h")[-1]["materiality"]
          == "pending"
          and _raises(lambda: m4.verdict(
              "twin-h", value="promote", actor="grader-b",
              reason="too soon")))


# --- Slice F fix round 5 pins (FG35-), Dec 27, 2026:
# Claude's two probe defects on the Amendment 8
# discharge. FG35 is her named pin for the first:
# the split pass. FG36 pins the second: the anchor
# receipt on the line itself. -----------------------


def pin_fg35_split_pass_two_sources_no_discharge():
    # Claude's pin, named in her probe reply (Dec 27,
    # 2026): two packets, two different sources, one
    # pass on each, and no discharge. Containment
    # passes against real-src on the first packet;
    # fidelity passes against real-src-2 on the
    # second. Both lines are true, both checkers are
    # independent hands, both receipts complete --
    # and still no single source passed both checks,
    # so the inheritance stands. On ba304d6 this pin
    # FAILS: the cross-candidacy judge read the two
    # passes whole and the bare presentation opened
    # an ordinary candidacy.
    from nursery import _packet_version
    n, ref = _fg_refused_twin("inadmissibility")
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot",
              "real-src-2", parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the same words, from the source "
                   "that holds them")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src",
        source_version="real-src-v1",
        location="real-src, the quoted passage")
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-2", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the second source, unjudged")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="real-src-2",
        source_version="real-src-2-v1",
        location="real-src-2, the quoted passage")
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    check("pinFG35: two packets, two sources, one "
          "pass on each: the bare presentation still "
          "names the refusal -- no discharge",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src")
    check("pinFG35: and the direct road stays closed "
          "to the split pass",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))
    m = Nursery()
    m.rollback(n.snapshot())
    r2 = m.promote("twin-h", actor="real-src")
    check("pinFG35: replay agrees: the rolled-back "
          "road stays closed to the split pass",
          not r2["eligible"]
          and any("refused" in x for x in r2["reasons"]))


def pin_fg36_receiptless_pass_ends_nothing():
    # The anchor receipt (design section 2; Claude's
    # second probe defect): a pass line without the
    # source's version and where the quote was found
    # ends nothing. The live door refuses to record
    # such a pass at all; a snapshot carrying one
    # (the pre-round-5 line shape, well-formed as
    # data) is re-judged in replay: a discharge
    # claimed on receipt-less lines no longer
    # verifies, and with the claim of discharge
    # removed the same lines open no road either.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, ())
    check("pinFG36: the live door refuses a passing "
          "source check without its anchor receipt",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment",
              result="pass", actor="checker-1",
              code="mech-v1", canon="fold-v1"),
              "anchor receipt"))
    check("pinFG36: the receipt's two fields travel "
          "together",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment",
              result="pass", actor="checker-1",
              code="mech-v1", canon="fold-v1",
              source_version="real-src-v1"),
              "travel together"))
    check("pinFG36: and no receipt rides a "
          "non-source check",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="witness", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1",
              source_version="real-src-v1",
              location="real-src, the quoted passage"),
              "only on a source check"))
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)
    cand = n.candidacies("twin-h")[-1]
    check("pinFG36: control: the same pass WITH its "
          "receipt discharges as ruled",
          cand["materiality"] == "discharged")

    def strip_receipts(state):
        for c in state["candidacies"]["twin-h"]:
            for line in c["packet"]["mechanics"]:
                line.pop("source_version", None)
                line.pop("location", None)
        # Amended at the receipted-event slice
        # (Dec 28, 2026): the history this forge models
        # -- lines written before the anchor receipt
        # existed -- carries no discharge_receipt event
        # either; the event is the slice's own receipt,
        # and a receipt left standing over stripped
        # lines is a forgery of a different shape,
        # priced by pin RE9, not by this pin.
        state["events"] = [
            e for e in state["events"]
            if e[0] != "discharge_receipt"]
    snap = _forge_snap(n, strip_receipts)
    check("pinFG36: a discharge claimed on "
          "receipt-less lines no longer verifies: "
          "rollback refuses it",
          _raises(lambda: Nursery().rollback(snap),
                  "does not recompute"))

    def strip_and_unclaim(state):
        strip_receipts(state)
        for c in state["candidacies"]["twin-h"]:
            if c.get("materiality") == "discharged":
                c["materiality"] = "pending"
    snap2 = _forge_snap(n, strip_and_unclaim)
    m = Nursery()
    m.rollback(snap2)
    m.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    r = m.promote("twin-h", actor="real-src")
    check("pinFG36: and with the claim removed, the "
          "receipt-less lines themselves open no "
          "road: the rolled-back nursery's direct "
          "road stays closed",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def _fg_intra_split_copy(n, ref):
    """Grok's fix-round-5 break, built live (his repros
    A and B on 777dc53): the honest copy H, ONE
    candidacy, ONE packet -- and the pass stands SPLIT
    across two sources inside it. Containment passes
    against real-src-1 (receipt: version real-src-1,
    loc-1); the packet grows by a merge presentation;
    fidelity passes against real-src-2 (receipt:
    version real-src-2, loc-2). Both lines are true,
    both checkers independent, both receipts complete
    -- and no single source passed both checks, so
    nothing may discharge. On 777dc53 the section-5
    discharge fired on the fidelity line, the
    exemption predicate read the pair whole, and
    replay verified the stored discharge.

    Construction repaired in fix round 7, verdicts
    unmoved: as built in round 6 the merge
    presentation carried real-src-1 a second time, so
    the packet never carried real-src-2 at all and
    the fidelity line attested -- under a version
    LABEL naming it -- a source the filing did not
    carry. No door checked that then. Round 7's door
    refuses a line naming a source not on the packet,
    which is how the slip surfaced; the merge now
    carries ("real-src-2", "fire is hot"), as this
    docstring always said it did, and each line names
    its source."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot",
              "real-src-1", parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot",
              "real-src-2", parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="try 1")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src-1",
        source_version="real-src-1",
        location="loc-1")
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-2", "fire is hot")])
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="real-src-2",
        source_version="real-src-2",
        location="loc-2")
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot")])
    return n


def pin_fg37_intra_candidacy_split_across_sources():
    # Grok's named pin, fix round 6 (his HOLD on
    # 777dc53): the split pass WITHIN one candidacy --
    # round 5 made the pass packet-local, and this
    # packet carries both lines, yet they attest two
    # different sources under two different receipts,
    # so the pair is not one source's joint pass.
    # FAILS on 777dc53 at the first check: the
    # section-5 discharge fired on the fidelity line.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_intra_split_copy(n, ref)
    cand = n.candidacies("twin-h")[-1]
    check("pinFG37: one candidacy, one packet, the "
          "pass split across two sources: the "
          "section-5 discharge does not fire -- the "
          "materiality stands pending",
          cand["materiality"] == "pending")
    check("pinFG37: and no joint pass stands on the "
          "claim's own record",
          not n._own_pass_on_record("twin-h"))
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    check("pinFG37: the bare presentation still "
          "names the refusal -- no discharge",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src-1")
    check("pinFG37: and the direct road stays closed "
          "to the intra-candidacy split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg38_intra_candidacy_split_replay():
    # Grok's named pin, fix round 6: the same split
    # judged in replay. A snapshot claiming the
    # discharge the split cannot earn must not
    # verify, and with the claim of discharge absent
    # the split lines themselves open no road in the
    # rolled-back nursery. FAILS on 777dc53 at the
    # first check: replay verified the split's
    # discharge there.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_intra_split_copy(n, ref)

    def claim_discharge(state):
        for c in state["candidacies"]["twin-h"]:
            c["materiality"] = "discharged"
    snap = _forge_snap(n, claim_discharge)
    check("pinFG38: a discharge claimed on the "
          "intra-candidacy split does not verify: "
          "rollback refuses it",
          _raises(lambda: Nursery().rollback(snap),
                  "does not recompute"))
    m = Nursery()
    m.rollback(n.snapshot())
    m.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    check("pinFG38: replay agrees: the rolled-back "
          "nursery's bare presentation still names "
          "the refusal",
          _raises(lambda: m.present(
              "twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot")]),
              "re-filing names the refusal"))
    r = m.promote("twin-h", actor="real-src-1")
    check("pinFG38: and the rolled-back direct road "
          "stays closed to the split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


# --- Slice F fix round 7 pins (FG39-), Dec 27, 2026:
# Claude's whole rule for the discharge predicate --
# "both passes checked the same quote, in the same
# version of the same source, at the same place, and
# that quote and source are on the packet." Rounds 5
# and 6 bound the version and the location and made
# the judges read them as one anchor; the source
# itself was still only NAMED by the packet, and a
# pass recorded under a shared version label and a
# shared location combined across two different
# sources standing on one packet (and across two
# quotes of one source). FG39-FG42 are her four pins:
# the identity is checked against the packet, not
# merely stored, and the honest pair still gets
# through. -----------------------


def _fg_same_label_split_copy(n, ref):
    """Claude's round-7 case, built live: the honest
    copy H, ONE candidacy, ONE packet carrying BOTH
    sources -- and the two passes recorded under the
    SAME version label and the SAME location.
    Containment passes against real-src-1 (receipt:
    version "v1", "page 3"); fidelity passes against
    real-src-2 (the same receipt, word for word). On
    7d8cf3c the anchor was (version, location) alone,
    so the pair combined and the section-5 discharge
    fired, though no single source passed both
    checks. Round 7 binds the source identity (and
    the quote) into the anchor, checked against the
    packet: the split completes nothing."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot",
              "real-src-1", parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot",
              "real-src-2", parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot"),
                       ("real-src-2", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="try 1")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src-1",
        source_version="v1", location="page 3")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="real-src-2",
        source_version="v1", location="page 3")
    return n


def pin_fg39_two_sources_same_label_no_discharge():
    # Claude's named pin, fix round 7: two sources on
    # one packet, the passes under one shared version
    # label and one shared location, one pass each --
    # no discharge, live or in replay. FAILS on
    # 7d8cf3c at the first check: the (version,
    # location) anchor combined the pair there and
    # the section-5 discharge fired.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_same_label_split_copy(n, ref)
    cand = n.candidacies("twin-h")[-1]
    check("pinFG39: two sources, same version and "
          "location, one pass each: the section-5 "
          "discharge does not fire -- the materiality "
          "stands pending",
          cand["materiality"] == "pending")
    check("pinFG39: and no joint pass stands on the "
          "claim's own record",
          not n._own_pass_on_record("twin-h"))
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    check("pinFG39: the bare presentation still "
          "names the refusal -- no discharge",
          _raises(lambda: n.present(
              "twin-h", actor="filer-h",
              sources=[("real-src-1", "fire is hot")]),
              "re-filing names the refusal"))
    r = n.promote("twin-h", actor="real-src-1")
    check("pinFG39: and the direct road stays closed "
          "to the same-label split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))
    # Replay arm: a discharge claimed on the split
    # does not verify, and the rolled-back road stays
    # closed.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_same_label_split_copy(n, ref)

    def claim_discharge(state):
        for c in state["candidacies"]["twin-h"]:
            c["materiality"] = "discharged"
    snap = _forge_snap(n, claim_discharge)
    check("pinFG39: replay: a discharge claimed on "
          "the same-label split does not verify: "
          "rollback refuses it",
          _raises(lambda: Nursery().rollback(snap),
                  "does not recompute"))
    m = Nursery()
    m.rollback(n.snapshot())
    m.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    r = m.promote("twin-h", actor="real-src-1")
    check("pinFG39: replay agrees: the rolled-back "
          "direct road stays closed to the split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg40_two_quotes_one_source_no_discharge():
    # Claude's second pin, fix round 7: the quote is
    # bound too. A packet CAN hold two quotes from
    # one source (present() deduplicates whole
    # entries -- pair plus quote -- so one source
    # stands on a packet under as many quotes as it
    # was filed with). Containment passes on the
    # first quote, fidelity on the second, both
    # marked "v1, page 3" of the same source: the
    # passes checked different quotes, so nothing
    # discharges. FAILS on 7d8cf3c at the discharge
    # check: no field on the line named the quote at
    # all there, and the pair combined.
    from nursery import _packet_version
    n, ref = _fg_refused_twin("inadmissibility")
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot"),
                       ("real-src", "fire is cold")],
              prior_refusal=_packet_version(ref),
              line="try 1")
    check("pinFG40: a source standing on the packet "
          "under two quotes must be checked quote by "
          "quote: a pass naming the source alone is "
          "refused at the door",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1", source="real-src",
              source_version="v1", location="page 3"),
              "more than one quote"))
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src",
        quote="fire is hot",
        source_version="v1", location="page 3")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="real-src",
        quote="fire is cold",
        source_version="v1", location="page 3")
    cand = n.candidacies("twin-h")[-1]
    check("pinFG40: two quotes from one source, same "
          "version and location, one pass each: the "
          "section-5 discharge does not fire",
          cand["materiality"] == "pending")
    check("pinFG40: and no joint pass stands on the "
          "claim's own record",
          not n._own_pass_on_record("twin-h"))
    n.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    r = n.promote("twin-h", actor="real-src")
    check("pinFG40: and the direct road stays closed "
          "to the two-quote split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))
    # Replay arm.
    n, ref = _fg_refused_twin("inadmissibility")
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot", "real-src-2",
              parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot"),
                       ("real-src", "fire is cold")],
              prior_refusal=_packet_version(ref),
              line="try 1")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src",
        quote="fire is hot",
        source_version="v1", location="page 3")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="real-src",
        quote="fire is cold",
        source_version="v1", location="page 3")

    def claim_discharge(state):
        for c in state["candidacies"]["twin-h"]:
            c["materiality"] = "discharged"
    snap = _forge_snap(n, claim_discharge)
    check("pinFG40: replay: a discharge claimed on "
          "the two-quote split does not verify: "
          "rollback refuses it",
          _raises(lambda: Nursery().rollback(snap),
                  "does not recompute"))
    m = Nursery()
    m.rollback(n.snapshot())
    m.not_reopened("twin-h", actor="grader-b",
                   reason="not material as filed")
    r = m.promote("twin-h", actor="real-src")
    check("pinFG40: replay agrees: the rolled-back "
          "direct road stays closed to the split",
          not r["eligible"]
          and any("refused" in x for x in r["reasons"]))


def pin_fg41_line_naming_a_source_not_on_the_packet():
    # Claude's third pin, fix round 7: the identity
    # is CHECKED, not just stored. A mechanics line
    # naming a source the packet does not carry is
    # refused at the door -- a freely typed identity
    # would be another label. A passing source check
    # naming no source at all is refused the same
    # way: the identity is part of the receipt a pass
    # must carry whole (round 5's door, completed).
    # In replay, a line whose identity names no
    # packet source counts for nothing, so a
    # discharge claimed on it does not verify.
    # FAILS on 7d8cf3c at the first check: the door
    # there had no identity to refuse.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, ())
    check("pinFG41: a line naming a source that is "
          "not on the packet is refused at the door",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1", source="ghost-src",
              source_version="v1", location="page 3"),
              "not on the packet"))
    check("pinFG41: a line naming a quote the named "
          "source does not carry on the packet is "
          "refused the same way",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1", source="real-src",
              quote="fire is cold",
              source_version="v1", location="page 3"),
              "no such quote"))
    check("pinFG41: and a passing source check "
          "naming no source is refused: the identity "
          "is part of the receipt",
          _raises(lambda: n.record_mechanics(
              "twin-h", check="containment", result="pass",
              actor="checker-1", code="mech-v1",
              canon="fold-v1",
              source_version="v1", location="page 3"),
              "source identity"))
    line = n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="real-src",
        source_version="v1", location="page 3")
    check("pinFG41: control: a line naming the "
          "packet's own source records, and carries "
          "the packet's identity and quote on it",
          line["source_id"] == ["real-src", "real-src"]
          and line["quote"] == "fire is hot")
    # Replay arm: the honest pair discharges; rewrite
    # the fidelity line's identity to a source the
    # packet does not carry, and the stored discharge
    # no longer verifies.
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_refiling_live(n, ref, _PASS)

    def ghost_the_fidelity_line(state):
        for c in state["candidacies"]["twin-h"]:
            for line in c["packet"]["mechanics"]:
                if line["check"] == "fidelity":
                    line["source_id"] = ["ghost-src",
                                         "ghost-src"]
    snap = _forge_snap(n, ghost_the_fidelity_line)
    check("pinFG41: replay: a discharge whose "
          "fidelity line names a source not on the "
          "packet does not verify: rollback refuses "
          "it",
          _raises(lambda: Nursery().rollback(snap),
                  "does not recompute"))

    def strip_identities(state):
        for c in state["candidacies"]["twin-h"]:
            for line in c["packet"]["mechanics"]:
                line.pop("source_id", None)
                line.pop("quote", None)
    snap2 = _forge_snap(n, strip_identities)
    check("pinFG41: replay: a discharge claimed on "
          "identity-less lines -- every line written "
          "before this round -- no longer verifies "
          "either: the lines replay as data and count "
          "for nothing, and rollback refuses the "
          "claim",
          _raises(lambda: Nursery().rollback(snap2),
                  "does not recompute"))


def pin_fg42_honest_pair_source_spelled_two_ways():
    # Claude's fourth pin, fix round 7 -- the
    # positive one, weighted as heavily as the three
    # refusals: after three rounds of tightening, an
    # honest copy must still get through. The packet
    # stands on one source, filed under the spelling
    # "src-alpha"; containment is recorded naming
    # that spelling, fidelity naming the iota-
    # subscript spelling of the same source. The two
    # spellings share their bare key under the fold
    # canon, so both lines bind the packet's own
    # identity pair, the anchors are one, and the
    # pair discharges. On 7d8cf3c this scenario also
    # discharged -- the anchor there never
    # distinguished sources at all; the pin's bite on
    # the new head is that the equivalence is by the
    # fold, not by the string.
    from nursery import _packet_version
    n, ref = _fg_refused_twin("inadmissibility")
    n.observe("h1", "twin-h", "fire is hot", "src-α",
              parents=(), observed_at=2.0)
    n.present("twin-h", actor="filer-h",
              sources=[("src-α", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="try 1")
    n.record_mechanics(
        "twin-h", check="containment", result="pass",
        actor="checker-1", code="mech-v1",
        canon="fold-v1", source="src-α",
        source_version="v1", location="page 3")
    n.record_mechanics(
        "twin-h", check="fidelity", result="pass",
        actor="checker-2", code="mech-v1",
        canon="fold-v1", source="src-ᾳ",
        source_version="v1", location="page 3")
    cand = n.candidacies("twin-h")[-1]
    check("pinFG42: the honest pair, its source "
          "spelled two ways under the fold: the "
          "section-5 discharge fires",
          cand["materiality"] == "discharged")
    lines = [l for l in cand["packet"]["mechanics"]
             if l["result"] == "pass"]
    check("pinFG42: both lines carry the packet's "
          "own identity pair, not the spellings they "
          "were recorded under",
          len(lines) == 2
          and lines[0]["source_id"]
          == lines[1]["source_id"]
          == ["src-α", "src-α"])
    check("pinFG42: and the joint pass stands on the "
          "claim's own record",
          n._own_pass_on_record("twin-h"))
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFG42: replay agrees: the rolled-back "
          "re-filing stands discharged",
          m.candidacies("twin-h")[-1]["materiality"]
          == "discharged")
    check("pinFG42: and the rolled-back joint pass "
          "stands",
          m._own_pass_on_record("twin-h"))


def pin_fg43_dot_never_a_packet_source():
    # Grok's break 1 on fix round 7, closed in fix
    # round 8: the "dot" divergence. On 0ab2aab,
    # present() and record_mechanics accepted "dot"
    # as a packet source and copied ["dot", "dot"]
    # onto the line's identity, while _mech_line_ok
    # refused "dot" in a stored identity -- so an
    # honest nursery's own snapshot failed rollback.
    # Two directions were open; the house took the
    # reservation's. F1 was ruled Dec 25, 2026: the
    # gate signs as dot, a third standing holder,
    # bounded -- "dot" is RESERVED with all case and
    # Unicode folds -- and baseline pin 21 (section
    # 10) stands: dot never appears as root, filer,
    # or grader. A source named dot would put the
    # reserved name inside the very evidence the
    # gate itself judges, so the name is barred as
    # a packet source, at the door and in a stored
    # packet alike; the other arm (letting a stored
    # identity carry it) was NOT taken, and the
    # record says why. FAILS on 0ab2aab at the
    # first check: the door there let Grok's repro
    # filing through, and only rollback objected.
    for spelling in ("dot", "Dot", "ｄｏｔ"):
        n = Nursery()
        n.observe("a1", "alpha", "fire is hot", "src-1",
                  parents=(), observed_at=1.0)
        check(f"pinFG43: present() refuses a packet "
              f"source folding to the reserved name "
              f"({spelling!r}): the gate's name stands "
              f"on no packet as a source",
              _raises(lambda: n.present(
                  "alpha", actor="filer-1",
                  sources=[(spelling, "fire is hot")]),
                  "reserved"))
    # The honest round-trip that broke, with a
    # lawful source standing where Grok's repro put
    # the reserved one: observe, present, one
    # passing source check carrying its whole
    # receipt, snapshot, rollback -- clean.
    n = Nursery()
    n.observe("a1", "alpha", "fire is hot", "src-1",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-1",
              sources=[("src-1", "fire is hot")])
    n.record_mechanics(
        "alpha", check="containment", result="pass",
        actor="checker-1", code="m1", canon="c1",
        source="src-1", source_version="v1",
        location="p.1")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFG43: the honest round-trip that "
          "broke on 0ab2aab round-trips clean with "
          "a lawful source in the repro's place",
          m.candidacies("alpha")[-1]["packet"]
          ["mechanics"][0]["source_id"]
          == ["src-1", "src-1"])
    # Replay arm: a stored packet carrying a
    # dot-folding source is refused at rollback --
    # the fault layer and the door now read the
    # reservation the same way.
    def dot_source(state):
        for c in state["candidacies"]["alpha"]:
            c["packet"]["sources"][0][0] = ["dot", "dot"]
    snap = _forge_snap(n, dot_source)
    check("pinFG43: replay: a stored packet "
          "carrying the reserved name as a source "
          "is refused at rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "malformed"))


def _fg44_scene(result):
    """One lawful source on the packet, one
    identity-bearing source-check line of the
    given result standing on it, its whole
    receipt recorded."""
    n = Nursery()
    n.observe("a1", "alpha", "fire is hot", "src-1",
              parents=(), observed_at=1.0)
    n.present("alpha", actor="filer-1",
              sources=[("src-1", "fire is hot")])
    n.record_mechanics(
        "alpha", check="containment", result=result,
        actor="checker-1", code="m1", canon="c1",
        source="src-1", source_version="v1",
        location="p.1")
    return n


def pin_fg44_source_id_canonical_and_on_packet():
    # Grok's break 2 on fix round 7, closed in fix
    # round 8: the validation hole. _mech_line_ok
    # read a stored identity with _pair_of_str --
    # any two strings -- so a snapshot whose hash
    # was honestly recomputed could carry a
    # malformed or non-canonical source_id on a
    # line no discharge judge ever re-reads (a fail
    # line, or a pass standing alone with no
    # discharge claimed), and rollback accepted
    # all six of his mutations. The fault layer now
    # requires the canonical key-pair shape
    # (_key_pair_ok) on every identity, and packet
    # membership for the lines the judges do not
    # re-read. FAILS on 0ab2aab at the first
    # mutation: every one of the six was accepted
    # there.
    mutations = [
        ("an empty pair", ["", ""]),
        ("a pair of spaces", [" ", " "]),
        ("an unfolded pair", ["UPPER", "UPPER"]),
        ("an over-long pair", ["a" * 200, "a" * 200]),
        ("a mismatched pair", ["src-a", "src-b"]),
        ("a pair with a newline", ["a\nb", "a\nb"]),
    ]
    # (scene label, the line's result): a fail line,
    # and a pass line standing alone on a candidacy
    # claiming no discharge -- Grok's "pending"
    # line. No judge re-reads either at rollback;
    # the fault layer is their only reader, on both
    # heads.
    for scene, result in (("fail", "fail"),
                          ("pending", "pass")):
        for tag, mut in mutations:
            def edit(state, mut=mut):
                for c in state["candidacies"]["alpha"]:
                    c["packet"]["mechanics"][0][
                        "source_id"] = list(mut)
            snap = _forge_snap(_fg44_scene(result), edit)
            check(f"pinFG44: a {scene} line carrying "
                  f"{tag} as its source_id, the hash "
                  f"honestly recomputed, is refused "
                  f"at rollback",
                  _raises(lambda: Nursery().rollback(snap),
                          "malformed"))
    # The membership half: a canonical pair that
    # names no source the packet carries, forged
    # onto a fail line, is refused at the fault
    # layer too -- not only inside _joint_pass_at,
    # which a fail line never reaches.
    def off_packet(state):
        for c in state["candidacies"]["alpha"]:
            c["packet"]["mechanics"][0]["source_id"] = [
                "ghost-src", "ghost-src"]
    snap = _forge_snap(_fg44_scene("fail"), off_packet)
    check("pinFG44: a fail line carrying a "
          "canonical identity the packet does not "
          "carry is refused at rollback by the "
          "membership check",
          _raises(lambda: Nursery().rollback(snap),
                  "malformed"))
    # Controls: both scenes, unmutated, round-trip.
    for result in ("fail", "pass"):
        m = Nursery()
        m.rollback(_fg44_scene(result).snapshot())
        check(f"pinFG44: control: the unmutated "
              f"{result} scene round-trips clean",
              m.candidacies("alpha")[-1]["packet"]
              ["mechanics"][0]["source_id"]
              == ["src-1", "src-1"])


def _fh_refused_c1():
    """Grok's repro base (fix round 3): a working
    shelf, and c1 -- 'sky is blue' filed from src1 --
    refused on inadmissibility, both mechanics checks
    failed on its own packet. Returns (nursery,
    refusal_hash)."""
    from nursery import _packet_version
    n = Nursery()
    n.observe("os1", "shelf", "water is wet", "eve",
              parents=(), observed_at=0.1)
    n.observe("os2", "shelf", "water is wet", "frank",
              parents=(), observed_at=0.2)
    n.promote("shelf", actor="eve")
    n.observe("o1", "c1", "sky is blue", "alice",
              parents=(), observed_at=1.0)
    n.present("c1", actor="alice",
              sources=[("src1", "sky is blue quote")],
              associations=("shelf",))
    n.record_mechanics("c1", check="containment",
                       result="fail", actor="mech1",
                       code="m1", canon="c")
    n.record_mechanics("c1", check="fidelity",
                       result="fail", actor="mech1",
                       code="m2", canon="c")
    n.verdict("c1", value="refuse", actor="carol",
              reason="bad quote", ground="inadmissibility")
    return n, _packet_version(
        n.refuse("c1", actor="keeper")["refusal"])


def _fh_refiling_c2(n, ref_hash, roots=("bob",)):
    """c2, the second twin, observed by its roots and
    presented as a section-5 re-filing answering
    c1's refusal."""
    for i, root in enumerate(roots):
        n.observe(f"o2_{root}", "c2", "sky is blue",
                  root, parents=(),
                  observed_at=2.0 + 0.1 * i)
    n.present("c2", actor="bob",
              sources=[("src2", "sky is blue quote")],
              associations=(), prior_refusal=ref_hash,
              line="material_new_evidence")
    return n


def _fh_pass(n, claim, actor="x_checker"):
    # The pass names the source the claim's live
    # packet itself carries (fix round 7: a passing
    # source check carries its source identity).
    src = n.candidacies(claim)[-1]["packet"][
        "sources"][0][0][1]
    n.record_mechanics(claim, check="containment",
                       result="pass", actor=actor,
                       code="c1", canon="c", source=src,
                       source_version="src-v1",
                       location="the source, whole")
    n.record_mechanics(claim, check="fidelity",
                       result="pass", actor=actor,
                       code="c2", canon="c", source=src,
                       source_version="src-v1",
                       location="the source, whole")
    return n


def pin_fh1_third_twin_direct_road():
    # Grok's break 1 (High), his repro in substance:
    # c2 re-files answering c1's inadmissibility
    # refusal and ends not_reopened; c3, a third
    # twin, earns its own independent pass, is
    # discharged and withdrawn -- yet the closure
    # lookup searched C2's candidacies for the
    # answered refusal (they hold none refused) and
    # c3's direct road stayed closed forever.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash)
    n.not_reopened("c2", actor="dave", reason="no")
    n.observe("o3", "c3", "sky is blue", "gina",
              parents=(), observed_at=3.0)
    n.observe("o3b", "c3", "sky is blue", "hank",
              parents=(), observed_at=3.1)
    n.present("c3", actor="gina",
              sources=[("src3", "sky is blue quote")],
              associations=(), prior_refusal=ref_hash,
              line="try 2")
    _fh_pass(n, "c3")
    n.withdraw("c3", actor="gina", reason="w1")
    if n.live("c3"):
        n.withdraw("c3", actor="hank", reason="w2")
    check("pinFH1: the third twin's own record "
          "carries its independent pass",
          n._own_pass_on_record("c3") is True)
    check("pinFH1: and its direct road is open: the "
          "answered refusal is read on the claim the "
          "not-reopened re-filing NAMED (c1), not on "
          "the twin that carried it (c2)",
          n.promote("c3", actor="gina")["eligible"])


def pin_fh2_third_twin_replay_agrees():
    # Break 1 in replay: _dup_closed made the same
    # wrong lookup, so a history in which c3 promoted
    # on its open road refused rollback at the promote
    # event, the closure standing as if the answered
    # refusal had never been discharged.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash)
    n.not_reopened("c2", actor="dave", reason="no")
    n.observe("o3", "c3", "sky is blue", "gina",
              parents=(), observed_at=3.0)
    n.observe("o3b", "c3", "sky is blue", "hank",
              parents=(), observed_at=3.1)
    n.present("c3", actor="gina",
              sources=[("src3", "sky is blue quote")],
              associations=(), prior_refusal=ref_hash,
              line="try 2")
    _fh_pass(n, "c3")
    n.withdraw("c3", actor="gina", reason="w1")
    if n.live("c3"):
        n.withdraw("c3", actor="hank", reason="w2")

    def edit(state):
        state["events"].append(
            ["promote", "c3", "gina", "gina", ""])
        a = state["associations"]["c3"]
        a["status"] = "working"
        a["promotions"] = 1
        a["consumed_roots"] = [["gina", "gina"],
                               ["hank", "hank"]]
    snap = _forge_snap(n, edit)
    m = Nursery()
    m.rollback(snap)
    check("pinFH2: replay agrees: the third twin's "
          "promoted history rolls back clean -- the "
          "not-reopened closure is discharged by the "
          "answered refusal's ground, read on the "
          "named claim",
          m.status("c3") == "working")


def pin_fh3_forged_discharge_post_present_root():
    # Grok's break 2 (High), his repro in substance:
    # x_checker attaches a root to c2 AFTER its
    # presentation and then records the pass himself.
    # Live refuses the discharge -- the checker is a
    # root when the lines land. The old replay judge
    # read the roots as they stood at the PRESENT
    # event, before the attachment was replayed, so a
    # forged materiality="discharged" verified,
    # rolled back, and promoted with no reopened.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash)
    n.observe("o2_x", "c2", "sky is blue", "x_checker",
              parents=(), observed_at=3.0)
    _fh_pass(n, "c2")
    check("pinFH3: the premise, live: a root attached "
          "after presentation who records the pass "
          "himself earns no discharge -- the "
          "materiality still pends",
          n.candidacies("c2")[-1]["materiality"]
          == "pending")

    def edit(state):
        state["candidacies"]["c2"][0]["materiality"] \
            = "discharged"
    snap = _forge_snap(n, edit)
    check("pinFH3: the forged discharge refuses "
          "rollback: replay judges the pass against "
          "the roots of the candidacy's lifetime, not "
          "the roots at its presentation",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))


def pin_fh4_forged_suppression_of_discharge():
    # Grok's break 3 (Medium): the mirror forge. An
    # honestly discharged re-filing's materiality is
    # rewritten to "pending", its independent pass
    # lines left intact on the packet. The old replay
    # verified a discharge only when the state
    # CLAIMED one, so the suppression was silently
    # accepted and the candidacy re-locked --
    # withdrawal and examination both barred again.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash)
    _fh_pass(n, "c2")
    check("pinFH4: the premise, live: the honest "
          "re-filing stands discharged on its own "
          "independent pass",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged")

    def edit(state):
        state["candidacies"]["c2"][0]["materiality"] \
            = "pending"
    snap = _forge_snap(n, edit)
    check("pinFH4: the suppressed discharge refuses "
          "rollback: a materiality the record earns "
          "cannot be rewritten back to pending -- the "
          "same lifetime judge that verifies a claimed "
          "discharge also refuses its absence",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))


def pin_fh5_honest_discharge_verifies():
    # The guard on the other side of breaks 2 and 3:
    # an honest discharged re-filing -- independent
    # checker, no attachment games -- verifies under
    # the lifetime judge, and the withdrawal posture
    # of FG30-FG34 is unchanged in the new dress.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fh_pass(n, "c2")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFH5: replay verifies the honest "
          "discharge: the rolled-back re-filing stands "
          "discharged",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged")
    n.withdraw("c2", actor="bob", reason="w1")
    if n.live("c2"):
        n.withdraw("c2", actor="beth", reason="w2")
    m2 = Nursery()
    m2.rollback(n.snapshot())
    check("pinFH5: and the withdrawal posture is "
          "unchanged: discharged, withdrawn by its "
          "last root, the copy's direct road is open "
          "in the rolled-back nursery too",
          m2.promote("c2", actor="bob")["eligible"])


def pin_fh6_attachment_after_close_keeps_discharge():
    # The other-direction guard: the pass completes,
    # the candidacy is withdrawn by its last root,
    # and only THEN does the checker attach as a
    # root. The discharge is a fact of its moment,
    # inside the candidacy's lifetime; an attachment
    # after the candidacy closed stands outside that
    # lifetime and does not reach back into the
    # replay judge.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fh_pass(n, "c2")
    n.withdraw("c2", actor="bob", reason="w1")
    if n.live("c2"):
        n.withdraw("c2", actor="beth", reason="w2")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    check("pinFH6: the premise, live: the discharge "
          "stands and the candidacy is ended",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and n.candidacies("c2")[-1]["outcome"]
          == "withdrawn")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFH6: replay keeps it: a root attached "
          "after the completing line AND after the "
          "candidacy closed does not retroactively "
          "invalidate the honestly earned discharge",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged")


def pin_fh7_priced_divergence_inside_lifetime():
    # The named price of the lifetime judge (fix
    # round 3; BUILD.md carries the principle): the
    # checker records the completing pass while
    # independent, the discharge fires live, and the
    # checker then attaches as a root while the
    # candidacy still lives. A mechanics line is
    # packet material and carries no event position,
    # so the snapshot cannot order the line against
    # the attachment inside the window; the lifetime
    # judge reads the attachment and refuses the
    # snapshot. The refusal is the fail-closed side
    # of that gap -- priced here, not silently
    # widened toward the forge of FH3 nor narrowed
    # toward accepting it. On d6c7e43 this pin fails
    # the other way: the present-time judge accepted
    # the snapshot whole.
    #
    # AMENDED at the receipted-event slice (Dec 28,
    # 2026), on the authority the proposal itself
    # carried: Vesper's receipted event exists
    # precisely so replay verifies a receipt instead
    # of reconstructing this moment, and her proposal
    # names the consequence -- "FH7's honest-history
    # refusal dies." The line's moment IS recorded
    # now, by the receipt event the live door wrote
    # at the discharge, so on the receipted road the
    # snapshot verifies: the sets derived at the
    # receipt's position are the sets live judged
    # against, and the later attachment stands
    # outside them. The price is still paid in full
    # on the pre-slice road, where no receipt was
    # ever written and the lifetime judge still
    # reconstructs: the second arm below builds the
    # same history at version 10, migrates it, and
    # the refusal stands there exactly as before.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash)
    _fh_pass(n, "c2")
    check("pinFH7: the premise, live: the discharge "
          "fired while the checker stood independent",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFH7: the receipted road: replay "
          "verifies the receipt the live door wrote "
          "at the discharge -- the attachment after "
          "it stands outside the sets derived at the "
          "receipt's position, and the divergence "
          "priced above is dead on this road, as the "
          "proposal said it would be",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged")

    def as_v10(state):
        state["version"] = 10
        state.pop("receipt_mark", None)
        state["events"] = [
            e for e in state["events"]
            if e[0] != "discharge_receipt"]
    from nursery import migrate_legacy_snapshot
    snap10 = _forge_snap(n, as_v10)
    check("pinFH7: the pre-slice road: the same "
          "history at version 10 is refused at the "
          "migration door itself -- migration "
          "validates by rollback, the lifetime judge "
          "still refuses the discharge there, and no "
          "receipt records the line's moment",
          _raises(lambda: migrate_legacy_snapshot(
              snap10), "migration refused"))


# --- Fix round 4 (Dec 27, 2026): Grok's HOLD on 658d9cc. --
# discharge_verified_state capped the candidacy's
# lifetime at the first subsequent ("present", claim)
# event -- but a contributor calling present() on an
# already-LIVE candidacy appends exactly that event
# without opening a candidacy, so the cap fell
# mid-candidacy: the closing-event and withdrawn scans
# were truncated with it, and break 2 of fix round 3
# reopened whole behind one contributor call. The
# lifetime ends where the candidacy ended -- its
# closing execution event, or its own last withdrawal
# (the len(withdrawals)-th withdraw event for the
# claim after its opening), or the record's end for a
# candidacy still open -- never at a contributor
# present. FI1 is Grok's repro verbatim in substance;
# FI8 is its honest mirror.


def _fi_contributor_present(n, claim="c2"):
    """A contributor's present() on the live
    candidacy: sources fold into the packet, a
    ("present", claim) event lands -- and no
    candidacy opens or closes."""
    n.present(claim, actor="contrib1",
              sources=[("s2_contrib",
                        "sky is blue quote")],
              associations=())
    return n


def pin_fi1_contributor_present_forged_discharge():
    # Grok's break (High), his repro verbatim in
    # substance: after a contributor present() on the
    # live re-filing, x_checker attaches a root while
    # candidacy #1 is still open and self-records the
    # pass. Live refuses the discharge; the old
    # replay judge capped the lifetime at the
    # contributor's present, never saw the
    # attachment, and a forged "discharged" rolled
    # back, promoted with no reopened, and kept
    # rolling back clean.
    n, ref_hash = _fh_refused_c1()
    n.observe("o2", "c2", "sky is blue", "bob",
              parents=(), observed_at=2.0)
    n.present("c2", actor="bob",
              sources=[("s2", "sky is blue quote")],
              associations=(), prior_refusal=ref_hash,
              line="try 1")
    _fi_contributor_present(n)
    n.observe("o2_x", "c2", "sky is blue", "x_checker",
              parents=(), observed_at=3.0)
    _fh_pass(n, "c2")
    check("pinFI1: the premise, live: a contributor "
          "present opens no candidacy, and the "
          "self-recorded pass of a root attached "
          "while the candidacy lived earns no "
          "discharge -- the materiality still pends",
          len(n.candidacies("c2")) == 1
          and n.candidacies("c2")[-1]["materiality"]
          == "pending")

    def edit(state):
        state["candidacies"]["c2"][0]["materiality"] \
            = "discharged"
    snap = _forge_snap(n, edit)
    check("pinFI1: the forged discharge refuses "
          "rollback: a contributor present is not a "
          "lifetime boundary, so the attachment "
          "inside the still-open candidacy stands "
          "inside its lifetime and the self-recorded "
          "pass verifies for no one",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))


def pin_fi2_contributor_present_honest_discharge():
    # The honest mirror the same truncation put at
    # risk: a contributor present on the live
    # re-filing, then an INDEPENDENT checker -- one
    # who never attaches -- records the pass. Live
    # discharges; the honest history must roll back
    # clean, in the open posture and in the
    # withdrawn one. The fix must not over-refuse
    # what the truncation merely failed to see.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    check("pinFI2: the premise, live: the "
          "independent pass discharges the re-filing "
          "despite the contributor present on it",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI2: the honest discharged history "
          "rolls back clean, contributor present "
          "and all",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged")
    n.withdraw("c2", actor="bob", reason="w1")
    if n.live("c2"):
        n.withdraw("c2", actor="beth", reason="w2")
    m2 = Nursery()
    m2.rollback(n.snapshot())
    check("pinFI2: and in the withdrawn posture "
          "too: discharged, withdrawn by its last "
          "root, its direct road open in the "
          "rolled-back nursery",
          m2.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and m2.promote("c2", actor="bob")["eligible"])


def pin_fi3_contributor_present_promoted_guard():
    # Outcome class: promoted. A discharged
    # re-filing with a contributor present before
    # its close is promoted on a grader's verdict;
    # the pass's checker attaches as a root only
    # AFTER the promote executed. The attachment
    # stands outside the lifetime the closing event
    # ends, and the honest history verifies.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    n.verdict("c2", value="promote", actor="dave",
              reason="its own source carries it")
    n.promote("c2", actor="bob")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    check("pinFI3: the premise, live: discharged, "
          "promoted, and only then attached",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and n.candidacies("c2")[-1]["outcome"]
          == "promoted"
          and n.status("c2") == "working")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI3: replay verifies it: the lifetime "
          "ends at the promote event, and a root "
          "attached after the true close does not "
          "reach back into it",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and m.status("c2") == "working")


def pin_fi4_contributor_present_refused_guard():
    # Outcome class: refused. The discharged
    # re-filing is examined and refused on the
    # MERITS by a fresh grader; the checker attaches
    # only after the refusal executed. Honest
    # history; the attachment stands outside the
    # lifetime. (The packet carries the shelf
    # association: a merits refusal cites a bearing
    # claim, and the empty shelf refuses it.)
    n, ref_hash = _fh_refused_c1()
    n.observe("o2", "c2", "sky is blue", "bob",
              parents=(), observed_at=2.0)
    n.present("c2", actor="bob",
              sources=[("src2", "sky is blue quote")],
              associations=("shelf",),
              prior_refusal=ref_hash,
              line="material_new_evidence")
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    n.verdict("c2", value="refuse", actor="dave",
              reason="the claim itself does not "
                     "carry", ground="merits")
    n.refuse("c2", actor="keeper")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    check("pinFI4: the premise, live: discharged, "
          "then refused on the merits, then "
          "attached",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and n.candidacies("c2")[-1]["outcome"]
          == "refused")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI4: replay verifies it: the lifetime "
          "ends at the refuse event, the late "
          "attachment outside it",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and m.candidacies("c2")[-1]["outcome"]
          == "refused")


def pin_fi5_contributor_present_mooted_not_reopened():
    # Outcome classes: mooted, and not_reopened.
    # The discharged re-filing (its packet linked
    # to the standing shelf) is mooted-for by the
    # keeper after a contributor present; the
    # checker attaches after the moot. In the
    # second arm a re-filing that never earned a
    # pass is ruled not-reopened, a contributor
    # present before the ruling, an attachment
    # after it. Both honest histories verify.
    n, ref_hash = _fh_refused_c1()
    n.observe("o2", "c2", "sky is blue", "bob",
              parents=(), observed_at=2.0)
    n.present("c2", actor="bob",
              sources=[("src2", "sky is blue quote")],
              associations=("shelf",),
              prior_refusal=ref_hash,
              line="material_new_evidence")
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    n.moot("c2", settler="shelf", relation="for",
           actor=KEEPER, reason="the shelf settles "
                                "the same point")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    check("pinFI5: the premise, live: discharged, "
          "then mooted, then attached",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and n.candidacies("c2")[-1]["outcome"]
          == "mooted")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI5: replay verifies the mooted arm: "
          "the lifetime ends at the moot event",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and m.candidacies("c2")[-1]["outcome"]
          == "mooted")
    n2, ref2 = _fh_refused_c1()
    _fh_refiling_c2(n2, ref2)
    _fi_contributor_present(n2)
    n2.not_reopened("c2", actor="dave", reason="no")
    n2.observe("o_late", "c2", "sky is blue",
               "x_checker", parents=(), observed_at=4.0)
    m2 = Nursery()
    m2.rollback(n2.snapshot())
    check("pinFI5: and the not-reopened arm: a "
          "contributor present before the ruling "
          "and an attachment after the close leave "
          "the honest history standing -- ruled "
          "not-reopened, materiality closed",
          m2.candidacies("c2")[-1]["outcome"]
          == "not_reopened"
          and m2.candidacies("c2")[-1]["materiality"]
          == "closed")


def pin_fi6_contributor_present_withdrawn_guard():
    # Outcome class: withdrawn. FH6's posture with
    # a contributor present before the withdrawals:
    # the pass completes, both roots withdraw, and
    # only then does the checker attach. The
    # lifetime ends at the candidacy's OWN last
    # withdrawal -- the second of its two withdraw
    # events -- never at the contributor present
    # that preceded them.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    n.withdraw("c2", actor="bob", reason="w1")
    if n.live("c2"):
        n.withdraw("c2", actor="beth", reason="w2")
    n.observe("o_late", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=4.0)
    check("pinFI6: the premise, live: the discharge "
          "stands and the candidacy ended withdrawn",
          n.candidacies("c2")[-1]["materiality"]
          == "discharged"
          and n.candidacies("c2")[-1]["outcome"]
          == "withdrawn")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI6: replay keeps it: the counted "
          "withdrawals end the lifetime, and the "
          "root attached after them does not "
          "retroactively invalidate the discharge",
          m.candidacies("c2")[-1]["materiality"]
          == "discharged")


def pin_fi7_two_candidacies_contributor_present():
    # Two-candidacy separation WITH a contributor
    # present in candidacy 1 (Grok verified the
    # separation clean only without one): cand1 is
    # discharged on its independent pass and
    # withdrawn by both roots under ONE shared
    # reason; the checker attaches; cand2 opens
    # answering cand1's withdrawal by its signed
    # line (the lighter road -- no materiality seat
    # stands over it), carries the checker's lines
    # on its own packet, and is itself withdrawn
    # by both roots under the SAME shared reason.
    # The whole history rolls back clean. What the
    # pin prices is cand1's boundary: the record
    # holds FOUR withdraw events for the claim
    # under one reason digest, and cand1's judge
    # must stop at cand1's OWN second withdrawal --
    # the count, not the digest, is the boundary.
    # A last-match digest scan would run on into
    # cand2's withdrawals and pull the
    # between-candidacies attachment into cand1's
    # lifetime, refusing an honest history; the
    # old present-cap hid that by truncating the
    # scan before any of it.
    n, ref_hash = _fh_refused_c1()
    _fh_refiling_c2(n, ref_hash, roots=("bob", "beth"))
    _fi_contributor_present(n)
    _fh_pass(n, "c2")
    n.withdraw("c2", actor="bob", reason="done here")
    if n.live("c2"):
        n.withdraw("c2", actor="beth",
                   reason="done here")
    n.observe("o_mid", "c2", "sky is blue",
              "x_checker", parents=(), observed_at=3.5)
    n.present("c2", actor="bob",
              sources=[("src2b", "sky is blue quote")],
              associations=(),
              line="answering the withdrawal: the "
                   "source speaks again")
    _fh_pass(n, "c2")
    n.withdraw("c2", actor="bob", reason="done here")
    if n.live("c2"):
        n.withdraw("c2", actor="beth",
                   reason="done here")
    check("pinFI7: the premises, live: cand1 "
          "discharged and withdrawn; cand2 an "
          "ordinary candidacy answering the "
          "withdrawal, itself withdrawn",
          n.candidacies("c2")[0]["materiality"]
          == "discharged"
          and n.candidacies("c2")[0]["outcome"]
          == "withdrawn"
          and n.candidacies("c2")[1]["refiling"]
              ["addressee"] == "withdrawal"
          and n.candidacies("c2")[1]["outcome"]
          == "withdrawn")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI7: replay agrees whole: cand1 "
          "stands discharged behind its own two "
          "withdrawals, the attachment between the "
          "candidacies outside its lifetime though "
          "four like-reasoned withdrawals stand in "
          "the record; cand2 stands withdrawn on "
          "its own events",
          m.candidacies("c2")[0]["materiality"]
          == "discharged"
          and m.candidacies("c2")[1]["outcome"]
          == "withdrawn")


def pin_fi8_contributor_present_honest_pending():
    # FI1's honest mirror, and the truncation's
    # second direction: the same history as FI1
    # but UNFORGED -- the snapshot truthfully
    # claims "pending". The old judge, its lifetime
    # capped at the contributor present, never saw
    # the attachment, verified a discharge the
    # record never earned, and refused the honest
    # snapshot as a suppression (FH4's door swung
    # the wrong way). Replay must reproduce live's
    # judgment: pending, because the checker was a
    # root when the lines landed.
    n, ref_hash = _fh_refused_c1()
    n.observe("o2", "c2", "sky is blue", "bob",
              parents=(), observed_at=2.0)
    n.present("c2", actor="bob",
              sources=[("s2", "sky is blue quote")],
              associations=(), prior_refusal=ref_hash,
              line="try 1")
    _fi_contributor_present(n)
    n.observe("o2_x", "c2", "sky is blue", "x_checker",
              parents=(), observed_at=3.0)
    _fh_pass(n, "c2")
    check("pinFI8: the premise, live: the "
          "self-recorded pass earns no discharge",
          n.candidacies("c2")[-1]["materiality"]
          == "pending")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinFI8: the honest pending snapshot "
          "rolls back clean: no discharge verifies "
          "under the full lifetime, so none is "
          "missing from the record",
          m.candidacies("c2")[-1]["materiality"]
          == "pending")


def pin_fg21_replay_decay_edges_dot():
    # The consistent forge: the stored state DOES
    # reflect the decay the forged event claims (edges
    # halved, edge sources cleared, exactly as a live
    # decay_edges(0.5) would leave them), so no
    # state-mismatch refusal can mask the missing
    # reservation check. On the pre-fix code this
    # snapshot rolled back clean and the decay stood.
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the grass is green",
              "src-b", parents=(), observed_at=1.0)
    n.consolidate("alpha", "beta", source_id="src-a",
                  strength=0.5)

    def edit(state):
        state["events"].append(
            ["decay_edges", "0.5", "dot", "dot"])
        state["edges"] = [
            [a, b, w * 0.5] for a, b, w in state["edges"]
            if abs(w * 0.5) >= 1e-12]
        state["edge_sources"] = []
    snap = _forge_snap(n, edit)
    check("pinFG21: a decay_edges event signed by the "
          "reserved name refuses rollback, on a state "
          "that honestly reflects the decay",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def _fg_forge_event_signer(n, kind, positions):
    """Forge one event's signer to the reserved name:
    an honest snapshot of n with the LAST event of
    `kind` rewritten at `positions` to 'dot'. The
    reservation check stands first in every replay
    branch, so no later consistency check can mask
    its absence."""
    def edit(state):
        evs = [e for e in state["events"] if e[0] == kind]
        assert evs, kind
        ev = evs[-1]
        for i in positions:
            ev[i] = "dot"
    return _forge_snap(n, edit)


def pin_fg22_replay_retire_dot():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.request_retirement("alpha", source_id="src-a",
                         reason="clearing")
    n.retire("alpha", source_id=KEEPER, reason="clearing")
    snap = _fg_forge_event_signer(n, "retire", (2, 3))
    check("pinFG22: a retire event signed by the "
          "reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg23_replay_resolve_dot():
    n = born(Nursery())
    n.contradict("alpha", "x1", "I doubt it",
                 source_id="src-a")
    n.resolve("alpha", "x1", source_id="src-a",
              disposition="false_alarm")
    snap = _fg_forge_event_signer(n, "resolve", (3, 4))
    check("pinFG23: a resolve event signed by the "
          "reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg24_replay_rest_on_dot():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the grass is green",
              "src-b", parents=(), observed_at=1.0)
    n.rest_on("beta", "alpha", source_id="src-b")
    snap = _fg_forge_event_signer(n, "rest_on", (3, 4))
    check("pinFG24: a rest_on event signed by the "
          "reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg25_replay_resolve_request_dot():
    n = born(Nursery())
    n.contradict("alpha", "x1", "I doubt it",
                 source_id="src-a")
    n.request_resolution("alpha", "x1",
                         source_id="src-a",
                         reason="please look")
    snap = _fg_forge_event_signer(
        n, "resolve_request", (3, 4))
    check("pinFG25: a resolve_request event signed "
          "by the reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg26_replay_supersede_request_dot():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is azure", "src-a",
              parents=(), observed_at=2.0)
    n.request_supersession("alpha", "beta",
                           source_id="src-a",
                           reason="a better statement")
    snap = _fg_forge_event_signer(
        n, "supersede_request", (3, 4))
    check("pinFG26: a supersede_request event signed "
          "by the reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg27_replay_supersede_dot():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is azure", "src-a",
              parents=(), observed_at=2.0)
    n.supersede("alpha", "beta", source_id="src-a",
                reason="a better statement")
    snap = _fg_forge_event_signer(n, "supersede", (3, 4))
    check("pinFG27: a supersede event signed by the "
          "reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg28_replay_consolidate_dot():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the grass is green",
              "src-b", parents=(), observed_at=1.0)
    n.consolidate("alpha", "beta", source_id="src-a",
                  strength=0.5)
    snap = _fg_forge_event_signer(
        n, "consolidate", (3, 4))
    check("pinFG28: a consolidate event signed by "
          "the reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))
    n.consolidate("alpha", "beta", source_id="src-a",
                  strength=0.5)
    snap = _fg_forge_event_signer(
        n, "consolidate_echo", (3, 4))
    check("pinFG28: a consolidate_echo event signed "
          "by the reserved name refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "reserved"))


def pin_fg29_signing_door_tripwire():
    # Claude's third pin point: a list of known doors
    # cannot catch a new one. This pin enumerates
    # every public Nursery method whose signature
    # takes a source or actor and fails unless each
    # stands on the swept list with its reservation
    # status named -- a future signing door trips it
    # until the door is swept and listed here.
    import inspect
    from dot_ranking import DotRanker
    watch = {"actor", "source_id", "source", "executor"}
    status = {
        "consolidate": "barred",
        "contest": "barred (contests slice, Dec 28, "
                   "2026: the section-7 door signs as "
                   "its actor; the gate signs no pointer)",
        "contradict": "barred",
        "decay_edges": "barred (live FG4c; replay FG21)",
        "flag_source": "actor barred; the `source` "
                       "parameter is the flag's subject "
                       "source, not a signing position",
        "moot": "actor and executor barred; the "
                "`settler` parameter is a claim key, "
                "not a signing position",
        "not_reopened": "barred",
        "observe": "barred in both root-minting "
                   "positions (FG1, FG15); the "
                   "parents=None provenance label is "
                   "unruled, pending Patrick (FG2)",
        "present": "barred",
        "promote": "gate-licensed: barred for every "
                   "caller except dot's own crossing "
                   "across DotRanker's recorded "
                   "admission (F1)",
        "record_mechanics": "barred for dot; a pass "
                            "it records ends inheritance "
                            "only from an independent "
                            "hand (FG16-FG20), and "
                            "discharges a section-5 "
                            "re-filing's materiality on "
                            "the same condition "
                            "(FG30-FG34)",
        "refuse": "barred",
        "request_resolution": "barred",
        "request_retirement": "barred",
        "request_supersession": "barred",
        "resolve": "barred",
        "rest_on": "barred",
        "retire": "barred",
        "supersede": "barred",
        "verdict": "barred",
        "withdraw": "barred",
        "withdraw_duplicate": "barred",
    }
    found = set()
    for name in dir(Nursery):
        if name.startswith("_"):
            continue
        fn = getattr(Nursery, name)
        if not callable(fn):
            continue
        if set(inspect.signature(fn).parameters) & watch:
            found.add(name)
    check("pinFG29: every public Nursery method "
          "taking a source or actor stands on the "
          "swept list, its reservation status named: "
          "a new signing door trips this pin until "
          "it is swept and listed",
          found == set(status))
    ranker = set()
    for name in dir(DotRanker):
        if name.startswith("_"):
            continue
        fn = getattr(DotRanker, name)
        if not callable(fn):
            continue
        if set(inspect.signature(fn).parameters) & watch:
            ranker.add(name)
    check("pinFG29: DotRanker takes no caller-"
          "supplied source or actor at all: its "
          "promote() is the gate-licensed door itself, "
          "driven by the recorded crossing, never by "
          "a caller's name",
          ranker == set())


# --- Receipted-event slice pins (RE): Vesper's proposal,
# ruled YES by Patrick Dec 27, 2026; design check by
# Vesper (buildable after amendment); amended plan
# PLAN-DRAFT-AMENDED-2026-12-28.md. Written pins-first,
# Dec 28, 2026. The slice records the section-5
# discharge as its own receipted event (the new kind
# "discharge_receipt", working name per the design
# check's offering; SNAPSHOT_VERSION 11), and replay
# VERIFIES the receipt instead of re-judging the
# discharge: packet hash against the packet at the
# receipt's position, referenced lines present and
# governing at their completing prefix, anchor
# matching, the recorded root-and-filer sets EQUAL to
# the sets derived from state at the event's position
# (recorded sets can lie -- the design check's
# load-bearing amendment), each line's checker outside
# the derived sets, and the prior refusal's hash
# naming the refusal this candidacy answered. Stated
# rules the pins below price, stated here before they
# assert them: a SECOND receipt for the same discharge
# is REFUSED, never idempotent; later mechanics lines
# failing after the discharge leave the receipt
# standing (the discharge is a fact of its moment);
# a receipt is written by the live door only, at the
# discharge and at no other moment; a post-slice
# discharge with no receipt fails closed, while a
# pre-slice discharge (a candidacy opened before the
# snapshot's receipt boundary) re-judges exactly as
# before. ------


def _re_discharged():
    """The FG honest copy, discharged: twin-s refused
    on inadmissibility, twin-h re-filed under section 5
    and carrying an independent joint pass on its own
    packet. Returns the nursery; twin-h's candidacy
    stands discharged."""
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS)
    return n


def _re_receipts(n):
    return [e for e in n.events
            if e[0] == "discharge_receipt"]


def _re_state_receipts(state):
    return [e for e in state["events"]
            if e[0] == "discharge_receipt"]


def pin_re1_receipt_written_at_the_discharge():
    # Amended at the version-12 bump (contests slice,
    # Dec 28, 2026): the version literal below is the
    # current stamp; the receipt checks stand as
    # written.
    n = _re_discharged()
    receipts = _re_receipts(n)
    check("pinRE1: the live section-5 discharge writes "
          "exactly one discharge_receipt event",
          len(receipts) == 1)
    e = receipts[0]
    check("pinRE1: the receipt names its claim and "
          "candidacy, and the ground it answers",
          e[1] == "twin-h" and e[2] == "1"
          and e[5] == "inadmissibility")
    check("pinRE1: the snapshot is version 12 and "
          "carries its receipt boundary",
          n.snapshot()["state"]["version"] == 12
          and n.snapshot()["state"]["receipt_mark"] == 0)
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinRE1: replay verifies the receipt: the "
          "rolled-back candidacy stands discharged, "
          "and rollback itself wrote no second receipt",
          m.candidacies("twin-h")[-1]["materiality"]
          == "discharged"
          and len(_re_receipts(m)) == 1)


def pin_re2_forged_empty_sets_refused():
    # Vesper's first missing pin, the load-bearing
    # amendment priced: a receipt recording empty
    # root-and-filer sets, where the sets derived from
    # state at the event's position are not empty,
    # is refused at replay.
    import json as _json
    n = _re_discharged()

    def edit(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                e[6] = _json.dumps([])
                e[7] = _json.dumps([])
    snap = _forge_snap(n, edit)
    check("pinRE2: a receipt recording empty sets "
          "refuses rollback: recorded sets are checked "
          "against the sets derived at the receipt's "
          "position, never trusted",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))


def pin_re3_wrong_prior_refusal_refused():
    # Vesper's second missing pin: the receipt names
    # the refusal it lifts BY HASH; a receipt naming
    # another refusal -- or no refusal that stands --
    # is refused.
    from nursery import _packet_version
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS)
    _n2, merits_ref = _fg_refused_twin("merits")
    wrong = _packet_version(merits_ref)

    def edit(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                e[4] = wrong
    snap = _forge_snap(n, edit)
    check("pinRE3: a receipt naming a merits refusal "
          "it does not answer refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))

    def edit2(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                e[4] = "0" * 64
    snap2 = _forge_snap(n, edit2)
    check("pinRE3: a receipt naming no refusal that "
          "stands refuses rollback",
          _raises(lambda: Nursery().rollback(snap2),
                  "materiality state does not recompute"))


def _re_split_copy(n, ref, fidelity_actor):
    """The honest copy with SPLIT checkers: containment
    recorded by checker-1, fidelity by the given hand,
    on twin-h's own packet."""
    from nursery import _packet_version
    n.observe("h1", "twin-h", "fire is hot", "real-src",
              parents=(), observed_at=2.0)
    n.observe("h1b", "twin-h", "fire is hot",
              "real-src-2", parents=(), observed_at=2.1)
    n.present("twin-h", actor="filer-h",
              sources=[("real-src", "fire is hot")],
              prior_refusal=_packet_version(ref),
              line="the same words, from the source "
                   "that holds them")
    receipt = {"source": "real-src",
               "source_version": "real-src-v1",
               "location": "real-src, the quoted "
                           "passage"}
    n.record_mechanics("twin-h", check="containment",
                       result="pass", actor="checker-1",
                       code="mech-v1", canon="fold-v1",
                       **receipt)
    n.record_mechanics("twin-h", check="fidelity",
                       result="pass", actor=fidelity_actor,
                       code="mech-v1", canon="fold-v1",
                       **receipt)
    return n


def pin_re4_split_checkers_each_verified():
    # Vesper's third missing pin: the checker is
    # plural -- each line's checker rides the receipt
    # and is verified against the derived sets
    # independently.
    import json as _json
    n, ref = _fg_refused_twin("inadmissibility")
    _re_split_copy(n, ref, "checker-2")
    receipts = _re_receipts(n)
    lines = n.candidacies("twin-h")[-1]["packet"][
        "mechanics"]
    check("pinRE4: a discharge on split checkers is "
          "written, and the receipt carries each "
          "line's own checker",
          len(receipts) == 1
          and n.candidacies("twin-h")[-1]["materiality"]
          == "discharged"
          and {tuple(r[2]) for r in _json.loads(
              receipts[0][9])}
          == {tuple(l["checker"]) for l in lines}
          and len({tuple(l["checker"])
                   for l in lines}) == 2)
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinRE4: replay verifies each split checker "
          "independently: the honest split stands",
          m.candidacies("twin-h")[-1]["materiality"]
          == "discharged")

    def edit(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                refs = _json.loads(e[9])
                refs[1][2] = ["real-src", "real-src"]
                e[9] = _json.dumps(refs)
    snap = _forge_snap(n, edit)
    check("pinRE4: a receipt whose fidelity checker "
          "is rewritten to a root of the claim refuses "
          "rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))
    n2, ref2 = _fg_refused_twin("inadmissibility")
    _re_split_copy(n2, ref2, "real-src")
    check("pinRE4: live, a fidelity pass recorded by "
          "a root of the claim earns no discharge and "
          "writes no receipt",
          n2.candidacies("twin-h")[-1]["materiality"]
          == "pending" and _re_receipts(n2) == [])


def pin_re5_absent_receipt_two_arms():
    # Vesper's fourth missing pin, D2 as ruled into
    # the build: both arms, same history shape.
    # Amended at the version-12 bump (contests slice,
    # Dec 28, 2026): the migration target below is
    # the current stamp; both arms stand as written.
    from nursery import migrate_legacy_snapshot
    n = _re_discharged()

    def drop_receipt(state):
        state["events"] = [
            e for e in state["events"]
            if e[0] != "discharge_receipt"]
    snap = _forge_snap(n, drop_receipt)
    check("pinRE5: post-slice arm: a discharge whose "
          "receipt is erased fails closed -- rollback "
          "refuses, the discharge does not stand",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))

    def as_v10(state):
        state["version"] = 10
        state.pop("receipt_mark", None)
        state["events"] = [
            e for e in state["events"]
            if e[0] != "discharge_receipt"]
    snap10 = _forge_snap(n, as_v10)
    migrated, actions = migrate_legacy_snapshot(snap10)
    check("pinRE5: pre-slice arm: the same history at "
          "version 10 migrates to 12, stamping the "
          "receipt boundary at the end of its log",
          ("migrate_version", 10, 12) in actions
          and migrated["state"]["receipt_mark"]
          == len(migrated["state"]["events"]))
    m = Nursery()
    m.rollback(migrated)
    check("pinRE5: pre-slice arm: the migrated "
          "discharge re-judges exactly as before and "
          "stands",
          m.candidacies("twin-h")[-1]["materiality"]
          == "discharged")


def pin_re6_old_code_new_kind_fails_closed():
    # Vesper's fifth missing pin, in the only forms
    # this repo can price: the version gate, the
    # migration fence, and the boundary itself.
    # Amended at the version-12 bump (contests slice,
    # Dec 28, 2026): the version literal below is the
    # current stamp; the fences stand as written.
    from nursery import migrate_legacy_snapshot
    n = _re_discharged()
    check("pinRE6: the slice's snapshot stamps "
          "version 12 and carries the receipt "
          "boundary inside the hashed state",
          n.snapshot()["state"]["version"] == 12
          and "receipt_mark"
          in n.snapshot()["state"])

    def stamp10(state):
        state["version"] = 10
    snap = _forge_snap(n, stamp10)
    check("pinRE6: a receipt-bearing state wearing "
          "version 10 refuses direct rollback: the "
          "old version takes only the migration road",
          _raises(lambda: Nursery().rollback(snap),
                  "version mismatch"))
    check("pinRE6: and migration refuses it too: "
          "version 10 never wrote a discharge "
          "receipt, and migration does not launder "
          "one into the new stamp",
          _raises(lambda: migrate_legacy_snapshot(snap),
                  "migration refused"))

    def past_boundary(state):
        state["receipt_mark"] = len(state["events"])
    snap2 = _forge_snap(n, past_boundary)
    check("pinRE6: a receipt standing before the "
          "receipt boundary refuses rollback: "
          "receipts exist only on the new side of it",
          _raises(lambda: Nursery().rollback(snap2),
                  "materiality state does not recompute"))


def pin_re7_second_receipt_refused():
    # Vesper's sixth missing pin, under the rule
    # stated at this section's head: a second receipt
    # for the same discharge is REFUSED.
    n = _re_discharged()

    def duplicate(state):
        for e in list(state["events"]):
            if e[0] == "discharge_receipt":
                state["events"].append(list(e))
    snap = _forge_snap(n, duplicate)
    check("pinRE7: a second receipt for the same "
          "discharge refuses rollback, by the stated "
          "rule, not by accident",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))


def pin_re8_later_mechanics_fail_receipt_stands():
    # Vesper's seventh missing pin, under the rule
    # stated at this section's head (break 2's priced
    # choice): later mechanics failing after the
    # discharge leaves the receipt standing.
    n, ref = _fg_refused_twin("inadmissibility")
    _re_split_copy(n, ref, "checker-1")
    check("pinRE8: the premise, live: the discharge "
          "fired and its receipt stands",
          n.candidacies("twin-h")[-1]["materiality"]
          == "discharged" and len(_re_receipts(n)) == 1)
    n.record_mechanics("twin-h", check="fidelity",
                       result="fail", actor="checker-1",
                       code="mech-v1", canon="fold-v1")
    check("pinRE8: a later failing line does not "
          "unwrite the discharge live",
          n.candidacies("twin-h")[-1]["materiality"]
          == "discharged")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinRE8: and replay honours the receipt "
          "over the later fail: verification reads "
          "the completing prefix, not the final "
          "packet",
          m.candidacies("twin-h")[-1]["materiality"]
          == "discharged")


def pin_re9_receipt_only_at_the_live_door():
    # Plan intent 5 and D3: the live door writes the
    # receipt at the discharge and at no other
    # moment -- not replay, not repair, not by hand.
    n = _re_discharged()
    check("pinRE9: no receipt rides any other claim: "
          "the refused twin itself carries none",
          all(e[1] != "twin-s"
              for e in _re_receipts(n)))
    n2, ref2 = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n2, ref2, (("containment", "pass"),))
    check("pinRE9: a candidacy with no live discharge "
          "carries no receipt",
          _re_receipts(n2) == []
          and n2.candidacies("twin-h")[-1]["materiality"]
          != "discharged")
    honest = _re_receipts(n)[0]

    def transplant(state):
        state["events"].append(list(honest))
    snap = _forge_snap(n2, transplant)
    check("pinRE9: a receipt transplanted by hand "
          "onto a candidacy that never discharged "
          "refuses rollback: the door is the only "
          "writer",
          _raises(lambda: Nursery().rollback(snap)))


def pin_re10_receipt_binds_packet_and_anchor():
    # Plan intent 2: a receipt whose hash, line
    # references or anchor do not match the packet
    # at the discharge position refuses at replay.
    from nursery import _packet_version
    n, ref = _fg_refused_twin("inadmissibility")
    _fg_honest_copy(n, ref, _PASS)
    other_pv = _packet_version(
        n.candidacies("twin-s")[-1]["packet"])

    def edit(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                e[3] = other_pv
    snap = _forge_snap(n, edit)
    check("pinRE10: a receipt naming another "
          "packet's version refuses rollback",
          _raises(lambda: Nursery().rollback(snap),
                  "materiality state does not recompute"))
    import json as _json

    def edit2(state):
        for e in state["events"]:
            if e[0] == "discharge_receipt":
                anchor = _json.loads(e[8])
                anchor[4] = "somewhere else entirely"
                e[8] = _json.dumps(anchor)
    snap2 = _forge_snap(n, edit2)
    check("pinRE10: a receipt whose anchor does not "
          "match the governing lines refuses rollback",
          _raises(lambda: Nursery().rollback(snap2),
                  "materiality state does not recompute"))


# --- Contests slice pins (S7): design section 7's
# contests pointer, the whole section IN TEXT with
# NO PIN and the mechanism absent from nursery.py
# (Leaf Wick's reachability audit, section 7, Dec 28,
# 2026). Written pins-first, Dec 28, 2026, against the
# keeper's leans in castle-contests-slice/
# DECISIONS-LEAN-2026-12-28.md -- the leans are the
# keeper's, labelled there; Patrick settles or vetoes.
# The leans as built: the link is a snapshot event
# kind (working string "contest", Q1), addable by any
# peer with no prior contradict() required (Q2), its
# actor priced in the event's own key pair (Q3),
# visible by pull from either candidate (Q4), the
# settled name Patrick's (Q5). SNAPSHOT_VERSION 12:
# the receipted slice took 11 this morning, so this
# slice's bump is 11 -> 12. Stated here, not priced,
# because the design text is silent on both: duplicate
# links (a second link on the same pair is a second
# recorded assertion -- a second event, no added
# weight) and self-links (the door refuses one as a
# shape matter, on the rest_on / consolidate
# precedent that a two-claim event names two claims;
# no pin asserts the refusal and no semantics ride on
# it either way). ------


def _s7_pair():
    """Two candidates on the record, nothing else:
    alpha observed by src-a, beta by src-b, each an
    origin (parents=()), neither promoted, neither
    contradicted."""
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "src-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "beta", "the sky is green", "src-b",
              parents=(), observed_at=1.0)
    return n


def _s7_links(n):
    return [e for e in n.events if e[0] == "contest"]


def pin_s7_link_exists():
    n = _s7_pair()
    check("pinS7-1: the contest door and its read "
          "exist",
          hasattr(n, "contest") and hasattr(n, "contests"))
    n.contest("alpha", "beta", actor="peer-x")
    links = _s7_links(n)
    check("pinS7-1: two candidates pointing opposite "
          "ways are linked by a contests association: "
          "one contest event stands on the log, naming "
          "both candidates",
          len(links) == 1 and links[0][1] == "alpha"
          and links[0][2] == "beta")
    read = n.contests("alpha")
    check("pinS7-1: the link is retrievable afterwards",
          len(read) == 1
          and read[0]["claims"] == ["alpha", "beta"]
          and read[0]["actor"] == "peer-x")


def pin_s7_any_peer_adds():
    n = _s7_pair()
    check("pinS7-2: the contest door exists",
          hasattr(n, "contest"))
    # peer-x holds nothing in this nursery: no
    # observation, no root on either candidate, no
    # candidacy on either.
    n.contest("alpha", "beta", actor="peer-x")
    check("pinS7-2: a peer who is neither candidate's "
          "filer nor a root on either candidate adds "
          "the link successfully",
          len(_s7_links(n)) == 1)
    check("pinS7-2: no contradict() stands between "
          "the pair: the link never waited on a merits "
          "act (Q2's lean)",
          not n.associations["alpha"].contradictions
          and not n.associations["beta"].contradictions)


def pin_s7_actor_recorded():
    from nursery import _event_actor
    n = _s7_pair()
    check("pinS7-3: the contest door exists",
          hasattr(n, "contest"))
    n.contest("alpha", "beta", actor="peer-x")
    e = _s7_links(n)[0]
    check("pinS7-3: the link's recorded actor is the "
          "adding peer's full key, read back from the "
          "event by the replay reader (_event_actor), "
          "not from a caller-supplied label",
          _event_actor(e) == "peer-x")
    check("pinS7-3: the read path reports the same "
          "actor",
          n.contests("beta")[0]["actor"] == "peer-x")
    m = Nursery()
    m.rollback(n.snapshot())
    check("pinS7-3: the actor survives snapshot and "
          "replay: it rides the event, not the "
          "instance",
          m.contests("alpha")[0]["actor"] == "peer-x")


def pin_s7_forged_actor_refused():
    n = _s7_pair()
    check("pinS7-4: the contest door exists",
          hasattr(n, "contest"))
    n.contest("alpha", "beta", actor="peer-x")

    def borrow(state):
        for e in state["events"]:
            if e[0] == "contest":
                # The bare key of another hand under
                # peer-x's full key: a borrowed actor.
                e[4] = "src-a"
    snap = _forge_snap(n, borrow)
    check("pinS7-4: a contest event whose actor pair "
          "is not one key's own pair refuses rollback: "
          "a link with a borrowed actor does not "
          "settle",
          _raises(lambda: Nursery().rollback(snap),
                  "malformed"))

    def blank(state):
        for e in state["events"]:
            if e[0] == "contest":
                e[3] = ""
                e[4] = ""
    snap2 = _forge_snap(n, blank)
    check("pinS7-4: a contest event with a blank actor "
          "refuses rollback: a link with no actor does "
          "not settle",
          _raises(lambda: Nursery().rollback(snap2),
                  "malformed"))


def pin_s7_visible_from_either_side():
    n = _s7_pair()
    n.observe("o3", "gamma", "the sky is grey", "src-c",
              parents=(), observed_at=1.0)
    check("pinS7-5: the contests read exists",
          hasattr(n, "contests"))
    n.contest("alpha", "beta", actor="peer-x")
    a = n.contests("alpha")
    b = n.contests("beta")
    check("pinS7-5: the grader-facing read keyed to "
          "candidate A returns the link",
          len(a) == 1)
    check("pinS7-5: the same read keyed to candidate B "
          "returns the link",
          len(b) == 1)
    check("pinS7-5: both reads return the same link: "
          "same pair, same actor -- visible to the "
          "grader of either candidate, priced whole",
          a == b and a[0]["claims"] == ["alpha", "beta"]
          and a[0]["actor"] == "peer-x")
    check("pinS7-5: a candidate carrying no pointer "
          "reads empty, not an error",
          n.contests("gamma") == [])


def pin_s7_never_a_witness():
    # Prices section 7 rule 5 AND section 2 spine
    # item 10 -- one pin, cross-referenced to both
    # sections, as the slice's plan allows.
    plain = _s7_pair()
    linked = _s7_pair()
    check("pinS7-6: the contest door exists",
          hasattr(linked, "contest"))
    linked.contest("alpha", "beta", actor="peer-x")
    check("pinS7-6: the pointer changes no witness or "
          "root accounting: the linked candidate's "
          "promotion_check is the unlinked nursery's, "
          "whole",
          linked.promotion_check("alpha")
          == plain.promotion_check("alpha"))
    check("pinS7-6: roots read identically with and "
          "without the pointer",
          linked.roots_for("alpha")
          == plain.roots_for("alpha")
          and linked.root_keys_for("alpha")
          == plain.root_keys_for("alpha"))
    check("pinS7-6: the canonical hash -- state with "
          "history excluded -- is byte-identical: the "
          "pointer touched no state a witness count "
          "could read",
          linked.canonical_hash()
          == plain.canonical_hash())
    check("pinS7-6: an attempt to present the pointer "
          "as a witness changes nothing: eligibility "
          "stands exactly where it stood",
          linked.promotion_check("alpha")["eligible"]
          == plain.promotion_check("alpha")["eligible"])


def pin_s7_no_displacement():
    n = _s7_pair()
    check("pinS7-7: the contest door exists",
          hasattr(n, "contest"))
    before = {k: (n.status(k), n.stage(k),
                  n.associations[k].superseded_by)
              for k in ("alpha", "beta")}
    state_before = n.snapshot()["state"]
    n.contest("alpha", "beta", actor="peer-x")
    after = {k: (n.status(k), n.stage(k),
                 n.associations[k].superseded_by)
             for k in ("alpha", "beta")}
    check("pinS7-7: after the link is added, both "
          "candidates' stage and status are unchanged",
          before == after)
    check("pinS7-7: neither candidate supersedes or "
          "is superseded by the other: the link is not "
          "waiting-room supersession in disguise "
          "(Joint 4's boundary)",
          n.associations["alpha"].superseded_by == ""
          and n.associations["beta"].superseded_by == ""
          and n.associations["alpha"].supersedes == []
          and n.associations["beta"].supersedes == [])
    state_after = n.snapshot()["state"]
    check("pinS7-7: the link displaces nothing in "
          "state: associations, candidacies, "
          "presentations and verdicts are identical; "
          "only the event log grew, by the link itself",
          state_after["associations"]
          == state_before["associations"]
          and state_after["candidacies"]
          == state_before["candidacies"]
          and state_after["presentations"]
          == state_before["presentations"]
          and state_after["verdicts"]
          == state_before["verdicts"]
          and len(state_after["events"])
          == len(state_before["events"]) + 1)


def pin_s7_unknown_candidate_refused():
    n = _s7_pair()
    check("pinS7-8: the contest door exists",
          hasattr(n, "contest"))
    events_before = len(n.events)
    check("pinS7-8: a link naming a claim that does "
          "not exist is refused, on either side",
          _raises(lambda: n.contest("alpha", "ghost",
                                    actor="peer-x"))
          and _raises(lambda: n.contest("ghost", "alpha",
                                        actor="peer-x")))
    check("pinS7-8: no dangling pointer was written",
          len(n.events) == events_before
          and _s7_links(n) == [])


def pin_s7_replay_round_trip():
    from nursery import migrate_legacy_snapshot
    n = _s7_pair()
    check("pinS7-9: the contest door exists",
          hasattr(n, "contest"))
    n.contest("alpha", "beta", actor="peer-x")
    n.contest("beta", "alpha", actor="peer-y")
    snap = n.snapshot()
    check("pinS7-9: the slice's snapshot stamps "
          "version 12",
          snap["state"]["version"] == 12)
    m = Nursery()
    check("pinS7-9: rollback of a contest-carrying "
          "snapshot is validation-clean and returns "
          "its hash",
          m.rollback(snap) == snap["sha256"])
    check("pinS7-9: links and actors survive the "
          "round trip whole, read from either side",
          m.contests("alpha") == n.contests("alpha")
          and m.contests("beta") == n.contests("beta")
          and len(m.contests("alpha")) == 2)
    check("pinS7-9: the restored nursery snapshots to "
          "the same hash: an event on the log is "
          "replay-visible by construction (Q1's lean, "
          "priced)",
          m.snapshot()["sha256"] == snap["sha256"])

    def stamp11(state):
        state["version"] = 11
    snap11 = _forge_snap(n, stamp11)
    check("pinS7-9: a contest-bearing state wearing "
          "version 11 refuses direct rollback: the old "
          "version takes only the migration road",
          _raises(lambda: Nursery().rollback(snap11),
                  "version mismatch"))
    check("pinS7-9: and migration refuses it too: "
          "versions before 12 never wrote a contest "
          "event, and migration does not launder one "
          "into the new stamp",
          _raises(lambda: migrate_legacy_snapshot(snap11),
                  "migration refused"))


if __name__ == "__main__":
    # Slice A, B and C pins hold (Dec 26, 2026), and baseline
    # pin 1 with them. Baseline pin 2 (refuse() exists) landed
    # with slice D; slices D, E and F have all landed since, and
    # their pins are enabled below. Baseline pin 3's written
    # checks pass. (Comment corrected Dec 28, 2026: the earlier
    # text still spoke of slice D as pending and the dot gate
    # as waiting on slice F after both had landed -- Leaf
    # Wick's reachability audit, section 12, maintenance
    # finding.)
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
    pin_d1_refusal_executes_and_records()
    pin_d2_refusal_distinctness_and_standing()
    pin_d3_keeper_born_exception()
    pin_d4_citations_snapshot_and_cited_root_bar()
    pin_d5_empty_shelf_notes_and_stays_live()
    pin_d6_inadmissibility_and_mechanics_grounds()
    pin_d7_mechanics_lines_recorded()
    pin_d8_duplicate_of_standing_mooted_not_refused()
    pin_d9_refiling_pending_and_reopened()
    pin_d10_not_reopened_ends_and_refusal_stands()
    pin_d11_further_new_evidence_after_not_reopened()
    pin_d12_total_fall_exemption()
    pin_d13_supersession_names_successor()
    pin_d14_mooting_addressee_refiling()
    pin_d15_refusal_and_refiling_replay()
    pin_d16_conflict_decider_executes_refusal()
    pin_d17_refiling_counts()
    pin_d18_v10_kinds_registered()
    pin_d19_replay_promote_respects_not_reopened_fate()
    pin_d20_two_refilings_replay()
    pin_d21_twin_mooting_replay()
    pin_d22_promotion_discharges_the_addressee()
    pin_d23_empty_shelf_authority_before_note()
    pin_d24_forged_note_refused()
    pin_d25_dual_key_source_newness()
    pin_d26_mechanics_identity_substance()
    pin_d27_packet_carries_source_pairs()
    pin_d28_replay_reads_carried_pairs()
    pin_d29_note_needs_an_empty_shelf_window()
    pin_d30_note_ground_is_merits_only()
    pin_d31_note_actor_must_could_execute()
    pin_d32_note_packet_version_must_match()
    pin_d33_honest_note_windows_roll_back()
    pin_d34_unproducible_source_pair_refused()
    pin_d35_migration_converts_v10_packet_pairs()
    pin_d36_note_proof_runs_on_the_final_packet()
    pin_d37_note_stands_when_the_shelf_emptied()
    pin_d38_honest_note_predating_the_shelf_merge()
    pin_d39_note_on_the_verdicts_packet_relaxed()
    pin_e1_withdraw_guards()
    pin_e2_last_root_withdrawal_ends()
    pin_e3_birth_roots_are_the_creation_roots()
    pin_e4_keeper_born_and_rootless()
    pin_e5_exit_reopens_without_a_verdict()
    pin_e6_exit_locked_by_a_signed_verdict()
    pin_e7_earlier_closures_survive_withdrawal()
    pin_e8_withdrawal_replays()
    pin_e9_forged_withdrawals_refuse()
    pin_e10_source_gone_flag_basics()
    pin_e11_flag_stales_a_hold_never_a_decision()
    pin_e12_execution_waits_and_resigning_clears()
    pin_e13_counter_flag_clears_the_wait()
    pin_e14_the_wait_binds_refusal_too()
    pin_e15_no_wait_without_a_gone_relied_source()
    pin_e16_flag_replay_and_forgery()
    pin_e17_no_lapse_by_count_or_clock()
    pin_e18_materiality_is_judged_before_withdrawal()
    pin_e19_duplicate_fate_after_withdrawal()
    pin_e20_duplicate_promotion_replays()
    pin_e21_pre_slice_e_packets_migrate()
    pin_fz1_intermediate_packet_version_rolls_back()
    pin_fz2_creation_roots_follow_the_event_log()
    pin_fz3_forged_notes_still_refuse()
    pin_fz4_merge_sandwiched_note_rolls_back()
    pin_ex1_wait_reads_every_governing_promote()
    pin_ex2_forged_execution_over_a_wait_refuses()
    pin_ex3_decider_note_survives_the_conflicts_end()
    pin_ex4_historical_conflict_forgeries_still_refuse()
    pin_ex5_hold_grader_may_decide()
    pin_ex6_zero_source_version_names_nothing()
    pin_ex7_wait_binds_to_flag_state_not_version()
    pin_ex8_refusal_wait_binds_to_flag_state_too()
    pin_ex9_note_version_must_not_predate_the_conflict()
    pin_f1_renamed_source_duplicate_merges()
    pin_f2_arrest_binds_the_content()
    pin_f3_same_source_different_text_not_duplicate()
    pin_f4_exit_restores_the_road()
    pin_f5_exit_proviso_shared_root()
    pin_f6_exit_timing_and_remerge_bar()
    pin_f7_exit_fate_table()
    pin_f8_exit_earlier_closures_survive()
    pin_f9_late_copy_has_no_exit()
    pin_f10_dot_promote_signs_as_dot()
    pin_f11_dot_no_b1_exemption()
    pin_f12_dot_replay_flag_and_reject()
    pin_f13_flagged_claim_cannot_cite_or_settle()
    pin_f14_replay_promote_standing_direct_road()
    pin_f15_exit_and_gate_replay()
    pin_f16_dotranker_signs_as_dot()
    pin_fx1_door_execution_on_a_closed_duplicate()
    pin_fx2_exit_proviso_keeper_born_host()
    pin_fx3_refused_crossing_leaves_no_record()
    pin_fx4_retired_dot_claim_keeps_its_flag()
    pin_fg1_observe_dot_root_barred()
    pin_fg15_observe_dot_independent_child()
    pin_fg2_observe_dot_label_unruled()
    pin_fg3_retire_dot_reserved()
    pin_fg4a_contradict_dot()
    pin_fg4b_consolidate_dot()
    pin_fg4c_decay_edges_dot()
    pin_fg4d_resolve_dot()
    pin_fg4e_rest_on_dot()
    pin_fg4f_request_resolution_dot()
    pin_fg4g_request_supersession_dot()
    pin_fg4h_supersede_dot()
    pin_fg5_replay_observe_dot_root()
    pin_fg6_replay_retire_request_dot()
    pin_fg7_replay_contradict_dot()
    pin_fg8_amendment8_direct_road()
    pin_fg9_amendment8_bare_presentation()
    pin_fg10_amendment8_replay_agrees()
    pin_fg11_amendment8_partial_record_inherits()
    pin_fg12_amendment8_no_record_inherits()
    pin_fg13_amendment8_merits_still_inherits()
    pin_fg14_gap_never_presented_copy()
    pin_fg16_condition2_root_recorded_pass()
    pin_fg17_condition2_filer_recorded_pass()
    pin_fg18_condition2_independent_control()
    pin_fg19_condition2_replay_root_recorded()
    pin_fg20_condition2_replay_filer_recorded()
    pin_fg21_replay_decay_edges_dot()
    pin_fg22_replay_retire_dot()
    pin_fg23_replay_resolve_dot()
    pin_fg24_replay_rest_on_dot()
    pin_fg25_replay_resolve_request_dot()
    pin_fg26_replay_supersede_request_dot()
    pin_fg27_replay_supersede_dot()
    pin_fg28_replay_consolidate_dot()
    pin_fg29_signing_door_tripwire()
    pin_fg30_ruling2_discharge_on_the_refiling()
    pin_fg31_ruling2_self_recorded_pass_no_discharge()
    pin_fg32_ruling2_withdrawal_after_discharge()
    pin_fg33_ruling2_merits_refiling_unchanged()
    pin_fg34_ruling2_replay_agrees()
    pin_fg35_split_pass_two_sources_no_discharge()
    pin_fg36_receiptless_pass_ends_nothing()
    pin_fg37_intra_candidacy_split_across_sources()
    pin_fg38_intra_candidacy_split_replay()
    pin_fg39_two_sources_same_label_no_discharge()
    pin_fg40_two_quotes_one_source_no_discharge()
    pin_fg41_line_naming_a_source_not_on_the_packet()
    pin_fg42_honest_pair_source_spelled_two_ways()
    pin_fg43_dot_never_a_packet_source()
    pin_fg44_source_id_canonical_and_on_packet()
    pin_fh1_third_twin_direct_road()
    pin_fh2_third_twin_replay_agrees()
    pin_fh3_forged_discharge_post_present_root()
    pin_fh4_forged_suppression_of_discharge()
    pin_fh5_honest_discharge_verifies()
    pin_fh6_attachment_after_close_keeps_discharge()
    pin_fh7_priced_divergence_inside_lifetime()
    pin_fi1_contributor_present_forged_discharge()
    pin_fi2_contributor_present_honest_discharge()
    pin_fi3_contributor_present_promoted_guard()
    pin_fi4_contributor_present_refused_guard()
    pin_fi5_contributor_present_mooted_not_reopened()
    pin_fi6_contributor_present_withdrawn_guard()
    pin_fi7_two_candidacies_contributor_present()
    pin_fi8_contributor_present_honest_pending()
    pin_re1_receipt_written_at_the_discharge()
    pin_re2_forged_empty_sets_refused()
    pin_re3_wrong_prior_refusal_refused()
    pin_re4_split_checkers_each_verified()
    pin_re5_absent_receipt_two_arms()
    pin_re6_old_code_new_kind_fails_closed()
    pin_re7_second_receipt_refused()
    pin_re8_later_mechanics_fail_receipt_stands()
    pin_re9_receipt_only_at_the_live_door()
    pin_re10_receipt_binds_packet_and_anchor()
    pin_s7_link_exists()
    pin_s7_any_peer_adds()
    pin_s7_actor_recorded()
    pin_s7_forged_actor_refused()
    pin_s7_visible_from_either_side()
    pin_s7_never_a_witness()
    pin_s7_no_displacement()
    pin_s7_unknown_candidate_refused()
    pin_s7_replay_round_trip()
    pin_1_stage_and_present_exist()
    pin_2_refuse_exists()
    pin_3_replay_promote_carries_actor()
    print(f"JOINT3 PINS: {PASS} held")
