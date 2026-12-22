#!/usr/bin/env python3
"""Provenance gate checks: one ladder, floor, echo, shape, hashes.

Withdrawal (Qwen, Dec 21, 2026): a single effective witness -- or
the same quote relabelled under a new root -- earning or clearing
at working-but-certified withdraws the joint, as does any packet
earning proven, echo earning two roots, an open contradiction
clearing, or malformed shape passing.
Run: python3 python/test_provenance_gate.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from provenance_gate import (check_packet, correction_scan,  # noqa: E402
                             packet_sha256, render)

fails = []
checks = 0


def eq(name, got, want):
    global checks
    checks += 1
    if got != want:
        fails.append(f"{name}: got {got!r} want {want!r}")


def packet(claims, name="t"):
    # Fixtures declare origin (parents=[]) unless a test sets parents
    # itself; the absent-parents case below builds its packet raw.
    import copy
    claims = copy.deepcopy(claims)
    for c in claims:
        for s in c.get("sources", []):
            if isinstance(s, dict):
                s.setdefault("parents", [])
    return {"packet": name, "claims": claims}


SKY = "The sky is blue"
A = {"root": "a", "quote": "The sky is blue."}
B = {"root": "b", "quote": "The sky is blue today."}

# Two independent roots: Nursery working, capped one-ladder ceiling.
r = check_packet(packet([{"id": "w", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A, B]}]), anchored_roots={"a", "b"})
eq("two roots earned ceiling", r["claims"][0]["earned_drawer"],
   "working-but-certified")
eq("two roots nursery working", r["claims"][0]["nursery_status"],
   "working")
eq("two roots clear at ceiling", r["verdict"], "CLEAR TO POST")
eq("receipt hash len", len(r["receipt_sha256"]), 64)
eq("packet hash len", len(r["packet_sha256"]), 64)
eq("two roots root_count", r["claims"][0]["root_count"], 2)
eq("two roots witnesses", r["claims"][0]["witness_count"], 2)

# One ladder: claiming proven blocks however many roots.
r = check_packet(packet([{"id": "w", "claim": SKY, "drawer": "proven",
                          "sources": [A, B]}]), anchored_roots={"a", "b"})
eq("proven claim blocked", r["verdict"], "BLOCKED")
eq("proven never earned", r["claims"][0]["earned_drawer"],
   "working-but-certified")

# Echo: same root twice is one witness, Nursery stays quarantined.
echo = {"root": "one", "quote": "The sky is blue today."}
r = check_packet(packet([{"id": "x", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "one",
                                       "quote": "The sky is blue."},
                                      echo]}]))
eq("echo one root", r["claims"][0]["roots"], ["one"])
eq("echo root_count", r["claims"][0]["root_count"], 1)
eq("echo quarantined", r["claims"][0]["nursery_status"], "quarantine")
eq("echo earns floor not ceiling", r["claims"][0]["earned_drawer"],
   "developing")
eq("echo blocked at ceiling claim", r["verdict"], "BLOCKED")

# Open contradiction disputes and blocks even with two roots.
r = check_packet(packet([{"id": "y", "claim": SKY, "drawer": "reported",
                          "sources": [A, B],
                          "contradictions": [
                              {"id": "c1", "reason": "grey at dawn",
                               "source": "checker"}]}]))
eq("contradiction earned", r["claims"][0]["earned_drawer"], "disputed")
eq("contradiction blocked", r["verdict"], "BLOCKED")

# Resolved contradiction does not dispute.
r = check_packet(packet([{"id": "y", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A, B],
                          "contradictions": [
                              {"id": "c1", "reason": "grey at dawn",
                               "source": "checker", "resolved": True}]}]),
                 anchored_roots={"a", "b"})
eq("resolved contradiction clears", r["verdict"], "CLEAR TO POST")

# Guard: hypothetical quote does not corroborate; cap + eyeball.
r = check_packet(packet([{"id": "z", "claim": SKY, "drawer": "reported",
                          "sources": [{"root": "a", "quote":
                                       "Suppose the sky were blue, "
                                       "rain falls."}]}]))
eq("hypothetical floor", r["claims"][0]["earned_drawer"],
   "developing")
eq("hypothetical blocked at reported", r["verdict"], "BLOCKED")

# No sources: refused, blocked.
r = check_packet(packet([{"id": "n", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": []}]))
eq("no sources refused", r["claims"][0]["earned_drawer"], "refused")
eq("no sources blocked", r["verdict"], "BLOCKED")

# Shape: duplicate ids, unknown drawer, empty quote, non-bool flags.
r = check_packet(packet([
    {"id": "d", "claim": SKY, "drawer": "working-but-certified",
     "sources": [A]},
    {"id": "d", "claim": SKY, "drawer": "working-but-certified",
     "sources": [B]}]))
eq("duplicate id blocked", r["verdict"], "BLOCKED")
eq("duplicate id named", any("duplicate" in e
                             for e in r["shape_errors"]), True)
r = check_packet(packet([{"id": "u", "claim": SKY, "drawer": "certain",
                          "sources": [A]}]))
eq("unknown drawer blocked", r["verdict"], "BLOCKED")
r = check_packet(packet([{"id": "e", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "a", "quote": "  "}]}]))
eq("empty quote blocked", r["verdict"], "BLOCKED")
r = check_packet(packet([{"id": "f", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "a",
                                       "quote": "The sky is blue.",
                                       "independent": "yes"}]}]))
eq("non-bool independent blocked", r["verdict"], "BLOCKED")
r = check_packet({"packet": "empty", "claims": []})
eq("empty packet blocked", r["verdict"], "BLOCKED")
r = check_packet({"packet": "junk", "claims": "nope"})
eq("junk claims blocked", r["verdict"], "BLOCKED")


# --- Qwen withdrawal: earned ceiling was a floor bug ---
# Single witness: developing floor; claiming the ceiling blocks,
# claiming the floor clears honestly.
r = check_packet(packet([{"id": "s", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A]}]))
eq("single witness floor", r["claims"][0]["earned_drawer"],
   "developing")
eq("single witness root_count", r["claims"][0]["root_count"], 1)
eq("single witness quarantine", r["claims"][0]["nursery_status"],
   "quarantine")
eq("single witness blocked at ceiling", r["verdict"], "BLOCKED")
r = check_packet(packet([{"id": "s", "claim": SKY,
                          "drawer": "developing", "sources": [A]}]))
eq("single witness clears at floor", r["verdict"], "CLEAR TO POST")

# Relabel laundering: same quote, new root label = one witness.
r = check_packet(packet([{"id": "r", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [
                              {"root": "wire-a",
                               "quote": "The sky is blue."},
                              {"root": "wire-b",
                               "quote": "the SKY is blue!"}]}]))
eq("relabel same quote one root", r["claims"][0]["root_count"], 1)
eq("relabel same quote witnesses", r["claims"][0]["witness_count"], 1)
eq("relabel deduped named", len(r["claims"][0]["deduped_sources"]), 1)
eq("relabel floor", r["claims"][0]["earned_drawer"], "developing")
eq("relabel blocked at ceiling", r["verdict"], "BLOCKED")

# Accent relabel (Qwen residual): soupcon/soupçon same quote, one root.
r = check_packet(packet([{"id": "ac", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [
                              {"root": "wire-a",
                               "quote": "The sky is blue, a soupcon."},
                              {"root": "wire-b",
                               "quote": "The sky is blue, a soupçon!"}]}]))
eq("accent relabel one root", r["claims"][0]["root_count"], 1)
eq("accent relabel blocked", r["verdict"], "BLOCKED")
for a,b in [("smorrebrod","smørrebrød"),("oeuvre","œuvre"),("strasse","straße"),("lodz","łódź")]:
    r = check_packet(packet([{"id":"f","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":f"The sky is blue {a}"},{"root":"b","quote":f"The sky is blue {b}"}]}]))
    eq(f"fold {b} one root", r["claims"][0]["root_count"], 1)

# Root identity relabel: case / space / zero-width variants, one root
# even with different quotes.
r = check_packet(packet([{"id": "r", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [
                              {"root": "Root-A",
                               "quote": "The sky is blue."},
                              {"root": " root-a\u200b",
                               "quote": "The sky is blue today."}]}]))
eq("root relabel one root", r["claims"][0]["root_count"], 1)
eq("root relabel blocked", r["verdict"], "BLOCKED")

# Declared non-independent second source adds no root.
r = check_packet(packet([{"id": "i", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A, {"root": "b",
                                          "quote": "The sky is blue "
                                                   "today.",
                                          "independent": False}]}]))
eq("non-independent no root", r["claims"][0]["root_count"], 1)
eq("non-independent blocked", r["verdict"], "BLOCKED")

# Every quote guard-flagged: floor, never ceiling, eyeball owed.
r = check_packet(packet([{"id": "g", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "a", "quote":
                                       "Suppose the sky were blue, "
                                       "rain falls."},
                                      {"root": "b", "quote":
                                       "Suppose the sky were blue, "
                                       "snow falls."}]}]))
eq("all flagged floor", r["claims"][0]["earned_drawer"], "developing")
eq("all flagged zero roots", r["claims"][0]["root_count"], 0)
eq("all flagged blocked at ceiling", r["verdict"], "BLOCKED")

# Open contradiction disputes even with no corroborating witness.
r = check_packet(packet([{"id": "c", "claim": SKY,
                          "drawer": "developing",
                          "sources": [{"root": "a", "quote":
                                       "Suppose the sky were blue, "
                                       "rain falls."}],
                          "contradictions": [
                              {"id": "c1", "reason": "grey",
                               "source": "checker"}]}]))
eq("contradiction no witness disputed",
   r["claims"][0]["earned_drawer"], "disputed")
eq("contradiction no witness blocked", r["verdict"], "BLOCKED")

# Packet hash binds the exact packet: stable, and a root relabel
# moves packet + receipt hashes even when the grade is unchanged.
p1 = packet([{"id": "s", "claim": SKY, "drawer": "developing",
              "sources": [A]}], name="hash")
p2 = packet([{"id": "s", "claim": SKY, "drawer": "developing",
              "sources": [{"root": "a2",
                           "quote": "The sky is blue."}]}], name="hash")
eq("packet hash stable", packet_sha256(p1), packet_sha256(p1))
eq("packet hash in receipt", check_packet(p1)["packet_sha256"],
   packet_sha256(p1))
eq("relabel moves packet hash",
   packet_sha256(p1) != packet_sha256(p2), True)
eq("relabel moves receipt hash",
   check_packet(p1)["receipt_sha256"]
   != check_packet(p2)["receipt_sha256"], True)

# Correction scan: terms + the word correction both required.
with tempfile.TemporaryDirectory() as td:
    report = Path(td) / "report.md"
    report.write_text("News only, no debt named.\n")
    eq("scan missing", correction_scan(report, ["prisoner"]),
       (["prisoner"], False))
    report.write_text("Correction: prisoner count fixed.\n")
    eq("scan clear", correction_scan(report, ["prisoner"]),
       ([], True))
    # CLI exit codes on a clear packet and a blocked scan.
    pkt = Path(td) / "packet.json"
    pkt.write_text(json.dumps(packet(
        [{"id": "w", "claim": SKY, "drawer": "working-but-certified",
          "sources": [A, B]}])))
    p = subprocess.run([sys.executable, str(HERE / "provenance_gate.py"),
                        str(pkt), "--anchored-roots", "a,b"],
                       capture_output=True, text=True)
    eq("cli clear exit", p.returncode, 0)
    p = subprocess.run([sys.executable, str(HERE / "provenance_gate.py"),
                        "--correction-scan", str(report),
                        "--terms", "BepiColombo"],
                       capture_output=True, text=True)
    eq("cli correction exit", p.returncode, 1)

# Invented roots: declared-only flagged; anchored registry refuses
# ceiling to unregistered roots, grants it to registered ones.
inv = packet([{"id":"inv","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"invented-a","quote":"The sky is blue."},{"root":"invented-b","quote":"Blue is the colour of the sky today."}]}])
r = check_packet(inv)
eq("declared-only flagged", r["roots_declared_only"], True)
eq("registry absent caps developing", r["claims"][0]["earned_drawer"], "developing")
eq("registry absent blocked at ceiling", r["verdict"], "BLOCKED")
eq("registry absent anchored count", r["claims"][0]["anchored_root_count"], 0)
r = check_packet(inv, anchored_roots={"wire-a","wire-b"})
eq("invented roots no ceiling anchored", r["claims"][0]["earned_drawer"], "developing")
eq("invented roots blocked anchored", r["verdict"], "BLOCKED")
r = check_packet(inv, anchored_roots={"Invented-A","invented-b"})
eq("anchored roots ceiling", r["verdict"], "CLEAR TO POST")
eq("anchored not declared-only", r["roots_declared_only"], False)

# Root-label fold: ø/o roots are one identity even with different quotes.
r = check_packet(packet([{"id":"rf","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"smør","quote":"The sky is blue."},{"root":"smor","quote":"Blue is the colour of the sky today."}]}]), anchored_roots={"smør","smor"})
eq("root fold one root", r["claims"][0]["root_count"], 1)
eq("root fold blocked", r["verdict"], "BLOCKED")
# Parents distinction in packet sources.
r=check_packet(packet([{"id":"pn","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY,"parents":None},{"root":"b","quote":"The sky is blue today."}]}]),anchored_roots={"a","b"})
eq("parents null no root",r["claims"][0]["root_count"],1)
eq("parents null blocked ceiling",r["verdict"],"BLOCKED")
r=check_packet(packet([{"id":"pc","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today.","parents":["a"]}]}]),anchored_roots={"a","b"})
eq("named parents copy no root",r["claims"][0]["root_count"],1)
r=check_packet(packet([{"id":"pi","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today.","parents":["a"],"independent":True}]}]),anchored_roots={"a","b"})
eq("named parents independent root",r["claims"][0]["root_count"],2)
eq("named parents independent clear",r["verdict"],"CLEAR TO POST")
# Absent parents key is held like null: omission mints no root, even
# with both roots anchored. Only explicit [] declares an origin.
raw={"packet":"raw","claims":[{"id":"pa","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]}]}
r=check_packet(raw,anchored_roots={"a","b"})
eq("parents absent no roots",r["claims"][0]["root_count"],0)
eq("parents absent blocked ceiling",r["verdict"],"BLOCKED")
eq("parents absent held named",any("parents absent" in d["why"] for d in r["claims"][0]["deduped_sources"]),True)
raw["claims"][0]["sources"][0]["parents"]=[]
r=check_packet(raw,anchored_roots={"a","b"})
eq("one declared origin one absent one root",r["claims"][0]["root_count"],1)
# Live-house parents audit: every source audited, guard-flagged too.
# A hypothetical (guard-flagged) quote with absent parents must still
# name held lineage; explicit []/named count as explicit.
live={"packet":"live","claims":[{"id":"lh","claim":SKY,"drawer":"developing","sources":[{"root":"hypo","quote":"Suppose the sky were blue, rain falls."},{"root":"origin","quote":"The sky is blue.","parents":[]},{"root":"copy","quote":"The sky is blue today.","parents":["origin"]}]}]}
r=check_packet(live)
eq("audit covers all sources",len(r["claims"][0]["parents_audit"]),3)
eq("guard-flagged absent held named",r["claims"][0]["parents_held"],["hypo"])
eq("explicit origin+copy counted",r["claims"][0]["parents_explicit_count"],2)
eq("claim not all explicit",r["claims"][0]["parents_all_explicit"],False)
eq("receipt held count",r["parents_held_count"],1)
eq("receipt not all explicit",r["parents_all_explicit"],False)
eq("held reason named",any("lineage undeclared" in x for x in r["claims"][0]["reasons"]),True)
eq("render parents line","Parents: explicit 2/3; held: hypo" in render(r),True)
live["claims"][0]["sources"][0]["parents"]=["wire"]
r=check_packet(live)
eq("all explicit after declare",r["parents_all_explicit"],True)
eq("held count zero after declare",r["parents_held_count"],0)
# Fold unification (Dec 21, 2026): gate _identity and _norm_quote
# carry the house fold -- ħ/ŧ/iota spellings of one root are one
# root, and the same quote under those spellings is one witness.
from provenance_gate import _identity as _pident, _norm_quote as _pnq
for _a, _b in [("Ħal", "Hal"), ("Ŧest", "Test"), ("ᾳ", "ΑΙ"),
               ("ῃ", "ΗΙ"), ("ῳ", "ΩΙ"), ("Søren", "Soren")]:
    eq(f"gate identity unified {_a!r}/{_b!r}", _pident(_a), _pident(_b))
    eq(f"gate quote unified {_a!r}/{_b!r}", _pnq(_a), _pnq(_b))
eq("gate identity controls stay split", _pident("Ħal") != _pident("Ŧest")
   and _pident("ᾳ") != _pident("α"), True)
# Claude grade of the fold head, break 3: a bare iota mark is no
# root and no quote; it folded to "ι" and passed both checks.
for _mark in ("\u0345", "\u037a", "- \u037a"):
    eq(f"gate quote empty {_mark!a}", _pnq(_mark), "")
for _mark in ("\u0345", "\u037a"):
    eq(f"gate identity empty {_mark!a}", _pident(_mark), "")
# Dual-key counting (v7 joint): roots group by bare OR full key in
# the gate's echo dedup AND in the Nursery it feeds; anchoring
# compares key pairs against the registry's key pairs, never a
# folded label against a typed one. ᾳ=(α, αι).
def _src(root, quote):
    return {"root": root, "quote": quote}
_I1 = _src("ᾳ", "The sky is blue.")
_I2 = _src("α", "The sky is blue today.")
_I3 = _src("ΑΙ", "The sky is blue over the field.")
# ᾳ + α: one source, however the packet spells the second witness.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I1, _I2]}]),
                 anchored_roots={"ᾳ", "α"})
eq("dual-key ᾳ+α one root", r["claims"][0]["root_count"], 1)
eq("dual-key ᾳ+α earns floor only", r["claims"][0]["earned_drawer"],
   "developing")
eq("dual-key ᾳ+α nursery quarantined",
   r["claims"][0]["nursery_status"], "quarantine")
# α + ΑΙ: two sources, ceiling earned when both are anchored.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _I3]}]),
                 anchored_roots={"α", "ΑΙ"})
eq("dual-key α+ΑΙ two roots", r["claims"][0]["root_count"], 2)
eq("dual-key α+ΑΙ earned ceiling", r["claims"][0]["earned_drawer"],
   "working-but-certified")
# Bridge last: ᾳ arriving after α and ΑΙ merges them -- one source
# in any typing order, the bridged witness deduped.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _I3, _I1]}]),
                 anchored_roots={"α", "ΑΙ", "ᾳ"})
eq("dual-key bridge-last one effective root",
   r["claims"][0]["root_count"], 1)
eq("dual-key bridge-last witness count",
   r["claims"][0]["witness_count"], 1)
eq("dual-key bridge-last earns floor only",
   r["claims"][0]["earned_drawer"], "developing")
# Claude's registry case: ᾳ filed in the packet, α registered by
# the keeper -- the source IS anchored (the v6 gate compared the
# Nursery's folded label against the typed registry entry and
# counted 0). Two anchored groups earn the ceiling.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I1, B]}]),
                 anchored_roots={"α", "b"})
eq("dual-key ᾳ anchors under registered α",
   r["claims"][0]["anchored_root_count"], 2)
eq("dual-key anchored pair earns ceiling",
   r["claims"][0]["earned_drawer"], "working-but-certified")
eq("dual-key nursery_status is the gate's own dual-key count",
   r["claims"][0]["nursery_status"], "working")
# And the mirror: α filed, ᾳ registered -- anchored by the bare key.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _src(
                              "b", "The sky is blue over the field.")]}]),
                 anchored_roots={"ᾳ", "b"})
eq("dual-key α anchors under registered ᾳ",
   r["claims"][0]["anchored_root_count"], 2)
# Claude's double-anchor break (v7 fix joint): sources α + ΑΙ with
# ONLY ᾳ in the registry counted 2 anchored at 212ffee -- ᾳ's pair
# shares its bare key with α and its full key with ΑΙ, and the gate
# credited the one registered entry to both packet groups. Grouped
# together first, the three pairs are one group: one anchored
# group, developing. (At parent 22f63f3 this packet counted 1
# anchored, developing.)
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _I3]}]),
                 anchored_roots={"ᾳ"})
eq("double-anchor ᾳ alone anchors one group",
   r["claims"][0]["anchored_root_count"], 1)
eq("double-anchor earns floor only", r["claims"][0]["earned_drawer"],
   "developing")
# A second registry entry landing in the same merged group changes
# nothing: α + ΑΙ with ᾳ AND ΑΙ registered is still one group.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _I3]}]),
                 anchored_roots={"ᾳ", "ΑΙ"})
eq("double-anchor two entries one group",
   r["claims"][0]["anchored_root_count"], 1)
eq("double-anchor two entries floor only",
   r["claims"][0]["earned_drawer"], "developing")
# Control: two genuinely distinct registered sources still anchor
# two groups and earn the ceiling.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _src(
                              "β", "The sky is blue over the field.")]}]),
                 anchored_roots={"α", "β"})
eq("anchoring control distinct sources two groups",
   r["claims"][0]["anchored_root_count"], 2)
eq("anchoring control distinct sources ceiling",
   r["claims"][0]["earned_drawer"], "working-but-certified")
# Control: a registry entry matching nothing anchors none.
r = check_packet(packet([{"id": "dk", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [_I2, _src(
                              "β", "The sky is blue over the field.")]}]),
                 anchored_roots={"γ"})
eq("anchoring control no-match anchors none",
   r["claims"][0]["anchored_root_count"], 0)
eq("anchoring control no-match floor only",
   r["claims"][0]["earned_drawer"], "developing")

# Bridge-terms joint (Claude's grade of b579108; keeper's quote
# ruling): a respelled quote is one witness, and anchoring does not
# depend on which spelling the packet lists first.
import itertools as _it
from nursery import Nursery as _Nur
import provenance_gate as _pg


def _gate(sources, registry):
    _, _c = _pg._validate_claim({
        "id": "c", "claim": "The sky is blue",
        "drawer": "working-but-certified",
        "sources": [{"root": r, "quote": q, "parents": [],
                     "independent": True} for r, q in sources]}, set())
    _r = _pg.check_claim(_Nur(), _c,
                         {_pg._identity_keys(x) for x in registry})
    return (_r["root_count"], _r["anchored_root_count"],
            _r["earned_drawer"])


_sky = "The sky is blue "
for _q in _it.permutations(("σοφίᾳ", "σοφία")):
    eq(f"respelled quote is one witness {_q}",
       _gate([("a", _sky + _q[0]), ("b", _sky + _q[1])], ["a", "b"]),
       (1, 1, "developing"))
for _q in _it.permutations(("α", "ΑΙ", "ᾳ")):
    eq(f"bridged quotes are one witness {_q}",
       _gate([(r, _sky + q) for r, q in zip("abc", _q)],
             ["a", "b", "c"])[0], 1)
eq("control: α and ΑΙ quotes are two witnesses",
   _gate([("a", _sky + "α"), ("b", _sky + "ΑΙ")], ["a", "b"]),
   (2, 2, "working-but-certified"))
for _o in _it.permutations(("α", "ᾳ", "ΑΙ", "z")):
    eq(f"anchoring in any order {_o}",
       _gate([(r, f"{_sky}over place {i}") for i, r in enumerate(_o)],
             ["α", "z"]), (2, 2, "working-but-certified"))
eq("registered ᾳ links for anchoring only, root count unchanged",
   _gate([("α", _sky + "here"), ("ΑΙ", _sky + "there")],
         ["α", "ᾳ", "ΑΙ"]), (2, 1, "developing"))
# Keeper's item 3 ruling (Dec 22, 2026): a skipped repeat does not
# use up its quote. The same source under two spellings of one root
# (α counted, ᾳ the repeat) is skipped as an echo -- and the quote
# the repeat carried stays available to a genuinely distinct
# source, which counts on it and earns the second root. If the
# skipped repeat consumed its quote, the third source would dedupe
# as an echo too and the packet would stay at one root.
eq("skipped repeat does not use up its quote",
   _gate([("α", _sky + "over the hill"),
          ("ᾳ", _sky + "over the lake"),
          ("b", _sky + "over the lake")], ["α", "b"]),
   (2, 2, "working-but-certified"))

# Best pairing (keeper's ruling, Dec 22, 2026, on Claude's
# finding): the count is a maximum matching over root groups x
# quote groups, not first-come-first-served, so listing order
# cannot decide the drawer. Claude's construction is the item 3
# packet above: listed ᾳ-first, the old pass spent both the lake
# root group and the lake quote on ᾳ and starved b -- (1, 1,
# "developing") in two of six orders. Every order now earns the
# pairing's (2, 2, "working-but-certified"), on the same witness
# roots: the pairing's maximum matching here is unique, and the
# canonical choice keeps it identical in every order.
_BP = [("α", _sky + "over the hill"),
       ("ᾳ", _sky + "over the lake"),
       ("b", _sky + "over the lake")]
for _o in _it.permutations(_BP):
    eq(f"best pairing: Claude's packet in any order "
       f"{[r for r, _q in _o]}",
       _gate(list(_o), ["α", "b"]), (2, 2, "working-but-certified"))
eq("best pairing: same witness roots in every order",
   {tuple(check_packet(packet([{"id": "bp", "claim": SKY,
                                 "drawer": "working-but-certified",
                                 "sources": [{"root": r, "quote": q}
                                             for r, q in _o]}]),
                        anchored_roots={"α", "b"})
          ["claims"][0]["roots"]) for _o in _it.permutations(_BP)},
   {("b", "α")})
# A six-source cycle (a-hill, a-lake, b-lake, b-field, c-field,
# c-hill): the pairing counts 3 in every order; first-come
# starved to 2 whenever a chord was listed before the edge it
# blocked (a-lake then c-field leaves every other edge spent).
_CYC = [("a", _sky + "over the hill"), ("a", _sky + "over the lake"),
        ("b", _sky + "over the lake"), ("b", _sky + "over the field"),
        ("c", _sky + "over the field"), ("c", _sky + "over the hill")]
eq("best pairing: six-source cycle counts 3 in every order",
   {_gate(list(_o), ["a", "b", "c"]) for _o in _it.permutations(_CYC)},
   {(3, 3, "working-but-certified")})
# Tie-break, first form (Claude's review of the ruling): equally
# large sets can earn different drawers. a and c are registered,
# b is not; a and b share the lake quote, c has the hill quote.
# Keeping a earns (2, 2, working-but-certified); keeping b earns
# (2, 1, developing). Among maximum sets the pairing keeps the
# most anchored roots, in every order.
_T1 = [("a", _sky + "over the lake"), ("b", _sky + "over the lake"),
       ("c", _sky + "over the hill")]
for _o in _it.permutations(_T1):
    eq(f"best pairing: anchored tie-break in any order "
       f"{[r for r, _q in _o]}",
       _gate(list(_o), ["a", "c"]), (2, 2, "working-but-certified"))
# Tie-break, trap form (Claude's counter-construction): the
# registry holds alpha, alpha-with-iota-subscript, alpha-iota and z -- the
# first three anchor as ONE merged group. alpha/lake, capital
# alpha-iota/hill, z/hill: the sets {alpha, alpha-iota} and
# {alpha, z} both carry 2 roots and 2 registered roots, but
# anchored GROUPS 1 vs 2. Per-root credit would tie and fall
# back to position; the pairing counts groups and keeps
# {alpha, z} -- (2, 2, working-but-certified) in every order
# (the old pass earned developing in three of six).
_T2 = [("α", _sky + "over the lake"), ("ΑΙ", _sky + "over the hill"),
       ("z", _sky + "over the hill")]
for _o in _it.permutations(_T2):
    eq(f"best pairing: anchored groups, not roots, in any order "
       f"{[r for r, _q in _o]}",
       _gate(list(_o), ["α", "ᾳ", "ΑΙ", "z"]),
       (2, 2, "working-but-certified"))


# Grade fix (Claude's grade of the best-pairing joint, Dec 22,
# 2026): the fixed source rule itself was unpinned -- two
# mutants survived all 263 checks while the sources NAMED
# changed with order: (i) the original spelling and quote
# dropped from the canonical key, (ii) parents dropped from
# it. Her two catching packets, each with z on hill added.
# The pins assert the full result INCLUDING which sources the
# pairing named (the counted guard rows, by original spelling
# and parents), in every order.
def _named(sources, registry):
    """((roots, anchored, drawer), the counted sources named)
    for (root, quote, parents) triples."""
    _, _c = _pg._validate_claim({
        "id": "c", "claim": "The sky is blue",
        "drawer": "working-but-certified",
        "sources": [{"root": r, "quote": q, "parents": p,
                     "independent": True} for r, q, p in sources]},
        set())
    _r = _pg.check_claim(_Nur(), _c,
                         {_pg._identity_keys(x) for x in registry})
    return ((_r["root_count"], _r["anchored_root_count"],
             _r["earned_drawer"]),
            frozenset((row["root"], tuple(row["parents"] or ()))
                      for row in _r["guard"] if row["counted"]))


# (i) alpha and alpha-with-iota-subscript on the same quote are one pair;
# the canonical key's original spelling names alpha in every
# order. Without the spelling in the key the two tie and the
# listing position names whichever came first.
_M1 = [("α", _sky + "over the lake", []),
       ("ᾳ", _sky + "over the lake", []),
       ("z", _sky + "over the hill", [])]
for _o in _it.permutations(_M1):
    eq(f"fixed source rule: spelling names the counted source "
       f"in any order {[r for r, _q, _p in _o]}",
       _named(list(_o), ["α", "ᾳ", "z"]),
       ((2, 2, "working-but-certified"),
        frozenset({("α", ()), ("z", ())})))
# (ii) the same root on the same quote twice, once a declared
# copy (parents ['p'], independent) and once an origin
# (parents []): the key's parents position names the origin
# in every order -- () sorts before ('p',). Without parents
# in the key the two tie and position names the copy whenever
# it is listed first.
_M2 = [("a", _sky + "over the lake", ["p"]),
       ("a", _sky + "over the lake", []),
       ("z", _sky + "over the hill", [])]
for _o in _it.permutations(_M2):
    eq(f"fixed source rule: parents names the counted source "
       f"in any order {[p for _r, _q, p in _o]}",
       _named(list(_o), ["a", "z"]),
       ((2, 2, "working-but-certified"),
        frozenset({("a", ()), ("z", ())})))


# Property, brute-forced on generated packets: the pairing's
# (size, anchored groups) equals the lexicographic best over
# EVERY subset of the packet's sources, computed here from the
# gate's own groupings -- and its size equals the maximum, over
# every listing order, of a reference first-come count. The
# pairing certifies nothing the best honest ordering did not
# already yield, and never less than any ordering got. The
# generated shapes include registries holding multi-spelling
# anchor groups (alpha / alpha-with-iota-subscript / alpha-iota drawn into
# the same registry) and bridged quotes (sofia with and without
# the iota subscript are one quote group).
import random as _rnd


def _greedy_count(sources):
    _ro, _ = _pg._pair_groups(
        {_pg._identity_keys(r) for r, _q in sources})
    _qo, _ = _pg._pair_groups(
        {_pg._quote_keys(q) for _r, q in sources})
    _sr, _sq, _n = set(), set(), 0
    for _r, _q in sources:
        _ri = _ro[_pg._identity_keys(_r)]
        _qi = _qo[_pg._quote_keys(_q)]
        if _ri in _sr or _qi in _sq:
            continue
        _sr.add(_ri)
        _sq.add(_qi)
        _n += 1
    return _n


def _brute_best(sources, registry):
    """(size, anchored groups) of the best matching, by
    enumeration: a subset is a matching when its root groups
    and quote groups are pairwise distinct; its anchored count
    is the merged groups (all packet pairs grouped WITH the
    registry pairs) holding both a counted pair and a registry
    pair -- the receipt's own definition."""
    _ro, _ = _pg._pair_groups(
        {_pg._identity_keys(r) for r, _q in sources})
    _qo, _ = _pg._pair_groups(
        {_pg._quote_keys(q) for _r, q in sources})
    _spelled = {_pg._identity_keys(r) for r, _q in sources}
    _reg = {_pg._identity_keys(x) for x in registry}
    _, _merged = _pg._pair_groups(_spelled | _reg)
    _best = (0, 0)
    for _mask in range(1 << len(sources)):
        _sub = [sources[i] for i in range(len(sources))
                if _mask & (1 << i)]
        if len({_ro[_pg._identity_keys(r)] for r, _q in _sub}) \
                != len(_sub) or \
                len({_qo[_pg._quote_keys(q)] for _r, q in _sub}) \
                != len(_sub):
            continue  # not a matching: a group spent twice
        _counted = {_pg._identity_keys(r) for r, _q in _sub}
        _anch = sum(1 for _g in _merged.values()
                    if _g & _counted and _g & _reg)
        _best = max(_best, (len(_sub), _anch))
    return _best


_rng = _rnd.Random(20261222)
_BP_ROOTS = ["a", "b", "α", "ᾳ", "ΑΙ", "c", "z"]
_BP_QUOTES = [_sky + t for t in ("over the hill", "over the lake",
                                 "over the field", "here",
                                 "σοφίᾳ", "σοφία")]
_BP_REGISTRY = ["a", "b", "c", "α", "ᾳ", "ΑΙ", "z"]
for _t in range(40):
    _srcs = [(_rng.choice(_BP_ROOTS), _rng.choice(_BP_QUOTES))
             for _ in range(_rng.randint(1, 5))]
    _reg = [x for x in _BP_REGISTRY if _rng.random() < 0.5]
    _bs, _ba = _brute_best(_srcs, _reg)
    _want = (_bs, _ba, "working-but-certified"
             if _bs >= 2 and _ba >= 2 else "developing")
    eq(f"best pairing == brute force (size, anchored), packet {_t}",
       _gate(_srcs, _reg), _want)
    eq(f"brute size == best first-come order, packet {_t}",
       _bs, max(_greedy_count(list(_o))
                for _o in _it.permutations(_srcs)))

# Source limit (keeper's ruling, Dec 22, 2026, on Claude's
# slow-shape hunt: 400 crossed sources ~19.9 s, ~4 min expected
# at 1,000). The refusal surfaces in the gate's own contract:
# check_packet returns a BLOCKED receipt whose shape_errors
# carry the message (limit, count, split warning) and no
# exception escapes; the check runs at check_packet's head,
# before any validation or counting. check_claim, the inner
# API, raises ValueError for direct callers. Exactly 100
# sources count normally; the limit is on the RAW list, so
# 101 copies of one source refuse too, while 100 guard-flagged
# sources are graded, not refused -- no silent trim, no
# unbounded stall.


def _many(n, dup=False):
    if dup:
        return [{"root": "a", "quote": "The sky is blue."}
                for _ in range(n)]
    return [{"root": f"r{i}",
             "quote": f"The sky is blue over place {i}"}
            for i in range(n)]


def _limit_msg(sources):
    """(receipt, limit message or None) for a one-claim packet
    graded through the packet surface."""
    r = check_packet(packet([{"id": "big", "claim": SKY,
                              "drawer": "developing",
                              "sources": sources}]))
    for e in r["shape_errors"]:
        if "exceeds the gate limit" in e:
            return r, e
    return r, None


_r100 = check_packet(
    packet([{"id": "big", "claim": SKY,
             "drawer": "working-but-certified",
             "sources": _many(100)}]),
    anchored_roots={f"r{i}" for i in range(100)})
eq("100 sources count normally: source_count",
   _r100["claims"][0]["source_count"], 100)
eq("100 sources count normally: witnesses",
   _r100["claims"][0]["witness_count"], 100)
eq("100 sources count normally: roots",
   _r100["claims"][0]["root_count"], 100)
_r99 = check_packet(
    packet([{"id": "big", "claim": SKY,
             "drawer": "working-but-certified",
             "sources": _many(99)}]),
    anchored_roots={f"r{i}" for i in range(99)})
eq("99 sources count normally: roots",
   _r99["claims"][0]["root_count"], 99)
_r101, _msg = _limit_msg(_many(101))
eq("101 sources refused in shape, no exception escapes",
   _msg is not None, True)
eq("101 sources verdict is BLOCKED", _r101["verdict"], "BLOCKED")
eq("101 sources claim not counted", _r101["claims"], [])
eq("refusal names the limit", "100" in (_msg or ""), True)
eq("refusal names the count", "101" in (_msg or ""), True)
eq("refusal warns split does not recombine",
   "does not recombine its" in (_msg or ""), True)
eq("refusal warns each part graded on its own",
   "each part is graded on its own" in (_msg or ""), True)
_101 = _many(101)
_orders = [list(reversed(_101)), _101[37:] + _101[:37],
           _rnd.Random(7).sample(_101, len(_101))]
for _i, _o in enumerate(_orders):
    eq(f"101 sources refuses in order {_i}",
       _limit_msg(_o)[1] is not None, True)
eq("101 repeats of one source refuse (raw list)",
   _limit_msg(_many(101, dup=True))[1] is not None, True)
_flag100 = check_packet(
    packet([{"id": "flagged", "claim": SKY, "drawer": "developing",
             "sources": [{"root": f"r{i}",
                          "quote": f"Suppose the sky were blue, "
                                   f"case {i}."}
                         for i in range(100)]}]))
eq("100 flagged sources not limit-refused: no shape errors",
   _flag100["shape_errors"], [])
eq("100 flagged sources graded: source_count",
   _flag100["claims"][0]["source_count"], 100)
eq("100 flagged sources graded: witnesses",
   _flag100["claims"][0]["witness_count"], 0)
eq("100 flagged sources graded: earned floor",
   _flag100["claims"][0]["earned_drawer"], "developing")
_, _c101 = _pg._validate_claim({
    "id": "big", "claim": SKY, "drawer": "developing",
    "sources": [{"root": f"r{i}",
                 "quote": f"The sky is blue over place {i}",
                 "parents": [], "independent": True}
                for i in range(101)]}, set())
try:
    _pg.check_claim(_Nur(), _c101)
    _direct = None
except ValueError as e:
    _direct = str(e)
eq("check_claim itself refuses 101 sources",
   _direct is not None, True)
print("FAIL\n" + "\n".join(fails) if fails
      else f"ALL PASS ({checks} checks)")
sys.exit(1 if fails else 0)
