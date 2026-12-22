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

# Grade fixes (Claude's grade of the limit build, Dec 22,
# 2026): a refused claim's id was forgotten, and claim ids
# were compared as typed while the Nursery folded them.
# Plus the widened name audit: every name the gate passes
# on is checked with the Nursery's own folding and limits,
# counted or not, resolved or not.


def _good_pair():
    return [{"root": "a", "quote": "The sky is blue."},
            {"root": "b", "quote": "The sky is blue today."}]


def _contra(cid_, source, resolved=None):
    con = {"id": cid_, "reason": "another report disagrees",
           "source": source}
    if resolved is not None:
        con["resolved"] = resolved
    return con


# Fix 1, packet surface: refuse id "Big" at 101 sources,
# then an under-limit claim reusing the id (another spelling
# of it) is refused as a duplicate naming both spellings;
# a different id in the same packet still counts.
_r = check_packet(packet([
    {"id": "Big", "claim": SKY, "drawer": "developing",
     "sources": _many(101)},
    {"id": "big", "claim": SKY, "drawer": "developing",
     "sources": _good_pair()},
    {"id": "other", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "d",
                  "quote": "The sky is blue over the hills."},
                 {"root": "e",
                  "quote": "The sky is blue at dawn."}]},
]))
_dup = [e for e in _r["shape_errors"] if "duplicate claim id" in e]
eq("refused id stays taken: verdict", _r["verdict"], "BLOCKED")
eq("refused id stays taken: dup names both spellings",
   len(_dup) == 1 and "'Big'" in _dup[0] and "'big'" in _dup[0],
   True)
eq("refused id stays taken: only the clean claim graded",
   [row["id"] for row in _r["claims"]], ["other"])
# Other order: the good claim is listed first and grades;
# the over-limit twin is refused at the limit. (Round 1
# pinned "no duplicate error" here; round 2 changed it --
# Claude's re-grade break 3: the pair must be NAMED as
# duplicates in this order too. The duplicate-notice pins
# below carry the full matrix.)
_r = check_packet(packet([
    {"id": "big", "claim": SKY, "drawer": "developing",
     "sources": _good_pair()},
    {"id": "Big", "claim": SKY, "drawer": "developing",
     "sources": _many(101)},
]))
eq("good claim first: still graded",
   [row["id"] for row in _r["claims"]], ["big"])
eq("good claim first: packet blocked by the limit refusal",
   _r["verdict"], "BLOCKED")
_dup = [e for e in _r["shape_errors"] if "duplicate claim id" in e]
eq("good claim first: duplicate notice names both spellings",
   len(_dup) == 1 and "'big'" in _dup[0] and "'Big'" in _dup[0],
   True)
# Fix 1, check_claim surface (separately reachable): refuse
# on a Nursery, then an under-limit claim with the same id
# on the SAME Nursery is refused as a duplicate.
_nur = _Nur()
_, _cbig = _pg._validate_claim({
    "id": "big", "claim": SKY, "drawer": "developing",
    "sources": [{"root": f"r{i}",
                 "quote": f"The sky is blue over place {i}",
                 "parents": [], "independent": True}
                for i in range(101)]}, set())
try:
    _pg.check_claim(_nur, _cbig)
    _first = None
except ValueError as e:
    _first = str(e)
eq("backstop refuses 101 (fix-1 pin setup)",
   _first is not None and "exceeds the gate limit" in _first,
   True)
_, _csmall = _pg._validate_claim({
    "id": "big", "claim": SKY, "drawer": "developing",
    "sources": [{"root": "a", "quote": "The sky is blue.",
                 "parents": [], "independent": True},
                {"root": "b", "quote": "The sky is blue today.",
                 "parents": [], "independent": True}]}, set())
try:
    _pg.check_claim(_nur, _csmall)
    _second = None
except ValueError as e:
    _second = str(e)
eq("refused id stays taken at check_claim",
   _second is not None and "duplicate claim id" in _second,
   True)

# Fix 2: ids are normalised once, under the house fold, so
# the duplicate check and the Nursery lookup agree. Claim 1
# under a spacing variant ("a ") is accepted; claim 2 under
# the plain spelling is the SAME claim -- on main it was
# graded with claim 1's roots borrowed through the shared
# Nursery association (root_count 3 on one witness of its
# own, packet CLEAR TO POST).
_C2 = {"root": "c", "quote": "The sky is blue over the hills."}
_r = check_packet(packet([
    {"id": "a ", "claim": SKY, "drawer": "working-but-certified",
     "sources": [A, B]},
    {"id": "a", "claim": SKY, "drawer": "developing",
     "sources": [_C2]},
]), anchored_roots={"a", "b", "c"})
_dup = [e for e in _r["shape_errors"] if "duplicate claim id" in e]
eq("spacing variant is the same claim: verdict",
   _r["verdict"], "BLOCKED")
eq("spacing variant dup names both spellings",
   len(_dup) == 1 and "claim id 'a'" in _dup[0]
   and "'a '" in _dup[0], True)
eq("spacing variant: first claim graded on its own roots",
   [(row["id"], row["root_count"]) for row in _r["claims"]],
   [("a ", 2)])
# The mirror order crashed on main (duplicate observation
# 'a-obs0' out of the Nursery); in shape now.
_r = check_packet(packet([
    {"id": "a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [A, B]},
    {"id": " a", "claim": SKY, "drawer": "developing",
     "sources": [_C2]},
]), anchored_roots={"a", "b", "c"})
eq("leading-space variant refused in shape, no crash",
   _r["verdict"], "BLOCKED")
eq("leading-space variant: only the first claim graded",
   [(row["id"], row["root_count"]) for row in _r["claims"]],
   [("a", 2)])
# A genuinely distinct near id is unaffected (regression pin:
# this one also passes on main).
_r = check_packet(packet([
    {"id": "a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [A, B]},
    {"id": "a-b", "claim": SKY, "drawer": "developing",
     "sources": [_C2]},
]), anchored_roots={"a", "b", "c"})
eq("distinct near id graded on its own sources only",
   [(row["id"], row["root_count"], row["witness_count"])
    for row in _r["claims"]],
   [("a", 2, 2), ("a-b", 1, 1)])

# Amendment 3: the duplicate message names BOTH ids, in
# either listing order; the first of the pair still grades.
for _pair in (("Dup", "dup"), ("dup", "Dup")):
    _r = check_packet(packet([
        {"id": _pair[0], "claim": SKY, "drawer": "developing",
         "sources": [{"root": "a", "quote": "The sky is blue."}]},
        {"id": _pair[1], "claim": SKY, "drawer": "developing",
         "sources": [{"root": "b",
                      "quote": "The sky is blue today."}]},
    ]))
    _dup = [e for e in _r["shape_errors"]
            if "duplicate claim id" in e]
    eq(f"fold-duplicate ids block ({'/'.join(_pair)})",
       _r["verdict"], "BLOCKED")
    eq(f"dup message names both ids ({'/'.join(_pair)})",
       len(_dup) == 1 and "'Dup'" in _dup[0]
       and "'dup'" in _dup[0], True)
    eq(f"first of the pair still graded ({'/'.join(_pair)})",
       [row["id"] for row in _r["claims"]], [_pair[0]])

# Widened name audit, row 1 + boundary: a claim id may fold
# to at most 122 chars, so the observation labels built from
# it ("<id>-obs99" at the 100-source cap) stay within the
# Nursery's 128. The boundary pin exercises the LONGEST safe
# id at the LAST observation index, not only at obs0.
_r = check_packet(
    packet([{"id": "x" * 122, "claim": SKY,
             "drawer": "working-but-certified",
             "sources": _many(100)}]),
    anchored_roots={f"r{i}" for i in range(100)})
eq("122-char claim id at the cap counts: roots",
   _r["claims"][0]["root_count"], 100)
eq("122-char claim id at the cap counts: witnesses",
   _r["claims"][0]["witness_count"], 100)
eq("122-char claim id at the cap: verdict",
   _r["verdict"], "CLEAR TO POST")
for _n in (123, 124, 128):
    _bad_id = "x" * _n
    _r = check_packet(packet([
        {"id": _bad_id, "claim": SKY, "drawer": "developing",
         "sources": _good_pair()}]))
    eq(f"{_n}-char claim id refused in shape",
       _r["verdict"], "BLOCKED")
    eq(f"{_n}-char claim id not graded", _r["claims"], [])
    eq(f"{_n}-char refusal names the safe length",
       any("122" in e and _bad_id in e
           for e in _r["shape_errors"]), True)
# Row 2: names that GROW when folded (U+FDF A unfolds ~18x).
_r = check_packet(packet([
    {"id": "\ufdfa" * 8, "claim": SKY, "drawer": "developing",
     "sources": _good_pair()}]))
eq("fold-growing claim id refused in shape",
   _r["verdict"], "BLOCKED")
eq("fold-growing claim id not graded", _r["claims"], [])
eq("fold-growing refusal names the folded length",
   any("folds to 144" in e for e in _r["shape_errors"]), True)
_r = check_packet(packet([
    {"id": "growroot", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "\ufdfa" * 100,
                  "quote": "The sky is blue."}]}]))
eq("fold-growing root refused in shape",
   _r["verdict"], "BLOCKED")
eq("fold-growing root not graded", _r["claims"], [])
eq("fold-growing root refusal names the folded length",
   any("folds to 1800" in e for e in _r["shape_errors"]), True)
# Row 3: contradiction ids the gate compared as typed while
# the Nursery folded them (k beside K crashed in contradict).
_r = check_packet(packet([
    {"id": "kc", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "a", "quote": "The sky is blue."}],
     "contradictions": [_contra("k", "wire"),
                        _contra("K", "wire")]}]))
_dupc = [e for e in _r["shape_errors"]
         if "duplicate contradiction id" in e]
eq("case-variant contradiction ids refused in shape",
   _r["verdict"], "BLOCKED")
eq("case-variant contradiction dup names both",
   len(_dupc) == 1 and "'k'" in _dupc[0] and "'K'" in _dupc[0],
   True)
eq("case-variant contradiction claim not graded",
   _r["claims"], [])
# Row 4: contradiction id / source over the label limit --
# the gate checked neither length at all.
_r = check_packet(packet([
    {"id": "kc", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "a", "quote": "The sky is blue."}],
     "contradictions": [_contra("y" * 129, "wire")]}]))
eq("over-long contradiction id refused in shape",
   _r["verdict"], "BLOCKED")
eq("over-long contradiction id names the limit",
   any("129 chars as typed" in e for e in _r["shape_errors"]),
   True)
_r = check_packet(packet([
    {"id": "kc", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "a", "quote": "The sky is blue."}],
     "contradictions": [_contra("c1", "z" * 129)]}]))
eq("over-long contradiction source refused in shape",
   _r["verdict"], "BLOCKED")
eq("over-long contradiction source names the limit",
   any("129 chars as typed" in e for e in _r["shape_errors"]),
   True)
# Row 5: a contradiction id made only of accent marks --
# nothing is left of it after folding.
_r = check_packet(packet([
    {"id": "kc", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "a", "quote": "The sky is blue."}],
     "contradictions": [_contra("́́", "wire")]}]))
eq("accent-only contradiction id refused in shape",
   _r["verdict"], "BLOCKED")
eq("accent-only refusal gives the reason",
   any("nothing is left of it after folding" in e
       for e in _r["shape_errors"]), True)
# Combination (her least-sure, carried): a too-long claim id
# AND a fold-growing root in one claim -- both faults named,
# still no crash.
_r = check_packet(packet([
    {"id": "x" * 123, "claim": SKY, "drawer": "developing",
     "sources": [{"root": "\ufdfa" * 100,
                  "quote": "The sky is blue."}]}]))
eq("combined bad names refused in shape",
   _r["verdict"], "BLOCKED")
eq("combined bad names: claim not graded", _r["claims"], [])
eq("combined bad names: both faults named",
   any("122" in e for e in _r["shape_errors"])
   and any("1800" in e for e in _r["shape_errors"]), True)
# Amendment 2's deliberate-change pin: packet-level name
# validation checks EVERY contradiction, resolved included.
# On main this packet grades normally -- the resolved "K"
# never reaches the Nursery, so nothing trips there. It
# refuses now, at the door: which names are checked must not
# depend on which findings end up counted.
_r = check_packet(packet([
    {"id": "kc2", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "a", "quote": "The sky is blue."}],
     "contradictions": [_contra("k", "wire"),
                        _contra("K", "wire", resolved=True)]}]))
_dupc = [e for e in _r["shape_errors"]
         if "duplicate contradiction id" in e]
eq("resolved near-duplicate contradiction now refused "
   "(deliberate change)", _r["verdict"], "BLOCKED")
eq("resolved near-duplicate: dup message present",
   len(_dupc) == 1, True)
eq("resolved near-duplicate: claim not graded",
   _r["claims"], [])
# The mirror pin: the gate's fold IS the Nursery's fold on
# every name the Nursery accepts, so validation (Nursery's
# _label_keys) and normalisation (gate's _identity) cannot
# drift apart unnoticed.
from nursery import _label_keys as _nursery_keys  # noqa: E402

for _name in ["a", " A ", "ᾳ", "ΑΙ", "α", "Ħal", "Ŧest",
              "smørrebrød", "Root-A", "root-a​", "café",
              "é", "  x  y ", "ß", "ﬀ", "ı",
              "Œuvre", "k", "K"]:
    eq(f"gate fold mirrors nursery fold: {_name!r}",
       _pg._identity_keys(_name), _nursery_keys(_name, "name"))

# Round 2 (Claude's re-grade of 453a7a8): receipts show the
# author's spelling; a packet-wide text pass refuses broken
# characters and over-long contradiction reasons at the
# door; the duplicate notice covers every listing order of
# a refused twin.


def _one(claim, name="t"):
    return check_packet(packet([claim], name=name))


# Break 1: the receipt shows what the author filed. The two
# hashes below are MAIN's (0237312) for this exact packet,
# computed on main: after the fix the branch's receipt is
# byte-identical to main's for a well-formed packet --
# counts, drawers, verdicts already matched; only the
# shown ids (and the receipt hash over them) had moved.
_spell = packet([
    {"id": "Claim-A", "claim": SKY,
     "drawer": "working-but-certified", "sources": [A, B]},
    {"id": "Straße", "claim": SKY, "drawer": "developing",
     "sources": [{"root": "c",
                  "quote": "The sky is blue over hills."}],
     "contradictions": [{"id": "K1",
                         "reason": "another report",
                         "source": "wire"}]}],
    name="spellcheck")
_r = check_packet(_spell, anchored_roots={"a", "b", "c"})
eq("author's spelling: claim ids on the receipt",
   [row["id"] for row in _r["claims"]], ["Claim-A", "Straße"])
eq("author's spelling: contradiction id on the receipt",
   _r["claims"][1]["open_contradictions"], ["K1"])
eq("author's spelling: packet hash identical to main",
   _r["packet_sha256"],
   "878cb1ba35460e3c8e71733f44d57fcace914bc36e19f19009f71bd09b075307")
eq("author's spelling: receipt byte-identical to main",
   _r["receipt_sha256"],
   "176ef7a7c872ec8a7825678a3f3d92e0d69559ab64a166d17f02ad869ee2bd76")

# Break 2: the text pass. A lone surrogate anywhere in the
# packet -- value or field name, schema field or extra
# field -- crashed main with UnicodeEncodeError out of the
# hash. Each position now refuses in shape, naming the
# field, and the faulted claim is not graded.
_SUR = "\ud800"
_sur_cases = [
    ("claim id",
     {"id": "bad" + _SUR, "claim": SKY, "drawer": "developing",
      "sources": [A]}, "packet", "claims[0].id"),
    ("root",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [{"root": "r" + _SUR,
                   "quote": "The sky is blue."}]},
     "packet", "claims[0].sources[0].root"),
    ("quote",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [{"root": "a",
                   "quote": "The sky is blue." + _SUR}]},
     "packet", "claims[0].sources[0].quote"),
    ("parent name",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [{"root": "a", "quote": "The sky is blue.",
                   "parents": ["p" + _SUR],
                   "independent": True}]},
     "packet", "claims[0].sources[0].parents[0]"),
    ("extra field",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [A], "note": "see " + _SUR},
     "packet", "claims[0].note"),
    ("field name",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [A], "extra" + _SUR: 1},
     "packet", "field name"),
]
for _label, _claim, _pname, _path in _sur_cases:
    _r = _one(_claim, name=_pname)
    eq(f"surrogate in {_label}: verdict BLOCKED",
       _r["verdict"], "BLOCKED")
    eq(f"surrogate in {_label}: faulted claim not graded",
       _r["claims"], [])
    eq(f"surrogate in {_label}: error names the field",
       any("lone surrogate" in e and _path in e
           for e in _r["shape_errors"]), True)
# In the packet title the claim itself is clean and still
# grades; the packet is BLOCKED by the title's fault.
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": [A]}, name="t" + _SUR)
eq("surrogate in title: verdict BLOCKED", _r["verdict"],
   "BLOCKED")
eq("surrogate in title: error names the field",
   any("lone surrogate" in e and "packet.packet" in e
       for e in _r["shape_errors"]), True)
eq("surrogate in title: clean claim still graded",
   [row["id"] for row in _r["claims"]], ["ok"])
# Printable refusals: the escaped form is shown, the raw
# character never appears, and every message encodes
# strictly (the CLI must not crash reporting the problem).
_r = _one({"id": "bad" + _SUR, "claim": SKY,
           "drawer": "developing", "sources": [A]})
_errs = _r["shape_errors"]
eq("refusal shows the escaped form",
   any("\\ud800" in e for e in _errs), True)
eq("refusal never embeds the raw surrogate",
   all(_SUR not in e for e in _errs), True)
eq("refusal messages encode strictly",
   all(e.encode("utf-8", "strict") is not None
       for e in _errs), True)
# A refused packet still gets its receipt and its hash
# (surrogatepass encode; the hash input's JSON settings
# are main's, untouched).
eq("surrogate packet still receipted with a packet hash",
   len(_r["packet_sha256"]), 64)
eq("surrogate packet still receipted with a receipt hash",
   len(_r["receipt_sha256"]), 64)
# A contradiction reason past the Nursery's own cap
# (10000, Nursery.contradict) escaped main as a raw
# ValueError out of contradict(); at exactly the cap it
# grades (and blocks as disputed, in shape).
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": _good_pair(),
           "contradictions": [
               {"id": "c1", "reason": "x" * 10001,
                "source": "wire"}]})
eq("reason of 10001 chars: verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("reason of 10001 chars: claim not graded",
   _r["claims"], [])
eq("reason of 10001 chars: error names the Nursery limit",
   any("10000" in e and "contradictions[0].reason" in e
       for e in _r["shape_errors"]), True)
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": _good_pair(),
           "contradictions": [
               {"id": "c1", "reason": "x" * 10000,
                "source": "wire"}]})
eq("reason of exactly 10000 chars grades (disputed)",
   [row["earned_drawer"] for row in _r["claims"]],
   ["disputed"])
# Absurd nesting refuses, never crashes (the walk catches
# its own RecursionError, the rollback idiom).
_deep = _cur = []
for _ in range(3000):
    _nxt = []
    _cur.append(_nxt)
    _cur = _nxt
_r = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}], "extra": _deep})
eq("absurdly deep packet: verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("absurdly deep packet: nothing graded", _r["claims"], [])
eq("absurdly deep packet: error names the depth",
   any("nested too deeply" in e for e in _r["shape_errors"]),
   True)
eq("absurdly deep packet: receipt still carries a hash",
   len(_r["packet_sha256"]), 64)
# Long-but-legal text everywhere grades exactly as before
# (regression pin: this one passes on main too, by design).
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": [{"root": "a",
                        "quote": "The sky is blue. " + "x" * 9000}],
           "contradictions": [
               {"id": "c1", "reason": "y" * 9999,
                "source": "wire"}]},
          name="a long but legal title " + "z" * 500)
eq("long-but-legal text grades (disputed, in shape)",
   [row["earned_drawer"] for row in _r["claims"]],
   ["disputed"])

# Break 3: the duplicate notice for refused twins, in the
# orders round 1 stayed silent. The graded-twin-first
# order is pinned above ("good claim first"); here the
# both-refused twins, in both orders.
for _pair in (("Y", "y"), ("y", "Y")):
    _r = check_packet(packet([
        {"id": _pair[0], "claim": SKY, "drawer": "developing",
         "sources": _many(101)},
        {"id": _pair[1], "claim": SKY, "drawer": "developing",
         "sources": _many(101)},
    ]))
    _dup = [e for e in _r["shape_errors"]
            if "duplicate claim id" in e]
    eq(f"both twins refused ({'/'.join(_pair)}): BLOCKED",
       _r["verdict"], "BLOCKED")
    eq(f"both twins refused ({'/'.join(_pair)}): "
       "duplicate notice names both spellings",
       len(_dup) == 1 and "'Y'" in _dup[0]
       and "'y'" in _dup[0], True)
    eq(f"both twins refused ({'/'.join(_pair)}): "
       "nothing graded", _r["claims"], [])

# Round 3 (Claude's re-grade of 959e8b9): the marker hash
# could CLEAR a packet on Python 3.11; a deep title crashed
# render(); a broken character in the title crashed the
# print; a text-faulted twin blocked its good twin; some
# matching ids went unnamed; error lines showed the folded
# id. Plus her two mutant survivors and the Python-built
# packet shapes.
import hashlib as _hashlib  # noqa: E402
import provenance_gate as _pg3  # noqa: E402

# The marker's value is round 2's fallback string, unchanged;
# the getattr fallback lets this file run against the parents
# (which have no such constant) and fail pin by pin there.
_MARKER = getattr(_pg3, "UNHASHABLE_MARKER", None) or \
    _hashlib.sha256(
        b"provenance-gate: packet too deeply nested to hash"
    ).hexdigest()


def _chain(lists):
    # A chain of nested lists around a leaf. Placed under a
    # packet key, the outermost list is level 2 and the leaf
    # sits at level lists + 2 (the packet dict is level 1).
    v = "leaf"
    for _ in range(lists):
        v = [v]
    return v


# Break 1a: the fixed depth limit. A 995-deep extra field
# -- the depth that slipped through on 3.11 -- refuses.
_r = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}],
    "extra": _chain(993)})
eq("995-deep extra field: verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("995-deep extra field: nothing graded", _r["claims"], [])
eq("995-deep extra field: error names the depth limit",
   any("nested too deeply" in e and "100" in e
       for e in _r["shape_errors"]), True)
# The edge, pinned both sides: a value at exactly level
# 100 is accepted and grades normally; level 101 refuses.
_r = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}],
    "extra": _chain(98)})
eq("depth 100 accepted: verdict", _r["verdict"],
   "CLEAR TO POST")
eq("depth 100 accepted: claim graded",
   [row["id"] for row in _r["claims"]], ["ok"])
eq("depth 100 accepted: no marker on a cleared receipt",
   _r["packet_sha256"] != _MARKER
   and _r["receipt_sha256"] != _MARKER, True)
_r = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}],
    "extra": _chain(99)})
eq("depth 101 refused: verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("depth 101 refused: nothing graded", _r["claims"], [])
eq("depth 101 refused: error names the depth limit",
   any("nested too deeply" in e
       for e in _r["shape_errors"]), True)
# Break 1b: the hashing guard. Mixed key types make
# json's sort_keys raise on every Python: the packet is
# refused and carries the marker -- never cleared.
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p[1] = "x"
_p["z"] = 2
_r = check_packet(_p)
eq("unhashable packet (mixed keys): verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("unhashable packet (mixed keys): marker carried",
   _r["packet_sha256"], _MARKER)
eq("unhashable packet (mixed keys): refusal named",
   any("could not be hashed" in e
       for e in _r["shape_errors"]), True)
# Break 2: a title nested 3,000 deep refuses, and the
# receipt renders -- the title is shown as a placeholder,
# never as the structure that crashed render() on 3.11.
_deep_title = _cur = []
for _ in range(3000):
    _nxt = []
    _cur.append(_nxt)
    _cur = _nxt
_r = check_packet({"packet": _deep_title, "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}]})
eq("3000-deep title: verdict BLOCKED",
   _r["verdict"], "BLOCKED")
eq("3000-deep title: receipt shows a placeholder",
   _r["packet"], "(packet title nested too deeply to show)")
eq("3000-deep title: render does not crash",
   render(_r).encode("utf-8", "strict") is not None, True)
# Break 3: rendering escapes ONLY the broken characters.
# One receipt carrying both: the surrogate is shown
# escaped, Straße and the emoji raw -- byte-identical to
# main's rendering everywhere the text is well-formed.
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": [A]}, name="Straße 🐝" + _SUR)
_out = render(_r)
eq("mixed title: Straße shown raw", "Straße" in _out, True)
eq("mixed title: emoji shown raw", "🐝" in _out, True)
eq("mixed title: surrogate shown escaped",
   "\\ud800" in _out, True)
eq("mixed title: raw surrogate absent", _SUR not in _out,
   True)
eq("mixed title: title line exact",
   _out.splitlines()[0],
   "# Packet check — Straße 🐝\\ud800")
_r = _one({"id": "ok", "claim": SKY, "drawer": "developing",
           "sources": [A]}, name="Straße 🐝")
eq("clean non-ASCII title renders exactly as main",
   render(_r).splitlines()[0], "# Packet check — Straße 🐝")
# Every text field render() can touch: a broken character
# in any of them yields a receipt whose rendering encodes
# strictly, raw surrogate nowhere in the output.
_render_fields = [
    ("claim text",
     {"id": "ok", "claim": SKY + _SUR,
      "drawer": "developing", "sources": [A]}),
    ("drawer",
     {"id": "ok", "claim": SKY,
      "drawer": "developing" + _SUR, "sources": [A]}),
    ("contradiction id",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [A],
      "contradictions": [{"id": "c" + _SUR, "reason": "r",
                           "source": "wire"}]}),
    ("contradiction reason",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [A],
      "contradictions": [{"id": "c1", "reason": "r" + _SUR,
                           "source": "wire"}]}),
    ("contradiction source",
     {"id": "ok", "claim": SKY, "drawer": "developing",
      "sources": [A],
      "contradictions": [{"id": "c1", "reason": "r",
                           "source": "wire" + _SUR}]}),
]
for _label, _claim in _render_fields:
    _out = render(_one(_claim))
    eq(f"render safe with surrogate in {_label}",
       _out.encode("utf-8", "strict") is not None
       and _SUR not in _out, True)
# Break 4: a text-faulted twin behaves like an over-limit
# one. Good claim first: it grades, and the duplicate
# notice names both spellings -- for both fault kinds.
_bad_quote = {"root": "a",
              "quote": "The sky is blue." + _SUR}
_r = check_packet(packet([
    {"id": "x", "claim": SKY, "drawer": "developing",
     "sources": [A]},
    {"id": "X", "claim": SKY, "drawer": "developing",
     "sources": [_bad_quote]}]))
_dup = [e for e in _r["shape_errors"]
        if "duplicate claim id" in e]
eq("faulted twin second (broken quote): good twin graded",
   [row["id"] for row in _r["claims"]], ["x"])
eq("faulted twin second (broken quote): notice names both",
   len(_dup) == 1 and "'x'" in _dup[0] and "'X'" in _dup[0],
   True)
_r = check_packet(packet([
    {"id": "x", "claim": SKY, "drawer": "developing",
     "sources": [A]},
    {"id": "X", "claim": SKY, "drawer": "developing",
     "sources": [A],
     "contradictions": [{"id": "c1", "reason": "y" * 10001,
                         "source": "wire"}]}]))
_dup = [e for e in _r["shape_errors"]
        if "duplicate claim id" in e]
eq("faulted twin second (long reason): good twin graded",
   [row["id"] for row in _r["claims"]], ["x"])
eq("faulted twin second (long reason): notice names both",
   len(_dup) == 1 and "'x'" in _dup[0] and "'X'" in _dup[0],
   True)
# Faulted twin FIRST (this is also mutant pin (b) below):
# the later clean claim is refused as a duplicate -- a
# refused claim's id stays taken.
_r = check_packet(packet([
    {"id": "X", "claim": SKY, "drawer": "developing",
     "sources": [_bad_quote]},
    {"id": "x", "claim": SKY, "drawer": "developing",
     "sources": [A]}]))
_dup = [e for e in _r["shape_errors"]
        if "duplicate claim id" in e]
eq("faulted twin first: later clean claim not graded",
   _r["claims"], [])
eq("faulted twin first: duplicate names both spellings",
   len(_dup) == 1 and "'x'" in _dup[0] and "'X'" in _dup[0]
   and "text fault" in _dup[0], True)
# Break 5: one notice per group, every spelling listed.
_r = check_packet(packet([
    {"id": "y", "claim": SKY, "drawer": "developing",
     "sources": [_bad_quote]},
    {"id": "Y", "claim": SKY, "drawer": "developing",
     "sources": [_bad_quote]}]))
_dup = [e for e in _r["shape_errors"]
        if "duplicate claim id" in e]
eq("both twins faulted: one notice names both spellings",
   len(_dup) == 1 and "'y'" in _dup[0] and "'Y'" in _dup[0],
   True)
eq("both twins faulted: nothing graded", _r["claims"], [])
_r = check_packet(packet([
    {"id": "X", "claim": SKY, "drawer": "developing",
     "sources": [A]},
    {"id": "x", "claim": SKY, "drawer": "developing",
     "sources": _many(101)},
    {"id": "X ", "claim": SKY, "drawer": "developing",
     "sources": [A]}]))
_dup = [e for e in _r["shape_errors"]
        if "duplicate claim id" in e]
eq("three matching claims: one notice lists all three",
   any("'X'" in e and "'x'" in e and "'X '" in e
       and e.startswith("duplicate claim id:") for e in _dup),
   True)
eq("three matching claims: the first still graded",
   [row["id"] for row in _r["claims"]], ["X"])
# Break 6: error lines name the claim as the author filed
# it -- byte-compared against main's error text.
_r = _one({"id": "Claim-A", "claim": "",
           "drawer": "developing", "sources": [A]})
eq("error line uses the author's spelling (claim text)",
   _r["shape_errors"],
   ["Claim-A: claim text missing or empty"])
_r = _one({"id": "Claim-A", "claim": SKY, "drawer": "bogus",
           "sources": [A]})
eq("error line uses the author's spelling (drawer)",
   _r["shape_errors"],
   ["Claim-A: unknown drawer 'bogus'"])
_r = _one({"id": "Claim-A", "claim": SKY,
           "drawer": "developing", "sources": [A],
           "contradictions": [{"id": "K1", "reason": "",
                                "source": "wire"}]})
eq("error line uses the author's spelling (contradiction)",
   _r["shape_errors"],
   ["Claim-A: contradiction 0 reason missing or empty"])
# Mutant pin (a): the packet's TOP-LEVEL field names are
# checked -- a mutant skipping them passes every round-2
# pin. A broken character in a top-level key blocks.
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p["bad" + _SUR + "key"] = 1
_r = check_packet(_p)
eq("surrogate in a top-level field name: BLOCKED",
   _r["verdict"], "BLOCKED")
eq("surrogate in a top-level field name: fault named",
   any("a field name holds the lone surrogate" in e
       for e in _r["shape_errors"]), True)
eq("surrogate in a top-level field name: claim graded",
   [row["id"] for row in _r["claims"]], ["ok"])
# (Mutant pin (b) is the faulted-twin-first case above:
# forgetting a text-faulted claim's id would let the later
# clean claim grade, failing those two checks.)
# The receipt's own hash is guarded too: a set title can
# be hashed as a packet (json's default=str) but not as
# a receipt (no default there) -- the failure is a
# refusal carrying the marker, never a crash, never a
# cleared receipt.
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p["packet"] = {"a", "b"}
_r = check_packet(_p)
eq("set title: verdict BLOCKED", _r["verdict"], "BLOCKED")
eq("set title: packet hash is real (default=str)",
   _r["packet_sha256"] != _MARKER, True)
eq("set title: receipt hash is the marker",
   _r["receipt_sha256"], _MARKER)
eq("set title: refusal named",
   any("receipt could not be hashed" in e
       for e in _r["shape_errors"]), True)
eq("set title: render does not crash",
   render(_r).encode("utf-8", "strict") is not None, True)
# Python-built packets (Claude's list): each now refuses
# in shape instead of crashing as on main.
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p[(1, 2)] = "x"
_r = check_packet(_p)
eq("tuple key: BLOCKED with the marker",
   (_r["verdict"], _r["packet_sha256"]),
   ("BLOCKED", _MARKER))
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p["big"] = 10 ** 5000
_r = check_packet(_p)
eq("integer past the digit limit: BLOCKED with the marker",
   (_r["verdict"], _r["packet_sha256"]),
   ("BLOCKED", _MARKER))
_p = packet([{"id": "ok", "claim": SKY,
              "drawer": "developing", "sources": [A]}])
_p["self"] = _p
_r = check_packet(_p)
eq("self-containing packet: BLOCKED", _r["verdict"],
   "BLOCKED")
eq("self-containing packet: circular named",
   any("contains itself" in e for e in _r["shape_errors"]),
   True)
eq("self-containing packet: nothing graded",
   _r["claims"], [])
# Round 4 (Claude's re-grade of 673cc9e): the text walk
# built every item's full path string before visiting any
# of them, so one long field name was copied once per item
# under it; and a wrong-typed drawer crashed the gate (on
# main too). Two fixes, each pinned.
import tracemalloc as _tm4  # noqa: E402

_LONG4 = "a" * 100000


def _big4(key):
    return {"packet": "t", "claims": [
        {"id": "ok", "claim": SKY, "drawer": "developing",
         "sources": [dict(A, parents=[])]}],
        key: [0] * 100000}


def _peak4(fn):
    _tm4.start()
    try:
        out = fn()
        return out, _tm4.get_traced_memory()[1]
    finally:
        _tm4.stop()


# Break 1, behaviour: her two packets grade exactly as a
# small-named equivalent does -- no MemoryError, the good
# claim graded, nothing refused.
_r_long4 = check_packet(_big4(_LONG4))
_r_short4 = check_packet(_big4("k"))
eq("long name over 100k items: verdict",
   _r_long4["verdict"], "CLEAR TO POST")
eq("long name over 100k items: claim graded",
   [row["id"] for row in _r_long4["claims"]], ["ok"])
eq("short name over 100k items: verdict",
   _r_short4["verdict"], "CLEAR TO POST")
# Break 1, the memory pin -- RELATIVE, not a fixed figure
# (her refinement: total process memory differs across
# Pythons and machines, so a tight absolute ceiling could
# fail for no reason). tracemalloc counts only Python
# allocations; the same packet is run under the long name
# and under a short one, fixtures built outside the traced
# region, and the peaks must come out nearly equal. On
# this machine the measured peaks were 20.1 MB (long) vs
# 19.7 MB (short), ratio 1.02, diff +0.4 MB; the bound
# below -- long <= short x 2 + 4 MB -- leaves roughly ten
# times that headroom, while the parent walk's blow-up
# (~10 GB of path strings for this packet) misses it by
# orders of magnitude.
_p_long4 = _peak4(lambda: check_packet(_big4(_LONG4)))[1]
_p_short4 = _peak4(lambda: check_packet(_big4("k")))[1]
eq("walk memory is name-length independent "
   "(long <= short x 2 + 4 MB)",
   _p_long4 <= _p_short4 * 2 + 4_000_000, True)
# Break 1, report time: many faults under one long name
# must produce a bounded REPORT, not a bounded walk and an
# unbounded receipt. Each fault message shows the name
# truncated (ellipsis present), no message runs long, and
# the total error text grows by at most the truncated
# step per fault over the short-named twin.
_faulty4 = ["bad" + _SUR] * 3000
_rf_long4 = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}], _LONG4: _faulty4})
_rf_short4 = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}], "k": _faulty4})
eq("many faults under a long name: verdict",
   _rf_long4["verdict"], "BLOCKED")
eq("many faults under a long name: good claim graded",
   [row["id"] for row in _rf_long4["claims"]], ["ok"])
eq("many faults under a long name: every message bounded",
   max(len(e) for e in _rf_long4["shape_errors"]) <= 400,
   True)
eq("many faults under a long name: name shown truncated",
   "…" in _rf_long4["shape_errors"][0], True)
eq("many faults: report grows by <=128 chars per fault "
   "over the short-named twin",
   sum(len(e) for e in _rf_long4["shape_errors"])
   - sum(len(e) for e in _rf_short4["shape_errors"])
   <= 3000 * 128, True)
# Long names nested inside each other: the one fault's
# message truncates EACH step, so it stays short.
_rn4 = check_packet({"packet": "t", "claims": [
    {"id": "ok", "claim": SKY, "drawer": "developing",
     "sources": [dict(A, parents=[])]}],
    "b" * 50000: {"c" * 50000: "x" + _SUR}})
eq("nested long names: one fault, verdict BLOCKED",
   (len(_rn4["shape_errors"]), _rn4["verdict"]),
   (1, "BLOCKED"))
eq("nested long names: message bounded and truncated",
   len(_rn4["shape_errors"][0]) <= 400
   and "…" in _rn4["shape_errors"][0], True)
# Break 2: a wrong-typed drawer refuses as an unknown
# drawer, in shape, naming the claim -- no crash. (On
# main and on 673cc9e each of these raises TypeError:
# unhashable type out of check_packet.)
for _bad_drawer in (["developing"], {"x": 1}, 3):
    _rd4 = check_packet(packet([
        {"id": "d1", "claim": SKY, "drawer": _bad_drawer,
         "sources": [A]}]))
    eq(f"drawer of type {type(_bad_drawer).__name__}: "
       "verdict BLOCKED", _rd4["verdict"], "BLOCKED")
    eq(f"drawer of type {type(_bad_drawer).__name__}: "
       "refused as unknown drawer, claim named",
       any(e.startswith("d1: unknown drawer")
           for e in _rd4["shape_errors"]), True)
    eq(f"drawer of type {type(_bad_drawer).__name__}: "
       "nothing graded", _rd4["claims"], [])

# Round 5 (Claude's short re-grade of de797e4): round 3
# gave the error lines the author's spelling, and an
# over-long id is copied into EVERY error line about its
# claim -- her case: a 100,000-char id with 1,000 empty
# contradictions made ~300 MB of error text from a 0.1 MB
# packet (the 1,000,000-char / 10,000-contradiction case
# MemoryErrored at a 3 GB cap); main writes <unnamed> for
# an id over 128 chars and stays at 0.2 MB. The fix keys
# the error-line label on the author's spelling: at most
# 128 chars it is shown, past it the lines say <unnamed>,
# and the refusal line still quotes the full id once.
# Her case, pinned with a generous bound (her scratch fix
# measured 0.3 MB total error text; the bound is 1 MB):
_LONG5 = "x" * 100000
_r5 = check_packet(packet([
    {"id": _LONG5, "claim": SKY, "drawer": "developing",
     "sources": [A], "contradictions": [{}] * 1000}]))
_errtext5 = "\n".join(_r5["shape_errors"])
eq("over-long id: verdict BLOCKED", _r5["verdict"],
   "BLOCKED")
eq("over-long id: total error text under 1 MB",
   len(_errtext5) < 1_000_000, True)
eq("over-long id: per-contradiction lines say <unnamed>",
   any(e.startswith("<unnamed>: contradiction")
       for e in _r5["shape_errors"]), True)
eq("over-long id: no error line repeats the full id",
   max(len(e) for e in _r5["shape_errors"]
       if _LONG5 not in e) < 1000, True)
eq("over-long id: refusal quotes the full id once",
   _errtext5.count(_LONG5), 1)


# ---- Foldquote joint (Dec 22, 2026; Vesper's final ruling) ----
# Every check below pins a stated rule of the joint: folded bounds
# per quote / per claim / per packet, the packet raw aggregate,
# the entry ceilings, cache purity, and the pairing's folded
# reference. Legitimate packets at the old behaviour pass unchanged
# (the whole suite above is that pin).
import grade_ledger as _gl
from fold_bounds import FoldedSizeError as _FSE

# Rule: a fold-expanding quote over the per-quote folded bound is
# refused as a teaching size refusal naming the bound hit, the
# folded and raw lengths, and the expanding character.
_r = check_packet(packet([{"id": "fq1", "claim": SKY,
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a",
                                        "quote": "\ufdfa" * 9999}]}]))
_errs = " ".join(_r["shape_errors"])
eq("foldquote: expanding quote blocked", _r["verdict"], "BLOCKED")
eq("foldquote: refusal is a size refusal", "size refusal" in _errs, True)
eq("foldquote: bound named", "per-quote folded bound" in _errs, True)
eq("foldquote: folded length stated", "179982" in _errs, True)
eq("foldquote: expanding char named", "U+FDFA" in _errs, True)
eq("foldquote: shorten-or-split taught", "split" in _errs, True)

# Rule: legitimate non-Latin testimony under the bounds is NOT
# size-refused and grades normally (a row is produced). Named
# precisely (fix round 1, Vesper's addendum): this pin proves
# the quote is ACCEPTED AND GRADED, not that it is COUNTED --
# whether non-Latin testimony can count is the support
# tokeniser's question, the separate flagged language-exclusion
# joint, not this one.
_r = check_packet(packet([{"id": "fq2", "claim": "السماء زرقاء",
                           "drawer": "reported",
                           "sources": [{"root": "a",
                                        "quote": "السماء زرقاء اليوم"}]}]))
eq("foldquote: non-Latin quote accepted, not size-refused",
   any("size refusal" in e for e in _r["shape_errors"]), False)
eq("foldquote: non-Latin quote accepted and graded (not counted)",
   len(_r["claims"]), 1)

# Rule: per-claim aggregate folded bound -- two quotes each under
# the per-quote bound refuse together over 10,000.
_q6 = "The sky is blue. " * 360  # 6120 chars folded each
_r = check_packet(packet([{"id": "fq3", "claim": SKY,
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a", "quote": _q6},
                                       {"root": "b", "quote": _q6}]}]))
eq("foldquote: claim aggregate bound named",
   any("per-claim aggregate folded bound" in e
       for e in _r["shape_errors"]), True)

# Rule: per-packet aggregate folded bound -- the claim that pushes
# the packet over 10,000 folded is refused; the first still grades.
_r = check_packet(packet([
    {"id": "fq4a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "a", "quote": _q6}]},
    {"id": "fq4b", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "b", "quote": _q6}]}]))
eq("foldquote: packet aggregate bound named",
   any("per-packet aggregate folded bound" in e
       for e in _r["shape_errors"]), True)
eq("foldquote: first claim still graded", len(_r["claims"]), 1)

# Rule: per-packet aggregate RAW bound -- quotes heavy in dropped
# (Cf) characters stay tiny folded but count raw.
_zw = "blue" + "\u200b" * 8000
_r = check_packet(packet([
    {"id": f"fq5{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"r{i}", "quote": _zw}]} for i in range(3)]))
eq("foldquote: packet raw bound named",
   any("per-packet aggregate raw bound" in e
       for e in _r["shape_errors"]), True)

# Rule: entry ceilings -- 100 claims and 100 sources per packet.
_r = check_packet(packet([
    {"id": f"fq6-{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": "a", "quote": "The sky is blue."}]}
    for i in range(101)]))
eq("foldquote: claim ceiling named",
   any("100 claims per packet" in e for e in _r["shape_errors"]), True)
_r = check_packet(packet([
    {"id": f"fq7-{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"s{i}-{j}", "quote": "The sky is blue."}
                 for j in range(60)]} for i in range(2)]))
eq("foldquote: source ceiling named",
   any("100 sources per packet" in e for e in _r["shape_errors"]), True)

# Rule (pairing seam): the pairing walks folded quote references,
# so a heavily overlapped claim whose quotes wear long raw
# spellings of dropped characters counts the maximum matching,
# identically in every listing order.
import itertools as _it
_adv_q = {k: "The sky is blue, marker " + k + " " + "\u200b" * 500
          for k in ("q1", "q2", "q3", "q4")}
_adv = [("r1", "q1"), ("r1", "q2"), ("r2", "q1"), ("r2", "q2"),
        ("r3", "q3"), ("r4", "q3"), ("r3", "q4"), ("r4", "q4")]
_counts = set()
for _perm in [_adv, _adv[::-1], _adv[3:] + _adv[:3]]:
    _r = check_packet(packet([{
        "id": "fq8", "claim": SKY, "drawer": "working-but-certified",
        "sources": [{"root": a, "quote": _adv_q[q]} for a, q in _perm]}]),
        anchored_roots={"r1", "r2", "r3", "r4"})
    _counts.add(_r["claims"][0]["witness_count"])
eq("foldquote: adversarial pairing counts the maximum", _counts, {4})

# ---- Foldquote FIX ROUND 1 (Claude's grade; Vesper's rulings) ----
import json as _json
from fold_bounds import folded_length as _flen

# Break 4: the folded length is the TRUE folded length -- ᾳ
# (U+1FB3) counts 1 raw but folds to 2, so the branch's first
# counter let 9,999 through as 9,999 while they folded to
# 19,998. Both sides of the bound at the true count. The exact
# edge is pinned at the shared validator (a 10,000-folded
# quote in a packet always also meets the packet aggregate,
# which counts the claim text too): 5,000 ᾳ fold to exactly
# 10,000 and stand; 5,001 fold to 10,002 and refuse, with the
# true length stated. In a packet, a 9,999-folded quote under
# a 1-char claim stands (packet total exactly 10,000).
from fold_bounds import check_quote as _fb_check_quote
eq("fix1: check_quote at exactly 10000 folded stands",
   _fb_check_quote("ᾳ" * 5000), 10000)
try:
    _fb_check_quote("ᾳ" * 5001)
    _cq_err = ""
except ValueError as _e:
    _cq_err = str(_e)
eq("fix1: check_quote at 10002 folded refuses",
   "per-quote folded bound" in _cq_err and "10002" in _cq_err, True)
_r = check_packet(packet([{"id": "fr1", "claim": "x",
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a",
                                        "quote": "ᾳ" * 4999 + "a"}]}]))
eq("fix1: 9999-folded quote stands in a packet",
   any("size refusal" in e for e in _r["shape_errors"]), False)
_r = check_packet(packet([{"id": "fr2", "claim": SKY,
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a",
                                        "quote": "ᾳ" * 5001}]}]))
_errs = " ".join(_r["shape_errors"])
eq("fix1: 5001 iota-subscripts refuse", "size refusal" in _errs, True)
eq("fix1: true folded length stated", "10002" in _errs, True)
eq("fix1: per-quote bound named", "per-quote folded bound" in _errs, True)
_r = check_packet(packet([{"id": "fr2b", "claim": "ᾳ" * 5001,
                           "drawer": "reported",
                           "sources": [{"root": "a",
                                        "quote": "The sky is blue."}]}]))
eq("fix1: claim text bound at the true folded length",
   any("claim text" in e and "10002" in e
       for e in _r["shape_errors"]), True)

# Break 7 (exact pins): the aggregate bounds at their exact
# values, both sides -- a mutant loosening any of them fails.
# The per-claim aggregate counts the claim's QUOTES (the claim
# text rides the packet aggregate), so its exact edge is:
# quotes summing to 10,000 pass validation (the packet bound
# then refuses the packet, a different named bound), and
# 10,001 refuse in validation under the claim bound's own name.
_base = _flen(SKY)[0]
_q1 = "x" * 5985
_q2 = "y" * 4015
_r = check_packet(packet([{"id": "fr3", "claim": SKY,
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a", "quote": _q1},
                                       {"root": "b", "quote": _q2}]}]))
eq("fix1: claim quotes at exactly 10000 pass the claim bound",
   any("per-claim aggregate folded bound" in e
       for e in _r["shape_errors"]), False)
_r = check_packet(packet([{"id": "fr3b", "claim": SKY,
                           "drawer": "working-but-certified",
                           "sources": [{"root": "a", "quote": _q1},
                                       {"root": "b", "quote": _q2 + "y"}]}]))
eq("fix1: claim quotes at 10001 refuse the claim bound",
   any("per-claim aggregate folded bound" in e
       for e in _r["shape_errors"]), True)
_p1 = "x" * 5985                       # claim total 6000
_p2 = "y" * (10000 - 6000 - _base)     # claim total 4000
_r = check_packet(packet([
    {"id": "fr4a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "a", "quote": _p1}]},
    {"id": "fr4b", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "b", "quote": _p2}]}]))
eq("fix1: packet folded at exactly 10000 stands",
   any("size refusal" in e for e in _r["shape_errors"]), False)
_r = check_packet(packet([
    {"id": "fr4a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "a", "quote": _p1}]},
    {"id": "fr4b", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "b", "quote": _p2 + "y"}]}]))
eq("fix1: packet folded at 10001 refuses the crossing claim",
   any("per-packet aggregate folded bound" in e
       for e in _r["shape_errors"]), True)
eq("fix1: packet folded refusal keeps the first claim",
   len(_r["claims"]), 1)
_zwq = "blue" + "\u200b" * 9981       # raw 9985, folded 4
_r = check_packet(packet([
    {"id": f"fr5{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"r{i}", "quote": _zwq}]} for i in range(2)]))
eq("fix1: packet raw at exactly 20000 stands",
   any("size refusal" in e for e in _r["shape_errors"]), False)
_zwq2 = "blue" + "\u200b" * 9982
_r = check_packet(packet([
    {"id": f"fr5{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"r{i}", "quote": _zwq2}]} for i in range(2)]))
eq("fix1: packet raw at 20002 refuses",
   any("per-packet aggregate raw bound" in e
       for e in _r["shape_errors"]), True)

# Break 7 (ceilings, standing side): exactly 100 claims and
# exactly 100 sources stand; the refusing sides are pinned
# above (fq6/fq7 blocks).
_r = check_packet(packet([
    {"id": f"fr6-{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": "a", "quote": "The sky is blue."}]}
    for i in range(100)]))
eq("fix1: exactly 100 claims stand", len(_r["claims"]), 100)
_r = check_packet(packet([
    {"id": "fr7", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"s{i}", "quote": "The sky is blue."}
                 for i in range(100)]}]))
eq("fix1: exactly 100 sources stand",
   any("100 sources per packet" in e for e in _r["shape_errors"]), False)

# Break 6: packet-level refusals teach like claim-level ones --
# the lengths or counts that crossed, and the way out.
_r = check_packet(packet([
    {"id": "fr8a", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "a", "quote": _q6}]},
    {"id": "fr8b", "claim": SKY, "drawer": "working-but-certified",
     "sources": [{"root": "b", "quote": _q6}]}]))
_errs = " ".join(_r["shape_errors"])
eq("fix1: packet folded refusal states the claim length",
   "6135" in _errs, True)
eq("fix1: packet folded refusal states the packet total",
   "12270" in _errs, True)
eq("fix1: packet folded refusal teaches the split",
   "split the packet" in _errs, True)
_r = check_packet(packet([
    {"id": f"fr9-{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": f"s{i}-{j}", "quote": "The sky is blue."}
                 for j in range(60)]} for i in range(2)]))
_errs = " ".join(_r["shape_errors"])
eq("fix1: packet source refusal states the counts",
   "120" in _errs and "split the packet" in _errs, True)
_r = check_packet(packet([
    {"id": f"fr10-{i}", "claim": SKY, "drawer": "reported",
     "sources": [{"root": "a", "quote": "The sky is blue."}]}
    for i in range(101)]))
_errs = " ".join(_r["shape_errors"])
eq("fix1: packet claim refusal states the position",
   "claim 101 of 101" in _errs, True)

# Break 1: listing order decides nothing. The counted set is
# main's in every listing order -- the fold-alike pair (main
# counts r1, the raw-smaller quote) and the cross-group case
# where folded order and raw order disagree (main counts
# RootR with the capital-T quote, the raw-smaller one; the
# branch's folded key counted the mirror pair). The receipt's
# verdict content (counted marks per root+quote, counts,
# drawer) is identical across orders; row order and the
# packet hash follow the packet as listed, as on main.
def _fr_pair(order):
    _srcs = [{"root": "r1", "quote": "The sky is blue.", "parents": []},
             {"root": "r2", "quote": "the sky is blue", "parents": []}]
    if order:
        _srcs = _srcs[::-1]
    return check_packet(packet([{
        "id": "fr11", "claim": SKY, "drawer": "working-but-certified",
        "sources": _srcs}]), anchored_roots={"r1", "r2"})

for _o in (0, 1):
    _r = _fr_pair(_o)
    _counted = [g["root"] for g in _r["claims"][0]["guard"] if g["counted"]]
    eq(f"fix1: fold-alike pair counts main's source (order {_o})",
       _counted, ["r1"])
_RIVER = "the river runs cold and clear through the valley today"
_QA = "the river runs cold and clear through the valley today"
_QB = "The river runs cold and clear through the valley todays"
_river = [{"root": "RootR", "quote": _QA, "parents": []},
          {"root": "RootR", "quote": _QB, "parents": []},
          {"root": "RootS", "quote": _QA, "parents": []},
          {"root": "RootS", "quote": _QB, "parents": []}]
_verdicts = set()
for _perm in (_river, _river[::-1],
              [_river[1], _river[3], _river[0], _river[2]]):
    _r = check_packet(packet([{
        "id": "fr12", "claim": _RIVER,
        "drawer": "working-but-certified", "sources": _perm}]),
        anchored_roots={"RootR", "RootS"})
    _c = _r["claims"][0]
    _pairs = tuple(sorted(
        (_s["root"], _s["quote"]) for _s, _g in zip(_perm, _c["guard"])
        if _g["counted"]))
    _verdicts.add((_pairs, _c["witness_count"], _c["earned_drawer"]))
eq("fix1: cross-group verdict identical in every order",
   len(_verdicts), 1)
eq("fix1: cross-group counted set is main's",
   next(iter(_verdicts))[0], (("RootR", _QB), ("RootS", _QA)))
eq("fix1: cross-group witness count", _r["claims"][0]["witness_count"], 2)

# Addendum (packet-level first-come): the packet aggregate is
# accounted in canonical claim order, so shuffling the claims
# cannot change WHICH claims grade. Three claims at 4,000
# counted folded each against the 10,000 packet bound: the two
# canonically first (pk-a, pk-b) grade and pk-c is refused, in
# every listing order.
def _pk_claim(_cid, _fill):
    return {"id": _cid, "claim": SKY,
            "drawer": "working-but-certified",
            "sources": [{"root": f"root-{_cid}",
                         "quote": _fill * 3985}]}
_pk = [_pk_claim("pk-a", "x"), _pk_claim("pk-b", "y"),
       _pk_claim("pk-c", "z")]
for _perm in (_pk, _pk[::-1], [_pk[1], _pk[2], _pk[0]]):
    _r = check_packet(packet(list(_perm)))
    _graded = sorted(c["id"] for c in _r["claims"])
    _refused = [e.split(":")[0] for e in _r["shape_errors"]
                if "per-packet aggregate folded bound" in e]
    eq("fix1: packet canonical order grades the same claims",
       (_graded, _refused), (["pk-a", "pk-b"], ["pk-c"]))

# Addendum (cache byte bound): the fold caches are bounded by
# total cached CHARACTERS, not entry count -- a stream of
# distinct near-cap strings cannot grow them without limit.
from provenance_gate import _quote_keys as _qk_stream
from provenance_gate import _quote_keys_cache as _qkc
_len0 = len(_qkc)
for _i in range(300):
    _qk_stream(f"stream {_i} " + "w" * 9890)
eq("fix1: quote-keys cache bounded by characters",
   _qkc.chars <= 2000000, True)
eq("fix1: quote-keys cache stopped taking entries",
   len(_qkc) - _len0 < 300, True)

# Rule (cache): the memoised cleaners are pure -- repeated
# inputs give identical outputs, and the cache actually serves
# the repeats. _clean is NOT idempotent, and the claim that it
# was (made in the foldquote build) is corrected here in fix
# round 1: the sample below happens to be a fixed point, but a
# second pass changes other strings -- the digit/letter spacing
# split runs last, so its output can hand the next pass a new
# boundary. Nothing in the house cleans twice; the single-pass
# outputs are pinned as the truth, so an iterate-to-fixed-point
# "fix" -- which would change first-pass outputs, i.e. main's
# behaviour -- fails here.
_s = "Café \ufdfa isn't non-blue 1,234"
eq("foldquote: _clean sample is a fixed point", _gl._clean(_gl._clean(_s)),
   _gl._clean(_s))
eq("fix1: _clean single-pass truth (digit split)",
   (_gl._clean("6n4"), _gl._clean(_gl._clean("6n4"))), ("6n 4", "6 n 4"))
eq("fix1: _clean single-pass truth (prefix join)",
   (_gl._clean("5non-lec"), _gl._clean(_gl._clean("5non-lec"))),
   ("5 non-lec", "5 nonlec"))
_gl._clean("cache probe one")
_hits0 = _gl._clean.cache_info().hits
_gl._clean("cache probe one")
eq("foldquote: _clean cache serves repeats",
   _gl._clean.cache_info().hits > _hits0, True)
from provenance_gate import _quote_keys as _qk
eq("foldquote: _quote_keys stable", _qk("Soupçon \ufdfa"),
   _qk("Soupçon \ufdfa"))

print("FAIL\n" + "\n".join(fails) if fails
      else f"ALL PASS ({checks} checks)")
sys.exit(1 if fails else 0)
