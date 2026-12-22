#!/usr/bin/env python3
"""Provenance gate: Castle joints on a live packet road.

Dec 21, 2026 joint. The house packet checker (House Wire / board
packets, installed Dec 20, 2026) moves into the public Castle as a
named joint, with the Dec 21 one-ladder ruling applied to it:

- ONE verdict ladder everywhere. This gate never mints "proven".
  - Two anchored corroborating roots earn working-but-certified;
  registry absent (or <2 anchored) caps at developing.
  the same ceiling grade_ledger, Dot, and no_hard_drive apply to
  caller-requested proven. A packet claiming proven therefore
  BLOCKS, however many roots it carries: support is not territory.
- The guard (grade_ledger.support_assessment) grades every source
  quote against its split claim; only corroborating kinds witness.
  Guard is lexical triage, not truth: a packet whose quotes are all
  guard-flagged earns only the developing floor and demands a
  keeper eyeball; it is never auto-refused and never auto-proved.
- Witnesses enter the Nursery quarantined. Copies sharing a lineage
  root OR the same normalised quote are one witness, however the
  root is relabelled (echo never corroborates, as in Dot); a source
  declared independent=False is not an independent root. Promotion
  needs >=2 effective independent roots and no unresolved
  contradiction.
- Counting is a best pairing, never first-come (keeper's ruling,
  Dec 22, 2026, on Claude's finding that listing order decided
  the count): the counted witnesses are a matching over root
  groups x quote groups chosen by three keys in order --
  maximum SIZE; then the most ANCHORED GROUPS (candidate pairs
  grouped with the registry pairs: a merged group holding a
  registry pair anchors once, however many counted roots it
  holds -- per group, never per root, so a registered
  respelling is not double credit); then the fixed source rule
  (original root spelling, then quote, then parents, then the
  independent flag -- every field the count or the receipt
  reads). Every listing order of the same packet earns the
  same count, the same anchored count, the same drawer, and
  the same witness set. A first-come pass over any ordering builds
  some maximal matching and can never beat the maximum; listing
  a maximum matching's edges first makes it count all of them,
  so the pairing certifies nothing the best honest ordering did
  not already yield -- it only stops an unlucky listing from
  spending a root and a quote on one witness and starving
  another (a ᾳ listed first once spent both the lake root group
  and the lake quote, and a distinct b starved at one root).
- One claim carries at most 100 sources (keeper's ruling,
  Dec 22, 2026): past the limit the claim is refused at
  check_packet's head, before any validation or counting, on
  the raw list, repeats included -- never a silent trim, which
  would resurrect listing order, and never an unbounded stall
  (Claude's hunted worst shape: ~19.9 s at 400 crossed sources,
  ~4 min expected at 1,000). The refusal surfaces in this
  gate's own contract: a BLOCKED receipt whose shape errors
  name the limit, the count, and the warning that splitting
  does not recombine -- each part is graded on its own.
  check_claim, the inner API, raises ValueError with the same
  message for direct callers. An honest claim over the limit
  is split or trimmed by its author. A refused claim's id
  stays taken: the packet pre-scan records it in the same
  registry the duplicate check reads, and the check_claim
  backstop records it against the Nursery it was refused on,
  so a later claim reusing the id is refused as a duplicate
  instead of counting as usual.
- Every name the gate passes on -- claim ids, roots,
  contradiction ids, contradiction sources -- is checked at
  the door with the Nursery's own folding and limits (its
  _label_keys, imported, not mirrored by hand): a name that
  folds to nothing, or past the Nursery's 128-char label
  limit as typed or after folding, blocks in shape with the
  name and the reason, never a raw Nursery ValueError out of
  check_packet. EVERY name in the packet is checked, counted
  or not, resolved or not: refusing only the names that
  reach the Nursery would make refusal depend on the pairing
  outcome. (Deliberate cost: a packet main once graded
  because a malformed name sat in an unused position -- a
  resolved contradiction whose id folds onto an open one's --
  now blocks.) Claim ids are held to a shorter folded limit,
  122, so the observation labels built from them
  ("<id>-obs99" at the 100-source cap) stay within 128.
  Claim and contradiction ids are normalised ONCE, under the
  house fold, before any comparison: the duplicate check and
  the Nursery lookup read the same folded id, so two
  spellings of one name ("a" / " a" / "A") are one claim --
  on main the gate compared ids as typed while the Nursery
  folded them, and a spacing variant either crashed the
  packet (duplicate observation) or silently borrowed the
  earlier claim's roots through the shared association.
  The fold is for comparing and for the Nursery only: the
  receipt shows the AUTHOR'S spelling (a claim filed as
  "Claim-A" is receipted as "Claim-A", a contradiction as
  "K1"), so a well-formed packet's receipt is byte-identical
  to main's -- round 1's normalisation had receipted the
  folded forms (Claude's re-grade of the limit branch).
- A packet-wide text pass runs at check_packet's head,
  before the source-limit pre-scan and before any hashing:
  it walks EVERY string in the packet -- values and field
  names, schema fields and extra fields alike, since keys
  and unread fields enter the packet hash too -- and
  refuses in shape, naming the field and its location, any
  string holding a lone surrogate (half of a broken
  character, U+D800-U+DFFF; a JSON text can carry one as
  "\\ud800") and any contradiction reason past the length
  the Nursery itself enforces in contradict() (10000
  chars). On main each of those crashed the gate raw --
  UnicodeEncodeError out of the hash, ValueError out of
  contradict -- in an id, a root, a quote, the packet
  title, a parent name, a key, or an extra field. Refusal
  messages show the escaped form ('\\ud800'), never the raw
  character, so the refusal itself is safe to print and to
  encode strictly. The packet hash is computed with
  surrogatepass, so a refused packet still carries a
  packet_sha256 while every well-formed packet's hash is
  byte-identical to main's; the walk is linear in packet
  size, like the hashing it precedes, so a refusal costs
  one pass, never a rescan per field.
- The walk is ITERATIVE and the depth limit is the gate's
  own stated number (round 3, on Claude's re-grade of the
  round-2 head): a packet may nest at most 100 levels --
  the packet dict is level 1, stepping into a dict value
  or a list item adds one level, field names ride at
  their dict's level -- and a value deeper than that
  refuses the packet whole, BLOCKED, "nested too deeply".
  Round 2's recursive walk refused at the INTERPRETER's
  recursion limit instead, and the encoder's limit differs
  from the walk's: on Python 3.11 a packet nested 992-995
  deep passed the walk, failed the hash, and came back
  CLEAR TO POST carrying the fallback marker hash, a
  receipt tied to no packet. Two guards close that whole
  class: the fixed depth limit, identical on every
  Python; and the hashing guard -- if hashing a packet
  or its receipt fails for ANY reason, the receipt is
  BLOCKED and may carry the marker; a CLEARED receipt
  never carries it. (Stated cost: main on 3.12/3.13
  accepts nesting to roughly 8,900 levels; this gate
  refuses past 100. No sensible packet comes close.) A
  packet that contains itself (a circular reference,
  buildable only in Python) refuses the same way.
  Rendering escapes ONLY the characters that cannot be
  encoded strictly -- a lone surrogate is shown as
  '\\ud800' -- while accented letters and emoji print
  raw, so a well-formed receipt renders byte-identically
  to main's; round 2 copied the packet title into the
  receipt raw, and a broken character in it crashed the
  command line at print time. Validation error lines
  name the claim in the AUTHOR'S spelling, as the
  receipt does (round 2 fixed the receipt; the error
  lines still showed the folded id) -- unless the id is
  past the Nursery's 128 chars, when the error lines say
  <unnamed> as on main (round 5: the author's spelling
  repeated into every error line turned a 0.1 MB packet
  with a 100,000-char id into ~300 MB of error text; the
  refusal lines still quote the full id once).
- A refused claim's duplicate notice does not depend on
  listing order: when a refused claim's folded id matches
  another claim's in the same packet, the receipt names
  the pair as duplicates whichever claim is listed first
  and whether both were refused -- round 1 recorded the
  refused id but said nothing when the graded twin was
  listed first, or when both twins were over the limit.
  A TEXT-FAULTED twin follows the same rule as an
  over-limit one (round 3): listed after its good twin it
  leaves the good claim graded; listed before, the good
  twin is refused as a duplicate and the id stays taken.
  Round 2's notice named one pair per group, so with
  three matching claims one spelling went unnamed, and
  two text-faulted twins got no notice at all; the group
  pass now adds one notice per folded-id group listing
  EVERY spelling in the group. That is not a promise of
  exactly one notice per group in the packet: validation's
  own duplicate error may stand beside the group notice
  (a refused pair beside a later good claim draws both).
  What is promised is that every spelling is named.
- The earned drawer is a floor measured from the evidence, never
  the ceiling by default (Qwen withdrawal, Dec 21, 2026): working-
  but-certified only when >=2 effective roots AND Nursery status is
  working; one effective root, quarantine, or every quote guard-
  flagged earns developing (keeper eyeball), so a single witness
  claiming working-but-certified blocks. An open contradiction earns
  disputed and blocks. No sources earns refused and blocks. Claiming
  above the earned drawer blocks.
- The receipt carries packet_sha256, the SHA-256 of the canonical
  packet JSON, inside the receipt hash: relabelling a root or quote
  moves both hashes.
- Lineage must be declared: a source with parents absent or null
  is held undeclared and mints no root; only explicit parents=[]
  declares an origin, named parents declare a copy (fresh root
  only with independent=True). The parents audit runs on EVERY
  source, guard-flagged included (live-house joint, Dec 21, 2026):
  a quote the guard flags still names its held lineage in the
  receipt (parents_audit / parents_held / parents_all_explicit),
  so a live packet cannot hide undeclared lineage behind triage.
- Packet shape is validated strictly: duplicate claim ids, empty
  claims/quotes/roots, unknown drawers, non-bool independent flags,
  and malformed contradictions block with named reasons instead of
  crashing or silently passing.

Boundaries, named plainly: lineage roots and independence are
declared by the packet author, not proven by this gate; a liar can
declare two roots for one source. The guard is lexical with closed
lists. Support/ranking are refused as truth. The gate gates; the
keeper decides. Withdrawal: any packet earning proven, a single
effective witness (or relabelled same quote) earning/clearing at
working-but-certified, echo earning two roots, an open contradiction
clearing, or malformed shape passing withdraws this joint.

Usage:
  provenance_gate.py PACKET.json [--receipt OUT.md]
  provenance_gate.py --correction-scan REPORT.md --terms a,b
Exit 0 = packet may post / correction present; 1 = BLOCKED.
"""
import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path
from weakref import WeakKeyDictionary

sys.path.insert(0, str(Path(__file__).resolve().parent))
from functools import lru_cache  # noqa: E402
from grade_ledger import support_assessment, CORROBORATING  # noqa: E402
from fold_bounds import (  # noqa: E402
    CharBoundedCache, FoldBudget, FoldedSizeError, MAX_CLAIM_FOLDED,
    MAX_CLAIMS_PER_PACKET, MAX_PACKET_FOLDED, MAX_PACKET_RAW,
    MAX_SOURCES_PER_PACKET,
    check_claim_text as _check_claim_text_folded,
    check_quote as _check_quote_folded,
    expanding_character as _expanding_character,
    folded_length as _folded_length)
from nursery import Nursery  # noqa: E402
from nursery import _label_keys as _nursery_label_keys  # noqa: E402

# One ladder: proven is claimable in a packet only to be refused
# by the ceiling below; nothing this gate earns reaches it.
# Ranks are strict: developing (one witness / quarantine / guard-
# flagged) sits BELOW working-but-certified, so claiming the ceiling
# on floor evidence blocks. reported/proven sit above the ceiling:
# this gate never earns them.
DRAWER_RANK = {"refused": 0, "disputed": 1, "rumour": 1,
               "developing": 2, "working-but-certified": 3,
               "reported": 4, "proven": 5}
EARNED_CEILING = "working-but-certified"
EARNED_FLOOR = "developing"

# Source limit per claim (keeper's ruling, Dec 22, 2026, on
# Claude's slow-shape hunt): the best-pairing canonical walk's
# worst crossed shape grows steeply -- 400 crossed sources
# measured ~19.9 s, ~4 min expected at 1,000. Past this limit
# the gate refuses with a named reason instead of stalling,
# and instead of silently trimming the extras, which would
# resurrect listing order. The limit is on the RAW source
# list, before any folding or dedup: the stall risk lives in
# the raw list, repeats included. An honest claim over the
# limit is split or trimmed by its author. The refusal
# surfaces two ways, one message: check_packet refuses in
# shape (a BLOCKED receipt carrying the message, this
# module's contract for claim-level refusals), and
# check_claim raises ValueError for direct callers.
MAX_SOURCES_PER_CLAIM = 100


def _source_limit_message(cid, count):
    return (f"{cid}: {count} sources exceeds the gate limit "
            f"of {MAX_SOURCES_PER_CLAIM} sources per claim: "
            "split or trim the claim; splitting the claim "
            "does not recombine its sources -- each part is "
            "graded on its own")


# Name limits are the Nursery's, not the gate's own invention:
# every name handed to the Nursery is labelled there under the
# house fold with a 128-char cap, measured AFTER folding (its
# _label_keys refuses a name that is over 128 chars as typed,
# folds to nothing, or folds past 128). The gate used to
# measure raw length with its own fold and pass the name on,
# so names the Nursery refuses -- a 124-char claim id once the
# "-obs0" suffix lands, a root that GROWS when folded (the
# U+FDF A ligature unfolds ~18x), an over-long or
# accent-only contradiction id -- reached the Nursery and
# escaped check_packet as raw ValueErrors. Validation below
# runs the Nursery's own _label_keys (imported, not mirrored:
# the gate's _identity_keys agrees with it on every name the
# Nursery accepts, pinned in the tests), so a bad name blocks
# in shape, naming the name and the reason.
NURSERY_LABEL_LIMIT = 128

# A claim id gets a shorter folded budget: check_claim labels
# each witness observation f"{cid}-obs{i}", and with at most
# MAX_SOURCES_PER_CLAIM sources the largest index is 99, so
# the longest suffix is "-obs99" (6 chars). A claim id may
# fold to at most 122 chars, so even the 100th witness's
# observation label stays within the Nursery's 128.
MAX_CLAIM_ID_FOLDED_LEN = NURSERY_LABEL_LIMIT - len("-obs99")


def _name_fault(value):
    """Why the Nursery would refuse this name, or None. Runs the
    Nursery's own _label_keys; the reason is spelled out from
    the gate's fold (the same fold wherever the Nursery accepts
    a name, so the numbers agree)."""
    try:
        _nursery_label_keys(value, "name")
    except ValueError:
        if not _identity(value):
            return "nothing is left of it after folding"
        if len(value) > NURSERY_LABEL_LIMIT:
            return (f"{len(value)} chars as typed, over the "
                    f"Nursery's {NURSERY_LABEL_LIMIT}-char "
                    "label limit")
        bare, full = _identity_keys(value)
        if max(len(bare), len(full)) > NURSERY_LABEL_LIMIT:
            return (f"it folds to {max(len(bare), len(full))} "
                    f"chars, over the Nursery's "
                    f"{NURSERY_LABEL_LIMIT}-char label limit")
        return "the Nursery refuses it as a label"
    return None


# Claim ids refused at the check_claim source-limit backstop,
# per Nursery, so the refusal is not forgotten: a later
# check_claim on the same Nursery reusing the id is refused
# as a duplicate. (The packet road keeps its own registry --
# check_packet's seen_ids, fed by its pre-scan.) Weak keys:
# the registry dies with the Nursery it guards.
_REFUSED_AT_LIMIT = WeakKeyDictionary()


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


_FOLD = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
         "ł": "l", "þ": "th", "ð": "d", "ı": "i",
         "ħ": "h", "ŧ": "t"}
def _fold(value):
    return "".join(_FOLD.get(ch, ch) for ch in value.casefold())

def _identity_keys(value):
    """The two canonical keys of a root, (bare, full): the house
    fold -- NFKD, format chars removed, whitespace collapsed, case
    folded, and _FOLD applied -- bare drops the Greek iota
    subscript (U+0345), full rewrites it to a whole iota before
    the mark strip. 'Root-A', 'root-a<ZWSP>', 'smorrebrod' and
    'smørrebrød' are one root under both keys, not two (Qwen
    residual: gate folded quotes but not root labels); 'ᾳ' is
    (α, αι), sharing a key with each of 'α' and 'ΑΙ'. Dual-key
    counting (v7 joint): roots are compared as key pairs and
    grouped by either key -- a folded Nursery label is never
    compared against a typed registry label, which counted a
    ᾳ-filed source as unanchored under a registered α."""
    decomposed = unicodedata.normalize("NFKD", value)

    def clean(text):
        return "".join(ch for ch in text
                       if unicodedata.category(ch) not in ("Cf", "Mn"))
    # No letter under the iota mark: a bare mark is no identity.
    if not clean(decomposed).strip():
        return "", ""
    bare = " ".join(_fold(clean(decomposed)).split())
    if not bare:
        return "", ""
    cleaned = clean(decomposed.replace("\u0345", "\u03b9"))
    return bare, " ".join(_fold(cleaned).split())


def _identity(value):
    """Root identity for NAMING: the full key of _identity_keys
    ('Ħal'/'Hal', 'Ŧest'/'Test' and 'ᾳ'/'ΑΙ' are one name; fold
    unification, Dec 21 2026). Counting never uses this alone."""
    return _identity_keys(value)[1]


def _pair_groups(pairs):
    """Group (bare, full) key pairs by EITHER key, transitively
    closed; a group's name is the max full key among its pairs.
    Returns (name_of, groups) as in Nursery._group_pairs."""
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


def _flow_optimum(edges, unit_of, bonus_units):
    """The best matching over (root group, quote group) edges:
    (size, covered, pairs). Size is the maximum matching size;
    covered is, among maximum matchings, the most bonus anchor
    units covered, where a unit is covered when at least one
    matched root group belongs to it (unit_of maps a root group
    to its unit; bonus_units are the units still earning credit).

    Min-cost max-flow: source -> unit (cap 1, cost -1, bonus
    units only), unit -> root, source -> root, each root split
    through a cap-1 edge, root -> quote, quote -> sink. Max flow
    fixes the size first; min cost then maximises coverage,
    because the -1 on a unit edge is payable at most once per
    unit however many of its root groups are matched -- anchor
    credit is per merged GROUP, never per root (a registered
    respelling joins its group for anchoring as one unit, the
    v8 ruling; per-root credit double-counts the group).
    Successive shortest paths (Bellman-Ford; the graph is small
    and starts cycle-free, and shortest-path augmentation keeps
    it so). Exact and polynomial: no search, no cap."""
    roots = sorted({r for r, _q in edges})
    quotes = sorted({q for _r, q in edges})
    units = sorted({unit_of[r] for r in roots
                    if unit_of.get(r) in bonus_units})
    SRC, SNK = 0, 1
    unit_node = {u: 2 + i for i, u in enumerate(units)}
    root_in, root_out, quote_node = {}, {}, {}
    nxt = 2 + len(units)
    for r in roots:
        root_in[r], root_out[r] = nxt, nxt + 1
        nxt += 2
    for q in quotes:
        quote_node[q] = nxt
        nxt += 1
    graph = [[] for _ in range(nxt)]

    def add(u, v, cap, cost):
        graph[u].append([v, cap, cost, len(graph[v])])
        graph[v].append([u, 0, -cost, len(graph[u]) - 1])

    for u in units:
        add(SRC, unit_node[u], 1, -1)
    for r in roots:
        add(root_in[r], root_out[r], 1, 0)
        add(SRC, root_in[r], 1, 0)
        if unit_of.get(r) in bonus_units:
            add(unit_node[unit_of[r]], root_in[r], 1, 0)
    for r, q in set(edges):
        add(root_out[r], quote_node[q], 1, 0)
    for q in quotes:
        add(quote_node[q], SNK, 1, 0)

    size = cost = 0
    while True:
        dist = [None] * nxt
        prev = [None] * nxt
        dist[SRC] = 0
        for _ in range(nxt):
            moved = False
            for u in range(nxt):
                if dist[u] is None:
                    continue
                for ei, e in enumerate(graph[u]):
                    if e[1] > 0 and (dist[e[0]] is None
                                     or dist[u] + e[2] < dist[e[0]]):
                        dist[e[0]] = dist[u] + e[2]
                        prev[e[0]] = (u, ei)
                        moved = True
            if not moved:
                break
        if dist[SNK] is None:
            break
        v = SNK
        while v != SRC:
            u, ei = prev[v]
            e = graph[u][ei]
            e[1] -= 1
            graph[v][e[3]][1] += 1
            cost += e[2]
            v = u
        size += 1
    node_quote = {n: q for q, n in quote_node.items()}
    pairs = set()
    for r in roots:
        for e in graph[root_out[r]]:
            if e[1] == 0 and e[0] in node_quote:
                pairs.add((r, node_quote[e[0]]))
    return size, -cost, pairs


def _best_pairing(candidates, root_of, root_groups, quote_of,
                  anchored_pairs):
    """Indices of the counted witnesses: the canonical best
    pairing over the candidates. Each candidate is an edge
    between its root group and its quote group; counted
    witnesses are a matching chosen by three keys, in order:

    1. SIZE: a maximum matching -- the largest count the
       packet's evidence supports under ANY listing order (see
       the module docstring: a first-come pass over an ordering
       builds some maximal matching and can never beat the
       maximum, and listing a maximum matching's edges first
       makes it count all of them).
    2. ANCHORED GROUPS: among maximum matchings, the most
       anchored groups -- merged groups (candidate pairs grouped
       WITH the registry pairs, exactly as the anchoring count
       below groups them) that hold a registry pair and at
       least one counted root. Registry-verified witnesses are
       evidence quality, not inflation: the size cap in key 1
       already forbids certifying anything no honest ordering
       yielded. Per-GROUP, never per-root: two counted roots in
       one merged group anchor it once.
    3. CANONICAL: among those, the lexicographically smallest
       set by the fixed source rule -- the source's ORIGINAL
       root spelling, then its quote, then its parents, then
       its independent flag: every field that affects the count
       or anything the receipt records (parents is recorded in
       the guard rows and the parents audit; independent is
       read only by the candidate filter, and among candidates
       its normalised value is always true, so a tie surviving
       the whole key is between sources the receipt cannot
       tell apart). Folded group names never lead the key:
       two spellings of one group (alpha, alpha-with-iota-subscript)
       share a group, and a group-led key would tie them and
       fall back to position -- the disease this joint removes.

       The quote rides in the key as its integer RAW-
       LEXICOGRAPHIC RANK among the candidates' distinct raw
       quotes, computed in one sort (the quotes' total raw
       length is bounded by the packet's raw aggregate bound).
       The rank is order-isomorphic to the raw string, so the
       counted set is main's exactly, while the string itself
       never rides in a sort key or a witness scan -- raw
       strings there cost O(E log E * raw) + O(E^2 * raw)
       (Vesper Lumen's pairing seam, ROUND2). Fix round 1: the
       folded key that rode in the quote's place in 813cccd
       changed which source counts whenever folded order and
       raw order disagreed -- with a fold-alike tie (Claude's
       reproducing case: 105 of 105 pairs flipped) and without
       one (a case-twin pair of quotes in different groups
       swaps the counted witnesses between two roots) -- so
       the rank carries the raw ORDER, not the raw string, and
       not the folded key.

    The walk keeps a witness: an optimal matching extending the
    kept edges and avoiding the refused ones. An edge whose
    (root, quote) pair the witness already matches is kept on
    the spot (a same-pair source is interchangeable in it);
    any other undecided edge is tested once against the flow
    optimum of what remains. Exact throughout, and a function
    of the packet's content alone."""
    rank_of = {q: i for i, q in enumerate(sorted(
        {src["quote"] for src, _row in candidates}))}
    edges, cand_pairs = [], []
    for src, _row in candidates:
        pair = _identity_keys(src["root"])
        cand_pairs.append(pair)
        edges.append((root_of[pair],
                      quote_of[_quote_keys(src["quote"])],
                      (src["root"], rank_of[src["quote"]],
                       tuple(src.get("parents") or ()),
                       src.get("independent", True))))
    unit_of = {}
    if anchored_pairs:
        registry = {tuple(p) for p in anchored_pairs}
        merged_of, merged = _pair_groups(set(cand_pairs) | registry)
        for name, pairs in root_groups.items():
            unit = merged_of[next(iter(pairs))]
            if merged[unit] & registry:
                unit_of[name] = unit
    pair_list = [(r, q) for r, q, _k in edges]
    size_max, anchored_max, witness_pairs = _flow_optimum(
        pair_list, unit_of, set(unit_of.values()))

    def witness_with(pairs, excluded):
        """pair -> source index: the smallest canonical key not
        excluded, per matched pair."""
        out = {}
        for r, q in pairs:
            out[(r, q)] = min(
                (j for j in range(len(edges))
                 if j not in excluded
                 and edges[j][0] == r and edges[j][1] == q),
                key=lambda j: edges[j][2])
        return out

    witness = witness_with(witness_pairs, set())
    kept, banned = [], set()
    used_roots, used_quotes, covered_kept = {}, {}, set()
    for i in sorted(range(len(edges)), key=lambda i: edges[i][2]):
        root_id, quote_id, _key = edges[i]
        if root_id in used_roots or quote_id in used_quotes:
            banned.add(i)  # an endpoint is spent by a kept edge
            continue
        if (root_id, quote_id) in witness:
            # The witness matches this pair through an
            # unexamined source (a kept one would have spent
            # both endpoints above); keep this source in its
            # place -- same pair, interchangeable in the count.
            kept.append(i)
            used_roots[root_id] = i
            used_quotes[quote_id] = i
            if root_id in unit_of:
                covered_kept.add(unit_of[root_id])
            witness[(root_id, quote_id)] = i
            continue
        covered_forced = covered_kept | (
            {unit_of[root_id]} if root_id in unit_of else set())
        spent_r = set(used_roots) | {root_id}
        spent_q = set(used_quotes) | {quote_id}
        rest = [j for j in range(len(edges))
                if j != i and j not in banned and j not in kept
                and edges[j][0] not in spent_r
                and edges[j][1] not in spent_q]
        rsize, rcovered, rpairs = _flow_optimum(
            [(edges[j][0], edges[j][1]) for j in rest],
            unit_of, set(unit_of.values()) - covered_forced)
        if len(kept) + 1 + rsize == size_max \
                and len(covered_forced) + rcovered == anchored_max:
            kept.append(i)
            used_roots[root_id] = i
            used_quotes[quote_id] = i
            covered_kept = covered_forced
            witness = {(edges[j][0], edges[j][1]): j for j in kept}
            witness.update(witness_with(rpairs, banned | set(kept)))
        else:
            banned.add(i)  # no optimal matching through here keeps it
    return set(kept)


# Foldquote joint: a candidate quote was folded 3-4 times per
# grade (validation, grouping, pairing) with no cache (ROUND2).
# _quote_keys is pure; memoised on the exact input string.
# Fix round 1 (Claude's grade, break 5; Vesper's addendum): the
# memo is a CharBoundedCache -- bounded by total cached
# characters, and a value past the folded bound's own scale is
# never stored -- a refused monster quote's folded keys run to
# ~180,000 chars, and 1,024 of those retained is gigabytes of
# refused text held for the process's life (200 refused quotes
# measured 139 MB). Legal keys cache as before; an oversize
# result is recomputed on the rare repeat instead of retained.
_quote_keys_cache = CharBoundedCache()


def _quote_keys(value):
    """The two keys of a quote, (bare, full), as _identity_keys has
    for a root: "σοφίᾳ" and "σοφία" under two roots are one witness
    saying one thing (keeper's ruling, Dec 22 2026).

    Quote identity as Dot normalises echo quotes, Unicode-wide:
    NFKC, format characters removed, case folded, every non-
    alphanumeric run collapsed to one space. The same quote wearing
    new punctuation, case, or a new root label is one witness."""
    hit = _quote_keys_cache.get(value)
    if hit is not None:
        return hit
    keys = _quote_keys_fold(value)
    _quote_keys_cache.put(value, keys)
    return keys


def _quote_keys_fold(value):
    # Accent-folded (Qwen residual): NFKD, combining marks dropped,
    # so soupcon/soupçon variants are one witness, not two roots.
    decomposed = unicodedata.normalize("NFKD", value)

    def norm(text):
        cleaned = _fold("".join(
            ch for ch in text
            if unicodedata.category(ch) not in ("Cf", "Mn")))
        return " ".join("".join(
            ch if ch.isalnum() else " " for ch in cleaned).split())
    # Nothing but iota marks and punctuation is an empty quote.
    bare = norm(decomposed)
    if not bare:
        return "", ""
    return bare, norm(decomposed.replace("\u0345", "\u03b9"))


def _norm_quote(value):
    """The full key: the one spelling used to name a quote."""
    return _quote_keys(value)[1]


def packet_sha256(packet):
    """SHA-256 of the canonical packet JSON (sorted keys, compact):
    binds the receipt to the exact packet graded, relabels included.
    The encode is surrogatepass (Claude's round-2 detail): the
    JSON settings are unchanged, so every well-formed packet's
    hash is byte-identical to main's, while a packet carrying
    a lone surrogate -- refused by the text pass, but still
    owed a receipt with its hash -- encodes instead of
    crashing the hash it is refused by."""
    canon = json.dumps(packet, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"), default=str)
    return hashlib.sha256(canon.encode(errors="surrogatepass")).hexdigest()


# The packet-wide text pass (round 2, on Claude's re-grade):
# one walk over every string in the packet, at the door,
# before the limit pre-scan and before any hashing. A lone
# surrogate in ANY string the packet carries -- a claim id,
# a root, a quote, the packet title, a parent name, a field
# NAME, an extra field the gate never reads -- crashed the
# gate on main: hashing is what touches them all, and the
# strict encode inside it raised UnicodeEncodeError. Field
# names and unknown fields are walked too: both enter the
# packet hash exactly as the known values do. Non-text keys
# and non-text values are not text and are not checked (the
# walk never crashes on them; what hashing then does with
# them is covered by the hashing guard in check_packet).
# The pass is linear in packet size -- one visit per string,
# no per-field rescans -- the same order as the hashing it
# precedes, so even a 101-source refusal pays one walk.
NURSERY_REASON_LIMIT = 10000  # Nursery.contradict's own cap:
# nursery.py, contradict(): "reason must be a non-empty
# string <= 10000 chars". The gate checks the reason here,
# at the door, instead of letting contradict()'s ValueError
# escape check_packet raw, as it did on main.

# The gate's stated depth limit (round 3): a packet may
# nest at most this many levels. A LEVEL is counted over
# every value: the packet dict is level 1, a value reached
# by stepping into a dict value or a list/tuple item sits
# one level deeper than the container holding it, and
# field names ride at their dict's level (they add no
# level of their own). A value deeper than the limit
# refuses the packet whole. Round 2's walk was recursive
# and refused at the interpreter's recursion limit, which
# is not one number: the walk and the JSON encoder stopped
# at different depths, and on Python 3.11 a packet nested
# 992-995 deep passed the walk, failed the hash, and was
# CLEARED carrying the fallback marker hash (Claude's
# re-grade). The walk below is iterative, so this limit
# is the same on 3.11, 3.12 and 3.13 by construction.
# Stated cost: main on 3.12/3.13 accepts nesting to
# roughly 8,900 levels; this gate refuses past 100. No
# sensible packet comes close -- a normal claim's deepest
# value (a parent label) sits at level 7.
MAX_PACKET_DEPTH = 100

# How much of one location step a fault message shows
# (round 4): a step longer than this -- a very long field
# name -- is truncated to this many chars plus an
# ellipsis when the location is built for reporting, so
# reporting a fault under a long name costs no more than
# the fault itself, however many faults share the name.
_LOCATION_STEP_MAX = 64

# The marker a receipt carries when a hash cannot be
# computed at all (round 2's fallback string, kept so the
# value is unchanged). Round 3's rule: the marker may
# appear ONLY on a BLOCKED receipt -- a packet or receipt
# that fails hashing is refused, never cleared under a
# hash tied to no packet.
UNHASHABLE_MARKER = hashlib.sha256(
    b"provenance-gate: packet too deeply nested to hash"
).hexdigest()


def _escape_broken(text):
    """Escape ONLY the characters that cannot be encoded
    strictly -- lone surrogates, shown as \\uXXXX -- and
    leave every other character raw: accented letters and
    emoji print as themselves, so a well-formed receipt
    renders byte-identically to main's. Used by render():
    text the receipt copies raw (the packet title above
    all) must not crash the command line at print time,
    as a broken character in the title did in round 2."""
    if not any("\ud800" <= ch <= "\udfff" for ch in text):
        return text
    return "".join(
        f"\\u{ord(ch):04x}" if "\ud800" <= ch <= "\udfff"
        else ch for ch in text)


def _lone_surrogate(text):
    """The first lone surrogate in text, or None. A Python str
    holds code points, so any U+D800-U+DFFF char in one is by
    construction unpaired -- half of a broken character."""
    for ch in text:
        if "\ud800" <= ch <= "\udfff":
            return ch
    return None


def _text_pass(packet):
    """Walk the packet's text; return (errors, faulted, fatal).

    errors are shape-error strings, each naming the field and
    its location (packet.claims[0].sources[1].quote style)
    and showing the broken character ESCAPED (ascii form), so
    every message encodes strictly and prints safely. faulted
    is the set of claim indices carrying a text fault: those
    claims are not graded. fatal is True when the packet
    itself is refused whole -- nested deeper than
    MAX_PACKET_DEPTH, or containing itself: nothing in it
    is graded.

    The walk is iterative (an explicit stack, no recursion),
    so the depth limit is the gate's own number on every
    Python. Levels: the packet dict is level 1; stepping
    into a dict value or a list/tuple item adds one level;
    field names ride at their dict's level. Containers on
    the current path are tracked by identity, so a circular
    reference is refused instead of walking forever (a
    shared, non-circular substructure is walked once per
    place it appears, exactly as hashing reads it).

    Locations are PARENT LINKS, not strings (round 4): a
    location is (parent location, one step) and the path
    text is built only when a fault is reported. Round 3's
    walk built the full path string for every item before
    visiting any of them, so one long field name was copied
    once per item under it -- a 100,000-char name over a
    list of 100,000 items needed gigabytes where main
    grades the packet in megabytes (Claude's re-grade).
    Building a location for reporting also truncates each
    step past _LOCATION_STEP_MAX chars with an ellipsis,
    so many faults under one long name cannot rebuild the
    blow-up at report time."""
    errors = []
    faulted = set()

    def segment(key):
        return key if key.isidentifier() else repr(key)

    def locate(loc):
        # Build a location's path text, for reporting only.
        # Each step past _LOCATION_STEP_MAX is truncated
        # with an ellipsis (see the docstring).
        parts = []
        while loc is not None:
            loc, step = loc
            if len(step) > _LOCATION_STEP_MAX:
                step = step[:_LOCATION_STEP_MAX] + "…"
            parts.append(step)
        parts.reverse()
        return "".join(parts)

    def too_deep(loc):
        return ([f"packet nested too deeply: a value at "
                 f"{locate(loc)} sits past the gate's "
                 f"stated limit of {MAX_PACKET_DEPTH} "
                 "levels (the packet dict is level 1) -- "
                 "refused at the door, before hashing"],
                set(), True)

    def circular(loc):
        return ([f"packet contains itself: a circular "
                 f"reference at {locate(loc)} -- refused "
                 "at the door, before hashing"], set(), True)

    try:
        # Stack entries: (node, loc, claim_index, level,
        # exit_id), where loc is a parent-linked location:
        # (parent loc, step), the root's step being the word
        # "packet" itself. exit_id is set on a sentinel
        # entry that removes a container id from the
        # ancestor set when its subtree is done. Children
        # are pushed in reverse so they are visited in
        # packet order.
        root_loc = (None, "packet")
        if isinstance(packet, dict):
            roots = []
            for key, value in packet.items():
                if isinstance(key, str):
                    bad = _lone_surrogate(key)
                    if bad is not None:
                        errors.append(
                            "text fault at packet: a field "
                            f"name holds the lone surrogate "
                            f"{ascii(bad)}, half of a broken "
                            "character -- refused at the "
                            "door, before hashing")
                if key == "claims" and isinstance(value, list):
                    for i, item in enumerate(value):
                        # The claims list is level 2; each
                        # claim, a list item, is level 3.
                        roots.append(
                            (item, (root_loc, f".claims[{i}]"),
                             i, 3))
                else:
                    roots.append(
                        (value,
                         (root_loc,
                          "." + (segment(key)
                                 if isinstance(key, str)
                                 else "field")),
                         None, 2))
            stack = [(node, loc, ci, level, None)
                     for node, loc, ci, level
                     in reversed(roots)]
            active = {id(packet)}
        else:
            stack = [(packet, root_loc, None, 1, None)]
            active = set()
        while stack:
            node, loc, claim_index, level, exit_id = \
                stack.pop()
            if exit_id is not None:
                active.discard(exit_id)
                continue
            if level > MAX_PACKET_DEPTH:
                return too_deep(loc)
            if isinstance(node, str):
                bad = _lone_surrogate(node)
                if bad is not None:
                    errors.append(
                        f"text fault at {locate(loc)}: the "
                        f"string holds the lone surrogate "
                        f"{ascii(bad)}, half of a broken "
                        "character -- refused at the door, "
                        "before hashing")
                    if claim_index is not None:
                        faulted.add(claim_index)
                continue
            if isinstance(node, dict):
                if id(node) in active:
                    return circular(loc)
                active.add(id(node))
                stack.append(
                    (None, loc, claim_index, level, id(node)))
                for key, value in reversed(
                        list(node.items())):
                    if isinstance(key, str):
                        bad = _lone_surrogate(key)
                        if bad is not None:
                            errors.append(
                                f"text fault at {locate(loc)}"
                                ": a field name holds the "
                                f"lone surrogate {ascii(bad)}"
                                ", half of a broken character"
                                " -- refused at the door, "
                                "before hashing")
                            if claim_index is not None:
                                faulted.add(claim_index)
                        stack.append(
                            (value,
                             (loc, "." + segment(key)),
                             claim_index, level + 1, None))
                    else:
                        stack.append(
                            (value, (loc, ""), claim_index,
                             level + 1, None))
                continue
            if isinstance(node, (list, tuple)):
                if id(node) in active:
                    return circular(loc)
                active.add(id(node))
                stack.append(
                    (None, loc, claim_index, level, id(node)))
                for i in range(len(node) - 1, -1, -1):
                    stack.append(
                        (node[i], (loc, f"[{i}]"),
                         claim_index, level + 1, None))
                continue
            # Any other value (number, bool, None, a set in
            # a Python-built packet) carries no text the
            # walk checks: nothing to do, and the walk does
            # not crash on it. (What hashing does with it is
            # the hashing guard's business, in check_packet.)
        # The one length limit the walk owes: a contradiction
        # reason past the Nursery's own cap crashes in
        # contradict() on main. Navigated directly, not by
        # path pattern, so the check is exact.
        claims = packet.get("claims") \
            if isinstance(packet, dict) else None
        if isinstance(claims, list):
            for i, claim in enumerate(claims):
                if not isinstance(claim, dict):
                    continue
                cons = claim.get("contradictions")
                if not isinstance(cons, list):
                    continue
                for j, con in enumerate(cons):
                    if not isinstance(con, dict):
                        continue
                    reason = con.get("reason")
                    if isinstance(reason, str) \
                            and len(reason) > NURSERY_REASON_LIMIT:
                        errors.append(
                            f"text fault at packet.claims[{i}]"
                            f".contradictions[{j}].reason: "
                            f"a contradiction reason of "
                            f"{len(reason)} chars exceeds the "
                            f"{NURSERY_REASON_LIMIT}-char "
                            "limit the Nursery itself enforces "
                            "in contradict() -- refused at the "
                            "door instead of crashing there")
                        faulted.add(i)
    except RecursionError:
        # The walk itself is iterative now; this catch is
        # the seatbelt for anything else in the pass that
        # still recurses (the reason navigation does not).
        return (["packet nested too deeply: the text pass "
                 "cannot walk it -- refused at the door, "
                 "before hashing"], set(), True)
    return errors, faulted, False


def _container_depth(value):
    """The deepest level of a standalone value, counted as
    _text_pass counts (the value itself is level 1, each
    step into a dict value or list/tuple item adds one);
    infinite on a circular reference. Iterative. Used for
    the receipt's title: a title too deep to show is
    replaced before render() can trip over it."""
    best = 0
    active = set()
    stack = [(value, 1, None)]
    while stack:
        node, level, exit_id = stack.pop()
        if exit_id is not None:
            active.discard(exit_id)
            continue
        best = max(best, level)
        if isinstance(node, (dict, list, tuple)):
            if id(node) in active:
                return float("inf")
            active.add(id(node))
            stack.append((None, level, id(node)))
            children = node.values() \
                if isinstance(node, dict) else node
            for child in children:
                stack.append((child, level + 1, None))
    return best


def _validate_claim(claim, seen_ids, refused_ids=None,
                    claim_index=None, faulted_ids=None):
    """Return (errors, normalized claim or None).

    seen_ids is the packet's claim-id registry, {folded id:
    first raw spelling}; a plain set of folded ids is accepted
    and converted (registrations then stay local). refused_ids,
    when given, is check_packet's pre-scan registry of claims
    refused at the source limit, {folded id: (packet index,
    raw spelling)}: an id refused earlier in the packet stays
    taken, exactly as if the refused claim had been validated.
    faulted_ids is the same registry for claims refused at
    the door for a text fault: a text-faulted twin follows
    the over-limit rule -- a good claim listed BEFORE it
    grades (the registry is only consulted for claims listed
    after it), and one listed after it is refused as a
    duplicate, the id taken.

    The claim id is normalised ONCE, here, under the house
    fold (the Nursery's full key): the normalised claim
    carries the folded id, so the duplicate check above and
    every Nursery lookup downstream read the same string.
    On main the check compared ids as typed while the Nursery
    folded them -- a spacing or case variant of an earlier id
    passed here and then either crashed in the Nursery
    (duplicate observation) or borrowed the earlier claim's
    roots through the shared association. Error lines name
    the claim in the AUTHOR'S spelling (label below), as
    the receipt does: the folded id is for comparing and
    for the Nursery, never for showing the author. The one
    exception is length (round 5): an id past the Nursery's
    128 chars labels its error lines <unnamed>, as on main
    -- the author's spelling is per-item text, and an
    over-long id repeated into every line multiplies the
    packet; the refusal lines still quote it in full,
    once."""
    if isinstance(seen_ids, set):
        seen_ids = {key: key for key in seen_ids}
    errors = []
    if not isinstance(claim, dict):
        return ["claim is not an object"], None
    raw_cid = claim.get("id")
    cid = "<unnamed>"
    # The author's spelling labels the error lines only
    # when it is short enough to repeat: past the Nursery's
    # 128 the lines say <unnamed>, as on main (round 5 --
    # round 3's author's-spelling label repeated a
    # 100,000-char id into every error line about its
    # claim, ~300 MB of error text from a 0.1 MB packet;
    # the refusal lines above still quote the full id
    # once).
    label = raw_cid if _is_text(raw_cid) \
        and len(raw_cid) <= NURSERY_LABEL_LIMIT \
        else "<unnamed>"
    folded_cid = None
    if not _is_text(raw_cid):
        errors.append("claim id missing or empty")
    else:
        fault = _name_fault(raw_cid)
        if fault is not None:
            errors.append(
                f"claim id {raw_cid!r} refused: {fault}")
        else:
            folded_cid = _identity(raw_cid)
            if len(folded_cid) > MAX_CLAIM_ID_FOLDED_LEN:
                errors.append(
                    f"claim id {raw_cid!r} folds to "
                    f"{len(folded_cid)} chars: a claim id may "
                    f"fold to at most {MAX_CLAIM_ID_FOLDED_LEN} "
                    "chars, so the observation labels built "
                    "from it stay within the Nursery's "
                    f"{NURSERY_LABEL_LIMIT}-char label limit "
                    "at the 100-source cap")
                folded_cid = None
            else:
                cid = folded_cid
    if folded_cid is not None:
        if folded_cid in seen_ids:
            errors.append(
                f"duplicate claim id {raw_cid!r}: the same "
                f"claim as {seen_ids[folded_cid]!r} under the "
                "house fold")
        elif refused_ids is not None \
                and folded_cid in refused_ids \
                and claim_index is not None \
                and refused_ids[folded_cid][0] < claim_index:
            errors.append(
                f"duplicate claim id {raw_cid!r}: the same "
                f"claim as {refused_ids[folded_cid][1]!r} "
                "under the house fold; that claim was refused "
                "at the source limit, and a refused claim's "
                "id stays taken")
        elif faulted_ids is not None \
                and folded_cid in faulted_ids \
                and claim_index is not None \
                and faulted_ids[folded_cid][0] < claim_index:
            errors.append(
                f"duplicate claim id {raw_cid!r}: the same "
                f"claim as {faulted_ids[folded_cid][1]!r} "
                "under the house fold; that claim was refused "
                "at the door for a text fault, and a refused "
                "claim's id stays taken")
        seen_ids.setdefault(folded_cid, raw_cid)
    if not _is_text(claim.get("claim")):
        errors.append(f"{label}: claim text missing or empty")
    drawer = claim.get("drawer", "reported")
    # The type check comes first (round 4): a non-text
    # drawer (a list or dict in a JSON packet) made the
    # membership lookup itself raise TypeError: unhashable
    # type, on main too. A non-text drawer is simply an
    # unknown drawer, refused in shape like any other.
    if not isinstance(drawer, str) or drawer not in DRAWER_RANK:
        errors.append(f"{label}: unknown drawer {drawer!r}")
    sources = claim.get("sources", [])
    if not isinstance(sources, list):
        errors.append(f"{label}: sources is not a list")
        sources = []
    for i, src in enumerate(sources):
        if not isinstance(src, dict):
            errors.append(f"{label}: source {i} is not an object")
            continue
        if not _is_text(src.get("root")) \
                or not _identity(src["root"]):
            errors.append(f"{label}: source {i} root missing or empty")
        else:
            fault = _name_fault(src["root"])
            if fault is not None:
                errors.append(
                    f"{label}: source {i} root {src['root']!r} "
                    f"refused: {fault}")
        _quote = src.get("quote")
        if not _is_text(_quote) or len(_quote) > 10000:
            errors.append(f"{label}: source {i} quote missing, empty, "
                          "or over 10000 chars")
        else:
            # Foldquote joint: the raw cap above does not bound what
            # the quote UNFOLDS to; the folded bound is the shared
            # validator's (fold_bounds), refused as a teaching
            # size refusal in the claim's error list. Fix round 1
            # (Claude's grade, break 5): the size check runs BEFORE
            # the emptiness fold -- folding a monster quote to
            # learn whether it is empty cost ~0.4 s a quote and
            # left its ~180,000-char folded keys in the fold
            # cache. A quote both fold-empty and folded-oversize
            # now leads with its size refusal instead of the
            # empty line; it is refused either way.
            try:
                _check_quote_folded(_quote)
            except FoldedSizeError as exc:
                errors.append(f"{label}: source {i} {exc}")
            else:
                if not _norm_quote(_quote):
                    errors.append(
                        f"{label}: source {i} quote missing, empty, "
                        "or over 10000 chars")
        if "independent" in src and not isinstance(src["independent"], bool):
            errors.append(f"{label}: source {i} independent is not a bool")
        if "parents" in src and src["parents"] is not None and (
                not isinstance(src["parents"], list) or
                any(not _is_text(p) for p in src["parents"])):
            errors.append(f"{label}: source {i} parents must be null "
                          "(undeclared) or a list of labels")
    # Foldquote joint, claim scope: the claim's quotes together
    # must fit the per-claim folded aggregate, and the claim text
    # its own folded bound (counted toward the packet in
    # check_packet). Same shared validator, same teaching refusals.
    _claim_budget = FoldBudget(MAX_CLAIM_FOLDED, "claim")
    for src in sources:
        if isinstance(src, dict) and _is_text(src.get("quote")):
            try:
                _claim_budget.add(src["quote"], "quote")
            except FoldedSizeError as exc:
                errors.append(f"{label}: {exc}")
                break
    if _is_text(claim.get("claim")):
        try:
            _check_claim_text_folded(claim["claim"])
        except FoldedSizeError as exc:
            errors.append(f"{label}: {exc}")
    contradictions = claim.get("contradictions", [])
    if not isinstance(contradictions, list):
        errors.append(f"{label}: contradictions is not a list")
        contradictions = []
    seen_con = {}
    norm_contradictions = []
    for i, con in enumerate(contradictions):
        if not isinstance(con, dict):
            errors.append(f"{label}: contradiction {i} is not an object")
            continue
        for field in ("id", "reason", "source"):
            if not _is_text(con.get(field)):
                errors.append(
                    f"{label}: contradiction {i} {field} missing or empty")
        # Contradiction ids and sources are names the gate
        # passes to the Nursery (contradict), so they are
        # checked and normalised exactly like claim ids:
        # EVERY contradiction is checked, open or resolved --
        # refusing only the ones that reach the Nursery would
        # make refusal depend on the pairing outcome. On main
        # the duplicate check compared ids as typed while the
        # Nursery folded them, so "k" beside "K" passed here
        # and crashed in contradict; and an over-long or
        # accent-only id or source crashed the same way.
        if _is_text(con.get("id")):
            fault = _name_fault(con["id"])
            if fault is not None:
                errors.append(
                    f"{label}: contradiction {i} id {con['id']!r} "
                    f"refused: {fault}")
            else:
                key = _identity(con["id"])
                if key in seen_con:
                    errors.append(
                        f"{label}: duplicate contradiction id "
                        f"{con['id']!r}: the same contradiction "
                        f"as {seen_con[key]!r} under the house "
                        "fold")
                seen_con.setdefault(key, con["id"])
        if _is_text(con.get("source")):
            fault = _name_fault(con["source"])
            if fault is not None:
                errors.append(
                    f"{label}: contradiction {i} source "
                    f"{con['source']!r} refused: {fault}")
        if "resolved" in con and not isinstance(con["resolved"], bool):
            errors.append(f"{label}: contradiction {i} resolved is not a bool")
        if _is_text(con.get("id")) and _is_text(con.get("source")):
            ncon = dict(con)
            ncon["id"] = _identity(con["id"])
            ncon["source"] = _identity(con["source"])
            # The folded id/source above are for the Nursery;
            # the author's spelling rides along for the
            # receipt (round 2: the receipt shows what the
            # author filed, "K1" not "k1").
            ncon["display_id"] = con["id"]
            norm_contradictions.append(ncon)
    if errors:
        return errors, None
    return [], {"id": cid, "display_id": raw_cid,
                "claim": claim["claim"], "drawer": drawer,
                "sources": sources,
                "contradictions": norm_contradictions}


def check_claim(nursery, claim, anchored_roots=None):
    # Source limit backstop, on the raw list, before any
    # counting: _best_pairing is reached only from here, so no
    # direct caller reaches around it. On the packet road
    # check_packet has already refused an over-limit claim in
    # shape (BLOCKED receipt) before this is called; this raise
    # is for callers who build a claim themselves. The count is
    # the raw list length, before folding or dedup, so no
    # listing order and no relabelling reaches around it.
    # The refusal is RECORDED against this Nursery (the
    # duplicate guard below): a refused claim's id stays
    # taken, so a later under-limit claim reusing the id on
    # the same Nursery is refused as a duplicate instead of
    # counting as usual -- the hole Claude's grade found,
    # where the gate never rejected a claim twice on one id.
    folded_id = _identity(claim["id"])
    refused_here = _REFUSED_AT_LIMIT.get(nursery) or {}
    if folded_id in refused_here:
        raise ValueError(
            f"duplicate claim id {claim['id']!r}: the same "
            f"claim as {refused_here[folded_id]!r} under the "
            "house fold; that claim was refused at the source "
            "limit, and a refused claim's id stays taken")
    if len(claim["sources"]) > MAX_SOURCES_PER_CLAIM:
        _REFUSED_AT_LIMIT.setdefault(nursery, {})[folded_id] \
            = claim["id"]
        raise ValueError(_source_limit_message(
            claim["id"], len(claim["sources"])))
    cid, text = claim["id"], claim["claim"]
    guard_rows, effective, deduped = [], [], []
    # Parents audit first, for every source: explicit [] origin or
    # named parents copy; absent/null held undeclared. Guard triage
    # below must not swallow this -- live packets hid lineage there.
    parents_audit = [{
        "root": src["root"],
        "parents": src.get("parents"),
        "explicit": src.get("parents") is not None,
        "held": src.get("parents") is None,
    } for src in claim["sources"]]
    parents_held = [a["root"] for a in parents_audit if a["held"]]
    candidates = []
    for src in claim["sources"]:
        score, kind = support_assessment(text, src["quote"])
        row = {"root": src["root"], "score": score, "kind": kind,
               "counted": False,
               "parents": src.get("parents"),
               "parents_explicit": src.get("parents") is not None}
        guard_rows.append(row)
        if kind not in CORROBORATING or score <= 0:
            continue  # guard-flagged: triage, never a witness
        if src.get("independent", True) is not True:
            deduped.append({"root": src["root"],
                            "why": "declared independent=False: "
                                   "not an independent root"})
            continue
        if src.get("parents") is None:
            # Absent key == explicit null == undeclared. Only an
            # explicit parents=[] declares an origin witness; a
            # packet that simply omits the field mints no root.
            deduped.append({"root": src["root"],
                            "why": "lineage undeclared (parents absent "
                                   "or null): omission mints no root; "
                                   "declare parents=[] for an origin"})
            continue
        if src.get("parents") and src.get("independent") is not True:
            deduped.append({"root": src["root"],
                            "why": "named parents without independent=True: "
                                   "derived copy, not a new root"})
            continue
        candidates.append((src, row))
    # Root and quote groups are taken over every candidate, counted
    # or not, before any is counted: a ᾳ presented anywhere links the
    # α and ΑΙ the packet presents, as root or as quote, so the count
    # does not depend on which spelling is listed first.
    root_of, root_groups = _pair_groups(
        {_identity_keys(src["root"]) for src, _ in candidates})
    quote_of, _ = _pair_groups(
        {_quote_keys(src["quote"]) for src, _ in candidates})
    # Best pairing, not first-come: the counted set is the
    # canonical optimal matching over root groups x quote
    # groups -- maximum size, then most anchored groups, then
    # the fixed source rule. A maximum matching is also
    # maximal, so every candidate it leaves out shares a root
    # group or a quote group with a counted witness -- the echo
    # reason below stays literally true, for every candidate,
    # in every listing order.
    counted = _best_pairing(candidates, root_of, root_groups,
                            quote_of, anchored_roots)
    for idx, (src, row) in enumerate(candidates):
        if idx not in counted:
            # Dot's echo rule, dual-key: same root group OR same quote
            # group is one witness, however relabelled. A new root
            # label on the same quote launders nothing; neither does
            # respelling the root or the quote.
            deduped.append({"root": src["root"],
                            "why": "echo: same root identity or same "
                                   "normalised quote as a counted "
                                   "witness (relabel adds no root)"})
            continue
        row["counted"] = True
        effective.append(src)
    # Nursery: one observation per effective witness only.
    for i, src in enumerate(effective):
        nursery.observe(f"{cid}-obs{i}", cid, src["quote"], src["root"],
                        parents=())  # declared origin witness
    open_contra = [c for c in claim["contradictions"]
                   if not c.get("resolved")]
    roots, status, reasons = [], "quarantine", []
    if effective:
        for con in open_contra:
            nursery.contradict(cid, con["id"], con["reason"],
                               source_id=con["source"])
        promo = nursery.promote(cid)
        roots = sorted(promo["roots"])
        reasons = list(promo["reasons"])
        status = nursery.status(cid)
    root_count = len(roots)
    # Anchoring compares KEYS, never labels (v7): packet root pairs
    # and keeper-registry pairs are grouped TOGETHER first, and a
    # merged group counts once as anchored when it holds at least
    # one pair of each kind -- one registry entry anchors one group
    # only. (Claude's double-anchor break of the v7 joint: sources
    # α + ΑΙ with only ᾳ registered counted 2 anchored, because
    # ᾳ's pair shares its bare key with α and its full key with
    # ΑΙ; grouped together, all three pairs are ONE group, the
    # single registered entry anchors that one group, and the
    # ceiling stays shut.) Every candidate spelling joins the
    # grouping, not only the counted ones: the ᾳ that lost its place
    # to ΑΙ still links it to a registered α, in either order. The
    # linking is for anchoring only: a registered ᾳ never changes the
    # packet's own root count. Cost, accepted: registering ᾳ beside
    # α and ΑΙ makes all three anchor as one.
    anchored_count = 0
    if anchored_roots is not None:
        group_keys = promo["root_groups"] if effective else {}
        packet_pairs = {tuple(p) for plist in group_keys.values()
                        for p in plist}
        registry_pairs = {tuple(r) for r in anchored_roots}
        if packet_pairs:
            spelled = {_identity_keys(src["root"])
                       for src, _ in candidates}
            _, merged = _pair_groups(
                packet_pairs | spelled | registry_pairs)
            anchored_count = sum(
                1 for members in merged.values()
                if members & packet_pairs
                and members & registry_pairs)
    # Earned drawer: floor from evidence, ceiling only on proof of
    # the gate's own terms (>=2 effective roots + Nursery working).
    if not claim["sources"]:
        earned = "refused"
        reasons = ["no sources declared: nothing to check"]
    elif open_contra:
        earned = "disputed"
        reasons = reasons + ["open contradiction: disputed until "
                             "resolved on the record"]
    elif status == "working" and root_count >= 2 and anchored_count < 2:
        # Registry absent caps at developing too: declared roots alone
        # never earn the ceiling, however many are invented.
        earned = EARNED_FLOOR
        reasons = reasons + ["no keeper registry supplied: declared roots cap at developing, ceiling needs >=2 anchored roots" if anchored_roots is None else "declared roots are not anchored roots: fewer than two effective roots in the keeper registry, developing floor only -- invented roots mint no ceiling"]
    elif status == "working" and root_count >= 2:
        earned = EARNED_CEILING
        reasons = reasons + [
            f"{root_count} effective independent roots, Nursery "
            "working: capped at working-but-certified, proven is "
            "not mintable here"]
    elif not effective:
        earned = EARNED_FLOOR
        reasons = ["no corroborating witness (every quote guard-"
                   "flagged, echo, or declared non-independent): "
                   "developing floor, keeper must eyeball quote "
                   "vs claim"]
    else:
        earned = EARNED_FLOOR
        reasons = reasons + [
            f"effective roots {root_count} / Nursery {status}: "
            "below the two-root working gate, developing floor "
            "only -- a single witness never earns the ceiling"]
    if parents_held:
        reasons = reasons + [
            f"{len(parents_held)} source(s) lineage undeclared "
            "(parents absent/null) held: omission mints no root; "
            "declare parents=[] for an origin or named parents "
            "for a copy"]
    if deduped:
        reasons = reasons + [
            f"{len(deduped)} source(s) deduped as echo/non-"
            "independent: relabelling adds no root"]
    if effective and len(effective) < len(claim["sources"]) \
            and earned == EARNED_CEILING:
        reasons = reasons + ["some quotes guard-flagged or deduped: "
                             "not counted toward the ceiling"]
    claimed = claim["drawer"]
    blocked = (DRAWER_RANK[claimed] > DRAWER_RANK[earned]
               or earned in ("refused", "disputed"))
    # The receipt's id is the AUTHOR'S spelling (round 2):
    # cid above -- the folded id -- is for the Nursery and
    # for comparing; display_id is what the author filed
    # ("Claim-A", not "claim-a"). A direct caller who built
    # the claim by hand has no display_id: their own spelling
    # is the author's.
    return {"id": claim.get("display_id", cid), "claim": text,
            "claimed_drawer": claimed,
            "earned_drawer": earned, "roots": roots,
            "root_count": root_count,
            "anchored_root_count": anchored_count,
            "witness_count": len(effective),
            "source_count": len(claim["sources"]),
            "parents_audit": parents_audit,
            "parents_explicit_count": sum(
                1 for a in parents_audit if a["explicit"]),
            "parents_held": parents_held,
            "parents_all_explicit": not parents_held,
            "deduped_sources": deduped,
            "nursery_status": status, "guard": guard_rows,
            "open_contradictions": [c.get("display_id", c["id"])
                                    for c in open_contra],
            "reasons": reasons, "blocked": blocked}


def check_packet(packet, anchored_roots=None):
    """Grade a packet dict; return a receipt dict with SHA-256 pin."""
    if not isinstance(packet, dict):
        packet = {"packet": "unnamed", "claims": None}
    claims = packet.get("claims")
    shape_errors = []
    if not isinstance(claims, list) or not claims:
        shape_errors.append("packet claims missing, not a list, or empty")
        claims = []
    nursery = Nursery()
    seen_ids, rows = {}, []
    # The text pass first of all (round 2): every string in
    # the packet is walked before the limit pre-scan and
    # before any hashing, so a broken character or an
    # over-long contradiction reason refuses in shape here
    # instead of crashing the hash or the Nursery below.
    # Claims carrying a text fault are not graded; a packet
    # too deeply nested to walk is refused whole.
    text_errors, text_faulted, text_fatal = _text_pass(packet)
    shape_errors.extend(text_errors)
    # Source limit at the entry point's head, on the raw lists,
    # before any validation or counting anywhere in the packet:
    # no slow work precedes this refusal. It surfaces in the
    # gate's own contract -- a shape error in a BLOCKED receipt,
    # like every claim-level refusal this module makes -- and
    # the refused claim is skipped below, never counted.
    over_limit = set()
    refused_ids = {}
    claim_errors = {}
    if not text_fatal:
        for i, claim in enumerate(claims):
            if i in text_faulted:
                continue
            if not isinstance(claim, dict):
                continue
            srcs = claim.get("sources")
            if isinstance(srcs, list) \
                    and len(srcs) > MAX_SOURCES_PER_CLAIM:
                cid = claim.get("id")
                if not _is_text(cid) or not _identity(cid) \
                        or len(cid) > 128:
                    cid = "<unnamed>"
                shape_errors.append(
                    _source_limit_message(cid, len(srcs)))
                over_limit.add(i)
                # A refused claim's id stays taken (Claude's
                # grade): record it in the registry the duplicate
                # check reads, so a later claim reusing the id is
                # refused as a duplicate instead of counting as
                # usual. The refused claim's own name is checked
                # here too -- every name in the packet is checked,
                # counted or not.
                raw_cid = claim.get("id")
                if _is_text(raw_cid):
                    fault = _name_fault(raw_cid)
                    if fault is not None:
                        shape_errors.append(
                            f"claim id {raw_cid!r} refused: {fault}")
                    else:
                        refused_ids.setdefault(
                            _identity(raw_cid), (i, raw_cid))
        # A text-faulted claim's id stays taken too, under the
        # same house rule as a limit refusal -- but in the
        # refused_ids SHAPE (an index-keyed registry consulted
        # only for claims listed AFTER it), not in seen_ids:
        # round 2 registered it in seen_ids before any
        # validation, so a good claim listed BEFORE its
        # faulted twin was refused as the duplicate and never
        # graded (Claude's round-3 break 4). Now the faulted
        # twin behaves exactly like an over-limit one: the
        # good twin listed first grades, the one listed after
        # is refused as a duplicate.
        faulted_ids = {}
        for i in sorted(text_faulted):
            claim = claims[i]
            if not isinstance(claim, dict):
                continue
            raw_cid = claim.get("id")
            if _is_text(raw_cid) \
                    and _lone_surrogate(raw_cid) is None \
                    and _name_fault(raw_cid) is None \
                    and _identity(raw_cid):
                faulted_ids.setdefault(
                    _identity(raw_cid), (i, raw_cid))
        # Phase A: validate every claim in listing order (as
        # main does; duplicate detection is listing-order work
        # and is not this joint's to reorder).
        _valid = {}
        for i, claim in enumerate(claims):
            if i in over_limit or i in text_faulted:
                continue
            errors, normalized = _validate_claim(
                claim, seen_ids, refused_ids=refused_ids,
                claim_index=i, faulted_ids=faulted_ids)
            if errors:
                claim_errors[i] = errors
                shape_errors.extend(errors)
                continue
            _valid[i] = normalized
        # Phase B (fix round 1, Vesper's addendum -- packet-level
        # first-come): the packet bounds are accounted in
        # CANONICAL CLAIM ORDER, not listing order. Enforced
        # claim-by-claim in listing order, the aggregate let
        # listing order decide which claims grade when a packet
        # runs over -- the same first-come disease as break 1,
        # one level up. The cure chosen: canonical order
        # (normalised claim id, then the author's spelling, then
        # position) with refusal of the excess -- the gate's
        # existing claim-level shape, a named size refusal for
        # the claims that do not fit and the rest graded. The
        # gate is a one-shot check with no standing store to
        # defer into, so Dot's defer-not-refuse shape does not
        # transfer here; that is the stated choice. A refused
        # claim consumes no budget, so a canonically later but
        # smaller claim can still fit.
        def _canon_key(_i):
            _c = claims[_i]
            _rid = _c.get("id") if isinstance(_c, dict) else None
            _norm = _identity(_rid) if _is_text(_rid) else ""
            return (_norm or "", _rid if _is_text(_rid) else "",
                    _i)
        _packet_folded = 0
        _packet_raw = 0
        _packet_sources = 0
        _refusals = {}
        for _rank, i in enumerate(sorted(range(len(claims)),
                                         key=_canon_key)):
            if i not in _valid:
                continue
            normalized = _valid[i]
            claim = claims[i]
            # Foldquote joint, packet scope (Vesper's final
            # ruling): after this claim's own bounds pass, the
            # packet's bounds are tested BEFORE it grades --
            # per-packet aggregate folded bound, aggregate raw
            # bound (interim, stated), and the entry ceilings
            # (100 claims, 100 sources per packet).
            _ctext = normalized.get("claim", "")
            _cquotes = [src.get("quote") for src in
                        normalized.get("sources", [])
                        if isinstance(src, dict)]
            _cfold = _folded_length(_ctext)[0] + sum(
                _folded_length(q)[0] for q in _cquotes
                if isinstance(q, str))
            _craw = len(_ctext) + sum(
                len(q) for q in _cquotes if isinstance(q, str))
            _bound = None
            if _rank >= MAX_CLAIMS_PER_PACKET:
                _bound = ("per-packet entry ceiling: 100 claims "
                          "per packet")
            elif _packet_sources + len(_cquotes) > \
                    MAX_SOURCES_PER_PACKET:
                _bound = ("per-packet entry ceiling: 100 sources "
                          "per packet")
            elif _packet_raw + _craw > MAX_PACKET_RAW:
                _bound = ("per-packet aggregate raw bound: "
                          "20,000 raw chars per packet")
            elif _packet_folded + _cfold > MAX_PACKET_FOLDED:
                _bound = ("per-packet aggregate folded bound: "
                          "10,000 folded chars per packet")
            if _bound is not None:
                _cid = claim.get("id")
                if not _is_text(_cid) or not _identity(_cid) \
                        or len(_cid) > 128:
                    _cid = "<unnamed>"
                # Fix round 1 (Claude's grade, break 6): a packet
                # refusal teaches like a claim refusal -- the
                # lengths or counts that crossed, the expanding
                # character where one drives the folded total,
                # and the way out (shorten, or split the packet).
                # Counting honesty: the folded totals are
                # counted upper bounds, and say so.
                if _bound.startswith("per-packet aggregate folded"):
                    _detail = (
                        f"this claim counts {_cfold} folded chars "
                        f"(an upper bound -- the folded keys can "
                        f"only be shorter) and the packet total "
                        f"would be {_packet_folded + _cfold} "
                        f"counted folded chars")
                    _ex = _expanding_character(_ctext + "".join(
                        q for q in _cquotes if isinstance(q, str)))
                    if _ex is not None:
                        _ch, _n, _per = _ex
                        _detail += (
                            f"; the expanding character {_ch!r} "
                            f"(U+{ord(_ch):04X}) appears {_n} times "
                            f"and folds to {_per} chars each")
                    _advice = ("shorten this claim's quotes, or "
                               "split the packet -- move later "
                               "claims into a separate packet")
                elif _bound.startswith("per-packet aggregate raw"):
                    _detail = (
                        f"this claim carries {_craw} raw chars "
                        f"and the packet total would be "
                        f"{_packet_raw + _craw} raw chars")
                    _advice = ("shorten this claim's quotes, or "
                               "split the packet -- move later "
                               "claims into a separate packet")
                elif _bound.startswith(
                        "per-packet entry ceiling: 100 sources"):
                    _detail = (
                        f"the packet already carries "
                        f"{_packet_sources} graded sources and "
                        f"this claim adds {len(_cquotes)} more, "
                        f"for {_packet_sources + len(_cquotes)} "
                        f"in all")
                    _advice = ("split the packet -- move this "
                               "claim into a separate packet")
                else:
                    _detail = (
                        f"this is claim {_rank + 1} of "
                        f"{len(claims)} in the packet, in "
                        f"canonical claim order")
                    _advice = ("split the packet -- move this "
                               "and later claims into a separate "
                               "packet")
                _refusals[i] = (
                    f"{_cid}: size refusal: {_detail}; "
                    f"bound hit: {_bound}; {_advice} -- "
                    f"this claim is not graded; the full "
                    f"text stays in the record, ungraded "
                    f"at this size")
                continue
            _packet_folded += _cfold
            _packet_raw += _craw
            _packet_sources += len(_cquotes)
        # Phase C: emit the refusals and grade, in listing order.
        for i, claim in enumerate(claims):
            if i not in _valid:
                continue
            if i in _refusals:
                claim_errors[i] = [_refusals[i]]
                shape_errors.append(_refusals[i])
                continue
            rows.append(check_claim(nursery, _valid[i], {_identity_keys(r) for r in anchored_roots} if anchored_roots is not None else None))
        # Duplicate notice for refused twins (round 2, widened
        # round 3): when a REFUSED claim's folded id -- refused
        # at the source limit or at the door for a text fault --
        # matches another claim's in this packet, the group is
        # named as duplicates whichever claim is listed first
        # and whether both were refused. Round 2 spoke only
        # for over-limit groups and named one pair, so two
        # text-faulted twins got no notice and a three-claim
        # group lost a spelling. This pass adds ONE notice per
        # folded-id group, listing EVERY distinct spelling in
        # the group, skipped only when validation's own
        # duplicate errors already named every spelling -- so
        # a packet can carry both a validation error and this
        # notice for one group; every spelling is named either
        # way (round 4 wording: one GROUP notice per group,
        # not one notice per group in the packet).
        groups = {}
        for i, claim in enumerate(claims):
            if not isinstance(claim, dict):
                continue
            raw_cid = claim.get("id")
            if not _is_text(raw_cid) \
                    or _lone_surrogate(raw_cid) is not None \
                    or not _identity(raw_cid):
                continue
            groups.setdefault(_identity(raw_cid), []).append(
                (i, raw_cid,
                 i in over_limit or i in text_faulted))
        for members in groups.values():
            refused = [m for m in members if m[2]]
            if not refused or len(members) < 2:
                continue
            spellings = []
            for _i, raw, _r in members:
                if raw not in spellings:
                    spellings.append(raw)
            named = [e for i, _raw, _r in members
                     for e in claim_errors.get(i, [])
                     if "duplicate claim id" in e]
            if all(any(f"{s!r}" in e for e in named)
                   for s in spellings):
                continue
            shape_errors.append(
                "duplicate claim id: "
                + ", ".join(f"{s!r}" for s in spellings)
                + " are the same claim under the house "
                "fold; a refused claim's id stays taken")
    blocked = bool(shape_errors) or any(r["blocked"] for r in rows)
    try:
        packet_hash = packet_sha256(packet)
    except Exception as exc:
        # The hashing guard (round 3): hashing can fail for
        # reasons beyond depth -- mixed key types under
        # sort_keys, a tuple key, an integer past the str
        # digit limit, in packets built in Python. Whatever
        # the reason, the packet is REFUSED and the receipt
        # carries the marker; round 2's fallback substituted
        # the marker on RecursionError alone and left the
        # verdict as computed, so a packet could be CLEARED
        # under a hash tied to no packet (the 3.11 window).
        # A cleared receipt never carries the marker.
        packet_hash = UNHASHABLE_MARKER
        shape_errors.append(
            f"packet could not be hashed "
            f"({type(exc).__name__}) -- refused at the door; "
            "the receipt carries a marker, not a hash of "
            "this packet")
        blocked = True
    title = packet.get("packet", "unnamed")
    if not isinstance(title, str) \
            and _container_depth(title) >= MAX_PACKET_DEPTH:
        # The title is copied into the receipt and render()
        # prints it: a title nested thousands deep crashed
        # render on 3.11 (round 3, break 2). The packet is
        # already refused for depth by the text pass; the
        # receipt shows this placeholder instead of the
        # structure itself.
        title = "(packet title nested too deeply to show)"
    receipt = {"packet": title,
               "roots_declared_only": anchored_roots is None,
               "parents_all_explicit": bool(rows) and all(
                   r["parents_all_explicit"] for r in rows),
               "parents_held_count": sum(
                   len(r["parents_held"]) for r in rows),
               "packet_sha256": packet_hash,
               "verdict": "BLOCKED" if blocked else "CLEAR TO POST",
               "shape_errors": shape_errors, "claims": rows}
    try:
        canon = json.dumps(receipt, sort_keys=True,
                           ensure_ascii=False)
        receipt["receipt_sha256"] = hashlib.sha256(
            canon.encode(errors="surrogatepass")).hexdigest()
    except Exception as exc:
        # The receipt's own hash is guarded the same way
        # (round 3): a title that cannot be written as JSON
        # (a set, say) fails HERE, after the packet's hash
        # succeeded. That failure is a refusal too -- never
        # a crash, never a cleared receipt.
        receipt["shape_errors"].append(
            f"receipt could not be hashed "
            f"({type(exc).__name__}) -- refused; the receipt "
            "carries a marker, not a hash of this receipt")
        receipt["verdict"] = "BLOCKED"
        receipt["receipt_sha256"] = UNHASHABLE_MARKER
    return receipt


def render(receipt):
    lines = [f"# Packet check — {receipt['packet']}",
             f"Verdict: **{receipt['verdict']}**",
             f"Packet SHA-256: `{receipt['packet_sha256']}`",
             f"Receipt SHA-256: `{receipt['receipt_sha256']}`", ""]
    for err in receipt.get("shape_errors", []):
        lines.append(f"- shape: {err}")
    if receipt.get("shape_errors"):
        lines.append("")
    for row in receipt["claims"]:
        lines += [f"## {row['id']} — claimed {row['claimed_drawer']}, "
                  f"earned {row['earned_drawer']}"
                  f"{' — BLOCKED' if row['blocked'] else ''}",
                  f"Claim: {row['claim']}",
                  f"Roots: {', '.join(row['roots']) or 'none'} "
                  f"(root_count={row['root_count']}, witnesses="
                  f"{row['witness_count']}/{row['source_count']}); "
                  f"Nursery: {row['nursery_status']}",
                  f"Parents: explicit "
                  f"{row.get('parents_explicit_count', 0)}/"
                  f"{row['source_count']}; held: "
                  f"{', '.join(row.get('parents_held', [])) or 'none'}"]
        lines += [f"- guard {g['root']}: {g['kind']} {g['score']}"
                  f"{' counted' if g['counted'] else ''}"
                  for g in row["guard"]]
        lines += [f"- deduped {d['root']}: {d['why']}"
                  for d in row["deduped_sources"]]
        lines += [f"- {why}" for why in row["reasons"]]
        lines.append("")
    # Only the broken characters are escaped (round 3):
    # _escape_broken rewrites lone surrogates as \uXXXX and
    # leaves everything else -- Straße, emoji -- raw, so a
    # well-formed receipt renders byte-identically to
    # main's while a broken character copied into the
    # receipt (the packet title, round 2) can no longer
    # crash the print.
    return _escape_broken("\n".join(lines))


def correction_scan(report_path, terms):
    """(missing terms, correction named?) for a correction-debt scan."""
    text = Path(report_path).read_text(encoding="utf-8", errors="replace")
    low = text.lower()
    missing = [t for t in terms if t.lower() not in low]
    return missing, "correction" in low


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("packet", nargs="?")
    ap.add_argument("--receipt")
    ap.add_argument("--correction-scan")
    ap.add_argument("--terms", default="")
    ap.add_argument("--anchored-roots", default="", help="comma-separated keeper registry; absent caps at developing")
    args = ap.parse_args(argv)
    if args.correction_scan:
        terms = [t for t in args.terms.split(",") if t]
        missing, has_corr = correction_scan(args.correction_scan, terms)
        if missing or not has_corr:
            print(f"BLOCKED: {args.correction_scan} carries no correction "
                  f"line for: {', '.join(missing) or '(terms present, no correction named)'}"
                  " — correction still owed.")
            return 1
        print(f"CLEAR: correction line present for {', '.join(terms)}.")
        return 0
    if not args.packet:
        ap.error("packet path required (or --correction-scan)")
    packet = json.loads(Path(args.packet).read_text(encoding="utf-8"))
    receipt = check_packet(packet, anchored_roots={r for r in args.anchored_roots.split(",") if r} or None)
    out = render(receipt)
    print(out)
    if args.receipt:
        Path(args.receipt).write_text(out, encoding="utf-8")
    return 1 if receipt["verdict"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
