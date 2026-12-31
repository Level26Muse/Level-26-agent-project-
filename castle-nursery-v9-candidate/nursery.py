#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-19
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
# WORKING COPY — 2026-12-30: guest break-check fixes. Gemini's and
# Grok's claims were verified against the sealed original claim by
# claim (see VERDICTS.md beside this file); each fix below is
# marked "FIX (claim N)" at its site. This file is NOT the sealed
# castle/nursery.py of the four-memory experiment (main c0c1736) --
# that original is untouched. Built at Patrick's order, Dec 30, 2026.
# ROUND 2 — 2026-12-30: Gemini's five round-2 claims against the
# round-1 working copy, verified by execution (see
# VERDICTS-ROUND2.md beside this file); each round-2 fix is marked
# "FIX (round 2, claim N)" at its site.
# ROUND 3 — 2026-12-30: Gemini's three round-3 claims against the
# round-2 working copy, verified by execution (see
# VERDICTS-ROUND3.md beside this file); all three confirmed, each
# round-3 fix is marked "FIX (round 3, claim N)" at its site.
# ROUND 4 — 2026-12-30: Gemini's one round-4 claim against the
# round-3 working copy (an open dispute laundered through
# supersession: supersede the disputed claim onto a rooted
# successor, then promote the successor while the ancestor's
# contradiction stands), verified by execution (see
# VERDICTS-ROUND4.md beside this file): NOT CONFIRMED.
# Supersession carries unresolved contradictions to the
# successor on every fence path, live and replay alike, and
# promotion refuses the successor while one stands. No code
# change this round; this header block is the only difference
# from the round-3 copy.
# ROUND 5 — 2026-12-30: Claude's two claims against the round-4
# copy, from the fix descriptions only, verified by execution
# (see VERDICTS-CLAUDE.md beside this file). Claim A (a fresh
# doubt id from the same hand lands after each withdrawal, so
# the round-1 claim-9 bar is dodged): mechanism confirmed,
# rule break NOT CONFIRMED -- the new-doubt road is the stated,
# pinned design ("anyone may doubt"; test_fixes pins "a new
# doubt from the same hand still lands"). No change for A.
# Claim B (retired-content inheritance dodged by one capital
# or one space): PARTLY CONFIRMED -- case and whitespace
# variants of retired content inherited nothing, shedding
# spent roots and open disputes alike, against the design's
# "a new name is not a laundry"; punctuation and accent
# variants are not the same content under the rule she
# proposed. FIXED in her middle way at the four trigger
# sites: inheritance now matches on _inherit_key (case
# folded, whitespace collapsed, accents distinct), marked
# "FIX (Claude claim B)" at each site; the round-1 claim-18
# protection stands (accent-erased spellings still import
# nothing), and folded naming (retired_hits) is unchanged.
# ROUND 6 — 2026-12-31: Claude's follow-up on her own middle
# way, verified by execution (see VERDICTS-CLAUDE2.md beside
# this file): CONFIRMED. The two spellings of é -- precomposed
# U+00E9 and e + combining acute U+0301 -- are canonically
# equivalent and render identically, but the round-5 key held
# them apart, so a retired claim re-typed with the other
# spelling came back clean of spent roots and open disputes,
# both directions, live and replay. FIXED in her proposed
# remedy: _inherit_key now NFC-normalises before folding
# (and again after casefolding), marked "FIX (Claude é)" at
# the helper and at all four trigger sites. No house pin
# held the old behaviour -- the pin battery was searched and
# is silent on canonical equivalence; the only assertions of
# it stood in the keeper's own round controls, which encoded
# the superseded wording and are amended in this copy with
# their counts unchanged. Accent-distinctness stands: café
# and cafe (and cafè) still key apart and import nothing
# across. The pin battery and all prior rounds' test files
# pass with counts identical to rounds 1-5.
"""The Nursery: memory quarantine with associative ranking.

ChatGPT Audit005 contribution (Dec 19, 2026), rebuilt as a falsifiable
joint beside the grade ledger: an association is born quarantined and
graduates only on provenance, never on activation.

Design, in one paragraph. Every observation carries provenance: a
source and an explicit lineage state -- parents=None (omitted) is
undeclared and mints no root, parents=() declares an origin, named
parents declare derivation from those observations. Its
*lineage roots* are the origin sources reached by walking parents to
the leaves, so ten copies of one report are one root, not ten
witnesses. Promotion from ``quarantine`` to ``working`` requires at
least two independent lineage roots, no unresolved contradiction, and
no measured modern-Hopfield blend (margin below threshold or a
degenerate centroid); no rival/no geometry is not applicable, so the
first honest claim is not trapped and no dummy rival is rewarded.
Parents must belong to the same claim, so lineage cannot be laundered
across claims or out of a tombstone. A verifier who read a parent
but measured independently declares ``independent=True`` and then
contributes its own root beside the parents' roots; a named-parent
child without that declaration is a copy and adds none. Omitted
parents are neither origin nor copy: lineage undeclared, roots
empty, promotion cannot use it. Declarations are custody claims,
like lineage itself. Supersession carries authority: only a root
of the old claim, or the keeper, may retire it, with a stated
reason -- a rival cannot be censored into junk to clear a margin.
Contradictions carry their contradictor; a false-alarm resolution
is the contradictor's or keeper's to make, a sustained one the
keeper's alone. Consolidation echo is refused: one source pushes
an edge once per direction per decay epoch, however often it calls.
Working is not latched: a rival arriving inside the margin demotes
a working claim (margin-demoted, restorable when separation
returns), so an honest snapshot never refuses its own rollback.
ACT-R activation (base level + fan-penalised cue association) and
restart diffusion rank candidates for inspection; they cannot promote,
because activation is a ranking device, not evidence. A contradiction
demotes ``working`` to ``disputed``; disputed associations stay usable
for investigation and can graduate again when the contradiction is
resolved as a false alarm (restoration, root set still spent) or,
after a sustained disposition, when the promotion rule re-passes on
a fresh root. Retrieval never strengthens
anything by itself (no Hebbian feedback loop): edge weights change
only through an explicit, provenance-bearing consolidation event, with
Oja-style decay and a hard cap. Every state can be snapshotted to a
canonical hash and rolled back exactly.

Grok eight invariants (Dec 19, 2026), applied as falsifiable rules:
(1) canonical -- an order-independent canonical projection hashes the
same however observations arrived; (2) supersession -- a superseded
claim is a retained tombstone, never deleted, never promotable, and
only the canonical head accepts new observations; (3) consuming --
promotion consumes the root set it used, so re-promotion after a
demotion needs a fresh root, and a mere check consumes nothing;
(4) promotion gate -- every term (roots, fresh root, contradiction,
margin, not superseded) is shown and all must pass; ranking,
retrieval and consolidation cannot bypass it; (5) bounds -- every
parameter and input is finite and range-checked, probabilities stay
in (0, 1), diffusion mass is conserved; (6) echo -- copies, parent
chains and repeated retrieval add no roots and strengthen nothing;
(7) hash -- snapshots carry version + config and roll back exact or
refused, structurally inconsistent states refused even with a
recomputed hash; (8) decay -- activation decays with age and edges
decay only by explicit provenance-bearing event, and decay never
promotes or demotes by itself.

Boundaries, labelled: vectors and cues are supplied by the caller --
this module does not embed, parse, or understand content, so content
that contradicts its claim key is a caller custody claim it cannot
judge (empty content is refused structurally). Labels are canonical
(the house fold of _label: NFKD, iota subscript written out, format
characters removed, fold letters mapped, case folded), so relabelling a
source by case or zero-width characters is not a new witness.
Lineage is as declared; a liar who declares two roots for one origin
defeats the independence count, so roots are custody claims, not
proof of independence. Hopfield margin measures separation in the supplied
geometry, not truth. ACT-R parameters are modelling choices, not
constants of nature. Support/activation scores are refused as truth
measures throughout. Retrievals counts completed retrieve() calls,
abstentions included, raising calls excluded; each completed call
logs a bare retrieve marker and rollback refuses a counter that
does not match its markers (snapshot v6; v5 refused, no migration
-- v5 cannot distinguish omitted parents from declared origin, and
synthesising that distinction would launder lineage). Padding
markers and counter together is a self-consistent fabrication:
the hash is a checksum, not authentication.

Snapshot v7 (dual-key joint, Dec 21, 2026): every stored label
carries both of its canonical keys -- the bare key (iota subscript
dropped) and the full key (iota subscript written out) -- and
roots are counted by GROUP: two spellings are one root iff they
share either key, transitively closed, in this module and in
swarm, provenance and Dot alike. A spelling that bridges two
counted groups merges them, logged as a bridge_merge event; a
working claim the merge drops below the gate demotes at once
(bridge_demote), restores re-derive from the merged evidence, and
spent roots stay spent as groups. Authority is narrower than
counting: superseding a claim or withdrawing a contradiction
needs a key shared DIRECTLY with the root or contradictor, never
a transitive bridge. Version-6 snapshots are recognised as old
(rollback refuses them by version) and convert only through
migrate_legacy_snapshot, which flags iota-bearing stored labels
untraceable instead of guessing the bare key they were born with.

Snapshot v8 (bridge-terms joint, Dec 22, 2026): edge pushes and
consolidate events carry both keys too, so one source respelled
pushes an edge once, before and after a rollback alike. A claim's
root groups are taken over its own roots AND the spent roots it
inherited, so a merge arriving through supersession is logged,
demotes and re-derives exactly like one arriving by observation;
inheriting a spent root carries its whole group. A working claim
is held to the same terms live, on restore and at rollback
(_terms_met). Version-7 snapshots convert through migration.

Snapshot v9 (retirement joint, Dec 24, 2026): a fifth status,
"retired" -- a claim ended on the record by retire(), under the
eligible-root discipline of the joint-2 design (an eligible root's
standing request plus the keeper, all promotion-time roots
together, or, where no eligible root exists, the keeper alone
after a public delay of 200 events not the keeper's). A retired
claim keeps everything it held -- observations, contradictions,
spent roots -- and serves nothing: it leaves the ranking
geometry, refuses observation, doubt, resolution and
supersession on both sides, and is counted, never hidden, by
retrieve(). Its reason rides the retire event (canonical) and
the association's retired_reason (a cache snapshot validation
compares against the event); a retired claim with an empty
reason is unconstructible by any path. Declared rests (rest_on)
ride the state as a top-level "rests" list. Version-8 snapshots
convert through migration, which refuses any v8 association
claiming the retired status the version never wrote.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import unicodedata
from dataclasses import dataclass, field

STATUSES = ("quarantine", "working", "disputed", "superseded",
            "retired")
SNAPSHOT_VERSION = 12
KEEPER = "keeper"
KEEPER_KEYS = (KEEPER, KEEPER)


def _bounded(value, lo, hi, name, *, lo_open=False, hi_open=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    try:
        value = float(value)
    except OverflowError:
        raise ValueError(f"{name} out of bounds") from None
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < lo or (lo_open and value == lo):
        raise ValueError(f"{name} out of bounds")
    if value > hi or (hi_open and value == hi):
        raise ValueError(f"{name} out of bounds")
    return value + 0.0  # canonicalise -0.0


_LABEL_FOLD = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
               "ł": "l", "þ": "th", "ð": "d", "ı": "i",
               "ħ": "h", "ŧ": "t"}


def _label_keys(value, name):
    """The two canonical keys of a label, (bare, full) -- the pair
    NoHardDrive._identity_keys computes. Both are the house fold
    (NFKD, format and combining characters removed, the _LABEL_FOLD
    letters mapped -- ħ->h and ŧ->t included: neither decomposes
    under NFKD, so unmapped they survived as distinct labels --
    whitespace collapsed, case folded); they differ only on the
    Greek iota subscript (U+0345): bare drops the mark, full
    rewrites it to a whole iota BEFORE the strip. So "ᾳ" is
    (α, αι): it shares its bare key with plain "α" and its full
    key with "ΑΙ", which share neither key with each other. Dual-key
    counting (snapshot v7): two spellings are the same source iff
    they share EITHER key, transitively closed -- see _group_pairs.
    "Root-A", "root-a" and "root-a<ZWSP>" are one source under both
    keys, not three witnesses."""
    if not isinstance(value, str) or len(value) > 128:
        raise ValueError(f"{name} must be a non-empty label <= 128 chars")
    decomposed = unicodedata.normalize("NFKD", value)

    def fold(text):
        cleaned = "".join(ch for ch in text
                          if unicodedata.category(ch) not in ("Cf", "Mn"))
        return " ".join("".join(_LABEL_FOLD.get(ch, ch)
                                for ch in cleaned.casefold()).split())
    bare = fold(decomposed)
    # Empty with the iota mark dropped means there is no letter under
    # it: a bare mark is no label, as in NoHardDrive.
    full = bare and fold(decomposed.replace("\u0345", "\u03b9"))
    if not full or len(full) > 128 or len(bare) > 128:
        raise ValueError(f"{name} must be a non-empty label <= 128 chars")
    return bare, full


def _label(value, name):
    # The full key: the one spelling used to NAME a label. Snapshots
    # before v7 stored these strings alone, so a snapshot written
    # before ħ/ŧ/iota joined the fold can hold labels that are no
    # longer fixed points here (a literal ħ/ŧ; an "α" that was an
    # iota-subscript spelling): rollback refuses such a snapshot
    # exact-or-refused, and migrate_legacy_snapshot's refold repair
    # (vi) is the logged door for the labels that can be re-folded.
    return _label_keys(value, name)[1]


def _bare_key(value):
    """The bare key of an already-stored label string: fold without
    the iota rewrite. Used only to check that a stored bare key is
    a fixed point of its own fold at rollback."""
    decomposed = unicodedata.normalize("NFKD", value)
    cleaned = "".join(ch for ch in decomposed
                      if unicodedata.category(ch) not in ("Cf", "Mn"))
    return " ".join("".join(_LABEL_FOLD.get(ch, ch)
                            for ch in cleaned.casefold()).split())


def _group_pairs(pairs):
    """Dual-key grouping over (bare, full) key pairs.

    Two pairs are the same root iff they share the bare key OR the
    full key, transitively closed: a pair (α, αι) bridges the pairs
    (α, α) and (αι, αι) into one group although those two share no
    key directly. A group's name is the max full key among its
    pairs, as NoHardDrive names its witness groups. Returns
    (name_of, groups): name_of maps each pair to its group name;
    groups maps each name to the frozenset of its pairs."""
    pairs = frozenset(pairs)
    parent = {p: p for p in pairs}

    def find(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    by_key = {}
    for pair in pairs:
        for key in pair:
            if key in by_key:
                a, b = find(pair), find(by_key[key])
                if a != b:
                    parent[a] = b
            else:
                by_key[key] = pair
    members = {}
    for pair in pairs:
        members.setdefault(find(pair), []).append(pair)
    name_of, groups = {}, {}
    for group in members.values():
        name = max(p[1] for p in group)
        groups[name] = frozenset(group)
        for p in group:
            name_of[p] = name
    return name_of, groups


def _bare_of(bare, full):
    """Could this bare key belong to this full key? The bare key is
    the full key with iotas removed, never anything else: whole
    words of iotas may go too, since a mark standing on a space
    folds to a word of its own."""
    def drops(short, long):
        i = 0
        for ch in long:
            if i < len(short) and ch == short[i]:
                i += 1
            elif ch != "\u03b9":
                return False
        return i == len(short)
    left = bare.split()
    for word in full.split():
        if left and drops(left[0], word):
            left.pop(0)
        elif word.strip("\u03b9"):
            return False
    return bool(bare) and not left


def _key_pair_ok(pair):
    """A stored [bare, full] pair: both canonical, and compatible."""
    return isinstance(pair, (list, tuple)) and len(pair) == 2 \
        and all(isinstance(k, str) and 0 < len(k) <= 128 for k in pair) \
        and _bare_key(pair[0]) == pair[0] \
        and _label(pair[1], "label") == pair[1] \
        and _bare_of(pair[0], pair[1])


def _is_packet_hash(value):
    """A gate packet hash on a promote event: exactly a sha256
    hex digest, lowercase -- the shape provenance_gate writes."""
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value)


def _pair_of_str(value):
    return isinstance(value, list) and len(value) == 2 \
        and all(isinstance(k, str) for k in value)


def _dependents_field_ok(value, claim, assocs):
    """A retire event's dependents element: a JSON string holding
    the sorted list of dependent claim keys (events are lists of
    strings in this nursery, so the set rides encoded)."""
    if not isinstance(value, str):
        return False
    try:
        deps = json.loads(value)
    except ValueError:
        return False
    return isinstance(deps, list) \
        and all(isinstance(d, str) for d in deps) \
        and deps == sorted(set(deps)) \
        and claim not in deps \
        and all(d in assocs for d in deps)


def _known_claim_label(value, assocs):
    """A canonical claim key naming a claim in the record:
    the shape a corrects= citation must carry (Grok audit,
    Part 2 break 6). Live observe() admits no other -- the
    citation names the predecessor it corrects, a retired
    claim on the record -- so a snapshot observation
    citing a non-canonical label, or a claim that does not
    stand in the record, carries a citation live never
    wrote."""
    if not isinstance(value, str):
        return False
    try:
        return _label(value, "claim_key") == value \
            and value in assocs
    except ValueError:
        return False


def _discharge_receipt_candidacy_ok(e, candidacies):
    """The candidacy a discharge_receipt event names
    stands in the record as the only candidacy the live
    door writes a receipt for (Grok audit, Part 2
    break 2): a re-filing that answered an
    inadmissibility refusal of ANOTHER claim's
    candidacy. The field the event carries is the
    candidacy number as live stamps it
    (str(cand["number"]) in _discharge_receipt); any
    other value there -- a reserved name included -- is
    an event the live door never writes. The candidacy's
    recorded materiality is deliberately NOT read here:
    rollback recomputes materiality itself, and a
    receipt standing over a suppressed discharge is
    that judge's refusal to make (pinFH4), not this
    check's -- this check prices the event's standing
    to be in the log, not the discharge's truth."""
    sc = None
    for c in candidacies.get(e[1], []):
        if str(c.get("number")) == e[2]:
            sc = c
            break
    if sc is None:
        return False
    ref = sc.get("refiling") or {}
    if ref.get("addressee") != "refusal" \
            or ref.get("prior_claim") in (None, e[1]):
        return False
    prior = None
    for c in candidacies.get(ref["prior_claim"], []):
        if c.get("number") == ref.get("prior_candidacy"):
            prior = c
            break
    return prior is not None \
        and (prior.get("refusal") or {}).get("ground") \
        == "inadmissibility"


def _discharge_receipt_payloads_ok(e):
    """The four structures a discharge_receipt event
    stamps, in the shapes _discharge_receipt writes
    them (Grok audit, Part 2 break 2): the root and
    filer sets as [bare, full] string pairs, the anchor
    as its five fields (strings or None, as the pass
    line carries them), and the governing-line
    references as [check, hash, checker pair] triples
    naming exactly the containment and fidelity lines --
    the same structural demand receipt_verified makes
    when the receipt is judged. Parseability alone is
    not the schema: a receipt of "{}"s parses and is
    still an event the live door never writes."""
    try:
        roots = json.loads(e[6])
        filers = json.loads(e[7])
        anchor = json.loads(e[8])
        refs = json.loads(e[9])
    except ValueError:
        return False
    if not isinstance(roots, list) \
            or not all(_pair_of_str(p) for p in roots):
        return False
    if not isinstance(filers, list) \
            or not all(_pair_of_str(p) for p in filers):
        return False
    if not isinstance(anchor, list) or len(anchor) != 5 \
            or not all(x is None or isinstance(x, str)
                       for x in anchor):
        return False
    if not isinstance(refs, list) \
            or not all(isinstance(r, list) and len(r) == 3
                       and isinstance(r[0], str)
                       and _is_packet_hash(r[1])
                       and _pair_of_str(r[2]) for r in refs) \
            or {r[0] for r in refs} != {"containment",
                                        "fidelity"}:
        return False
    return True


def _snapshot_type_fault(state):
    """Structural types of a snapshot state, checked before the deep
    validation in rollback() reads anything with a hash, a sort or a
    comparison. The deep checks refuse in the codebase's idiom
    (ValueError), but several of them reach a set(), a sorted() or a
    dict membership first, where a wrong-typed value -- a list inside
    a root pair, a list as claim_key, an integer as supersedes --
    raised a raw TypeError instead of a refusal. Returns a message
    for the first fault found, or None. Types only: canonicality,
    bounds and cross-references stay with the deep checks, which now
    only ever see values they can read.

    FIX (claim 19): the re-filing record checks and the packet
    association check evaluated sorted(set(...)) BEFORE their
    element-type checks, so a nested list element (e.g.
    refiling.newness = [["x"]]) escaped as a raw TypeError,
    breaking this function's own contract. Element-type guards
    now stand before each of those evaluations."""
    def num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    for oid, o in state["observations"].items():
        if not isinstance(o, dict):
            return f"observation {oid!r} must be an object"
        for field in ("claim_key", "content", "source_id"):
            if not isinstance(o.get(field), str):
                return f"observation {oid!r} {field} must be a string"
        if not _pair_of_str(o.get("source_keys")):
            return (f"observation {oid!r} source_keys must be a "
                    "[bare, full] pair of strings")
        if o.get("parents") is not None and (
                not isinstance(o.get("parents"), list)
                or not all(isinstance(p, str) for p in o["parents"])):
            return (f"observation {oid!r} parents must be null or a "
                    "list of strings")
        if not num(o.get("observed_at")):
            return f"observation {oid!r} observed_at must be a number"
        if not isinstance(o.get("vector"), list) or not all(
                num(v) for v in o["vector"]):
            return (f"observation {oid!r} vector must be a list of "
                    "numbers")
        if not isinstance(o.get("cues"), list) or not all(
                isinstance(c, str) for c in o["cues"]):
            return (f"observation {oid!r} cues must be a list of "
                    "strings")
        if not isinstance(o.get("roots"), list) or not all(
                _pair_of_str(p) for p in o["roots"]):
            return (f"observation {oid!r} roots must be a list of "
                    "[bare, full] pairs of strings")
        if not isinstance(o.get("independent"), bool):
            return f"observation {oid!r} independent must be a bool"
        if "corrects" in o and not _known_claim_label(
                o.get("corrects"), state["associations"]):
            # FIX (Grok audit, Part 2 break 6): the citation
            # is a claim reference, not a free string --
            # canonical, and naming a claim in the record,
            # as live observe() requires when it writes one.
            return (f"observation {oid!r} corrects must be a "
                    "canonical claim key naming a known claim")
    for key, a in state["associations"].items():
        if not isinstance(a, dict):
            return f"association {key!r} must be an object"
        for field in ("status", "superseded_by", "disputed_from"):
            if not isinstance(a.get(field), str):
                return f"association {key!r} {field} must be a string"
        if not isinstance(a.get("observation_ids"), list) or not all(
                isinstance(i, str) for i in a["observation_ids"]):
            return (f"association {key!r} observation_ids must be a "
                    "list of strings")
        if not isinstance(a.get("supersedes"), list) or not all(
                isinstance(s, str) for s in a["supersedes"]):
            return (f"association {key!r} supersedes must be a list "
                    "of strings")
        if not isinstance(a.get("consumed_roots"), list) or not all(
                _pair_of_str(p) for p in a["consumed_roots"]):
            return (f"association {key!r} consumed_roots must be a "
                    "list of [bare, full] pairs of strings")
        for field in ("promotions", "demotions"):
            if not isinstance(a.get(field), int) or isinstance(
                    a.get(field), bool):
                return f"association {key!r} {field} must be an int"
        if not isinstance(a.get("margin_demoted"), bool):
            return f"association {key!r} margin_demoted must be a bool"
        if not isinstance(a.get("stage"), int) or isinstance(
                a.get("stage"), bool) or a.get("stage") not in (1, 2):
            return f"association {key!r} stage must be 1 or 2"
        if "retired_reason" in a and not isinstance(
                a.get("retired_reason"), str):
            return (f"association {key!r} retired_reason must be "
                    "a string")
        if "gate_flag" in a and not _is_packet_hash(
                a.get("gate_flag")):
            return (f"association {key!r} gate_flag must be "
                    "a packet hash: the flagged crossing's "
                    "own hash, or no flag")
        if "inherited_from" in a and (
                not isinstance(a.get("inherited_from"), list)
                or not all(isinstance(s, str)
                           for s in a["inherited_from"])):
            return (f"association {key!r} inherited_from must "
                    "be a list of claim-key strings")
        cons = a.get("contradictions")
        if not isinstance(cons, dict):
            return (f"association {key!r} contradictions must be an "
                    "object")
        for cid, v in cons.items():
            if not isinstance(v, dict) \
                    or not isinstance(v.get("reason"), str) \
                    or not isinstance(v.get("source_id"), str) \
                    or not _pair_of_str(v.get("source_keys")):
                return (f"association {key!r} contradiction {cid!r} "
                        "must carry a reason string, a source_id "
                        "string and a [bare, full] source_keys pair")
    cands = state.get("candidacies")
    if not isinstance(cands, dict):
        return "candidacies must be an object"
    for key, lst in cands.items():
        if not isinstance(lst, list):
            return f"candidacies of {key!r} must be a list"
        for c in lst:
            if not isinstance(c, dict) \
                    or not isinstance(c.get("number"), int) \
                    or isinstance(c.get("number"), bool) \
                    or not _pair_of_str(c.get("filer")) \
                    or not isinstance(c.get("packet"), dict) \
                    or not isinstance(
                        c["packet"].get("sources"), list) \
                    or not isinstance(
                        c["packet"].get("associations"), list) \
                    or not isinstance(c.get("contributors"), list) \
                    or not all(_pair_of_str(x)
                               for x in c["contributors"]) \
                    or not isinstance(c.get("duplicates"), list) \
                    or not all(isinstance(d, str)
                               for d in c["duplicates"]) \
                    or not (c.get("outcome") is None
                            or isinstance(c.get("outcome"), str)):
                return f"candidacy of {key!r} is malformed"
            packet = c["packet"]
            _base_keys = {"number", "filer", "packet",
                          "contributors", "duplicates",
                          "outcome"}
            if not _base_keys <= set(c) <= _base_keys | {
                    "moot", "notes", "refusal", "not_reopened",
                    "refiling", "materiality",
                    "withdrawals", "exits", "exited"} \
                    or set(packet) != {"sources",
                                       "associations",
                                       "mechanics",
                                       "source_flags"} \
                    or not packet["sources"] \
                    or not all(
                        isinstance(s, list) and len(s) == 2
                        and _pair_of_str(s[0])
                        and "dot" not in s[0]
                        and isinstance(s[1], str) and s[1].strip()
                        for s in packet["sources"]) \
                    or not all(isinstance(a, str)
                               for a in packet["associations"]):
                return f"candidacy of {key!r} is malformed"
            def _canon(label, kind):
                try:
                    return _label(label, kind) == label
                except ValueError:
                    return False
            if "moot" in c:
                mo = c["moot"]
                if c.get("outcome") != "mooted" \
                        or not isinstance(mo, dict) \
                        or set(mo) != {"settler", "relation",
                                       "actor", "executor",
                                       "citations", "one_claim",
                                       "reason_digest"} \
                        or not isinstance(mo["settler"], str) \
                        or mo["relation"] not in ("for",
                                                  "against") \
                        or not _pair_of_str(mo["actor"]) \
                        or not _pair_of_str(mo["executor"]) \
                        or not isinstance(mo["citations"], list) \
                        or not mo["citations"] \
                        or not all(isinstance(x, str)
                                   for x in mo["citations"]) \
                        or not isinstance(mo["one_claim"], bool) \
                        or not _is_packet_hash(
                            mo["reason_digest"]):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its moot record is")
                if "dot" in mo["actor"] or "dot" in mo[
                        "executor"] or mo[
                        "reason_digest"] == _EMPTY_REASON_DIGEST:
                    return (f"candidacy of {key!r} is "
                            f"malformed: its moot record is "
                            f"signed by the reserved name or "
                            f"carries an empty reason")
            elif c.get("outcome") == "mooted":
                return (f"candidacy of {key!r} is malformed: "
                        f"a mooted outcome without a moot record")

            # The packet's own (identity pair, quote)
            # entries, for the membership half of the
            # round-8 hardening in _mech_line_ok below:
            # the packet's sources stood their own
            # structural check above, so each entry is
            # a [pair, quote] list here.
            _packet_entries = {
                (tuple(s[0]), s[1]) for s in packet["sources"]}

            def _mech_line_ok(line):
                if not isinstance(line, dict):
                    return False
                keys = set(line)
                # Two shapes stand: the line as every
                # door wrote it before Amendment 8 fix
                # round 5, and the same line carrying
                # its anchor receipt (design section 2:
                # source identity and version, where
                # found, normalisation applied) -- the
                # source's version and where the quote
                # was found, riding only on a source
                # check's line, the only lines the live
                # door writes them on. A legacy line is
                # well-formed data; it simply counts for
                # nothing at the discharge judges, which
                # read the receipt for themselves
                # (_pass_line_counts), so an old
                # snapshot replays without crashing and
                # its discharges are re-judged.
                receipt = keys == {
                    "check", "result", "checker", "code",
                    "canon"}
                if keys == {
                        "check", "result", "checker", "code",
                        "canon", "source_version",
                        "location"}:
                    receipt = line["check"] in (
                        "containment", "fidelity") \
                        and _identity_has_substance(
                            line["source_version"]) \
                        and len(
                            line["source_version"]) <= 128 \
                        and _identity_has_substance(
                            line["location"]) \
                        and len(line["location"]) <= 512
                # Two further shapes stand since fix
                # round 7 completed the receipt: the
                # line carrying its source identity and
                # its quote (the packet's own pair and
                # the packet's own quote, copied onto
                # the line by the recording door), with
                # or without the version and location.
                # The identity rides only on a source
                # check's line, as the receipt does. A
                # line without the identity is
                # well-formed data; it simply counts
                # for nothing at the discharge judges
                # (_pass_line_counts), so an old
                # snapshot replays without crashing and
                # its discharges are re-judged.
                # Fix round 8 (Grok's break 2) hardens
                # the identity's shape and reach: the
                # pair must be a canonical key pair
                # (_key_pair_ok), not any two strings;
                # and a line that is not a pass must
                # name an (identity, quote) entry the
                # packet itself carries, so a forged
                # off-packet identity on a fail or a
                # could-not-run line -- the lines no
                # discharge judge ever re-reads -- is
                # refused here, at the fault layer. A
                # pass line's membership keeps its
                # round-7 proof at the judges
                # (_joint_pass_at), where a discharge
                # claimed on a forged identity already
                # fails the recompute (pin FG41).
                if keys in ({
                        "check", "result", "checker", "code",
                        "canon", "source_id", "quote"},
                        {"check", "result", "checker",
                         "code", "canon", "source_version",
                         "location", "source_id", "quote"}):
                    receipt = line["check"] in (
                        "containment", "fidelity") \
                        and _key_pair_ok(line["source_id"]) \
                        and "dot" not in line["source_id"] \
                        and isinstance(line["quote"], str) \
                        and bool(line["quote"].strip()) \
                        and len(line["quote"]) <= 10000 \
                        and (line["result"] == "pass"
                             or (tuple(line["source_id"]),
                                 line["quote"])
                             in _packet_entries)
                    if receipt and "source_version" in keys:
                        receipt = _identity_has_substance(
                            line["source_version"]) \
                            and len(
                                line["source_version"]) <= 128 \
                            and _identity_has_substance(
                                line["location"]) \
                            and len(line["location"]) <= 512
                return receipt \
                    and line["check"] in (
                        "containment", "fidelity", "duplicate",
                        "witness") \
                    and line["result"] in (
                        "pass", "fail", "could-not-run") \
                    and _pair_of_str(line["checker"]) \
                    and "dot" not in line["checker"] \
                    and _identity_has_substance(line["code"]) \
                    and len(line["code"]) <= 128 \
                    and _identity_has_substance(
                        line["canon"]) \
                    and len(line["canon"]) <= 128

            if not isinstance(packet["mechanics"], list) \
                    or not all(_mech_line_ok(x)
                               for x in packet["mechanics"]):
                return (f"candidacy of {key!r} is malformed: "
                        f"its mechanics lines are")
            # Source-gone flags (design section 6): an
            # attributed evidence record in its own
            # structure -- the packet's own source, the
            # flagging peer, a source-reading check, its
            # result, and the mechanics identity that ran
            # it. A flag on a source the packet does not
            # carry is an orphan and refuses with the
            # rest.
            def _flag_line_ok(line):
                return isinstance(line, dict) \
                    and set(line) == {
                        "source", "actor", "check", "result",
                        "code", "canon"} \
                    and _pair_of_str(line["source"]) \
                    and _pair_of_str(line["actor"]) \
                    and "dot" not in line["actor"] \
                    and line["check"] in (
                        "containment", "fidelity") \
                    and line["result"] in (
                        "could-not-run", "pass") \
                    and _identity_has_substance(
                        line["code"]) \
                    and len(line["code"]) <= 128 \
                    and _identity_has_substance(
                        line["canon"]) \
                    and len(line["canon"]) <= 128 \
                    and any(_pair_overlap(
                                line["source"], list(s[0]))
                            for s in packet["sources"])
            if not isinstance(packet["source_flags"], list) \
                    or not all(_flag_line_ok(x)
                               for x in
                               packet["source_flags"]):
                return (f"candidacy of {key!r} is malformed: "
                        f"its source-gone flags are")
            # Withdrawals (design section 6): the act's
            # record on the candidacy -- the root's pair,
            # the canonical reason text in hashed state,
            # and its digest, which must be the text's own
            # digest and never the empty reason's.
            if "withdrawals" in c:
                wds = c["withdrawals"]
                if not isinstance(wds, list) or not wds \
                        or not all(
                            isinstance(w, dict) and set(w)
                            == {"actor", "reason",
                                "reason_digest"}
                            and _pair_of_str(w["actor"])
                            and "dot" not in w["actor"]
                            and _reason_canonical(w["reason"])
                            and w["reason_digest"]
                            == hashlib.sha256(
                                _clean_reason(w["reason"])
                                .encode("utf-8")).hexdigest()
                            and w["reason_digest"]
                            != _EMPTY_REASON_DIGEST
                            for w in wds):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its withdrawal "
                            f"records are")
            # Duplicate exits (design section 2, slice F):
            # the withdrawing root's record on the candidacy
            # it exits from -- the duplicate named, the
            # root's pair, the canonical reason text and
            # its digest, bound exactly as a withdrawal's
            # are. The exited list names the duplicates
            # whose merged state has ended; a claim stands
            # in it only beside exit records of its own,
            # and never also among the duplicates.
            if "exits" in c:
                exs = c["exits"]
                if not isinstance(exs, list) or not exs \
                        or not all(
                            isinstance(x, dict) and set(x)
                            == {"duplicate", "actor",
                                "reason", "reason_digest"}
                            and isinstance(x["duplicate"], str)
                            and _pair_of_str(x["actor"])
                            and "dot" not in x["actor"]
                            and _reason_canonical(x["reason"])
                            and x["reason_digest"]
                            == hashlib.sha256(
                                _clean_reason(x["reason"])
                                .encode("utf-8")).hexdigest()
                            and x["reason_digest"]
                            != _EMPTY_REASON_DIGEST
                            for x in exs):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its duplicate-exit "
                            f"records are")
            if "exited" in c:
                exd = c["exited"]
                if not isinstance(exd, list) or not exd \
                        or not all(isinstance(d, str)
                                   for d in exd) \
                        or len(set(exd)) != len(exd) \
                        or any(d in c["duplicates"]
                               for d in exd) \
                        or not all(
                            any(x.get("duplicate") == d
                                for x in c.get("exits", []))
                            for d in exd):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its exited list is")
            if "notes" in c:
                notes = c["notes"]
                if not isinstance(notes, list) or not notes \
                        or not all(
                            isinstance(x, dict) and set(x) == {
                                "kind", "ground", "actor",
                                "grader", "reason_digest",
                                "packet_version"}
                            and x["kind"] == "refusal_attempt"
                            and x["ground"] == "merits"
                            and _pair_of_str(x["actor"])
                            and _pair_of_str(x["grader"])
                            and "dot" not in x["actor"]
                            and "dot" not in x["grader"]
                            and _is_packet_hash(
                                x["reason_digest"])
                            and x["reason_digest"]
                            != _EMPTY_REASON_DIGEST
                            and _is_packet_hash(
                                x["packet_version"])
                            for x in notes):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its notes are")
                # A refusal-attempt note is the record of
                # an act, not a free annotation: it stands
                # only behind the refuse verdict it names
                # -- this candidacy, this ground, this
                # grader, this reason (slice D fix round
                # 1, Grok's break 5) -- and only under
                # the conditions live refuse() writes
                # one: the ground is merits (an
                # inadmissibility attempt leaves no
                # note; its refusal carries the mechanics
                # in its own record), no materiality
                # stands open on the candidacy, the
                # packet version the note names is
                # one the packet has carried (the
                # carried set computed below), and
                # the actor is a hand
                # that could have executed -- the
                # executor authority of refuse(),
                # mirrored over the standing the
                # snapshot carries (slice D fix round
                # 2, Grok's break 1). The empty shelf
                # itself is temporal and no final state
                # proves it: replay proves a moment
                # inside the verdict's governance when
                # no packet association stood working,
                # or refuses the note there. The
                # cited-root bar binds nothing here:
                # where the shelf stood empty there
                # were no citations to be a root of.
                verdicts_here = state.get(
                    "verdicts", {}).get(key, [])
                packet_fulls = {s[0][1]
                                for s in packet["sources"]}
                packet_assocs = set(packet["associations"])

                def _note_stale(r):
                    if r["value"] == "hold":
                        return r["packet_version"] != \
                            _packet_version(packet)
                    if r["value"] in ("promote", "refuse"):
                        for kind_r, key_r in \
                                r["relied_upon"]:
                            if kind_r == "src" and \
                                    key_r not in \
                                    packet_fulls:
                                return True
                            if kind_r == "assoc" and (
                                    key_r not in
                                    packet_assocs
                                    or state[
                                        "associations"
                                    ].get(key_r, {}).get(
                                        "status")
                                    != "working"):
                                return True
                    return False

                standing_here = []
                refuse_all_here = []
                for r in verdicts_here:
                    if not isinstance(r, dict) \
                            or r.get("candidacy") \
                            != c["number"] \
                            or r.get("value") not in (
                                "promote", "refuse",
                                "hold", "reopened") \
                            or not _pair_of_str(
                                r.get("grader")) \
                            or not _is_packet_hash(
                                r.get("packet_version")) \
                            or not isinstance(
                                r.get("relied_upon"),
                                list):
                        continue
                    try:
                        if _note_stale(r):
                            continue
                    except (TypeError, KeyError,
                            IndexError):
                        continue
                    if r["value"] == "refuse":
                        refuse_all_here.append(r)
                    standing_here = [
                        s for s in standing_here
                        if not _pair_overlap(
                            s["grader"], r["grader"])]
                    standing_here.append(r)
                # The creation observation is the one the
                # claim's FIRST observe event names: live
                # _creation_roots scans the event log in
                # arrival order, and so does this layer.
                # The snapshot stores observations sorted
                # by obs_id, so a scan of the stored
                # mapping reads key order, not arrival
                # order, and misreads the birth roots
                # whenever a later observation carries a
                # lexically smaller id ("o10" < "o3")
                # (fuzzer round, Grok's find).
                def _creation_obs(claim):
                    for e in state["events"]:
                        if isinstance(e, (list, tuple)) \
                                and len(e) >= 3 \
                                and e[0] == "observe" \
                                and e[2] == claim \
                                and isinstance(e[1], str):
                            return state[
                                "observations"].get(e[1])
                    return None

                creation = _creation_obs(key)
                creation_roots = [list(p) for p in
                                  creation["roots"]] \
                    if creation else []

                def _first_roots(claim):
                    o = _creation_obs(claim)
                    return [list(p) for p in o["roots"]] \
                        if o else []

                # The packet versions this candidacy's
                # packet has carried, as the record can
                # prove them (fuzzer round, Grok's find).
                # refuse() writes a note against the
                # packet of the attempt's moment, and an
                # honest attempt sandwiched between two
                # packet changes -- a mechanics line, a
                # merge present, a flag -- carries an
                # intermediate version that is neither
                # the candidacy's current version nor
                # any verdict's: fix round 2's acceptance
                # {the candidacy's version, the bound
                # verdict's} bricked those honest notes,
                # and is superseded here. The carried
                # set is: the packet as it stands; every
                # verdict record's version on this
                # candidacy, each signed against the
                # packet of its moment; the refusal
                # record's version, executed against
                # its moment's packet; and the monotone
                # closure -- the packet's fields only
                # ever grow (sources, mechanics and
                # flags by append, associations by
                # append into a sorted list), so every
                # packet derivable from the final packet
                # by prefixing the sources, mechanics
                # and flags and subsetting the
                # associations is a packet this packet
                # may have carried. The record does not
                # order appends across fields, so the
                # closure is the widest set it can
                # prove; a version outside it names
                # material this packet never carried,
                # and still refuses. The enumeration is
                # bounded; a packet whose version
                # lattice passes the bound is checked
                # against the pinned versions only, and
                # fails closed, as this layer does
                # everywhere.
                carried_pvs = {_packet_version(packet)}
                for r in verdicts_here:
                    if isinstance(r, dict) \
                            and r.get("candidacy") \
                            == c["number"] \
                            and _is_packet_hash(
                                r.get("packet_version")):
                        carried_pvs.add(r["packet_version"])
                rec_r = c.get("refusal")
                if isinstance(rec_r, dict) \
                        and _is_packet_hash(
                            rec_r.get("packet_version")):
                    carried_pvs.add(rec_r["packet_version"])
                pv_coords = {}
                if notes:
                    import itertools as _it
                    srcs = packet["sources"]
                    assocs = packet["associations"]
                    mechs = packet["mechanics"]
                    flags = packet["source_flags"]
                    space = len(srcs) \
                        * (len(mechs) + 1) \
                        * (len(flags) + 1) \
                        * (2 ** len(assocs))
                    if space <= (1 << 20):
                        # The source prefixes start at
                        # one: present() forbids empty
                        # sources, so no packet this
                        # candidacy carried ever had
                        # none, and the empty packet's
                        # version names nothing it
                        # carried (slice E fix round 1,
                        # Grok's medium).
                        for i in range(1, len(srcs) + 1):
                            for j in range(len(mechs) + 1):
                                for k in range(
                                        len(flags) + 1):
                                    for t in range(
                                            len(assocs)
                                            + 1):
                                        for sub in _it \
                                                .combinations(
                                                    assocs,
                                                    t):
                                            cand_pkt = \
                                                dict(packet)
                                            cand_pkt[
                                                "sources"] \
                                                = srcs[:i]
                                            cand_pkt[
                                                "associations"] \
                                                = list(sub)
                                            cand_pkt[
                                                "mechanics"] \
                                                = mechs[:j]
                                            cand_pkt[
                                                "source_flags"] \
                                                = flags[:k]
                                            _cand_pv = \
                                                _packet_version(
                                                    cand_pkt)
                                            carried_pvs.add(
                                                _cand_pv)
                                            pv_coords.setdefault(
                                                _cand_pv, []).append(
                                                (i, j, k, sub))

                def _pv_at_or_after(later, earlier):
                    """Packet-state ordering, as the record
                    can prove it (slice E fix round 2,
                    Grok's find): a version stands at or
                    after another when it is that version,
                    or when both sit in the growth closure
                    and the later's source, mechanics and
                    flag prefixes and its association
                    subset run at least as far as the
                    earlier's. A version the closure
                    cannot place -- past the lattice
                    bound, or signed over material since
                    superseded out of the packet --
                    proves no ordering, and the check
                    fails closed, as this layer does
                    everywhere."""
                    if not _is_packet_hash(later) \
                            or not _is_packet_hash(earlier):
                        return False
                    if later == earlier:
                        return True
                    lat = pv_coords.get(later)
                    ear = pv_coords.get(earlier)
                    if not lat or not ear:
                        return False
                    for li, lj, lk, lsub in lat:
                        for ei, ej, ek, esub in ear:
                            if li >= ei and lj >= ej \
                                    and lk >= ek \
                                    and set(esub) <= set(lsub):
                                return True
                    return False

                for x in notes:
                    bound = None
                    for r in verdicts_here:
                        if isinstance(r, dict) \
                                and r.get("candidacy") \
                                == c["number"] \
                                and r.get("value") \
                                == "refuse" \
                                and r.get("ground") \
                                == x["ground"] \
                                and r.get("grader") \
                                == x["grader"] \
                                and r.get(
                                    "reason_digest") \
                                == x["reason_digest"]:
                            bound = r
                            break
                    if bound is None:
                        return (
                            f"candidacy of {key!r} is "
                            f"malformed: a refusal-attempt "
                            f"note no refuse verdict "
                            f"stands behind")
                    if c.get("materiality") == "pending":
                        return (
                            f"candidacy of {key!r} is "
                            f"malformed: a refusal-attempt "
                            f"note on a candidacy whose "
                            f"materiality stands open")
                    if x["packet_version"] not in \
                            carried_pvs:
                        return (
                            f"candidacy of {key!r} is "
                            f"malformed: a refusal-attempt "
                            f"note whose packet version "
                            f"the packet never carried")
                    actor = x["actor"]
                    proms = [r for r in standing_here
                             if r["value"] == "promote"]
                    refs = [r for r in standing_here
                            if r["value"] == "refuse"]
                    def _note_actor_fault():
                        """The note actor's authority, judged
                        against the standing the snapshot ends in
                        (live refuse()'s executor checks, mirrored):
                        the fault string, or None."""
                        if proms and refs:
                            if any(_pair_overlap(
                                    actor, r["grader"])
                                    for r in proms + refs):
                                return (
                                    f"candidacy of {key!r} "
                                    f"is malformed: a "
                                    f"refusal-attempt note "
                                    f"whose actor signed one "
                                    f"of the conflicting "
                                    f"verdicts")
                            closed = [c["filer"]] + [
                                list(p) for p in
                                c["contributors"]] \
                                + creation_roots
                            for dup in c["duplicates"]:
                                closed += _first_roots(dup)
                            if actor[1] != KEEPER and any(
                                    _pair_overlap(actor, p)
                                    for p in closed):
                                return (
                                    f"candidacy of {key!r} "
                                    f"is malformed: a "
                                    f"refusal-attempt note "
                                    f"whose actor the "
                                    f"conflict line closes "
                                    f"out")
                        else:
                            if any(_pair_overlap(
                                    actor, r["grader"])
                                    for r in refuse_all_here):
                                return (
                                    f"candidacy of {key!r} "
                                    f"is malformed: a "
                                    f"refusal-attempt note "
                                    f"whose actor signed the "
                                    f"verdict it would "
                                    f"execute")
                            if actor[1] != KEEPER:
                                if not any(
                                        actor[0] == p[0]
                                        or actor[1] == p[1]
                                        for p in
                                        creation_roots):
                                    return (
                                        f"candidacy of "
                                        f"{key!r} is "
                                        f"malformed: a "
                                        f"refusal-attempt "
                                        f"note whose actor "
                                        f"holds no standing")
                                if _pair_overlap(
                                        actor, c["filer"]):
                                    return (
                                        f"candidacy of "
                                        f"{key!r} is "
                                        f"malformed: a "
                                        f"refusal-attempt "
                                        f"note whose actor "
                                        f"is the filer")
                            elif _pair_overlap(
                                    actor, c["filer"]):
                                if creation_roots:
                                    keeper_only = all(
                                        tuple(p)
                                        == KEEPER_KEYS
                                        for p in
                                        creation_roots)
                                elif creation is not None:
                                    keeper_only = tuple(
                                        creation[
                                            "source_keys"]
                                    ) == KEEPER_KEYS
                                else:
                                    keeper_only = False
                                if not keeper_only:
                                    return (
                                        f"candidacy of "
                                        f"{key!r} is "
                                        f"malformed: a "
                                        f"refusal-attempt "
                                        f"note by the filer "
                                        f"without the "
                                        f"keeper-born "
                                        f"exception")
                        return None

                    def _note_decider_under_conflict():
                        """The same authority, judged against a
                        conflict that stood under the note's bound
                        verdict (slice E fix round 1, Grok's seed
                        45): a decider's note is written under the
                        conflict of its moment, and a conflict can
                        end -- a grader replacing their own verdict
                        -- without the note's authority ending with
                        it. The candidacy's records include the
                        superseded ones; a record stands from its
                        signing until its own grader replaces it.
                        Where a promote and the bound refuse stood
                        together, the decider of that moment was a
                        hand that signed no promote or refuse then
                        standing, and that the conflict line did
                        not close out -- live _is_decider, read
                        against that moment. The note's own packet
                        version must also stand at or after the
                        packet state that promote signed over
                        (slice E fix round 2, Grok's find): a note
                        naming an earlier packet state was not
                        written under that conflict, however the
                        record's timeline reads."""
                        recs = []
                        for i, r in enumerate(verdicts_here):
                            if isinstance(r, dict) \
                                    and r.get("candidacy") \
                                    == c["number"] \
                                    and r.get("value") in (
                                        "promote", "refuse", "hold") \
                                    and _pair_of_str(
                                        r.get("grader")):
                                recs.append((i, r))
                        bound_at = None
                        for i, r in recs:
                            if r is bound:
                                bound_at = i
                                break
                        if bound_at is None:
                            return False

                        def _replaced_at(i, r):
                            for j, s in recs:
                                if j > i and _pair_overlap(
                                        s["grader"], r["grader"]):
                                    return j
                            return None

                        closed = [c["filer"]] + [
                            list(p) for p in
                            c["contributors"]] + creation_roots
                        for dup in c["duplicates"]:
                            closed += _first_roots(dup)
                        bound_end = _replaced_at(bound_at, bound)
                        for i, p in recs:
                            if p["value"] != "promote":
                                continue
                            p_end = _replaced_at(i, p)
                            start = max(i, bound_at)
                            if bound_end is not None and \
                                    bound_end <= start:
                                continue
                            if p_end is not None and \
                                    p_end <= start:
                                continue
                            standing_then = [
                                s for j, s in recs
                                if j <= start and s["value"] in (
                                    "promote", "refuse")
                                and (_replaced_at(j, s) is None
                                     or _replaced_at(j, s) > start)]
                            if any(_pair_overlap(
                                    actor, s["grader"])
                                    for s in standing_then):
                                continue
                            if not _pv_at_or_after(
                                    x["packet_version"],
                                    p.get("packet_version")):
                                continue
                            if actor[1] == KEEPER:
                                return True
                            if any(_pair_overlap(actor, p)
                                   for p in closed):
                                continue
                            return True
                        return False

                    fault = _note_actor_fault()
                    if fault is not None and \
                            _note_decider_under_conflict():
                        fault = None
                    if fault is not None:
                        return fault
            if "refusal" in c:
                rec = c["refusal"]
                if c.get("outcome") != "refused" \
                        or not isinstance(rec, dict) \
                        or set(rec) != {
                            "ground", "grader", "executor",
                            "citations", "one_claim",
                            "mechanics", "reason_digest",
                            "packet_version"} \
                        or rec["ground"] not in (
                            "merits", "inadmissibility") \
                        or not _pair_of_str(rec["grader"]) \
                        or not _pair_of_str(rec["executor"]) \
                        or "dot" in rec["grader"] \
                        or "dot" in rec["executor"] \
                        or not _is_packet_hash(
                            rec["reason_digest"]) \
                        or rec["reason_digest"] \
                        == _EMPTY_REASON_DIGEST \
                        or not _is_packet_hash(
                            rec["packet_version"]) \
                        or not isinstance(rec["citations"],
                                          list) \
                        or not isinstance(rec["one_claim"],
                                          bool) \
                        or not isinstance(rec["mechanics"],
                                          list):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its refusal record is")
                if rec["ground"] == "merits":
                    if not 1 <= len(rec["citations"]) <= 2 \
                            or rec["one_claim"] != (
                                len(rec["citations"]) == 1) \
                            or rec["mechanics"] != [] \
                            or not all(
                                isinstance(x, dict)
                                and set(x) == {
                                    "claim", "drawer",
                                    "promotions"}
                                and isinstance(x["claim"], str)
                                and _canon(x["claim"],
                                           "claim_key")
                                and x["drawer"] == "working"
                                and isinstance(
                                    x["promotions"], int)
                                and not isinstance(
                                    x["promotions"], bool)
                                and x["promotions"] >= 1
                                for x in rec["citations"]):
                        return (f"candidacy of {key!r} is "
                                f"malformed: its refusal "
                                f"citations are")
                elif rec["citations"] != [] \
                        or rec["one_claim"] \
                        or not rec["mechanics"] \
                        or not all(
                            _mech_line_ok(x)
                            and x["result"] == "fail"
                            and x["check"] in (
                                "containment", "fidelity")
                            for x in rec["mechanics"]):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its refusal "
                            f"mechanics are")
            elif c.get("outcome") == "refused":
                return (f"candidacy of {key!r} is malformed: "
                        f"a refused outcome without a refusal "
                        f"record")
            if "not_reopened" in c:
                rec = c["not_reopened"]
                if c.get("outcome") != "not_reopened" \
                        or not isinstance(rec, dict) \
                        or set(rec) != {"actor",
                                        "reason_digest"} \
                        or not _pair_of_str(rec["actor"]) \
                        or "dot" in rec["actor"] \
                        or not _is_packet_hash(
                            rec["reason_digest"]) \
                        or rec["reason_digest"] \
                        == _EMPTY_REASON_DIGEST:
                    return (f"candidacy of {key!r} is "
                            f"malformed: its not-reopened "
                            f"record is")
            elif c.get("outcome") == "not_reopened":
                return (f"candidacy of {key!r} is malformed: "
                        f"a not-reopened outcome without its "
                        f"record")
            if "refiling" in c:
                rec = c["refiling"]
                if not isinstance(rec, dict) or set(rec) != {
                        "prior_claim", "prior_candidacy",
                        "addressee", "prior_refusal_hash",
                        "line", "line_digest", "newness",
                        "fall_events", "successors"} \
                        or not isinstance(
                            rec["prior_claim"], str) \
                        or not _canon(rec["prior_claim"],
                                      "claim_key") \
                        or not isinstance(
                            rec["prior_candidacy"], int) \
                        or isinstance(
                            rec["prior_candidacy"], bool) \
                        or rec["prior_candidacy"] < 1 \
                        or rec["addressee"] not in (
                            "refusal", "mooting",
                            "withdrawal") \
                        or (rec["addressee"] == "refusal") \
                        != (rec["prior_refusal_hash"]
                            is not None) \
                        or (rec["prior_refusal_hash"]
                            is not None
                            and not _is_packet_hash(
                                rec["prior_refusal_hash"])) \
                        or not isinstance(rec["line"], str) \
                        or not rec["line"].strip() \
                        or len(rec["line"]) > 10000 \
                        or rec["line_digest"] != hashlib.sha256(
                            _clean_reason(rec["line"]).encode(
                                "utf-8")).hexdigest() \
                        or not isinstance(rec["newness"], list) \
                        or not rec["newness"] \
                        or any(not isinstance(x, str)
                               for x in rec["newness"]) \
                        or rec["newness"] != sorted(set(
                            rec["newness"])) \
                        or not set(rec["newness"]) <= {
                            "source", "quote", "witness",
                            "standing"} \
                        or not isinstance(rec["fall_events"],
                                          list) \
                        or any(not isinstance(i, int)
                               or isinstance(i, bool)
                               for i in rec["fall_events"]) \
                        or rec["fall_events"] != sorted(set(
                            rec["fall_events"])) \
                        or not all(
                            isinstance(i, int)
                            and not isinstance(i, bool)
                            and i >= 0
                            for i in rec["fall_events"]) \
                        or not isinstance(rec["successors"],
                                          list) \
                        or any(not isinstance(s, str)
                               for s in rec["successors"]) \
                        or rec["successors"] != sorted(set(
                            rec["successors"])) \
                        or not all(
                            isinstance(s, str)
                            and _canon(s, "claim_key")
                            for s in rec["successors"]):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its re-filing record "
                            f"is")
            if "materiality" in c:
                if "refiling" not in c \
                        or c["materiality"] not in (
                            "pending", "reopened", "exempt",
                            "closed", "discharged") \
                        or (c["materiality"] == "pending"
                            and c.get("outcome") is not None) \
                        or (c["materiality"] == "closed") != (
                            c.get("outcome")
                            == "not_reopened"):
                    return (f"candidacy of {key!r} is "
                            f"malformed: its materiality "
                            f"state is")
            srcs = packet["sources"]
            assocs_p = packet["associations"]
            if any(not _pair_producible(s[0])
                   or len(s[1]) > 10000 for s in srcs) \
                    or len({(tuple(s[0]), s[1])
                            for s in srcs}) != len(srcs) \
                    or not isinstance(assocs_p, list) \
                    or any(not isinstance(a, str)
                           for a in assocs_p) \
                    or assocs_p != sorted(set(assocs_p)) \
                    or any(not _canon(a, "claim_key")
                           for a in assocs_p):
                return (f"candidacy of {key!r} is malformed: "
                        f"its packet is not one present() "
                        f"could have written")
    pres = state.get("presentations")
    if not isinstance(pres, dict) or not all(
            isinstance(k, str) and isinstance(v, int)
            and not isinstance(v, bool) for k, v in pres.items()):
        return "presentations must be an object of counts"
    vrds = state.get("verdicts")
    if not isinstance(vrds, dict) or not all(
            isinstance(k, str) and isinstance(v, list)
            for k, v in vrds.items()):
        return "verdicts must map claim keys to lists"
    for key, lst in vrds.items():
        for r in lst:
            if not isinstance(r, dict) or set(r) != {
                    "candidacy", "value", "ground", "grader",
                    "reason_digest", "packet_version",
                    "relied_upon"} \
                    or not isinstance(r["candidacy"], int) \
                    or isinstance(r["candidacy"], bool) \
                    or r["candidacy"] < 1 \
                    or r["value"] not in ("promote", "refuse",
                                          "hold", "reopened") \
                    or not (r["ground"] is None
                            or r["ground"] in
                            ("merits", "inadmissibility")) \
                    or (r["value"] == "refuse") \
                    != (r["ground"] is not None) \
                    or not _pair_of_str(r["grader"]) \
                    or not _is_packet_hash(r["reason_digest"]) \
                    or not _is_packet_hash(r["packet_version"]) \
                    or not isinstance(r["relied_upon"], list) \
                    or not all(
                        isinstance(x, list) and len(x) == 2
                        and x[0] in ("src", "assoc")
                        and isinstance(x[1], str)
                        for x in r["relied_upon"]):
                return f"verdict on {key!r} is malformed"
            if r["value"] == "reopened":
                # The re-filing value stands only on a
                # candidacy that carries a re-filing record
                # (slice D): the materiality verdict answers
                # a re-filing, and no other candidacy can
                # carry one.
                named = [c for c in cands.get(key, [])
                         if c["number"] == r["candidacy"]]
                if not named or "refiling" not in named[0]:
                    return (f"verdict on {key!r} is "
                            f"malformed: the re-filing value "
                            f"on a candidacy that carries no "
                            f"re-filing")
            if "dot" in r["grader"]:
                return (f"verdict on {key!r} is malformed: "
                        f"signed by the reserved name")
            if r["reason_digest"] == _EMPTY_REASON_DIGEST:
                return (f"verdict on {key!r} is malformed: "
                        f"the digest of an empty reason")
            for x in r["relied_upon"]:
                try:
                    canon = _label(
                        x[1], "source_id" if x[0] == "src"
                        else "claim_key")
                except ValueError:
                    canon = None
                if canon != x[1]:
                    return (f"verdict on {key!r} is "
                            f"malformed: a relied_upon ref "
                            f"is not in canonical form")
    if not isinstance(state.get("rests"), list) or not all(
            isinstance(r, list) and len(r) == 2
            and isinstance(r[0], str) and isinstance(r[1], str)
            for r in state.get("rests", [])):
        return "rests must be [dependent, base] string pairs"
    if not isinstance(state["edges"], list) or not all(
            isinstance(e, list) and len(e) == 3
            and isinstance(e[0], str) and isinstance(e[1], str)
            and num(e[2]) for e in state["edges"]):
        return "edges must be [claim, claim, weight] triples"
    if not isinstance(state["edge_sources"], list) or not all(
            isinstance(e, list) and len(e) == 3
            and isinstance(e[0], str) and isinstance(e[1], str)
            and isinstance(e[2], list) and all(
                isinstance(x, list) and len(x) == 3
                and isinstance(x[0], str) and isinstance(x[1], str)
                and isinstance(x[2], int) and not isinstance(x[2], bool)
                for x in e[2])
            for e in state["edge_sources"]):
        return ("edge_sources must be [claim, claim, "
                "[[bare, full, sign], ...]] entries")
    return None


def _term_counts(own, spent):
    """(root groups, spent groups) of a claim, grouped over its own
    root pairs and every spent pair it holds, inherited included."""
    name_of, _ = _group_pairs(set(own) | set(spent))
    return len({name_of[p] for p in own}), len({name_of[p] for p in spent})


def _pushed_before(pushed, keys, sign):
    """Has this source, under any recorded spelling, already pushed
    this way? pushed holds (bare, full, sign)."""
    return any(s == sign and {bare, full} & set(keys)
               for bare, full, s in pushed)


def _merged_names(befores, after):
    """Groups of `after` holding two or more groups of any one of the
    partitions in `befores` ({pair: group name}), sorted by name."""
    return sorted(
        name for name, members in _group_pairs(after)[1].items()
        if any(len({b[p] for p in members if p in b}) > 1
               for b in befores))


def _inherited_spent(own, spent):
    """The pairs a successor inherits as spent: every spelling in a
    group any part of which was spent. Spent is a property of the
    group, so a bridge the old claim knew cannot be shed by moving."""
    groups = _group_pairs(set(own) | set(spent))[1]
    return {p for members in groups.values()
            if members & set(spent) for p in members}


# -- joint 2: retirement (Dec 24, 2026) --------------------------------
# The helpers below are pure functions over plain data so the live
# methods and the snapshot replay run the SAME authority, delay and
# dependent computations; two implementations of one fence is how a
# gate drifts from the semantics it guards.

def _clean_reason(reason, name="reason"):
    """A retirement/resolution reason: text, control and format
    characters stripped (they carry no meaning and would let a
    reason hide a second spelling of itself), non-empty once
    stripped, at most 10000 chars. The cleaned text is what is
    stored, so the record holds exactly what was validated."""
    if not isinstance(reason, str):
        raise ValueError(f"{name} must be a non-empty string "
                         "<= 10000 chars")
    cleaned = "".join(
        ch for ch in reason
        if unicodedata.category(ch) not in ("Cc", "Cf"))
    if not cleaned.strip() or len(cleaned) > 10000:
        raise ValueError(f"{name} must be a non-empty string "
                         "<= 10000 chars")
    return cleaned


def _reason_canonical(reason):
    """True iff a stored reason is exactly what _clean_reason
    would have kept: a snapshot carrying anything else was not
    written by retire()."""
    return isinstance(reason, str) and bool(reason.strip()) \
        and len(reason) <= 10000 and reason == "".join(
            ch for ch in reason
            if unicodedata.category(ch) not in ("Cc", "Cf"))


def _pair_overlap(p1, p2):
    """Key equivalence for persons (design section 2): two
    (bare, full) pairs name the same identity when they share
    a key -- the same overlap the fold gives sources."""
    return bool(set(p1) & set(p2))


def _checker_independent(checker, root_pairs, filer_pairs):
    """Amendment 8, condition 2 (Claude's reading on fix
    round 2, built in fix round 2b): a mechanics checker
    is independent of a claim when its (bare, full) pair
    overlaps neither a root pair of the claim nor the
    filer pair of any of its candidacies. A malformed
    checker pair is no one's independence: it fails
    closed. Shared by the live judges and replay's, so
    the condition is one computation, not two."""
    if not _pair_of_str(checker):
        return False
    return not any(_pair_overlap(checker, rp)
                   for rp in root_pairs) \
        and not any(_pair_overlap(checker, f)
                    for f in filer_pairs)


def _pass_line_counts(line):
    """Whether a mechanics line is a pass that can end
    anything (Amendment 8, fix round 5; the receipt
    completed in fix round 7): its result is pass AND
    it carries its anchor receipt whole -- the source
    it checked (its identity, as the packet carries
    it), the quote it checked, the source's version
    and where the quote was found (design section 2:
    the receipt is source identity and version, where
    found, and the normalisation applied; the line's
    canon field is the normalisation). A pass line
    without the whole receipt -- every line written
    before fix round 5 (no version or location) and
    every line written before fix round 7 (no
    identity or quote), and any forged line that
    omits the fields -- ends nothing: the discharge
    judges fail closed on it, live and replay alike,
    and replay re-judges an old snapshot's discharges
    rather than honouring or crashing on them. Vesper
    named the receipt gap in her design read of the
    discharge (her item 3); Claude ruled it an unmet
    condition on the probe return, and her round-7
    whole rule -- the same quote, in the same version
    of the same source, at the same place, and that
    quote and source on the packet -- completed it."""
    return isinstance(line, dict) \
        and line.get("result") == "pass" \
        and _pair_of_str(line.get("source_id")) \
        and isinstance(line.get("quote"), str) \
        and bool(line.get("quote", "").strip()) \
        and _identity_has_substance(
            line.get("source_version")) \
        and _identity_has_substance(line.get("location"))


def _pass_anchor(line):
    """The anchor a pass line stands on (Amendment 8,
    fix round 6; completed in fix round 7): its anchor
    receipt as one tuple -- the source it checked
    (the identity pair the packet carries), the quote
    it checked, the source's version and where the
    quote was found. The receipt is a single finding
    (design section 2: source identity and version,
    where found, the normalisation applied; the
    line's canon is the normalisation), so two pass
    lines attest the same finding only under the same
    anchor: the same quote, in the same version of
    the same source, found at the same place in it.
    A containment pass on one source and a fidelity
    pass on another -- or on another quote of the
    same source -- are two findings about two texts,
    however honestly each was recorded, and however
    identical the version label and the location
    they were recorded under."""
    pair = line.get("source_id") or (None, None)
    return (pair[0], pair[1], line.get("quote"),
            line.get("source_version"),
            line.get("location"))


def _joint_pass_at(latest, root_pairs, filers, sources):
    """Whether the governing lines in `latest` (check
    -> line, assembled from ONE packet) form ONE
    joint pass -- the shared core every discharge
    judge reads (Amendment 8; the same-source anchor
    of fix round 6, Grok's HOLD on 777dc53; the
    receipt completed in fix round 7, Claude's whole
    rule). Four conditions, all of them, on the two
    source checks' governing lines:

    - each counts as a pass (_pass_line_counts:
      result pass, the whole anchor receipt on the
      line -- identity, quote, version, location);
    - each was recorded by a hand independent of
      the claim (condition 2: neither a root of the
      claim nor a filer of its candidacies);
    - each line's identity and quote name a source
      the packet itself carries (`sources`, the
      packet's own entries): a line attesting a
      source or a quote that is not on the packet
      attests nothing here;
    - both stand on the SAME anchor (_pass_anchor):
      the same source, the same quote, the same
      source_version and the same location.

    The packet_version half of Grok's named fix
    lives in how `latest` is assembled, and each
    judge assembles it from one packet state: the
    live judges read the packet as it stands (one
    version, latest line per check), and replay's
    section-5 judge reads one prefix of the
    packet's lines at a time (the state as it stood
    when the pass first completed). No finer
    version key exists to match on: a mechanics
    line's own recording is packet material and
    advances the packet's hash, so two lines of one
    packet never share a recording-time version --
    honest pairs included, recorded one after the
    other on the same filing. Within the one judged
    state, the anchor is the match: round 5 made
    the pass packet-local, round 6 made it stand on
    one receipt, and round 7 completes the receipt
    -- the identity and the quote are on the line
    and checked against the packet -- so a packet
    can no longer assemble a valid-sounding joint
    pass from two different sources' evidence, nor
    from two quotes of one source, however the
    version and location labels agree -- the
    intra-candidacy split Grok's repros discharged
    on 777dc53, and the same-label split Claude's
    round-7 question named on 7d8cf3c, live and in
    replay."""
    entries = {(tuple(e[0]), e[1]) for e in sources}
    lines = []
    for k in ("containment", "fidelity"):
        line = latest.get(k)
        if line is None \
                or not _pass_line_counts(line) \
                or not _checker_independent(
                    line.get("checker"), root_pairs,
                    filers) \
                or (tuple(line.get("source_id") or ()),
                    line.get("quote")) not in entries:
            return False
        lines.append(line)
    return _pass_anchor(lines[0]) == _pass_anchor(lines[1])


def _pair_producible(pair):
    """Whether some spelling folds to this (bare, full)
    pair. The two keys are one fold apart: each must be a
    fixed point of its own fold, and the bare key must be
    the full key with only iota letters deleted -- the
    fold's two readings of the iota subscript (dropped
    for the bare key, rewritten to a standing iota for
    the full) are the only daylight between them. A
    stored pair no spelling produces is a forgery, not
    an identity (slice D fix round 2)."""
    if not _pair_of_str(pair):
        return False
    bare, full = pair
    if _label(full, "source_id") != full \
            or _bare_key(bare) != bare:
        return False
    if bare.replace("ι", "") != full.replace("ι", ""):
        return False
    it = iter(full)
    return all(ch in it for ch in bare)


def _identity_has_substance(value):
    """A mechanics line's code / canon identity carries
    substance (slice D fix round 1, Grok's break 7): a
    string of nothing but control and format characters
    -- a NUL, a zero-width space -- passes a bare
    .strip() test and names nothing. What remains once
    the Cc/Cf characters are removed must be non-empty
    once stripped."""
    return isinstance(value, str) and bool(
        "".join(ch for ch in value
                if unicodedata.category(ch)
                not in ("Cc", "Cf")).strip())


def _packet_version(packet):
    """A packet's version: the sha256 of its canonical
    state form. Verdicts bind to it (design section 2)."""
    blob = json.dumps(packet, sort_keys=True,
                      allow_nan=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _record_hash(record):
    """The canonical hash of any record the snapshot
    carries -- a mechanics line, a refusal record: the
    sha256 of its canonical JSON form, the construction
    _packet_version applies to a packet, named for the
    receipt that binds records by it (receipted-event
    slice, Dec 28, 2026). A mechanics line has no stable
    identity a later append cannot re-point, so the
    receipt references its lines by this hash: reference
    by hash cannot drift."""
    blob = json.dumps(record, sort_keys=True,
                      allow_nan=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _signing_flag_count(packet, target_pv):
    """How many of the packet's source_flags stood when
    the packet hashed to target_pv -- the flag state a
    verdict signed against that version saw. The
    packet's fields only ever grow (sources, mechanics
    and flags by append, associations by append into a
    sorted list), so the packet of the signing moment is
    derivable from the packet as it stands, by prefixing
    and subsetting -- the carried-set doctrine of the
    fault layer's note check -- and its version names
    it exactly. Returns None where no derivable packet
    matches: the version names material this packet
    never carried, or the version lattice passes the
    enumeration bound; the caller fails closed."""
    flags = packet.get("source_flags") or []
    if _packet_version(packet) == target_pv:
        return len(flags)
    import itertools as _it
    srcs = packet["sources"]
    assocs = packet["associations"]
    mechs = packet["mechanics"]
    space = (len(srcs) + 1) * (len(mechs) + 1) \
        * (len(flags) + 1) * (2 ** len(assocs))
    if space > (1 << 20):
        return None
    for i in range(len(srcs) + 1):
        for j in range(len(mechs) + 1):
            for k in range(len(flags) + 1):
                for t in range(len(assocs) + 1):
                    for sub in _it.combinations(assocs, t):
                        cand_pkt = dict(packet)
                        cand_pkt["sources"] = srcs[:i]
                        cand_pkt["associations"] = list(sub)
                        cand_pkt["mechanics"] = mechs[:j]
                        cand_pkt["source_flags"] = flags[:k]
                        if _packet_version(cand_pkt) \
                                == target_pv:
                            return k
    return None


def _packet_version_with_mechanics(packet, mech_count,
                                   target_pv):
    """Whether some packet this packet has carried --
    its sources and source_flags grown by append only,
    its associations a subset of the final list, and
    its mechanics EXACTLY the first mech_count lines --
    hashes to target_pv (receipted-event slice,
    Dec 28, 2026). The carried-set doctrine of
    _signing_flag_count with the mechanics dimension
    held fixed: a discharge receipt names the packet
    version of the moment its completing line landed,
    and the packet of that moment is derivable from
    the packet as it stands only with the mechanics
    prefix held -- the other fields' states at that
    moment are a prefix or a subset of the final ones,
    as the fault layer's note check already derives.
    False where the version names material this
    packet never carried, and False past the
    enumeration bound: the caller fails closed."""
    import itertools as _it
    srcs = packet["sources"]
    assocs = packet["associations"]
    flags = packet.get("source_flags") or []
    mechs = packet["mechanics"][:mech_count]
    space = (len(srcs) + 1) * (len(flags) + 1) \
        * (2 ** len(assocs))
    if space > (1 << 20):
        return False
    for i in range(len(srcs) + 1):
        for k in range(len(flags) + 1):
            for t in range(len(assocs) + 1):
                for sub in _it.combinations(assocs, t):
                    cand_pkt = dict(packet)
                    cand_pkt["sources"] = srcs[:i]
                    cand_pkt["associations"] = list(sub)
                    cand_pkt["mechanics"] = mechs
                    cand_pkt["source_flags"] = flags[:k]
                    if _packet_version(cand_pkt) \
                            == target_pv:
                        return True
    return False


def _wait_over_gone(packet, verdict_rec):
    """Whether execution of verdict_rec waits over the
    packet's source-gone flags (design section 6;
    design reading 5 as revised in slice E fix round
    1). The wait binds to the FLAG STATE the verdict
    signed over, not to raw packet-version equality:
    a relied-upon source stands gone under a flag the
    verdict already saw -- the flag stood within the
    flag state of its signing packet -- and the wait
    does not hold, however the packet has grown since
    on unrelated material; a flag appended after
    signing, on material the verdict relied on, arms
    or re-arms the wait; a successful re-check clears
    it at any time, the source then standing not gone.
    Where the signing flag state cannot be recovered
    from the record, the wait holds: this fence fails
    closed."""
    flags = packet.get("source_flags") or []
    if not flags:
        return False
    gone = {}
    for entry in packet["sources"]:
        latest = None
        for idx, f in enumerate(flags):
            if _pair_overlap(f["source"], list(entry[0])):
                latest = idx
        if latest is not None \
                and flags[latest]["result"] \
                == "could-not-run":
            gone[entry[0][1]] = latest
    if not gone:
        return False
    relied = [key for kind, key in
              verdict_rec["relied_upon"]
              if kind == "src" and key in gone]
    if not relied:
        return False
    seen = _signing_flag_count(
        packet, verdict_rec["packet_version"])
    if seen is None:
        return True
    return any(gone[key] >= seen for key in relied)


# The digest of a reason that cleans to nothing. verdict()
# and moot() refuse such reasons live (the cleaned text must
# be non-empty), so no honest record carries this digest;
# the fault layer and replay refuse it on sight.
_EMPTY_REASON_DIGEST = hashlib.sha256(b"").hexdigest()


def _birth_match(b1, b2):
    """Two birth records are the same birth when the
    canonical claim texts are equal -- full stop (RULE A,
    ruled by Patrick and the keeper, Dec 27, 2026, slice
    F). A duplicate is the same canonical claim text
    carrying the same quote under the fold canon, whatever
    source name it was filed under: the nursery's birth
    record carries the claim's text and its birth quote
    as one content (observe() takes the quoted content as
    the claim's text -- the pin suite's own born() helper
    names the parameter "quote"), so identity keys on
    that content alone, and the birth source's NAME is no
    part of it. Before the ruling this also required the
    birth sources' key pairs to overlap, and the arrest
    bound only the record: the same content filed under
    a new source name was no duplicate at all, and
    promoted clean past a standing refusal (Claude's
    proven bypass, her checks 2 and 3, Dec 26, 2026).
    The accepted cost, named in the ruling: two genuinely
    independent sources quoting the same passage for the
    same claim text merge as duplicates -- their evidence
    still merges as evidence-since, their roots keep the
    exit (section 2), and their own earlier closures
    survive. The birth-source component of the record is
    still carried (the fate and re-filing machinery reads
    birth order and roots from it); it is simply no
    longer an identity key."""
    return b1 is not None and b2 is not None \
        and b1[1] == b2[1]


def _content_key(text):
    """Normalised content identity (joint 2, design section 6):
    the house label fold without its length limit -- NFKD, format
    and combining characters removed, fold letters mapped, case
    folded, whitespace collapsed, the iota subscript written out.
    Exact-normalised equality is all this machinery decides; a
    near match is a candidate for a keeper call, never a verdict."""
    decomposed = unicodedata.normalize("NFKD", text)
    cleaned = "".join(ch for ch in
                      decomposed.replace("\u0345", "\u03b9")
                      if unicodedata.category(ch)
                      not in ("Cf", "Mn"))
    return " ".join("".join(_LABEL_FOLD.get(ch, ch)
                            for ch in cleaned.casefold()).split())


def _inherit_key(text):
    """The match key for retired-content INHERITANCE (round 5,
    Claude claim B): case folded, whitespace collapsed, accents
    distinct -- no decomposition, no combining-mark removal, no
    fold letters. The round-1 claim-18 fix required a raw exact
    match because the full fold (_content_key) erases accents,
    so a different text could import a stranger's spent roots;
    but raw exactness overshot: the same text re-typed with one
    capital or one space shed the retired claim's spent roots
    AND its open disputes, against the design's rule that a new
    name is not a laundry. This key is the middle way: case and
    whitespace are presentation, accents are content. Naming
    (retired_hits) still uses the full fold, as designed.
    FIX (Claude é, round 6): the key first NFC-normalises, and
    normalises again after casefolding (Claude's formula, as
    proposed). The middle way as first written left the two
    spellings of é -- precomposed U+00E9 and e + combining
    acute U+0301 -- as different keys, though they are the
    same character, canonically equivalent and identically
    rendered: a retired claim re-typed with the other spelling
    came back clean of both cargoes, the same laundry one
    level down. Canonical equivalence is identity, not an
    accent difference: café and cafe (and cafè) still key
    apart, because NFC never erases or changes an accent --
    it only settles how the same accent is spelled."""
    return " ".join(unicodedata.normalize(
        "NFC",
        unicodedata.normalize("NFC", text).casefold()).split())


_EVENT_ACTOR_INDEX = {
    "observe": 3, "contradict": 3, "resolve": 3, "supersede": 3,
    "supersede_request": 3, "present": 2, "verdict": 3,
    "moot": 4, "refuse": 3, "not_reopened": 2,
    "consolidate": 3, "consolidate_echo": 3, "decay_edges": 2,
    "retire": 2, "retire_request": 2, "resolve_request": 3,
    "rest_on": 3, "contest": 3,
}


def _event_actor(event):
    """The full-key actor an event carries, or None: promote,
    bridge, margin and retrieve events are the mechanism's and
    carry no actor."""
    index = _EVENT_ACTOR_INDEX.get(event[0])
    return event[index] if index is not None else None


# The public delay counts attributed acts of state, on an
# explicit allowlist (the supersede fence, Dec 25, 2026: Grok's
# R1 refinement -- allowlist, not denylist). An event counts
# toward the delay only if its kind is listed here AND it
# carries an actor who is not the keeper. Mechanism events
# (retrieve, promote, bridge, margin) never count, and a future
# event kind counts only when someone deliberately adds it:
# the delay is notice given by other hands, and a keeper who
# could manufacture it by reading would hold a delay of zero.
_DELAY_COUNTED_KINDS = frozenset({
    "observe", "contradict", "resolve", "supersede",
    "supersede_request", "consolidate", "consolidate_echo",
    "decay_edges", "retire", "retire_request", "resolve_request",
    "rest_on",
})


def _delay_from(events, start, upto):
    """200 counted events, counted from the request at index
    `start` up to (not including) `upto`: attributed acts of
    state by hands other than the keeper's, on the allowlist
    above."""
    if start is None:
        return False
    return sum(1 for e in events[start + 1:upto]
               if e[0] in _DELAY_COUNTED_KINDS
               and _event_actor(e) is not None
               and _event_actor(e) != KEEPER) >= 200


def _delay_satisfied(events, claim_key, upto,
                     request_kind="retire_request", target_key=None):
    """The public delay of design section 2(c), in the only form
    replay can prove: events carry no timestamps in this nursery,
    so the delay is 200 counted events (see _delay_from), counted
    from the keeper's earliest standing request of the given
    kind for the claim up to (not including) position `upto` in
    the history. Where the request kind names a target (a
    supersede_request is for one (old, new) pair and no other),
    target_key binds the delay to that pair (fix round 2, Grok
    break #2): an aged request for a decoy target must not open
    a fresh request for a different one -- the delay is notice
    given for THIS act, not a balance the keeper carries."""
    start = None
    for i in range(upto):
        e = events[i]
        if e[0] == request_kind and e[1] == claim_key \
                and (target_key is None or e[2] == target_key) \
                and _event_actor(e) == KEEPER:
            start = i
            break
    return _delay_from(events, start, upto)


def _execution_path(promo_groups, eligible_groups, requests,
                    actor_keys, *, keeper_stake, delay_ok):
    """May this actor execute an ending (retirement, or the
    resolution of a retirement-affected dispute) now? Design
    section 2, one helper for both doors:

    (a) the keeper and one eligible root: either may execute on
        the other's standing request. Recusal: where the keeper
        authored, rooted or disputed the claim, the request must
        be the root's -- the keeper may not request and execute
        both, so the keeper-executes form is the only one left;
    (b) all promotion-time roots together, counting the
        executor's own act, with at least two distinct eligible
        roots among them;
    (c) only where no eligible root exists: the keeper, on the
        keeper's own standing request, after the public delay.

    promo_groups: every promotion-time root group (frozensets of
    key pairs); eligible_groups: those not mapped to the keeper;
    requests: (bare, full) actor keys with a standing request;
    actor_keys: the executor's (bare, full). Root membership is
    by BARE key: an actor is a root group iff its bare key is the
    bare key of one of the group's pairs -- directly shared, never
    through a bridge, so a caller two hops from a root (sharing
    only a full key with a bridge spelling) holds no power here.
    Returns "a", "b", "c" or None."""
    actor_bare, actor_full = actor_keys
    actor_is_keeper = actor_full == KEEPER

    def group_of(bare):
        for group in promo_groups:
            if bare in {p[0] for p in group}:
                return group
        return None

    acted = {g for g in promo_groups
             if any(group_of(bare) is g for bare, _ in requests)}
    keeper_acted = any(full == KEEPER for _, full in requests)
    keeper_groups = [g for g in promo_groups
                     if any(KEEPER in pair for pair in g)]
    actor_group = group_of(actor_bare)
    # (b) every promotion-time root has acted, the executor's own
    # act included; the keeper's group acts by request or by the
    # keeper executing.
    effective = set(acted)
    if actor_group is not None:
        effective.add(actor_group)
    if len(eligible_groups) >= 2 and all(
            g in effective for g in promo_groups
            if g not in keeper_groups) and (
            not keeper_groups or keeper_acted or actor_is_keeper):
        return "b"
    # (a) the keeper and one eligible root, in either order.
    if actor_is_keeper and any(g in acted for g in eligible_groups):
        return "a"
    if actor_group is not None and actor_group in eligible_groups \
            and keeper_acted and not keeper_stake:
        return "a"
    # (c) no eligible root exists: the keeper after the delay.
    if not eligible_groups and actor_is_keeper and keeper_acted \
            and delay_ok:
        return "c"
    return None


def _fence_groups(pairs):
    """(all root groups, eligible groups) over a set of root
    pairs: the groups of _group_pairs, eligible being those not
    mapped to the keeper."""
    groups = list(_group_pairs(pairs)[1].values())
    eligible = [g for g in groups
                if not any(KEEPER in pair for pair in g)]
    return groups, eligible


def _narrow_door(status, promoted, consumed_roots, supersedes,
                 contradictions, history_actors, actor_keys):
    """The narrow sole-author door (supersede fence, Dec 25,
    2026, spec section 4), over plain data so live code and
    replay judge the same shape: the claim is unpromoted and
    quarantined; it carries no inherited debts or provenance
    (no spent roots, and it is not itself a successor); and no
    actor other than the caller has ever contradicted it, open
    or resolved -- history counts. Sole authorship itself (the
    caller is the claim's only creation root) is checked by the
    caller of this predicate, against the creation root set.
    contradictions: the claim's open contradictions as
    {id: source key pair} (either storage order -- the pair is
    compared as a set); history_actors: the full keys of every
    actor who has ever contradicted the claim."""
    if promoted or status != "quarantine":
        return False
    if consumed_roots or supersedes:
        return False
    actor_set = {actor_keys[0], actor_keys[1]}
    if any(set(pair) != actor_set
           for pair in contradictions.values()):
        return False
    return all(full == actor_keys[1] for full in history_actors)


def _narrow_door_target(creation_pairs, eligible_groups, actor_keys):
    """The narrow door's standing on the TARGET (fix round 2,
    Grok break #5): the door moves the old claim onto the
    target -- it appends to the target's supersedes, so opened
    carelessly it poisons another author's claim (closing
    THEIR door) with no consent from them at all. The caller
    must therefore hold standing on the target too: its sole
    creation root, or at minimum an eligible fence root of
    it. creation_pairs is the target's creation root set, or
    None where the target is promoted (there the fence roots
    are the measure, and only the eligible-root arm can
    hold). This arm binds the LIVE door; replay's door does
    not re-judge it, for the reason stated at the replay
    supersede branch (genuine pre-fence history must still
    load) -- a named divergence, carried in BUILD.md."""
    if creation_pairs is not None \
            and set(creation_pairs) == {tuple(actor_keys)}:
        return True
    return any(actor_keys[0] in {p[0] for p in group}
               for group in eligible_groups)


def _dependents(supersedes, edges, rests, own_roots, claim):
    """The dependents a retirement lists (design section 1), over
    plain data so live code and replay compute the same set:
    supersession descendants, live-edge neighbours, root-group
    sharers, and claims resting on the claim (declared rests,
    transitively). Sorted, for a canonical event."""
    found = set()
    for other, chain in supersedes.items():
        seen, stack = set(), list(chain)
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            if cur == claim:
                found.add(other)
            stack += supersedes.get(cur, ())
    for a, b in edges:
        if a == claim and b != claim:
            found.add(b)
        elif b == claim and a != claim:
            found.add(a)
    own = own_roots.get(claim, frozenset())
    if own:
        for other, pairs in own_roots.items():
            if other == claim or not pairs:
                continue
            _, groups = _group_pairs(set(own) | set(pairs))
            mine = {name for name, members in groups.items()
                    if members & set(own)}
            if any(members & set(pairs)
                   for name, members in groups.items()
                   if name in mine):
                found.add(other)
    for dep, bases in rests.items():
        seen, stack = set(), list(bases)
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            if cur == claim:
                found.add(dep)
            stack += rests.get(cur, ())
    found.discard(claim)
    return tuple(sorted(found))


def _labels(values, name):
    if isinstance(values, (str, bytes, dict, set, frozenset)) \
            or values is None:
        raise ValueError(f"{name} must be an iterable of labels")
    try:
        items = tuple(values)
    except TypeError:
        raise ValueError(f"{name} must be an iterable of labels") from None
    if len(items) > 128:
        raise ValueError(f"{name} must have <= 128 entries")
    return tuple(_label(v, name) for v in items)


def _finite_vector(vector, name="vector"):
    if isinstance(vector, (str, bytes, dict, set, frozenset)) \
            or vector is None:
        raise ValueError(f"{name} must be an iterable of numbers")
    try:
        raw = tuple(vector)
    except TypeError:
        raise ValueError(f"{name} must be an iterable of numbers") from None
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           for v in raw):
        raise ValueError(f"{name} must be numbers")
    try:
        values = tuple(float(v) for v in raw)
    except OverflowError:
        raise ValueError(f"{name} must be finite") from None
    if not values or len(values) > 1024:
        raise ValueError(f"{name} must be non-empty and <= 1024 dims")
    if not all(math.isfinite(v) for v in values):
        raise ValueError(f"{name} must be finite")
    # Scale before squaring: 1e308 must not overflow to a stored zero
    # vector, and 1e-320 must not underflow to a false refusal.
    scale = max(abs(v) for v in values)
    if scale == 0.0:
        raise ValueError(f"{name} must be non-zero")
    scaled = tuple(v / scale for v in values)
    norm = math.sqrt(sum(v * v for v in scaled))
    return tuple((v / norm) + 0.0 for v in scaled)  # -0.0 -> 0.0


@dataclass
class Observation:
    obs_id: str
    claim_key: str
    content: str
    source_id: str
    # (bare, full) keys of the source as typed at observe() time;
    # source_id is the full key. Roots below are key PAIRS, never
    # bare strings: the pair is what lets a later spelling group
    # with this source by either key (snapshot v7).
    source_keys: tuple = ()
    parents: object = None  # None=undeclared, ()=origin, tuple=derived
    observed_at: float = 0.0
    vector: tuple = ()
    cues: tuple = ()
    roots: frozenset = frozenset()
    independent: bool = False
    # Joint 2: the retired claims this observation's content
    # exactly matches, named at observe() time. A signal on the
    # returned object only -- never serialised into the snapshot
    # (it is re-derivable from the record, like the audit).
    retired_hits: tuple = ()
    # FIX (round 2, claim 2): the explicit corrects= citation this
    # observation was born with, or None. Unlike retired_hits this
    # one MUST serialise (snapshot carries it on the same
    # exists-only-when-set precedent as retired_reason): rollback
    # replays births from the record, and a corrects= citation
    # exists nowhere else on it -- before this field, no history
    # that used corrects= could roll back at all, because replay
    # could not reproduce the inheritance the citation caused.
    corrects: object = None


@dataclass
class Association:
    claim_key: str
    status: str = "quarantine"
    observation_ids: list = field(default_factory=list)
    contradictions: dict = field(default_factory=dict)  # id -> reason
    promotions: int = 0
    demotions: int = 0
    superseded_by: str = ""
    supersedes: list = field(default_factory=list)
    consumed_roots: frozenset = frozenset()
    disputed_from: str = ""
    margin_demoted: bool = False
    # Joint 3: the quarantine stage -- 1 arrived (observed,
    # unexamined), 2 presented (a packet is filed and the claim
    # is under examination). Stage never moves backward; an
    # ended candidacy leaves the claim at stage 2 with the
    # outcome on the candidacy record, not on the claim.
    stage: int = 1
    # Joint 2: the retirement reason, worn only by a retired
    # claim. The retire EVENT is canonical; this is its cache on
    # the claim, and snapshot validation compares the two.
    retired_reason: str = ""
    # Joint 3, slice F (F1): the gate flag. A dot promotion
    # replayed without Dot's admission state does not settle:
    # the claim carries the crossing's packet hash here, is
    # excluded from active retrieval, is ineligible as a
    # merits-refusal citation, and cannot settle a moot, until
    # the flag is cleared by verifying the hash against Dot's
    # admission record (design sections 3 and 9, pin 32).
    # Empty when unflagged; the key rides the snapshot only
    # while a flag stands, on the retired_reason precedent.
    gate_flag: str = ""
    # Round 3 (claim 2): the retired claims this claim has
    # already inherited from, so a later observation matching
    # the same retired content does not carry its disputes a
    # second time under a fresh prefix. The key rides the
    # snapshot only while non-empty, on the gate_flag
    # precedent; rollback derives the set from the history
    # and the derivation wins over the record, exactly as
    # with the gate flag.
    inherited_from: tuple = ()

    def __post_init__(self):
        # A retired claim with an empty reason is unconstructible,
        # and no other status wears one (design section 7).
        if self.status == "retired":
            if not _reason_canonical(self.retired_reason):
                raise ValueError(
                    "a retired claim must carry its retirement "
                    "reason")
        elif self.retired_reason:
            raise ValueError(
                "only a retired claim carries a retirement reason")


class Nursery:
    """Quarantine store: provenance gates promotion, math only ranks."""

    # The v10 event-kind registry (design section 9): the
    # eighteen pre-existing kinds plus the six this joint
    # adds. Refusal and the materiality ruling are their own
    # kinds; a refusal is not a verdict.
    _V10_KINDS = frozenset({
        "observe", "promote", "demote", "contradict",
        "resolve", "attach", "correct", "endorse", "retire",
        "hold", "release_hold", "request_supersession",
        "supersede", "supersession", "merge", "merge_event",
        "rename", "rename_event",
        "present", "verdict", "refuse", "withdraw", "moot",
        "not_reopened",
    })

    def __init__(self, *, min_roots=2, margin_threshold=0.05, beta=8.0,
                 decay=0.5, fan_strength=2.0, alpha=0.5, tau=0.0,
                 noise=0.4, edge_cap=1.0, oja_eta=0.1):
        if isinstance(min_roots, bool) or not isinstance(min_roots, int) \
                or not 1 <= min_roots <= 16:
            raise ValueError("min_roots must be an int in [1, 16]")
        self.min_roots = int(min_roots)
        self.margin_threshold = _bounded(margin_threshold, 0.0, 2.0,
                                         "margin_threshold")
        self.beta = _bounded(beta, 0.0, 100.0, "beta", lo_open=True)
        self.decay = _bounded(decay, 0.0, 2.0, "decay")
        self.fan_strength = _bounded(fan_strength, 0.0, 10.0,
                                     "fan_strength")
        self.alpha = _bounded(alpha, 0.0, 1.0, "alpha",
                              lo_open=True, hi_open=True)
        self.tau = _bounded(tau, -20.0, 20.0, "tau")
        self.noise = _bounded(noise, 0.0, 5.0, "noise", lo_open=True)
        self.edge_cap = _bounded(edge_cap, 0.0, 10.0, "edge_cap",
                                 lo_open=True)
        self.oja_eta = _bounded(oja_eta, 0.0, 1.0, "oja_eta",
                                lo_open=True)
        self.observations = {}       # obs_id -> Observation
        self.associations = {}       # claim_key -> Association
        self.edges = {}              # (a, b) sorted -> weight
        self.edge_sources = {}       # (a, b) -> {(source, sign)}
        self.events = []             # event log; retrieve = count marker
        self._mark = 0               # joint 3 header mark: events before
        # it keep their legacy shapes; fresh nurseries lock it at 0,
        # migration sets it to the carried event count.
        self._receipt_mark = 0       # receipted-event slice boundary
        # (Dec 28, 2026): events at or after it are post-slice, and a
        # section-5 discharge among them stands only on its
        # discharge_receipt event; fresh nurseries lock it at 0 (every
        # event post-slice), migration from version 10 sets it to the
        # carried event count (every carried discharge pre-slice).
        self.retrievals = 0
        self.transition_log = []     # signed audit of status transitions
        # (joint 1, Dec 24, 2026): every transition records its kind,
        # actor and reason, with a per-claim version. The events list
        # stays byte-for-byte what it was -- replay parses it
        # positionally in four places -- so the signatures ride here.
        # An unsigned transition records actor=None: the log shows
        # the absence; it never invents a signer.
        self.rests = {}              # claim_key -> {base claim_keys}
        self._candidacies = {}       # claim_key -> [candidacy dicts]
        self._presentations = {}
        self._verdicts = {}     # actor full key -> present count
        # Joint 3, slice F (F1): Dot's state, attached by
        # DotRanker -- the admission record a dot crossing is
        # judged against, live and in replay. None means the
        # gate's state is ABSENT here: a dot crossing in the
        # log then stands flagged rather than settled or
        # rejected (design section 9). The provider is any
        # object answering gate_crossing_recorded(claim,
        # packet_hash); it is external state, like the ledger
        # file, and a copied nursery answers to the same gate
        # (see __deepcopy__).
        self.gate_state = None
        self._replay_gate_flags = {}
        self._replay_inherited_from = {}
        # (joint 2, Dec 24, 2026): declared dependencies (rest_on).
        # A claim that rests on a retired claim cannot (re)promote:
        # its standing was premised on the base. Rests ride the
        # snapshot as state -- replay rebuilds them from rest_on
        # events and compares.

    def __deepcopy__(self, memo):
        # The gate state is external (Dot's own record, in
        # Dot's keeping): a copied nursery -- Dot's admission
        # preflight simulates on one -- answers to the same
        # gate, never to a copied gate. Everything else is
        # copied whole, as copy.deepcopy would.
        import copy as _copy
        new = self.__class__.__new__(self.__class__)
        memo[id(self)] = new
        for k, v in self.__dict__.items():
            new.__dict__[k] = v if k == "gate_state" \
                else _copy.deepcopy(v, memo)
        return new

    # -- provenance ----------------------------------------------------
    def observe(self, obs_id, claim_key, content, source_id, *,
                parents=None, observed_at=0.0, vector=(), cues=(),
                independent=False, corrects=None):
        """Record one observation. Born quarantined, always.

        parents=None (omitted): lineage undeclared, roots empty --
        omission mints no root. parents=(): declared origin, own
        source is the root. Named parents: derived copy, roots are
        the parents' roots unless independent=True declares a fresh
        measurement beside them."""
        obs_id = _label(obs_id, "obs_id")
        claim_key = _label(claim_key, "claim_key")
        # Both keys are taken from the spelling as typed, BEFORE the
        # fold keeps only the full key in source_id: once folded, the
        # bare key is gone and ᾳ-born and ΑΙ-born sources can never
        # be told apart again (the v6 defect this joint repairs).
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if not isinstance(content, str) or not content.strip() \
                or len(content) > 10000:
            raise ValueError(
                "content must be a non-empty string <= 10000 chars")
        observed_at = _bounded(observed_at, 0.0, 1e12, "observed_at")
        if obs_id in self.observations:
            raise ValueError(f"duplicate observation {obs_id!r}")
        existing = self.associations.get(claim_key)
        if existing is not None and existing.status == "superseded":
            raise ValueError(
                f"{claim_key!r} is superseded: observe the canonical "
                f"head {self.canonical_head(claim_key)!r}")
        if existing is not None and existing.status == "retired":
            raise ValueError(
                f"{claim_key!r} is retired: {existing.retired_reason}")
        if corrects is not None:
            corrects = _label(corrects, "corrects")
            if existing is not None:
                raise ValueError(
                    "corrects names the predecessor of a NEW claim: "
                    "it rides the first observation only")
            target = self.associations.get(corrects)
            if target is None or target.status != "retired":
                raise ValueError(
                    f"corrects target {corrects!r} is not a retired "
                    "claim")
        if parents is not None:
            parents = _labels(parents, "parent")
            if len(set(parents)) != len(parents):
                raise ValueError("duplicate parents")
            parents = tuple(sorted(parents))
        roots = set()
        for parent in parents or ():
            if parent not in self.observations:
                raise ValueError(f"unknown parent observation {parent!r}")
            if self.observations[parent].claim_key != claim_key:
                raise ValueError(
                    "parent observation belongs to another claim: "
                    "lineage cannot be laundered across claims")
            if observed_at < self.observations[parent].observed_at:
                raise ValueError(
                    "child observation predates its parent")
            roots |= self.observations[parent].roots
        if not isinstance(independent, bool):
            raise ValueError("independent must be a bool")
        if independent and not parents:
            raise ValueError("independent=True needs named parents: "
                             "origin is parents=(), undeclared is None")
        if source_keys[1] == "dot" and (parents == ()
                                        or (parents
                                            and independent)):
            # The reserved name in a root-minting position
            # (fix round 2, the defect repair under design
            # section 3 and baseline pin 21): a declared
            # origin, or a declared independent measurement
            # beside named parents, would birth the claim
            # with dot as a fence root -- the one position
            # observe() left unbarred while every signing
            # verb barred it. The parents=None provenance
            # label is not a minting position and is not
            # touched here (unruled, pending Patrick).
            raise ValueError(
                "'dot' is reserved: the gate is barred as "
                "a fence root, and no caller may birth a "
                "claim under that name (design section 3)")
        if parents == ():
            roots = {source_keys}
        elif parents and independent:
            # Declared independent verification: read the parent,
            # measured itself, so its own source is a root beside
            # the parents'. Undeclared children are copies (echo).
            roots.add(source_keys)
        # Only the exact empty tuple means "no vector"; falsy junk
        # (0, False, "", None, []) is refused, not silently dropped.
        parsed_vector = () if vector == () else _finite_vector(vector)
        if parsed_vector:
            dims = {len(o.vector) for o in self.observations.values()
                    if o.vector}
            if dims and len(parsed_vector) not in dims:
                raise ValueError(
                    "vector dimensions must agree across claims")
        # Dual-key bridging, detected before the observation lands:
        # the claim's root groups as they stand, so a merge this
        # observation causes can be named and logged, never silent.
        # Inherited spent roots count as standing evidence too.
        existing = self.associations.get(claim_key)
        pre_pairs = set()
        if existing is not None:
            pre_pairs = set(self.root_keys_for(claim_key)) \
                | set(existing.consumed_roots)
        pre_names, _ = _group_pairs(pre_pairs)
        obs = Observation(
            obs_id=obs_id, claim_key=claim_key, content=content,
            source_id=source_id, source_keys=source_keys,
            parents=parents,
            observed_at=float(observed_at),
            vector=parsed_vector,
            cues=tuple(sorted(set(_labels(cues, "cue")))),
            roots=frozenset(roots), independent=independent,
            corrects=corrects)
        self.observations[obs_id] = obs
        assoc = self.associations.setdefault(claim_key, Association(claim_key))
        assoc.observation_ids.append(obs_id)
        self.events.append(("observe", obs_id, claim_key, source_id,
                            source_keys[0]))
        # Bridging rule (settled): grouping is transitive, so this
        # observation's roots can merge root groups that were counted
        # separately. Every such merge is logged; and a working claim
        # that no longer meets its terms (_terms_met: root groups AND
        # spent groups, the test restores and rollback use) re-derives at
        # once -- demoted here, on the record -- because a bridge can
        # lower a claim, never raise one, and never silently keep a
        # status the merged evidence no longer earns.
        self._settle_bridges(claim_key, [pre_names],
                             pre_pairs | set(roots))
        # Joint 2: retired content is not silent. The observation
        # names every retired claim whose content it exactly
        # matches (normalised), and a claim BORN onto retired
        # content -- by that match, or by an explicit corrects=
        # citation of the retired claim -- inherits the retired
        # claim's spent roots and open disputes: a new name is
        # not a laundry (design sections 5 and 6). Round 3
        # (claim 2): the match also inherits when a later
        # observation newly brings the retired content to a
        # claim already born -- see the FIX note below.
        hits = self._retired_content_matches(content)
        obs.retired_hits = tuple(hits)
        # FIX (round 3, claim 2): this block used to run only
        # at birth (existing is None). A claim born on other
        # content that later observed the retired content
        # matched it -- retired_hits names the match on every
        # observation -- yet inherited nothing, while the same
        # facts in the other order (born onto the content, or
        # already holding it when the retirement swept its
        # holders) inherited in full: the two-step birth was
        # a laundry the design's rule exists to refuse. The
        # block now runs on every observation, and
        # _inherit_retired itself records the pair, so each
        # retired claim's cargo is carried exactly once.
        inherited = set(assoc.inherited_from)
        inherit_key = _inherit_key(content)
        for retired_key in hits:
            # FIX (claim 18): inheritance -- spent roots
            # and open disputes, the consequential cargo --
            # requires an EXACT content match, not merely
            # a folded content-key match. The fold erases
            # accents, iota subscripts and case, so two
            # different texts can share a content key; the
            # folded match still NAMES the retired claims
            # on the observation (retired_hits, above), but
            # a fold collision no longer imports a
            # stranger's spent roots into a new claim.
            # FIX (Claude claim B): "exact" is now the
            # _inherit_key match -- case folded, whitespace
            # collapsed, accents distinct. Raw string
            # equality overshot claim 18's confirmed harm
            # (accent collisions): the same text re-typed
            # with one capital or one space inherited
            # nothing, shedding spent roots and open
            # disputes alike -- a laundry by re-typing,
            # against the rule above. Accent-erased
            # spellings still import nothing.
            # FIX (Claude é): the _inherit_key match now
            # NFC-normalises first, so the canonically
            # identical spelling of the same text (the two
            # é spellings) inherits too; accent-erased
            # spellings still import nothing.
            if any(_inherit_key(self.observations[oid].content)
                   == inherit_key
                   for oid in self.associations[retired_key]
                   .observation_ids):
                self._inherit_retired(claim_key, retired_key)
                inherited.add(retired_key)
        # FIX (round 2, claim 2): the corrects= branch used
        # to key off `corrects not in hits` -- membership in
        # the FOLDED hit list. Before the claim-18 fix that
        # membership implied inheritance had happened; after
        # it, a fold collision puts the cited claim in hits
        # without inheriting it, and the explicit citation
        # was silently dropped: a correction born onto a
        # fold-colliding text inherited nothing, although
        # the same citation on any other text inherits in
        # full. The branch now keys off inheritance itself.
        if corrects is not None and corrects not in inherited:
            self._inherit_retired(claim_key, corrects)
        self._recheck_margins()
        return obs

    def _retired_content_matches(self, content):
        """The retired claims holding an observation whose content
        is this content, exactly, under the joint's normalisation."""
        key = _content_key(content)
        return [claim_key for claim_key in sorted(self.associations)
                if self.associations[claim_key].status == "retired"
                and any(_content_key(self.observations[oid].content)
                        == key
                        for oid in self.associations[claim_key]
                        .observation_ids)]

    def _inherit_retired(self, claim_key, retired_key):
        """Re-attachment: the claim inherits the retired claim's
        spent roots (unioned, never freed) and every open dispute
        (carried with the supersession prefixing rule on
        collision). It inherits NO standing of its own: the
        carried doubt puts it in dispute exactly as a fresh doubt
        would, except the demotion counter, which counts demoting
        events -- the retirement is this one's record."""
        source = self.associations[retired_key]
        target = self.associations[claim_key]
        # FIX (round 3, claim 2): inheritance is once per
        # (claim, retired claim) pair, whoever calls -- the
        # birth observation, a later observation that newly
        # matches the retired content, or the retirement
        # sweep. Without the record, a second call would
        # carry the same disputes again under a fresh
        # prefix, duplicating the cargo it already holds.
        if retired_key in target.inherited_from:
            return
        carried, taken = [], set(target.contradictions)
        for cid, why in source.contradictions.items():
            carried_id = cid
            while carried_id in taken:
                carried_id = f"{retired_key}:{carried_id}"
                if len(carried_id) > 128:
                    raise ValueError(
                        "carried contradiction id too long")
            taken.add(carried_id)
            carried.append((carried_id, why))
        target.consumed_roots = frozenset(
            set(target.consumed_roots) | set(source.consumed_roots))
        if carried:
            if target.status != "disputed":
                target.disputed_from = target.status
                target.status = "disputed"
            target.contradictions.update(carried)
        target.inherited_from = tuple(sorted(
            set(target.inherited_from) | {retired_key}))

    def _settle_bridges(self, claim_key, befores, after):
        """Log every root-group merge just caused on a claim, and
        demote it if it was working and its terms no longer hold.
        One rule, whether an observation or a supersession merged."""
        merged = _merged_names(befores, after)
        for name in merged:
            self.events.append(("bridge_merge", claim_key, name))
        assoc = self.associations[claim_key]
        if merged and assoc.status == "working" \
                and not self._terms_met(claim_key):
            assoc.status = "quarantine"
            assoc.demotions += 1
            self.events.append(("bridge_demote", claim_key))

    def _margin_veto(self, claim_key):
        hopfield = self.hopfield_margin(claim_key)
        if hopfield["margin_status"] == "degenerate_centroid":
            return "degenerate_centroid"
        if hopfield["margin"] is not None and \
                hopfield["margin"] < self.margin_threshold:
            return hopfield["rival"] or "rival"
        return None

    def _recheck_margins(self):
        """Working is not latched; margin-demoted is not trapped.

        Geometry changes on observe/supersede: a working claim a
        rival now blends with demotes to quarantine (root set still
        spent, restoration not re-graduation), and a margin-demoted
        claim whose separation returns restores to working. Without
        this, an honest snapshot of a latched working claim inside
        a rival's margin refused its own rollback.
        """
        for key in sorted(self.associations):
            assoc = self.associations[key]
            if assoc.status == "working":
                veto = self._margin_veto(key)
                if veto is not None:
                    assoc.status = "quarantine"
                    assoc.margin_demoted = True
                    assoc.demotions += 1
                    self.events.append(("demote_margin", key, veto))
                    self._log_transition("demote_margin", key, None,
                                         veto)
            elif assoc.status == "quarantine" and assoc.margin_demoted \
                    and assoc.promotions >= 1 \
                    and not assoc.contradictions:
                # Restore re-derives (v7): separation returning is
                # not enough if a bridge has meanwhile merged the
                # roots the status was earned on.
                if self._margin_veto(key) is None \
                        and self._terms_met(key):
                    assoc.status = "working"
                    assoc.margin_demoted = False
                    self.events.append(("restore_margin", key))
                    self._log_transition("restore_margin", key, None,
                                         "margin separation returned")

    def root_keys_for(self, claim_key):
        """Every root of a claim as (bare, full) key pairs -- both
        keys handed out, always (v7): a consumer comparing a folded
        label against a typed one miscounts in one direction or the
        other, so no accessor offers a bare string alone."""
        claim_key = _label(claim_key, "claim_key")
        roots = set()
        for obs_id in self.associations[claim_key].observation_ids:
            roots |= self.observations[obs_id].roots
        return frozenset(roots)

    def root_groups_for(self, claim_key):
        """The claim's roots grouped by either key: {group name:
        frozenset of key pairs}. The group name is the max full key
        among the group's pairs. Counting roots IS counting these
        groups, in every module. Spent roots inherited through
        supersession join the grouping but never add a root: a group
        is listed only if the claim's own evidence is in it."""
        own = self.root_keys_for(claim_key)
        spent = self.associations[
            _label(claim_key, "claim_key")].consumed_roots
        _, groups = _group_pairs(own | spent)
        return {name: members for name, members in groups.items()
                if members & own}

    def roots_for(self, claim_key):
        """The claim's root group NAMES (max full key per group)."""
        return frozenset(self.root_groups_for(claim_key))

    def _terms_met(self, claim_key):
        """The provenance terms a standing status claims, under
        current dual-key grouping: enough root groups now, a real
        promotion on the record, and enough spent groups. Restores
        re-derive through here, so a bridge that merged roots after
        a demotion cannot be undone by a restore."""
        assoc = self.associations[claim_key]
        roots, spent = _term_counts(self.root_keys_for(claim_key),
                                    assoc.consumed_roots)
        return assoc.promotions >= 1 and roots >= self.min_roots \
            and spent >= self.min_roots

    def status(self, claim_key):
        claim_key = _label(claim_key, "claim_key")
        return self.associations[claim_key].status

    def canonical_head(self, claim_key):
        """Follow supersession to the live head; cycles are refused.

        A chain that ends in a retired claim has no live head:
        the retired head is refused here, never handed out as a
        target (design section 1)."""
        claim_key = _label(claim_key, "claim_key")
        seen = set()
        key = claim_key
        while self.associations[key].superseded_by:
            if key in seen:
                raise ValueError("supersession cycle")
            seen.add(key)
            key = self.associations[key].superseded_by
        if self.associations[key].status == "retired":
            raise ValueError(
                f"canonical head {key!r} is retired: "
                f"{self.associations[key].retired_reason}")
        return key

    def _active(self):
        # Ranking geometry: superseded tombstones and retired
        # claims are both out -- the retired leave the geometry
        # entirely (design section 1, checker ruling on Q1), and
        # are counted by retrieve() instead of served. A gate-
        # flagged claim is out too (F1, design section 3, pin
        # 32): its dot promotion has not settled, and an
        # unsettled claim is not served as standing.
        return [k for k, a in self.associations.items()
                if a.status not in ("superseded", "retired")
                and not a.gate_flag]

    def request_supersession(self, old_key, new_key, *, source_id,
                             reason):
        """Record a supersession request: the filing half of the
        unified fence (the supersede fence, Dec 25, 2026). The
        filer is the keeper or a root of the old claim's fence
        root set (promotion-time roots, or creation roots for a
        never-promoted claim) matched by bare key; anyone else is
        refused -- a request is a fence act, not a petition box.
        Filing is idempotent: the same filer asking twice for the
        same (old, new) pair returns the standing request, and no
        second event is written. The request names its target:
        a supersession is a pair act, so the request is for this
        replacement and no other."""
        old_key = _label(old_key, "old_key")
        new_key = _label(new_key, "new_key")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate files no "
                "supersession request, and no caller may "
                "sign under that name (design section 3)")
        reason = _clean_reason(reason)
        if old_key == new_key:
            raise ValueError("a claim cannot supersede itself")
        old = self.associations[old_key]
        if old.status == "superseded":
            raise ValueError(
                f"{old_key!r} already superseded by "
                f"{old.superseded_by!r}")
        if old.status == "retired":
            raise ValueError(
                f"{old_key!r} is retired and cannot be "
                f"superseded: {old.retired_reason}")
        new = self.associations[new_key]
        if new.status == "superseded":
            raise ValueError(
                f"supersede onto the live head "
                f"{self.canonical_head(new_key)!r}, not the "
                f"tombstone {new_key!r}")
        if new.status == "retired":
            raise ValueError(
                f"cannot supersede onto retired claim "
                f"{new_key!r}: {new.retired_reason}")
        if source_keys != KEEPER_KEYS:
            fence_pairs, _ = self._fence_roots(old_key)
            if source_keys[0] not in {p[0] for p in fence_pairs}:
                raise ValueError(
                    f"{source_id!r} holds no fence standing over "
                    f"{old_key!r}: a supersession request is filed "
                    "by the keeper or by a root of the claim")
        for e in self.events:
            if e[0] == "supersede_request" and e[1] == old_key \
                    and e[2] == new_key and e[3] == source_keys[1] \
                    and e[4] == source_keys[0]:
                return {"old_key": old_key, "new_key": new_key,
                        "requested_by": source_id, "reason": e[5]}
        self.events.append(
            ("supersede_request", old_key, new_key,
             source_keys[1], source_keys[0], reason))
        self._log_transition("supersede_request", old_key,
                             source_id, reason)
        return {"old_key": old_key, "new_key": new_key,
                "requested_by": source_id, "reason": reason}

    def supersession_requests(self, claim_key):
        """The standing supersession requests naming this claim
        as the one to be replaced, in filing order, each with
        the replacement it names (the audit listing, mirroring
        retirement_requests)."""
        claim_key = _label(claim_key, "claim_key")
        self.associations[claim_key]
        return [{"actor": e[3], "target": e[2], "reason": e[5]}
                for e in self.events
                if e[0] == "supersede_request" and e[1] == claim_key]

    def supersede(self, old_key, new_key, *, source_id, reason=""):
        """Retire old_key as a tombstone pointing at its replacement.

        Nothing is deleted: observations, contradictions and history
        stay readable. The old claim can never promote again and
        accepts no new observations; the new claim must itself be a
        live head, so chains are canonical and acyclic.

        Authority is the unified fence (see the authority block
        below): retirement's paths over the old claim's fence
        roots, a request mechanism of its own, and the narrow
        sole-author door for an unpromoted claim. Labels are
        caller custody claims; the caller must map authenticated
        identity to labels and reserve "keeper".
        """
        if self._closed_by_live_candidacy(
                _label(old_key, "old_key")) is not None:
            raise ValueError(
                "a live candidacy closes every other road: a "
                "candidate leaves quarantine only through the "
                "door, on a verdict (joint 3, section 1)")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate executes no "
                "supersession, and no caller may sign "
                "under that name (design section 3)")
        old_key = _label(old_key, "old_key")
        new_key = _label(new_key, "new_key")
        # The reason is canonicalised BEFORE anything is filed
        # with it (fix round 2, Grok break #1): a supersede()
        # call that falls into the request-filing branch writes
        # this reason into a supersede_request event, and a raw
        # reason carrying control characters is not a canonical
        # stored reason -- the snapshot it landed in would no
        # longer roll back. request_supersession() has always
        # cleaned; the execution verb now cleans identically.
        reason = _clean_reason(reason)
        if old_key == new_key:
            raise ValueError("a claim cannot supersede itself")
        old = self.associations[old_key]
        new = self.associations[new_key]
        if old.status == "superseded":
            raise ValueError(f"{old_key!r} already superseded by "
                             f"{old.superseded_by!r}")
        if new.status == "superseded":
            raise ValueError(f"{new_key!r} is superseded; supersede "
                             "into the canonical head "
                             f"{self.canonical_head(new_key)!r}")
        if old.status == "retired":
            raise ValueError(f"{old_key!r} is retired: "
                             f"{old.retired_reason}")
        if new.status == "retired":
            raise ValueError(f"{new_key!r} is retired: "
                             f"{new.retired_reason}")
        if old_key in new.supersedes or new_key in old.supersedes:
            raise ValueError("supersession cycle")
        # Authority (the supersede fence, Dec 25, 2026):
        # supersession is unified onto retirement's fence -- the
        # same paths (a)/(b)/(c) of design section 2, over the
        # old claim's fence roots, requests filed through
        # request_supersession. Authority is a DIRECT key only:
        # the actor's bare key is a fence root's bare key, or the
        # keeper; bridging counts roots, it never authorizes
        # (the S4 bridge mismatch: an actor typing ΑΙ holds no
        # power over the α root's claims). The keeper's stake is
        # read on BOTH keys of the act: a successor she holds a
        # stake in cannot launder her recusal. Two roads execute:
        #   - the fence proper: a completed path; or
        #   - the narrow sole-author door (spec section 4): the
        #     old claim is unpromoted and quarantined, the caller
        #     is its only creation root, and it carries no
        #     inherited debts or provenance and no dispute from
        #     any other hand, open or ever; and the caller holds
        #     standing on the target too -- its sole creation
        #     root, or an eligible fence root of it (fix round
        #     2, Grok break #5: a door that lands on a stranger's
        #     claim poisons that claim's own door).
        # A root whose call completes no path files its request
        # for this (old, new) pair instead and returns it, as
        # retire() does; the keeper's call never files silently.
        fence_pairs, old_promoted = self._fence_roots(old_key)
        groups, eligible = _fence_groups(fence_pairs)
        requests = [(e[4], e[3]) for e in self.events
                    if e[0] == "supersede_request"
                    and e[1] == old_key and e[2] == new_key]
        door = False
        if not old_promoted and source_keys != KEEPER_KEYS:
            new_pairs, new_promoted = self._fence_roots(new_key)
            _, new_eligible = _fence_groups(new_pairs)
            door = self._creation_roots(old_key) == {source_keys} \
                and _narrow_door(
                    old.status, old_promoted, old.consumed_roots,
                    old.supersedes,
                    {cid: v["source_keys"]
                     for cid, v in old.contradictions.items()},
                    [e[3] for e in self.events
                     if e[0] == "contradict" and e[1] == old_key],
                    source_keys) \
                and _narrow_door_target(
                    None if new_promoted
                    else self._creation_roots(new_key),
                    new_eligible, source_keys)
        path = None
        if not door:
            path = _execution_path(
                groups, eligible, requests, source_keys,
                keeper_stake=self._keeper_stake(old_key)
                or self._keeper_stake(new_key),
                delay_ok=_delay_satisfied(
                    self.events, old_key, len(self.events),
                    "supersede_request", target_key=new_key))
        if not door and path is None:
            if source_keys != KEEPER_KEYS and any(
                    source_keys[0] == pair[0]
                    for pair in fence_pairs):
                for e in self.events:
                    if e[0] == "supersede_request" \
                            and e[1] == old_key and e[2] == new_key \
                            and e[3] == source_keys[1] \
                            and e[4] == source_keys[0]:
                        return e
                event = ("supersede_request", old_key, new_key,
                         source_keys[1], source_keys[0], reason)
                self.events.append(event)
                self._log_transition("supersede_request", old_key,
                                     source_id, reason)
                return event
            raise ValueError(
                "supersession needs the fence of design section "
                "2: the keeper and an eligible root together (one "
                "requesting, one executing -- a keeper with a "
                "stake in either claim may not do both), all "
                "eligible roots together, or the keeper alone "
                "after the public delay where no eligible root "
                "exists; a root of the old claim may file a "
                "request (request_supersession) instead")
        # Identity change is not laundering: spent roots and
        # unresolved contradictions travel to the successor, so
        # re-observing the same sources under a new name cannot
        # re-spend them or shed a dispute onto the tombstone.
        carried_items, taken = [], set(new.contradictions)
        for cid, why in old.contradictions.items():
            carried = cid
            while carried in taken:
                # Never overwrite the successor's own contradiction,
                # even one already wearing the carried prefix.
                carried = f"{old_key}:{carried}"
                if len(carried) > 128:
                    raise ValueError("carried contradiction id too long")
            taken.add(carried)
            carried_items.append((carried, why))
        # Spent roots travel as whole groups, and the merges they
        # cause on the successor are settled below like any other.
        own = self.root_keys_for(new_key)
        old_own = self.root_keys_for(old_key)
        inherited = _inherited_spent(old_own, old.consumed_roots)
        old_names, _ = _group_pairs(old_own | old.consumed_roots)
        befores = [_group_pairs(own | new.consumed_roots)[0],
                   {p: old_names[p] for p in inherited}]
        new.consumed_roots = frozenset(new.consumed_roots | inherited)
        new.contradictions.update(carried_items)
        if new.contradictions and new.status != "disputed":
            new.disputed_from = new.status
            if new.status == "working":
                new.demotions += 1
            new.status = "disputed"
        if old.margin_demoted and new.status == "quarantine":
            new.margin_demoted = True
        old.margin_demoted = False
        old.disputed_from = ""
        old.status = "superseded"
        old.superseded_by = new_key
        new.supersedes.append(old_key)
        # Edges migrate to the head (merged, capped); a tombstone
        # holds no live ranking glue. The old-new edge is dropped.
        migrated, migrated_sources = {}, {}
        for (a0, b0), weight in self.edges.items():
            a = new_key if a0 == old_key else a0
            b = new_key if b0 == old_key else b0
            if a == b:
                continue
            key = tuple(sorted((a, b)))
            migrated[key] = max(0.0, min(
                self.edge_cap, migrated.get(key, 0.0) + weight))
            migrated_sources.setdefault(key, set()).update(
                self.edge_sources.get((a0, b0), ()))
        self.edges = migrated
        self.edge_sources = {k: v for k, v in migrated_sources.items()
                             if v}
        self.events.append(
            ("supersede", old_key, new_key, source_id, source_keys[0],
             reason))
        self._log_transition("supersede", old_key, source_id, reason)
        self._settle_bridges(new_key, befores, own | new.consumed_roots)
        self._recheck_margins()
        return new_key

    def _origin_groups(self, assoc):
        """{obs_id: frozenset of root-GROUP names} for a claim's
        observations, grouping every observation's root pairs by
        the module's own dual-key grouping (_group_pairs over
        the union of the claim's pairs; an observation with
        undeclared lineage groups under its own source pair).

        FIX (round 2, claim 5): the round-1 fixes for claims 1
        and 2 grouped observations by their raw root-PAIR SET.
        Two holes remained. (a) Dual-keyed spellings: the pairs
        (α, αι) and (αι, αι) are ONE root group -- they share
        the full key, and root_groups_for counts them once --
        yet as raw sets they are two different signatures, so
        one witness still counted twice in activation and in
        the centroid. (b) A multi-parent copy's root set is the
        UNION of its parents' roots -- a signature distinct
        from every parent's -- so a pure copy minted a new
        "origin" term and a new centroid vote although it
        carried no new origin at all. Counting is per GROUP
        here, as everywhere else in the module: an observation
        speaks for exactly the groups its root pairs belong
        to, and each group is counted once per claim."""
        pairs = set()
        per_obs = {}
        for i in assoc.observation_ids:
            obs = self.observations[i]
            own = obs.roots if obs.roots \
                else frozenset({obs.source_keys})
            per_obs[i] = own
            pairs |= set(own)
        if not pairs:
            return {}
        name_of, _groups = _group_pairs(pairs)
        return {i: frozenset(name_of[p] for p in own)
                for i, own in per_obs.items()}

    # -- Hopfield margin -------------------------------------------------
    def _centroids(self):
        centroids, degenerate = {}, set()
        dims = set()
        for key in self._active():
            # FIX (claim 2): one vote per ORIGIN, not per
            # observation. The unweighted mean over every
            # observation let copies shift the centroid by
            # repetition alone, whatever their lineage. Each
            # origin is represented by its FIRST recorded
            # vector -- a parent is always recorded before its
            # children, so the representative is the origin's
            # own presentation, and no later copy, faithful or
            # poisoned, moves it. The centroid is the mean of
            # the representatives.
            # FIX (round 2, claim 5): "origin" here is the
            # root GROUP (_origin_groups), not the raw
            # root-pair set: dual-keyed spellings of one
            # witness are one group, and a multi-parent copy
            # speaks for its parents' groups without minting
            # a vote of its own.
            groups_of = self._origin_groups(
                self.associations[key])
            by_origin = {}
            for i in self.associations[key].observation_ids:
                obs = self.observations[i]
                if not obs.vector:
                    continue
                for g in groups_of.get(i, ()):
                    if g not in by_origin:
                        by_origin[g] = obs.vector
            if not by_origin:
                continue
            vectors = list(by_origin.values())
            dim = len(vectors[0]); dims.add(dim)
            if any(len(v) != dim for v in vectors):
                raise ValueError("vector dimensions must agree")
            # fsum, not sum: the centroid must be the same float
            # whatever order the observations were inserted in.
            # fsum is exactly rounded, so live order and rollback's
            # replay order cannot drift apart by summation order
            # (the margin float-order class: under naive summation
            # the two orders can straddle a margin threshold).
            mean = [math.fsum(v[d] for v in vectors) / len(vectors)
                    for d in range(dim)]
            if math.sqrt(math.fsum(v * v for v in mean)) < 1e-12:
                degenerate.add(key)
            else:
                centroids[key] = _finite_vector(mean)
        if len(dims) > 1:
            raise ValueError("vector dimensions must agree across claims")
        return centroids, degenerate

    def hopfield_margin(self, claim_key):
        """Separation from nearest rival; margin is an anti-blend veto.

        No rival centroid (or no geometry at all) is not applicable,
        not failed separation: requiring a rival would trap the first
        honest claim and reward manufacturing a dummy rival. A
        degenerate (self-cancelling) centroid is measured confusion
        and blocks. Margin measures separation, never truth.
        """
        claim_key = _label(claim_key, "claim_key")
        if claim_key not in self.associations:
            raise KeyError(claim_key)
        if self.associations[claim_key].status == "superseded":
            return {"margin": None, "self_mass": None, "rival": None,
                    "margin_status": "superseded"}
        centroids, degenerate = self._centroids()
        if claim_key in degenerate:
            return {"margin": None, "self_mass": None, "rival": None,
                    "margin_status": "degenerate_centroid"}
        if claim_key not in centroids:
            status = "no_vector" if centroids else "no_geometry"
            return {"margin": None, "self_mass": None, "rival": None,
                    "margin_status": status}
        if len(centroids) < 2:
            return {"margin": None, "self_mass": 1.0, "rival": None,
                    "margin_status": "no_rival"}
        cue = centroids[claim_key]
        scores = {k: math.fsum(a * b for a, b in zip(cue, c))
                  for k, c in centroids.items()}
        rival = max((k for k in scores if k != claim_key),
                    key=lambda k: scores[k])
        margin = scores[claim_key] - scores[rival]
        peak = max(self.beta * s for s in scores.values())
        weights = {k: math.exp(self.beta * s - peak)
                   for k, s in scores.items()}
        return {"margin": margin,
                "self_mass": weights[claim_key] / sum(weights.values()),
                "rival": rival, "margin_status": "measured"}

    def retrieve(self, cue_vector, *, margin_threshold=None):
        """Soft Hopfield lookup; abstains only on a measured blend.

        A lone ranked claim is not a blend. Retrieval changes no
        weights and no status; it increments the retrievals counter
        and logs one bare retrieve marker (completed calls only,
        abstentions included, raising calls excluded).
        """
        cue = _finite_vector(cue_vector, "cue_vector")
        # Invariant 4 (Gemini): the effective threshold is validated
        # at the point of use, finite in [0, 2] -- whether it arrived
        # as this call's argument or as the stored gate parameter.
        # A NaN threshold would make every margin comparison False
        # and silently disable the blend abstention, so validating
        # only the argument left a mutated stored value unguarded.
        threshold = _bounded(
            self.margin_threshold if margin_threshold is None
            else margin_threshold, 0.0, 2.0, "margin_threshold")
        centroids, degenerate = self._centroids()
        ranked = []
        for key, centroid in centroids.items():
            if len(centroid) != len(cue):
                raise ValueError("cue dimension must match stored vectors")
            ranked.append((key, sum(a * b for a, b in zip(cue, centroid))))
        # Joint 2: retired claims are out of the ranking, never
        # out of the count. excluded_retired says how many were
        # withheld; retired_hits names the ones this cue would
        # have found -- scored at or above the best score still
        # served, or, when nothing is served, the best retired
        # score itself. An empty result over retired claims is an
        # abstention with a count, not a clean slate.
        retired_centroids, retired_degenerate = \
            self._retired_centroids()
        excluded_retired = len(retired_centroids) \
            + len(retired_degenerate)
        retired_scores = {}
        for key, centroid in retired_centroids.items():
            if len(centroid) != len(cue):
                raise ValueError("cue dimension must match stored "
                                 "vectors")
            retired_scores[key] = sum(a * b for a, b
                                      in zip(cue, centroid))
        # Counter and marker move only on a completed retrieval,
        # never on a refused one; one site, so they cannot drift.
        self.events.append(("retrieve",))
        self.retrievals += 1
        if not ranked:
            reason = ("degenerate centroid: measured confusion"
                      if degenerate else "no vectored claims")
            return {"abstain": True, "reason": reason, "ranked": [],
                    "excluded_retired": excluded_retired,
                    "retired_hits": sorted(
                        k for k, s in retired_scores.items()
                        if retired_scores
                        and s >= max(retired_scores.values()))}
        ranked.sort(key=lambda item: item[1], reverse=True)
        retired_hits = sorted(
            k for k, s in retired_scores.items()
            if s >= ranked[0][1])
        peak = max(self.beta * score for _, score in ranked)
        masses = [math.exp(self.beta * score - peak) for _, score in ranked]
        total = sum(masses)
        out = [{"claim_key": key, "score": score, "mass": mass / total,
                "status": self.status(key)}
               for (key, score), mass in zip(ranked, masses)]
        if degenerate:
            # A self-cancelling claim is measured confusion; it is
            # named and abstained on, never silently dropped.
            return {"abstain": True,
                    "reason": "degenerate centroid present: "
                              + ", ".join(sorted(degenerate)),
                    "margin": None, "ranked": out,
                    "excluded_retired": excluded_retired,
                    "retired_hits": retired_hits}
        if len(ranked) == 1:
            return {"abstain": False, "reason": "single ranked claim",
                    "margin": None, "ranked": out,
                    "excluded_retired": excluded_retired,
                    "retired_hits": retired_hits}
        margin = ranked[0][1] - ranked[1][1]
        if margin < threshold:
            return {"abstain": True,
                    "reason": "margin below threshold: blend, not a memory",
                    "margin": margin, "ranked": out,
                    "excluded_retired": excluded_retired,
                    "retired_hits": retired_hits}
        return {"abstain": False, "margin": margin, "ranked": out,
                "excluded_retired": excluded_retired,
                "retired_hits": retired_hits}

    def _retired_centroids(self):
        """Centroids of the retired claims alone, computed exactly
        as _centroids computes the live ones: the tombstone
        surface retrieve() counts and names, never serves."""
        centroids, degenerate = {}, set()
        for key, assoc in self.associations.items():
            if assoc.status != "retired":
                continue
            # FIX (round 2, claim 5): this surface promises
            # _centroids' exact computation; since the claim-2
            # fix that is one representative vector per root
            # GROUP, not the raw mean over every observation
            # this body still took. Same helper, same rule.
            groups_of = self._origin_groups(assoc)
            by_origin = {}
            for i in assoc.observation_ids:
                obs = self.observations[i]
                if not obs.vector:
                    continue
                for g in groups_of.get(i, ()):
                    if g not in by_origin:
                        by_origin[g] = obs.vector
            vectors = list(by_origin.values())
            if not vectors:
                continue
            dim = len(vectors[0])
            mean = [math.fsum(v[d] for v in vectors) / len(vectors)
                    for d in range(dim)]
            if math.sqrt(math.fsum(v * v for v in mean)) < 1e-12:
                degenerate.add(key)
            else:
                centroids[key] = _finite_vector(mean)
        return centroids, degenerate

    # -- ACT-R activation + diffusion (ranking only) ---------------------
    def actr_activation(self, claim_key, cue_elements, *, now):
        """A_i = B_i + sum_j W_j * (S - ln fan_j). Ranks; never promotes."""
        claim_key = _label(claim_key, "claim_key")
        now = _bounded(now, 0.0, 1e12, "now")
        assoc = self.associations[claim_key]
        if assoc.status == "superseded":
            raise ValueError("superseded tombstone does not rank: "
                             f"head is {self.canonical_head(claim_key)!r}")
        # Future observations do not exist yet at `now`; they neither
        # max out the base level nor count as present evidence.
        # FIX (claim 1): one age term per ORIGIN, not per
        # observation. The design's own rule -- ten copies of one
        # report are one witness -- was honoured for roots but not
        # here: every observation, copy or echo, added its own
        # term, so N copies of one origin inflated the base level
        # by ln(N) and dominated rank(). Observations group by
        # origin signature (their root set; an observation with
        # undeclared lineage groups under its own source), and
        # only the newest presentation of each origin counts.
        # FIX (round 2, claim 5): "origin" is the root GROUP
        # (_origin_groups), not the raw root-pair set -- one
        # witness under two spellings of its key is one group,
        # and a multi-parent copy refreshes its parents'
        # groups' presentations without minting a term of its
        # own. One age term per group, as roots are counted
        # per group everywhere else in the module.
        groups_of = self._origin_groups(assoc)
        newest = {}
        for i in assoc.observation_ids:
            obs = self.observations[i]
            if obs.observed_at > now:
                continue
            for g in groups_of.get(i, ()):
                if g not in newest \
                        or obs.observed_at > newest[g]:
                    newest[g] = obs.observed_at
        ages = [max(now - t, 1e-9) for t in newest.values()]
        if not ages:
            raise ValueError("no observations at or before now")
        base = math.log(sum(age ** -self.decay for age in ages))
        cues = list(dict.fromkeys(_labels(cue_elements, "cue")))
        assoc_term = 0.0
        if cues:
            weight = 1.0 / len(cues)
            for cue in cues:
                # Invariant 2b: the fan counts ACTIVE claims only,
                # through the same _active() every other ranking
                # path uses -- a superseded tombstone's cue links
                # are retired with it and dilute nobody's fan; a
                # successor counts once, and only for cues its own
                # observations carry.
                fan = sum(1 for k in self._active()
                          if any(cue in self.observations[i].cues
                              for i in self.associations[k]
                              .observation_ids))
                linked = any(cue in self.observations[i].cues
                             for i in assoc.observation_ids)
                if linked and fan:
                    assoc_term += weight * (self.fan_strength
                                            - math.log(fan))
        activation = base + assoc_term
        z = (activation - self.tau) / self.noise
        probability = (1.0 / (1.0 + math.exp(-z)) if z >= 0
                       else math.exp(z) / (1.0 + math.exp(z)))
        # Open interval (0, 1) even at float saturation.
        probability = min(max(probability, math.nextafter(0.0, 1.0)),
                          math.nextafter(1.0, 0.0))
        return {"base_level": base, "association": assoc_term,
                "activation": activation, "probability": probability}

    def diffusion(self, seed_claims, *, steps=200, tol=1e-12):
        """Restart diffusion a' = alpha * W~ a + (1-alpha) s.

        Nodes are claims; links are explicit consolidation edges plus
        shared-cue links. Column-normalised, so a hub splits its mass
        (fan dilution). Returns the fixed-point ranking.
        """
        if isinstance(steps, bool) or not isinstance(steps, int) \
                or not 1 <= steps <= 10000:
            raise ValueError("steps must be an int in [1, 10000]")
        tol = _bounded(tol, 0.0, 1.0, "tol", lo_open=True)
        seed_claims = _labels(seed_claims, "seed_claim")
        nodes = sorted(self._active())
        if not nodes:
            if seed_claims:
                raise ValueError("unknown seed claim")
            return {}
        index = {node: i for i, node in enumerate(nodes)}
        # Pair weights: a shared cue is one link however many cues
        # are shared (cue count cannot dwarf the edge cap); a
        # nonnegative explicit edge adds. Edge weights are never
        # negative (Gemini decay joint, Dec 21 2026): negative
        # strength decays an edge toward zero, it does not create
        # a negative weight or veto a shared-cue link.
        pair = {}
        cue_claims = {}
        for key in nodes:
            assoc = self.associations[key]
            for obs_id in assoc.observation_ids:
                for cue in self.observations[obs_id].cues:
                    cue_claims.setdefault(cue, set()).add(key)
        for claims in cue_claims.values():
            for a in claims:
                for b in claims:
                    if a < b:
                        pair[(a, b)] = 1.0
        for (a, b), weight in self.edges.items():
            if a in index and b in index:
                key = tuple(sorted((a, b)))
                # Defence only: a negative weight cannot be built
                # by consolidate or admitted by rollback; if one is
                # mutated in directly it vetoes rather than diffuses.
                pair[key] = 0.0 if weight < 0 \
                    else pair.get(key, 0.0) + weight
        adjacency = {node: {} for node in nodes}
        for (a, b), weight in pair.items():
            if weight > 0:
                adjacency[a][b] = weight
                adjacency[b][a] = weight
        seed = [0.0] * len(nodes)
        seeds = list(dict.fromkeys(seed_claims))
        if not seeds or any(s not in index for s in seeds):
            raise ValueError("seeds must be known active claims")
        for s in seeds:
            seed[index[s]] += 1.0 / len(seeds)
        activation = list(seed)
        for _ in range(steps):
            nxt = [(1.0 - self.alpha) * s for s in seed]
            for node in nodes:
                out = adjacency[node]
                total = sum(out.values())
                if not total:
                    nxt[index[node]] += self.alpha * activation[index[node]]
                    continue
                share = self.alpha * activation[index[node]] / total
                for neighbour, weight in out.items():
                    nxt[index[neighbour]] += share * weight
            delta = max(abs(a - b) for a, b in zip(nxt, activation))
            activation = nxt
            if delta < tol:
                break
        return {node: activation[index[node]] for node in nodes}

    def rank(self, cue_elements, *, now, seed_claims=()):
        """Combined ranking with the decomposition kept visible."""
        # Materialise once: a generator must serve every claim, not
        # exhaust on the first; `now` validates even when empty.
        cues = _labels(cue_elements, "cue")
        seeds = _labels(seed_claims, "seed_claim")
        now = _bounded(now, 0.0, 1e12, "now")
        diffusion = self.diffusion(seeds) if seeds else {}
        rows = []
        for key in self._active():
            actr = self.actr_activation(key, cues, now=now)
            rows.append({
                "claim_key": key, "status": self.status(key),
                "actr": actr["activation"],
                "diffusion": diffusion.get(key, 0.0),
                "score": actr["activation"] + diffusion.get(key, 0.0),
            })
        rows.sort(key=lambda row: row["score"], reverse=True)
        return rows

    # -- promotion / contradiction / rollback ---------------------------
    def _standing_counts(self, claim_key):
        """The standing counts of a claim, computed once, here:
        (own root pairs, pair-to-group-name map, all root
        groups, own root group names, spent group names, fresh
        group names). Spent stays spent (v7): if either half of
        a merged root was spent, the whole merged group is
        spent -- a bridge cannot free a consumed root by
        merging it with a fresh spelling, and freshness is a
        property of the GROUP.

        FIX (claim 14): this counting previously lived inline
        in promotion_check() while promote() and the gates
        re-derived their own pieces of the threshold. It now
        has one home, and offer_for_standing() below is the
        one public oracle built on it."""
        assoc = self.associations[claim_key]
        pairs = self.root_keys_for(claim_key)
        name_of, groups = _group_pairs(
            pairs | set(assoc.consumed_roots))
        root_names = {name_of[p] for p in pairs}
        spent_names = {name_of[p] for p in assoc.consumed_roots}
        fresh = root_names - spent_names
        return pairs, name_of, groups, root_names, spent_names, \
            fresh

    def offer_for_standing(self, claim_key):
        """The standing of a claim, offered in one place
        (design section 9): whether the claim stands --
        eligible to graduate, or already working -- with every
        term the gates consult, read from the one counting
        home (_standing_counts, via promotion_check) and the
        one terms test (_terms_met). Before this method the
        file had NO offer_for_standing: each gate re-derived
        its own piece of the threshold and a caller who wanted
        the whole answer had to know which pieces to ask for.
        FIX (claim 14)."""
        claim_key = _label(claim_key, "claim_key")
        assoc = self.associations[claim_key]
        check = self.promotion_check(claim_key)
        roots, spent = _term_counts(self.root_keys_for(claim_key),
                                    assoc.consumed_roots)
        return {"claim_key": claim_key,
                "standing": bool(check["eligible"]
                                 or check["already_working"]),
                "eligible": check["eligible"],
                "already_working": check["already_working"],
                "status": check["status"],
                "roots": check["roots"],
                "fresh_roots": check["fresh_roots"],
                "consumed_roots": check["consumed_roots"],
                "root_groups": roots,
                "spent_groups": spent,
                "terms_met": self._terms_met(claim_key),
                "hopfield": check["hopfield"],
                "reasons": check["reasons"]}

    def promotion_check(self, claim_key):
        """The graduation rule, with every term shown. No hidden score.

        Margin is an anti-blend veto: only a measured margin below
        threshold, or a degenerate centroid, blocks. No rival / no
        geometry is not applicable, never a trap for the first claim.
        """
        claim_key = _label(claim_key, "claim_key")
        assoc = self.associations[claim_key]
        (pairs, name_of, groups, root_names, spent_names,
         fresh) = self._standing_counts(claim_key)
        hopfield = self.hopfield_margin(claim_key)
        reasons = []
        if assoc.status == "superseded":
            reasons.append(f"superseded by {assoc.superseded_by!r}: "
                           "tombstones never graduate")
            return {"claim_key": claim_key, "eligible": False,
                    "status": assoc.status, "already_working": False,
                    "roots": sorted(root_names),
                    "fresh_roots": sorted(fresh),
                    "consumed_roots": sorted(spent_names),
                    "root_keys": [list(p) for p in sorted(pairs)],
                    "root_groups": {name: [list(p) for p in sorted(m)]
                                    for name, m in sorted(
                                        groups.items())
                                    if name in root_names},
                    "hopfield": hopfield,
                    "contradictions": dict(assoc.contradictions),
                    "reasons": reasons}
        if assoc.status == "retired":
            # The tombstone surface: the check names the ending and
            # its reason, and the claim's own doubts are NOT read
            # back as unresolved -- they stand in the audit as
            # moot-by-retirement (design sections 1 and 4).
            reasons.append(f"retired: {assoc.retired_reason}")
            return {"claim_key": claim_key, "eligible": False,
                    "status": assoc.status, "already_working": False,
                    "roots": sorted(root_names),
                    "fresh_roots": sorted(fresh),
                    "consumed_roots": sorted(spent_names),
                    "root_keys": [list(p) for p in sorted(pairs)],
                    "root_groups": {name: [list(p) for p in sorted(m)]
                                    for name, m in sorted(
                                        groups.items())
                                    if name in root_names},
                    "hopfield": hopfield,
                    "contradictions": dict(assoc.contradictions),
                    "reasons": reasons}
        for base in self._retired_bases(claim_key):
            reasons.append(
                f"support retired: {base!r} is retired: "
                f"{self.associations[base].retired_reason}")
        if assoc.status != "working" and assoc.consumed_roots and not fresh \
                and not (assoc.margin_demoted and assoc.promotions >= 1):
            reasons.append("promotion gate is consuming: the root set "
                           "was already spent; a fresh root is required "
                           "to re-graduate")
        if len(root_names) < self.min_roots:
            reasons.append(
                f"lineage roots {len(root_names)} < {self.min_roots}: "
                "copies of one origin are one witness")
        if assoc.contradictions:
            reasons.append(
                f"{len(assoc.contradictions)} unresolved contradiction(s)")
        if hopfield["margin_status"] == "degenerate_centroid":
            reasons.append("degenerate centroid: claim vectors cancel; "
                           "measured confusion, cannot graduate")
        elif hopfield["margin"] is not None and \
                hopfield["margin"] < self.margin_threshold:
            reasons.append(
                f"Hopfield margin {hopfield['margin']:.4f} < "
                f"{self.margin_threshold}: too close to rival "
                f"{hopfield['rival']!r} to graduate")
        return {"claim_key": claim_key, "eligible": not reasons,
                "status": assoc.status,
                "already_working": assoc.status == "working",
                "roots": sorted(root_names),
                "fresh_roots": sorted(fresh),
                "consumed_roots": sorted(spent_names),
                "root_keys": [list(p) for p in sorted(pairs)],
                "root_groups": {name: [list(p) for p in sorted(m)]
                                for name, m in sorted(groups.items())
                                if name in root_names},
                "hopfield": hopfield,
                "contradictions": dict(assoc.contradictions),
                "reasons": reasons}

    def _log_transition(self, kind, claim_key, actor, reason):
        version = 1 + sum(1 for e in self.transition_log
                          if e["claim_key"] == claim_key)
        self.transition_log.append(
            {"seq": len(self.transition_log) + 1, "kind": kind,
             "claim_key": claim_key, "actor": actor, "reason": reason,
             "version": version})

    def transitions(self, claim_key=None):
        """The signed transition audit, oldest first (copies).

        Every status transition since this nursery was built, with
        the actor and reason it carried -- or None / "" where it
        carried none. Automatic transitions (the margin veto) sign
        as actor=None with the mechanism named in the reason.
        """
        if claim_key is not None:
            claim_key = _label(claim_key, "claim_key")
        return [dict(e) for e in self.transition_log
                if claim_key is None or e["claim_key"] == claim_key]

    def promote(self, claim_key, *, actor=None, reason="",
                packet_hash=""):
        claim_key = _label(claim_key, "claim_key")
        actor_keys = None
        if actor is not None:
            actor_keys = _label_keys(actor, "actor")
            actor = actor_keys[1]
        if not isinstance(reason, str) or len(reason) > 10000:
            raise ValueError("reason must be a string <= 10000 chars")
        if not isinstance(packet_hash, str) or len(packet_hash) > 128:
            raise ValueError("packet_hash must be a string <= 128 chars")
        # F1 (design section 3, slice F): the gate signs as
        # dot, and dot is the only actor a packet hash may
        # ride. The name stays reserved at the caller-to-
        # label boundary in every case and fold: a dot call
        # is not a caller borrowing the name but the gate
        # itself, and it is admitted only on the gate's own
        # terms -- a well-formed packet hash, Dot's state
        # attached to this nursery, and the crossing
        # standing in Dot's admission record under that
        # hash. Anything else signing as dot, or any other
        # actor carrying a packet hash, fails here.
        is_gate = actor_keys is not None \
            and actor_keys[1] == "dot"
        if is_gate:
            if not _is_packet_hash(packet_hash):
                raise ValueError(
                    "'dot' is reserved: the gate signs under "
                    "that name only on a gate-checked "
                    "crossing, with the gate packet's hash "
                    "on the event (design section 3)")
            if self.gate_state is None:
                raise ValueError(
                    "no gate state is attached to this "
                    "nursery: the gate signs only through "
                    "Dot's own state, and no caller may "
                    "sign as dot without it (design "
                    "section 3)")
            if not self.gate_state.gate_crossing_recorded(
                    claim_key, packet_hash):
                raise ValueError(
                    "no admission record in Dot's state "
                    "stands behind this crossing under "
                    "that packet hash: dot signs only "
                    "crossings the gate has checked "
                    "(design section 3)")
        elif packet_hash:
            raise ValueError(
                "packet_hash is the gate's alone: only a "
                "dot crossing carries one (design section 3)")
        status_before = self.associations[claim_key].status
        check = self.promotion_check(claim_key)
        assoc = self.associations[claim_key]
        if assoc.status != status_before:
            # The gate was read against a claim that has since
            # changed state -- a retirement landing between the
            # read and the write is the interleaving that matters:
            # terminal wins, so the check is re-derived against
            # the state that actually stands before anything is
            # written (joint 2 race pin).
            check = self.promotion_check(claim_key)
        # Joint 3, section 1: a live candidacy closes the direct
        # road -- for every key, roots and keeper alike, and for
        # the gate (Dot.promote gets no exemption, section 3).
        # The claim exits quarantine only through the door, on a
        # verdict. A claim recorded as the exact duplicate of a
        # live candidate stands under the same closure: an open
        # road on the duplicate would be the way around the
        # arrest. The refusal rides the check, like the standing
        # gate below: eligible False, the reason named, no event.
        cand = self._live_candidacy(claim_key)
        if check["eligible"] and assoc.status != "working":
            gate_reason = None
            if cand is not None and is_gate:
                # No B1 exemption, and no verdict execution
                # either: the gate's crossing is the direct
                # road for gate-checked claims, and a live
                # candidacy closes that road for dot
                # exactly as for any key (design sections
                # 1, 3 and 8). The door's executors are the
                # standing holders of section 3; dot is
                # never one of them.
                gate_reason = (
                    "a live candidacy closes the direct "
                    "road: while an examination is open, "
                    "the claim exits quarantine only "
                    "through the door, on a verdict -- and "
                    "dot executes no verdict (joint 3, "
                    "sections 1 and 3)")
            elif cand is not None:
                gate_reason = self._execution_gate(
                    claim_key, cand, actor_keys)
            elif self._closed_by_live_candidacy(
                    claim_key) is not None:
                gate_reason = (
                    "a live candidacy closes the direct road: "
                    "while an examination is open, the claim "
                    "exits quarantine only through the door, on "
                    "a verdict (joint 3, section 1)")
            else:
                gate_reason = self._duplicate_fate(claim_key)
                if gate_reason is None:
                    gate_reason = self._own_outcome_fate(
                        claim_key)
            if gate_reason is not None:
                check = dict(check)
                check["eligible"] = False
                check["reasons"] = check["reasons"] + [
                    gate_reason]
        # Promotion requires standing (fix round 3, the house
        # call on Grok's break #4, generalized in fix round 4
        # under the same call extended one hop): promotion
        # re-roots the fence at the promotion-time roots, so it
        # is the act that converts attachment into standing --
        # and an act that mints standing requires standing to
        # perform. The promoting actor must be the keeper or a
        # BIRTH root of the claim (the first observation's
        # roots, _creation_roots): an attacher's promote() on
        # another author's claim froze her attachment into the
        # fence (Grok's round-3 breaks: the Mallory hijack and
        # Probe A, both reopened through promotion), a later
        # root holds no birth standing, and an unattributed
        # call shows no standing at all. A claim whose birth
        # minted no roots (a parents=None first observation)
        # may be promoted by the keeper alone -- and a
        # keeper-sourced parents=None birth counts as
        # keeper-born, as the round-3 gate's claim does: its
        # fence population is the keeper alone, path (c)
        # included. The gate lives in the verb, not in
        # _fence_roots: the promote event carries no actor, and
        # the transition log that does is audit beside the
        # hashed state, so replay could never recompute an
        # actor-based fence -- but a promotion the verb refused
        # writes no event, and replay never sees it. The refusal
        # rides the check, as every promotion refusal here does:
        # eligible False, the reason named, no trace written.
        if check["eligible"] and assoc.status != "working":
            birth = self._creation_roots(claim_key)
            keeper_born = birth == {KEEPER_KEYS} or (
                not birth and self._birth_source_keys(claim_key)
                == KEEPER_KEYS)
            actor_is_birth_root = actor_keys is not None and any(
                actor_keys[0] == pair[0]
                or actor_keys[1] == pair[1] for pair in birth)
            # The conflict decider is the one hand this gate
            # does not reach: an eligible grader who signed
            # neither verdict decides by executing (design
            # section 2), and the decider is by the same
            # section never a root of the claim -- the
            # standing gate would deadlock every conflict a
            # non-root decider exists to settle (slice C fix
            # round 1, Grok's break 2).
            decider = False
            if cand is not None and actor_keys is not None:
                gov = self.governing(claim_key)
                decider = gov["conflict"] and self._is_decider(
                    claim_key, cand,
                    [actor_keys[0], actor_keys[1]], gov)
            # The gate's standing is its own (F1): a dot
            # crossing admitted at the boundary above is
            # not judged by the birth-root gate, which
            # prices hands, not the gate. Every road
            # closure above still binds it.
            if not is_gate and actor != KEEPER \
                    and not actor_is_birth_root \
                    and not decider:
                check = dict(check)
                check["eligible"] = False
                if keeper_born:
                    gate_reason = (
                        "born to the keeper alone: promotion is "
                        "the keeper's act, and no other hand's "
                        "promotion re-roots its fence")
                else:
                    gate_reason = (
                        "promotion requires standing: only the "
                        "keeper or a birth root of the claim may "
                        "promote it -- promotion converts "
                        "attachment into standing, so an "
                        "attacher, a later root, or an "
                        "unattributed call promotes nothing")
                check["reasons"] = check["reasons"] + [gate_reason]
        if check["eligible"] and assoc.status != "working":
            assoc.status = "working"
            assoc.promotions += 1
            self._log_transition("promote", claim_key, actor, reason)
            # Union, never overwrite: roots carried from a
            # supersession ancestor stay spent across the chain.
            # Spent roots are key PAIRS: spending a group spends
            # every spelling that groups with it, now or later.
            assoc.consumed_roots = frozenset(
                set(assoc.consumed_roots)
                | set(self.root_keys_for(claim_key)))
            assoc.disputed_from = ""
            assoc.margin_demoted = False
            self.events.append(("promote", claim_key, actor_keys[1],
                                actor_keys[0], packet_hash))
            if cand is not None:
                cand["outcome"] = "promoted"
        return check

    def gate_flagged(self, claim_key):
        """Whether a gate flag stands on the claim (F1,
        design sections 3 and 9): a dot promotion replayed
        without Dot's admission state does not settle, and
        the claim stands flagged until the flag clears by
        verification -- excluded from active retrieval,
        ineligible as a merits-refusal citation, unable
        to settle a moot (pin 32)."""
        claim_key = _label(claim_key, "claim_key")
        assoc = self.associations.get(claim_key)
        return bool(assoc is not None and assoc.gate_flag)

    def clear_gate_flag(self, claim_key):
        """Clear a gate flag -- by verification only
        (design section 3): the promote event's packet
        hash is checked against Dot's admission record,
        and no manual override clears it. Returns True
        when a flag stood and cleared; False when no flag
        stands. Raises while Dot's state is absent here,
        or while the record holds no matching crossing:
        in both cases the flag stands."""
        claim_key = _label(claim_key, "claim_key")
        assoc = self.associations.get(claim_key)
        if assoc is None:
            raise ValueError(f"unknown claim {claim_key!r}")
        if not assoc.gate_flag:
            return False
        if self.gate_state is None:
            raise ValueError(
                "the flag clears only by verifying the "
                "packet hash against Dot's admission "
                "record, and no gate state is attached to "
                "this nursery (design section 3)")
        if not self.gate_state.gate_crossing_recorded(
                claim_key, assoc.gate_flag):
            raise ValueError(
                "Dot's admission record holds no crossing "
                "for this claim under the flagged packet "
                "hash: the flag stands (design section 3)")
        assoc.gate_flag = ""
        return True

    # -- joint 3: candidate state (Dec 26, 2026) ----------------

    def stage(self, claim_key):
        """The claim's quarantine stage: 1 arrived, 2 presented.
        Stage never moves backward (design section 1)."""
        return self.associations[claim_key].stage

    def live(self, claim_key):
        """One definition, used by the direct road, the
        duplicate rule and every pin: the claim's latest
        candidacy has no outcome (design section 1)."""
        return self._live_candidacy(claim_key) is not None

    def candidacies(self, claim_key):
        """The claim's candidacy records, oldest first (a deep
        copy; the record itself is state)."""
        import copy as _copy
        return _copy.deepcopy(self._candidacies.get(claim_key, []))

    def presentations(self):
        """Presentations per key, counted and visible -- the
        separate meter of design section 9: present() stays open
        to any key, and spam cannot run out a delay it does not
        touch."""
        return dict(self._presentations)

    def refilings(self, claim_key):
        """The claim's re-filing counts (design section 5),
        derived from its candidacy records: by filer key,
        how many of them a not-reopened ended, and the
        total. A high re-filing count is itself evidence,
        weighed at the next grading like any other."""
        by_key = {}
        failed = 0
        total = 0
        for cand in self._candidacies.get(claim_key, []):
            if "refiling" not in cand:
                continue
            total += 1
            key = cand["filer"][1]
            by_key[key] = by_key.get(key, 0) + 1
            if cand["outcome"] == "not_reopened":
                failed += 1
        return {"by_key": by_key, "failed": failed,
                "total": total}

    # -- joint 3: judgment (Dec 26, 2026) --------------------

    def verdicts(self, claim_key):
        """The claim's verdict records, in signing order (a
        deep copy; the records themselves are state)."""
        import copy as _copy
        return _copy.deepcopy(self._verdicts.get(claim_key, []))

    def _conflict_reason(self, claim_key, cand, actor_pair):
        """Why this key may not grade this candidacy, or None:
        the conflict line's record-computable rows (design
        section 2), over key equivalence -- the filer, a birth
        root of the claim, a contributor of evidence-since,
        and a birth root of any recorded duplicate are
        disqualified. The rows that rest on signed disclosure
        ride the record as disclosures, not disqualifications
        the record cannot compute."""
        if _pair_overlap(actor_pair, cand["filer"]):
            return "the filer may not grade their own filing"
        if any(_pair_overlap(actor_pair, pair)
               for pair in self._creation_roots(claim_key)):
            return "a birth root of the claim may not grade it"
        if any(_pair_overlap(actor_pair, pair)
               for pair in cand["contributors"]):
            return ("a contributor of evidence-since may not "
                    "grade the candidacy")
        for dup in cand["duplicates"]:
            if any(_pair_overlap(actor_pair, pair)
                   for pair in self._creation_roots(dup)):
                return ("a birth root of a recorded duplicate "
                        "may not grade the candidacy")
        return None

    def _verdict_stale(self, record, cand):
        """Staleness, fenced mechanically (design section 2):
        a hold stales on any evidence since signing -- the
        packet version moving is enough; a decision verdict
        stales only when relied-upon material it declared is
        gone from the packet. Arrival alone stales nothing:
        junk evidence holds no veto."""
        if record["value"] == "hold":
            return record["packet_version"] != _packet_version(
                cand["packet"])
        sources = {s[0][1] for s in cand["packet"]["sources"]}
        assocs = set(cand["packet"]["associations"])
        for kind, key in record["relied_upon"]:
            if kind == "src" and key not in sources:
                return True
            if kind == "assoc":
                # Relied-upon material must still STAND, not
                # merely still be named: the packet's
                # association list is append-only, so a claim
                # retired, superseded, disputed or demoted
                # out of working leaves its name behind --
                # and a verdict that relied on it is stale
                # (slice C fix round 1, Grok's break 7).
                assoc = self.associations.get(key)
                if key not in assocs or assoc is None \
                        or assoc.status != "working":
                    return True
        return False

    def governing(self, claim_key):
        """The verdicts that govern the claim's live candidacy:
        each grader's latest verdict stands (a grader replaces
        only their own), stale verdicts execute nothing, holds
        yield to any decision, and a promote and a refuse both
        current are a conflict for the decider (design
        section 2)."""
        import copy as _copy
        claim_key = _label(claim_key, "claim_key")
        out = {"promote": None, "refuse": None, "holds": [],
               "conflict": False, "promote_all": [],
               "refuse_all": []}
        cand = self._live_candidacy(claim_key)
        if cand is None:
            return out
        latest = []
        for r in self._verdicts.get(claim_key, []):
            if r["candidacy"] != cand["number"]:
                continue
            if r["value"] == "reopened":
                # The materiality verdict governs the pending
                # state, never the merits: it cleared the
                # re-filing's pending state when it was signed
                # and stands outside the latest-per-grader
                # replacement below (design section 5).
                continue
            for i, old in enumerate(latest):
                if _pair_overlap(old["grader"], r["grader"]):
                    latest[i] = r
                    break
            else:
                latest.append(r)
        for r in latest:
            stale = self._verdict_stale(r, cand)
            if r["value"] == "hold":
                out["holds"].append(
                    {**_copy.deepcopy(r), "stale": stale})
            elif not stale:
                # Every current signer stands on the record,
                # not only the last per value: execution and
                # the decider's chair answer to ANY hand that
                # signed a governing verdict (slice C fix
                # round 1, Grok's break 3). The single record
                # per value stays for the readers that ask
                # what governs, last signer standing.
                out[r["value"]] = _copy.deepcopy(r)
                out[r["value"] + "_all"].append(
                    _copy.deepcopy(r))
        out["conflict"] = bool(out["promote"] and out["refuse"])
        return out

    def verdict(self, claim_key, *, value, actor, reason,
                ground=None, relied_upon=()):
        """Sign a verdict on the claim's live candidacy
        (design section 2): promote, refuse on a stated
        ground, or hold. The verdict proposes; standing
        disposes -- a promote verdict by itself promotes
        nothing. The record carries the candidacy's number,
        the packet version it was signed against, the
        grader's declared relied-upon material, and the
        reason's digest; the event carries the digest alone."""
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate never grades, and "
                "no caller may sign under that name")
        if value not in ("promote", "refuse", "hold",
                         "reopened"):
            raise ValueError(f"unknown verdict value {value!r}")
        if value == "refuse" and ground not in (
                "merits", "inadmissibility"):
            raise ValueError(
                "a refuse verdict states its ground: merits or "
                "inadmissibility (design section 4)")
        if value != "refuse" and ground is not None:
            raise ValueError(
                "only a refuse verdict carries a ground")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string <= 10000 "
                "chars")
        digest = hashlib.sha256(
            _clean_reason(reason).encode("utf-8")).hexdigest()
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        actor_pair = [actor_keys[0], actor_keys[1]]
        conflict = self._conflict_reason(
            claim_key, cand, actor_pair)
        if conflict is not None:
            raise ValueError(conflict)
        # A re-filing's materiality is judged before any other
        # business (design section 5): while it stands open,
        # the materiality verdict is the candidacy's only
        # verdict, and its seat is barred to the hand that
        # signed the refusal (or the mooting) it answers.
        pending = cand.get("materiality") == "pending"
        if value == "reopened":
            if not pending:
                raise ValueError(
                    "reopened is a verdict on a re-filing "
                    "whose materiality stands open, and no "
                    "re-filing stands open on this candidacy "
                    "(design section 5)")
            refiling = cand["refiling"]
            prior = self._candidacies[refiling["prior_claim"]][
                refiling["prior_candidacy"] - 1]
            barred = prior["refusal"]["grader"] \
                if refiling["addressee"] == "refusal" \
                else prior["moot"]["actor"]
            if _pair_overlap(actor_pair, barred):
                raise ValueError(
                    "the hand that refused it may not judge "
                    "whether it reopens: the materiality seat "
                    "belongs to a fresh grader (design "
                    "section 5)")
        elif pending:
            raise ValueError(
                "a re-filing's materiality is judged before "
                "any other business: the materiality verdict "
                "is this candidacy's first act (design "
                "section 5)")
        if actor_keys[1] == KEEPER:
            roots = self._creation_roots(claim_key)
            groups = []
            for pair in roots:
                if not any(_pair_overlap(pair, g) for g in groups):
                    groups.append(pair)
            if len(groups) == 1 and _pair_overlap(
                    cand["filer"], groups[0]):
                raise ValueError(
                    "the keeper does not grade a claim filed "
                    "by its sole root: no one would be left to "
                    "execute a refusal (design section 3)")
            if value in ("promote", "refuse"):
                gov = self.governing(claim_key)
                other = gov["refuse" if value == "promote"
                            else "promote"]
                if other is not None:
                    raise ValueError(
                        "the keeper may not sign a verdict "
                        "that creates a conflict the keeper "
                        "would then judge (design section 2)")
        if not isinstance(relied_upon, (list, tuple)):
            raise ValueError(
                "relied_upon names packet material by "
                "('src', source) or ('assoc', claim) pairs")
        refs = []
        packet_sources = {s[0][1]
                          for s in cand["packet"]["sources"]}
        packet_assocs = set(cand["packet"]["associations"])
        for ref in relied_upon:
            if not isinstance(ref, (list, tuple)) \
                    or len(ref) != 2 or ref[0] not in (
                        "src", "assoc") \
                    or not isinstance(ref[1], str):
                raise ValueError(
                    "relied_upon names packet material by "
                    "('src', source) or ('assoc', claim) pairs")
            # Canonical, and present: a ref the fold would
            # rewrite, or one naming material the packet
            # does not carry, would mint a verdict stale
            # from birth and hide the fact in the record
            # (slice C fix round 1, Grok's break 8).
            canon = _label(ref[1], "source_id"
                           if ref[0] == "src" else "claim_key")
            if ref[0] == "src" and canon not in packet_sources:
                raise ValueError(
                    "relied_upon names a source the packet "
                    f"does not carry: {ref[1]!r}")
            if ref[0] == "assoc" and canon not in packet_assocs:
                raise ValueError(
                    "relied_upon names an association the "
                    f"packet does not carry: {ref[1]!r}")
            refs.append([ref[0], canon])
        record = {
            "candidacy": cand["number"], "value": value,
            "ground": ground, "grader": actor_pair,
            "reason_digest": digest,
            "packet_version": _packet_version(cand["packet"]),
            "relied_upon": refs}
        self._verdicts.setdefault(claim_key, []).append(record)
        self.events.append(("verdict", claim_key, value,
                            actor_keys[1], actor_keys[0], digest))
        if value == "reopened":
            cand["materiality"] = "reopened"
        import copy as _copy
        return _copy.deepcopy(record)

    def moot(self, claim_key, *, settler, relation, actor,
             executor=None, reason):
        """Mark the claim's live candidacy moot (design
        section 6): a promoted, standing, association-linked
        claim settles the same point, for the candidate's
        point or against it. Mooting is a signed judgment
        act, never automatic. For takes one key -- a birth
        root of the claim, the keeper, or the candidacy's
        grader; never the filer (the bars win over the
        permissions), never a rival, never dot. Against
        matches refusal's shape: an eligible grader signs,
        a distinct standing holder executes, and it cites
        as refusal cites -- the settler, and the second
        best-proven bearing claim where two bear."""
        claim_key = _label(claim_key, "claim_key")
        settler = _label(settler, "settler")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: dot marks no moot, and no "
                "caller may sign under that name")
        if relation not in ("for", "against"):
            raise ValueError(
                "a moot states its relation: for or against")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string <= 10000 "
                "chars")
        digest = hashlib.sha256(
            _clean_reason(reason).encode("utf-8")).hexdigest()
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        if cand.get("materiality") == "pending":
            raise ValueError(
                "a re-filing's materiality is judged before "
                "any mooting: the materiality verdict is "
                "this candidacy's first act (design "
                "section 5)")
        if settler not in self.associations or \
                self.associations[settler].status != "working":
            raise ValueError(
                "the settler must be a standing (promoted) "
                "claim")
        if self.associations[settler].gate_flag:
            raise ValueError(
                "a gate-flagged claim cannot settle a "
                "moot: its dot promotion has not settled, "
                "and an unsettled claim settles nothing "
                "(design section 3, pin 32)")
        if settler not in cand["packet"]["associations"]:
            raise ValueError(
                "the settler must be association-linked to "
                "the candidate on its packet")
        actor_pair = [actor_keys[0], actor_keys[1]]
        if _pair_overlap(actor_pair, cand["filer"]):
            raise ValueError(
                "the filer may not moot their own candidate: "
                "the bars win over the permissions (design "
                "section 6)")
        if relation == "for":
            if executor is not None:
                raise ValueError(
                    "mooting for takes one key: no executor "
                    "stands beside the mooter")
            gov = self.governing(claim_key)
            grader_pairs = [rec["grader"]
                            for k in ("promote_all",
                                      "refuse_all")
                            for rec in gov[k]]
            if not (actor_keys[1] == KEEPER
                    or any(_pair_overlap(actor_pair, pair)
                           for pair in self._creation_roots(
                               claim_key))
                    or any(_pair_overlap(actor_pair, g)
                           for g in grader_pairs)):
                raise ValueError(
                    "mooting for belongs to a birth root of "
                    "the claim, the keeper, or the candidacy's "
                    "grader (design section 6)")
            executor_pair = actor_pair
            citations = [settler]
            one_claim = False
        else:
            conflict = self._conflict_reason(
                claim_key, cand, actor_pair)
            if conflict is not None:
                raise ValueError(
                    "mooting against is signed by an eligible "
                    f"grader: {conflict}")
            if executor is None:
                raise ValueError(
                    "mooting against takes two keys: a grader "
                    "signs and a distinct standing holder "
                    "executes (design section 6)")
            executor_keys = _label_keys(executor, "executor")
            if executor_keys[1] == "dot":
                raise ValueError(
                    "'dot' is reserved: dot executes no moot")
            executor_pair = [executor_keys[0],
                             executor_keys[1]]
            if _pair_overlap(executor_pair, actor_pair) or \
                    _pair_overlap(executor_pair, cand["filer"]):
                raise ValueError(
                    "the executor stands distinct from the "
                    "signing grader and the filer (design "
                    "section 6)")
            if not (executor_keys[1] == KEEPER
                    or any(_pair_overlap(executor_pair, pair)
                           for pair in self._creation_roots(
                               claim_key))):
                raise ValueError(
                    "the executor of a mooting-against is a "
                    "standing holder: a birth root of the "
                    "claim or the keeper (design section 6)")
            bearing = [k for k in cand["packet"]["associations"]
                       if k != settler
                       and k in self.associations
                       and self.associations[k].status
                       == "working"
                       and not self.associations[k].gate_flag]
            bearing.sort(key=lambda k: (
                -self.associations[k].promotions, k))
            citations = [settler] + bearing[:1]
            one_claim = len(citations) == 1
        record = {"settler": settler, "relation": relation,
                  "actor": actor_pair,
                  "executor": executor_pair,
                  "citations": citations,
                  "one_claim": one_claim,
                  "reason_digest": digest}
        cand["outcome"] = "mooted"
        cand["moot"] = record
        self.events.append(("moot", claim_key, settler,
                            relation, actor_keys[1],
                            actor_keys[0], digest))
        import copy as _copy
        return {"moot": _copy.deepcopy(record)}

    # -- joint 3: lapse by events (Dec 26, 2026) --------------

    def _root_groups(self, claim_key):
        """The claim's birth-root groups (design section
        6): the creation roots -- the first observation's
        roots, the set every act in this joint reads as
        the birth roots -- grouped by key equivalence, so
        one identity's pairs and bridge spellings count
        as one root. A keeper-born claim whose birth
        minted no roots of its own (a parents=None birth
        the keeper sourced) counts the keeper as its
        single root, as the keeper-born exception counts
        it everywhere else in the joint."""
        pairs = self._creation_roots(claim_key)
        if pairs:
            _names, groups = _group_pairs(pairs)
            return groups
        if self._keeper_only_roots(claim_key):
            return {KEEPER: frozenset({KEEPER_KEYS})}
        return {}

    def withdraw(self, claim_key, *, actor, reason):
        """Withdraw the claim's live candidacy (design
        sections 1 and 6): by a birth root, actor and
        reason on the event, the reason's text on the
        candidacy's record and its digest on the event.
        One root of many withdrawing records that root's
        withdrawal and the candidacy stands on the
        remaining roots; when the last root withdraws the
        candidacy ends -- outcome "withdrawn" -- and does
        not fall through to the empty-roots keeper gate.
        Withdrawal is never recorded as a refusal. A
        root's withdrawal is from the candidacy, not from
        the claim: its standing on the claim is unchanged.
        While a re-filing's materiality stands open the
        materiality verdict is the candidacy's first act,
        and withdrawal waits with every other act."""
        import copy as _copy
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: dot withdraws nothing, "
                "and no caller may sign under that name")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string "
                "<= 10000 chars")
        cleaned = _clean_reason(reason)
        digest = hashlib.sha256(
            cleaned.encode("utf-8")).hexdigest()
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        if cand.get("materiality") == "pending":
            raise ValueError(
                "a re-filing's materiality is judged before "
                "any withdrawal: the materiality verdict "
                "is this candidacy's first act (design "
                "section 5)")
        groups = self._root_groups(claim_key)
        actor_pair = [actor_keys[0], actor_keys[1]]
        mine = None
        for members in groups.values():
            if any(_pair_overlap(actor_pair, list(p))
                   for p in members):
                mine = members
                break
        if mine is None:
            raise ValueError(
                "only a birth root of the claim may "
                "withdraw its candidacy (design section 6)")
        done = cand.get("withdrawals") or []
        if any(any(_pair_overlap(w["actor"], list(p))
                   for p in mine) for w in done):
            raise ValueError(
                "this root has already withdrawn from "
                "the candidacy")
        record = {"actor": actor_pair, "reason": cleaned,
                  "reason_digest": digest}
        cand.setdefault("withdrawals", []).append(record)
        self.events.append(("withdraw", claim_key,
                            actor_keys[1], actor_keys[0],
                            digest))
        ended = all(
            any(any(_pair_overlap(w["actor"], list(p))
                    for p in members)
                for w in cand["withdrawals"])
            for members in groups.values())
        if ended:
            cand["outcome"] = "withdrawn"
        return {"withdrawal": _copy.deepcopy(record),
                "ended": ended,
                "candidacy": cand["number"]}

    def withdraw_duplicate(self, original_key, duplicate_key,
                           *, actor, reason):
        """The duplicate exit (design section 2, slice F):
        before any promote or refuse verdict is signed on
        the live candidacy, a PRIOR duplicate's last root
        may withdraw the duplicate, ending its merged
        state and returning its direct road to where it
        stood before the candidacy opened, subject to its
        own earlier closures. The withdrawal rides the
        withdraw kind, naming the duplicate; its records
        ride the candidacy it exits from. One root of
        many records its withdrawal and the merged state
        stands; the exit lands at the last root, as a
        candidacy's withdrawal does. The proviso: no root
        of the duplicate may be a root or the filer of
        the live candidacy -- a root shared with the live
        claim exits only by B1's own terms, withdrawing
        the candidacy itself, last root and all. A late
        copy (born after the presentation; birth-order
        ties bind as late) has no exit: it inherits.
        Withdrawal of a duplicate never touches the
        original: its candidacy, its road and its roots
        are exactly as they stood."""
        import copy as _copy
        original_key = _label(original_key, "claim_key")
        duplicate_key = _label(duplicate_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: dot withdraws nothing, "
                "and no caller may sign under that name")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string "
                "<= 10000 chars")
        cleaned = _clean_reason(reason)
        digest = hashlib.sha256(
            cleaned.encode("utf-8")).hexdigest()
        if original_key not in self.associations \
                or duplicate_key not in self.associations:
            raise ValueError(
                "both the candidacy's claim and the "
                "duplicate must be known claims")
        cand = self._live_candidacy(original_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on the original "
                "claim: there is no merged state to exit")
        if cand.get("materiality") == "pending":
            raise ValueError(
                "a re-filing's materiality is judged before "
                "any withdrawal: the materiality verdict "
                "is this candidacy's first act (design "
                "section 5)")
        if duplicate_key not in cand["duplicates"]:
            raise ValueError(
                "this claim does not stand recorded as a "
                "duplicate of the live candidacy: there "
                "is no merged state for it to exit")
        if self._live_candidacy(duplicate_key) is not None:
            raise ValueError(
                "the duplicate stands under its own live "
                "candidacy, not under this merged state")
        opened = self._candidacy_open_index(
            original_key, cand["number"])
        first_obs = next(
            (i for i, e in enumerate(self.events)
             if e[0] == "observe" and e[2] == duplicate_key),
            None)
        if first_obs is None or opened is None \
                or first_obs >= opened:
            raise ValueError(
                "a late copy has no exit: the exit belongs "
                "to a prior duplicate, born before the "
                "presentation (design section 2)")
        if any(rec["candidacy"] == cand["number"]
               and rec["value"] in ("promote", "refuse")
               for rec in self._verdicts.get(
                   original_key, [])):
            raise ValueError(
                "a promote or refuse verdict stands "
                "signed on this candidacy: the exit lives "
                "only before any such verdict is signed "
                "(design section 2)")
        groups = self._root_groups(duplicate_key)
        actor_pair = [actor_keys[0], actor_keys[1]]
        mine = None
        for members in groups.values():
            if any(_pair_overlap(actor_pair, list(p))
                   for p in members):
                mine = members
                break
        if mine is None:
            raise ValueError(
                "only a birth root of the duplicate may "
                "withdraw it (design section 2)")
        # The proviso: no root of the duplicate is a root
        # or the filer of the live candidacy. The original's
        # roots are read by _root_groups -- the keeper-born
        # exception included, as replay_root_groups reads
        # them: a keeper-born parents=None host minted no
        # creation roots, yet the keeper counts as its root,
        # and a duplicate rooted in the keeper is barred
        # here exactly as replay bars it (slice F fix
        # round 1, Grok's proviso break).
        orig_groups = self._root_groups(original_key)
        shared = [cand["filer"]] + [
            list(p) for members in orig_groups.values()
            for p in members]
        if any(_pair_overlap(list(p), s)
               for members in groups.values()
               for p in members for s in shared):
            raise ValueError(
                "a root of this duplicate is a root or "
                "the filer of the live candidacy: a root "
                "shared with the live claim exits only "
                "by B1's own terms -- withdrawing the "
                "candidacy itself, last root and all "
                "(design sections 1 and 2)")
        done = [x for x in cand.get("exits", [])
                if x["duplicate"] == duplicate_key]
        if any(any(_pair_overlap(w["actor"], list(p))
                   for p in mine) for w in done):
            raise ValueError(
                "this root has already withdrawn from "
                "the duplicate's merged state")
        record = {"duplicate": duplicate_key,
                  "actor": actor_pair, "reason": cleaned,
                  "reason_digest": digest}
        cand.setdefault("exits", []).append(record)
        self.events.append(("withdraw", duplicate_key,
                            actor_keys[1], actor_keys[0],
                            digest))
        done = [x for x in cand["exits"]
                if x["duplicate"] == duplicate_key]
        exited = bool(groups) and all(
            any(any(_pair_overlap(w["actor"], list(p))
                    for p in members)
                for w in done)
            for members in groups.values())
        if exited:
            cand["duplicates"].remove(duplicate_key)
            cand.setdefault("exited", []).append(
                duplicate_key)
        return {"withdrawal": _copy.deepcopy(record),
                "exited": exited,
                "candidacy": cand["number"]}

    def _withdrawal_closed(self, claim_key, cand):
        """Whether this withdrawn candidacy leaves the
        direct road closed (design sections 1, 5 and 6):
        a promote or refuse verdict was signed on it --
        a hold alone does not lock the exit -- or the
        candidacy answered an outcome that had closed
        the road itself, a refusal or a mooting, or a
        withdrawal that left it closed. A road closed by
        an earlier candidacy is not reopened by
        withdrawing a later one."""
        for rec in self._verdicts.get(claim_key, []):
            if rec["candidacy"] == cand["number"] \
                    and rec["value"] in ("promote", "refuse"):
                return True
        ref = cand.get("refiling")
        if ref is not None:
            prior = self._candidacies[ref["prior_claim"]][
                ref["prior_candidacy"] - 1]
            if prior["outcome"] in ("refused", "mooted"):
                # A discharged re-filing (Amendment 8,
                # ruling (ii) with condition 1) does not
                # leave the road closed by the refusal it
                # answered: that refusal is no longer
                # inherited. Its own closures -- a decision
                # verdict signed on it, above -- stand.
                return cand.get("materiality") != "discharged"
            if prior["outcome"] == "withdrawn":
                return self._withdrawal_closed(
                    ref["prior_claim"], prior)
        return False

    # -- joint 3: refusal and re-filing (Dec 26, 2026) --------

    _MECHANICS_CHECKS = ("containment", "fidelity",
                          "duplicate", "witness")

    def record_mechanics(self, claim_key, *, check, result,
                         actor, code, canon,
                         source_version=None, location=None,
                         source=None, quote=None):
        """Record a mechanics result on the live candidacy's
        packet (design sections 2 and 4): a signed checker
        line -- the check kind, its result, the checker's
        key pair, the checking code's identity and the fold
        canon it ran under. The line is packet material, not
        an event: section 9's kinds carry no mechanics kind,
        and the packet precedent carries it, fault-checked
        like the packet itself. A later line for the same
        check supersedes an earlier one; an inadmissibility
        refusal's grounds are read from the latest line per
        check when the refusal executes. A line is
        evidence-since like any packet material: it stales
        holds.

        The anchor receipt (design section 2; Amendment 8
        fix round 5): a source check's line may carry the
        source's version and where the quote was found
        (source_version, location -- the receipt's other
        two parts are the packet's source identity and
        the line's canon). The recording rule, decided
        with the round: the two fields travel together,
        ride only on a source check's line (containment
        or fidelity), and are REQUIRED on a passing
        source check -- a pass is the only line that can
        end an inheritance, and it must carry the whole
        receipt at the moment it is recorded. A fail or
        a could-not-run may carry them or not: a fail is
        a finding read off the packet it rests on, and a
        could-not-run may have no location because the
        source could not be reached. The discharge
        judges enforce the same rule from the other
        side: a pass line lacking the receipt ends
        nothing (_pass_line_counts). And a pair of
        pass lines ends something together only as
        ONE joint pass (fix round 6, _joint_pass_at):
        both recorded by independent hands, and both
        standing on the same anchor -- the same
        source_version and the same location. A pass
        recorded under a different receipt is
        evidence, honestly kept on the packet; it
        simply does not combine with a pass recorded
        under another source's.

        The receipt completed (fix round 7, Claude's
        whole rule: both passes checked the same quote,
        in the same version of the same source, at the
        same place, and that quote and source are on
        the packet): a source check's line may also
        name the source it ran on (source, and quote
        where the source stands on the packet under
        more than one), and on a passing source check
        the source is REQUIRED -- the identity is part
        of the receipt a pass must carry whole. The
        name is CHECKED, not merely stored: it is
        resolved against the packet's own source
        entries under the key equivalence (the (full,
        bare) fold canon), so two spellings of one
        source name the same source, and a name that
        matches no entry the packet carries is refused
        at this door -- a freely typed identity would
        be another label, not a binding. What the line
        carries is the PACKET's identity pair and the
        PACKET's quote (source_id, quote), copied from
        the entry itself, never the caller's spelling:
        the anchor (_pass_anchor) then binds source,
        quote, version and location as one, and every
        discharge judge reads it through the one
        shared core (_joint_pass_at). A line written
        before this round carries no identity and
        counts toward no discharge, exactly as a
        receipt-less line has counted since round 5."""
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate checks nothing, "
                "and no caller may sign under that name")
        if check not in self._MECHANICS_CHECKS:
            raise ValueError(
                "a mechanics line names its check: "
                "containment, fidelity, duplicate or witness "
                "(design section 2)")
        if result not in ("pass", "fail", "could-not-run"):
            raise ValueError(
                "a mechanics result is pass, fail or "
                "could-not-run (design section 2)")
        for name, value in (("code", code), ("canon", canon)):
            if not _identity_has_substance(value) \
                    or len(value) > 128:
                raise ValueError(
                    f"a mechanics line carries its {name} "
                    "identity: a string of real characters "
                    "<= 128 chars -- control and format "
                    "characters alone name nothing")
        if (source_version is None) != (location is None):
            raise ValueError(
                "the anchor receipt's two fields travel "
                "together: a source's version and where "
                "the quote was found, both or neither "
                "(design section 2)")
        if source_version is not None:
            if check not in self._SOURCE_CHECKS:
                raise ValueError(
                    "an anchor receipt rides only on a "
                    "source check's line: containment or "
                    "fidelity (design section 2)")
            if not _identity_has_substance(source_version) \
                    or len(source_version) > 128:
                raise ValueError(
                    "a mechanics line carries its source "
                    "version: a string of real characters "
                    "<= 128 chars -- control and format "
                    "characters alone name nothing")
            if not _identity_has_substance(location) \
                    or len(location) > 512:
                raise ValueError(
                    "a mechanics line carries where the "
                    "quote was found: a string of real "
                    "characters <= 512 chars -- control "
                    "and format characters alone name "
                    "nothing")
        if source is not None or quote is not None:
            if check not in self._SOURCE_CHECKS:
                raise ValueError(
                    "a source identity rides only on a "
                    "source check's line: containment or "
                    "fidelity (design section 2)")
            if source is None:
                raise ValueError(
                    "a quote names nothing without the "
                    "source it was checked in: name the "
                    "source the check ran on (design "
                    "section 2)")
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        if check in self._SOURCE_CHECKS \
                and result == "pass" \
                and source_version is None:
            raise ValueError(
                "a passing source check carries its "
                "anchor receipt: the source's version "
                "and where the quote was found (design "
                "section 2) -- a pass without the "
                "receipt ends nothing, so it is not "
                "recorded as one")
        if check in self._SOURCE_CHECKS \
                and result == "pass" \
                and source is None:
            raise ValueError(
                "a passing source check carries its "
                "source identity: the source the check "
                "ran on, as the packet carries it "
                "(design section 2) -- a pass without "
                "the identity ends nothing, so it is "
                "not recorded as one")
        bound = None
        if source is not None:
            source_keys = _label_keys(source, "source_id")
            entries = [e for e in cand["packet"]["sources"]
                       if _pair_overlap(
                           list(source_keys), list(e[0]))]
            if not entries:
                raise ValueError(
                    "the source the check names is not "
                    "on the packet: a mechanics line "
                    "attests a source the filing itself "
                    "carries, under the key equivalence "
                    "-- two spellings of one source "
                    "match, a source the packet does "
                    "not carry is refused (design "
                    "section 2)")
            if quote is not None:
                entries = [e for e in entries
                           if e[1] == quote]
                if not entries:
                    raise ValueError(
                        "the packet carries no such "
                        "quote for the named source: the "
                        "quote a line attests is one the "
                        "filing itself carries (design "
                        "section 2)")
            if len({tuple(e[0]) for e in entries}) > 1:
                raise ValueError(
                    "the name the check gives matches "
                    "more than one source on the packet "
                    "under the key equivalence: name the "
                    "source exactly as the packet "
                    "carries it (design section 2)")
            if quote is None and len(entries) > 1:
                raise ValueError(
                    "the source stands on the packet "
                    "under more than one quote: name "
                    "the quote the check ran on (design "
                    "section 2)")
            bound = entries[0]
        line = {"check": check, "result": result,
                "checker": [actor_keys[0], actor_keys[1]],
                "code": code, "canon": canon}
        if source_version is not None:
            line["source_version"] = source_version
            line["location"] = location
        if bound is not None:
            line["source_id"] = [bound[0][0], bound[0][1]]
            line["quote"] = bound[1]
        cand["packet"]["mechanics"].append(line)
        if cand.get("materiality") == "pending" \
                and (cand.get("refiling") or {}).get(
                    "prior_claim") != claim_key \
                and self._refiling_refusal_ground(cand) \
                == "inadmissibility" \
                and self._packet_pass_independent(
                    claim_key, cand):
            # Amendment 8, the section-5 road (Patrick's
            # ruling (ii) with Claude's condition 1,
            # Dec 27, 2026): the re-filing's own
            # independent pass discharges its materiality
            # -- the refusal it answers is no longer
            # inherited, and no grader's reopened verdict
            # is required. The discharge is recorded as
            # it completes, a fact of this moment, as a
            # reopened verdict is a fact of its signing;
            # a later line does not unwrite it. Scoped to
            # the ruling: the answered refusal is another
            # claim's (the twin's) -- a re-filing against
            # the claim's OWN refusal keeps the grader's
            # seat whatever its packet carries (reading
            # 8 in AMENDMENT-8-NOTES.md).
            cand["materiality"] = "discharged"
            # The receipt (receipted-event slice,
            # Dec 28, 2026): the discharge is recorded
            # as its own receipted event at the moment
            # it completes, by this door and no other --
            # replay verifies the receipt instead of
            # reconstructing this moment from the
            # candidacy's lifetime (_discharge_receipt).
            self._discharge_receipt(claim_key, cand)
        import copy as _copy
        return _copy.deepcopy(line)

    # The checks that read a source: a source-gone flag's
    # evidence is one of these, run by mechanics on the
    # named source (design section 6).
    _SOURCE_CHECKS = ("containment", "fidelity")

    def flag_source(self, claim_key, *, source, actor,
                    check, result, code, canon):
        """Set a source-gone flag -- or its counter-flag --
        on a source of the live candidacy's packet (design
        section 6). A flag is not a status and not a lapse:
        any peer who finds a candidate's source dead may
        set it, with the failed check as its evidence --
        a mechanics check, containment or fidelity, that
        could not run on that source. A counter-flag
        stands on the same terms: a successful re-check,
        result "pass", and the latest flag per source
        governs which stands. A "fail" result is refused
        as flag evidence: a fail is a finding about the
        quote, never evidence the source is gone -- a
        dead source fails nothing, it flags. The flag is
        packet material, like a mechanics line: it stales
        a hold, as any new evidence does, and it never
        stales a promote or refuse verdict by arriving;
        its teeth are the execution wait of section 6,
        computed by _source_wait."""
        import copy as _copy
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate flags nothing, "
                "and no caller may sign under that name")
        if check not in self._SOURCE_CHECKS:
            raise ValueError(
                "a source-gone flag carries a check that "
                "reads the source: containment or fidelity "
                "(design section 6)")
        if result not in ("could-not-run", "pass"):
            raise ValueError(
                "a source-gone flag's evidence is a check "
                "that could not run on the source; a "
                "counter-flag's is a successful re-check "
                "-- a fail is a finding about the quote, "
                "never evidence the source is gone "
                "(design section 6)")
        for name, value in (("code", code),
                            ("canon", canon)):
            if not _identity_has_substance(value) \
                    or len(value) > 128:
                raise ValueError(
                    f"a source-gone flag carries its "
                    f"{name} identity: a string of real "
                    "characters <= 128 chars -- control "
                    "and format characters alone name "
                    "nothing")
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        source_keys = _label_keys(source, "source")
        entry = None
        for s in cand["packet"]["sources"]:
            if _pair_overlap(list(source_keys), list(s[0])):
                entry = s
                break
        if entry is None:
            raise ValueError(
                "the flag names a source the packet does "
                f"not carry: {source!r}")
        record = {"source": list(entry[0]),
                  "actor": [actor_keys[0], actor_keys[1]],
                  "check": check, "result": result,
                  "code": code, "canon": canon}
        cand["packet"]["source_flags"].append(record)
        return {"flag": _copy.deepcopy(record)}

    def _source_wait(self, claim_key, cand, verdict_rec):
        """The source-gone execution wait (design section
        6), as a refusal reason, or None: where a source
        a signed verdict relied upon stands flagged gone
        on a mechanics failed check under a flag the
        verdict did not sign over, execution waits for
        re-signing or a successful re-check. The wait
        binds to the flag state the verdict saw, not to
        raw packet-version equality (design reading 5
        as revised in slice E fix round 1, on Grok's
        flag): a verdict re-signed over the flagged
        packet is not re-waited by later packet growth
        that leaves the flag state it saw unchanged,
        and a new flag on relied-upon material re-arms
        the wait. The computation is _wait_over_gone's,
        shared with replay."""
        if verdict_rec is None:
            return None
        if _wait_over_gone(cand["packet"], verdict_rec):
            return ("a source this verdict relied "
                    "upon stands flagged gone on a "
                    "mechanics failed check: execution "
                    "waits for re-signing against the "
                    "current packet, or a successful "
                    "re-check (joint 3, section 6)")
        return None

    def refuse(self, claim_key, *, actor):
        """Execute a governing refuse verdict (design
        section 4): refusal is an act of standing, its own
        verb and its own event kind -- never a verdict. The
        executor is a standing holder distinct from the
        verdict's grader and from the filer (the keeper-born
        exception of section 3 aside), and never a birth
        root of a claim the refusal cites. The grounds are
        recomputed at execution: a merits refusal cites the
        two best-proven bearing standing claims as they
        stand now, snapshotted onto the permanent record;
        an empty shelf fails with a named error, the attempt
        recorded as a note, and the candidate stands
        unproven, not refused. An inadmissibility refusal
        rests only on a containment or a fidelity fail on
        the packet's latest mechanics lines. An exact
        duplicate of a standing claim is never refused --
        it is mooted-for, and that timing is refuse() time:
        mooting is a signed act, never automatic, and at
        present() time no grader stands yet."""
        import copy as _copy
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate executes no "
                "refusal, and no caller may sign under that "
                "name")
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        if cand.get("materiality") == "pending":
            raise ValueError(
                "a re-filing's materiality is judged before "
                "any refusal: the materiality verdict is "
                "this candidacy's first act (design "
                "section 5)")
        gov = self.governing(claim_key)
        verdict_rec = gov["refuse"]
        if verdict_rec is None:
            raise ValueError(
                "no governing refuse verdict stands on this "
                "candidacy: execution follows a verdict, "
                "never precedes one (design section 4)")
        twin = self._standing_twin(claim_key)
        if twin is not None:
            raise ValueError(
                f"an exact duplicate of a standing claim "
                f"({twin}) is never refused: the Castle "
                f"already believes it, and the candidacy is "
                f"mooted-for (design section 4)")
        ground = verdict_rec["ground"]
        # The grounds are computed first and raised last:
        # executor authority is enforced BEFORE anything
        # is written -- an unauthorized hand's attempt
        # leaves no note on the record (slice D fix round
        # 1, Grok's break 5).
        if ground == "merits":
            citations = self._shelf(cand)
            mechanics_lines = []
        else:
            latest = {}
            for line in cand["packet"]["mechanics"]:
                latest[line["check"]] = line
            mechanics_lines = [
                _copy.deepcopy(latest[k])
                for k in ("containment", "fidelity")
                if latest.get(k, {}).get("result") == "fail"]
            citations = []
        executor_pair = [actor_keys[0], actor_keys[1]]
        if gov["conflict"]:
            if not self._is_decider(claim_key, cand,
                                    executor_pair, gov):
                raise ValueError(
                    "promote and refuse verdicts both stand "
                    "on this candidacy: execution belongs to "
                    "the decider, and no one else walks "
                    "either verdict through the door (joint "
                    "3, section 2)")
        else:
            if any(_pair_overlap(executor_pair, rec["grader"])
                   for rec in gov["refuse_all"]):
                raise ValueError(
                    "a grader may not execute a verdict they "
                    "signed: the verdict proposes, a distinct "
                    "standing holder disposes (joint 3, "
                    "section 3)")
            birth = self._creation_roots(claim_key)
            if actor_keys[1] != KEEPER and not any(
                    actor_keys[0] == pair[0]
                    or actor_keys[1] == pair[1]
                    for pair in birth):
                raise ValueError(
                    "execution belongs to a standing holder: "
                    "a birth root of the claim or the keeper "
                    "(design section 4)")
            if _pair_overlap(executor_pair, cand["filer"]) \
                    and not (actor_keys[1] == KEEPER
                             and self._keeper_only_roots(
                                 claim_key)):
                raise ValueError(
                    "the filer may not execute a refusal on "
                    "their own filing: filer, grader and "
                    "executor stand pairwise distinct "
                    "(design section 4)")
        for cited in citations:
            if any(_pair_overlap(executor_pair, pair)
                   for pair in self._creation_roots(
                       cited["claim"])):
                raise ValueError(
                    "a birth root of a claim the refusal "
                    "cites may not execute it: the refusal "
                    "would rest on the executor's own claim "
                    "(design section 4)")
        # The source-gone wait (design section 6):
        # authority stands, and still the execution waits
        # if a source the verdict relied upon has died
        # since it was signed -- before any ground is
        # computed into the record and before the empty
        # shelf can write its note.
        wait = self._source_wait(claim_key, cand,
                                 verdict_rec)
        if wait is not None:
            raise ValueError(wait)
        # Authority stands; only now do the grounds
        # speak -- and the empty shelf writes its note.
        if ground == "merits" and not citations:
            cand.setdefault("notes", []).append({
                "kind": "refusal_attempt", "ground": ground,
                "actor": [actor_keys[0], actor_keys[1]],
                "grader": list(verdict_rec["grader"]),
                "reason_digest":
                    verdict_rec["reason_digest"],
                "packet_version": _packet_version(
                    cand["packet"])})
            raise ValueError(
                "empty shelf: no bearing claim stands "
                "working on this packet, so no merits "
                "refusal can execute -- the candidate "
                "stands unproven, not refused, and the "
                "attempt is noted on its record (design "
                "section 4)")
        if ground != "merits" and not mechanics_lines:
            raise ValueError(
                "no mechanics fail stands on the packet: "
                "an inadmissibility refusal rests only "
                "on a containment or a fidelity fail "
                "among the packet's latest mechanics "
                "lines (design section 4)")
        record = {
            "ground": ground,
            "grader": list(verdict_rec["grader"]),
            "executor": executor_pair,
            "citations": citations,
            "one_claim": len(citations) == 1,
            "mechanics": mechanics_lines,
            "reason_digest": verdict_rec["reason_digest"],
            "packet_version": _packet_version(cand["packet"])}
        cand["outcome"] = "refused"
        cand["refusal"] = record
        self.events.append(("refuse", claim_key, ground,
                            actor_keys[1], actor_keys[0],
                            verdict_rec["reason_digest"]))
        return {"refusal": _copy.deepcopy(record)}

    def not_reopened(self, claim_key, *, actor, reason):
        """Rule that a re-filing does not reopen (design
        section 5): its own verb and its own event kind,
        not a verdict value -- the materiality question is
        the candidacy's whole business while it stands, and
        the ruling ends it. The prior refusal stands
        untouched; this candidacy's not-reopened outcome is
        what the next re-filing's baseline reads. The seat
        follows the conflict line, and the hand that signed
        the refusal (or the mooting) is barred from it, as
        from the reopened verdict."""
        import copy as _copy
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate rules on no "
                "materiality, and no caller may sign under "
                "that name")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string <= 10000 "
                "chars")
        digest = hashlib.sha256(
            _clean_reason(reason).encode("utf-8")).hexdigest()
        if claim_key not in self.associations:
            raise ValueError(f"unknown claim {claim_key!r}")
        cand = self._live_candidacy(claim_key)
        if cand is None:
            raise ValueError(
                "no live candidacy stands on this claim")
        if cand.get("materiality") != "pending":
            raise ValueError(
                "no materiality question stands open on "
                "this candidacy: not reopened rules only on "
                "a re-filing (design section 5)")
        actor_pair = [actor_keys[0], actor_keys[1]]
        conflict = self._conflict_reason(
            claim_key, cand, actor_pair)
        if conflict is not None:
            raise ValueError(conflict)
        refiling = cand["refiling"]
        prior = self._candidacies[refiling["prior_claim"]][
            refiling["prior_candidacy"] - 1]
        barred = prior["refusal"]["grader"] \
            if refiling["addressee"] == "refusal" \
            else prior["moot"]["actor"]
        if _pair_overlap(actor_pair, barred):
            raise ValueError(
                "the hand that refused it may not rule that "
                "it stays refused: the materiality seat "
                "belongs to a fresh grader (design section 5)")
        record = {"actor": actor_pair, "reason_digest": digest}
        cand["outcome"] = "not_reopened"
        cand["not_reopened"] = record
        cand["materiality"] = "closed"
        self.events.append(("not_reopened", claim_key,
                            actor_keys[1], actor_keys[0],
                            digest))
        return {"not_reopened": _copy.deepcopy(record)}

    def _birth_record(self, claim_key):
        """(birth source full key, canonical claim text) from
        the claim's first observation, or None."""
        for e in self.events:
            if e[0] == "observe" and e[2] == claim_key:
                o = self.observations[e[1]]
                return (frozenset(o.source_keys),
                        _content_key(o.content))
        return None

    def _live_candidacy(self, claim_key):
        cands = self._candidacies.get(claim_key)
        if cands and cands[-1]["outcome"] is None:
            return cands[-1]
        return None

    def _live_twin_of(self, claim_key):
        """A different claim under a live candidacy whose
        birth record -- birth source under the fold, canonical
        claim text -- equals this claim's: the exact duplicate
        of design section 2, whether or not it was ever
        presented and recorded. An open road on it would be
        the way around the arrest."""
        birth = self._birth_record(claim_key)
        if birth is None:
            return None
        for other in self._candidacies:
            if other != claim_key \
                    and self._live_candidacy(other) is not None \
                    and _birth_match(
                        birth, self._birth_record(other)):
                return other
        return None

    def _closed_by_live_candidacy(self, claim_key):
        """The claim governing this claim's closed roads, if
        any: itself, under its own live candidacy; its recorded
        original; or its live twin. The duplicate and twin
        closures guard the quarantined road -- a claim that
        already stands working is not frozen by its twin's
        examination (slice C fix round 1, Grok's break 9)."""
        if self._live_candidacy(claim_key) is not None:
            return claim_key
        # FIX (round 3, claim 3): the status test alone let a
        # contradiction lift the closure. A claim disputed
        # FROM quarantine is still on the quarantined road --
        # disputed_from remembers where the dispute began,
        # and present() already reads it exactly so (a claim
        # whose dispute began in quarantine may be presented
        # from disputed). One contradict() on a birth-twin
        # therefore moved it to "disputed", this test read
        # "not quarantine" and opened retire and supersede
        # while its twin's candidacy stood live. Only a claim
        # standing working -- or disputed from working, the
        # slice-C exemption's own case -- is off the road.
        assoc = self.associations[claim_key]
        if assoc.status == "disputed" \
                and assoc.disputed_from == "working":
            return None
        if assoc.status not in ("quarantine", "disputed"):
            return None
        if self._live_duplicate_of(claim_key) is not None:
            return self._live_duplicate_of(claim_key)
        twin = self._live_twin_of(claim_key)
        if twin is not None:
            live = self._live_candidacy(twin)
            if live is not None and claim_key in live.get(
                    "exited", []):
                # The exit restored this duplicate's road
                # (design section 2): the twin closure no
                # longer closes it. What can still close
                # it -- a refusal signed on that candidacy
                # after the exit -- is the fate table's
                # business, in _duplicate_fate.
                return None
        return twin

    def _execution_gate(self, claim_key, cand, actor_keys):
        """Why this promote() may not execute on the live
        candidacy, or None (design sections 2 and 3): the
        verdict proposes and standing disposes -- execution
        needs a governing promote verdict, an executor
        distinct from its grader, and, where promote and
        refuse verdicts conflict, the decider."""
        if actor_keys is None:
            return ("an unattributed call cannot execute a "
                    "verdict")
        actor_pair = [actor_keys[0], actor_keys[1]]
        gov = self.governing(claim_key)
        if gov["conflict"]:
            if not self._is_decider(claim_key, cand,
                                    actor_pair, gov):
                return ("promote and refuse verdicts both "
                        "stand on this candidacy: execution "
                        "belongs to the decider, and no one "
                        "else walks either verdict through "
                        "the door (joint 3, section 2)")
        elif gov["promote"] is None:
            return ("a live candidacy closes the direct road: "
                    "while an examination is open, the claim "
                    "exits quarantine only through the door, on "
                    "a verdict (joint 3, section 1)")
        elif any(_pair_overlap(actor_pair, rec["grader"])
                 for rec in gov["promote_all"]):
            return ("a grader may not execute a verdict they "
                    "signed: the verdict proposes, a distinct "
                    "standing holder disposes (joint 3, "
                    "section 3)")
        # The source-gone wait (design section 6): a
        # promotion does not execute over a source
        # nobody can check anymore. The wait reads
        # EVERY governing promote verdict, not only the
        # single record governing() names last: that
        # record is a reader's convenience, while
        # execution answers to any hand that signed a
        # governing verdict (slice C fix round 1), and
        # a second clean signature must not launder a
        # waited verdict into execution (slice E fix
        # round 1, Grok's critical: live read the last
        # signer, replay the first, and the two sides
        # diverged in both directions).
        for rec in gov["promote_all"]:
            wait = self._source_wait(claim_key, cand, rec)
            if wait is not None:
                return wait
        return None

    def _is_decider(self, claim_key, cand, actor_pair, gov):
        """The conflict decider (design section 2): the
        keeper who authored neither verdict, or an eligible
        grader who signed neither -- never a root of the
        claim, never dot. Where the keeper authored either
        verdict, the keeper does not decide."""
        if any(_pair_overlap(actor_pair, rec["grader"])
               for k in ("promote_all", "refuse_all")
               for rec in gov[k]):
            return False
        if actor_pair[1] == KEEPER:
            return True
        return self._conflict_reason(
            claim_key, cand, actor_pair) is None

    def _own_pass_on_record(self, claim_key):
        """Amendment 8: the claim's own recorded mechanics
        pass -- SOME ONE packet of the claim's OWN
        candidacies whose latest line per check reads
        pass for BOTH containment and fidelity. A
        mechanics line is packet material: a line on the
        claim's own packet is a check on the claim's own
        filing, its own source and its own quote, as a
        refusal's grounds are read from the latest lines
        on the packet it rests on (refuse()). Absent,
        partial, failing and could-not-run lines all
        leave the question open: within a packet, the
        latest line per check governs, exactly as at a
        refusal's execution.

        Packet-local (fix round 5, Claude's defect call
        on the probe return, Dec 27, 2026): the two
        governing lines must stand on the SAME packet.
        Patrick's sentence decides it -- the quote must
        pass "containment and fidelity in its own
        source", singular -- and reading 7 said the
        same. The cross-candidacy reading this replaces
        let a containment pass on one packet (one quote,
        one source) combine with a fidelity pass on
        another, though no single source had passed
        both; two honest lines, and the direct road
        opened on neither's evidence. Each packet now
        stands or falls on its own lines: a fail on a
        second packet speaks about that packet's quote
        and source, not about the first packet's pass.

        Condition 2 (Claude's reading on fix round 2,
        built in fix round 2b): the governing line for
        each check must also be an INDEPENDENT word. A
        pass ends an inheritance with no grader ever
        facing it, so the hand that recorded it may be
        neither a root of the claim nor the filer of
        any of its candidacies -- a root or a filer
        recording the pass would clear the refusal by
        self-assertion. "A root" reads at full width
        (reading 7 in AMENDMENT-8-NOTES.md): every root
        on any of the claim's observations, birth roots
        and attached roots alike -- the birth-roots-only
        set (_root_groups) would leave an attacher's
        self-recorded pass standing, the very assertion
        the condition bars; a keeper-born claim with no
        roots of its own counts the keeper as its root,
        as the keeper-born exception counts it. The
        line carries the checker's identity (its
        checker pair) and, since fix round 5, its
        anchor receipt on the line itself: a governing
        pass line without the receipt counts for
        nothing (_pass_line_counts). A self-recorded
        latest pass leaves the packet's pass unproven,
        failing closed under the latest-line discipline:
        an earlier independent pass on the same packet
        does not rescue it, exactly as a later fail
        overrides an earlier pass.

        Same-source anchor (fix round 6, Grok's HOLD
        on 777dc53): packet-local was necessary, not
        sufficient -- one packet could still assemble
        the pair from two sources, a containment pass
        under one receipt and a fidelity pass under
        another, recorded at different steps of the
        packet's growth. The governing lines must now
        also stand on the same anchor -- the same
        source_version and location -- judged in the
        shared core (_joint_pass_at), here and at
        every other discharge judge identically. The
        anchor is completed in fix round 7: the same
        source and the same quote stand in it, each
        line's identity checked against the packet it
        stands on (Claude's whole rule)."""
        root_pairs, filers = self._independence_sets(
            claim_key)
        for c in self._candidacies.get(claim_key, []):
            latest = {}
            for line in c["packet"]["mechanics"]:
                latest[line["check"]] = line
            if _joint_pass_at(latest, root_pairs,
                              filers,
                              c["packet"]["sources"]):
                return True
        return False

    def _independence_sets(self, claim_key):
        """The pairs a mechanics checker must be
        independent OF, for condition 2 (live): every
        root pair on any of the claim's observations --
        birth roots and attached roots alike, the full
        width of Claude's "a root" (reading 7) -- with
        the keeper standing as the root of a keeper-born
        claim that carries no roots of its own; and the
        filer pair of every candidacy of the claim."""
        root_pairs = set()
        for o in self.observations.values():
            if o.claim_key == claim_key:
                root_pairs.update(tuple(p) for p in o.roots)
        if not root_pairs and self._keeper_only_roots(
                claim_key):
            root_pairs.add(KEEPER_KEYS)
        filers = [c["filer"] for c in
                  self._candidacies.get(claim_key, [])]
        return root_pairs, filers

    def _packet_pass_independent(self, claim_key, cand):
        """The independent pass on ONE candidacy's own
        packet: the latest line per check on this
        packet, both counting as passes
        (_pass_line_counts: pass, with the anchor
        receipt on the line -- fix round 5), each
        governing line recorded by a hand independent
        of the claim (condition 2), and both standing
        on the same anchor -- the same source_version
        and location (fix round 6, _joint_pass_at) --
        completed in fix round 7 with the same source
        and the same quote, the identity checked
        against this packet's own sources.
        The section-5
        discharge reads the pass here, on the
        re-filing's own packet; the exemption reads it
        packet by packet across the claim's candidacies
        (_own_pass_on_record) -- the same packet-local
        rule since fix round 5."""
        latest = {}
        for line in cand["packet"]["mechanics"]:
            latest[line["check"]] = line
        root_pairs, filers = self._independence_sets(
            claim_key)
        return _joint_pass_at(latest, root_pairs,
                              filers,
                              cand["packet"]["sources"])

    def _discharge_receipt(self, claim_key, cand):
        """The receipt the live section-5 discharge
        leaves (receipted-event slice, Dec 28, 2026:
        Vesper's proposal, ruled YES by Patrick,
        Dec 27, 2026; her design check's bindings):
        an event of the new kind "discharge_receipt"
        -- the working name is the design check's
        offering -- written by the live door at the
        discharge and at no other moment: no repair
        path writes one, replay writes none, and a
        receipt appearing anywhere else is a forgery
        the replay judges refuse. The event stamps
        what the live act judged, in strings, as every
        event is carried: the claim and the candidacy
        number; the packet version of the packet as
        it stands with the completing line on it; the
        prior refusal's hash, naming the refusal this
        candidacy answered (a ground word alone is a
        label; the hash names the refusal); the ground
        answered; the root-and-filer sets AS JUDGED,
        full key pairs, no digests; the anchor both
        governing lines stand on; and both governing
        lines BY REFERENCE -- each line's content
        hash, since a mechanics line has no stable
        identity a later append cannot re-point, with
        each line's own checker, the checker being
        plural. Replay verifies the stamp against the
        record (discharge_verified_state in
        _replay_events): the recorded sets must EQUAL
        the sets derived from state at this event's
        position, because recorded sets can lie -- a
        forged receipt recording empty sets proves
        nothing -- and independence is verified
        against the derived sets, per line."""
        latest = {}
        for line in cand["packet"]["mechanics"]:
            latest[line["check"]] = line
        root_pairs, filers = self._independence_sets(
            claim_key)
        refiling = cand.get("refiling") or {}
        prior_rec = None
        for prior in self._candidacies.get(
                refiling.get("prior_claim"), []):
            if prior["number"] == refiling.get(
                    "prior_candidacy"):
                prior_rec = prior.get("refusal")
        refs = []
        for k in ("containment", "fidelity"):
            line = latest[k]
            refs.append([k, _record_hash(line),
                         list(line["checker"])])
        anchor = _pass_anchor(latest["containment"])
        self.events.append(
            ("discharge_receipt", claim_key,
             str(cand["number"]),
             _packet_version(cand["packet"]),
             _record_hash(prior_rec),
             "inadmissibility",
             json.dumps(sorted(
                 [list(p) for p in root_pairs])),
             json.dumps([list(f) for f in filers]),
             json.dumps(list(anchor)),
             json.dumps(refs)))

    def _refiling_refusal_ground(self, cand):
        """The ground of the refusal a re-filing
        answers, or None: the re-filing record names
        the prior claim and candidacy, and the ground
        lives on that candidacy's refusal record,
        nowhere else. None for a mooting addressee, a
        withdrawal, or no re-filing at all."""
        refiling = cand.get("refiling")
        if not refiling \
                or refiling.get("addressee") != "refusal":
            return None
        for prior in self._candidacies.get(
                refiling["prior_claim"], []):
            if prior["number"] == refiling[
                    "prior_candidacy"]:
                rec = prior.get("refusal")
                return rec.get("ground") if rec else None
        return None

    def _inadmissibility_discharged(self, claim_key, other,
                                    cand):
        """Amendment 8 (Claude's sentence, adopted by
        Patrick's ruling, Dec 27, 2026): a duplicate does
        not inherit an inadmissibility refusal if its own
        quote passes containment and fidelity in its own
        source. True when the refusal this candidacy of
        `other` stands on -- its own refusal record, or,
        for a not-reopened candidacy, the refusal its
        re-filing answered -- is an inadmissibility
        refusal AND claim_key's own record carries the
        pass (_own_pass_on_record). A merits refusal is
        about the claim and is never discharged by
        another filing's mechanics."""
        rec = None
        if cand["outcome"] == "refused":
            rec = cand.get("refusal")
        elif cand["outcome"] == "not_reopened":
            link = cand.get("refiling") or {}
            # The refusal a not-reopened re-filing
            # answered stands on the claim its record
            # NAMES (link["prior_claim"]), not on the
            # candidacy's own claim: a re-filing that
            # answers ANOTHER claim's refusal carries
            # no refused candidacy of its own, and
            # looking there finds nothing and closes
            # the road forever (fix round 3, Grok's
            # break 1).
            target = link.get("prior_claim") or other
            for prior in self._candidacies.get(target, []):
                if prior["number"] == link.get(
                        "prior_candidacy") \
                        and prior["outcome"] == "refused":
                    rec = prior.get("refusal")
                    break
            if rec is None:
                for prior in self._candidacies.get(target, []):
                    if prior["number"] < cand["number"] \
                            and prior["outcome"] == "refused":
                        rec = prior.get("refusal")
        return bool(rec) \
            and rec.get("ground") == "inadmissibility" \
            and self._own_pass_on_record(claim_key)

    def _duplicate_fate(self, claim_key):
        """The road a recorded duplicate stands on after its
        original's candidacy ended (design section 2's fate
        table), as a promote() refusal reason, or None:
        promoted -- the duplicate is mooted-for by the claim
        that now stands; mooted-for -- mooted-for by the same
        settler; mooted-against -- the road stays closed;
        withdrawn -- the road stands as the withdrawal left
        the original's."""
        fate = None
        own_birth = self._birth_record(claim_key)
        for other, cands in self._candidacies.items():
            # A birth-twin of the candidate stands under the
            # same fate, presented and recorded or not: the
            # fate table speaks of the claim the candidacy
            # examined, and an unpresented twin is that claim
            # under a second name (slice C fix round 1,
            # Grok's break 6).
            twin = other != claim_key and _birth_match(
                own_birth, self._birth_record(other))
            for c in cands:
                if c["outcome"] is None:
                    # Still live. Only an EXITED duplicate
                    # has a fate while its candidacy lives
                    # (design section 2, after the exit):
                    # a refusal signed on the candidacy
                    # after the exit closes the restored
                    # road at the signing, not at
                    # execution. (A recorded duplicate and
                    # an unpresented twin stand under the
                    # live closure itself, in
                    # _closed_by_live_candidacy.)
                    if claim_key in c.get("exited", []) and \
                            any(rec["candidacy"] == c["number"]
                                and rec["value"] == "refuse"
                                for rec in self._verdicts.get(
                                    other, [])):
                        fate = (
                            "a refusal signed on the "
                            "candidacy this claim exited "
                            "closes its road at the signing: "
                            "the way back is a re-filing "
                            "under section 5 (joint 3, "
                            "section 2)")
                    continue
                if claim_key not in c["duplicates"] \
                        and not twin:
                    continue
                if c["outcome"] == "promoted":
                    fate = (f"mooted-for by {other}: the claim "
                            f"it duplicates stands promoted "
                            f"(joint 3, section 2)")
                elif c["outcome"] == "mooted" and c.get(
                        "moot", {}).get("relation") == "for":
                    fate = (f"mooted-for by "
                            f"{c['moot']['settler']}: the "
                            f"candidacy it duplicated was "
                            f"mooted-for (joint 3, section 2)")
                elif c["outcome"] == "mooted":
                    fate = ("mooted-against with the candidacy "
                            "it duplicated: the direct road "
                            "stays closed (joint 3, sections "
                            "2 and 6)")
                elif c["outcome"] in ("refused",
                                      "not_reopened"):
                    # A refusal is permanent, and a failed
                    # re-filing leaves it standing: the
                    # duplicate inherits the road closure,
                    # never the outcome (amendment 7, note
                    # on the fate table). Amendment 8's
                    # exception: an inadmissibility refusal
                    # is not inherited by a duplicate whose
                    # own quote passes containment and
                    # fidelity in its own source, judged
                    # from its own record.
                    if self._inadmissibility_discharged(
                            claim_key, other, c):
                        continue
                    fate = ("refused: the candidacy it "
                            "duplicated was refused, and a "
                            "refusal is permanent; the road "
                            "back is a re-filing that answers "
                            "it (joint 3, sections 4 and 5)")
                elif c["outcome"] == "withdrawn" and \
                        self._withdrawal_closed(other, c):
                    # The fate table's withdrawal row
                    # (design section 2): the duplicate's
                    # road stands as the withdrawal left
                    # the original's -- and this withdrawal
                    # left it closed.
                    fate = ("withdrawn: the candidacy it "
                            "duplicated was withdrawn, and "
                            "the withdrawal left the direct "
                            "road closed (joint 3, sections "
                            "1, 2 and 6)")
        return fate

    def _live_duplicate_of(self, claim_key):
        """The claim whose live candidacy this claim is
        recorded an exact duplicate of, or None."""
        for other, cands in self._candidacies.items():
            if other == claim_key or not cands:
                continue
            live = cands[-1]
            if live["outcome"] is None \
                    and claim_key in live["duplicates"]:
                return other
        return None

    def _keeper_only_roots(self, claim_key):
        """The claim is keeper-born with no other root
        (design section 3): its birth roots are the keeper's
        alone -- the same definition the promotion gate
        uses. A later attacher is not a root and does not
        close the exception."""
        birth = self._creation_roots(claim_key)
        if birth:
            return all(tuple(p) == KEEPER_KEYS for p in birth)
        return self._birth_source_keys(claim_key) == KEEPER_KEYS

    def _standing_twin(self, claim_key):
        """A different claim standing working whose birth
        record equals this claim's: the exact duplicate of
        a standing claim (design section 4)."""
        birth = self._birth_record(claim_key)
        if birth is None:
            return None
        for other in self.associations:
            if other != claim_key \
                    and self.associations[other].status \
                    == "working" \
                    and _birth_match(
                        birth, self._birth_record(other)):
                return other
        return None

    def _shelf(self, cand):
        """The merits shelf (design section 4): the packet's
        associations that stand working, best-proven first
        -- promotions, then key order -- the two a refusal
        cites, snapshotted with the drawer and the count
        each stands at now."""
        bearing = [k for k in cand["packet"]["associations"]
                   if k in self.associations
                   and self.associations[k].status == "working"
                   and not self.associations[k].gate_flag]
        bearing.sort(key=lambda k: (
            -self.associations[k].promotions, k))
        return [{"claim": k,
                 "drawer": self.associations[k].status,
                 "promotions": self.associations[k].promotions}
                for k in bearing[:2]]

    def _addressee_of(self, claim_key):
        """(candidacy, kind) a re-filing on this claim
        answers, or None (design section 5): the latest
        ended candidacy whose outcome a re-filing can
        answer -- refused, mooted or withdrawn. The walk
        skips not-reopened candidacies: a failed re-filing
        is not the addressee; the refusal (or mooting)
        beneath it still stands and is answered again.
        The walk stops at a promotion: a refusal the road
        answered and a promotion discharged is no longer
        standing, and a later candidacy (the claim's own
        next, or a birth-twin's first) does not resurrect
        it (slice D fix round 1, Grok's break 4).

        FIX (claim 7): the walk now continues over the
        supersession chain. supersede() migrated spent roots
        and contradictions to the successor but never the
        candidacy record, so a refusal that had closed the old
        claim's direct road simply vanished at the name
        change and the successor's road stood open -- identity
        change as laundry for the one record that mattered
        most. The successor's own record is walked first,
        then its ancestors' (nearest first); a promotion
        anywhere nearer stops the walk, exactly as within
        one claim's list."""
        addr = self._addressee_of_keyed(claim_key)
        if addr is None:
            return None
        return addr[1], addr[2]

    def _addressee_of_keyed(self, claim_key):
        """(owner_key, candidacy, kind): _addressee_of with
        the claim that actually HOLDS the candidacy named.

        FIX (round 2, claim 1): present() recorded a re-filing
        found through the chain walk under the SUCCESSOR's key
        (prior_claim = the claim presented on) with the
        ANCESTOR's candidacy number. Every later reader of the
        record -- the materiality verdicts in verdict() and
        the not-reopened road, _withdrawal_closed,
        _refiling_refusal_ground -- looks the candidacy up as
        _candidacies[prior_claim][prior_candidacy - 1], so a
        re-filing on a successor read the successor's OWN first
        candidacy there and the materiality verdict died on
        KeyError: 'refusal' (the ancestor's number past the
        successor's list would have been IndexError instead):
        the successor of a refused or mooted claim was
        bricked, its one road back unusable. The walk is
        unchanged; it simply reports whose record it found."""
        keys = [claim_key]
        seen = {claim_key}
        frontier = [claim_key]
        while frontier:
            nxt = []
            for k in frontier:
                for anc in self.associations[k].supersedes:
                    if anc not in seen:
                        seen.add(anc)
                        keys.append(anc)
                        nxt.append(anc)
            frontier = nxt
        for key in keys:
            for c in reversed(self._candidacies.get(key, [])):
                if c["outcome"] == "promoted":
                    return None
                if c["outcome"] == "refused":
                    return key, c, "refusal"
                if c["outcome"] == "mooted":
                    return key, c, "mooting"
                if c["outcome"] == "withdrawn":
                    return key, c, "withdrawal"
        return None

    def _twin_addressee(self, claim_key):
        """(claim, candidacy, kind): the addressee standing
        on a birth-twin's record, or None -- a late twin
        answers the twin's refusal as its own (design
        section 5)."""
        birth = self._birth_record(claim_key)
        if birth is None:
            return None
        for other in self._candidacies:
            if other == claim_key or not _birth_match(
                    birth, self._birth_record(other)):
                continue
            addr = self._addressee_of_keyed(other)
            if addr is not None:
                # FIX (round 2, claim 1): the twin's addressee
                # may itself stand on the twin's ANCESTOR through
                # the chain walk; name the claim that holds it,
                # as present() now does for the claim's own walk.
                return addr[0], addr[1], addr[2]
        return None

    def _outcome_event_index(self, claim_key, cand):
        """The event index of the event that wrote this
        candidacy's outcome, or -1."""
        kind = {"refused": "refuse", "mooted": "moot",
                "withdrawn": "withdraw",
                "not_reopened": "not_reopened"}[
                    cand["outcome"]]
        for i in range(len(self.events) - 1, -1, -1):
            e = self.events[i]
            if e[0] == kind and e[1] == claim_key:
                return i
        return -1

    def _candidacy_open_index(self, claim_key, number):
        """The event index at which the claim's candidacy
        `number` opened, replayed over the log with
        present()'s own merge rule: a presentation merges
        into a live candidacy on the claim or a birth-twin;
        anything else opens."""
        live = set()
        counts = {}
        births = {}

        def birth(k):
            if k not in births:
                births[k] = self._birth_record(k)
            return births[k]

        for i, e in enumerate(self.events):
            if e[0] == "present":
                c = e[1]
                if c in live or any(
                        _birth_match(birth(c), birth(o))
                        for o in live):
                    continue
                counts[c] = counts.get(c, 0) + 1
                live.add(c)
                if c == claim_key and counts[c] == number:
                    return i
            elif e[0] in ("promote", "refuse", "moot",
                          "not_reopened", "withdraw"):
                live.discard(e[1])
        return None

    def _falls_after(self, cited, after_index, exclude=()):
        """Indices of the fall events on the cited claims
        after an index (design section 5): a cited claim
        falls when it is retired, superseded or
        contradicted. Falls are single-use, keyed by
        event: indices in `exclude` were judged already."""
        return [i for i, e in enumerate(self.events)
                if i > after_index and i not in exclude
                and e[0] in ("retire", "supersede",
                             "contradict")
                and e[1] in cited]

    def _refiling_assessment(self, claim_key, packet_sources,
                             packet_assocs, prior_claim,
                             prior_cand, kind,
                             packet_source_pairs=None):
        """What a re-filing carries, computed against its
        addressee (design section 5): the newness it
        presents (a new source, a new quote or a new
        witness, by canonical identity, or an unjudged
        standing change of a cited or mooting claim), the
        fall events it rests on, the successors those
        falls name, and whether the total-fall exemption
        lifts the materiality seat. The baseline is every
        packet the road has already seen: the addressee's
        own, and each earlier re-filing's on either claim
        of the road."""
        if kind == "refusal":
            cited = [c["claim"] for c in
                     prior_cand["refusal"]["citations"]]
        elif kind == "mooting":
            cited = list(prior_cand["moot"]["citations"])
        else:
            cited = []
        packets = [prior_cand["packet"]]
        judged = set()
        for owner in {prior_claim, claim_key}:
            for c in self._candidacies.get(owner, []):
                if "refiling" not in c:
                    continue
                if owner == prior_claim and \
                        c["number"] <= prior_cand["number"]:
                    continue
                packets.append(c["packet"])
                judged |= set(c["refiling"]["fall_events"])
        # Source identity is canonical (design section
        # 5): the fold's key pairs, overlap-compared -- a
        # source respelled under the iota subscript is
        # the same source, not new evidence (slice D fix
        # round 1, Grok's break 6). The packet carries
        # the pair on each source entry (slice D fix
        # round 2, Grok's breaks 2 and 3): a stored full
        # key alone cannot rebuild it -- re-folding
        # "src-αι" yields (src-αι, src-αι), and the bare
        # key that ties it to the plain spelling
        # "src-α" exists only in the pair the spelling
        # was filed under. The new packet's pairs are
        # its as-filed pairs, handed in by present();
        # the baseline packets are stored records, read
        # by the pairs their entries carry.
        if packet_source_pairs is None:
            packet_source_pairs = [
                tuple(s[0]) for s in packet_sources]
        base_source_pairs = [tuple(s[0])
                             for p in packets
                             for s in p["sources"]]
        base_quotes = {_content_key(s[1]) for p in packets
                       for s in p["sources"]}
        base_assocs = {a for p in packets
                       for a in p["associations"]}
        outcome_idx = self._outcome_event_index(
            prior_claim, prior_cand)
        falls = self._falls_after(cited, outcome_idx, judged)
        falls_all = self._falls_after(cited, outcome_idx)
        newness = []
        if any(not any(_pair_overlap(pair, base)
                       for base in base_source_pairs)
               for pair in packet_source_pairs):
            newness.append("source")
        if any(_content_key(q) not in base_quotes
               for _k, q in packet_sources):
            newness.append("quote")
        if any(a not in base_assocs for a in packet_assocs):
            newness.append("witness")
        if falls:
            newness.append("standing")
        successors = sorted({self.events[i][2] for i in falls
                             if self.events[i][0]
                             == "supersede"})
        fell = {self.events[i][1] for i in falls_all}
        exempt = bool(cited) and bool(falls) and all(
            c in fell for c in cited)
        return {"cited": cited, "newness": sorted(newness),
                "fall_events": sorted(falls),
                "successors": successors, "exempt": exempt}

    def _own_outcome_fate(self, claim_key):
        """The direct road's closure by the claim's own
        ended candidacy (design sections 4-6), as a
        promote() refusal reason, or None: a refusal is
        permanent and a mooting closes the road the same
        way; the road back for both is a re-presentation,
        never the direct road."""
        addr = self._addressee_of(claim_key)
        if addr is None:
            return None
        _cand, kind = addr
        if kind == "refusal":
            return ("refused: a standing refusal closes "
                    "the direct road permanently; the road "
                    "back is a re-filing that answers it "
                    "(joint 3, sections 4 and 5)")
        if kind == "mooting":
            return ("mooted: the claim's candidacy was "
                    "mooted, and the direct road stays "
                    "closed; the road back is a "
                    "re-presentation (joint 3, sections 5 "
                    "and 6)")
        if kind == "withdrawal" and self._withdrawal_closed(
                claim_key, addr[0]):
            return ("withdrawn: the candidacy was "
                    "withdrawn, and the withdrawal left "
                    "the direct road closed -- a decision "
                    "verdict stood signed on it, or an "
                    "outcome it answered had closed the "
                    "road itself; the road back is a "
                    "re-presentation (joint 3, sections 1, "
                    "5 and 6)")
        return None

    def present(self, claim_key, *, actor, sources,
                associations=(), prior_refusal=None,
                line=None, successors=()):
        """Present a quarantined claim: file its packet and
        open a candidacy (design sections 1-2).

        Any key may present any quarantined claim -- filing is
        observation, and observation is open. The act between
        the stages is this one: the claim moves to stage 2 and a
        candidacy, numbered on the claim's record, opens with
        the filer and the packet on it.

        A presentation that finds a live candidacy never opens
        a parallel one: on the same claim it merges as
        evidence-since, the presenter recorded as a contributor
        -- never as a filer; on an exact duplicate of the live
        candidate (same birth source, same canonical claim
        text) it merges the same way, the duplicate recorded on
        the live candidacy and standing under its road closure.
        Returns {"candidacy": n, "merged": bool,
        "candidate": the claim whose candidacy it is}.
        """
        claim_key = _label(claim_key, "claim_key")
        actor_keys = _label_keys(actor, "actor")
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate signs under that "
                "name, and no caller may (slice F)")
        assoc = self.associations.get(claim_key)
        if assoc is None:
            raise ValueError(f"unknown claim {claim_key!r}")
        if assoc.status != "quarantine" and not (
                assoc.status == "disputed"
                and assoc.disputed_from == "quarantine"):
            # FIX (claim 6): a claim born onto retired content
            # inherits the retired claim's open disputes at
            # birth (observe -> _inherit_retired) and is born
            # "disputed" out of quarantine -- under the old gate
            # it could never be presented at all until every
            # inherited dispute resolved, although presentation
            # is filing, not graduation, and promotion_check
            # already bars graduation while contradictions
            # stand. A claim whose dispute began in quarantine
            # may be presented from disputed; a claim disputed
            # from working still may not.
            raise ValueError(
                "only a quarantined claim can be presented")
        if not isinstance(sources, (list, tuple)):
            raise ValueError(
                "packet sources must be a list of "
                "(source_id, quote) pairs")
        if not isinstance(associations, (list, tuple)):
            raise ValueError(
                "packet associations must be a list of "
                "claim keys")
        packet_sources = []
        packet_source_pairs = []
        for entry in sources:
            if not isinstance(entry, (list, tuple)) \
                    or len(entry) != 2:
                raise ValueError(
                    "packet sources are (source_id, quote) pairs")
            sid, quote = entry
            skeys = _label_keys(sid, "source_id")
            if "dot" in skeys:
                # The reserved name stands on no packet
                # as a source (fix round 8, Grok's break
                # 1): F1 ruled the gate signs as dot, a
                # third standing holder, bounded, and
                # baseline pin 21 (section 10) stands --
                # dot never appears as root, filer or
                # grader. A source folding to dot would
                # put the reserved name inside the very
                # evidence the gate itself judges, so
                # the door refuses it here, fail-closed
                # under the key equivalence, and
                # _snapshot_type_fault refuses it in a
                # stored packet the same way.
                raise ValueError(
                    "'dot' is reserved: the gate signs "
                    "under that name, and no packet "
                    "carries it as a source (slice F)")
            if not isinstance(quote, str) or not quote.strip() \
                    or len(quote) > 10000:
                raise ValueError(
                    "packet quotes must be non-empty strings "
                    "<= 10000 chars")
            pair = [[skeys[0], skeys[1]], quote]
            if pair not in packet_sources:
                packet_sources.append(pair)
                # The as-filed key pair rides along for
                # the re-filing assessment, and the
                # packet itself carries the pair on the
                # entry: source identity is the pair,
                # and a stored full key alone cannot
                # rebuild it -- the bare key of an
                # iota-subscript spelling exists only
                # at filing time (slice D fix round 1,
                # Grok's break 6; the pair carried on
                # the entry, slice D fix round 2,
                # Grok's breaks 2 and 3).
                packet_source_pairs.append(skeys)
        if not packet_sources:
            raise ValueError(
                "a packet carries at least one source with "
                "its quote")
        packet_assocs = sorted(
            {_label(a, "association") for a in associations})
        # Re-filing discipline (design section 5), settled
        # before the presentation is counted or logged: a
        # presentation that opens on a claim whose road a
        # refusal, a mooting or a withdrawal closed is a
        # re-filing, and it declares itself -- the refusal
        # answered, by the refusal record's hash; one signed
        # sentence naming what is new; the successors of
        # every supersession it rests on. A prior duplicate
        # of the refused candidacy -- observed before that
        # candidacy opened, with no outcomes of its own --
        # presents as of right instead, no declaration. A
        # presentation that merges into a live candidacy is
        # evidence-since and declares nothing.
        declaring = prior_refusal is not None or line is not None \
            or bool(successors)
        refiling_record = None
        materiality_value = None
        if self._live_candidacy(claim_key) is None and \
                self._live_twin_of(claim_key) is None:
            addr = self._addressee_of_keyed(claim_key)
            twin_addr = None if addr is not None else \
                self._twin_addressee(claim_key)
            if twin_addr is not None \
                    and twin_addr[2] == "refusal" \
                    and self._inadmissibility_discharged(
                        claim_key, twin_addr[0], twin_addr[1]):
                # Amendment 8: the twin's inadmissibility
                # refusal is not inherited by a duplicate
                # whose own record carries its own pass --
                # for this claim the refusal does not stand
                # as an addressee, and the presentation is
                # bare. (Inheritance only: the claim's OWN
                # refusal is its own record and section 5
                # governs it whatever its ground.)
                twin_addr = None
            if addr is None and twin_addr is None:
                if declaring:
                    raise ValueError(
                        "no ended candidacy stands on this "
                        "claim or its twin: there is nothing "
                        "to re-file against (design section 5)")
            else:
                if addr is not None:
                    # FIX (round 2, claim 1): the prior claim is
                    # the claim whose record holds the candidacy
                    # -- for a re-filing found through the
                    # supersession chain that is the ANCESTOR,
                    # not the successor being presented on.
                    prior_claim, prior_cand, kind = addr
                else:
                    prior_claim, prior_cand, kind = twin_addr
                as_of_right = False
                if twin_addr is not None and claim_key in \
                        prior_cand["duplicates"]:
                    first_obs = next(
                        (i for i, e in enumerate(self.events)
                         if e[0] == "observe"
                         and e[2] == claim_key), None)
                    opened = self._candidacy_open_index(
                        prior_claim, prior_cand["number"])
                    as_of_right = first_obs is not None \
                        and opened is not None \
                        and first_obs < opened
                if as_of_right:
                    if declaring:
                        raise ValueError(
                            "a prior duplicate of the refused "
                            "candidacy presents as of right: "
                            "no refusal reference, line or "
                            "successors ride it (design "
                            "section 5)")
                else:
                    if kind == "refusal":
                        if prior_refusal is None:
                            raise ValueError(
                                "a re-filing names the "
                                "refusal it answers, by the "
                                "refusal record's hash "
                                "(design section 5)")
                        if not isinstance(prior_refusal, str) \
                                or prior_refusal != \
                                _packet_version(
                                    prior_cand["refusal"]):
                            raise ValueError(
                                "the refusal reference does "
                                "not match the standing "
                                "refusal record (design "
                                "section 5)")
                    elif prior_refusal is not None:
                        raise ValueError(
                            "only a refusal is answered by "
                            "hash: a mooting or a withdrawal "
                            "is answered by its signed line "
                            "alone (design section 5)")
                    if not isinstance(line, str) \
                            or not line.strip() \
                            or len(line) > 10000:
                        raise ValueError(
                            "a re-filing carries a signed "
                            "line: one sentence naming what "
                            "is new (design section 5)")
                    assess = self._refiling_assessment(
                        claim_key, packet_sources, packet_assocs,
                        prior_claim, prior_cand, kind,
                        packet_source_pairs=packet_source_pairs)
                    if not assess["newness"]:
                        raise ValueError(
                            "no new evidence: a re-filing "
                            "presents a new source, a new "
                            "quote, a new witness, or a "
                            "standing change of a cited or "
                            "mooting claim (design section 5)")
                    if not isinstance(successors, (list, tuple)) \
                            or sorted({_label(
                                s, "successor")
                                for s in successors}) \
                            != assess["successors"]:
                        raise ValueError(
                            "the supersessions a re-filing "
                            "rests on name their successors: "
                            f"expected {assess['successors']} "
                            "(design section 5)")
                    cleaned = _clean_reason(line)
                    refiling_record = {
                        "prior_claim": prior_claim,
                        "prior_candidacy":
                            prior_cand["number"],
                        "addressee": kind,
                        "prior_refusal_hash":
                            prior_refusal
                            if kind == "refusal" else None,
                        "line": cleaned,
                        "line_digest": hashlib.sha256(
                            cleaned.encode("utf-8")).hexdigest(),
                        "newness": assess["newness"],
                        "fall_events": assess["fall_events"],
                        "successors": assess["successors"]}
                    if kind == "withdrawal" or (
                            kind == "mooting"
                            and prior_cand["moot"]["relation"]
                            == "for"):
                        # The lighter roads (design sections
                        # 5-6): a withdrawal answered, and a
                        # mooting-for whose settler fell or
                        # whose packet grew, re-present as
                        # ordinary candidacies -- no
                        # materiality seat stands over them.
                        materiality_value = None
                    else:
                        materiality_value = "exempt" \
                            if assess["exempt"] else "pending"
        elif declaring:
            raise ValueError(
                "a re-filing declaration rides an opening "
                "presentation, not a merge into a live "
                "candidacy (design section 5)")
        self._presentations[actor_keys[1]] = \
            self._presentations.get(actor_keys[1], 0) + 1
        self.events.append(("present", claim_key, actor_keys[1],
                            actor_keys[0]))
        target_claim = claim_key
        target = self._live_candidacy(claim_key)
        if target is None:
            birth = self._birth_record(claim_key)
            if birth is not None:
                for other in self._candidacies:
                    if other == claim_key:
                        continue
                    live = self._live_candidacy(other)
                    if live is not None and _birth_match(
                            birth, self._birth_record(other)):
                        if claim_key in live.get("exited", []):
                            # The re-merge bar (design
                            # section 2): a duplicate that
                            # took the exit may not merge
                            # into the same candidacy again.
                            raise ValueError(
                                "this duplicate took the "
                                "exit from that candidacy "
                                "and may not re-merge into "
                                "it (design section 2)")
                        target_claim, target = other, live
                        if claim_key not in target["duplicates"]:
                            target["duplicates"].append(claim_key)
                        break
        if target is None:
            target = {
                "number": len(self._candidacies.get(
                    claim_key, [])) + 1,
                "filer": [actor_keys[0], actor_keys[1]],
                "packet": {"sources": packet_sources,
                           "associations": packet_assocs,
                           "mechanics": [],
                           "source_flags": []},
                "contributors": [], "duplicates": [],
                "outcome": None}
            if refiling_record is not None:
                target["refiling"] = refiling_record
                if materiality_value is not None:
                    target["materiality"] = materiality_value
            self._candidacies.setdefault(claim_key, []).append(
                target)
            assoc.stage = 2
            return {"candidacy": target["number"],
                    "merged": False, "candidate": claim_key}
        for pair in packet_sources:
            if pair not in target["packet"]["sources"]:
                target["packet"]["sources"].append(pair)
        for a in packet_assocs:
            if a not in target["packet"]["associations"]:
                target["packet"]["associations"].append(a)
        target["packet"]["associations"].sort()
        actor_pair = [actor_keys[0], actor_keys[1]]
        if actor_pair != target["filer"] and \
                actor_pair not in target["contributors"]:
            target["contributors"].append(actor_pair)
        return {"candidacy": target["number"], "merged": True,
                "candidate": target_claim}

    def contradict(self, claim_key, contradiction_id, reason, *,
                   source_id):
        """Record a contradiction with its contradictor.

        Anyone may doubt -- that is the mechanism -- but doubt is
        attributable: source and non-empty reason on the record.
        """
        claim_key = _label(claim_key, "claim_key")
        contradiction_id = _label(contradiction_id, "contradiction_id")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate records no "
                "contradiction, and no caller may sign "
                "under that name (design section 3)")
        if not isinstance(reason, str) or not reason.strip() \
                or len(reason) > 10000:
            raise ValueError(
                "reason must be a non-empty string <= 10000 chars")
        assoc = self.associations[claim_key]
        if assoc.status == "superseded":
            raise ValueError("superseded tombstone: contradict the head "
                             f"{self.canonical_head(claim_key)!r}")
        if assoc.status == "retired":
            raise ValueError(f"{claim_key!r} is retired: "
                             f"{assoc.retired_reason}")
        if contradiction_id in assoc.contradictions:
            raise ValueError(f"duplicate contradiction {contradiction_id!r}")
        # FIX (claim 9): a resolved doubt is not re-filed by the
        # hand that filed it. resolve() deletes the record and
        # the old code kept no memory of the cycle, so one
        # contradictor could contradict, be answered with a
        # false_alarm, and re-file the same id forever -- each
        # cycle demoting the claim again. The events remember:
        # an earlier contradict event for this id from a hand
        # sharing a key with this caller, with a resolve event
        # for the same id standing on the record, bars the
        # re-filing. A new hand, or a new doubt, is untouched --
        # anyone may still doubt.
        filed_before = any(
            e[0] == "contradict" and e[1] == claim_key
            and e[2] == contradiction_id
            and set((e[3], e[4])) & set(source_keys)
            for e in self.events)
        if filed_before and any(
                e[0] == "resolve" and e[1] == claim_key
                and e[2] == contradiction_id
                for e in self.events):
            raise ValueError(
                f"contradiction {contradiction_id!r} was already "
                "filed by this hand and resolved: a resolved "
                "doubt is not re-filed under the same id")
        if assoc.status != "disputed":
            assoc.disputed_from = assoc.status
        assoc.contradictions[contradiction_id] = {
            "reason": reason, "source_id": source_id,
            "source_keys": source_keys}
        if assoc.status == "working":
            assoc.demotions += 1
        assoc.status = "disputed"
        self.events.append(
            ("contradict", claim_key, contradiction_id, source_id,
             source_keys[0]))
        self._log_transition("contradict", claim_key, source_id,
                             reason)
        return assoc.status

    def resolve(self, claim_key, contradiction_id, *, source_id,
                disposition="false_alarm", reason=""):
        """Resolve a contradiction with provenance and disposition.

        Restoration is not re-graduation: a working claim demoted by
        contradictions that all resolve as false alarms returns to
        working with its root set still spent. A sustained
        disposition returns it to quarantine, where the consuming
        gate requires a fresh root. Unknown ids are refused.
        Authority: false_alarm is the contradictor's withdrawal or
        the keeper's; sustained is the keeper's alone, so a
        contradictor cannot spend a claim's root set and an owner
        cannot clear genuine third-party doubt. No default source:
        a stranger's resolution is never logged as the keeper's.
        """
        claim_key = _label(claim_key, "claim_key")
        contradiction_id = _label(contradiction_id, "contradiction_id")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate resolves no "
                "contradiction, and no caller may sign "
                "under that name (design section 3)")
        if disposition not in ("false_alarm", "sustained"):
            raise ValueError("disposition must be false_alarm or sustained")
        assoc = self.associations[claim_key]
        if assoc.status == "superseded":
            raise ValueError("superseded tombstone: resolve on the head "
                             f"{self.canonical_head(claim_key)!r}")
        if assoc.status == "retired":
            raise ValueError(f"{claim_key!r} is retired: "
                             f"{assoc.retired_reason}")
        if contradiction_id not in assoc.contradictions:
            raise ValueError(f"unknown contradiction {contradiction_id!r}")
        contradictor = assoc.contradictions[contradiction_id]
        transition_reason = disposition
        # Joint 2, design section 4: a dispute that names a retired
        # claim is retirement-affected. Retiring a claim closes
        # nothing, and closing such a dispute afterwards follows
        # the same co-action discipline as retirement itself --
        # standing resolution requests plus this call, over the
        # SURVIVING claim's eligible roots, recusal included --
        # and the resolution must answer the dispute's substance:
        # a reason of its own, never the retirement reason repeated.
        affected = self.associations.get(contradiction_id)
        if affected is not None and affected.status == "retired":
            cleaned = _clean_reason(reason, "resolution reason")
            if cleaned == affected.retired_reason:
                raise ValueError(
                    "the resolution must answer the dispute's "
                    "substance; the retirement reason is not an "
                    "answer")
            transition_reason = f"{disposition}: {cleaned}"
            fence_pairs, _ = self._fence_roots(claim_key)
            groups, eligible = _fence_groups(fence_pairs)
            requests = [(e[4], e[3]) for e in self.events
                        if e[0] == "resolve_request"
                        and e[1] == claim_key
                        and e[2] == contradiction_id]
            start = next(
                (i for i, e in enumerate(self.events)
                 if e[0] == "resolve_request" and e[1] == claim_key
                 and e[2] == contradiction_id and e[3] == KEEPER),
                None)
            if _execution_path(
                    groups, eligible, requests, source_keys,
                    keeper_stake=self._keeper_stake(claim_key),
                    delay_ok=_delay_from(
                        self.events, start, len(self.events))
                    ) is None:
                raise ValueError(
                    "resolution after retirement needs the "
                    "co-action of design section 2: file a "
                    "resolution request (request_resolution) and "
                    "complete a path over the surviving claim's "
                    "eligible roots")
        if disposition == "sustained" and source_id != KEEPER:
            raise ValueError(
                "sustained disposition is the keeper's alone")
        # Withdrawing a contradiction is an authority act (v7): the
        # contradictor is recognised by a DIRECTLY shared key, not
        # by a transitive bridge and not by full-key equality alone
        # -- the ᾳ who filed the doubt may withdraw it typing α.
        if disposition == "false_alarm" and source_id != KEEPER \
                and not (set(source_keys)
                         & set(contradictor["source_keys"])):
            raise ValueError(
                "false_alarm resolution is the contradictor's or "
                "the keeper's")
        del assoc.contradictions[contradiction_id]
        if disposition == "sustained":
            assoc.disputed_from = "quarantine"
            assoc.margin_demoted = False
        if not assoc.contradictions and assoc.status == "disputed":
            restore = assoc.disputed_from == "working"
            assoc.disputed_from = ""
            if restore:
                # Restore re-derives (v7): status returns only if
                # the CURRENT merged evidence still earns it --
                # grouped roots, spent groups, and the margin veto
                # are all asked again, so a restore cannot silently
                # undo a bridge that landed during the dispute.
                hopfield = self.hopfield_margin(claim_key)
                veto = (hopfield["margin_status"] == "degenerate_centroid"
                        or (hopfield["margin"] is not None and
                            hopfield["margin"] < self.margin_threshold))
                if veto:
                    assoc.status = "quarantine"
                    assoc.margin_demoted = True
                elif self._terms_met(claim_key):
                    assoc.status = "working"
                    assoc.margin_demoted = False
                else:
                    assoc.status = "quarantine"
                    assoc.margin_demoted = False
            else:
                assoc.status = "quarantine"
        self.events.append(("resolve", claim_key, contradiction_id,
                            source_id, source_keys[0], disposition))
        self._log_transition("resolve", claim_key, source_id,
                             transition_reason)
        return assoc.status

    # -- joint 2: retirement --------------------------------------------
    def _promotion_time_roots(self, claim_key):
        """(root pairs, promoted?) -- the roots the claim's first
        promotion was earned on, recomputed from the history: the
        roots of the observations that stood when the first
        promote event landed. For a never-promoted claim it
        returns the roots standing now and False -- but fence
        eligibility no longer reads those: _fence_roots freezes
        a never-promoted claim at its creation roots (the
        supersede fence, Dec 25, 2026)."""
        seen, pairs = [], set()
        for e in self.events:
            if e[0] == "observe" and e[2] == claim_key:
                seen.append(e[1])
            elif e[0] == "promote" and e[1] == claim_key:
                for oid in seen:
                    pairs |= self.observations[oid].roots
                return frozenset(pairs), True
        return self.root_keys_for(claim_key), False

    def _creation_roots(self, claim_key):
        """The claim's BIRTH roots (design section 2: "the roots
        in its creation event"): the roots carried by its FIRST
        observation event, and no others. Standing on an
        unpromoted claim belongs to its creators alone (the
        house call on Grok's break #4, fix round 3, Dec 25,
        2026): a later observe() attaches evidence, and the
        attached root still counts for observation and margins,
        but it buys no fence standing -- not for the keeper-born
        claim of R2, whose stranger attachment blocked path (c)
        forever, and not for any other author's unpromoted
        claim, where an attacher could kill the author's narrow
        door and supersede her draft away with the keeper.
        Roots added later count only when a promotion freezes
        the then-current root set (see _fence_roots)."""
        for e in self.events:
            if e[0] == "observe" and e[2] == claim_key:
                return frozenset(self.observations[e[1]].roots)
        return frozenset()

    def _birth_source_keys(self, claim_key):
        """The source key pair of the claim's FIRST observation
        -- who brought the claim into the nursery, whether or
        not that birth minted a root for them (a parents=None
        birth mints none). None where the claim has no
        observation. The promote() gate reads it for one edge
        (fix round 4): a keeper-sourced parents=None birth has
        empty birth roots yet is keeper-born, and counts as
        such -- its fence population is the keeper alone."""
        for e in self.events:
            if e[0] == "observe" and e[2] == claim_key:
                return self.observations[e[1]].source_keys
        return None

    def _fence_roots(self, claim_key):
        """(root pairs, promoted?) for fence purposes: the
        promotion-time roots of a promoted claim; the creation
        roots of a never-promoted one."""
        pairs, promoted = self._promotion_time_roots(claim_key)
        if promoted:
            return pairs, True
        return self._creation_roots(claim_key), False

    def _keeper_stake(self, claim_key):
        """The keeper authored, rooted or disputed this claim:
        the recusal fact of design section 2. History counts
        (the supersede fence, Dec 25, 2026 -- R4): a dispute
        the keeper raised and later resolved is still a dispute
        she held, so resolving her own contradiction does not
        clear the fact. The historical scan walks the claim's
        whole supersedes ancestry (fix round 2, Grok break
        #3): a keeper contradiction on a predecessor is carried
        onto its successor by supersession, and resolving the
        carried copy on the successor must not clear the fact
        either -- the contradict event still names the
        predecessor it was raised on."""
        assoc = self.associations[claim_key]
        if any(KEEPER in pair
               for pair in self.root_keys_for(claim_key)):
            return True
        if any(KEEPER in self.observations[oid].source_keys
               for oid in assoc.observation_ids):
            return True
        if any(KEEPER in v["source_keys"]
               for v in assoc.contradictions.values()):
            return True
        ancestry, stack = set(), [claim_key]
        while stack:
            cur = stack.pop()
            if cur in ancestry or cur not in self.associations:
                continue
            ancestry.add(cur)
            stack += self.associations[cur].supersedes
        return any(e[0] == "contradict" and e[1] in ancestry
                   and e[3] == KEEPER for e in self.events)

    def _retire_event(self, claim_key):
        for e in self.events:
            if e[0] == "retire" and e[1] == claim_key:
                return e
        return None

    def _retired_bases(self, claim_key):
        """The retired claims this claim's standing rests on:
        declared rests followed transitively, each base read at
        its canonical head. Derived at read time, never stored
        (design section 1)."""
        found, seen, stack = set(), set(), list(
            self.rests.get(claim_key, ()))
        while stack:
            base = stack.pop()
            if base in seen:
                continue
            seen.add(base)
            stack += self.rests.get(base, ())
            head, guard = base, set()
            while self.associations[head].superseded_by:
                if head in guard:
                    break
                guard.add(head)
                head = self.associations[head].superseded_by
            if self.associations[head].status == "retired":
                found.add(head)
        return sorted(found)

    def request_retirement(self, claim_key, *, source_id, reason):
        """File a retirement request: an event, attributed, with
        the reason, visible forever (design section 2). Any root
        of the claim, or the keeper, may file one. A request is
        not an execution; filing the same request twice is the
        same request."""
        claim_key = _label(claim_key, "claim_key")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate files no "
                "retirement request, and no caller may "
                "sign under that name (design section 3)")
        reason = _clean_reason(reason)
        assoc = self.associations[claim_key]
        if assoc.status == "superseded":
            raise ValueError(
                f"{claim_key!r} already superseded by "
                f"{assoc.superseded_by!r}: request against the head")
        if assoc.status == "retired":
            event = self._retire_event(claim_key)
            if event is not None and event[2] == source_id \
                    and event[4] == reason:
                return event
            raise ValueError(
                f"{claim_key!r} is already retired; a different "
                "request is a conflict, not a second act")
        if source_id != KEEPER and source_keys[0] not in {
                p[0] for p in self.root_keys_for(claim_key)}:
            raise ValueError(
                "a retirement request is filed by a root of the "
                "claim or by the keeper")
        for e in self.events:
            if e[0] == "retire_request" and e[1] == claim_key \
                    and e[2] == source_id and e[4] == reason:
                return e
        event = ("retire_request", claim_key, source_id,
                 source_keys[0], reason)
        self.events.append(event)
        self._log_transition("retire_request", claim_key,
                             source_id, reason)
        return event

    def retire(self, claim_key, *, source_id, reason):
        """End a claim on the record (design section 2).

        Execution requires a path: (a) the keeper and one eligible
        root, either executing on the other's standing request
        (recusal: a keeper with a stake in the claim may not
        request and execute both); (b) all promotion-time roots
        together, at least two of them eligible; or (c) where no
        eligible root exists, the keeper on the keeper's own
        standing request after the public delay (200 counted
        events -- attributed acts of state by other hands, on
        the delay allowlist; events carry no timestamps here,
        so the count is the provable form of the delay).
        Eligible roots are the promotion-time roots not mapped
        to the keeper (a never-promoted claim's creation roots).
        A root whose call cannot execute files its request
        instead and returns it; the keeper's call never files
        anything silently. Retrying the executed act with
        the same actor and reason returns the original receipt;
        any other second act is a conflict.

        Nothing is deleted. The claim keeps its observations,
        contradictions and spent roots; it leaves the ranking
        geometry, its edges are dropped and recorded, its
        dependents are listed in the event, and claims already
        holding its content inherit its spent roots and open
        disputes. There is no resurrection path in this joint.
        """
        if self._closed_by_live_candidacy(
                _label(claim_key, "claim_key")) is not None:
            raise ValueError(
                "a live candidacy closes every other road: a "
                "candidate leaves quarantine only through the "
                "door, on a verdict (joint 3, section 1)")
        claim_key = _label(claim_key, "claim_key")
        source_label = source_id
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate executes no "
                "retirement, and no caller may sign under "
                "that name (design section 3)")
        reason = _clean_reason(reason)
        assoc = self.associations[claim_key]
        if assoc.status == "retired":
            event = self._retire_event(claim_key)
            if event is not None and event[2] == source_id \
                    and event[4] == reason:
                return event
            raise ValueError(
                f"{claim_key!r} is already retired; a second act "
                "by another hand, or for another reason, is a "
                "conflict")
        if assoc.status == "superseded":
            raise ValueError(
                f"{claim_key!r} already superseded by "
                f"{assoc.superseded_by!r}: retire the head")
        fence_pairs, _ = self._fence_roots(claim_key)
        groups, eligible = _fence_groups(fence_pairs)
        requests = [(e[3], e[2]) for e in self.events
                    if e[0] == "retire_request" and e[1] == claim_key]
        path = _execution_path(
            groups, eligible, requests, source_keys,
            keeper_stake=self._keeper_stake(claim_key),
            delay_ok=_delay_satisfied(self.events, claim_key,
                                      len(self.events)))
        if path is None:
            if source_id == KEEPER:
                raise ValueError(
                    "retirement authority: the keeper executes "
                    "with an eligible root's standing request, "
                    "with all promotion-time roots together, or "
                    "-- where no eligible root exists -- on the "
                    "keeper's own request after the public delay; "
                    "none stands for "
                    f"{claim_key!r}")
            if source_keys[0] in {p[0] for p in
                                  self.root_keys_for(claim_key)}:
                # The original label, not the folded full key:
                # request_retirement derives the bare key from
                # what it is given, and the full key of a bridged
                # spelling (αι for ᾳ) derives the wrong bare.
                return self.request_retirement(
                    claim_key, source_id=source_label, reason=reason)
            raise ValueError(
                "retirement authority: source must be the keeper "
                f"or a root of {claim_key!r}")
        dependents = _dependents(
            {k: list(a.supersedes)
             for k, a in self.associations.items()},
            self.edges, self.rests,
            {k: self.root_keys_for(k) for k in self.associations},
            claim_key)
        assoc.status = "retired"
        assoc.retired_reason = reason
        assoc.disputed_from = ""
        assoc.margin_demoted = False
        for key in [k for k in self.edges if claim_key in k]:
            del self.edges[key]
            self.edge_sources.pop(key, None)
        # FIX (claim 18): the inheritance trigger is exact
        # content, not the folded content key (see observe()):
        # a fold collision must not import this claim's spent
        # roots into an unrelated claim at retirement either.
        # FIX (Claude claim B): exact means the _inherit_key
        # match (case folded, whitespace collapsed, accents
        # distinct), as in observe().
        # FIX (Claude é): the key NFC-normalises (see
        # _inherit_key), so canonically identical spellings
        # inherit at the sweep too.
        own_keys = {_inherit_key(self.observations[oid].content)
                    for oid in assoc.observation_ids}
        for other in sorted(self.associations):
            if other == claim_key:
                continue
            other_assoc = self.associations[other]
            if other_assoc.status not in ("quarantine", "working",
                                          "disputed"):
                continue
            if own_keys & {_inherit_key(
                    self.observations[oid].content)
                    for oid in other_assoc.observation_ids}:
                self._inherit_retired(other, claim_key)
        event = ("retire", claim_key, source_id, source_keys[0],
                 reason, json.dumps(list(dependents)))
        self.events.append(event)
        self._log_transition("retire", claim_key, source_id, reason)
        self._recheck_margins()
        return event

    def request_resolution(self, claim_key, contradiction_id, *,
                           source_id, reason):
        """File a resolution request for a retirement-affected
        dispute (design section 4): an event, attributed, with
        the reason the dispute should be answered on."""
        claim_key = _label(claim_key, "claim_key")
        contradiction_id = _label(contradiction_id,
                                  "contradiction_id")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate files no "
                "resolution request, and no caller may "
                "sign under that name (design section 3)")
        reason = _clean_reason(reason, "resolution reason")
        assoc = self.associations[claim_key]
        if assoc.status in ("superseded", "retired"):
            raise ValueError(
                f"{claim_key!r} is {assoc.status}: its disputes "
                "are not resolved by request")
        if contradiction_id not in assoc.contradictions:
            raise ValueError(
                f"unknown contradiction {contradiction_id!r}")
        if source_id != KEEPER and source_keys[0] not in {
                p[0] for p in self.root_keys_for(claim_key)}:
            raise ValueError(
                "a resolution request is filed by a root of the "
                "claim or by the keeper")
        for e in self.events:
            if e[0] == "resolve_request" and e[1] == claim_key \
                    and e[2] == contradiction_id \
                    and e[3] == source_id and e[5] == reason:
                return e
        event = ("resolve_request", claim_key, contradiction_id,
                 source_id, source_keys[0], reason)
        self.events.append(event)
        self._log_transition("resolve_request", claim_key,
                             source_id, reason)
        return event

    def rest_on(self, dependent, base, *, source_id):
        """Declare that one claim rests on another: the
        dependent's standing is premised on the base. Observing
        cannot say this (a parent from another claim is refused
        as laundering), so the declaration is its own act, by
        the keeper or a root of the dependent. A dependent whose
        base retires cannot (re)promote -- blockage follows the
        declared support, and the declaration may be made before
        or after the base retires."""
        dependent = _label(dependent, "dependent")
        base = _label(base, "base")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate declares no "
                "rest, and no caller may sign under that "
                "name (design section 3)")
        if dependent == base:
            raise ValueError("a claim cannot rest on itself")
        dep = self.associations[dependent]
        bas = self.associations[base]
        if dep.status == "retired":
            raise ValueError(f"{dependent!r} is retired: "
                             f"{dep.retired_reason}")
        if bas.status == "superseded":
            raise ValueError(
                f"{base!r} is superseded: rest on the canonical "
                f"head {self.canonical_head(base)!r}")
        if source_id != KEEPER and source_keys[0] not in {
                p[0] for p in self.root_keys_for(dependent)}:
            raise ValueError(
                "a rest is declared by the keeper or a root of "
                "the dependent")
        if base in self.rests.get(dependent, ()):
            for e in self.events:
                if e[0] == "rest_on" and e[1] == dependent \
                        and e[2] == base:
                    return e
        seen, stack = set(), [base]
        while stack:
            cur = stack.pop()
            if cur == dependent:
                raise ValueError("a rest cannot cycle")
            if cur in seen:
                continue
            seen.add(cur)
            stack += self.rests.get(cur, ())
        self.rests.setdefault(dependent, set()).add(base)
        event = ("rest_on", dependent, base, source_id,
                 source_keys[0])
        self.events.append(event)
        return event

    def contest(self, claim_a, claim_b, *, actor):
        """Link two candidates pointing opposite ways
        (design section 7): a contests pointer, a peer's
        signed act, recorded as an event of the kind
        "contest" on the snapshot log -- the working
        string is the slice's drafting placeholder
        (contests slice, Dec 28, 2026; the settled name
        is Patrick's). Any peer may add the link: no
        standing on either candidate is required, and
        no prior contradict() -- opposition is asserted
        by the linking itself, the pointer being the
        section's weakest signal. It witnesses nothing
        and displaces nothing, and mechanics never
        derives one: whether two claims contest is a
        peer's signed act (section 7), not a mechanics
        finding (section 2). The actor rides the event
        as its own key pair, read back at replay by
        _event_actor; a snapshot whose contest actor is
        not one key's own pair is refused at validation.
        The link names claims, not candidacies: it
        stands on the pair, visible to the grader of
        either through contests(). A claim cannot
        contest itself (a two-claim event names two
        claims, on the rest_on precedent). Duplicate
        links are second assertions -- second events,
        no added weight: the design text is silent on
        duplicates and on self-links, and no semantics
        ride on either here."""
        claim_a = _label(claim_a, "claim_a")
        claim_b = _label(claim_b, "claim_b")
        actor_keys = _label_keys(actor, "actor")
        actor = actor_keys[1]
        if actor_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate signs no "
                "contests pointer, and no caller may "
                "sign under that name (design section 3)")
        if claim_a == claim_b:
            raise ValueError("a claim cannot contest itself")
        for key in (claim_a, claim_b):
            if key not in self.associations:
                raise ValueError(
                    f"unknown claim {key!r}: a contests "
                    "pointer names two candidates on the "
                    "record, and no dangling pointer is "
                    "constructible")
        event = ("contest", claim_a, claim_b, actor,
                 actor_keys[0])
        self.events.append(event)
        return event

    def contests(self, claim_key):
        """The contests pointers standing on a candidate
        (design section 7), oldest first: every contest
        event naming the claim, on either side, with the
        pair it links and the actor who linked it. The
        grader of either candidate pulls the same links:
        the read is keyed by either side and returns the
        same records. Pointers are events, and stay
        visible."""
        claim_key = _label(claim_key, "claim_key")
        return [{"claims": [e[1], e[2]], "actor": e[3]}
                for e in self.events
                if e[0] == "contest"
                and claim_key in (e[1], e[2])]

    def audit(self, claim_key):
        """The explicit audit/history path (checker ruling on
        Q1): a retired claim is reachable here, flagged, with its
        reason -- never through ordinary memory service. Its own
        contradictions read with the standing
        "moot-by-retirement", a display standing, not a stored
        status; a live claim's read "open"."""
        claim_key = _label(claim_key, "claim_key")
        assoc = self.associations[claim_key]
        return {
            "status": assoc.status,
            "retired_reason": assoc.retired_reason,
            "contradictions": {
                cid: {"standing": "moot-by-retirement"
                      if assoc.status == "retired" else "open",
                      "reason": v["reason"],
                      "source_id": v["source_id"]}
                for cid, v in assoc.contradictions.items()},
        }

    def retirement_requests(self, claim_key):
        """The standing retirement requests for a claim, oldest
        first: requests are events, and stay visible."""
        claim_key = _label(claim_key, "claim_key")
        return [{"actor": e[2], "reason": e[4]} for e in self.events
                if e[0] == "retire_request" and e[1] == claim_key]

    def resolution_requests(self, claim_key, contradiction_id=None):
        """The standing resolution requests for a claim (or one
        dispute), oldest first."""
        claim_key = _label(claim_key, "claim_key")
        if contradiction_id is not None:
            contradiction_id = _label(contradiction_id,
                                      "contradiction_id")
        return [{"actor": e[3], "contradiction_id": e[2],
                 "reason": e[5]} for e in self.events
                if e[0] == "resolve_request" and e[1] == claim_key
                and (contradiction_id is None
                     or e[2] == contradiction_id)]

    def consolidate(self, claim_a, claim_b, *, source_id, strength=1.0):
        """Explicit Hebbian edge event: Oja decay, hard cap, provenance.

        The only way edge weights change. Retrieval alone never calls
        this, so the store cannot confirm its own rankings. Echo
        control: one source, under any spelling sharing either key,
        pushes an edge once per direction per
        decay epoch -- fifty calls from one source are one push,
        not fifty; a fresh source, the opposite direction, or a
        decay epoch between pushes is a new event.
        """
        claim_a = _label(claim_a, "claim_a")
        claim_b = _label(claim_b, "claim_b")
        if claim_a == claim_b:
            raise ValueError("no self-edges")
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate pushes no "
                "edge, and no caller may sign under that "
                "name (design section 3)")
        strength = _bounded(strength, -1.0, 1.0, "strength")
        for key in (claim_a, claim_b):
            if self.associations[key].status == "superseded":
                raise ValueError("no edges to a superseded tombstone")
            if self.associations[key].status == "retired":
                raise ValueError("no edges to a retired claim")
        key = tuple(sorted((claim_a, claim_b)))
        old = self.edges.get(key, 0.0)
        sign = (strength > 0) - (strength < 0)
        pushed = self.edge_sources.setdefault(key, set())
        if sign and _pushed_before(pushed, source_keys, sign):
            # The echo's spelling is kept: it may be the one that
            # links the source's next spelling to this push.
            pushed.add((*source_keys, sign))
            self.events.append(("consolidate_echo", claim_a, claim_b,
                                source_id, source_keys[0],
                                repr(strength)))
            return old
        # Gemini decay rule (Dec 21 2026): positive strength grows
        # toward the cap; negative strength is a true nonnegative
        # decay -- it multiplies the existing edge toward zero and
        # can never create a negative weight (from old=0 it stays
        # 0; old=0.1, eta=0.1, strength=-1 stores 0.09). Rejecting
        # negative strength would remove pairwise weakening, and
        # clamping a symmetric formula would mask a backwards one.
        if strength >= 0.0:
            updated = old + self.oja_eta * strength * (1.0 - old)
        else:
            updated = old * (1.0 + self.oja_eta * strength)
        self.edges[key] = max(0.0, min(self.edge_cap, updated))
        if sign:
            pushed.add((*source_keys, sign))
        self.events.append(("consolidate", claim_a, claim_b, source_id,
                            source_keys[0], repr(strength)))
        return self.edges[key]

    def decay_edges(self, rate, *, source_id):
        """Explicit edge decay: provenance-bearing, status-neutral.

        Decay shrinks ranking glue only; it never promotes, demotes,
        or deletes a claim. Rate is bounded in [0, 1]; edges that
        decay below 1e-12 are pruned and the event is logged.
        """
        source_keys = _label_keys(source_id, "source_id")
        source_id = source_keys[1]
        if source_keys[1] == "dot":
            raise ValueError(
                "'dot' is reserved: the gate decays no "
                "edge, and no caller may sign under that "
                "name (design section 3)")
        rate = _bounded(rate, 0.0, 1.0, "rate")
        kept = {}
        for key, weight in self.edges.items():
            shrunk = weight * (1.0 - rate)
            if abs(shrunk) >= 1e-12:
                kept[key] = shrunk
        self.edges = kept
        # Decay is a new epoch: sources may push again after it.
        self.edge_sources = {}
        self.events.append(("decay_edges", str(rate), source_keys[1],
                            source_keys[0]))
        return dict(self.edges)

    # -- snapshot / rollback ---------------------------------------------
    def _config(self):
        return {"min_roots": self.min_roots,
                "margin_threshold": self.margin_threshold,
                "beta": self.beta, "decay": self.decay,
                "fan_strength": self.fan_strength, "alpha": self.alpha,
                "tau": self.tau, "noise": self.noise,
                "edge_cap": self.edge_cap, "oja_eta": self.oja_eta}

    def _canonical_state(self):
        return {
            "version": SNAPSHOT_VERSION,
            "mark": self._mark,
            "receipt_mark": self._receipt_mark,
            "config": self._config(),
            "observations": {
                obs_id: {
                    "claim_key": o.claim_key, "content": o.content,
                    "source_id": o.source_id,
                    "source_keys": list(o.source_keys),
                    "parents": None if o.parents is None else list(o.parents),
                    "observed_at": o.observed_at,
                    "vector": list(o.vector), "cues": list(o.cues),
                    "roots": [list(p) for p in sorted(o.roots)],
                    "independent": o.independent,
                    # FIX (round 2, claim 2): the corrects key
                    # exists ONLY on an observation born with an
                    # explicit corrects= citation, on the
                    # retired_reason precedent below -- a
                    # pre-round-2 observation shape is untouched
                    # for every other observation.
                    **({"corrects": o.corrects}
                       if o.corrects else {}),
                } for obs_id, o in sorted(self.observations.items())},
            "associations": {
                key: {"status": a.status,
                      "observation_ids": sorted(a.observation_ids),
                      "contradictions": {
                          cid: {"reason": v["reason"],
                                "source_id": v["source_id"],
                                "source_keys": list(v["source_keys"])}
                          for cid, v in sorted(
                              a.contradictions.items())},
                      "promotions": a.promotions,
                      "demotions": a.demotions,
                      "superseded_by": a.superseded_by,
                      "supersedes": sorted(a.supersedes),
                      "consumed_roots": [list(p) for p in sorted(
                          a.consumed_roots)],
                      "disputed_from": a.disputed_from,
                      "margin_demoted": a.margin_demoted,
                      "stage": a.stage,
                      # Joint 2: the reason key exists ONLY on a
                      # retired claim, so a pre-joint association
                      # shape is untouched for every other status
                      # and a retired claim without one is a shape
                      # rollback refuses outright.
                      **({"retired_reason": a.retired_reason}
                         if a.status == "retired" else {}),
                      **({"gate_flag": a.gate_flag}
                         if a.gate_flag else {}),
                      # Round 3 (claim 2): the inherited-from
                      # set rides only while non-empty, on the
                      # gate_flag precedent; rollback derives
                      # it from the history and the derivation
                      # wins over the record.
                      **({"inherited_from":
                          sorted(a.inherited_from)}
                         if a.inherited_from else {})}
                for key, a in sorted(self.associations.items())},
            "rests": [[dep, base] for dep in sorted(self.rests)
                      for base in sorted(self.rests[dep])],
            "edges": [[a, b, w] for (a, b), w in sorted(self.edges.items())],
            "edge_sources": [[a, b, sorted(list(x) for x in srcs)]
                             for (a, b), srcs in
                             sorted(self.edge_sources.items()) if srcs],
            "events": [list(e) for e in self.events],
            "retrievals": self.retrievals,
            "candidacies": {
                key: [{"number": c["number"],
                       "filer": list(c["filer"]),
                       "packet": {
                           "sources": [[list(s[0]), s[1]]
                                       for s in
                                       c["packet"]["sources"]],
                           "associations": list(
                               c["packet"]["associations"]),
                           "mechanics": copy.deepcopy(
                               c["packet"]["mechanics"]),
                           "source_flags": copy.deepcopy(
                               c["packet"]["source_flags"])},
                       "contributors": [list(p) for p in
                                        c["contributors"]],
                       "duplicates": list(c["duplicates"]),
                       "outcome": c["outcome"],
                       **({"moot": copy.deepcopy(c["moot"])}
                          if "moot" in c else {}),
                       **({"withdrawals": copy.deepcopy(
                           c["withdrawals"])}
                          if "withdrawals" in c else {}),
                       **({"exits": copy.deepcopy(c["exits"])}
                          if "exits" in c else {}),
                       **({"exited": list(c["exited"])}
                          if "exited" in c else {}),
                       **({"notes": copy.deepcopy(c["notes"])}
                          if "notes" in c else {}),
                       **({"refusal": copy.deepcopy(
                           c["refusal"])}
                          if "refusal" in c else {}),
                       **({"not_reopened": copy.deepcopy(
                           c["not_reopened"])}
                          if "not_reopened" in c else {}),
                       **({"refiling": copy.deepcopy(
                           c["refiling"])}
                          if "refiling" in c else {}),
                       **({"materiality": c["materiality"]}
                          if "materiality" in c else {})}
                      for c in cands]
                for key, cands in sorted(self._candidacies.items())
                if cands},
            "presentations": dict(sorted(self._presentations.items())),
            "verdicts": copy.deepcopy(self._verdicts),
        }

    def canonical_hash(self):
        """Order-independent hash of the memory, not of its arrival.

        Events and retrieval counts are history, not state, so they
        are excluded: the same observations, statuses, edges and
        config hash identically however they arrived. The snapshot
        hash (below) covers history too and is the rollback guard.
        """
        state = self._canonical_state()
        state.pop("events")
        state.pop("retrievals")
        state.pop("mark")
        state.pop("receipt_mark")
        blob = json.dumps(state, sort_keys=True, allow_nan=False).encode()
        return hashlib.sha256(blob).hexdigest()

    def snapshot(self):
        state = self._canonical_state()
        blob = json.dumps(state, sort_keys=True, allow_nan=False).encode()
        return {"sha256": hashlib.sha256(blob).hexdigest(), "state": state,
                "transition_log": [dict(e)
                                   for e in self.transition_log]}

    def _replay_events(self, state, obs, assocs, bad):
        """Replay history; final state must be its exact result.

        Hermes validator joint: a rehashed snapshot whose events do
        not produce its associations/edges is refused -- erased
        contradict/resolve/consolidate history, forged promotions,
        shrunk consumed roots, uncarried supersession disputes and
        forged edge weights all fail here. What replay cannot catch
        is a fully self-consistent fabrication (renamed roots,
        invented observations): the hash is a checksum, not
        authentication; signed snapshots are the boundary.
        """
        replay = {}
        seen_obs = set()
        retrieve_events = 0
        # Gate flags derived by this replay (F1): claim ->
        # the dot crossing's packet hash, for every v10 dot
        # promotion the attached gate state cannot verify
        # because it is absent. Read by rollback() after
        # the load; the derivation is authoritative over
        # any flag a snapshot records.
        self._replay_gate_flags = {}
        self._replay_inherited_from = {}
        edges, edge_sources = {}, {}
        # Joint 2 replay state: promotion-time roots per claim,
        # standing requests, declared rests -- all re-derived from
        # the events, so a forged retirement must satisfy the same
        # authority here that retire() applied live.
        promo_pairs = {}
        first_pairs = {}
        retire_requests, resolve_requests = {}, {}
        supersede_requests = {}
        rests = {}

        def assoc(key):
            return replay.setdefault(key, {
                "status": "quarantine", "observation_ids": [],
                "contradictions": {}, "promotions": 0, "demotions": 0,
                "superseded_by": "", "supersedes": [],
                "consumed_roots": set(), "disputed_from": "",
                "margin_demoted": False, "retired_reason": "",
                "inherited_from": set()})

        def content_keys(key):
            return {_content_key(obs[i]["content"])
                    for i in replay[key]["observation_ids"]}

        def inherit_retired(target_key, retired_key):
            """The replay twin of _inherit_retired: same unions,
            same prefixing, no demotion count (the retirement is
            the record). FIX (round 3, claim 2): the same
            once-per-pair record as live -- the pair is marked
            only after the carry, so a prefix-overflow refusal
            in live has its twin here (the length check lives
            in the live body; replay's carry is bound by the
            state record it validates)."""
            source = replay[retired_key]
            target = replay[target_key]
            if retired_key in target["inherited_from"]:
                return
            carried, taken = [], set(target["contradictions"])
            for cid, src in source["contradictions"].items():
                carried_id = cid
                while carried_id in taken:
                    carried_id = f"{retired_key}:{carried_id}"
                    if len(carried_id) > 128:
                        bad("carried contradiction id too long")
                taken.add(carried_id)
                carried.append((carried_id, src))
            target["consumed_roots"] |= source["consumed_roots"]
            if carried:
                if target["status"] != "disputed":
                    target["disputed_from"] = target["status"]
                    target["status"] = "disputed"
                target["contradictions"].update(carried)
            target["inherited_from"].add(retired_key)

        def roots_seen(key):
            roots = set()
            for oid in replay[key]["observation_ids"]:
                roots |= {tuple(p) for p in obs[oid]["roots"]}
            return roots

        def fence_pairs(key):
            """The replay twin of _fence_roots: promotion-time
            roots for a promoted claim; for a never-promoted one
            its BIRTH roots -- the first observation's roots,
            frozen (fix round 3, the house call on Grok's break
            #4): attachments replay as evidence, never as
            standing."""
            if key in promo_pairs:
                return promo_pairs[key]
            return first_pairs.get(key, set())

        def stake_at(key, upto):
            """The replay twin of _keeper_stake at event position
            `upto`, the historical contradiction scan included
            (R4: history counts) and walking the claim's
            supersedes ancestry, as the live twin does (fix
            round 2, Grok break #3)."""
            a = replay[key]
            ancestry, stack = set(), [key]
            while stack:
                cur = stack.pop()
                if cur in ancestry or cur not in replay:
                    continue
                ancestry.add(cur)
                stack += replay[cur]["supersedes"]
            return any(KEEPER in pair
                       for pair in roots_seen(key)) \
                or any(KEEPER in obs[i]["source_keys"]
                       for i in a["observation_ids"]) \
                or any(KEEPER in src
                       for src in a["contradictions"].values()) \
                or any(x[0] == "contradict" and x[1] in ancestry
                       and x[3] == KEEPER
                       for x in state["events"][:upto])

        def terms_met(key):
            a = replay[key]
            roots, spent = _term_counts(roots_seen(key),
                                        a["consumed_roots"])
            return a["promotions"] >= 1 and roots >= self.min_roots \
                and spent >= self.min_roots

        def margin_veto(key):
            centroids, degenerate = {}, set()
            for k, a in replay.items():
                if a["status"] in ("superseded", "retired"):
                    continue
                # FIX (round 3, claim 1): one representative
                # vector per root GROUP, exactly as live
                # _centroids computes it (the round-2 claim-5
                # rule): the first recorded presentation
                # speaking for the group represents it, and a
                # copy speaks for its parents' groups without
                # a vote of its own. This body still averaged
                # EVERY observation's vector, so a claim whose
                # copies cancelled its origins in the raw mean
                # read degenerate here while live measured a
                # clean centroid -- and its honest promote
                # failed its own rollback ("promote event does
                # not pass the gate in replay").
                pairs = set()
                per_obs = {}
                for oid in a["observation_ids"]:
                    own = {tuple(p) for p in obs[oid]["roots"]} \
                        or {tuple(obs[oid]["source_keys"])}
                    per_obs[oid] = own
                    pairs |= own
                if not pairs:
                    continue
                name_of, _groups = _group_pairs(pairs)
                by_group = {}
                for oid in a["observation_ids"]:
                    v = obs[oid]["vector"]
                    if not v:
                        continue
                    for p in per_obs[oid]:
                        g = name_of[p]
                        if g not in by_group:
                            by_group[g] = v
                if not by_group:
                    continue
                vectors = list(by_group.values())
                mean = [math.fsum(v[d] for v in vectors)
                        / len(vectors)
                        for d in range(len(vectors[0]))]
                if math.sqrt(math.fsum(v * v for v in mean)) < 1e-12:
                    degenerate.add(k)
                else:
                    centroids[k] = _finite_vector(mean)
            if key in degenerate:
                return True
            if key not in centroids or len(centroids) < 2:
                return False
            cue = centroids[key]
            self_score = math.fsum(x * x for x in cue)
            rival = max(math.fsum(x * y for x, y in zip(cue, c))
                        for k, c in centroids.items() if k != key)
            return self_score - rival < self.margin_threshold

        pending_bridges = {}
        first_oid = {}
        first_obs_index = {}
        replay_open_index = {}
        replay_candidacies = {}
        replay_verdicts = {}
        replay_presentations = {}
        replay_stage = {}
        verdict_event_counts = {}
        verdict_event_at = {}
        # The working intervals of every claim a candidacy
        # packet names as an association, tracked across
        # the walk: the refusal-attempt notes' empty-shelf
        # condition is temporal, and only the replayed
        # history can prove a moment it held (slice D fix
        # round 2, Grok's break 1).
        note_shelf_claims = set()
        for _lst in state["candidacies"].values():
            for _c in _lst:
                note_shelf_claims.update(
                    _c["packet"]["associations"])
        shelf_transitions = {a: [] for a in note_shelf_claims}
        shelf_working = {a: False for a in note_shelf_claims}
        # Present events by claim, and the birth-twin
        # groups: a candidacy's packet changes only at a
        # present on its own claim or a birth-twin's, so
        # the last such present before a verdict is what
        # makes the final packet the window's packet.
        present_indices_by_claim = {}
        for _i, _e in enumerate(state["events"]):
            if _e[0] == "present":
                present_indices_by_claim.setdefault(
                    _e[1], []).append(_i)

        def birth_pair(key):
            oid = first_oid.get(key)
            if oid is None:
                return None
            return (frozenset(obs[oid]["source_keys"]),
                    _content_key(obs[oid]["content"]))

        def state_candidacy(claim, number):
            """The candidacy record state carries for this
            claim and number: the packet and the moot record
            ride state (the packet precedent), and replay
            reads them to enforce the live rules on the
            events that claim them."""
            for c in state["candidacies"].get(claim, []):
                if c["number"] == number:
                    return c
            return None

        def receipt_verified(claim, sc, prior_rec,
                             r_idx, rec_event, opened,
                             end):
            """The receipted discharge, verified
            (receipted-event slice, Dec 28, 2026): the
            stamp checked against the record, the
            discharge never re-judged. Every element
            the live door stamped is re-derived or
            re-found, and any failure refuses -- the
            discharge does not stand on a bad receipt:

            - the receipt stands inside this
              candidacy's lifetime (after its opening,
              before its close) and on the new side of
              the receipt boundary -- receipts exist
              only post-slice;
            - the ground it answers is the ground of
              the refusal it names, and the prior
              refusal's hash names the refusal record
              of the candidacy this re-filing answered
              (found standing by the caller);
            - the recorded root-and-filer sets EQUAL
              the sets derived from state at the
              receipt's position -- the roots on the
              claim's observations standing before the
              receipt, the filers of its candidacies
              opened before it (the design check's
              load-bearing amendment: recorded sets can
              lie, so the stamp is checked against the
              record, and a receipt recording empty
              sets where the derived sets are not empty
              proves nothing);
            - both referenced lines stand on the
              packet, found by their content hashes,
              and are the governing lines at the prefix
              they complete -- a later line for the
              same check inside that prefix would
              supersede one, and fails the receipt;
            - each line's checker as recorded on the
              receipt is the line's own checker, and
              the joint pass holds at that prefix under
              the DERIVED sets (_joint_pass_at: each
              line counts, each checker independent of
              the derived roots and filers, both on the
              one anchor) -- the checker is plural, and
              independence is verified per line;
            - the anchor on the receipt is the anchor
              the governing lines stand on;
            - the packet version on the receipt names
              a packet this packet has carried with
              exactly the completing mechanics prefix
              (_packet_version_with_mechanics).

            Later mechanics lines after the completing
            prefix -- a fail recorded the next day --
            do not reach this verification: the
            discharge is a fact of its moment, as a
            reopened verdict is a fact of its signing
            (break 2's priced choice, stated here
            before its pin asserts it)."""
            import json as _json
            try:
                if r_idx <= opened or r_idx >= end \
                        or r_idx < state["receipt_mark"]:
                    return False
                if rec_event[5] != "inadmissibility" \
                        or rec_event[5] \
                        != prior_rec.get("ground") \
                        or rec_event[4] != _record_hash(
                            prior_rec):
                    return False
                rec_roots = _json.loads(rec_event[6])
                rec_filers = _json.loads(rec_event[7])
                rec_anchor = _json.loads(rec_event[8])
                rec_refs = _json.loads(rec_event[9])
                events = state["events"]
                derived_roots = set()
                for j in range(r_idx):
                    e2 = events[j]
                    if e2[0] == "observe" \
                            and e2[2] == claim:
                        derived_roots |= {
                            tuple(p) for p in
                            obs[e2[1]]["roots"]}
                if not derived_roots and \
                        replay_keeper_only_roots(claim):
                    derived_roots.add(KEEPER_KEYS)
                derived_filers = [
                    c2["filer"] for c2 in
                    state["candidacies"].get(claim, [])
                    if replay_open_index.get(
                        (claim, c2["number"]), r_idx)
                    < r_idx]
                if sorted(rec_roots) != sorted(
                        [list(p) for p in
                         derived_roots]) \
                        or sorted(rec_filers) != sorted(
                            [list(f) for f in
                             derived_filers]):
                    return False
                mechs = sc["packet"]["mechanics"]
                by_hash = {}
                for i, line in enumerate(mechs):
                    by_hash.setdefault(
                        _record_hash(line), i)
                refs = {}
                for entry in rec_refs:
                    if not isinstance(entry, list) \
                            or len(entry) != 3:
                        return False
                    refs[entry[0]] = entry
                if set(refs) != {"containment",
                                 "fidelity"}:
                    return False
                idxs = []
                for k in ("containment", "fidelity"):
                    if refs[k][1] not in by_hash:
                        return False
                    idxs.append(by_hash[refs[k][1]])
                prefix_end = max(idxs)
                latest = {}
                for line in mechs[:prefix_end + 1]:
                    latest[line["check"]] = line
                for k in ("containment", "fidelity"):
                    line = latest.get(k)
                    if line is None \
                            or _record_hash(line) \
                            != refs[k][1] \
                            or list(line["checker"]) \
                            != list(refs[k][2]):
                        return False
                if list(_pass_anchor(
                        latest["containment"])) \
                        != list(rec_anchor):
                    return False
                if not _joint_pass_at(
                        latest, derived_roots,
                        derived_filers,
                        sc["packet"]["sources"]):
                    return False
                return _packet_version_with_mechanics(
                    sc["packet"], prefix_end + 1,
                    rec_event[3])
            except (ValueError, TypeError, KeyError,
                    IndexError, AttributeError):
                return False

        def discharge_verified_state(claim, sc):
            """Amendment 8, the section-5 discharge,
            verified in replay (live record_mechanics):
            the state candidacy is a re-filing answering
            ANOTHER claim's inadmissibility refusal, and
            some prefix of its packet's mechanics lines
            completes the independent pass. The discharge
            is a fact of the moment the pass first stood
            complete, so the judge is a prefix judge: a
            later line does not unwrite it, as a later
            line does not unwrite a reopened verdict.
            A governing line counts only as a pass with
            its anchor receipt on it (_pass_line_counts,
            fix round 5), exactly as the live trigger
            reads it: a discharge recorded on
            receipt-less lines -- every discharge written
            before the round -- does not verify here,
            and the candidacy's stored "discharged"
            materiality is refused the same way a
            suppressed or forged one is. And the
            completing prefix must complete under ONE
            anchor (fix round 6, _joint_pass_at): a
            containment pass under one receipt and a
            fidelity pass under another -- the intra-
            candidacy split across sources -- complete
            nothing at any prefix, so a discharge the
            split earned live before this round does
            not verify here either. The receipt is
            completed in fix round 7: the completing
            prefix must complete under the whole anchor
            -- the same source and the same quote in
            it, each line's identity a source this
            packet carries -- so a discharge claimed on
            identity-less lines, or on lines split
            across sources or across quotes of one
            source, or on a line naming a source the
            packet does not carry, verifies nothing
            here either.

            The independence half of the judgment is
            read against the roots of the CANDIDACY'S
            LIFETIME (fix round 3, Grok's breaks 2 and
            3). Live record_mechanics judges the
            completing line against the roots attached
            at the moment it lands, inside the
            candidacy's lifetime; a mechanics line is
            packet material and carries no event
            position, so the snapshot cannot order the
            lines against the observations inside that
            window. The lifetime set -- every root on
            any observation of the claim standing in
            the record before the candidacy closed (its
            closing execution event, or its own last
            withdrawal, counted off its withdraw
            events), or before the record ends for a
            candidacy still open -- contains every
            root set live could have judged against, so
            no discharge live refused can verify under
            it. A contributor's present() on the live
            candidacy is no boundary: it opens no
            candidacy and closes none (fix round 4,
            Grok's break; reading 10 of Amendment 8's
            notes corrects reading 9's statement of
            the boundary on this point). The one divergence runs
            the safe way: a checker who attaches as a
            root after recording the completing pass
            but before the candidacy closes leaves a
            history live discharged and this judge
            refuses (pin FH7 prices it; BUILD.md names
            the principle). The filers are this
            candidacy's and its elders' -- the sets the
            live trigger read, as of the candidacy's
            opening.

            The receipted road (receipted-event slice,
            Dec 28, 2026) stands in front of this
            judge: where a discharge_receipt event
            stands for the candidacy, receipt_verified
            checks the stamp against the record and
            this lifetime reconstruction is not run --
            FH7's honest-history refusal dies on that
            road, as the proposal said it would,
            because the receipt carries the moment the
            reconstruction could not order. Where no
            receipt stands, a candidacy opened at or
            after the snapshot's receipt boundary is
            post-slice and fails closed (D2), and only
            a candidacy opened before the boundary --
            pre-slice history, no receipt anywhere in
            it -- reaches the lifetime judge below."""
            ref = sc.get("refiling") or {}
            if ref.get("addressee") != "refusal" \
                    or ref.get("prior_claim") in (
                        None, claim):
                return False
            prior = state_candidacy(
                ref["prior_claim"],
                ref["prior_candidacy"])
            if prior is None:
                return False
            rec = prior.get("refusal") or {}
            if rec.get("ground") != "inadmissibility":
                return False
            opened = replay_open_index.get(
                (claim, sc["number"]))
            if opened is None:
                return False
            events = state["events"]
            # The lifetime's end (fix round 4, Grok's
            # break): where the candidacy ended -- its
            # closing execution event, or its own last
            # withdrawal -- or the record's end for a
            # candidacy still open. A contributor's
            # present() on the live candidacy appends
            # a ("present", claim) event but opens no
            # candidacy and closes none; the cap this
            # replaces mistook that event for the next
            # candidacy's opening and truncated the
            # lifetime mid-candidacy, reopening fix
            # round 3's break 2 behind one contributor
            # call.
            end = len(events)
            outcome = sc.get("outcome")
            if outcome == "withdrawn":
                # This candidacy's own withdrawals are
                # the first len(withdrawals) withdraw
                # events for the claim after its
                # opening, and the last of them ends
                # the lifetime. The count is the
                # boundary, not the reason digest: a
                # later candidacy may withdraw under
                # the same reason, and a digest scan
                # taking the last match would run on
                # into its events (pin FI7). A state
                # claiming the outcome with fewer
                # withdraw events than withdrawals on
                # its record leaves the end at the
                # record's end -- the wide, restrictive
                # side.
                count = len(sc.get("withdrawals", []))
                seen = 0
                for j in range(opened + 1, end):
                    e2 = events[j]
                    if e2[0] == "withdraw" \
                            and e2[1] == claim:
                        seen += 1
                        if seen == count:
                            end = j + 1
                            break
            elif outcome in ("promoted", "refused",
                             "mooted", "not_reopened"):
                kind = {"promoted": "promote",
                        "refused": "refuse",
                        "mooted": "moot",
                        "not_reopened":
                            "not_reopened"}[outcome]
                for j in range(opened + 1, end):
                    e2 = events[j]
                    if e2[0] == kind \
                            and e2[1] == claim:
                        end = j + 1
                        break
            receipts = [(j, e) for j, e in
                        enumerate(events)
                        if e[0] == "discharge_receipt"
                        and e[1] == claim
                        and e[2] == str(sc["number"])]
            if receipts:
                # The receipted road (receipted-event
                # slice, Dec 28, 2026): a receipt stands
                # for this candidacy, so the discharge
                # is verified against the stamp, never
                # re-judged -- and a receipt that does
                # not verify verifies nothing. The
                # stated rule: a second receipt for the
                # same discharge is refused, never
                # idempotent.
                if len(receipts) > 1:
                    return False
                r_idx, rec_event = receipts[0]
                return receipt_verified(
                    claim, sc, rec, r_idx, rec_event,
                    opened, end)
            if opened >= state["receipt_mark"]:
                # Post-slice and unstamped (D2, fail
                # closed): the live door has written a
                # receipt at every discharge since the
                # receipt boundary, so a discharge
                # claimed -- or earned -- on a candidacy
                # opened at or after it, with no receipt
                # standing, does not stand. Inheritance
                # stands; nothing is refused and nothing
                # is lost that cannot be re-earned by
                # presentation.
                return False
            # Pre-slice: the candidacy opened before
            # the receipt boundary, in a history no
            # receipt was ever written for. Its
            # discharge re-judges exactly as before
            # the slice, under the lifetime sets
            # below.
            root_pairs = set()
            for j in range(end):
                e2 = events[j]
                if e2[0] == "observe" \
                        and e2[2] == claim:
                    root_pairs |= {tuple(p) for p in
                                   obs[e2[1]]["roots"]}
            if not root_pairs and \
                    replay_keeper_only_roots(claim):
                root_pairs.add(KEEPER_KEYS)
            filers = [sc["filer"]] + [
                c2["filer"] for c2 in
                state["candidacies"].get(claim, [])
                if c2["number"] < sc["number"]]
            latest = {}
            for line in sc["packet"]["mechanics"]:
                latest[line["check"]] = line
                if _joint_pass_at(latest, root_pairs,
                                  filers,
                                  sc["packet"]["sources"]):
                    return True
            return False

        def own_pass_state(claim, upto):
            """Amendment 8, replayed (live
            _own_pass_on_record): the claim's own recorded
            pass -- SOME ONE packet of the claim's own
            state candidacies opened before event index
            `upto` whose latest mechanics line per check
            counts as a pass for both containment and
            fidelity. Packet-local since fix round 5,
            exactly as live judges it: the two governing
            lines must stand on the same packet, and a
            governing line counts only with its anchor
            receipt on it (_pass_line_counts) -- a
            legacy line without the receipt ends
            nothing here either, so an old snapshot's
            split or receipt-less discharges are
            re-judged, never honoured and never crashed
            on. Same-source since fix round 6, again
            exactly as live judges it (_joint_pass_at):
            the two governing lines must also stand on
            the same anchor -- the same source_version
            and location -- so the intra-candidacy
            split across sources discharges nothing
            here either. The receipt is completed in
            fix round 7, exactly as live judges it: the
            same source and the same quote stand in
            the anchor, each line's identity checked
            against the packet it stands on. Judged
            only from records the replay has
            already opened, never from a record the
            event under judgment could itself have
            written.
            Condition 2, replayed (fix round 2b): the
            governing line's checker must be independent
            of the claim -- overlapping neither a root
            of the claim (roots_seen: every root on any
            of its observations, as live reads them; a
            keeper-born claim with no roots of its own
            counts the keeper) nor the filer of any of
            its candidacies. Both sets are read as they
            stand at the event under judgment: the
            filers are the filers of the candidacies
            whose packets supply the lines, and the
            roots are the ones replay has seen."""
            filers = []
            packets = []
            for sc in state["candidacies"].get(claim, []):
                opened = replay_open_index.get(
                    (claim, sc["number"]))
                if opened is None or opened >= upto:
                    continue
                filers.append(sc["filer"])
                packets.append(sc)
            root_pairs = {tuple(p) for p in
                          roots_seen(claim)}
            if not root_pairs and \
                    replay_keeper_only_roots(claim):
                root_pairs.add(KEEPER_KEYS)
            for sc in packets:
                latest = {}
                for line in sc["packet"]["mechanics"]:
                    latest[line["check"]] = line
                if _joint_pass_at(latest, root_pairs,
                                  filers,
                                  sc["packet"]["sources"]):
                    return True
            return False

        def replay_addressee(claim, before=None):
            """_addressee_of over the STATE candidacies:
            the latest ended candidacy a re-filing answers,
            (record, kind), or None. The walk stops at a
            promotion, as live's does (slice D fix round
            1, Grok's break 4)."""
            for c in reversed(
                    state["candidacies"].get(claim, [])):
                if before is not None and \
                        c["number"] >= before:
                    continue
                if c["outcome"] == "promoted":
                    return None
                if c["outcome"] == "refused":
                    return c, "refusal"
                if c["outcome"] == "mooted":
                    return c, "mooting"
                if c["outcome"] == "withdrawn":
                    return c, "withdrawal"
            return None

        def replay_time_addressee(claim):
            """_addressee_of over the candidacies replayed
            so far, the full record read from state:
            (record, kind), or None. The state candidacies
            carry futures replay has not reached -- a
            birth-twin presented later and mooted there
            must not stand as the addressee of an earlier
            presentation, nor a twin's later re-filing
            (slice D fix round 1, Grok's break 3). The
            walk is live's: not-reopened candidacies are
            skipped, a promotion stops it."""
            for rc in reversed(
                    replay_candidacies.get(claim, [])):
                if rc["outcome"] == "promoted":
                    return None
                if rc["outcome"] in (
                        "refused", "mooted", "withdrawn"):
                    kind = {"refused": "refusal",
                            "mooted": "mooting",
                            "withdrawn": "withdrawal"}[
                                rc["outcome"]]
                    return state_candidacy(
                        claim, rc["number"]), kind
            return None

        def replay_chain_addressee(claim):
            """_addressee_of_keyed, replayed: (owner, record,
            kind), or None.

            FIX (round 2, claim 1): the round-1 claim-7 fix
            taught live's walk the supersession chain, but this
            validator went on walking the presented claim's own
            candidacies only -- so a re-filing on the successor
            of a refused claim, valid live, failed rollback
            ("re-filing record on a candidacy with nothing to
            answer"), and the record it validated named the
            wrong prior claim besides. The walk here is live's:
            the claim's own replayed candidacies first, then
            its supersession ancestors' (nearest first, over
            the supersedes links replayed so far); a promotion
            anywhere nearer stops the whole walk. Records are
            read from state, as replay_time_addressee reads
            them."""
            keys = [claim]
            seen = {claim}
            frontier = [claim]
            while frontier:
                nxt = []
                for k in frontier:
                    for anc in replay.get(
                            k, {}).get("supersedes", []):
                        if anc not in seen:
                            seen.add(anc)
                            keys.append(anc)
                            nxt.append(anc)
                frontier = nxt
            for key in keys:
                for rc in reversed(
                        replay_candidacies.get(key, [])):
                    if rc["outcome"] == "promoted":
                        return None
                    if rc["outcome"] in (
                            "refused", "mooted", "withdrawn"):
                        kind = {"refused": "refusal",
                                "mooted": "mooting",
                                "withdrawn": "withdrawal"}[
                                    rc["outcome"]]
                        return key, state_candidacy(
                            key, rc["number"]), kind
            return None

        def replay_keeper_only_roots(claim):
            """_keeper_only_roots, replayed from the first
            observation's roots and source keys."""
            if claim not in first_oid:
                return False
            roots = obs[first_oid[claim]]["roots"]
            if roots:
                return all(tuple(p) == KEEPER_KEYS
                           for p in roots)
            return tuple(obs[first_oid[claim]][
                "source_keys"]) == KEEPER_KEYS

        def replay_root_groups(claim):
            """_root_groups, replayed: the first
            observation's roots grouped by key
            equivalence, or the keeper alone for a
            keeper-born claim that minted no roots."""
            if claim not in first_oid:
                return []
            roots = {tuple(p) for p in
                     obs[first_oid[claim]]["roots"]}
            if roots:
                _names, groups = _group_pairs(roots)
                return [set(members)
                        for members in groups.values()]
            if replay_keeper_only_roots(claim):
                return [{KEEPER_KEYS}]
            return []

        def replay_withdrawal_closed(claim, cand):
            """_withdrawal_closed over the state records,
            replayed: a decision verdict signed on the
            withdrawn candidacy, or an outcome beneath it
            -- read off its re-filing record -- that had
            closed the road itself."""
            for rec in state["verdicts"].get(claim, []):
                if rec["candidacy"] == cand["number"] \
                        and rec["value"] in ("promote",
                                             "refuse"):
                    return True
            ref = cand.get("refiling")
            if ref is not None:
                prior = state_candidacy(
                    ref["prior_claim"],
                    ref["prior_candidacy"])
                if prior is not None:
                    if prior["outcome"] in ("refused",
                                            "mooted"):
                        # A discharged re-filing leaves
                        # the road open beneath it, as
                        # live _withdrawal_closed reads
                        # it (Amendment 8, ruling (ii)).
                        return cand.get(
                            "materiality") != "discharged"
                    if prior["outcome"] == "withdrawn":
                        return replay_withdrawal_closed(
                            ref["prior_claim"], prior)
            return False

        def replay_source_wait(claim, cand, full_rec):
            """_source_wait, replayed: the full verdict
            record rides state, and the packet state
            carries for the candidacy is the packet the
            execution faced -- a packet changes only
            while its candidacy is live, and execution
            ends it. The computation is _wait_over_gone's,
            shared with live, so the two sides read the
            flag state the same way."""
            if full_rec is None:
                return False
            sc = state_candidacy(claim, cand["number"])
            if sc is None:
                return False
            return _wait_over_gone(sc["packet"], full_rec)

        def conflict_closed(claim, cand):
            """The pairs the conflict line closes out of
            this candidacy, replayed (live _conflict_reason):
            the filer, the contributors, the claim's birth
            roots, and every recorded duplicate's birth
            roots."""
            closed = [cand["filer"]] + list(cand["contributors"])
            if claim in first_oid:
                closed += [list(p) for p in
                           obs[first_oid[claim]]["roots"]]
            for dup in cand["duplicates"]:
                if dup in first_oid:
                    closed += [list(p) for p in
                               obs[first_oid[dup]]["roots"]]
            return closed

        def replay_closed(claim):
            """The live-path road closure, replayed: the
            claim's own live candidacy, a recorded duplicate's,
            or a birth-twin's -- the duplicate and twin
            closures guarding the quarantined road only
            (live _closed_by_live_candidacy). FIX (round 3,
            claim 3): the road test is live's -- a claim
            disputed from quarantine is still on the road;
            only standing working, or disputed from working,
            is off it."""
            own = replay_candidacies.get(claim) or []
            if own and own[-1]["outcome"] is None:
                return True
            if replay[claim]["status"] == "disputed" \
                    and replay[claim]["disputed_from"] \
                    == "working":
                return False
            if replay[claim]["status"] not in (
                    "quarantine", "disputed"):
                return False
            for other, oc in replay_candidacies.items():
                if other == claim or not oc \
                        or oc[-1]["outcome"] is not None:
                    continue
                if claim in oc[-1]["duplicates"]:
                    return True
                if _birth_match(birth_pair(claim),
                                birth_pair(other)):
                    return True
            return False

        def replay_verdict_stale(claim, cand, rec):
            """_verdict_stale(), replayed for a decision
            verdict: the full record rides state (the packet
            precedent), and its relied-upon material is
            recomputed against the history replayed so far --
            a named source must still ride the packet, and a
            named claim must still stand working, not merely
            still be named (slice C fix round 2, Grok's
            break 4; the live rule is break 7's). The record
            read is the verdict's OWN occurrence -- the state
            record at the index the verdict event counted to,
            the same binding the verdict branch keeps for the
            packet-presence check -- never the first record
            whose key matches: a grader who signs the same
            value on the same reason twice (the claim
            rejected, then promoted again on a fresh record)
            leaves two records under one key, and the
            earliest one's material judges neither (slice C
            fix round 3, Grok's remaining break)."""
            recs = state["verdicts"].get(claim, [])
            at = rec.get("at")
            full = recs[at] if isinstance(at, int) \
                and 0 <= at < len(recs) else None
            if full is None:
                return False
            sc = state_candidacy(claim, cand["number"])
            srcs = {s[0][1] for s in sc["packet"]["sources"]} \
                if sc is not None else set()
            assocs_p = set(sc["packet"]["associations"]) \
                if sc is not None else set()
            for kind_r, key in full["relied_upon"]:
                if kind_r == "src" and key not in srcs:
                    return True
                if kind_r == "assoc" and (
                        key not in assocs_p
                        or key not in replay
                        or replay[key]["status"] != "working"):
                    return True
            return False

        def replay_governing_decisions(claim, cand):
            """governing()'s decision side, replayed: each
            grader's latest verdict on this candidacy, stale
            verdicts set aside, returned as (promote
            records, refuse records) (slice C fix round 2,
            Grok's breaks 2-4)."""
            latest = []
            for r in replay_verdicts.get(claim, []):
                if r["candidacy"] != cand["number"]:
                    continue
                for i, old in enumerate(latest):
                    if _pair_overlap(old["grader"],
                                     r["grader"]):
                        latest[i] = r
                        break
                else:
                    latest.append(r)
            live_recs = [r for r in latest
                         if r["value"] in ("promote", "refuse")
                         and not replay_verdict_stale(
                             claim, cand, r)]
            return ([r for r in live_recs
                     if r["value"] == "promote"],
                    [r for r in live_recs
                     if r["value"] == "refuse"])

        birth_groups = {}
        for _k in state["candidacies"]:
            _bp = birth_pair(_k)
            if _bp is not None:
                # Keyed on the canonical text alone (RULE
                # A, slice F): a present on any same-text
                # claim merges into the one live candidacy
                # of the group and grows its packet, so
                # the note proof's window reads them all.
                birth_groups.setdefault(_bp[1], set()).add(_k)

        for index, e in enumerate(state["events"]):
            kind = e[0]
            if kind != "bridge_merge" \
                    and any(pending_bridges.values()):
                bad("bridge merge missing from history: root groups "
                    "merged without a bridge_merge event")
            if kind == "observe":
                _, oid, claim = e[:3]
                first_oid.setdefault(claim, oid)
                first_obs_index.setdefault(claim, index)
                if oid in seen_obs:
                    bad("observe event replayed twice")
                if any(p not in seen_obs for p in obs[oid]["parents"] or []):
                    bad("observation before its parents in history")
                a = assoc(claim)
                if a["status"] == "superseded":
                    bad("observe into tombstone in history")
                if a["status"] == "retired":
                    bad("observe into a retired claim in history")
                # Expected bridge merges, recomputed exactly as
                # observe() logs them: groups of the claim's roots
                # before this observation vs after it.
                pre_pairs = roots_seen(claim) | a["consumed_roots"]
                pending_bridges[claim] = _merged_names(
                    [_group_pairs(pre_pairs)[0]],
                    pre_pairs | {tuple(p) for p in obs[oid]["roots"]})
                a["observation_ids"].append(oid)
                if claim not in first_pairs:
                    first_pairs[claim] = {
                        tuple(p) for p in obs[oid]["roots"]}
                seen_obs.add(oid)
                # A claim born onto retired content inherits
                # it, here exactly as observe() applies it.
                # FIX (round 2, claim 2): the trigger is
                # live's, in live's order -- an EXACT content
                # match against a retired claim's own
                # observations (the claim-18 fix, which this
                # branch never received: it went on
                # inheriting on the folded key alone, so a
                # fold-collision birth replayed to a
                # different association than live built),
                # then the observation's explicit corrects=
                # citation, which the record now carries
                # (before, no corrects= history could roll
                # back at all).
                # FIX (Claude claim B): "exact" is live's
                # _inherit_key match (case folded, whitespace
                # collapsed, accents distinct), as in
                # observe() -- this branch compares on the
                # same key, or an honest re-typed history
                # would fail its own rollback.
                # FIX (Claude é): the key NFC-normalises, on
                # this branch exactly as live, so a history
                # spelled with the other é still rolls back.
                # FIX (round 3, claim 2): the block is no
                # longer gated on the first observation --
                # live observe() runs it on every observation,
                # and inherit_retired's once-per-pair record
                # (the twin above) keeps the carry single.
                inherited = set(a["inherited_from"])
                for retired_key in sorted(replay):
                    if replay[retired_key]["status"] \
                            == "retired" and any(
                            _inherit_key(obs[i]["content"])
                            == _inherit_key(
                                obs[oid]["content"])
                            for i in replay[retired_key][
                                "observation_ids"]):
                        inherit_retired(claim, retired_key)
                        inherited.add(retired_key)
                cited = obs[oid].get("corrects")
                if cited is not None \
                        and cited not in inherited \
                        and cited in replay \
                        and replay[cited]["status"] \
                        == "retired":
                    inherit_retired(claim, cited)
            elif kind == "promote":
                a = assoc(e[1])
                if a["status"] == "retired":
                    bad("promote event on a retired claim in replay")
                own = replay_candidacies.get(e[1]) or []
                _had_live = bool(own and own[-1]["outcome"]
                                 is None)
                if own and own[-1]["outcome"] in (
                        "refused", "mooted"):
                    # The claim's own refusal or mooting
                    # closed the direct road (live
                    # _own_outcome_fate): the road back is a
                    # re-presentation, never this event.
                    bad("promote event on a claim its own "
                        "candidacy closed by refusal or "
                        "mooting")
                if own and own[-1]["outcome"] is not None:
                    # The addressee walk, replayed (live
                    # _own_outcome_fate via _addressee_of):
                    # the last candidacy's outcome is not
                    # the whole record -- a not-reopened
                    # candidacy is walked past, and the
                    # refusal or mooting beneath it still
                    # closes the direct road (slice D fix
                    # round 1, Grok's break 1).
                    addr = replay_addressee(e[1])
                    if addr is not None and addr[1] in (
                            "refusal", "mooting"):
                        bad("promote event on a claim a "
                            "standing refusal or mooting "
                            "closes: the re-filing beneath "
                            "the not-reopened candidacy "
                            "was never reopened")
                    # A withdrawal closes the road where
                    # it left it closed (live
                    # _withdrawal_closed): a decision
                    # verdict stood signed on the withdrawn
                    # candidacy, or an outcome it answered
                    # had closed the road itself (slice E).
                    taddr = replay_time_addressee(e[1])
                    if taddr is not None and taddr[1] \
                            == "withdrawal" \
                            and replay_withdrawal_closed(
                                e[1], taddr[0]):
                        bad("promote event on a claim "
                            "whose withdrawal left the "
                            "direct road closed")
                # NOTE (round 2, claim 1): the fate checks
                # above read the claim's OWN candidacies, while
                # live's gate (_own_outcome_fate) walks the
                # supersession chain. Extending this branch to
                # the chain was tried and reverted there: at a
                # legitimate door promotion on a successor, the
                # successor's re-filing candidacy still stands
                # open in replay, the walk continues past it to
                # the ancestor's refusal, and the check condemned
                # the very road live completes -- live's gate
                # discharges the fate through the re-filing's
                # judged materiality, a state this branch does
                # not model. Recorded in VERDICTS-ROUND2.md as
                # a known validator gap, not patched blind.
                # FIX (fate-check): the chain fate is now
                # checked, gated to the direct road -- the one
                # precedence the round-2 attempt missed. Live
                # promote() consults _own_outcome_fate only
                # where no candidacy of the claim's own stands
                # live (the door's execution gate answers
                # there instead), the same precedence the
                # duplicate-fate checks below already model
                # with this branch's _had_live. So the chain
                # walk (replay_chain_addressee: the claim's own
                # replayed candidacies first, then its
                # ancestors', a promotion anywhere nearer
                # stopping it) binds only where no own
                # candidacy stands live: a refusal or mooting
                # that closed an ancestor's direct road closes
                # the successor's, and a chain withdrawal binds
                # where it left the road closed, read as live
                # reads it (replay_withdrawal_closed under the
                # promoted claim's own key). On the door road
                # the open re-filing candidacy still discharges
                # the fate through its judged materiality,
                # exactly as live completes it -- this check
                # never fires there.
                if not _had_live:
                    caddr = replay_chain_addressee(e[1])
                    if caddr is not None and caddr[2] in (
                            "refusal", "mooting"):
                        bad("promote event on a claim a "
                            "standing refusal or mooting on "
                            "its supersession chain closes: "
                            "the direct road is closed by "
                            "the fate the chain carries, "
                            "and the road back is a "
                            "re-filing that answers it")
                    if caddr is not None and caddr[2] \
                            == "withdrawal" \
                            and replay_withdrawal_closed(
                                e[1], caddr[1]):
                        bad("promote event on a claim a "
                            "withdrawal on its supersession "
                            "chain left closed: the direct "
                            "road stays closed by the fate "
                            "the chain carries")
                if own and own[-1]["outcome"] is None:
                    # Execution on a verdict (design sections
                    # 2-3), replayed: a governing promote
                    # verdict must stand, its grader is not
                    # the executor, and where a refuse verdict
                    # also stands the executor is the decider
                    # -- neither signer, never a root of the
                    # claim, never its filer or a contributor.
                    # A decision verdict's staleness IS
                    # recomputed here: a verdict whose
                    # relied-upon claim no longer stands
                    # working governs nothing, in replay as
                    # live (slice C fix round 2, Grok's
                    # break 4).
                    # FIX (claim 8): the executor pair is
                    # [bare, full] = [e[3], e[2]] -- the layout
                    # promote() writes (e[2]=full key, e[3]=bare
                    # key, e[4]=packet hash) and the layout
                    # exec_pair below already uses for standing.
                    # The old [e[4], e[3]] put the packet hash
                    # where the full key belongs, so a grader
                    # overlap visible only through the full key
                    # (e.g. the fold pair) was missed in replay.
                    actor_pair = [e[3], e[2]]
                    promote_recs, refuse_recs = \
                        replay_governing_decisions(
                            e[1], own[-1])
                    gov_p = promote_recs[0] if promote_recs \
                        else None
                    gov_r = refuse_recs[0] if refuse_recs \
                        else None
                    if gov_p is None:
                        bad("promote event on a live candidate "
                            "with no governing verdict")
                    # The source-gone wait, replayed (live
                    # _source_wait): it reads EVERY
                    # governing promote verdict, as live
                    # does -- each verdict's full record
                    # rides state, bound by its occurrence,
                    # as the staleness check binds it
                    # (slice E; the every-verdict reading
                    # is slice E fix round 1, Grok's
                    # critical: replay read the first
                    # signer where live read the last, and
                    # the sides diverged in both
                    # directions).
                    recs_p = state["verdicts"].get(e[1], [])
                    for rec_p in promote_recs:
                        full_p = None
                        at_p = rec_p.get("at")
                        if isinstance(at_p, int) \
                                and 0 <= at_p < len(recs_p):
                            full_p = recs_p[at_p]
                        if replay_source_wait(
                                e[1], own[-1], full_p):
                            bad("promote event executed "
                                "over a source-gone wait: "
                                "a source a governing "
                                "verdict relied upon stood "
                                "flagged gone, unre-signed "
                                "and unre-checked")
                            break
                    if gov_r is not None:
                        # EVERY signer stands on the record,
                        # not only the first per value (live
                        # governing()): no signer of either
                        # verdict executes a conflict
                        # (slice C fix round 1, break 3).
                        if any(_pair_overlap(
                                actor_pair, r["grader"])
                                for r in promote_recs
                                + refuse_recs):
                            bad("conflicted execution by a "
                                "verdict's own signer")
                        if actor_pair[1] != KEEPER:
                            closed = conflict_closed(
                                e[1], own[-1])
                            if any(_pair_overlap(actor_pair, pr)
                                   for pr in closed):
                                bad("conflicted execution by "
                                    "a hand the line closes "
                                    "out")
                    else:
                        if any(_pair_overlap(
                                actor_pair, r["grader"])
                                for r in promote_recs):
                            bad("promote event executed by a "
                                "grader of the governing "
                                "verdict")
                        # Standing (live promote()): the
                        # keeper, or a birth root of the
                        # claim; a keeper-born claim is the
                        # keeper's alone (break 4).
                        exec_pair = [e[3], e[2]]
                        if exec_pair[1] != KEEPER:
                            birth = obs[first_oid[e[1]]][
                                "roots"] if e[1] in first_oid \
                                else set()
                            keeper_born = (
                                bool(birth) and all(
                                    tuple(p) == KEEPER_KEYS
                                    for p in birth)) or (
                                not birth and e[1] in first_oid
                                and tuple(obs[first_oid[e[1]]][
                                    "source_keys"])
                                == KEEPER_KEYS)
                            if keeper_born:
                                bad("promotion of a keeper-born "
                                    "claim executed by another "
                                    "hand")
                            if not any(
                                    exec_pair[0] == p[0]
                                    or exec_pair[1] == p[1]
                                    for p in birth):
                                bad("promote event executed by "
                                    "a hand with no standing")
                    own[-1]["outcome"] = "promoted"
                # The three duplicate-fate checks
                # below are the DIRECT road's, replayed
                # (live promote() consults _duplicate_fate
                # only when no candidacy of the claim's own
                # stands live): a claim executing through
                # the door on a governing verdict of its
                # OWN live candidacy is not judged by them
                # -- a duplicate another candidacy closed
                # may lawfully re-file, win a promote
                # verdict, and execute, and replay must
                # not brick it (slice F fix round 1,
                # Grok's seed-32 break).
                if not _had_live:
                    if any(other != e[1] and cands
                           and cands[-1]["outcome"] is None
                           and e[1] not in cands[-1].get(
                               "exited", [])
                           and (e[1] in cands[-1]["duplicates"]
                                or _birth_match(birth_pair(other),
                                                birth_pair(e[1])))
                           for other, cands in
                           replay_candidacies.items()):
                        bad("promote event on a live candidate's "
                            "duplicate")
                    if any(other != e[1] and cands
                           and cands[-1]["outcome"] is None
                           and e[1] in cands[-1].get("exited", [])
                           and any(
                               rec["candidacy"]
                               == cands[-1]["number"]
                               and rec["value"] == "refuse"
                               for rec in replay_verdicts.get(
                                   other, []))
                           for other, cands in
                           replay_candidacies.items()):
                        # The fate table, replayed (live
                        # _duplicate_fate): a refusal signed on
                        # the candidacy after this claim's exit
                        # closes its road at the signing, not
                        # at execution (design section 2).
                        bad("promote event on a duplicate "
                            "whose road a refusal signed on the "
                            "candidacy it exited closed")
                    # The duplicate's fate, replayed (live
                    # _duplicate_fate): a claim another candidacy
                    # already closed -- as its recorded duplicate
                    # or its birth-twin -- does not promote
                    # (slice C fix round 1, Grok's break 4). A
                    # withdrawn candidacy closes its duplicate's
                    # road only where the withdrawal left it
                    # closed (slice E): the fate table's
                    # withdrawal row stands as the withdrawal
                    # left it.
                    def _dup_closed(other, c):
                        if c["outcome"] is None:
                            return False
                        if e[1] not in c["duplicates"] and not \
                                _birth_match(birth_pair(other),
                                             birth_pair(e[1])):
                            return False
                        if c["outcome"] in ("refused",
                                            "not_reopened"):
                            # Amendment 8, replayed (live
                            # _inadmissibility_discharged):
                            # the refusal record on the
                            # state candidacy -- for a
                            # not-reopened candidacy, the
                            # refusal its re-filing
                            # answered -- discharges the
                            # closure when its ground is
                            # inadmissibility and the
                            # promoted claim's own record
                            # carries the pass.
                            sc = state_candidacy(
                                other, c["number"])
                            rec = None
                            if sc is not None:
                                if c["outcome"] == "refused":
                                    rec = sc.get("refusal")
                                else:
                                    link = sc.get(
                                        "refiling") or {}
                                    # The answered
                                    # refusal stands
                                    # on the claim
                                    # the re-filing
                                    # NAMED, as live
                                    # reads it (fix
                                    # round 3, Grok's
                                    # break 1).
                                    for prior in state.get(
                                            "candidacies",
                                            {}).get(
                                                link.get(
                                                    "prior_claim")
                                                or other,
                                                []):
                                        if prior["number"] \
                                                == link.get(
                                                    "prior_"
                                                    "candidacy") \
                                                and prior[
                                                    "outcome"] \
                                                == "refused":
                                            rec = prior.get(
                                                "refusal")
                                            break
                            if rec is not None and rec.get(
                                    "ground") == \
                                    "inadmissibility" and \
                                    own_pass_state(e[1],
                                                   index):
                                return False
                        if c["outcome"] == "withdrawn":
                            sc = state_candidacy(
                                other, c["number"])
                            return sc is not None and \
                                replay_withdrawal_closed(other, sc)
                        return True
                    if any(other != e[1] and any(
                            _dup_closed(other, c) for c in cands)
                           for other, cands in
                           replay_candidacies.items()):
                        bad("promote event on a claim another "
                            "candidacy already closed as its "
                            "duplicate")
                if not _had_live and len(e) == 5 \
                        and e[2] == "dot":
                    # A gate crossing, judged (F1, design
                    # sections 3 and 9): the packet hash
                    # must be well-formed; with Dot's
                    # state attached, the crossing must
                    # stand in the admission record -- no
                    # record, reject; without the state,
                    # the crossing stands flagged, not
                    # settled (pin 32).
                    if not _is_packet_hash(e[4]):
                        bad("dot promote event without a "
                            "packet hash")
                    if self.gate_state is None:
                        self._replay_gate_flags[e[1]] = e[4]
                    elif not self.gate_state \
                            .gate_crossing_recorded(
                                e[1], e[4]):
                        bad("dot promote event with no "
                            "matching record in Dot's "
                            "admission state (design "
                            "section 9: state present, no "
                            "matching record -- reject)")
                if not _had_live and len(e) == 5 \
                        and e[2] != "dot":
                    # The direct-road standing gate,
                    # replayed for a v10-shaped event
                    # (design sections 1 and 3; baseline
                    # pin 3's substance, slice F): the
                    # signer is the keeper or a birth
                    # root of the claim, and a
                    # keeper-born claim answers to the
                    # keeper alone. (Execution on a
                    # verdict carries its own standing
                    # checks above; legacy events keep
                    # their historical shape.)
                    _actor = [e[3], e[2]]
                    _roots = set()
                    if e[1] in first_oid:
                        _roots = {tuple(p) for p in
                                  obs[first_oid[e[1]]]
                                  ["roots"]}
                    _kborn = bool(_roots) and all(
                        _pair_overlap(list(p), KEEPER_KEYS)
                        for p in _roots)
                    if not _kborn and e[1] in first_oid:
                        _sb = obs[first_oid[e[1]]] \
                            ["source_keys"]
                        _kborn = _sb is not None and \
                            _pair_overlap(list(_sb),
                                          KEEPER_KEYS) \
                            and not _roots
                    _is_root = any(
                        _pair_overlap(_actor, list(p))
                        for p in _roots)
                    if _actor != list(KEEPER_KEYS) and (
                            (_kborn and not _pair_overlap(
                                _actor, list(KEEPER_KEYS)))
                            or (not _kborn and not _is_root)):
                        bad("promote event signed by a "
                            "hand with no standing on the "
                            "direct road (design sections "
                            "1 and 3)")
                if e[1] not in promo_pairs:
                    promo_pairs[e[1]] = roots_seen(e[1])
                roots = roots_seen(e[1])
                name_of, _g = _group_pairs(roots | a["consumed_roots"])
                root_names = {name_of[p] for p in roots}
                spent_names = {name_of[p] for p in a["consumed_roots"]}
                if a["status"] != "quarantine" or a["contradictions"] \
                        or len(root_names) < self.min_roots or (
                        a["consumed_roots"]
                        and not root_names - spent_names
                        and not (a["margin_demoted"]
                                 and a["promotions"] >= 1)) \
                        or margin_veto(e[1]):
                    bad("promote event does not pass the gate in replay")
                a["consumed_roots"] |= roots
                a["promotions"] += 1
                a["status"] = "working"
                a["disputed_from"] = ""
                a["margin_demoted"] = False
            elif kind == "bridge_merge":
                _, claim, name = e
                if not pending_bridges.get(claim) \
                        or pending_bridges[claim][0] != name:
                    bad("bridge_merge event does not match the "
                        "merge the event before it caused in replay")
                pending_bridges[claim].pop(0)
            elif kind == "bridge_demote":
                a = assoc(e[1])
                if a["status"] != "working" or terms_met(e[1]):
                    bad("bridge_demote event invalid in replay")
                a["status"] = "quarantine"
                a["demotions"] += 1
            elif kind == "contradict":
                _, claim, cid, source, source_bare = e
                if source == "dot":
                    bad("contradict event signed by the "
                        "reserved name")
                # FIX (Grok audit, Part 2 break 4): live
                # contradict() bars a hand from re-filing
                # a contradiction it already filed once a
                # resolve for the same id stands (claim
                # 9's bar); replay kept no such memory,
                # so a forged re-filing appended after
                # the resolve rolled back accepted and
                # the doubt stood again. The bar reads
                # the same record live reads, over the
                # events before this one: an earlier
                # contradict event for this id from a
                # hand sharing a key with this event's
                # signer, and a resolve event for the
                # same id standing before it. A new hand,
                # or a new doubt, is untouched, in replay
                # as at the door.
                prior_events = state["events"][:index]
                if any(pe[0] == "contradict"
                       and pe[1] == claim and pe[2] == cid
                       and set((pe[3], pe[4]))
                       & {source, source_bare}
                       for pe in prior_events) \
                        and any(pe[0] == "resolve"
                                and pe[1] == claim
                                and pe[2] == cid
                                for pe in prior_events):
                    bad("contradict event re-files a "
                        "contradiction this hand already "
                        "filed and saw resolved in replay")
                a = assoc(claim)
                if a["status"] == "superseded" \
                        or a["status"] == "retired" \
                        or cid in a["contradictions"]:
                    bad("contradict event invalid in replay")
                if a["status"] != "disputed":
                    a["disputed_from"] = a["status"]
                a["contradictions"][cid] = (source, source_bare)
                if a["status"] == "working":
                    a["demotions"] += 1
                a["status"] = "disputed"
            elif kind == "resolve":
                _, claim, cid, source, source_bare, disposition = e
                if source == "dot":
                    bad("resolve event signed by the "
                        "reserved name")
                a = assoc(claim)
                if a["status"] == "superseded":
                    bad("resolve event on superseded tombstone in replay")
                if a["status"] == "retired":
                    bad("resolve event on a retired claim in replay")
                if cid not in a["contradictions"]:
                    bad("resolve event for unknown contradiction")
                contradictor = a["contradictions"][cid]
                if disposition == "sustained" and source != KEEPER:
                    bad("sustained resolve authority in replay")
                if disposition == "false_alarm" \
                        and source != KEEPER \
                        and not ({source, source_bare}
                                 & set(contradictor)):
                    bad("false_alarm resolve authority in replay")
                named = replay.get(cid)
                if named is not None \
                        and named["status"] == "retired":
                    # Retirement-affected: the co-action of
                    # section 2 over the surviving claim's roots,
                    # recomputed from the requests on record. (The
                    # answering reason rides the transition log,
                    # which is audit, not replayed state.)
                    pairs = fence_pairs(claim)
                    groups, eligible = _fence_groups(pairs)
                    stake = stake_at(claim, index)
                    start = next(
                        (i for i, x in enumerate(state["events"])
                         if x[0] == "resolve_request"
                         and x[1] == claim and x[2] == cid
                         and x[3] == KEEPER and i < index), None)
                    if _execution_path(
                            groups, eligible,
                            resolve_requests.get((claim, cid), []),
                            (source_bare, source),
                            keeper_stake=stake,
                            delay_ok=_delay_from(
                                state["events"], start, index)
                            ) is None:
                        bad("resolution after retirement authority "
                            "in replay")
                del a["contradictions"][cid]
                if disposition == "sustained":
                    a["disputed_from"] = "quarantine"
                    a["margin_demoted"] = False
                if not a["contradictions"] and a["status"] == "disputed":
                    restore = a["disputed_from"] == "working"
                    a["disputed_from"] = ""
                    if restore:
                        veto = margin_veto(claim)
                        if veto:
                            a["status"] = "quarantine"
                            a["margin_demoted"] = True
                        elif terms_met(claim):
                            a["status"] = "working"
                            a["margin_demoted"] = False
                        else:
                            a["status"] = "quarantine"
                            a["margin_demoted"] = False
                    else:
                        a["status"] = "quarantine"
            elif kind == "supersede_request":
                _, old_key, new_key, source, source_bare, _r = e
                if source == "dot":
                    bad("supersede_request event signed by "
                        "the reserved name")
                if old_key not in replay or new_key not in replay \
                        or old_key == new_key:
                    bad("supersede_request for unknown claim in "
                        "replay")
                if replay[old_key]["status"] in (
                        "superseded", "retired") \
                        or replay[new_key]["status"] in (
                        "superseded", "retired"):
                    bad("supersede_request on a closed claim in "
                        "replay")
                if source != KEEPER and source_bare not in {
                        p[0] for p in fence_pairs(old_key)}:
                    bad("supersede_request authority in replay")
                supersede_requests.setdefault(
                    (old_key, new_key), []).append(
                    (source_bare, source))
            elif kind == "supersede":
                _, old_key, new_key, source, source_bare, _reason = e
                if source == "dot":
                    bad("supersede event signed by the "
                        "reserved name")
                if old_key not in replay or new_key not in replay:
                    bad("supersede event before claims exist")
                if replay_closed(old_key):
                    bad("supersede event on a claim closed by "
                        "a live candidacy")
                old, new = replay[old_key], replay[new_key]
                if old["status"] == "superseded" \
                        or new["status"] == "superseded" \
                        or old["status"] == "retired" \
                        or new["status"] == "retired" \
                        or old_key == new_key:
                    bad("supersede event invalid in replay")
                # The unified fence, recomputed (the supersede
                # fence, Dec 25, 2026): the narrow sole-author
                # door, or a completed path over the old claim's
                # fence roots with the keeper's stake read on
                # both keys of the act.
                groups, eligible = _fence_groups(
                    fence_pairs(old_key))
                door = old_key not in promo_pairs \
                    and (source_bare, source) != KEEPER_KEYS \
                    and fence_pairs(old_key) == {
                        (source_bare, source)} \
                    and _narrow_door(
                        old["status"], False,
                        old["consumed_roots"], old["supersedes"],
                        dict(old["contradictions"]),
                        [x[3] for x in state["events"][:index]
                         if x[0] == "contradict"
                         and x[1] == old_key],
                        (source_bare, source))
                # NOTE (fix round 2): replay's door does NOT
                # re-judge the target-standing arm (_narrow_
                # door_target) that binds the live door. The
                # pre-joint fixture in test_nursery_retire_
                # breaks.py is genuine history written before
                # the fence existed: a sole author superseding
                # onto another author's claim, legitimate under
                # the rules of its time, and the settled pin
                # "a pre-joint snapshot still loads" rides on
                # migration accepting it. Live acts are bound;
                # history is not rewritten. Named residual,
                # carried in BUILD.md for Grok's re-review: a
                # forged snapshot could carry a door act the
                # live code would no longer write.
                if not door and _execution_path(
                        groups, eligible,
                        supersede_requests.get(
                            (old_key, new_key), []),
                        (source_bare, source),
                        keeper_stake=stake_at(old_key, index)
                        or stake_at(new_key, index),
                        delay_ok=_delay_satisfied(
                            state["events"], old_key, index,
                            "supersede_request",
                            target_key=new_key)) is None:
                    bad("supersede authority in replay")
                carried, taken = [], set(new["contradictions"])
                for cid, src in old["contradictions"].items():
                    carried_id = cid
                    while carried_id in taken:
                        carried_id = f"{old_key}:{carried_id}"
                        if len(carried_id) > 128:
                            bad("carried contradiction id too long")
                    taken.add(carried_id)
                    carried.append((carried_id, src))
                own, old_own = roots_seen(new_key), roots_seen(old_key)
                inherited = _inherited_spent(
                    old_own, old["consumed_roots"])
                old_names, _ = _group_pairs(
                    old_own | old["consumed_roots"])
                befores = [_group_pairs(own | new["consumed_roots"])[0],
                           {p: old_names[p] for p in inherited}]
                new["consumed_roots"] |= inherited
                pending_bridges[new_key] = _merged_names(
                    befores, own | new["consumed_roots"])
                new["contradictions"].update(carried)
                if new["contradictions"] \
                        and new["status"] != "disputed":
                    new["disputed_from"] = new["status"]
                    if new["status"] == "working":
                        new["demotions"] += 1
                    new["status"] = "disputed"
                if old["margin_demoted"] \
                        and new["status"] == "quarantine":
                    new["margin_demoted"] = True
                old["margin_demoted"] = False
                old["disputed_from"] = ""
                old["status"] = "superseded"
                old["superseded_by"] = new_key
                new["supersedes"].append(old_key)
                migrated, migrated_sources = {}, {}
                for (a0, b0), weight in edges.items():
                    a1 = new_key if a0 == old_key else a0
                    b1 = new_key if b0 == old_key else b0
                    if a1 == b1:
                        continue
                    key = tuple(sorted((a1, b1)))
                    migrated[key] = max(0.0, min(
                        self.edge_cap,
                        migrated.get(key, 0.0) + weight))
                    migrated_sources.setdefault(key, set()).update(
                        edge_sources.get((a0, b0), ()))
                edges = migrated
                edge_sources = {k: v for k, v in
                                migrated_sources.items() if v}
            elif kind in ("consolidate", "consolidate_echo"):
                _, claim_a, claim_b, source, source_bare, strength_s = e
                if source == "dot":
                    bad("consolidate event signed by the "
                        "reserved name")
                if claim_a not in replay or claim_b not in replay \
                        or replay[claim_a]["status"] == "superseded" \
                        or replay[claim_b]["status"] == "superseded" \
                        or replay[claim_a]["status"] == "retired" \
                        or replay[claim_b]["status"] == "retired":
                    bad("consolidate event invalid in replay")
                try:
                    strength = float(strength_s)
                except ValueError:
                    bad("consolidate event strength")
                if strength_s != repr(strength):
                    bad("consolidate event strength not canonical")
                key = tuple(sorted((claim_a, claim_b)))
                sign = (strength > 0) - (strength < 0)
                pushed = edge_sources.setdefault(key, set())
                before = _pushed_before(
                    pushed, (source_bare, source), sign)
                if kind == "consolidate_echo":
                    if not sign or not before:
                        bad("consolidate_echo without prior push")
                    pushed.add((source_bare, source, sign))
                    continue
                if sign and before:
                    bad("consolidate repeat should be echo event")
                old_w = edges.get(key, 0.0)
                # Same Gemini decay rule as consolidate: replay of
                # a negative-strength event decays toward zero, so
                # a forged negative edge cannot replay into state.
                if strength >= 0.0:
                    updated = old_w + self.oja_eta * strength * (
                        1.0 - old_w)
                else:
                    updated = old_w * (1.0 + self.oja_eta * strength)
                edges[key] = max(0.0, min(self.edge_cap, updated))
                if sign:
                    pushed.add((source_bare, source, sign))
                if not pushed:
                    edge_sources.pop(key, None)
            elif kind == "present":
                claim = e[1]
                pair = [e[3], e[2]]
                if claim not in first_oid:
                    bad("present event before the claim was "
                        "observed")
                if e[2] == "dot":
                    bad("present event signed by the reserved "
                        "name")
                if assoc(claim)["status"] != "quarantine":
                    # FIX (claim 6, replay side): mirror the
                    # live present() gate -- a claim whose
                    # dispute began in quarantine (disputed_from
                    # == "quarantine", e.g. born onto retired
                    # content with open disputes) may be
                    # presented from disputed.
                    if not (assoc(claim)["status"] == "disputed"
                            and assoc(claim).get("disputed_from")
                            == "quarantine"):
                        bad("present event on a claim not in "
                            "quarantine")
                replay_presentations[e[2]] = \
                    replay_presentations.get(e[2], 0) + 1
                target = None
                own = replay_candidacies.get(claim) or []
                if own and own[-1]["outcome"] is None:
                    target = own[-1]
                else:
                    for other, cands in \
                            replay_candidacies.items():
                        if other == claim or not cands or \
                                cands[-1]["outcome"] is not None:
                            continue
                        if _birth_match(birth_pair(claim),
                                        birth_pair(other)):
                            if claim in cands[-1].get(
                                    "exited", []):
                                # The re-merge bar,
                                # replayed (live
                                # present()): a duplicate
                                # that took the exit does
                                # not merge into the same
                                # candidacy twice.
                                bad("present event re-merges "
                                    "a duplicate that took "
                                    "the exit from that "
                                    "candidacy")
                            target = cands[-1]
                            if claim not in target["duplicates"]:
                                target["duplicates"].append(claim)
                            break
                if target is None:
                    number = len(replay_candidacies.get(
                        claim, [])) + 1
                    replay_candidacies.setdefault(
                        claim, []).append(
                        {"number": number,
                         "filer": pair, "contributors": [],
                         "duplicates": [], "outcome": None})
                    replay_stage[claim] = 2
                    replay_open_index[(claim, number)] = index
                    # The re-filing discipline, replayed
                    # (live present()): an opening over a
                    # road a refusal, a mooting or a
                    # withdrawal closed declares itself on
                    # the state record -- the refusal named
                    # by its hash, the newness real against
                    # the road's baseline packets, the falls
                    # and their successors exactly the log's,
                    # and the materiality state the one the
                    # falls compute. A prior duplicate of
                    # the refused candidacy, observed before
                    # it opened, opens as of right instead.
                    sc = state_candidacy(claim, number)
                    # FIX (round 2, claim 1): the addressee is
                    # live's chain walk (replay_chain_addressee),
                    # not the claim's own candidacies alone; the
                    # twin's addressee is its chain walk too, as
                    # live _twin_addressee reads it.
                    own_addr = replay_chain_addressee(claim)
                    twin_addr = None
                    if own_addr is None:
                        for other in replay_candidacies:
                            if other == claim or not \
                                    _birth_match(
                                        birth_pair(claim),
                                        birth_pair(other)):
                                continue
                            a2 = replay_chain_addressee(
                                other)
                            if a2 is not None:
                                twin_addr = a2
                                break
                    addr = own_addr if own_addr is not None \
                        else twin_addr
                    if twin_addr is not None \
                            and own_addr is None \
                            and twin_addr[2] == "refusal":
                        # Amendment 8, replayed (live
                        # present()): a twin's
                        # inadmissibility refusal is not
                        # inherited by a duplicate whose
                        # own record carries its own pass,
                        # judged from the state records
                        # opened before this presentation.
                        _rec = twin_addr[1].get("refusal")
                        if _rec is not None and _rec.get(
                                "ground") == \
                                "inadmissibility" and \
                                own_pass_state(claim, index):
                            twin_addr = None
                            addr = None
                    sc_ref = (sc or {}).get("refiling")
                    if addr is None:
                        if sc_ref is not None:
                            bad("re-filing record on a "
                                "candidacy with nothing to "
                                "answer")
                    else:
                        prior_claim, prior_cand, akind = addr
                        if sc_ref is None:
                            as_of_right = (
                                twin_addr is not None
                                and claim in prior_cand[
                                    "duplicates"]
                                and first_obs_index.get(
                                    claim, index)
                                < replay_open_index.get(
                                    (prior_claim,
                                     prior_cand["number"]),
                                    index))
                            if not as_of_right:
                                bad("presentation opens over "
                                    "a closed road with no "
                                    "re-filing record")
                        else:
                            if sc_ref["prior_claim"] \
                                    != prior_claim or \
                                    sc_ref["prior_candidacy"] \
                                    != prior_cand["number"] or \
                                    sc_ref["addressee"] != akind:
                                bad("re-filing record "
                                    "answers a different "
                                    "candidacy than the "
                                    "road's addressee")
                            if akind == "refusal" and (
                                    "refusal" not in prior_cand
                                    or _packet_version(
                                        prior_cand["refusal"])
                                    != sc_ref[
                                        "prior_refusal_hash"]):
                                bad("re-filing hash does "
                                    "not name the standing "
                                    "refusal")
                            if akind == "refusal":
                                cited = [x["claim"] for x in
                                         prior_cand["refusal"]
                                         ["citations"]]
                            elif akind == "mooting":
                                cited = list(prior_cand[
                                    "moot"]["citations"])
                            else:
                                cited = []
                            packets = [prior_cand["packet"]]
                            judged = set()
                            for owner in {prior_claim,
                                          claim}:
                                for c2 in state[
                                        "candidacies"].get(
                                        owner, []):
                                    if "refiling" not in c2:
                                        continue
                                    if owner == prior_claim \
                                            and c2["number"] \
                                            <= prior_cand[
                                                "number"]:
                                        continue
                                    # Only candidacies
                                    # already replayed at
                                    # this index join the
                                    # baseline: a later
                                    # re-filing's packet
                                    # (and its judged
                                    # falls) is a future
                                    # this presentation
                                    # has not seen (slice
                                    # D fix round 1,
                                    # Grok's break 2).
                                    if replay_open_index.get(
                                            (owner,
                                             c2["number"]),
                                            index) >= index:
                                        continue
                                    packets.append(
                                        c2["packet"])
                                    judged |= set(
                                        c2["refiling"]
                                        ["fall_events"])
                            out_idx = -1
                            for j in range(index - 1, -1, -1):
                                ej = state["events"][j]
                                if ej[0] in (
                                        "refuse", "moot",
                                        "withdraw") and \
                                        ej[1] == prior_claim:
                                    out_idx = j
                                    break
                            falls = [j for j in range(
                                out_idx + 1, index)
                                if state["events"][j][0] in (
                                    "retire", "supersede",
                                    "contradict")
                                and state["events"][j][1]
                                in cited and j not in judged]
                            if sc_ref["fall_events"] != falls:
                                bad("re-filing fall events "
                                    "are not the log's")
                            succ = sorted({
                                state["events"][j][2]
                                for j in falls
                                if state["events"][j][0]
                                == "supersede"})
                            if sc_ref["successors"] != succ:
                                bad("re-filing successors "
                                    "are not the falls'")
                            base_src_pairs = [
                                tuple(s[0])
                                for p in packets
                                for s in p["sources"]]
                            base_q = {_content_key(s[1])
                                      for p in packets
                                      for s in p["sources"]}
                            base_a = {a for p in packets
                                      for a in
                                      p["associations"]}
                            newness = set()
                            for s in sc["packet"]["sources"]:
                                if not any(_pair_overlap(
                                        tuple(s[0]),
                                        base)
                                        for base in
                                        base_src_pairs):
                                    newness.add("source")
                                if _content_key(s[1]) \
                                        not in base_q:
                                    newness.add("quote")
                            for a in sc["packet"][
                                    "associations"]:
                                if a not in base_a:
                                    newness.add("witness")
                            if falls:
                                newness.add("standing")
                            if not set(
                                    sc_ref["newness"]) \
                                    <= newness or (
                                    "standing" in
                                    sc_ref["newness"]) != bool(
                                        falls):
                                bad("re-filing newness the "
                                    "record does not support")
                            fell = {state["events"][j][1]
                                    for j in range(
                                        out_idx + 1, index)
                                    if state["events"][j][0]
                                    in ("retire", "supersede",
                                        "contradict")
                                    and state["events"][j][1]
                                    in cited}
                            exempt = bool(cited) and bool(
                                falls) and all(
                                x in fell for x in cited)
                            if akind == "withdrawal" or (
                                    akind == "mooting"
                                    and prior_cand["moot"][
                                        "relation"] == "for"):
                                expected_mat = None
                            else:
                                expected_mat = "exempt" \
                                    if exempt else "pending"
                            # The state record carries the
                            # materiality's FINAL value; what
                            # recomputes here is its value at
                            # opening -- pending, unless the
                            # total fall exempted it -- from
                            # which a reopened verdict, a
                            # not-reopened ruling, or the
                            # section-5 discharge (Amendment
                            # 8, ruling (ii), verified just
                            # below) may since have moved
                            # it.
                            final_mat = sc.get("materiality")
                            if expected_mat is None:
                                if final_mat is not None:
                                    bad("materiality state "
                                        "does not recompute "
                                        "from the falls")
                            elif expected_mat == "exempt":
                                if final_mat != "exempt":
                                    bad("materiality state "
                                        "does not recompute "
                                        "from the falls")
                            elif final_mat == "discharged":
                                # Amendment 8, ruling
                                # (ii): the discharge is a
                                # third road out of the
                                # pending state, beside the
                                # reopened verdict and the
                                # not-reopened ruling, and
                                # it is verified here, from
                                # the state records, before
                                # the candidacy replays
                                # under it.
                                if not discharge_verified_state(
                                        claim, sc):
                                    bad("materiality state "
                                        "does not recompute "
                                        "from the falls")
                                expected_mat = "discharged"
                            elif final_mat == "pending" \
                                    and discharge_verified_state(
                                        claim, sc):
                                # Amendment 8, ruling
                                # (ii), the mirror forge
                                # (fix round 3, Grok's
                                # break 3): a discharge
                                # the record earns cannot
                                # be suppressed back to
                                # pending. Live
                                # record_mechanics moves
                                # pending -> discharged
                                # at the moment the
                                # independent pass
                                # completes, and no road
                                # leads back; a state
                                # that carries the earned
                                # pass and still claims
                                # pending does not
                                # recompute.
                                bad("materiality state "
                                    "does not recompute "
                                    "from the falls")
                            elif any(
                                    e[0]
                                    == "discharge_receipt"
                                    and e[1] == claim
                                    and e[2] == str(
                                        sc["number"])
                                    for e in
                                    state["events"]) \
                                    and not \
                                    discharge_verified_state(
                                        claim, sc):
                                # A receipt stands for
                                # this candidacy but does
                                # not verify (the
                                # discharged arm above is
                                # the verified case, and
                                # the pending arm the
                                # suppressed one): a
                                # receipt is written by
                                # the live door only, at
                                # a discharge, so an
                                # unverifying one is a
                                # forgery wherever the
                                # candidacy's materiality
                                # stands -- it does not
                                # ride a pending, closed
                                # or reopened candidacy
                                # either (receipted-
                                # event slice, Dec 28,
                                # 2026).
                                bad("materiality state "
                                    "does not recompute "
                                    "from the falls")
                            elif final_mat not in (
                                    "pending", "reopened",
                                    "closed"):
                                bad("materiality state "
                                    "does not recompute "
                                    "from the falls")
                            replay_candidacies[claim][-1][
                                "materiality"] = expected_mat
                elif pair != target["filer"] and \
                        pair not in target["contributors"]:
                    target["contributors"].append(pair)
            elif kind == "verdict":
                claim = e[1]
                own = replay_candidacies.get(claim) or []
                if not own or own[-1]["outcome"] is not None:
                    bad("verdict event with no live candidacy")
                cand = own[-1]
                grader = [e[4], e[3]]
                # The live rules, replayed (verdict()): the
                # reserved name signs nothing, the re-filing
                # value stands only on a re-filing, an empty
                # reason digests to nothing, and the conflict
                # line closes the filer, the roots, the
                # contributors and the duplicates' roots out
                # of the grader's chair (slice C fix round 1,
                # Grok's break 1).
                if e[3] == "dot" or e[4] == "dot":
                    bad("verdict event signed by the reserved "
                        "name")
                # The materiality discipline, replayed
                # (live verdict()): while a re-filing's
                # materiality stands open, the reopened
                # verdict is the candidacy's only verdict,
                # its seat barred to the hand that signed
                # the refusal (or the mooting) it answers;
                # a reopened verdict anywhere else stands
                # on nothing (slice D).
                if cand.get("materiality") == "pending":
                    if e[2] != "reopened":
                        bad("verdict event on a candidacy "
                            "whose materiality stands open")
                    else:
                        sc_v = state_candidacy(
                            claim, cand["number"])
                        ref_v = (sc_v or {}).get("refiling")
                        prior_v = state_candidacy(
                            ref_v["prior_claim"],
                            ref_v["prior_candidacy"]) \
                            if ref_v else None
                        if prior_v is None:
                            bad("reopened verdict with no "
                                "re-filing behind it")
                        barred_v = prior_v["refusal"][
                            "grader"] if ref_v[
                                "addressee"] == "refusal" \
                            else prior_v["moot"]["actor"]
                        if _pair_overlap(grader, barred_v):
                            bad("reopened verdict signed "
                                "by the hand that refused "
                                "it")
                        cand["materiality"] = "reopened"
                elif e[2] == "reopened":
                    bad("verdict event carries the re-filing "
                        "value with no materiality standing "
                        "open")
                if e[5] == _EMPTY_REASON_DIGEST:
                    bad("verdict event carries the digest of "
                        "an empty reason")
                if any(_pair_overlap(grader, pr)
                       for pr in conflict_closed(claim, cand)):
                    bad("verdict event signed by a hand the "
                        "conflict line closes out")
                if e[3] == KEEPER:
                    # The keeper's sole-root recusal, as
                    # verdict() computes it: one root group,
                    # and the filer inside it.
                    groups = []
                    if claim in first_oid:
                        for pair in obs[first_oid[claim]][
                                "roots"]:
                            pair = list(pair)
                            if not any(_pair_overlap(
                                    pair, g) for g in groups):
                                groups.append(pair)
                    if len(groups) == 1 and _pair_overlap(
                            cand["filer"], groups[0]):
                        bad("verdict event signed by the "
                            "keeper on a claim filed by its "
                            "sole root")
                    if e[2] in ("promote", "refuse"):
                        # The keeper may not sign a verdict
                        # that creates a conflict the keeper
                        # would then judge (live verdict()):
                        # where the other value already
                        # governs on this candidacy, the
                        # keeper's hand stays off (slice C
                        # fix round 2, Grok's break 2).
                        proms, refs = \
                            replay_governing_decisions(
                                claim, cand)
                        if (e[2] == "promote" and refs) or (
                                e[2] == "refuse" and proms):
                            bad("verdict event signed by "
                                "the keeper creating a "
                                "conflict")
                # The record the event supports carries the
                # relied-upon refs: each must name material
                # the packet carries (verdict() validates
                # them live; the packet only grows, so a ref
                # honest at signing is present at replay).
                seen = verdict_event_counts.get(claim, 0)
                verdict_event_counts[claim] = seen + 1
                verdict_event_at[(claim, seen)] = index
                recs = state["verdicts"].get(claim, [])
                if seen < len(recs):
                    sc = state_candidacy(claim, cand["number"])
                    if sc is not None:
                        srcs = {s[0][1] for s in
                                sc["packet"]["sources"]}
                        assocs_p = set(
                            sc["packet"]["associations"])
                        for rk, rkey in recs[seen][
                                "relied_upon"]:
                            if (rk == "src"
                                    and rkey not in srcs) or (
                                    rk == "assoc"
                                    and rkey not in assocs_p):
                                bad("verdict record relies "
                                    "on material the packet "
                                    "does not carry")
                replay_verdicts.setdefault(claim, []).append({
                    "candidacy": cand["number"],
                    "value": e[2], "grader": grader,
                    "reason_digest": e[5], "at": seen})
            elif kind == "moot":
                claim = e[1]
                own = replay_candidacies.get(claim) or []
                if not own or own[-1]["outcome"] is not None:
                    bad("moot event with no live candidacy")
                cand = own[-1]
                if cand.get("materiality") == "pending":
                    bad("moot event on a candidacy whose "
                        "materiality stands open")
                settler, relation = e[2], e[3]
                actor = [e[5], e[4]]
                if relation not in ("for", "against"):
                    bad("moot event with an unknown relation")
                # The live rules, replayed (moot()): the
                # reserved name signs nothing, an empty reason
                # digests to nothing, the settler must be a
                # standing working claim the packet carries,
                # and the signer stands clear of the filer
                # (slice C fix round 1, Grok's break 1).
                if e[4] == "dot" or e[5] == "dot":
                    bad("moot event signed by the reserved "
                        "name")
                if e[6] == _EMPTY_REASON_DIGEST:
                    bad("moot event carries the digest of an "
                        "empty reason")
                if replay[settler]["status"] != "working":
                    bad("moot event settles on a claim that "
                        "does not stand working")
                sc = state_candidacy(claim, cand["number"])
                if sc is not None and settler not in \
                        sc["packet"]["associations"]:
                    bad("moot event settles on a claim the "
                        "packet does not carry")
                if _pair_overlap(actor, cand["filer"]):
                    bad("moot event signed by the filer")
                state_moot = (sc or {}).get("moot")
                claim_roots = [list(p) for p in
                               obs[first_oid[claim]]["roots"]] \
                    if claim in first_oid else []
                if relation == "for":
                    # A root of the claim, a CURRENT decision
                    # grader on the candidacy, or the keeper
                    # -- and the executor on the record is
                    # the signer. The grader's chair is live
                    # governing()'s (promote_all/refuse_all):
                    # per-grader latest, stale set aside. A
                    # grader who replaced their decision
                    # with a hold no longer stands in it
                    # (slice C fix round 2, Grok's break 3).
                    proms, refs = \
                        replay_governing_decisions(claim, cand)
                    allowed = actor[1] == KEEPER or any(
                        _pair_overlap(actor, pr)
                        for pr in claim_roots) or any(
                        _pair_overlap(actor, rec["grader"])
                        for rec in proms + refs)
                    if not allowed:
                        bad("moot-for event signed by a hand "
                            "with no standing to moot it")
                    executor = actor
                    if state_moot is not None and not \
                            _pair_overlap(
                                state_moot["executor"], actor):
                        bad("moot-for record names an executor "
                            "other than its signer")
                    citations, one_claim = [settler], False
                else:
                    # Against: the signer stands clear of the
                    # whole conflict line, and the executor
                    # and citations are recomputed as moot()
                    # computes them -- a birth root of the
                    # claim or the keeper executes, never the
                    # signer or the filer, and the citations
                    # are the settler and the first bearing
                    # claim.
                    if any(_pair_overlap(actor, pr)
                           for pr in conflict_closed(
                               claim, cand)):
                        bad("moot-against event signed by a "
                            "hand the conflict line closes "
                            "out")
                    executor = None
                    if state_moot is not None:
                        executor = state_moot["executor"]
                    if executor is None or "dot" in executor \
                            or _pair_overlap(executor, actor) \
                            or _pair_overlap(
                                executor, cand["filer"]):
                        bad("moot-against record names no "
                            "lawful executor")
                    # Standing, as live moot() names it: any
                    # birth root or the keeper may execute --
                    # replay accepts the lawful hand the
                    # record names, never one hand it would
                    # choose in their place (slice C fix
                    # round 2, Grok's break 1).
                    if executor[1] != KEEPER and not any(
                            _pair_overlap(executor, pr)
                            for pr in claim_roots):
                        bad("moot-against executor is not "
                            "a standing holder")
                    # Citations, rebuilt as live moot()
                    # builds them: the settler, then the
                    # first bearing claim -- the packet's
                    # working claims less the settler,
                    # best-proven first; one_claim says the
                    # settler stands alone (break 1).
                    pool = []
                    if sc is not None:
                        pool = [k for k in
                                sc["packet"]["associations"]
                                if k != settler
                                and k in replay
                                and replay[k]["status"]
                                == "working"]
                    pool.sort(key=lambda k: (
                        -replay[k]["promotions"], k))
                    citations = [settler] + pool[:1]
                    one_claim = len(citations) == 1
                own[-1]["outcome"] = "mooted"
                own[-1]["moot"] = {
                    "settler": settler, "relation": relation,
                    "actor": actor, "executor": executor,
                    "citations": citations,
                    "one_claim": one_claim,
                    "reason_digest": e[6]}
            elif kind == "withdraw":
                claim = e[1]
                actor = [e[3], e[2]]
                if e[2] == "dot" or e[3] == "dot":
                    bad("withdraw event signed by the "
                        "reserved name")
                if e[4] == _EMPTY_REASON_DIGEST:
                    bad("withdraw event carries the digest "
                        "of an empty reason")
                own = replay_candidacies.get(claim) or []
                if not own or own[-1]["outcome"] is not None:
                    # No candidacy of its own: the event may
                    # be a DUPLICATE EXIT (design section 2,
                    # slice F) -- the duplicate's root
                    # withdrawing it from another claim's
                    # live candidacy, whose records the exit
                    # rides. The live rules, replayed
                    # (withdraw_duplicate()): prior only,
                    # no promote or refuse verdict signed
                    # yet, the materiality not pending, the
                    # signer a birth root of the duplicate,
                    # no root twice, and the proviso -- no
                    # root of the duplicate is a root or
                    # the filer of the live candidacy.
                    host = None
                    for other, cands in \
                            replay_candidacies.items():
                        if other == claim or not cands or \
                                cands[-1]["outcome"] is not None:
                            continue
                        if claim in cands[-1]["duplicates"]:
                            host = (other, cands[-1])
                            break
                    if host is None:
                        bad("withdraw event with no live "
                            "candidacy")
                    other, cand = host
                    if cand.get("materiality") == "pending":
                        bad("duplicate-exit event on a "
                            "candidacy whose materiality "
                            "stands open")
                    opened = replay_open_index.get(
                        (other, cand["number"]))
                    if claim not in first_obs_index or \
                            opened is None or \
                            first_obs_index[claim] >= opened:
                        bad("duplicate-exit event for a "
                            "late copy: the exit belongs to "
                            "a prior duplicate")
                    if any(rec["candidacy"] == cand["number"]
                           and rec["value"] in ("promote",
                                                "refuse")
                           for rec in replay_verdicts.get(
                               other, [])):
                        bad("duplicate-exit event after a "
                            "promote or refuse verdict was "
                            "signed on the candidacy")
                    groups = replay_root_groups(claim)
                    mine = None
                    for members in groups:
                        if any(_pair_overlap(actor, list(p))
                               for p in members):
                            mine = members
                            break
                    if mine is None:
                        bad("duplicate-exit event by a "
                            "hand that is not a birth root "
                            "of the duplicate")
                    shared = [tuple(cand["filer"])]
                    for members in replay_root_groups(other):
                        shared.extend(tuple(p)
                                      for p in members)
                    if any(_pair_overlap(list(p), list(s))
                           for members in groups
                           for p in members for s in shared):
                        bad("duplicate-exit event for a "
                            "duplicate whose root is a root "
                            "or the filer of the live "
                            "candidacy: the proviso (design "
                            "sections 1 and 2)")
                    done = [x for x in cand.get("exits", [])
                            if x["duplicate"] == claim]
                    if any(any(_pair_overlap(w["actor"],
                                             list(p))
                               for p in mine) for w in done):
                        bad("duplicate-exit event repeats a "
                            "root's withdrawal")
                    cand.setdefault("exits", []).append(
                        {"duplicate": claim,
                         "actor": actor,
                         "reason_digest": e[4]})
                    done = [x for x in cand["exits"]
                            if x["duplicate"] == claim]
                    if groups and all(
                            any(any(_pair_overlap(
                                        w["actor"], list(p))
                                    for p in members)
                                for w in done)
                            for members in groups):
                        cand["duplicates"].remove(claim)
                        cand.setdefault("exited", []).append(
                            claim)
                    continue
                cand = own[-1]
                # The live rules, replayed (withdraw()):
                # the reserved name signs nothing, an empty
                # reason digests to nothing, the signer is
                # a birth root of the claim, no root
                # withdraws twice, and the candidacy ends
                # only when every root group has withdrawn
                # (slice E).
                if cand.get("materiality") == "pending":
                    bad("withdraw event on a candidacy "
                        "whose materiality stands open")
                groups = replay_root_groups(claim)
                mine = None
                for members in groups:
                    if any(_pair_overlap(actor, list(p))
                           for p in members):
                        mine = members
                        break
                if mine is None:
                    bad("withdraw event by a hand that is "
                        "not a birth root of the claim")
                done = cand.setdefault("withdrawals", [])
                if any(any(_pair_overlap(
                        w["actor"], list(p)) for p in mine)
                        for w in done):
                    bad("withdraw event repeats a root's "
                        "withdrawal")
                done.append({"actor": actor,
                             "reason_digest": e[4]})
                if groups and all(
                        any(any(_pair_overlap(
                            w["actor"], list(p))
                            for p in members)
                            for w in done)
                        for members in groups):
                    cand["outcome"] = "withdrawn"
            elif kind == "refuse":
                claim = e[1]
                ground = e[2]
                executor = [e[4], e[3]]
                own = replay_candidacies.get(claim) or []
                if not own or own[-1]["outcome"] is not None:
                    bad("refuse event with no live candidacy")
                cand = own[-1]
                # The live rules, replayed (refuse()): the
                # reserved name executes nothing, no refusal
                # lands while a materiality stands open, the
                # record in state carries the governing
                # verdict's grader and digest, and the
                # grounds -- citations or mechanics --
                # recompute from the packet and the standing
                # of the moment (slice D).
                if e[3] == "dot" or e[4] == "dot":
                    bad("refuse event signed by the reserved "
                        "name")
                if cand.get("materiality") == "pending":
                    bad("refuse event on a candidacy whose "
                        "materiality stands open")
                sc = state_candidacy(claim, cand["number"])
                srec = (sc or {}).get("refusal")
                if srec is None:
                    bad("refuse event with no refusal "
                        "record in state")
                if srec["ground"] != ground or \
                        srec["executor"] != executor or \
                        srec["reason_digest"] != e[5]:
                    bad("refusal record does not match its "
                        "event")
                proms, refs = replay_governing_decisions(
                    claim, cand)
                if not refs:
                    bad("refuse event with no governing "
                        "refuse verdict")
                gov_r = refs[-1]
                full_v = state["verdicts"].get(claim, [])
                at = gov_r.get("at")
                full_rec = full_v[at] if isinstance(
                    at, int) and 0 <= at < len(full_v) else None
                if full_rec is None or full_rec["ground"] \
                        != ground or srec["grader"] \
                        != full_rec["grader"] or \
                        srec["reason_digest"] \
                        != full_rec["reason_digest"]:
                    bad("refusal record does not carry the "
                        "governing verdict")
                claim_roots = [list(p) for p in
                               obs[first_oid[claim]]["roots"]] \
                    if claim in first_oid else []
                if proms:
                    if any(_pair_overlap(
                            executor, r["grader"])
                            for r in proms + refs):
                        bad("conflicted refusal executed "
                            "by a verdict's own signer")
                    if executor[1] != KEEPER and any(
                            _pair_overlap(executor, pr)
                            for pr in conflict_closed(
                                claim, cand)):
                        bad("conflicted refusal executed "
                            "by a hand the line closes out")
                else:
                    if any(_pair_overlap(
                            executor, r["grader"])
                            for r in refs):
                        bad("refusal executed by its "
                            "grader")
                    if executor[1] != KEEPER:
                        if not any(
                                executor[0] == p[0]
                                or executor[1] == p[1]
                                for p in claim_roots):
                            bad("refusal executed by a "
                                "hand with no standing")
                        if _pair_overlap(
                                executor, cand["filer"]):
                            bad("refusal executed by the "
                                "filer")
                    elif _pair_overlap(
                            executor, cand["filer"]) and \
                            not replay_keeper_only_roots(
                                claim):
                        bad("refusal executed by the "
                            "filer without the keeper-born "
                            "exception")
                for other in replay:
                    if other != claim and replay[other][
                            "status"] == "working" and \
                            _birth_match(birth_pair(claim),
                                         birth_pair(other)):
                        bad("refuse event on an exact "
                            "duplicate of a standing claim")
                if ground == "merits":
                    pool = [k for k in sc["packet"][
                        "associations"]
                        if k in replay and replay[k][
                            "status"] == "working"]
                    pool.sort(key=lambda k: (
                        -replay[k]["promotions"], k))
                    expected = [{
                        "claim": k, "drawer": "working",
                        "promotions": replay[k][
                            "promotions"]}
                        for k in pool[:2]]
                    if not expected or srec["citations"] \
                            != expected or srec["one_claim"] \
                            != (len(expected) == 1) or \
                            srec["mechanics"] != []:
                        bad("refusal citations do not "
                            "recompute from the shelf of "
                            "the moment")
                    for cited in expected:
                        roots_c = [list(p) for p in obs[
                            first_oid[cited["claim"]]][
                                "roots"]] if cited["claim"] \
                            in first_oid else []
                        if any(_pair_overlap(executor, pr)
                               for pr in roots_c):
                            bad("refusal executed by a "
                                "root of a claim it cites")
                else:
                    if srec["citations"] != [] or \
                            srec["one_claim"]:
                        bad("inadmissibility refusal "
                            "carrying citations")
                    latest_m = {}
                    for line in sc["packet"]["mechanics"]:
                        latest_m[line["check"]] = line
                    fails = [latest_m[k] for k in (
                        "containment", "fidelity")
                        if latest_m.get(k, {}).get(
                            "result") == "fail"]
                    if srec["mechanics"] != fails:
                        bad("refusal mechanics do not "
                            "recompute from the packet's "
                            "latest lines")
                if srec["packet_version"] != _packet_version(
                        sc["packet"]):
                    bad("refusal record's packet version "
                        "does not recompute")
                # The source-gone wait, replayed (live
                # _source_wait): the refusal may not
                # execute over a relied-upon source that
                # died after its verdict was signed (slice
                # E).
                if replay_source_wait(claim, cand, full_rec):
                    bad("refuse event executed over a "
                        "source-gone wait: a source the "
                        "verdict relied upon stood flagged "
                        "gone, unre-signed and unre-checked")
                own[-1]["outcome"] = "refused"
                own[-1]["refusal"] = srec
            elif kind == "not_reopened":
                claim = e[1]
                actor = [e[3], e[2]]
                own = replay_candidacies.get(claim) or []
                if not own or own[-1]["outcome"] is not None:
                    bad("not_reopened event with no live "
                        "candidacy")
                cand = own[-1]
                # The live rules, replayed (not_reopened()):
                # the ruling stands only on a candidacy
                # whose materiality is open, signed clear of
                # the conflict line and of the hand that
                # signed the refusal (or mooting) it answers
                # (slice D).
                if e[2] == "dot" or e[3] == "dot":
                    bad("not_reopened event signed by the "
                        "reserved name")
                if e[4] == _EMPTY_REASON_DIGEST:
                    bad("not_reopened event carries the "
                        "digest of an empty reason")
                if cand.get("materiality") != "pending":
                    bad("not_reopened event on a candidacy "
                        "whose materiality does not stand "
                        "open")
                if any(_pair_overlap(actor, pr)
                       for pr in conflict_closed(claim, cand)):
                    bad("not_reopened event signed by a "
                        "hand the conflict line closes out")
                sc = state_candidacy(claim, cand["number"])
                srec = (sc or {}).get("not_reopened")
                if srec is None or srec["actor"] != actor \
                        or srec["reason_digest"] != e[4]:
                    bad("not-reopened record does not "
                        "match its event")
                ref_n = (sc or {}).get("refiling")
                prior_n = state_candidacy(
                    ref_n["prior_claim"],
                    ref_n["prior_candidacy"]) if ref_n else None
                if prior_n is None:
                    bad("not_reopened event with no "
                        "re-filing behind it")
                barred_n = prior_n["refusal"]["grader"] \
                    if ref_n["addressee"] == "refusal" \
                    else prior_n["moot"]["actor"]
                if _pair_overlap(actor, barred_n):
                    bad("not_reopened event signed by the "
                        "hand that refused it")
                own[-1]["outcome"] = "not_reopened"
                own[-1]["not_reopened"] = srec
                cand["materiality"] = "closed"
            elif kind == "decay_edges":
                if e[2] == "dot" or (len(e) == 4
                                     and e[3] == "dot"):
                    bad("decay_edges event signed by the "
                        "reserved name")
                try:
                    rate = float(e[1])
                except ValueError:
                    bad("decay event rate")
                if e[1] != str(rate):
                    bad("decay event rate not canonical")
                edges = {k: w * (1.0 - rate) for k, w in edges.items()
                         if abs(w * (1.0 - rate)) >= 1e-12}
                edge_sources = {}
            elif kind == "retire_request":
                _, claim, source, source_bare, _reason = e
                if source == "dot":
                    bad("retire_request event signed by "
                        "the reserved name")
                if claim not in replay:
                    bad("retire_request for unknown claim in replay")
                if source != KEEPER and source_bare not in {
                        p[0] for p in roots_seen(claim)}:
                    bad("retire_request authority in replay")
                retire_requests.setdefault(claim, []).append(
                    (source_bare, source))
            elif kind == "resolve_request":
                _, claim, cid, source, source_bare, _reason = e
                if source == "dot":
                    bad("resolve_request event signed by "
                        "the reserved name")
                if claim not in replay:
                    bad("resolve_request for unknown claim in "
                        "replay")
                a = replay[claim]
                if a["status"] in ("superseded", "retired"):
                    bad("resolve_request on a closed claim in "
                        "replay")
                if cid not in a["contradictions"]:
                    bad("resolve_request for unknown contradiction "
                        "in replay")
                if source != KEEPER and source_bare not in {
                        p[0] for p in roots_seen(claim)}:
                    bad("resolve_request authority in replay")
                resolve_requests.setdefault((claim, cid), []).append(
                    (source_bare, source))
            elif kind == "rest_on":
                _, dep, base, source, source_bare = e
                if source == "dot":
                    bad("rest_on event signed by the "
                        "reserved name")
                if dep not in replay or base not in replay:
                    bad("rest_on for unknown claim in replay")
                if replay[dep]["status"] == "retired":
                    bad("rest_on by a retired claim in replay")
                if replay[base]["status"] == "superseded":
                    bad("rest_on a tombstone in replay")
                if source != KEEPER and source_bare not in {
                        p[0] for p in roots_seen(dep)}:
                    bad("rest_on authority in replay")
                seen, stack = set(), [base]
                while stack:
                    cur = stack.pop()
                    if cur == dep:
                        bad("rest cycle in replay")
                    if cur in seen:
                        continue
                    seen.add(cur)
                    stack += rests.get(cur, ())
                rests.setdefault(dep, set()).add(base)
            elif kind == "retire":
                _, claim, source, source_bare, reason, deps_s = e
                if source == "dot":
                    bad("retire event signed by the "
                        "reserved name")
                if replay_closed(claim):
                    bad("retire event on a claim closed by a "
                        "live candidacy")
                a = assoc(claim)
                if a["status"] in ("superseded", "retired"):
                    bad("retire event on a claim that cannot "
                        "retire in replay")
                pairs = fence_pairs(claim)
                groups, eligible = _fence_groups(pairs)
                stake = stake_at(claim, index)
                if _execution_path(
                        groups, eligible,
                        retire_requests.get(claim, []),
                        (source_bare, source), keeper_stake=stake,
                        delay_ok=_delay_satisfied(
                            state["events"], claim, index)) is None:
                    bad("retire authority in replay")
                expected = _dependents(
                    {k: v["supersedes"] for k, v in replay.items()},
                    edges, rests,
                    {k: roots_seen(k) for k in replay}, claim)
                if deps_s != json.dumps(list(expected)):
                    bad("retire dependents in replay")
                a["status"] = "retired"
                a["retired_reason"] = reason
                a["disputed_from"] = ""
                a["margin_demoted"] = False
                edges = {k: w for k, w in edges.items()
                         if claim not in k}
                edge_sources = {k: v for k, v in
                                edge_sources.items()
                                if claim not in k}
                # FIX (round 3, adjacent to claim 2): the
                # sweep's trigger is live retire()'s -- EXACT
                # content texts (the claim-18 rule, whose
                # live comment already claimed retirement:
                # "a fold collision must not import this
                # claim's spent roots into an unrelated claim
                # at retirement either"). This branch went on
                # intersecting folded content KEYS, so a
                # fold-collision holder inherited in replay
                # what live never gave it, and the honest
                # history failed its own rollback.
                # FIX (Claude claim B): the sweep intersects
                # _inherit_key keys (case folded, whitespace
                # collapsed, accents distinct), exactly as
                # live retire() now does.
                # FIX (Claude é): the key NFC-normalises, as
                # in live retire().
                own_keys = {_inherit_key(obs[i]["content"])
                            for i in a["observation_ids"]}
                for other in sorted(replay):
                    if other == claim:
                        continue
                    other_a = replay[other]
                    if other_a["status"] not in (
                            "quarantine", "working", "disputed"):
                        continue
                    if own_keys & {_inherit_key(
                            obs[i]["content"]) for i in
                            other_a["observation_ids"]}:
                        inherit_retired(other, claim)
            elif kind == "demote_margin":
                a = assoc(e[1])
                if a["status"] != "working" or not margin_veto(e[1]):
                    bad("demote_margin event invalid in replay")
                a["status"] = "quarantine"
                a["margin_demoted"] = True
                a["demotions"] += 1
            elif kind == "restore_margin":
                a = assoc(e[1])
                if a["status"] != "quarantine" \
                        or not a["margin_demoted"] \
                        or a["promotions"] < 1 or a["contradictions"] \
                        or margin_veto(e[1]) or not terms_met(e[1]):
                    bad("restore_margin event invalid in replay")
                a["status"] = "working"
                a["margin_demoted"] = False
            elif kind == "retrieve":
                retrieve_events += 1
            elif kind == "discharge_receipt":
                # The receipted discharge (receipted-
                # event slice, Dec 28, 2026): the walk
                # itself judges nothing here -- the
                # receipt is verified where the discharge
                # is judged, in discharge_verified_state,
                # which scans the event log directly
                # because the receipt stands after the
                # candidacy's opening this walk is
                # replaying. The walk prices only the
                # event's shape: ten string fields, the
                # stamped hashes hash-shaped, and the
                # four stamped structures parseable --
                # a receipt whose fields do not parse is
                # malformed history, refused here rather
                # than carried.
                # FIX (Grok audit, Part 2 break 2): shape
                # alone let a forged receipt stand in the
                # log -- a candidacy number that is no
                # candidacy ("dot" in the number's field),
                # on a claim that never fell under a
                # discharge, carrying "{}" where the sets,
                # the anchor and the line references
                # ride. The stamp's TRUTH still belongs
                # to discharge_verified_state; what the
                # walk prices now is the event's standing
                # to be in the log at all: the candidacy
                # it names exists and fell under an
                # inadmissibility discharge, and the four
                # structures carry the schemas the live
                # door writes (_discharge_receipt).
                if len(e) != 10 \
                        or not _is_packet_hash(e[3]) \
                        or not _is_packet_hash(e[4]) \
                        or e[5] != "inadmissibility":
                    bad("discharge_receipt event "
                        "malformed in replay")
                if not _discharge_receipt_candidacy_ok(
                        e, state["candidacies"]):
                    bad("discharge_receipt event names "
                        "no candidacy answering an "
                        "inadmissibility refusal in "
                        "replay")
                if not _discharge_receipt_payloads_ok(e):
                    bad("discharge_receipt event "
                        "malformed in replay")
            elif kind == "contest":
                # The contests pointer (contests slice,
                # Dec 28, 2026): the walk prices only the
                # event's shape -- five fields, the actor
                # one key's own pair. The pointer is
                # derived from the log by contests() and
                # changes no replayed state: it witnesses
                # nothing and displaces nothing, so the
                # final comparison has nothing to add.
                if len(e) != 5 \
                        or not _key_pair_ok((e[4], e[3])):
                    bad("contest event malformed in replay")
                # FIX (Grok audit, Part 2 break 1): the
                # reserved name is its own pair, so the
                # pair check alone passes a contest signed
                # ["dot", "dot"] -- an event live contest()
                # refuses at the door ("'dot' is reserved:
                # the gate signs no contests pointer").
                # The bar live states is stated here too,
                # as the sibling branches state theirs.
                if e[3] == "dot" or e[4] == "dot":
                    bad("contest event signed by the "
                        "reserved name")
            else:
                bad(f"unknown event {kind!r} in replay")
            for _a in note_shelf_claims:
                _w = _a in replay \
                    and replay[_a]["status"] == "working"
                if _w != shelf_working[_a]:
                    shelf_transitions[_a].append((index, _w))
                    shelf_working[_a] = _w
        if any(pending_bridges.values()):
            bad("bridge merge missing from history at end of replay")
        if retrieve_events != state["retrievals"]:
            bad("retrievals do not match retrieve events")
        if seen_obs != set(obs) or set(replay) != set(assocs):
            bad("replay does not cover observations/associations")
        for key, a in assocs.items():
            r = replay[key]
            if r["status"] != a["status"] \
                    or sorted(r["observation_ids"]) \
                    != a["observation_ids"] \
                    or r["contradictions"] != {
                        cid: (v["source_id"], v["source_keys"][0])
                        for cid, v in a["contradictions"].items()} \
                    or r["promotions"] != a["promotions"] \
                    or r["demotions"] != a["demotions"] \
                    or r["superseded_by"] != a["superseded_by"] \
                    or sorted(r["supersedes"]) != a["supersedes"] \
                    or [list(p) for p in sorted(r["consumed_roots"])] \
                    != [list(p) for p in sorted(
                        {tuple(p) for p in a["consumed_roots"]})] \
                    or r["disputed_from"] != a["disputed_from"] \
                    or r["margin_demoted"] != a["margin_demoted"] \
                    or r["retired_reason"] \
                    != a.get("retired_reason", ""):
                bad(f"history does not replay to association {key!r}")
        for key, a in assocs.items():
            if replay_stage.get(key, 1) != a.get("stage", 1):
                bad(f"history does not replay to the stage of "
                    f"{key!r}")
        # Round 3 (claim 2): the inherited-from sets, derived
        # by this replay (the gate-flag pattern): read by
        # rollback() after the load; the derivation is
        # authoritative over any set a snapshot records, so a
        # recorded set can neither invent an inheritance the
        # history never made nor erase one it did.
        self._replay_inherited_from = {
            k: sorted(v["inherited_from"])
            for k, v in replay.items()}
        def _candidacy_shape(c):
            mo = c.get("moot")
            return {"number": c["number"], "filer": c["filer"],
                    "contributors": c["contributors"],
                    "duplicates": c["duplicates"],
                    "outcome": c["outcome"],
                    "moot": None if mo is None else {
                        "settler": mo["settler"],
                        "relation": mo["relation"],
                        "actor": mo["actor"],
                        "executor": mo["executor"],
                        "citations": mo["citations"],
                        "one_claim": mo["one_claim"],
                        "reason_digest": mo["reason_digest"]},
                    # Refusal and the materiality ruling are
                    # derived by their replay branches from
                    # the events and compared whole, like the
                    # moot record; the re-filing record,
                    # materiality state and mechanics ride
                    # state under the fault layer, as the
                    # packet does. Notes ride state too --
                    # bound by the fault layer to their
                    # verdict, ground, actor and packet
                    # version, and proven against the
                    # replayed shelf window above (slice D
                    # fix round 2). Withdrawals are derived
                    # by their replay branch from the
                    # withdraw events and compared on actor
                    # and digest; the reason text rides
                    # state, bound by the fault layer to its
                    # digest (slice E).
                    "refusal": c.get("refusal"),
                    "not_reopened": c.get("not_reopened"),
                    "withdrawals": [
                        {"actor": w["actor"],
                         "reason_digest": w["reason_digest"]}
                        for w in c.get("withdrawals") or []],
                    # Duplicate exits are derived by the
                    # withdraw branch's exit path from the
                    # withdraw events and compared on the
                    # duplicate, the actor and the digest;
                    # the reason text rides state, bound by
                    # the fault layer to its digest, and
                    # the exited list is derived whole
                    # (slice F).
                    "exits": [
                        {"duplicate": x["duplicate"],
                         "actor": x["actor"],
                         "reason_digest": x["reason_digest"]}
                        for x in c.get("exits") or []],
                    "exited": list(c.get("exited") or [])}
        if {k: [_candidacy_shape(c) for c in v]
                for k, v in replay_candidacies.items() if v} != \
                {k: [_candidacy_shape(c) for c in v]
                 for k, v in state["candidacies"].items() if v}:
            bad("history does not replay to candidacies")
        if replay_presentations != state["presentations"]:
            bad("presentations do not match present events")
        for key, lst in state["verdicts"].items():
            derived = replay_verdicts.get(key, [])
            if len(derived) != len(lst) or any(
                    (d["candidacy"], d["value"],
                     tuple(d["grader"]), d["reason_digest"])
                    != (r["candidacy"], r["value"],
                        tuple(r["grader"]), r["reason_digest"])
                    for d, r in zip(derived, lst)):
                bad(f"verdicts of {key!r} do not match "
                    f"verdict events")
        for key in replay_verdicts:
            if key not in state["verdicts"]:
                bad(f"verdict events on {key!r} hold no "
                    f"records in state")
        # Refusal-attempt notes, replayed (slice D fix
        # round 2, Grok's break 1): the fault layer binds
        # each note to its verdict, its ground, its actor
        # and its packet version; the empty shelf is
        # temporal, and this walk is the only reader that
        # can prove it. The note's verdict governed from
        # its own event until a later verdict on the
        # candidacy by an overlapping grader replaced
        # it. The note is refused only when the record
        # PROVES the shelf never stood empty in that
        # window: every present on the claim or a
        # birth-twin at or before the verdict (a packet
        # changes only at a present, so the final packet
        # is then the window's packet), and the packet's
        # associations between them covering the whole
        # window with working intervals. Where a present
        # inside the window may have grown the packet
        # past the note's own version, the shelf of the
        # attempt's moment is not provable from the
        # record, and the note stands; a note bound to
        # the final packet is excused by no present,
        # because the packet it names is the packet the
        # proof reads (slice D fix round 3).
        _n_events = len(state["events"])
        for key, lst in state["candidacies"].items():
            for c in lst:
                for note in c.get("notes") or []:
                    recs_n = state["verdicts"].get(key, [])
                    ordinal = None
                    for i, r in enumerate(recs_n):
                        if r["candidacy"] == c["number"] \
                                and r["value"] == "refuse" \
                                and r["ground"] \
                                == note["ground"] \
                                and r["grader"] \
                                == note["grader"] \
                                and r["reason_digest"] \
                                == note["reason_digest"]:
                            ordinal = i
                            break
                    if ordinal is None:
                        bad("refusal-attempt note names "
                            "no refuse verdict")
                    start = verdict_event_at.get(
                        (key, ordinal))
                    if start is None:
                        bad("refusal-attempt note's "
                            "verdict has no event")
                    end = _n_events
                    for j in range(ordinal + 1,
                                   len(recs_n)):
                        if recs_n[j]["candidacy"] \
                                == c["number"] \
                                and _pair_overlap(
                                    recs_n[j]["grader"],
                                    note["grader"]):
                            nxt = verdict_event_at.get(
                                (key, j))
                            if nxt is not None:
                                end = nxt
                            break
                    _bp = birth_pair(key)
                    group = birth_groups.get(
                        _bp[1], {key}) if _bp is not None \
                        else {key}
                    last_present = -1
                    for g in group:
                        for p in present_indices_by_claim \
                                .get(g, []):
                            if p > last_present:
                                last_present = p
                    # The skip is the proof's relaxation,
                    # and it reaches only a note whose own
                    # packet a later present may have grown
                    # past: a note bound to the final
                    # packet names the packet as it finally
                    # stands, so every association the
                    # proof reads was already in the packet
                    # the note was written against, and a
                    # post-verdict merge -- one that added
                    # a source only, say -- excuses nothing
                    # (slice D fix round 3, Grok's break).
                    if last_present > start and \
                            note["packet_version"] != \
                            _packet_version(c["packet"]):
                        continue
                    ivs = []
                    for a in c["packet"]["associations"]:
                        cur = None
                        for idx, w in shelf_transitions.get(
                                a, []):
                            if w and cur is None:
                                cur = idx
                            elif not w and cur is not None:
                                ivs.append((cur, idx))
                                cur = None
                        if cur is not None:
                            ivs.append((cur, _n_events))
                    ivs.sort()
                    covered = start
                    for s_iv, e_iv in ivs:
                        if s_iv > covered:
                            break
                        covered = max(covered, e_iv)
                    if covered >= end:
                        bad("refusal-attempt note on a "
                            "candidacy whose shelf never "
                            "stood empty under its "
                            "verdict")
        if [[dep, base] for dep in sorted(rests)
                for base in sorted(rests[dep])] != state["rests"]:
            bad("history does not replay to rests")
        if edges != {(a, b): w for a, b, w in state["edges"]}:
            bad("history does not replay to edges")
        if edge_sources != {(a, b): {tuple(x) for x in srcs}
                            for a, b, srcs in state["edge_sources"]}:
            bad("history does not replay to edge sources")

    def rollback(self, snapshot):
        """Restore exact or refuse: hash, config, and structure.

        A recomputed hash does not launder an inconsistent state:
        lineage roots are recomputed from parents, associations must
        partition observations by claim, supersession must be an
        acyclic inverse relation, edges/weights/vectors/times must
        be finite and bounded, and a working status must satisfy the
        provenance terms it claims. NaN/Infinity are refused.
        """
        def bad(msg):
            raise ValueError(f"snapshot inconsistent: {msg}")
        if not isinstance(snapshot, dict) or \
                not {"sha256", "state"} <= set(snapshot) or \
                not set(snapshot) <= {"sha256", "state",
                                      "transition_log"}:
            bad("snapshot must have sha256 and state, and may carry "
                "a transition_log")
        state = snapshot["state"]
        if not isinstance(snapshot["sha256"], str) or \
                not isinstance(state, dict):
            bad("sha256/state types")
        try:
            blob = json.dumps(state, sort_keys=True,
                              allow_nan=False).encode()
        except (TypeError, ValueError, RecursionError):
            bad("state is not finite JSON")
        if hashlib.sha256(blob).hexdigest() != snapshot["sha256"]:
            raise ValueError("snapshot hash mismatch: refusing rollback")

        def _negative_zero(value):
            if type(value) is float:
                return value == 0.0 and math.copysign(1.0, value) < 0
            if isinstance(value, dict):
                return any(_negative_zero(v) for v in value.values())
            if isinstance(value, list):
                return any(_negative_zero(v) for v in value)
            return False
        try:
            if _negative_zero(state):
                bad("negative zero is not canonical")
        except RecursionError:
            # A value nested past the recursion limit is malformed
            # like any other: refuse it, never leak the raw error.
            bad("state nested too deeply")
        if set(state) != {"version", "config", "observations",
                          "associations", "edges", "edge_sources",
                          "events", "retrievals", "rests", "mark",
                          "receipt_mark",
                          "candidacies", "presentations",
                          "verdicts"}:
            bad("state keys")
        if type(state["version"]) is not int or \
                state["version"] != SNAPSHOT_VERSION:
            raise ValueError("snapshot version mismatch: refusing")
        # Joint 3 header mark (inside the hashed state): events
        # before it keep their legacy shapes, events at or after
        # it carry the v10 shapes. Two invariants, locked in the
        # design (Grok, confirmation round): the mark sits inside
        # its own log, and rollback never crosses it -- a marked
        # nursery takes only its own mark's snapshots with at
        # least the marked history, and a nursery holding mark-0
        # events may not adopt a migrated snapshot at all:
        # migration enters through a fresh Nursery.
        if not isinstance(state["events"], list):
            bad("events must be a list")
        mark = state["mark"]
        if type(mark) is not int or not 0 <= mark <= len(state["events"]):
            bad("mark outside its log")
        if self._mark > 0:
            if mark != self._mark or len(state["events"]) < self._mark:
                raise ValueError(
                    "rollback across the migration mark: refusing")
        elif self.events and mark != 0:
            raise ValueError(
                "a nursery holding mark-0 events may not adopt a "
                "migrated snapshot: migration enters through a "
                "fresh Nursery")
        # The receipt boundary (receipted-event slice,
        # Dec 28, 2026), under the mark's own discipline:
        # it sits inside the hashed state, and rollback
        # never crosses it -- a nursery that has lived
        # past its own boundary takes only snapshots
        # carrying the same one, and a nursery holding
        # boundary-0 events may not adopt a migrated
        # snapshot at all.
        receipt_mark = state["receipt_mark"]
        if type(receipt_mark) is not int \
                or not 0 <= receipt_mark <= len(state["events"]):
            bad("receipt_mark outside its log")
        if self._receipt_mark > 0:
            if receipt_mark != self._receipt_mark \
                    or len(state["events"]) < self._receipt_mark:
                raise ValueError(
                    "rollback across the receipt boundary: "
                    "refusing")
        elif self.events and receipt_mark != 0:
            raise ValueError(
                "a nursery holding receipt-boundary-0 events "
                "may not adopt a migrated snapshot: migration "
                "enters through a fresh Nursery")
        if not isinstance(state["config"], dict) or \
                state["config"] != self._config() or any(
                type(state["config"][k]) is not type(v)
                for k, v in self._config().items()):
            raise ValueError("snapshot config mismatch: refusing rollback "
                             "into different gate parameters")
        if type(state["retrievals"]) is not int \
                or not 0 <= state["retrievals"] <= 10 ** 12:
            bad("retrievals")
        obs, assocs = state["observations"], state["associations"]
        if not isinstance(obs, dict) or not isinstance(assocs, dict):
            bad("observations/associations must be objects")
        # Structural types before any deep check hashes, sorts or
        # compares: a wrong-typed value must meet a ValueError here,
        # not a raw TypeError inside a set()/sorted()/membership
        # below. Nothing has been mutated yet, and nothing below
        # mutates until _load -- validate-then-apply is what makes
        # a refused rollback leave the Nursery exactly as it was.
        type_fault = _snapshot_type_fault(state)
        if type_fault is not None:
            bad(type_fault)
        for key, lst in state["candidacies"].items():
            if key not in assocs or not lst:
                bad(f"candidacies of unknown or empty claim "
                    f"{key!r}")
        for key, lst in state["verdicts"].items():
            if key not in assocs or not lst:
                bad(f"verdicts of unknown or empty claim "
                    f"{key!r}")
            for r in lst:
                if r["candidacy"] > len(
                        state["candidacies"].get(key, [])):
                    bad(f"a verdict on {key!r} names a "
                        f"candidacy that does not stand")
        for key in assocs:
            if _label(key, "claim_key") != key:
                bad("claim_key not canonical")
        # Observations: types, bounds, same-claim parents, roots.
        for oid, o in obs.items():
            # FIX (round 2, claim 2): an observation born with a
            # corrects= citation carries the extra key, on the
            # gate_flag/retired_reason exists-only-when-set
            # precedent; every other observation keeps the
            # pre-round-2 shape exactly.
            if _label(oid, "obs_id") != oid or not isinstance(o, dict) or \
                    set(o) not in (
                        {"claim_key", "content", "source_id",
                         "source_keys", "parents", "observed_at",
                         "vector", "cues", "roots", "independent"},
                        {"claim_key", "content", "source_id",
                         "source_keys", "parents", "observed_at",
                         "vector", "cues", "roots", "independent",
                         "corrects"}):
                bad(f"observation {oid!r} shape")
            if o["claim_key"] not in assocs:
                bad(f"observation {oid!r} claim unknown")
            # FIX (Grok audit, Part 2 break 6): a corrects=
            # citation is a claim reference -- canonical,
            # naming a claim in the record, as live
            # observe() requires. The walk priced only its
            # type, so a citation of a claim that does not
            # exist (or no claim at all: " ", "") rode in
            # unexamined wherever the inheritance credit
            # it feeds was not load-bearing.
            if "corrects" in o and not _known_claim_label(
                    o["corrects"], assocs):
                bad(f"observation {oid!r} corrects is not a "
                    "canonical claim key naming a known claim")
            if _label(o["source_id"], "source_id") != o["source_id"]:
                bad("source_id not canonical")
            # v7: both keys ride with the source. The full key must
            # be the stored source_id; the bare key must be a fixed
            # point of the bare fold. Which bare key a full key was
            # born with cannot be re-derived here (that ambiguity is
            # exactly why both are stored); the lineage recompute
            # below pins the pairs the roots actually use.
            if not isinstance(o["source_keys"], list) \
                    or not _key_pair_ok(o["source_keys"]) \
                    or o["source_keys"][1] != o["source_id"]:
                bad("source_keys must be [bare, full] with full == "
                    "source_id and bare that key less iotas only")
            if not isinstance(o["content"], str) \
                    or not o["content"].strip() \
                    or len(o["content"]) > 10000:
                bad("content")
            if type(o["observed_at"]) is not float:
                bad("observed_at must be canonical float")
            _bounded(o["observed_at"], 0.0, 1e12, "observed_at")
            if o["parents"] is not None and (
                    not isinstance(o["parents"], list) or
                    len(o["parents"]) > 128 or
                    len(set(o["parents"])) != len(o["parents"]) or
                    o["parents"] != sorted(o["parents"])):
                bad("parents must be null (undeclared) or sorted unique list")
            for parent in o["parents"] or []:
                if parent not in obs:
                    bad("parent unknown")
                if obs[parent]["claim_key"] != o["claim_key"]:
                    bad("parent belongs to another claim")
                if type(obs[parent]["observed_at"]) is float and \
                        o["observed_at"] < obs[parent]["observed_at"]:
                    bad("child observation predates its parent")
            if not isinstance(o["vector"], list) or any(
                    type(v) is not float for v in o["vector"]):
                bad("vector must be list of canonical floats")
            if o["vector"]:
                vec = _finite_vector(o["vector"])
                if any(abs(a - b) > 1e-12 for a, b in zip(vec, o["vector"])):
                    bad("vector not normalised")
            if not isinstance(o["cues"], list) or len(o["cues"]) > 128 or \
                    o["cues"] != sorted(set(o["cues"])) or \
                    any(_label(c, "cue") != c for c in o["cues"]):
                bad("cues must be sorted unique labels")
            if not isinstance(o["roots"], list) or \
                    any(not isinstance(p, list) or len(p) != 2
                        or not all(isinstance(k, str) for k in p)
                        for p in o["roots"]) or \
                    [list(p) for p in sorted(
                        {tuple(p) for p in o["roots"]})] != o["roots"] or \
                    (o["parents"] is None and o["roots"]) or \
                    not all(_key_pair_ok(p) for p in o["roots"]):
                # Sorted canonical pairs, and undeclared lineage
                # (parents null) mints no root. Named parents do
                # NOT guarantee non-empty roots: a child of
                # rootless ancestors honestly inherits an empty
                # root set, and the lineage recompute below pins
                # the exact roots either way -- an earlier shape
                # rule demanding roots non-empty whenever parents
                # were named refused that honest snapshot.
                bad("roots must be sorted canonical key pairs; "
                    "undeclared lineage mints no root")
            if type(o["independent"]) is not bool:
                bad("independent must be bool")
        dims = {len(o["vector"]) for o in obs.values() if o["vector"]}
        if len(dims) > 1:
            bad("vector dimensions must agree across claims")
        # Parent acyclicity + root recomputation, iterative so an
        # honest deep chain rolls back instead of recursing out.
        memo = {}
        for start in obs:
            if start in memo:
                continue
            stack, visiting = [(start, False)], set()
            while stack:
                oid, expanded = stack.pop()
                if oid in memo:
                    continue
                if not expanded:
                    if oid in visiting:
                        bad("parent cycle")
                    visiting.add(oid)
                    stack.append((oid, True))
                    for parent in obs[oid]["parents"] or []:
                        if parent not in memo:
                            stack.append((parent, False))
                    continue
                visiting.discard(oid)
                o = obs[oid]
                own = {tuple(o["source_keys"])}
                if o["source_keys"][1] == "dot" and (
                        o["parents"] is not None
                        and (not o["parents"]
                             or o["independent"])):
                    # Fix round 2 (design section 3,
                    # baseline pin 21): an observation in a
                    # root-minting position under the
                    # reserved name is a forged state, not
                    # an honest one -- live observe()
                    # refuses to write it, and the house's
                    # snapshots hold no dot root (the
                    # round's scan), so replay refuses it
                    # rather than carry it.
                    bad(f"observation {oid!r} mints a "
                        f"root under the reserved name "
                        f"'dot'")
                if o["parents"] is None:
                    roots = set()
                elif o["parents"]:
                    roots = set().union(*(memo[p] for p in o["parents"]))
                else:
                    roots = own
                if o["independent"] and not o["parents"]:
                    bad("independent needs named parents")
                if o["parents"] and o["independent"]:
                    roots = roots | own
                if roots != {tuple(p) for p in o["roots"]}:
                    bad(f"roots of {oid!r} do not recompute from lineage")
                memo[oid] = roots
        # Invariant 7e margin geometry is NOT recomputed here.
        # An earlier version of this gate carried its own
        # snapshot-centroid copy of the Hopfield margin, and a
        # second hand-rolled copy sat in the final check below:
        # three implementations of one rule is how a gate drifts
        # from the live semantics it guards. The margin arm now
        # runs once, after replay, on the loaded state, through
        # the live _margin_veto itself -- the exact function
        # observe/supersede consult when they demote -- so the
        # gate cannot refuse a state live code would keep, nor
        # keep a state live code would demote.
        # Associations: partition, status terms, supersession inverse.
        contents_of = {}
        for o in state["observations"].values():
            contents_of.setdefault(o["claim_key"], set()).add(
                _content_key(o["content"]))
        retired_keys = {k for k, v in assocs.items()
                        if isinstance(v, dict)
                        and v.get("status") == "retired"}
        seen_obs = []
        for key, a in assocs.items():
            # The gate flag (slice F) rides either shape while
            # it stands, on the retired_reason precedent; its
            # VALUE is not trusted from the record -- rollback
            # derives the flags from the log and the gate
            # state attached, and the derivation wins.
            # Round 3 (claim 2): the inherited_from key rides
            # either family of shapes while non-empty, on the
            # gate_flag precedent; its VALUE is not trusted
            # from the record either -- replay derives the
            # set from the history and the derivation wins.
            if not isinstance(a, dict) or set(a) not in (
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "stage"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "stage", "gate_flag"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "retired_reason", "stage"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "retired_reason", "stage",
                     "gate_flag"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "stage", "inherited_from"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "stage", "gate_flag",
                     "inherited_from"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "retired_reason", "stage",
                     "inherited_from"},
                    {"status", "observation_ids", "contradictions",
                     "promotions", "demotions", "superseded_by",
                     "supersedes", "consumed_roots", "disputed_from",
                     "margin_demoted", "retired_reason", "stage",
                     "gate_flag", "inherited_from"}):
                bad(f"association {key!r} shape")
            if a["status"] not in STATUSES:
                bad(f"unknown status {a['status']!r}")
            # Joint 2: the reason key and the retired status stand
            # or fall together, and the reason must be canonical --
            # the cross-check against the retire event itself runs
            # with the event validation below (design section 7).
            if (a["status"] == "retired") != ("retired_reason" in a):
                bad(f"association {key!r}: retired status and "
                    "retired_reason must come together")
            if "retired_reason" in a and not _reason_canonical(
                    a["retired_reason"]):
                bad(f"association {key!r}: retired_reason is not "
                    "a canonical retirement reason")
            if "inherited_from" in a:
                inf = a["inherited_from"]
                if not isinstance(inf, list) \
                        or inf != sorted(set(inf)) \
                        or any(not isinstance(s, str)
                               or _label(s, "claim_key") != s
                               for s in inf):
                    bad(f"association {key!r}: inherited_from "
                        "must be sorted unique canonical claim "
                        "keys")
            ids = a["observation_ids"]
            if not isinstance(ids, list) or not ids or \
                    ids != sorted(set(ids)):
                bad("observation_ids must be sorted non-empty unique list")
            if any(i not in obs or obs[i]["claim_key"] != key for i in ids):
                bad("association does not partition its observations")
            seen_obs += ids
            if not isinstance(a["contradictions"], dict) or any(
                    _label(k, "contradiction_id") != k or
                    not isinstance(v, dict) or
                    set(v) != {"reason", "source_id", "source_keys"} or
                    not isinstance(v["reason"], str) or
                    not v["reason"].strip() or len(v["reason"]) > 10000 or
                    _label(v["source_id"], "source_id") != v["source_id"]
                    or not isinstance(v["source_keys"], list)
                    or not _key_pair_ok(v["source_keys"])
                    or v["source_keys"][1] != v["source_id"]
                    for k, v in a["contradictions"].items()):
                bad("contradictions must carry reason and contradictor")
            if type(a["margin_demoted"]) is not bool:
                bad("margin_demoted must be bool")
            if a["margin_demoted"] and a["status"] not in (
                    "quarantine", "disputed"):
                bad("margin_demoted outside quarantine/dispute")
            for field in ("promotions", "demotions"):
                if isinstance(a[field], bool) or \
                        not isinstance(a[field], int) or a[field] < 0:
                    bad(field)
            if a["disputed_from"] not in ("", "working", "quarantine"):
                bad("disputed_from")
            if a["status"] == "disputed" and not a["contradictions"]:
                bad("disputed without contradiction")
            if a["status"] == "disputed" and not a["disputed_from"]:
                bad("disputed without disputed_from")
            if a["status"] in ("working", "quarantine") and \
                    a["contradictions"]:
                bad(f"{a['status']} with unresolved contradictions")
            if a["status"] != "disputed" and a["disputed_from"]:
                bad("disputed_from outside dispute")
            roots = set().union(*(
                {tuple(p) for p in obs[i]["roots"]} for i in ids))
            # Root COUNTS are group counts (v7): pairs sharing either
            # key are one root, transitively. Spent counting groups
            # consumed pairs together with the claim's roots, so a
            # consumed pair bridges with a live spelling exactly as
            # it does at promotion time.
            consumed_pairs = {tuple(p) for p in a["consumed_roots"]} \
                if isinstance(a["consumed_roots"], list) and all(
                    isinstance(p, list) and len(p) == 2
                    for p in a["consumed_roots"]) else None
            if consumed_pairs is None:
                bad("consumed_roots must be key pairs")
            root_group_count, spent_group_count = _term_counts(
                roots, consumed_pairs)
            # Consumed roots are justified by own observations OR by
            # the recursive supersedes union: a disjoint-root
            # successor carries its ancestors' spent roots in its
            # consumed set without holding their observations, so the
            # allowed set is own observation roots + every superseded
            # ancestor's observation roots + every superseded
            # ancestor's consumed roots, taken recursively.
            # Laundering bound (Invariant 3): the same recursion also
            # fixes the REQUIRED set -- every root an ancestor spent
            # must still be spent here. Live supersede() unions the
            # old claim's consumed roots into its successor, so an
            # honest head's consumed set contains the transitive
            # union; a snapshot that shrinks it (or reorders the
            # supersede events so replay unions less) is laundering
            # spent roots back into spendable ones and is refused.
            allowed, required, stack, seen_anc = set(roots), set(), \
                list(a["supersedes"]), set()
            while stack:
                anc = stack.pop()
                if anc in seen_anc:
                    continue
                seen_anc.add(anc)
                if anc in assocs:
                    allowed |= set().union(*(
                        {tuple(p) for p in obs[i]["roots"]}
                        for i in assocs[anc]["observation_ids"]
                        if i in obs)) if assocs[anc]["observation_ids"] \
                        else set()
                    if isinstance(assocs[anc]["consumed_roots"], list):
                        anc_consumed = {tuple(p) for p in
                                        assocs[anc]["consumed_roots"]
                                        if isinstance(p, list)
                                        and len(p) == 2}
                        required |= anc_consumed
                        allowed |= anc_consumed
                    stack += assocs[anc]["supersedes"]
            # Retirement inheritance is the second channel
            # (live _inherit_retired, driven by retire() and
            # by observe()): a claim sharing a content key
            # with a retired claim carries the retired claim's
            # spent roots in its own consumed set. The
            # supersession recursion does not reach them, so
            # without this credit every honest retirement
            # beside a content-sharing claim failed this
            # check -- a gap standing since joint 2, exposed
            # when slice C fix round 1 (Grok's break 9) first
            # let such a retirement happen live.
            own_content = {_content_key(obs[i]["content"])
                           for i in ids if i in obs}
            for other_key, other_a in assocs.items():
                if other_key == key or not isinstance(
                        other_a, dict) or other_a.get(
                        "status") != "retired" or not isinstance(
                        other_a.get("consumed_roots"), list):
                    continue
                other_ids = other_a.get("observation_ids") or []
                # FIX (round 2, claim 2): the explicit
                # corrects= citation is a third inheritance
                # channel beside the content-key match and
                # retire()'s own loop, and it is the only one
                # that needs no content overlap at all -- a
                # correction of an unrelated text. The credit
                # now reads the citation off the claim's birth
                # observation, where the record carries it.
                if own_content & {_content_key(
                        obs[i]["content"]) for i in other_ids
                        if i in obs} or any(
                        obs[i].get("corrects") == other_key
                        for i in ids if i in obs):
                    allowed |= {tuple(p) for p in
                                other_a["consumed_roots"]
                                if isinstance(p, list)
                                and len(p) == 2}
            consumed = a["consumed_roots"]
            if not isinstance(consumed, list) or \
                    [list(p) for p in sorted(consumed_pairs)] != consumed or \
                    not consumed_pairs <= allowed:
                bad("consumed_roots")
            if not required <= consumed_pairs:
                bad("consumed_roots shrink below the recursive "
                    "supersession union: spent ancestor roots "
                    "laundered back to spendable")
            if a["status"] == "working" and (
                    root_group_count < self.min_roots
                    or a["promotions"] < 1
                    or spent_group_count < self.min_roots):
                bad("working status does not satisfy provenance terms")
            # Invariant 7e (Gemini): the working gate's structural
            # arm, stated at the status it protects. A working
            # claim's promotions must be exactly an int >= 1 -- a
            # bool/float/str that merely compares equal to 1 is
            # not a promotion count (the generic field check above
            # and the promote-event count below each catch some of
            # these; this gate states the rule here so no single
            # loosened check elsewhere can admit a working claim
            # on a non-int count). The gate's margin arm -- no
            # degenerate centroid, no working claim inside an
            # active rival's Hopfield margin -- runs after replay
            # on the loaded state through the live _margin_veto,
            # one implementation for live and rollback alike.
            # Close-rival caveat: the margin arm applies to
            # working claims only -- an honest snapshot of a claim
            # a close rival arrived against is quarantine /
            # margin_demoted, never working, and is not refused
            # for its low margin.
            if a["status"] == "working":
                if type(a["promotions"]) is not int \
                        or a["promotions"] < 1:
                    bad("working claim promotions not an int >= 1 "
                        "(Invariant 7e)")
            # Restoration path is provenance-checked too: a fabricated
            # disputed_from="working" must not resolve into working
            # on one root. Promotions and consumed roots stay coupled
            # in every status, so quarantine cannot re-spend.
            # v7 relaxation, principled: a bridge landing AFTER a
            # promotion legitimately merges spent groups (and root
            # groups) below min_roots -- the bridged-demote and the
            # re-deriving restores are live semantics, so a snapshot
            # of that honest state must roll back. What a forgery
            # still cannot fake is the promote event itself, which
            # replay re-checks against the gate as it stood at the
            # time. So below, only a claim CURRENTLY working must
            # currently satisfy the full terms (the check above);
            # historical statuses require a real promotion and a
            # non-empty spent set, nothing stronger.
            if a["disputed_from"] == "working" and a["promotions"] < 1:
                bad("disputed_from working lacks provenance terms")
            if a["promotions"] > 0 and spent_group_count < 1:
                bad("promotions without consumed roots")
            if a["margin_demoted"] and (
                    spent_group_count < 1 or
                    (a["promotions"] < 1 and not a["supersedes"])):
                bad("margin_demoted lacks spent-root provenance")
            if consumed and a["promotions"] < 1 \
                    and not a["supersedes"]:
                # Joint 2 adds a third provenance: inheritance
                # from a retired claim. A content-identical claim
                # inherits at observation or at the retirement; a
                # correction (corrects=) inherits the retired
                # claim's spent set outright. Replay recomputes
                # the inherited set exactly and compares, so this
                # static arm only refuses spent roots with no
                # provenance of any kind.
                inherited = any(
                    r != key and (
                        contents_of.get(r, set())
                        & contents_of.get(key, set())
                        or (consumed_pairs and consumed_pairs <= {
                            tuple(p) for p in
                            assocs[r]["consumed_roots"]
                            if isinstance(p, list) and len(p) == 2}))
                    for r in retired_keys)
                if not inherited:
                    bad("consumed roots without promotion or "
                        "supersession")
            sup_by, sup = a["superseded_by"], a["supersedes"]
            if not isinstance(sup, list) or sup != sorted(set(sup)):
                bad("supersedes must be sorted unique list")
            if (a["status"] == "superseded") != bool(sup_by):
                bad("superseded status/head mismatch")
            if sup_by:
                if sup_by == key or sup_by not in assocs:
                    bad("superseded_by unknown or self")
                if key not in assocs[sup_by]["supersedes"]:
                    bad("supersession inverse missing")
            for old in sup:
                if old not in assocs or assocs[old]["superseded_by"] != key:
                    bad("supersedes inverse missing")
        if sorted(seen_obs) != sorted(obs):
            bad("associations do not partition observations")
        for key in assocs:  # acyclic supersession chains
            seen, cur = set(), key
            while assocs[cur]["superseded_by"]:
                if cur in seen:
                    bad("supersession cycle")
                seen.add(cur); cur = assocs[cur]["superseded_by"]
        # Joint 2: declared rests -- known distinct claims, sorted
        # unique, acyclic, exactly as rest_on would have built them.
        rests_seen = []
        for entry in state["rests"]:
            dep, base = entry
            if dep not in assocs or base not in assocs \
                    or dep == base:
                bad("rests must name two distinct known claims")
            rests_seen.append((dep, base))
        if [list(p) for p in sorted(set(rests_seen))] \
                != state["rests"]:
            bad("rests must be sorted unique pairs")
        rests_map = {}
        for dep, base in rests_seen:
            rests_map.setdefault(dep, set()).add(base)
        for dep in rests_map:
            seen, stack = set(), list(rests_map[dep])
            while stack:
                cur = stack.pop()
                if cur == dep:
                    bad("rest cycle")
                if cur in seen:
                    continue
                seen.add(cur)
                stack += rests_map.get(cur, ())
        # Edges and events.
        if not isinstance(state["edges"], list):
            bad("edges must be list")
        edge_keys = []
        for edge in state["edges"]:
            if not isinstance(edge, list) or len(edge) != 3:
                bad("edge shape")
            a, b, w = edge
            if a not in assocs or b not in assocs or not a < b:
                bad("edge endpoints")
            if assocs[a]["status"] == "superseded" or \
                    assocs[b]["status"] == "superseded":
                bad("edge to a superseded tombstone")
            if assocs[a]["status"] == "retired" or \
                    assocs[b]["status"] == "retired":
                bad("edge to a retired claim: retire drops them")
            if type(w) is not float:
                bad("edge weight must be canonical float")
            # Negative edges are refused, not merely bounded: the
            # decay rule never creates one, so a snapshot carrying
            # one (however well rehashed) is forged or pre-fix.
            _bounded(w, 0.0, self.edge_cap, "edge weight")
            edge_keys.append((a, b))
        if edge_keys != sorted(set(edge_keys)):
            bad("edges must be sorted unique")
        if not isinstance(state["edge_sources"], list):
            bad("edge_sources must be list")
        source_keys = []
        for entry in state["edge_sources"]:
            if not isinstance(entry, list) or len(entry) != 3:
                bad("edge_sources shape")
            a, b, srcs = entry
            if (a, b) not in edge_keys or not isinstance(srcs, list) \
                    or not srcs or srcs != sorted(
                        [list(x) for x in srcs]) or len(
                        {tuple(x) for x in srcs}) != len(srcs) or any(
                        not isinstance(x, list) or len(x) != 3 or
                        not _key_pair_ok(x[:2]) or
                        type(x[2]) is not int or x[2] not in (-1, 1)
                        for x in srcs):
                bad("edge_sources entries")
            source_keys.append((a, b))
        if source_keys != sorted(set(source_keys)):
            bad("edge_sources must be sorted unique")
        if not isinstance(state["events"], list) or any(
                not isinstance(e, list) or not e or
                any(not isinstance(x, str) for x in e)
                for e in state["events"]):
            bad("events must be lists of strings")
        # History is checked, not just typed: known event shapes,
        # references that exist, one observe event per observation,
        # promotion counts that match promote events, demotions
        # bounded by the events that can demote. Erased or nonsense
        # history under a recomputed hash is refused.
        observe_events, promote_events = {}, {}
        demote_capacity = {key: 0 for key in assocs}
        supersede_events = {}
        retire_events = {}
        for idx, e in enumerate(state["events"]):
            kind = e[0]
            legacy = idx < mark
            if kind == "observe" and len(e) == (4 if legacy else 5):
                _, oid, claim, source = e[:4]
                if oid not in obs or obs[oid]["claim_key"] != claim \
                        or obs[oid]["source_id"] != source \
                        or oid in observe_events \
                        or (not legacy and e[4]
                            != obs[oid]["source_keys"][0]):
                    bad("observe event does not match observation")
                observe_events[oid] = e
            elif kind == "promote" and len(e) == (2 if legacy else 5) \
                    and e[1] in assocs \
                    and (legacy or (_key_pair_ok((e[3], e[2]))
                                    and ((e[2] == "dot"
                                          and _is_packet_hash(e[4]))
                                         or (e[2] != "dot"
                                             and e[4] == "")))):
                promote_events[e[1]] = promote_events.get(e[1], 0) + 1
            elif kind == "bridge_merge" and len(e) == 3 \
                    and e[1] in assocs and _label(e[2], "root") == e[2]:
                pass
            elif kind == "bridge_demote" and len(e) == 2 \
                    and e[1] in assocs:
                demote_capacity[e[1]] += 1
            elif kind == "contradict" and len(e) == 5 \
                    and e[1] in assocs and _label(e[2], "cid") == e[2] \
                    and _key_pair_ok((e[4], e[3])):
                demote_capacity[e[1]] += 1
            elif kind == "demote_margin" and len(e) == 3 \
                    and e[1] in assocs and e[2]:
                demote_capacity[e[1]] += 1
            elif kind == "restore_margin" and len(e) == 2 \
                    and e[1] in assocs:
                pass
            elif kind == "resolve" and len(e) == 6 and e[1] in assocs \
                    and _label(e[2], "cid") == e[2] \
                    and _key_pair_ok((e[4], e[3])) \
                    and e[5] in ("false_alarm", "sustained"):
                pass
            elif kind == "supersede" and len(e) == 6 \
                    and e[1] in assocs and e[2] in assocs \
                    and _key_pair_ok((e[4], e[3])) \
                    and e[5].strip() and len(e[5]) <= 10000:
                if assocs[e[1]]["superseded_by"] != e[2] \
                        and e[1] not in supersede_events:
                    # Chain: direct successor may itself be superseded;
                    # the event records the direct edge, which must be
                    # an ancestor relation, checked below.
                    pass
                supersede_events.setdefault(e[1], []).append(e[2])
                demote_capacity[e[2]] += 1
            elif kind == "retire" and len(e) == 6 \
                    and e[1] in assocs \
                    and _key_pair_ok((e[3], e[2])) \
                    and _reason_canonical(e[4]) \
                    and _dependents_field_ok(e[5], e[1], assocs):
                if e[1] in retire_events:
                    bad("two retire events for one claim")
                retire_events[e[1]] = e
            elif kind == "retire_request" and len(e) == 5 \
                    and e[1] in assocs \
                    and _key_pair_ok((e[3], e[2])) \
                    and _reason_canonical(e[4]):
                pass
            elif kind == "supersede_request" and len(e) == 6 \
                    and e[1] in assocs and e[2] in assocs \
                    and e[1] != e[2] \
                    and _key_pair_ok((e[4], e[3])) \
                    and _reason_canonical(e[5]):
                pass
            elif kind == "resolve_request" and len(e) == 6 \
                    and e[1] in assocs \
                    and _label(e[2], "cid") == e[2] \
                    and _key_pair_ok((e[4], e[3])) \
                    and _reason_canonical(e[5]):
                pass
            elif kind == "rest_on" and len(e) == 5 \
                    and e[1] in assocs and e[2] in assocs \
                    and e[1] != e[2] \
                    and _key_pair_ok((e[4], e[3])):
                pass
            elif kind == "contest" and len(e) == 5 \
                    and not legacy \
                    and e[1] in assocs and e[2] in assocs \
                    and e[1] != e[2] \
                    and _key_pair_ok((e[4], e[3])):
                # The contests pointer's event (contests
                # slice, Dec 28, 2026): its shape is
                # priced here -- two known distinct
                # claims and the actor's own key pair; a
                # borrowed or blank actor is a malformed
                # event, refused like any forgery of a
                # signed act. The pointer itself is
                # derived from the log by contests() and
                # moves no state, so there is nothing
                # further to reconcile.
                # FIX (Grok audit, Part 2 break 1): the
                # reserved name is its own pair, so the
                # pair check above passes ["dot", "dot"];
                # live contest() refuses that signing at
                # the door, and the walk refuses it here.
                if e[3] == "dot" or e[4] == "dot":
                    bad("contest event signed by the "
                        "reserved name")
            elif kind in ("consolidate", "consolidate_echo") \
                    and len(e) == 6 \
                    and e[1] in assocs and e[2] in assocs and e[1] != e[2] \
                    and _key_pair_ok((e[4], e[3])):
                try:
                    _bounded(float(e[5]), -1.0, 1.0, "strength")
                except ValueError:
                    bad("consolidate event strength")
            elif kind == "retrieve" and len(e) == 1:
                pass
            elif kind == "present" and len(e) == 4 \
                    and not legacy \
                    and e[1] in assocs \
                    and _key_pair_ok((e[3], e[2])):
                pass
            elif kind == "verdict" and len(e) == 6 \
                    and not legacy \
                    and e[1] in assocs \
                    and e[2] in ("promote", "refuse", "hold",
                                 "reopened") \
                    and _key_pair_ok((e[4], e[3])) \
                    and _is_packet_hash(e[5]):
                pass
            elif kind == "moot" and len(e) == 7 \
                    and not legacy \
                    and e[1] in assocs and e[2] in assocs \
                    and e[3] in ("for", "against") \
                    and _key_pair_ok((e[5], e[4])) \
                    and _is_packet_hash(e[6]):
                pass
            elif kind == "refuse" and len(e) == 6 \
                    and not legacy \
                    and e[1] in assocs \
                    and e[2] in ("merits", "inadmissibility") \
                    and _key_pair_ok((e[4], e[3])) \
                    and _is_packet_hash(e[5]):
                pass
            elif kind == "not_reopened" and len(e) == 5 \
                    and not legacy \
                    and e[1] in assocs \
                    and _key_pair_ok((e[3], e[2])) \
                    and _is_packet_hash(e[4]):
                pass
            elif kind == "withdraw" and len(e) == 5 \
                    and not legacy \
                    and e[1] in assocs \
                    and _key_pair_ok((e[3], e[2])) \
                    and _is_packet_hash(e[4]):
                pass
            elif kind == "discharge_receipt" \
                    and len(e) == 10 \
                    and not legacy \
                    and e[1] in assocs \
                    and _is_packet_hash(e[3]) \
                    and _is_packet_hash(e[4]) \
                    and e[5] == "inadmissibility":
                # The receipted discharge's event
                # (receipted-event slice, Dec 28, 2026):
                # its shape is priced here; its truth is
                # verified in replay, where the
                # discharge is judged.
                # FIX (Grok audit, Part 2 break 2): the
                # candidacy the event names and the
                # schemas of its four stamped structures
                # are shape, and are priced here too --
                # a receipt naming no candidacy that
                # fell under an inadmissibility
                # discharge, or carrying "{}" where the
                # sets, anchor and line references
                # ride, is malformed like any other
                # event the live door never writes.
                if not _discharge_receipt_candidacy_ok(
                        e, state["candidacies"]):
                    bad("discharge_receipt event names "
                        "no candidacy answering an "
                        "inadmissibility refusal")
                if not _discharge_receipt_payloads_ok(e):
                    bad("discharge_receipt event "
                        "malformed")
            elif kind == "decay_edges" \
                    and len(e) == (3 if legacy else 4) \
                    and ((legacy and _label(e[2], "source") == e[2])
                         or (not legacy
                             and _key_pair_ok((e[3], e[2])))):
                try:
                    _bounded(float(e[1]), 0.0, 1.0, "rate")
                except ValueError:
                    bad("decay event rate")
            else:
                bad(f"unknown or malformed event {kind!r}")
        if set(observe_events) != set(obs):
            bad("observe events do not cover observations")
        for key, a in assocs.items():
            if promote_events.get(key, 0) != a["promotions"]:
                bad("promotions do not match promote events")
            if a["demotions"] > demote_capacity[key]:
                bad("demotions exceed demoting events")
            if a["status"] == "superseded":
                direct = supersede_events.get(key, [])
                if len(direct) != 1 or direct[0] != a["superseded_by"]:
                    bad("supersede event missing or mismatched")
            if a["status"] == "retired":
                event = retire_events.get(key)
                if event is None \
                        or event[4] != a["retired_reason"]:
                    bad("retired status without its retire event, "
                        "or wearing a reason the event does not "
                        "carry (design section 7)")
            elif key in retire_events:
                bad("retire event for a claim that is not retired")
        self._replay_events(state, obs, assocs, bad)
        # FIX (Grok audit, Part 2 break 5): the recorded
        # inherited_from sets are checked against the
        # replay derivation before the load replaces
        # them. Round 3 made the derivation authoritative
        # -- it wins over the record at load -- and the
        # old code let it win silently: a snapshot
        # recording an inheritance the history never made
        # was accepted, the ghost set rewritten away, and
        # the restored state no longer matched the
        # snapshot under the snapshot's own hash. A
        # recorded set can neither invent an inheritance
        # nor erase one: it must EQUAL the derivation,
        # with absence reading as the empty set, as
        # snapshot() writes the key only while non-empty.
        for key, a in assocs.items():
            if a.get("inherited_from", []) != list(
                    self._replay_inherited_from.get(key, ())):
                bad(f"association {key!r}: inherited_from "
                    "does not match the replay derivation")

        def _load(target):
            # Build everything first, assign last: the apply step
            # itself can then never leave a half-loaded Nursery
            # behind if it ever faulted midway. Untested safety
            # layer: no known snapshot passes validation and then
            # faults inside this build (oversized ints in
            # observed_at/vector/edge weight all refuse at
            # validation), so no pin covers it -- defence in
            # depth, not a graded guarantee.
            observations = {
                oid: Observation(
                    obs_id=oid, claim_key=o["claim_key"],
                    content=o["content"], source_id=o["source_id"],
                    source_keys=tuple(o["source_keys"]),
                    parents=None if o["parents"] is None
                    else tuple(o["parents"]),
                    observed_at=float(o["observed_at"]),
                    vector=tuple(float(v) for v in o["vector"]),
                    cues=tuple(o["cues"]),
                    roots=frozenset(tuple(p) for p in o["roots"]),
                    independent=o["independent"],
                    corrects=o.get("corrects"))
                for oid, o in obs.items()}
            # FIX (round 3, claim 1, load face): the snapshot
            # stores observation_ids sorted (canonical form),
            # but the live geometry's representative rule --
            # the first recorded presentation speaks for its
            # root group -- reads ARRIVAL order, and a copy's
            # id can sort before its origin's. Loading the
            # sorted list verbatim let the loaded nursery's
            # _centroids pick a copy's vector for the group,
            # so a state live kept working read degenerate
            # after its own round trip. The arrival order is
            # recoverable exactly: every observation has
            # precisely one observe event (validated above),
            # so the load restores it from the log. The
            # canonical writers re-sort on snapshot, so the
            # stored form is untouched.
            arrival = {}
            for e in state["events"]:
                if e[0] == "observe":
                    arrival[e[1]] = len(arrival)
            associations = {
                key: Association(
                    claim_key=key, status=a["status"],
                    observation_ids=sorted(
                        a["observation_ids"],
                        key=lambda oid: arrival.get(
                            oid, len(arrival))),
                    contradictions={
                        cid: {"reason": v["reason"],
                              "source_id": v["source_id"],
                              "source_keys": tuple(v["source_keys"])}
                        for cid, v in a["contradictions"].items()},
                    promotions=a["promotions"],
                    demotions=a["demotions"],
                    superseded_by=a["superseded_by"],
                    supersedes=list(a["supersedes"]),
                    consumed_roots=frozenset(
                        tuple(p) for p in a["consumed_roots"]),
                    disputed_from=a["disputed_from"],
                    margin_demoted=a["margin_demoted"],
                    stage=a["stage"],
                    retired_reason=a.get("retired_reason", ""),
                    gate_flag=a.get("gate_flag", ""),
                    inherited_from=tuple(
                        a.get("inherited_from", ())))
                for key, a in assocs.items()}
            edges = {(a, b): float(w)
                     for a, b, w in state["edges"]}
            edge_sources = {
                (a, b): {tuple(x) for x in srcs}
                for a, b, srcs in state["edge_sources"]}
            events = [tuple(e) for e in state["events"]]
            retrievals = state["retrievals"]
            rests = {}
            for dep, base in state["rests"]:
                rests.setdefault(dep, set()).add(base)
            target.observations = observations
            target.associations = associations
            target.edges = edges
            target.edge_sources = edge_sources
            target.events = events
            target._candidacies = copy.deepcopy(
                state["candidacies"])
            target._presentations = dict(state["presentations"])
            target._verdicts = copy.deepcopy(state["verdicts"])
            target._mark = state["mark"]
            target._receipt_mark = state["receipt_mark"]
            target.retrievals = retrievals
            target.rests = rests

        # Invariant 7e margin arm, on live semantics: the loaded
        # state is built in a scratch Nursery with this instance's
        # (config-verified) parameters, and every working claim is
        # asked the live question -- _margin_veto, the function
        # observe/supersede consult when they demote a working
        # claim a close rival arrives against. Identical-to-rival
        # or self-cancelling geometry cannot roll back as working
        # while promotion_check itself would refuse it; and no
        # honest state live code keeps -- a claim demoted by a
        # post-promotion close rival is quarantine in the snapshot,
        # a claim working outside every rival's margin is working
        # in both -- can be refused by a divergent recomputation,
        # because there is no second computation left to diverge.
        scratch = Nursery(**self._config())
        _load(scratch)
        for key, a in assocs.items():
            if a["status"] == "working" \
                    and scratch._margin_veto(key) is not None:
                bad("working inside Hopfield margin of a rival "
                    "or degenerate (Invariant 7e, live veto)")
        _load(self)
        # Gate flags are replay-derived, never snapshot-
        # carried (F1, design section 9): replay judged
        # every dot crossing in the log against the gate
        # state attached HERE -- absent, and the crossing
        # stands flagged; present with a matching record,
        # and it settled; present without one, and the
        # rollback already refused above. The loaded
        # nursery's flags are the derivation's, so a
        # snapshot's recorded flag can neither launder a
        # crossing the record rejects nor hold a flag the
        # verification clears.
        for key, a in self.associations.items():
            a.gate_flag = self._replay_gate_flags.get(key, "")
        # Inherited-from sets are replay-derived on the same
        # discipline (round 3, claim 2): the derivation above
        # replaces whatever the snapshot recorded.
        for key, a in self.associations.items():
            a.inherited_from = tuple(
                self._replay_inherited_from.get(key, ()))
        # The transition log rides beside the hashed state (it is
        # audit, not state: replay cannot rebuild signatures the
        # events never carried). A snapshot that carries one
        # restores it, lightly validated; a pre-log snapshot clears
        # it -- the restored nursery's history predates the log.
        saved_log = snapshot.get("transition_log")
        if saved_log is None:
            self.transition_log = []
        else:
            if not isinstance(saved_log, list) or any(
                    not isinstance(e, dict)
                    or set(e) != {"seq", "kind", "claim_key", "actor",
                                  "reason", "version"}
                    or not isinstance(e["seq"], int)
                    or not isinstance(e["version"], int)
                    or not isinstance(e["kind"], str)
                    or not isinstance(e["claim_key"], str)
                    or not (e["actor"] is None
                            or isinstance(e["actor"], str))
                    or not isinstance(e["reason"], str)
                    for e in saved_log):
                bad("transition_log entries malformed")
            self.transition_log = [dict(e) for e in saved_log]
        return self.snapshot()["sha256"]


def migrate_legacy_snapshot(snapshot):
    """Repair a legacy snapshot into a rollback-able one, or refuse.

    Explicit opt-in, never called by rollback: rollback stays
    reject-all, so a snapshot written by pre-fix code -- negative
    edge weights from the old symmetric consolidate formula,
    a working status the provenance terms never earned, edges
    left pointing at superseded tombstones, duplicate edge
    entries from a supersede migration that appended instead of
    merging -- is refused there forever unless someone chooses
    to run it through here. There are seven repairs, each logged
    in the returned action list, so an empty list means the
    migration changed nothing at all:

    (i)   a negative edge weight is clamped to 0.0 (the current
          decay rule's floor for that history: replay of a
          negative-strength event on an absent edge yields 0.0);
    (ii)  a working status its own terms do not support --
          promotions not an int >= 1, lineage roots or consumed
          roots below the snapshot's min_roots, or unresolved
          contradictions carried in working -- is demoted to
          the status live semantics assign it: disputed (from
          working) when contradictions are carried, quarantine
          otherwise. No status is ever raised, here or anywhere
          else in this helper;
    (iii) an edge (and its edge_sources entry) touching a
          superseded tombstone is dropped;
    (iv)  duplicate entries for one edge are deduplicated,
          keeping the minimum weight;
    (v)   an edge list out of canonical order is re-sorted.
          Rollback refuses the unsorted list and accepts the
          sorted one, so this is a repair like the others.
    (vi)  every stored label is re-folded through the current
          _label. The house fold gained ħ->h, ŧ->t and the
          written-out iota subscript (fold unification), so a
          snapshot written before then can store labels that
          are no longer canonical fixed points; each changed
          label is logged as a refold_label action. Two distinct
          claim keys, observation ids or contradiction ids
          folding onto one label is refused, never merged, and
          free text (content, reasons) is never rewritten. A list
          the relabel puts out of order is put back in order; a
          list already out of order or duplicated is a defect the
          fold did not cause, and is refused. A
          label already canonical is left alone -- including an
          "α" the old fold produced from an iota-subscript
          spelling, which is not guessed back.
    (vii) packet source pairs (version 10 only; slice D fix
          round 2): a packet source entry written before fix
          round 2 carries only the full key, [full, quote];
          the v10 format carries the canonical (bare, full)
          pair on the entry -- the pair is part of the same
          v10 bump, not a new version, so a pre-fix v10
          snapshot is repaired here rather than refused.
          The pair is derived from the stored full key the
          way every derivation in this helper is: (full,
          full), exact for every key but one born of the
          iota subscript, whose bare key the old shape
          destroyed; such a key (it holds an iota) is logged
          as untraceable_source_pair and keeps only its full
          key, never a guessed bare key. Converting a packet
          changes its version hash: a refusal record's
          packet_version is recomputed exactly (a refused
          candidacy's packet never grows again), and so is
          any verdict's or note's that names the converted
          packet whole; any other packet_version in the
          candidacy's records names an earlier packet state
          whose converted hash cannot be recomputed from
          what the snapshot carries, and the migration
          refuses rather than change its meaning.
    (viii) packet source-flag lists (version 10 only;
          slice E): slice E gave every packet a
          "source_flags" list from birth, so a v10
          snapshot written before the slice carries
          packets without one. The repair gives the
          packet its empty list and recomputes the
          packet versions under (vii)'s discipline
          exactly.
    (ix)  the version-10 conversion (receipted-event
          slice, Dec 28, 2026): a version-10 snapshot's
          shapes ARE the version-11 shapes -- Joint 3
          state, the mark, rests and all -- so its
          conversion is the version bump and the
          receipt boundary: state["receipt_mark"] is
          stamped at the end of its event log, every
          carried event pre-slice, and its mark is kept
          as written. No receipt is minted for a
          carried discharge: minting one would stamp a
          moment nobody witnessed, and pre-slice
          discharges re-judge under the lifetime judge
          forever. A version-10 snapshot carrying a
          discharge_receipt event is refused -- that
          version never wrote one. Versions 6-9 gain
          the same boundary stamp at the end of their
          logs on their way through.
    (x)   the version-11 conversion (contests slice,
          Dec 28, 2026): a version-11 snapshot's shapes
          ARE the version-12 shapes -- Joint 3 state,
          the mark, the receipt boundary and all -- so
          its conversion is the version bump alone, and
          its mark and receipt boundary are kept as
          written. No contests pointer is minted for a
          carried history: the pointer is a peer's
          signed act, and minting one would record an
          act nobody performed. A snapshot of any
          version before 12 carrying a contest event is
          refused -- those versions never wrote one.

    A version-6, version-7 or version-8 snapshot is converted
    first, logged as migrate_version. Version 8 differs from the
    current version only in what it never wrote -- no rests, no
    retired claims -- so its conversion is the version bump and an
    empty rests list, and any v8 association claiming a retirement
    is refused as a shape that version never wrote. Labels whose
    bare key cannot be recovered are
    logged, never guessed: untraceable_label (holds an iota, which
    may have been a subscript) and ambiguous_label (version 6 only:
    holds α, η or ω and no iota, and may have lost a subscript to
    the fold before Dec 21 2026). A version-7 history in which a
    bridge left a claim working on too few spent roots, or arrived
    through supersession, does not replay under the current rule
    and is refused.

    Integrity failures are refused, not repaired: a snapshot
    whose hash does not match its own state, a version this
    helper has no repair path for, non-finite JSON, or any
    state the repairs cannot make exact -- the repaired
    snapshot is validated by actually rolling it back into a
    scratch Nursery built from the snapshot's own config, and
    any refusal there refuses the migration. Every refusal is
    a ValueError starting "migration refused: ": a malformed
    shape that trips some other exception on the way is refused
    in that form, with the original kept as its cause. The hash is
    recomputed over the repaired state; the input snapshot is
    never mutated. Returns (migrated_snapshot, actions); a
    snapshot needing no repair returns unchanged with an
    empty action list.
    """
    try:
        return _migrate_legacy_snapshot(snapshot)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "migration refused: malformed snapshot "
            f"({type(exc).__name__}: {exc})") from exc


def _migrate_legacy_snapshot(snapshot):
    """Body of migrate_legacy_snapshot, which guards and documents it."""
    def refuse(msg):
        raise ValueError(f"migration refused: {msg}")
    if not isinstance(snapshot, dict) or \
            not {"sha256", "state"} <= set(snapshot) or \
            not set(snapshot) <= {"sha256", "state", "transition_log"}:
        refuse("snapshot must have sha256 and state, and may carry "
               "a transition_log")
    if not isinstance(snapshot["sha256"], str) or \
            not isinstance(snapshot["state"], dict):
        refuse("sha256/state types")
    try:
        blob = json.dumps(snapshot["state"], sort_keys=True,
                          allow_nan=False).encode()
    except (TypeError, ValueError):
        refuse("state is not finite JSON")
    if hashlib.sha256(blob).hexdigest() != snapshot["sha256"]:
        refuse("snapshot hash mismatch: integrity failure, "
               "migration does not launder hashes")
    state = copy.deepcopy(snapshot["state"])
    if state.get("version") not in (6, 7, 8, 9, 10, 11,
                                    SNAPSHOT_VERSION):
        refuse(f"snapshot version {state.get('version')!r}: repairs "
               f"are state repairs at version {SNAPSHOT_VERSION}, "
               "with conversion paths from versions 6, 7, 8, "
               "9, 10 and 11 only")
    config = state.get("config")
    if not isinstance(config, dict):
        refuse("config missing")
    try:
        scratch = Nursery(**config)
    except (TypeError, ValueError) as exc:
        refuse(f"config does not construct a Nursery: {exc}")
    obs, assocs = state.get("observations"), state.get("associations")
    if not isinstance(obs, dict) or not isinstance(assocs, dict) or \
            not isinstance(state.get("edges"), list) or \
            not isinstance(state.get("edge_sources"), list):
        refuse("state sections malformed: nothing repairable "
               "can be identified")
    # Conversion from version 6 or 7. Version 7 lacks only the bare
    # keys of edge pushes; version 6 lacks every bare key: v6 stored only the full key, so each stored
    # label gains a key pair. The keys differ only on the iota
    # subscript, so a stored label with no iota keeps itself as both.
    # For a snapshot written under the current fold that is exact, but
    # version 6 also covers snapshots older than the fold, where "α"
    # may be all that is left of "ᾳ": such a label (α, η or ω, the
    # letters that carry the subscript, and no iota) is logged as
    # ambiguous_label. A stored label containing an
    # iota is UNTRACEABLE: its full key may have been born from a
    # mark-dropped spelling (ᾳ -> bare α) or a written-out one
    # (ΑΙ -> bare αι), and no rule can tell which without guessing.
    # It is flagged in the action list and keeps only its full key
    # (bare = full: no new grouping power), never a guessed bare
    # key. Events gain their actor bare keys the same derived way.
    pre_actions = []
    old_version = state.get("version")
    if old_version != SNAPSHOT_VERSION \
            and old_version not in (10, 11) \
            and "mark" in state:
        refuse("a legacy snapshot carries a mark: versions "
               "before 10 never wrote one, and migration does "
               "not launder it into the new stamp")
    if old_version != SNAPSHOT_VERSION \
            and old_version not in (10, 11) and (
            "candidacies" in state or "presentations" in state
            or "verdicts" in state
            or any(isinstance(a, dict) and "stage" in a
                   for a in assocs.values())):
        refuse("a legacy snapshot carries joint 3 state: "
               "versions before 10 never wrote candidacies, "
               "presentations, verdicts or a stage, and "
               "migration does not launder them into v10")
    if old_version not in (11, SNAPSHOT_VERSION) and isinstance(
            state.get("events"), list) and any(
            isinstance(e, list) and e
            and e[0] == "discharge_receipt"
            for e in state["events"]):
        refuse("a legacy snapshot carries a discharge "
               "receipt: versions before 11 never wrote "
               "one, and migration does not launder it "
               "into the v11 stamp")
    if old_version != SNAPSHOT_VERSION and isinstance(
            state.get("events"), list) and any(
            isinstance(e, list) and e
            and e[0] == "contest"
            for e in state["events"]):
        refuse("a legacy snapshot carries a contest "
               "event: versions before 12 never wrote "
               "one, and migration does not launder it "
               "into the v12 stamp")
    flagged, ambiguous = set(), set()
    # Version 9 skips the conversion block entirely: its shapes
    # ARE the legacy shapes v10 replay accepts before the mark,
    # so nothing is derived and no event changes shape. The tail
    # below stamps the version and the mark (and keeps its rests:
    # v9 wrote them, the older versions never did).
    # Version 10 skips it likewise (receipted-event slice,
    # Dec 28, 2026): its shapes ARE the current shapes -- Joint 3
    # state, the mark, rests and all -- so the tail only stamps
    # the version and the receipt boundary, and keeps its mark.
    # Version 11 skips it likewise (contests slice, Dec 28,
    # 2026): its shapes ARE the version-12 shapes, so the tail
    # only stamps the version, and keeps its mark and its
    # receipt boundary both as written.
    if old_version != SNAPSHOT_VERSION and old_version != 9 \
            and old_version != 10 and old_version != 11:

        def _derive(label):
            if isinstance(label, str):
                if "\u03b9" in label:
                    flagged.add(label)
                elif old_version == 6 and \
                        set(label) & {"\u03b1", "\u03b7", "\u03c9"}:
                    ambiguous.add(label)
            return [label, label]

        # An old version number on a newer shape is no honest snapshot:
        # converting around it would be a repair missing from the log.
        def _newer():
            refuse(f"version {old_version} snapshot carries a shape "
                   "that version never wrote")
        if state.get("rests"):
            # An old version never wrote a rest; an empty list is
            # the rest-free shape every version agrees on, a
            # non-empty one is a newer shape wearing an old number.
            _newer()
        if old_version == 8 and any(
                isinstance(a, dict) and (
                    "retired_reason" in a
                    or a.get("status") == "retired")
                for a in assocs.values()):
            # Version 8 never wrote a retirement: a v8 association
            # claiming one is a newer shape wearing an old number,
            # and migration never fills the missing reason in by
            # default -- a retired claim with an empty reason must
            # be unconstructible by this path too.
            _newer()
        old_len = {"consolidate": 5, "consolidate_echo": 5}
        if old_version == 6:
            old_len.update(contradict=4, resolve=5, supersede=5)
            if any(isinstance(v, dict) and "source_keys" in v
                   for v in list(obs.values()) + [
                       c for a in assocs.values() if isinstance(a, dict)
                       and isinstance(a.get("contradictions"), dict)
                       for c in a["contradictions"].values()]):
                _newer()
        if isinstance(state.get("events"), list) and any(
                isinstance(e, list) and e and isinstance(e[0], str)
                and len(e) != old_len.get(e[0], len(e))
                for e in state["events"]):
            _newer()
        for entry in state["edge_sources"]:
            if isinstance(entry, list) and len(entry) == 3 and \
                    isinstance(entry[2], list):
                if any(isinstance(x, list) and len(x) != 2
                       for x in entry[2]):
                    _newer()
                entry[2] = [
                    _derive(x[0]) + [x[1]]
                    if isinstance(x, list) and len(x) == 2 else x
                    for x in entry[2]]
        if isinstance(state.get("events"), list):
            state["events"] = [
                e[:4] + [_derive(e[3])[0]] + e[4:]
                if isinstance(e, list) and len(e) == 5
                and e[0] in ("consolidate", "consolidate_echo") else e
                for e in state["events"]]
    if old_version == 6:
        for o in obs.values():
            if isinstance(o, dict):
                if isinstance(o.get("source_id"), str):
                    o["source_keys"] = _derive(o["source_id"])
                if isinstance(o.get("roots"), list):
                    # Never sorted here: a list out of order is a
                    # defect the conversion did not cause.
                    o["roots"] = [_derive(r) for r in o["roots"]]
        for a in assocs.values():
            if isinstance(a, dict):
                if isinstance(a.get("consumed_roots"), list):
                    a["consumed_roots"] = [
                        _derive(r) for r in a["consumed_roots"]]
                cons = a.get("contradictions")
                if isinstance(cons, dict):
                    for v in cons.values():
                        if isinstance(v, dict) and \
                                isinstance(v.get("source_id"), str):
                            v["source_keys"] = _derive(v["source_id"])
        if isinstance(state.get("events"), list):
            converted = []
            for e in state["events"]:
                if isinstance(e, list) and e:
                    if e[0] == "contradict" and len(e) == 4:
                        e = e + [_derive(e[3])[0]]
                    elif e[0] == "resolve" and len(e) == 5:
                        e = e[:4] + [_derive(e[3])[0]] + e[4:]
                    elif e[0] == "supersede" and len(e) == 5:
                        e = e[:4] + [_derive(e[3])[0]] + e[4:]
                converted.append(e)
            state["events"] = converted
    if old_version != SNAPSHOT_VERSION:
        state["version"] = SNAPSHOT_VERSION
        if old_version not in (9, 10, 11):
            state["rests"] = []
        if not isinstance(state.get("events"), list):
            refuse("events must be a list")
        if old_version not in (10, 11):
            state["mark"] = len(state["events"])
        # The receipt boundary (receipted-event slice):
        # every event the legacy snapshot carries is
        # pre-slice, so the boundary stamps at the end
        # of its log; discharges in the carried history
        # re-judge under the lifetime judge forever,
        # and no receipt is minted for them -- minting
        # one would stamp a moment nobody witnessed.
        # A version-11 snapshot carries its own
        # boundary, kept as written (contests slice).
        if old_version != 11:
            state["receipt_mark"] = len(state["events"])
        state.setdefault("candidacies", {})
        state.setdefault("presentations", {})
        state.setdefault("verdicts", {})
        for _a in assocs.values():
            if isinstance(_a, dict):
                _a.setdefault("stage", 1)
        pre_actions = [
            ("migrate_version", old_version, SNAPSHOT_VERSION)] + [
            ("untraceable_label", label) for label in sorted(flagged)] + [
            ("ambiguous_label", label) for label in sorted(ambiguous)]
    # (vi): refold stored labels through the current _label. The
    # house fold gained ħ->h, ŧ->t and the written-out iota
    # subscript (fold unification, Dec 21 2026), so a snapshot
    # written before then can store labels that are no longer
    # canonical fixed points -- a literal ħ/ŧ, an iota spelling
    # folded the old way -- and rollback refuses it forever.
    # Refolding is a relabel, never a repair of meaning: every
    # changed label is logged as a refold_label action, two
    # distinct claim keys, observation ids or contradiction ids
    # folding onto one is refused (merging claims is a lineage
    # decision, not a migration), and free text is never touched
    # -- observation content, contradiction reasons and supersede
    # reasons keep their exact bytes. A stored label that is
    # already a fixed point is left alone and logs nothing: in
    # particular a stored "α" the old fold produced from an
    # iota-subscript spelling is not guessed back into "αι"; the
    # unified fold governs labels as they are written now.
    def _refold(value):
        try:
            return _label(value, "label")
        except ValueError:
            refuse(f"stored label {value!r} does not refold: "
                   "not a repairable shape")

    refolds = {}

    def _map(value):
        if not isinstance(value, str):
            return value
        new = _refold(value)
        if new != value:
            refolds[value] = new
        return new

    # Relabelling can move a canonical list out of order, or make two
    # of its roots, cues or sources equal. Only that is put right
    # here. A list that no relabel touched, or that was already out
    # of order or duplicated, is left as it is for rollback to refuse:
    # tidying it would be a repair missing from the action list.
    def _canonical(values):
        out = []
        for v in sorted(values):
            if not out or v != out[-1]:
                out.append(v)
        return out

    def _reorder(old, new, *, unique=False):
        if new == old or old != _canonical(old):
            return new
        return _canonical(new) if unique else sorted(new)

    def _map_labels(values, *, unique):
        return _reorder(values, [_map(v) for v in values],
                        unique=unique)

    def _map_pairs(values):
        # Key pairs (roots, consumed roots): each element refolds;
        # the pair list is re-canonicalised only if it was canonical
        # before, under the same rule as _reorder -- a list already
        # out of order or duplicated is left for rollback to refuse.
        if not all(isinstance(p, list) and len(p) == 2
                   and all(isinstance(k, str) for k in p)
                   for p in values):
            return values
        new = [[_map(p[0]), _map(p[1])] for p in values]
        canonical = [list(p) for p in sorted({tuple(p) for p in values})]
        if values == canonical:
            return [list(p) for p in sorted({tuple(p) for p in new})]
        return new

    def _map_key_pair(value):
        # A stored [bare, full] pair (source_keys): elements refold
        # in place; order is the pair's own, never sorted.
        if isinstance(value, list) and len(value) == 2 and \
                all(isinstance(k, str) for k in value):
            return [_map(value[0]), _map(value[1])]
        return value

    new_assocs = {}
    for key, a in assocs.items():
        new_key = _map(key)
        if new_key in new_assocs:
            refuse(f"refold merges claim key {key!r} into "
                   f"{new_key!r}: merging claims is not a repair")
        new_assocs[new_key] = a
    for a in new_assocs.values():
        if not isinstance(a, dict):
            continue
        if isinstance(a.get("superseded_by"), str) and \
                a["superseded_by"]:
            # "" is a stored none here, not a label: leave it.
            a["superseded_by"] = _map(a["superseded_by"])
        for field, unique in (("supersedes", False),
                              ("observation_ids", False)):
            if isinstance(a.get(field), list):
                a[field] = _map_labels(a[field], unique=unique)
        if isinstance(a.get("consumed_roots"), list):
            a["consumed_roots"] = _map_pairs(a["consumed_roots"])
        cons = a.get("contradictions")
        if isinstance(cons, dict):
            new_cons = {}
            for cid, v in cons.items():
                new_cid = _map(cid)
                if new_cid in new_cons:
                    refuse(f"refold merges contradiction id {cid!r} "
                           f"into {new_cid!r} on one claim: not a "
                           "repair")
                if isinstance(v, dict) and \
                        isinstance(v.get("source_id"), str):
                    v = dict(v)
                    v["source_id"] = _map(v["source_id"])
                    if "source_keys" in v:
                        v["source_keys"] = _map_key_pair(
                            v["source_keys"])
                new_cons[new_cid] = v
            a["contradictions"] = new_cons
    state["associations"] = new_assocs
    assocs = new_assocs
    new_obs = {}
    for oid, o in obs.items():
        new_oid = _map(oid)
        if new_oid in new_obs:
            refuse(f"refold merges observation id {oid!r} into "
                   f"{new_oid!r}: merging observations is not a "
                   "repair")
        new_obs[new_oid] = o
    for o in new_obs.values():
        if not isinstance(o, dict):
            continue
        for field in ("claim_key", "source_id"):
            if isinstance(o.get(field), str):
                o[field] = _map(o[field])
        if isinstance(o.get("corrects"), str):
            # FIX (round 2, claim 2): a corrects= citation names
            # a claim, so migration's label mapping applies to
            # it exactly as to claim_key.
            o["corrects"] = _map(o["corrects"])
        if "source_keys" in o:
            o["source_keys"] = _map_key_pair(o["source_keys"])
        if isinstance(o.get("cues"), list):
            o["cues"] = _map_labels(o["cues"], unique=True)
        if isinstance(o.get("roots"), list):
            o["roots"] = _map_pairs(o["roots"])
        if isinstance(o.get("parents"), list):
            o["parents"] = _map_labels(o["parents"], unique=False)
    state["observations"] = new_obs
    obs = new_obs
    rebuilt_edges = []
    for edge in state["edges"]:
        if isinstance(edge, list) and len(edge) == 3 and \
                isinstance(edge[0], str) and isinstance(edge[1], str):
            rebuilt_edges.append(
                _map_labels(edge[:2], unique=False) + [edge[2]])
        else:
            rebuilt_edges.append(edge)
    state["edges"] = rebuilt_edges
    rebuilt_sources = []
    for entry in state["edge_sources"]:
        if isinstance(entry, list) and len(entry) == 3 and \
                isinstance(entry[0], str) and \
                isinstance(entry[1], str) and \
                isinstance(entry[2], list) and all(
                    isinstance(x, list) and len(x) == 3
                    and isinstance(x[0], str)
                    and isinstance(x[1], str) for x in entry[2]):
            pairs = [[_map(x[0]), _map(x[1]), x[2]] for x in entry[2]]
            rebuilt_sources.append(
                _map_labels(entry[:2], unique=False)
                + [_reorder(entry[2], pairs, unique=True)])
        else:
            rebuilt_sources.append(entry)
    state["edge_sources"] = _reorder(
        state["edge_sources"], rebuilt_sources)
    # Events carry labels at known positions per kind (the same
    # positions rollback checks); value fields -- supersede
    # reasons, consolidate strengths, decay rates, resolve
    # dispositions -- are not labels and are never rewritten.
    _EVENT_LABEL_FIELDS = {
        "observe": (1, 2, 3, 4), "promote": (1, 2, 3),
        "present": (1, 2, 3), "verdict": (1, 3, 4),
        "moot": (1, 2, 4, 5), "refuse": (1, 3, 4),
        "not_reopened": (1, 2, 3),
        # Slice E's withdraw kind: claim and the actor's
        # two keys are labels; the reason digest (index
        # 4) is not, like the digests above.
        "withdraw": (1, 2, 3),
        "bridge_merge": (1, 2), "bridge_demote": (1,),
        "demote_margin": (1, 2), "restore_margin": (1,),
        "contradict": (1, 2, 3, 4), "resolve": (1, 2, 3, 4),
        "supersede": (1, 2, 3, 4), "consolidate": (1, 2, 3, 4),
        "consolidate_echo": (1, 2, 3, 4), "decay_edges": (2, 3),
        "retrieve": (),
        # Joint 2 kinds. The retire reason (index 4) and the
        # dependents element (index 5) are not labels and are
        # never rewritten, like supersede reasons before them.
        "retire": (1, 2, 3), "retire_request": (1, 2, 3),
        "resolve_request": (1, 2, 3, 4), "rest_on": (1, 2, 3, 4),
        # The supersede fence's request kind: old, new and the
        # actor's two keys are labels; the reason (index 5) is
        # not, like the reasons above.
        "supersede_request": (1, 2, 3, 4),
        # The receipted-event slice's kind (Dec 28, 2026):
        # the claim at index 1 is a label; the candidacy
        # number, the stamped hashes, the ground and the
        # JSON-carried sets, anchor and line references
        # are values, never rewritten, like the digests
        # above.
        "discharge_receipt": (1,),
        # The contests slice's kind (Dec 28, 2026): both
        # claims and the actor's two keys are labels.
        "contest": (1, 2, 3, 4),
    }
    if isinstance(state.get("events"), list):
        new_events = []
        for e in state["events"]:
            if isinstance(e, list) and e and \
                    isinstance(e[0], str) and \
                    e[0] in _EVENT_LABEL_FIELDS:
                e = list(e)
                for idx in _EVENT_LABEL_FIELDS[e[0]]:
                    if idx < len(e):
                        e[idx] = _map(e[idx])
            new_events.append(e)
        state["events"] = new_events
    min_roots = config.get("min_roots")
    actions = pre_actions + [("refold_label", old, new)
                             for old, new in sorted(refolds.items())]
    # (iii) + (i) + (iv): one pass over the edge list.
    tombstones = {key for key, a in assocs.items()
                  if isinstance(a, dict)
                  and a.get("status") == "superseded"}
    kept, dropped_tombstone_keys = {}, set()
    kept_order = []
    for edge in state["edges"]:
        if not isinstance(edge, list) or len(edge) != 3:
            refuse("edge entry malformed: not a repairable shape")
        a, b, w = edge
        if not isinstance(a, str) or not isinstance(b, str):
            # Malformed endpoints refuse here, in the helper's own
            # ValueError shape: left to the rebuild below, a None
            # endpoint beside a normal edge escaped as a raw
            # TypeError from sorted() (Claude blind grade, claim 3
            # caveat, reproduced). Rollback names the same shape
            # "edge endpoints".
            refuse(f"edge endpoints: {a!r} and {b!r} are not claim "
                   "labels -- malformed, not a repairable shape")
        if a in tombstones or b in tombstones:
            actions.append(("drop_tombstone_edge", a, b, w))
            dropped_tombstone_keys.add((a, b))
            continue
        if type(w) in (int, float) and w < 0:
            actions.append(("clamp_negative_edge", a, b, w, 0.0))
            w = 0.0
        if (a, b) in kept:
            merged = min(kept[(a, b)], w)
            actions.append(("dedup_edge", a, b, merged,
                            max(kept[(a, b)], w)))
            kept[(a, b)] = merged
        else:
            kept[(a, b)] = w
            kept_order.append((a, b))
    state["edges"] = [[a, b, w] for (a, b), w in sorted(kept.items())]
    if kept_order != sorted(kept):
        # Repair (v). Logged like every other change (Claude blind
        # grade, claim 2 break, reproduced).
        actions.append(("resort_edges",
                        tuple(sorted(kept))))
    sources = []
    for entry in state["edge_sources"]:
        if isinstance(entry, list) and len(entry) == 3 and \
                (entry[0], entry[1]) in dropped_tombstone_keys:
            actions.append(("drop_tombstone_edge_sources",
                            entry[0], entry[1]))
            continue
        sources.append(entry)
    state["edge_sources"] = sources
    # (ii): demote a working status its own terms do not support.
    for key, a in assocs.items():
        if not isinstance(a, dict) or a.get("status") != "working":
            continue
        ids = a.get("observation_ids") or []
        roots = set()
        for oid in ids:
            o = obs.get(oid)
            if isinstance(o, dict) and isinstance(o.get("roots"), list):
                roots |= {tuple(p) for p in o["roots"]
                          if isinstance(p, list) and len(p) == 2}
        promotions, consumed = a.get("promotions"), \
            a.get("consumed_roots")
        consumed_pairs = {tuple(p) for p in consumed
                          if isinstance(p, list) and len(p) == 2} \
            if isinstance(consumed, list) else set()
        root_count, spent_count = _term_counts(roots, consumed_pairs)
        unearned = type(promotions) is not int or promotions < 1 \
            or not isinstance(consumed, list) \
            or spent_count < min_roots \
            or root_count < min_roots
        if a.get("contradictions"):
            a["status"] = "disputed"
            if not a.get("disputed_from"):
                a["disputed_from"] = "working"
            actions.append(("demote_unearned_working", key,
                            "working", "disputed"))
        elif unearned:
            a["status"] = "quarantine"
            actions.append(("demote_unearned_working", key,
                            "working", "quarantine"))
    # (vii): packet source pairs, version 10 and
    # current inputs (see the docstring). Runs after
    # the label refold, so the stored full keys it
    # derives pairs from are canonical.
    if old_version in (10, SNAPSHOT_VERSION):
        for claim, lst in (state.get("candidacies")
                           or {}).items():
            if not isinstance(lst, list):
                continue
            for c in lst:
                if not isinstance(c, dict):
                    continue
                pkt = c.get("packet")
                if not isinstance(pkt, dict) \
                        or not isinstance(
                            pkt.get("sources"), list):
                    continue
                srcs = pkt["sources"]
                if not any(isinstance(s, list)
                           and len(s) == 2
                           and isinstance(s[0], str)
                           for s in srcs):
                    continue
                old_pv = _packet_version(pkt)
                converted = 0
                new_srcs = []
                for s in srcs:
                    if isinstance(s, list) \
                            and len(s) == 2 \
                            and isinstance(s[0], str) \
                            and isinstance(s[1], str):
                        new_srcs.append([[s[0], s[0]],
                                         s[1]])
                        converted += 1
                        if "ι" in s[0]:
                            actions.append((
                                "untraceable_source_pair",
                                claim, s[0]))
                    else:
                        new_srcs.append(s)
                if not converted:
                    continue
                pkt["sources"] = new_srcs
                new_pv = _packet_version(pkt)
                actions.append(("packet_source_pairs",
                                claim, converted))

                def _repv(have, what):
                    if have == old_pv:
                        return new_pv
                    refuse(
                        f"packet_source_pairs: {what} "
                        f"of {claim!r} names an earlier "
                        f"packet state the conversion "
                        f"cannot recompute")
                for r in state.get("verdicts", {}).get(
                        claim, []):
                    if isinstance(r, dict) \
                            and r.get("candidacy") \
                            == c.get("number") \
                            and isinstance(
                                r.get("packet_version"),
                                str):
                        r["packet_version"] = _repv(
                            r["packet_version"],
                            "a verdict's packet version")
                rec = c.get("refusal")
                if isinstance(rec, dict) \
                        and isinstance(
                            rec.get("packet_version"), str):
                    rec["packet_version"] = _repv(
                        rec["packet_version"],
                        "the refusal's packet version")
                for note in c.get("notes") or []:
                    if isinstance(note, dict) \
                            and isinstance(note.get(
                                "packet_version"), str):
                        note["packet_version"] = _repv(
                            note["packet_version"],
                            "a note's packet version")
    # (viii): packet source-flag lists, version 10
    # and current inputs.
    # Slice E gave every packet a "source_flags" list
    # from birth; a v10
    # snapshot written before the slice carries
    # packets without one. The repair gives the
    # packet its (empty) flag list and recomputes the
    # packet versions that named the packet without it,
    # under (vii)'s discipline exactly: a version naming
    # the converted packet whole is recomputed, and any
    # other names an earlier packet state the conversion
    # cannot recompute -- migration refuses rather than
    # change its meaning.
    if old_version in (10, SNAPSHOT_VERSION):
        for claim, lst in (state.get("candidacies")
                           or {}).items():
            if not isinstance(lst, list):
                continue
            for c in lst:
                if not isinstance(c, dict):
                    continue
                pkt = c.get("packet")
                if not isinstance(pkt, dict) \
                        or "source_flags" in pkt \
                        or not isinstance(
                            pkt.get("sources"), list):
                    continue
                old_pv = _packet_version(pkt)
                pkt["source_flags"] = []
                new_pv = _packet_version(pkt)
                actions.append(("packet_source_flags",
                                claim, c.get("number")))

                def _repv8(have, what):
                    if have == old_pv:
                        return new_pv
                    refuse(
                        f"packet_source_flags: {what} "
                        f"of {claim!r} names an earlier "
                        f"packet state the conversion "
                        f"cannot recompute")
                for r in state.get("verdicts", {}).get(
                        claim, []):
                    if isinstance(r, dict) \
                            and r.get("candidacy") \
                            == c.get("number") \
                            and isinstance(
                                r.get("packet_version"),
                                str):
                        r["packet_version"] = _repv8(
                            r["packet_version"],
                            "a verdict's packet version")
                rec = c.get("refusal")
                if isinstance(rec, dict) \
                        and isinstance(
                            rec.get("packet_version"), str):
                    rec["packet_version"] = _repv8(
                        rec["packet_version"],
                        "the refusal's packet version")
                for note in c.get("notes") or []:
                    if isinstance(note, dict) \
                            and isinstance(note.get(
                                "packet_version"), str):
                        note["packet_version"] = _repv8(
                            note["packet_version"],
                            "a note's packet version")
    blob = json.dumps(state, sort_keys=True,
                      allow_nan=False).encode()
    migrated = {"sha256": hashlib.sha256(blob).hexdigest(),
                "state": state}
    if "transition_log" in snapshot:
        # The log is audit, not state: migration repairs state and
        # carries the audit through untouched.
        migrated["transition_log"] = copy.deepcopy(
            snapshot["transition_log"])
    try:
        scratch.rollback(copy.deepcopy(migrated))
    except ValueError as exc:
        refuse(f"repairs do not validate: {exc}")
    return migrated, actions


def _self_test():
    nursery = Nursery()
    nursery.observe("o1", "sky-blue", "sky is blue", "bird-a",
                    parents=(), observed_at=0.0, vector=(1.0, 0.0), cues=("sky",))
    nursery.observe("o2", "sky-blue", "sky is blue (copy)", "bird-b",
                    parents=("o1",), observed_at=1.0,
                    vector=(1.0, 0.0), cues=("sky",))
    nursery.observe("o3", "grass-green", "grass is green", "bird-c",
                    parents=(), observed_at=1.0, vector=(0.0, 1.0), cues=("grass",))
    # Promotion requires standing (supersede fence, fix round
    # 4): the setup promotes name sky-blue's birth root, bird-a.
    check = nursery.promote("sky-blue", actor="bird-a")
    assert not check["eligible"], "one root must not graduate"
    nursery.observe("o4", "sky-blue", "sky is blue", "bird-d",
                    parents=(), observed_at=2.0, vector=(0.99, 0.01), cues=("sky",))
    check = nursery.promote("sky-blue", actor="bird-a")
    assert check["eligible"] and nursery.status("sky-blue") == "working"
    snap = nursery.snapshot()
    nursery.contradict("sky-blue", "c1", "dusk report", source_id="bird-c")
    assert nursery.status("sky-blue") == "disputed"
    assert nursery.rollback(snap) == snap["sha256"]
    assert nursery.status("sky-blue") == "working"
    print("nursery self-test ALL PASS")


if __name__ == "__main__":
    _self_test()
