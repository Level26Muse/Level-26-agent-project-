#!/usr/bin/env python3
"""Dot ranking wiring: swarm proposes, three birds select, Dot ranks.

The Castle joint Patrick picked by lean (Dec 19, 2026): efficiency and
progress come from wiring the pieces that already have teeth -- the
grade ledger, the Nursery, and the assertion guard -- into one
selection choke-point, instead of adding another mathematical
component. Hundreds of small workers (bees) search and gather; three
larger birds contemplate and select; Dot, the Librarian, ranks what
survives for inspection. Nobody in that chain certifies truth.

The choke, in one paragraph. Bees can only *propose* findings; a bee
holds no writer token, no Nursery handle, and no selection power, so a
bee cannot admit its own finding however hot it ranks. Selection
requires a quorum of distinct birds (default 2 of 3, three named
roles), and a bird that proposed a finding cannot vote on it. Every
selected finding passes the guard first: a non-corroborating guard
kind (attribution, hypothetical, negation, role-reversal, ...) can be
selected for *investigation* but can never enter the ledger as
corroboration, and Dot never mints a proven drawer at all: a
bee-requested verdict="proven" is capped at admission to
working-but-certified on a corroborating row, disputed on any
other -- the proven drawer is not bee- or bird-mintable through
this choke, exactly as no_hard_drive caps its drawer. Admitted
findings are born quarantined in the Nursery and appended to the
ledger through the one writer this module holds; promotion out of
quarantine is the Nursery's provenance gate alone -- Dot's ranking,
however hot, promotes nothing and demotes nothing. Echo is collapsed
before it can count: the same claim with the same source hash, the
same normalised quote, or the same source URI is one witness however
the family/source labels are relabelled, per-bee and per-lineage-root
caps stop flooding, and copies inherit their parent's roots. A copy
or other root-overlapping/quote-repeating finding may be admitted for
investigation, but it never adds a corroboration family.

The corroboration count is a fresh reading, not an admission
artefact (order-free reading joint, Dec 22, 2026). Every time Dot
counts -- corroboration() and the witness set rank() feeds to its
quorum and combined estimate -- the counted witnesses are chosen
fresh from ALL admitted findings for the claim that pass the quote
guard and support it, by the best pairing: the largest witness set
sharing no lineage root and no echo mark (quote, source hash or
source URI), maximising first the distinct evidence families it
covers, then the number of witnesses, with ties settled by a fixed
rule on the findings' own content (original spellings and fields,
never finding ids, never arrival order). The corroborates flag a
finding was admitted under is NOT used for the reading: that flag
was decided against whatever happened to be admitted before it, so
it carries arrival order inside it. The ledger is append-only and
is never rewritten by the reading, and the raw ledger family count
is not used for ranking, because the ledger cannot see lineage
overlap. The pairing is exact up to a measured cap on eligible
findings per claim (EXACT_WITNESS_CAP); past it the reading falls
back to a canonical-order greedy pass. Within the cap the exact
search itself runs under a measured step limit
(EXACT_SEARCH_STEP_LIMIT): a search that stops on the limit keeps
the best set found -- never worse than the greedy pass -- and the
reading states that it stopped. Either way the count's regime is
stated wherever the count is surfaced: in rank() rows, in
admission receipt rows, and beside corroboration() itself
(corroboration_exact()) -- because an inexact pass can undercount,
and a bare number would not say which kind it is.

Five stated costs ride with this joint, named rather than hidden.
(1) Echo refusal is first-come-first-served: when two findings
share a quote (or a source hash, or a source URI), arrival order
can decide which of them is refused as the echo. Keeping refused
echoes on file so a later finding could still use them was
considered and deferred, because it changes what the flood limits
protect against. This is a named cost, not a settled design.
(2) The verdict written to the ledger at admission uses the
admission-time corroboration flag, so a finding can stand recorded
as disputed in the ledger while counting as a witness in the fresh
reading above. The ledger is not rewritten to reconcile the two.
(3) The per-bee and per-root admission limits also work
first-come-first-served, so arrival order can decide which
findings reach the ledger at all under those limits. Measured at
grading (Claude, Dec 22, 2026), the effect is larger than a
count: with the per-bee limit set to 1, arrival order decided
between 1 family in quarantine and 2 families working; with the
per-root limit set to 1, between 1 family and 2, working either
way. So under a tight per-bee limit the limits can change a
claim's status, not only its tally. This joint does not fix
that; the measurement is priced here so the effect is not later
mistaken for a reading error.
(4) Admission is not free: every admission reruns the fresh
reading for its receipt row, including an admission that cannot
itself count. A batch of non-counting findings therefore re-pays
the claim's search once per finding -- measured with 100 hearsay
findings (attribution quotes: guard-failing, never eligible,
never counted) added to the hub claim at roughly 5.3-7.3 s on
this branch against roughly 2.3-2.7 s on main, machine-dependent.
Slower, not a stall -- the per-admission search is step-capped --
but the cost is real: it grows with the claim's eligible set and
with every non-counting admission.
(5) Length is not evidence (foldquote fix round 2, on Vesper
Lumen's ruling 2, which withdrew her own round-1 budget
design): no length budget decides what counts. The counted set
is a function of the eligible set alone -- the fresh reading
above -- recomputed, never accumulated by arrival. What length
still bounds is WORK and STORAGE, each in its own name. Work:
guard assessment is budgeted per propose() call; a finding
whose assessment does not fit is queued as pending-assessment
-- stored, receipted, and visible in the claim's state from
admission, never absent -- and lands when proposed again once
a smaller finding has absorbed the claim text. Storage:
per-claim and per-family stored-byte quotas refuse repeat bulk
with shorten-or-split teaching, but a finding whose family or
whose root is new to the claim is admitted ahead of bulk
regardless of the totals, so the quotas bind repetition, not
diversity. The named cost of that exemption: a claim with
unboundedly many distinct families is unbounded in storage.
That is Dot's attention problem, and it is NOT solved here --
smuggling a length charge back in as its cure is the design
the ruling withdrew; the mechanism it needs (ranking, review
queues, family caps) is its own future joint, named, not built.
(6) Receipts are append-only custody outside claim state: a
content-addressed log keyed by receipt hash, referenced by
claims, never owned or pruned by them. Quarantine receipts
(guard failures, door refusals), contradiction shadows, work
queue receipts and family-registry changes all live there;
supersession is a new receipt naming why, and the original
stays readable. The custody cost is growth: the log only ever
grows, and a claim's receipt list is part of its record, not a
cache to be trimmed.
(7) A contradiction shadows its claim from admission: a stored
contradicting finding -- selected, pending, or queued for
assessment -- marks the claim disputed-pending in claim_state()
until a superseding receipt (its admission and demotion
through the Nursery) reviews it. The shadow is a marker, not a
verdict: it changes no count and no Nursery status by itself.
(8) Clock validation needs a clock, and Dot has none of its
own: observed_at is a caller timeline. When a caller supplies
`now` to propose(), a finding dated after it quarantines
ITSELF at the door (receipt, teaching refusal) and touches
nothing else; with no clock supplied, no clock check runs.
The per-bee/per-root flood caps count attempts and stored
findings in every state (pending, queued, admitted, receipted
at the door): a refusal path is not a flood bypass.
Dissent is preserved, not outvoted: a contradicting finding demotes through the Nursery and
stays rankable, and ranking always surfaces at least one disputed
claim when one exists, so a hot consensus cannot bury it. Every
selection batch is preflighted whole -- guard, caps, echo witnesses,
ledger duplicates, and a simulated Nursery admission on a deep copy --
before any row is admitted, so a bad batch admits nothing and does
not consume its batch id. Each batch mints a canonical receipt hash;
replaying a batch id is refused, including after a restart for any
batch that minted ledger rows (the batch id rides in the rubric).

Dot ranking itself is a read-only reorder with the decomposition
visible: corroboration families (ledger, guard-gated), lineage roots
(Nursery), status, ACT-R activation and diffusion (Nursery math).
Ranking is salience for inspection. It is refused as a truth measure,
exactly as support and activation are refused in the modules it
wires. Boundaries, labelled: lineage and evidence family are as
declared -- a liar declaring two roots for one origin defeats the
count, so roots/families are custody claims, not proof of
independence; bird identity is a caller-supplied label, not
authentication (a process/service split is the real boundary, as with
the ledger reader); vectors/cues are caller-supplied; the guard is
structural/lexical, not understanding; sealed canary withheld; pending findings have no expiry or
withdrawal road yet, so an echo-squatting proposal can hold its echo
keys and batch slot until birds select it; Nursery/pending state is
in-memory, so a restart loses quarantine/pending (ledger duplicate
and batch-replay guards still refuse re-minting).
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from functools import lru_cache

from fold_bounds import (CharBoundedCache,
                         _expanding_phrase,
                         check_claim_text as _check_claim_text_folded,
                         check_quote as _check_quote_folded,
                         folded_length as _folded_length)
from grade_ledger import (CORROBORATING, GradeLedgerWriter,
                          support_assessment, token_list)
from nursery import Nursery
from swarm_math import quorum_sensing, many_wrongs, measured_fidelity, MAX_ESTIMATE

BIRD_ROLES = ("gather", "sift", "check")  # three larger birds
RELATIONS = ("supports", "contradicts", "investigates")
VERDICTS = ("proven", "working-but-certified", "disputed", "refused")


def _label(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError(f"{name} must be a non-empty label <= 128 chars")
    if not _identity(value):
        # Only format or combining characters: no identity, as in
        # Nursery and the provenance gate.
        raise ValueError(f"{name} has no letters left once folded")
    return value.strip()


def _identity_keys(value):
    """The two canonical keys of a label, (bare, full): the house
    fold (NFKD, format and combining chars removed, _FOLD letters
    mapped, whitespace collapsed, case folded) -- bare drops the
    Greek iota subscript (U+0345), full rewrites it to a whole iota
    before the mark strip. "ᾳ" is (α, αι): one source with "α" by
    the bare key and with "ΑΙ" by the full key. Dual-key counting
    (v7 joint): roots are compared as key PAIRS and grouped by
    either key, never as a folded label against a typed one --
    comparing only full keys counted ᾳ and α as two sources
    (erring loose); comparing only a Nursery's stored roots
    against a keeper's typed registry missed ᾳ filed under α
    (erring strict)."""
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
    return bare, " ".join(_fold(clean(
        decomposed.replace("\u0345", "\u03b9"))).split())


def _identity(value):
    """One identity everywhere: the FULL key of _identity_keys --
    'wire-a', 'wire-a<ZWSP>', fullwidth and case variants are one;
    so are 'Ħal'/'Hal', 'Ŧest'/'Test' and 'ᾳ'/'ΑΙ' (fold
    unification, Dec 21 2026). Naming uses the full key; COUNTING
    uses both keys (see _pair_groups)."""
    return _identity_keys(value)[1]


def _marks_of(row):
    """A witness row's echo marks as key pairs: its quote, source
    hash and source URI. The quote text is Latin-only, so its two
    keys are equal."""
    return {(row["quote_norm"], row["quote_norm"]),
            _identity_keys(row["source_hash"]),
            _identity_keys(row["source_uri"])}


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


_FOLD = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
         "ł": "l", "þ": "th", "ð": "d", "ı": "i",
         "ħ": "h", "ŧ": "t"}
def _fold(value):
    return "".join(_FOLD.get(ch, ch) for ch in value.casefold())

# Foldquote joint: _norm_text is pure; memoised on the exact input.
# Fix round 1 (break 5; Vesper's addendum): the memo is a
# CharBoundedCache -- bounded by total cached characters, and a
# result past the folded bound's own scale is never stored --
# refused material is not retained in the caches. Legal keys
# cache as before; an oversize result is recomputed on the
# rare repeat.
_norm_text_cache = CharBoundedCache()


def _norm_text(value):
    hit = _norm_text_cache.get(value)
    if hit is not None:
        return hit
    key = _norm_text_fold(value)
    _norm_text_cache.put(value, key)
    return key


def _norm_text_fold(value):
    # Accent-folded echo identity (Qwen residual Dec 21): soupcon
    # with/without cedilla is one witness, not two. Echo text is
    # Latin-only by design ([0-9a-z] survives; Greek letters are
    # word separators here, so the iota rewrite is moot), but the
    # fold letters that land in Latin -- ħ->h, ŧ->t, ø->o -- apply
    # exactly as in _identity (fold unification, Dec 21 2026).
    folded = _fold("".join(
        ch for ch in unicodedata.normalize("NFKD", value).replace(
            "\u0345", "\u03b9")
        if unicodedata.category(ch) != "Mn"))
    return re.sub(r"[^0-9a-z]+", " ", folded).strip()


def _exact_int(value, name, lo, hi):
    if type(value) is not int or not lo <= value <= hi:
        raise ValueError(f"{name} must be an int in [{lo}, {hi}]")
    return value


def _text(value, name, limit=10000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{name} must be non-empty text <= {limit} chars")
    return value


class Finding:
    """One bee proposal. Carries provenance; carries no authority."""

    __slots__ = ("finding_id", "bee_id", "claim_key", "claim_text",
                 "quote", "source_uri", "source_hash", "evidence_family",
                 "source_id", "parents", "relation", "verdict",
                 "observed_at", "vector", "cues", "estimate", "fidelity",
                 "fidelity_basis", "fidelity_n", "fidelity_history",
                 "fidelity_scale", "_frozen")

    def __setattr__(self, name, value):
        if getattr(self, "_frozen", False):
            raise AttributeError("Finding is frozen: propose a new finding")
        object.__setattr__(self, name, value)

    def __init__(self, finding_id, bee_id, claim_key, claim_text, quote,
                 source_uri, source_hash, evidence_family, source_id, *,
                 parents=None, relation="supports",
                 verdict="working-but-certified", observed_at=0.0,
                 vector=(), cues=(), estimate=None, fidelity=0.5,
                 fidelity_history=(), fidelity_scale=1.0):
        self.finding_id = _label(finding_id, "finding_id")
        self.bee_id = _label(bee_id, "bee_id")
        self.claim_key = _label(claim_key, "claim_key")
        self.claim_text = _text(claim_text, "claim_text", 2000)
        self.quote = _text(quote, "quote")
        # Foldquote joint: shared folded bounds beside the raw caps
        # (Dot's own fold never expands past raw, so these refuse
        # only what the shared validator refuses everywhere).
        _check_claim_text_folded(self.claim_text)
        _check_quote_folded(self.quote)
        self.source_uri = _text(source_uri, "source_uri", 2000)
        self.source_hash = _label(source_hash, "source_hash")
        self.evidence_family = _label(evidence_family, "evidence_family")
        self.source_id = _label(source_id, "source_id")
        if relation not in RELATIONS:
            raise ValueError(f"relation must be one of {RELATIONS}")
        if verdict not in VERDICTS:
            raise ValueError(f"verdict must be one of {VERDICTS}")
        self.relation = relation
        self.verdict = verdict
        # parents=None (omitted) is UNDECLARED lineage, not a root:
        # explicit parents=() declares an origin root (custody claim).
        # Omission must never mint a new root for a copy.
        if parents is None:
            self.parents = None
        else:
            if isinstance(parents, (str, bytes)) or \
                    not isinstance(parents, (list, tuple)):
                raise ValueError("parents must be a list/tuple of labels, or None if undeclared")
            self.parents = tuple(sorted({_label(p, "parent") for p in parents}))
            if len(self.parents) != len(parents):
                raise ValueError("duplicate parents")
        if isinstance(observed_at, bool) or \
                not isinstance(observed_at, (int, float)):
            raise ValueError("observed_at must be a number")
        observed_at = float(observed_at)
        if not math.isfinite(observed_at) or not 0.0 <= observed_at <= 1e12:
            raise ValueError("observed_at out of bounds")
        self.observed_at = observed_at
        if isinstance(vector, (str, bytes)) or \
                not isinstance(vector, (list, tuple)) or len(vector) > 4096:
            raise ValueError("vector must be a list/tuple <= 4096 numbers")
        vec = []
        for v in vector:
            if isinstance(v, bool) or not isinstance(v, (int, float)) or \
                    not math.isfinite(float(v)):
                raise ValueError("vector must be finite numbers")
            vec.append(float(v))
        self.vector = tuple(vec)
        if isinstance(cues, (str, bytes)) or \
                not isinstance(cues, (list, tuple)) or len(cues) > 128:
            raise ValueError("cues must be a list/tuple <= 128 labels")
        self.cues = tuple(sorted({_label(c, "cue") for c in cues}))
        if estimate is not None and (isinstance(estimate, bool) or
                not isinstance(estimate, (int, float)) or
                not math.isfinite(float(estimate)) or
                abs(float(estimate)) > MAX_ESTIMATE):
            raise ValueError(f"estimate must be finite within extreme bound {MAX_ESTIMATE} or None")
        self.estimate = None if estimate is None else float(estimate)
        if isinstance(fidelity, bool) or not isinstance(fidelity, (int, float)) \
                or not 0 < float(fidelity) <= 1:
            raise ValueError("fidelity must be in (0, 1]")
        # Measured beats declared: with estimate/outcome history the
        # declared number is ignored, however flattering. Empty
        # history keeps the declared value and labels it declared.
        measured = measured_fidelity(fidelity_history, scale=fidelity_scale)
        self.fidelity_history = tuple(
            (float(e), float(o)) for e, o in
            ((r["estimate"], r.get("observed", r.get("outcome")))
             if isinstance(r, dict) else r for r in fidelity_history))
        self.fidelity_scale = float(fidelity_scale)
        if measured["n"]:
            self.fidelity = measured["fidelity"]
            self.fidelity_basis = "measured-history"
            self.fidelity_n = measured["n"]
        else:
            self.fidelity = float(fidelity)
            self.fidelity_basis = "declared"
            self.fidelity_n = 0
        self._frozen = True

    def echo_keys(self):
        """One witness, however relabelled: family/source labels are
        not part of echo identity. Relation is, so dissent from the
        same source/quote is not collapsed into support."""
        claim = _identity(self.claim_key)
        text = _norm_text(self.claim_text)
        # Hash and URI under both keys: a respelling sharing either
        # one is the same echo.
        hashes = _identity_keys(self.source_hash)
        return {
            (claim, self.relation, "quote", _norm_text(self.quote)),
            (text, self.relation, "quote", _norm_text(self.quote)),
        } | {(claim, self.relation, "hash", k) for k in hashes} \
          | {(text, self.relation, "hash", k) for k in hashes} \
          | {(claim, self.relation, "uri", k)
             for k in _identity_keys(self.source_uri)}

    def echo_key(self):  # back-compat: the hash key
        return (_identity(self.claim_key), self.relation, "hash",
                _identity(self.source_hash))

    def snapshot(self):
        return Finding(self.finding_id, self.bee_id, self.claim_key,
                       self.claim_text, self.quote, self.source_uri,
                       self.source_hash, self.evidence_family,
                       self.source_id, parents=self.parents,
                       relation=self.relation, verdict=self.verdict,
                       observed_at=self.observed_at, vector=self.vector,
                       cues=self.cues, estimate=self.estimate,
                       fidelity=self.fidelity,
                       fidelity_history=self.fidelity_history,
                       fidelity_scale=self.fidelity_scale)


def _fidelity_label(counted):
    """One honest label for an aggregate: a single basis keeps its
    name; a blend of declared and measured-history witnesses is
    labelled mixed, never dressed as plain measured."""
    bases = sorted({r.get("fidelity_basis", "declared") for r in counted
                    if r.get("estimate") is not None})
    if not bases:
        return "declared"
    return bases[0] if len(bases) == 1 else "mixed:" + "+".join(bases)


def _row_canonical_key(row):
    """The fixed rule for choosing between equal witness sets: the
    row's own content, original spellings first -- its lineage root
    key pairs as stored (computed from the source as typed, or
    inherited from the parents it names), then its normalised
    quote, source hash, source URI and evidence family, all as
    typed. The finding id is NEVER part of the key: ids are
    assigned by whoever names the finding, and a count that moved
    when ids were permuted would be arrival order wearing a name
    tag. Two rows tying on the whole key would share the claim
    and the source hash exactly as typed, and the ledger refuses
    a second row for a claim with the same source hash -- so no
    such tie can occur among admitted rows today. That refusal,
    not invisibility, is what makes the choice safe: the key
    does NOT cover a row's estimate or fidelity, and the reading
    DOES show those (rank()'s combined estimate is computed over
    the counted rows). If the ledger's duplicate refusal ever
    changed, this key would have to grow those fields before the
    tie it cannot currently produce could move a shown number.
    Fix round 2 (ruling 2, item 3): the key gains its final
    element, the digest of the RAW quote -- the ruling's witness
    tie-break ends in the raw-quote digest. It is the LAST
    element, so it decides only ties the earlier elements leave
    open, and the no-tie argument above means it cannot move a
    count that stands today."""
    return (tuple(sorted(tuple(p) for p in row["witness_root_keys"])),
            row["quote_norm"], row["source_hash"], row["source_uri"],
            row["evidence_family"], row.get("quote_digest", ""))


# Exact-search limits: a cap on eligible findings entering one
# claim's pairing (EXACT_WITNESS_CAP) and a step limit on the
# branch-and-bound within it (EXACT_SEARCH_STEP_LIMIT). The cap
# bounds the search's INPUT; the step limit bounds its WORK,
# because input size alone does not. The shape that binds is
# several findings per family where covering every family is
# almost possible but not quite: the incumbent sits one family
# short while every family stays on the table, the family bound
# never bites, and the search must exhaust the tree to prove
# the last family unreachable. That shape class (found by
# Claude at grading of the order-free joint, Dec 22, 2026) took
# 4-12 s at 40 eligible findings through the uncapped search --
# a class the cap's original timing table missed entirely (its
# ~23 ms "worst at 40" was the worst of the shapes it happened
# to generate, not of the shape space). The step limit is set
# from measured step counts in this environment: across a
# 480-instance sweep of ordinary shapes (the cap-table shapes
# included) the counts ran median ~200 steps, the binding named
# shapes (matching-shaped rows; family-by-column grids) ~2,700,
# and one sparse multi-root tail instance ~7,100; the claims
# in that sweep took tens to hundreds of steps (how step
# counts on generated shapes transfer to real claims is
# unmeasured -- see the end of this comment). The limit sits
# at 3,000, from those step counts. What a stop means,
# re-measured with the matching bound in the pruning (round-2
# grade fixes, Dec 22, 2026; 300 random claims per shape from
# this builder's generator, parameters in the measurement
# scripts kept with the build note, outside this repository):
# at 20 findings nothing stopped; at 30 findings, one root
# per finding, 1 of 300 stopped and none came up short;
# at 40 findings, one root per finding, none of 300 stopped;
# at 40 findings, one to three roots per finding, 59 of 300
# stopped (20%) and 12 (4%) came up short on families, the
# shortfall usually one family. So a stopped search is a
# normal regime at larger finding counts, not a rare tail:
# it keeps its best-found set (never worse than the canonical
# greedy's, which seeds the incumbent), never overcounts, and
# states itself inexact wherever the count is surfaced. The
# worst single search in that sweep took 0.112 s. Rates are
# shape-dependent -- the grader's own random shapes stopped
# more often before the bound (her table is in the diff
# note) -- and transfer to real claims is unmeasured.
# Past the findings cap, _fresh() falls back to the canonical
# greedy outright and states that instead. (Not copied from
# NoHardDrive's limits: a Dot finding can carry several roots
# and conflicts on quote, hash or URI, so the shape is Dot's
# own and was measured as such.)
EXACT_WITNESS_CAP = 40
EXACT_SEARCH_STEP_LIMIT = 3000


class _SearchStopped(Exception):
    """The pairing search spent its step budget: the caller
    keeps the best set found and states the reading inexact."""


def _pairing_search(axes):
    """(Indices of the counted witnesses, exact?): a set of rows
    pairwise sharing no root group and no mark group, maximising
    (distinct families, then set size), canonical by the fixed
    rule in _row_canonical_key. axes[i] is (root groups, mark
    groups, family group, canonical key). exact? is False when
    the search stopped on EXACT_SEARCH_STEP_LIMIT: the returned
    set is then the best found within the budget -- possibly
    short of the optimum, never worse than the canonical
    greedy's -- and the caller states the regime wherever the
    count is surfaced.

    What the old admission-order reading did against this
    pairing, measured on Claude's grading samples (Dec 22,
    2026): of 1,213 random sets it undercounted on 228, matched
    on 972, and overcounted on 13. Main's witness set is always
    independent, but its family tally ignores links from
    uncounted findings, so it can overcount. The mechanism: the
    old tally grouped family names over the counted findings
    only, so a bridging spelling carried by a finding the old
    pass did not count never merged the families it bridges,
    and two counted findings could tally as two families where
    the grouping over all eligible rows -- this reading's
    grouping -- sees one. This pairing is the reference; the
    old pass deviated in both directions (the same ruling as
    the gate's and NoHardDrive's best pairing, fitted to Dot's
    multi-root, three-mark conflict shape).

    The search is a branch-and-bound over the conflict graph.
    Rows are visited in canonical key order, include-branch
    before exclude-branch, and the incumbent is replaced only on
    a strict (families, size) improvement: the first set to reach
    the optimum in that order is the canonical optimum, and
    later ties are pruned unseen. The incumbent starts as the
    canonical greedy set, which is also the first leaf this
    walk would reach; seeding it changes no completed result
    (verified against the unseeded search on generated packets)
    and means a stopped search still holds a set at least as
    good as the greedy pass. The pruning bounds are three, the
    tightest wins: the distinct families still on the table; a
    greedy-colouring bound on the compatibility graph (a witness
    set is a clique there, and a proper colouring bounds any
    clique by its colour count), which caps both how many more
    witnesses the remaining rows could add and, at one new
    family per added witness, how many more families; and a
    matching bound -- each additional family needs a witness of
    its own, and that witness needs its own root group and its
    own mark group, so the gainable families inject into the
    root groups their witnesses use and, separately, into the
    mark groups; a maximum bipartite matching on each side
    bounds the gain, and the smaller matching wins. The
    matching bound sees the bottleneck the other two cannot:
    several families whose witnesses all route through a
    handful of shared roots or shared quotes. The kept
    set is therefore a function of the admitted findings'
    content alone, never of their order or ids -- a stopped
    search included, since the walk's order and the step limit
    are both fixed by content; only the stopped set's optimality
    is unproven, and the False flag says so."""
    n = len(axes)
    order = sorted(range(n), key=lambda i: axes[i][3])
    conflicts = [set() for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            if axes[a][0] & axes[b][0] or axes[a][1] & axes[b][1]:
                conflicts[a].add(b)
                conflicts[b].add(a)

    def colour_bound(avail):
        colour, placed = {}, []
        for v in avail:
            used = {colour[u] for u in placed if v not in conflicts[u]}
            c = 0
            while c in used:
                c += 1
            colour[v] = c
            placed.append(v)
        return len(set(colour.values()))

    def match_bound(avail, fams):
        """Upper bound on the NEW families the rows in avail
        could still add. Each added family needs a witness row
        of its own, and that witness needs its own root group
        AND its own mark group: witness rows are pairwise
        non-conflicting, so their root groups are pairwise
        distinct and their mark groups are pairwise distinct.
        Assigning each gainable family one root group of its
        witness is therefore an injection into the root groups
        the avail rows use -- a matching in the
        family-to-root bipartite graph -- and likewise for
        mark groups; the gain is bounded by each matching, so
        by the smaller of the two. Two families whose every
        witness routes through one shared quote contribute one
        to the mark matching, not two, however many witnesses
        each carries -- the bottleneck the colouring bound
        cannot see. A family with a witness using no root
        group is matched to a private dummy on the root side
        (it needs no root), and likewise for marks. Computed
        only when the cheaper bounds leave the node alive
        (see search())."""
        cand = {}
        for j in avail:
            f = axes[j][2]
            if f not in fams:
                cand.setdefault(f, []).append(j)
        if not cand:
            return 0

        def matching(side):
            adj = {}
            for f, js in cand.items():
                res = set()
                for j in js:
                    res |= axes[j][side]
                    if not axes[j][side]:
                        res.add(("free", f))
                adj[f] = res
            matched_to = {}

            def augment(f, seen):
                for r in adj[f]:
                    if r in seen:
                        continue
                    seen.add(r)
                    if r not in matched_to or \
                            augment(matched_to[r], seen):
                        matched_to[r] = f
                        return True
                return False

            total = 0
            for f in adj:
                if augment(f, set()):
                    total += 1
            return total

        return min(matching(0), matching(1))

    seed = _pairing_greedy(axes)
    best = [(len({axes[i][2] for i in seed}), len(seed))]
    best_set = [frozenset(seed)]
    steps = [0]

    def search(avail, chosen, fams):
        steps[0] += 1
        if steps[0] > EXACT_SEARCH_STEP_LIMIT:
            raise _SearchStopped
        # Two family bounds, the tighter wins: the distinct
        # families still on the table, and the families already
        # held plus one per witness the colouring bound says the
        # remaining rows could still add (each added witness
        # brings at most one new family). The second is the one
        # that bites on sparse conflicts -- quote-sharing pairs
        # with every family distinct leave the first bound at the
        # full pool while at most half the rows can ever count.
        cb = colour_bound(avail)
        fams_bound = min(len(fams | {axes[j][2] for j in avail}),
                         len(fams) + cb)
        if fams_bound < best[0][0]:
            return  # cannot reach the incumbent's families
        if fams_bound == best[0][0] and len(chosen) + cb <= best[0][1]:
            return  # can tie families at best, never beat size
        # Third family bound, the matching bound (match_bound):
        # families gainable from avail, each needing its own
        # unused root group and its own unused mark group. It
        # bites where the two cheaper bounds cannot see the
        # bottleneck -- several families whose witnesses all
        # route through a handful of shared roots or quotes --
        # and it is computed only here, on nodes the cheap
        # bounds left alive, because it costs more per node.
        fams_bound = min(fams_bound,
                         len(fams) + match_bound(avail, fams))
        if fams_bound < best[0][0]:
            return  # cannot reach the incumbent's families
        if fams_bound == best[0][0] and len(chosen) + cb <= best[0][1]:
            return  # can tie families at best, never beat size
        if not avail:
            if (len(fams), len(chosen)) > best[0]:
                best[0] = (len(fams), len(chosen))
                best_set[0] = frozenset(chosen)
            return
        v = avail[0]
        rest = avail[1:]
        search([u for u in rest if u not in conflicts[v]],
               chosen + [v], fams | {axes[v][2]})
        search(rest, chosen, fams)

    exact = True
    try:
        search(order, [], frozenset())
    except _SearchStopped:
        exact = False
    return [i for i in order if i in best_set[0]], exact


def _pairing_greedy(axes):
    """Canonical greedy over the eligible rows, past the exact
    cap: the rows are walked in canonical key order (listing
    order and ids discarded first), a row counting when its root
    groups and mark groups are all unspent. The result is a
    function of content alone -- but it is a greedy result: it
    can undercount the families the exact pairing would find.
    That undercount is the stated cost of the past-cap fallback,
    and _fresh() reports the fallback wherever it was used."""
    order = sorted(range(len(axes)), key=lambda i: axes[i][3])
    chosen, spent_roots, spent_marks = [], set(), set()
    for i in order:
        if axes[i][0] & spent_roots or axes[i][1] & spent_marks:
            continue
        spent_roots |= axes[i][0]
        spent_marks |= axes[i][1]
        chosen.append(i)
    return chosen


# Foldquote fix round 2 -- Dot's admission, rebuilt on Vesper
# Lumen's ruling 2 (design checker), which WITHDREW the round-1
# budget design outright: "Length is a work and storage cost.
# It is not evidentiary weight. Stateful allocation of a
# semantic quantity by arrival order is the flaw." Claude's
# re-grade of the round-1 shape (REGRADE-1) had found the
# withdrawn design's breaks: uncountable findings charged
# (break 1), a deferred contradiction unrecorded (2),
# order-dependent deferral (3), deferral bypassing the flood
# limits (4), the family ceiling reset by respelling (5), a
# future-dated finding erasing quarantine receipts (6), the
# work budget missing changed claim texts (7). The ruled shape:
#   ADMISSION PIPELINE, stages named: validate size (at
#   Finding construction: per-finding folded cap) -> guard ->
#   countability -> flood/storage quotas. Fail a stage:
#   quarantine receipt, no counted charge, teaching refusal.
#   Pass all: stored and counted-eligible immediately. Lineage
#   is readable from the proposal itself, so the countability
#   door-check runs before any assessment work: an undeclared
#   finding (parents omitted) quarantines AT THE DOOR -- receipt
#   with reason, no storage beyond the receipt -- and re-enters
#   as a new evaluation if lineage is later declared, the
#   original receipt standing beside it. A guard-failing
#   supports finding is not counted-eligible (as on main); it
#   leaves its quarantine receipt and still enters pending for
#   investigation -- the receipt is its counted charge: none.
#   COUNTED SET: a function of the eligible set, recomputed by
#   the fresh reading (_fresh), never accumulated. No length
#   budget decides counting; there is no counted-evidence cap
#   and no family ceiling. Witness per family by the canonical
#   rule (_row_canonical_key): declared lineage first, then
#   source identity, then the raw-quote digest.
#   WORK: guard assessment is budgeted per propose() call
#   (MAX_WORK_PER_PROPOSE folded chars -- the quote, plus the
#   claim text the first time THAT TEXT is assessed for the
#   claim; round 1 charged the text once per claim KEY, so
#   changed texts under one key were assessed uncharged --
#   break 7). A finding whose assessment does not fit is
#   QUEUED as pending-assessment: stored, receipted, visible
#   in claim_state() from admission, never absent -- deferral
#   of work only, never of evidence.
#   STORAGE: per-claim and per-family stored-BYTE quotas
#   (MAX_STORED_BYTES_PER_CLAIM / _PER_FAMILY -- the withdrawn
#   design's numbers, surviving as storage quotas only, per
#   the ruling). A finding whose family group or root group is
#   new to the claim is admitted ahead of bulk regardless of
#   the totals; the quotas refuse only repeat bulk, with
#   shorten-or-split teaching. Storage never decides counting.
#   FLOOD: attempts, stored findings and door receipts are
#   separately quota'd per bee (see propose()); stored findings
#   in EVERY state count against the per-bee cap, and an origin
#   finding's stored count for its claim counts against the
#   per-root cap -- no refusal path is a flood bypass.
#   RECEIPTS: one append-only, content-addressed log outside
#   claim state (_ReceiptLog). Nothing is pruned, ever; the
#   round-1 expiry prune is what let one future-dated finding
#   erase a claim's receipts (break 6).
#   SHADOW: a contradicting finding marks its claim from
#   admission -- disputed-pending in claim_state() -- by a
#   shadow receipt; the shadow leaves only via a superseding
#   receipt naming why (its admission and demotion).
MAX_WORK_PER_PROPOSE = 10000
MAX_STORED_BYTES_PER_CLAIM = 100000
MAX_STORED_BYTES_PER_FAMILY = 10000


def _finding_hash(finding):
    """A finding's content hash for receipts: sha256 of its
    identifying content (the round-1 formula, kept so a receipt
    names the same finding the same way across the rebuild)."""
    return hashlib.sha256(json.dumps(
        [finding.finding_id, finding.bee_id, finding.claim_key,
         finding.quote, finding.source_hash, finding.source_uri],
        ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


class _ReceiptLog:
    """Append-only custody for Dot's receipts, OUTSIDE claim
    state (ruling 2, item 5): content-addressed, keyed by
    receipt hash, referenced by claims, never owned by them.
    Receipts are plain JSON-shaped dicts; append() computes the
    hash over the receipt's canonical JSON and stores the
    receipt under it (an identical receipt is the same custody
    object, stored once). Supersession and tombstoning are new
    receipts naming the one they supersede; originals stay
    readable forever. There is no prune, no expiry, no delete:
    the round-1 TTL prune against a claim's latest observed_at
    is the mechanism that erased receipts, and it is gone."""

    def __init__(self):
        self._by_hash = {}
        self._by_claim = {}

    def append(self, receipt):
        payload = json.dumps(receipt, ensure_ascii=False,
                             sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        if digest not in self._by_hash:
            stored = dict(receipt)
            stored["receipt_hash"] = digest
            self._by_hash[digest] = stored
            self._by_claim.setdefault(
                receipt.get("claim_key"), []).append(digest)
        return digest

    def get(self, receipt_hash):
        stored = self._by_hash.get(receipt_hash)
        return dict(stored) if stored is not None else None

    def hashes_for(self, claim_key):
        return list(self._by_claim.get(claim_key, []))

    def for_claim(self, claim_key):
        return [dict(self._by_hash[h])
                for h in self._by_claim.get(claim_key, [])]

    def __len__(self):
        return len(self._by_hash)


class FamilyRegistry:
    """The versioned registry of canonical evidence families
    (ruling 2, item 4). Family identity FOLDS: a family's
    canonical key is its folded name (the house pair-grouping
    over _identity_keys, as roots are counted), and a display
    spelling is preserved on findings and receipts but is never
    identity. The registry records DECLARATIONS: a canonical id
    and the spellings declared as its aliases, each declaration
    bumping the version and leaving a receipt in the receipt
    log (changes receipted). A finding's family resolves through
    the registry first (a declared spelling names its canonical
    id); an undeclared spelling is its own provisional identity,
    folded. COLLISIONS: two canonical ids whose spellings fold
    into one pair-group are flagged by collisions() and merge
    conservatively for counting (the pair-grouping already
    merges them) until a re-declaration separates their
    spellings; a collision is never silently resolved -- the
    flag stands while the grouping merges."""

    def __init__(self, receipts):
        self._receipts = receipts
        self.version = 0
        self._spellings = {}     # canonical_id -> set of spellings
        self._by_spelling = {}   # spelling -> canonical_id

    def declare(self, canonical_id, spellings=()):
        canonical_id = _label(canonical_id, "canonical_id")
        declared = {_label(s, "family spelling") for s in spellings}
        declared.add(canonical_id)
        for s in declared:
            owner = self._by_spelling.get(s)
            if owner is not None and owner != canonical_id:
                raise ValueError(
                    f"family spelling {s!r} is already declared "
                    f"under {owner!r}: aliases are recorded, "
                    f"not stolen")
        self.version += 1
        entry = self._spellings.setdefault(canonical_id, set())
        entry |= declared
        for s in entry:
            self._by_spelling[s] = canonical_id
        self._receipts.append({
            "kind": "family-declared", "claim_key": None,
            "canonical_id": canonical_id,
            "spellings": sorted(entry), "version": self.version,
            "collisions": self.collisions()})
        return self.version

    def resolve(self, spelling):
        """The canonical id a spelling names, or the spelling
        itself when undeclared (its provisional identity)."""
        return self._by_spelling.get(spelling, spelling)

    def collisions(self):
        """{group name: [canonical ids]} for groups where two or
        more DECLARED ids fold together. Computed over every
        declared spelling's key pair: ids sharing a pair-group
        are in collision, and counting merges them (the grouping
        is the merge; this is the flag that names it)."""
        pair_owner = {}
        for cid, spellings in self._spellings.items():
            for s in spellings:
                pair_owner.setdefault(_identity_keys(s), set()).add(cid)
        name_of, _groups = _pair_groups(set(pair_owner))
        by_group = {}
        for pair, ids in pair_owner.items():
            by_group.setdefault(name_of[pair], set()).update(ids)
        return {g: sorted(ids) for g, ids in by_group.items()
                if len(ids) > 1}

    def snapshot(self):
        return {"version": self.version,
                "families": {cid: sorted(s)
                             for cid, s in self._spellings.items()},
                "collisions": self.collisions()}


class DotRanker:
    """The selection choke: bees propose, birds quorum-select, Dot ranks.

    Holds the only ledger writer and the Nursery. Swarm-facing surface
    is propose() + rank() + reader(); selection is bird-quorum only.
    """

    def __init__(self, ledger_path, *, birds=BIRD_ROLES, quorum=2,
                 per_bee_cap=20, per_root_cap=5, batch_cap=200,
                 nursery=None, hmac_key=None):
        if isinstance(birds, (str, bytes)) or \
                not isinstance(birds, (list, tuple)):
            raise ValueError("birds must be a list/tuple of three labels")
        birds = tuple(_label(b, "bird") for b in birds)
        if len(birds) != 3 or \
                len(_pair_groups({_identity_keys(b)
                                  for b in birds})[1]) != 3:
            raise ValueError("exactly three distinct birds (it comes in 3's)")
        self.birds = birds
        # Birds and bees are counted like roots: by key pair, either
        # key. One bird respelled is one bird, one vote.
        self._bird_pairs = {_identity_keys(b) for b in birds}
        # Quorum 1 is one bird selecting alone: refused, not a setting.
        self.quorum = _exact_int(quorum, "quorum", 2, 3)
        self.per_bee_cap = _exact_int(per_bee_cap, "per_bee_cap", 1, 100000)
        self.per_root_cap = _exact_int(per_root_cap, "per_root_cap", 1, 100000)
        self.batch_cap = _exact_int(batch_cap, "batch_cap", 1, 100000)
        self.nursery = nursery if nursery is not None else Nursery()
        self._token = hashlib.sha256(os.urandom(32)).hexdigest()
        self._writer = GradeLedgerWriter(ledger_path, self._token,
                                         hmac_key=hmac_key)
        self._pending = {}       # finding_id -> Finding
        self._admitted = {}      # finding_id -> receipt row
        # Foldquote fix round 2 (ruling 2): the round-1 budget
        # stores are GONE -- no counted-evidence charges, no
        # held set, no quarantine rows owned by claims, no
        # expiry prune. What stands instead: the receipt log,
        # the family registry, the work queue, and the flood /
        # storage accounting (which bound work and storage,
        # never counting).
        self._receipts = _ReceiptLog()
        self._families = FamilyRegistry(self._receipts)
        self._guard_cache = CharBoundedCache()  # (text, quote, relation) -> (support, kind)
        self._assessed_texts = {}    # claim_key -> {claim texts assessed}
        self._work_queue = {}        # finding_id -> (Finding, reason)
        self._attempt_counts = {}    # bee key pair -> propose() attempts
        self._door_receipts = {}     # (bee key pair, claim_key) -> door receipts minted
        self._shadows = {}           # claim_key -> {finding_id: receipt hash}
        self._stored_bytes_claim = {}    # claim_key -> stored bytes
        self._stored_bytes_family = {}   # claim_key -> {family group: bytes}
        self._stored_families = {}   # claim_key -> {family groups represented}
        self._stored_roots = {}      # claim_key -> {root groups represented}
        self._claim_root_pairs = {}  # claim_key -> root key pairs seen
        self._root_stored = {}       # (claim_key, root group) -> stored origins
        self._claim_family_pairs = {}     # claim_key -> family key pairs seen
        self._echo_seen = set()  # echo keys already admitted/pending
        self._batches = {}       # batch_id -> receipt hash or None
        # Replay guard across restart: batch ids that minted rows ride
        # in the ledger rubric; rebuild the refusal set from the chain.
        for (rubric,) in self._writer.db.execute(
                "SELECT DISTINCT rubric FROM grade_ledger"):
            if rubric and rubric.startswith("dot-choke-v1:"):
                self._batches[rubric.split(":", 1)[1]] = None
        self._bee_counts = {}
        # Admissions counted per finding, under the finding's whole
        # set of root pairs, never per group name: a respelling can
        # rename its group (alpha -> ai when the iota-subscript
        # spelling joins), and a count stored under the old name
        # restarted the per-root cap at zero (Claude's cap-restart
        # break of the v7 joint). Nor per pair: a finding derived
        # from two spellings of one root was charged twice.
        self._root_counts = {}   # frozenset of pairs -> findings
        # Every root key pair ever admitted, so a later spelling is
        # grouped against the whole pool (bridging included) when
        # its per-root cap name is computed.
        self._root_pairs_seen = set()

    def _root_names(self, pairs, pool):
        """Group names of `pairs`, grouped over pool ∪ pairs: a
        spelling that bridges two pooled roots takes the merged
        group's name, not a name of its own."""
        name_of, _ = _pair_groups(set(pool) | set(pairs))
        return {name_of[p] for p in pairs}

    def _root_group_totals(self, pairs, counts, pool):
        """{group name: admissions charged to that group} for the
        groups `pairs` fall into, grouped over pool ∪ pairs. A
        finding is charged once to each group its roots touch,
        however many of the group's spellings it carries -- and a
        group that grows by a respelling keeps every charge."""
        name_of, groups = _pair_groups(set(pool) | set(pairs))
        totals = {}
        for p in pairs:
            name = name_of[p]
            if name not in totals:
                totals[name] = sum(
                    n for charged, n in counts.items()
                    if charged & groups[name])
        return totals

    def _is_bird(self, label):
        keys = set(_identity_keys(label))
        return any(keys & set(bird) for bird in self._bird_pairs)

    def _bee_count(self, bee_id):
        """Proposals by this bee under every spelling of it."""
        pair = _identity_keys(bee_id)
        name_of, groups = _pair_groups(set(self._bee_counts) | {pair})
        return sum(self._bee_counts.get(p, 0)
                   for p in groups[name_of[pair]])

    def _attempt_count(self, bee_id):
        """propose() attempts by this bee under every spelling."""
        pair = _identity_keys(bee_id)
        name_of, groups = _pair_groups(set(self._attempt_counts) | {pair})
        return sum(self._attempt_counts.get(p, 0)
                   for p in groups[name_of[pair]])

    # -- swarm surface: propose and read, never admit --------------------
    def propose(self, finding, *, now=None):
        """A bee proposal. Born pending; ranking cannot admit it.

        Foldquote fix round 2 (Vesper Lumen's ruling 2): the
        admission pipeline, stages named -- size (validated at
        Finding construction) -> guard -> countability ->
        flood/storage quotas. Fail a stage: quarantine receipt,
        no counted charge, teaching refusal. Pass all: stored
        and counted-eligible immediately. Work is budgeted per
        call; a finding whose assessment does not fit is queued
        as pending-assessment (stored, receipted, visible in
        claim_state), never absent. `now`, when the caller
        supplies one, is the clock for the future-dating check;
        Dot keeps no clock of its own."""
        if not isinstance(finding, Finding):
            raise ValueError("propose() takes a Finding")
        finding = finding.snapshot()  # caller's object cannot rewrite it
        if now is not None and (isinstance(now, bool)
                                or not isinstance(now, (int, float))
                                or not math.isfinite(float(now))):
            raise ValueError("now must be a finite number")
        # Flood quota, attempts: every proposal that reaches the
        # door counts, whatever its outcome -- a refusal path is
        # not a flood bypass. The cap is the choke's own batch
        # bound: no bee may attempt more proposals than the
        # whole batch holds.
        bee_pair = _identity_keys(finding.bee_id)
        if self._attempt_count(finding.bee_id) >= self.batch_cap:
            raise ValueError(
                f"per-bee attempt cap {self.batch_cap} reached for "
                f"{finding.bee_id!r}: flooding is not search")
        self._attempt_counts[bee_pair] = \
            self._attempt_counts.get(bee_pair, 0) + 1
        if self._is_bird(finding.bee_id):
            raise ValueError("a bee may not wear a bird's name: "
                             "proposer and selector identities are disjoint")
        # A work-queued finding proposed again is a retry of the
        # same proposal, not a duplicate: it was stored and
        # charged once, at queueing, and is not charged again.
        retry = finding.finding_id in self._work_queue
        if retry:
            del self._work_queue[finding.finding_id]
        elif finding.finding_id in self._pending or \
                finding.finding_id in self._admitted:
            raise ValueError(f"duplicate finding {finding.finding_id!r}")
        # Derived findings may repeat their parent's quote/hash for
        # investigation; corroboration gating (root overlap) stops
        # them counting. Rootless repeats are echo, refused here.
        if not retry and not finding.parents \
                and finding.echo_keys() & self._echo_seen:
            raise ValueError("echo refused: same claim with same source "
                             "hash, quote, or source URI is one witness, "
                             "however family/source labels are relabelled")
        # Clock validation at the door, when a clock is supplied:
        # a future-dated finding quarantines ITSELF -- receipt,
        # teaching refusal -- and touches nothing else (ruling 2,
        # item 5; the round-1 erasure it answers is closed by the
        # append-only log as well: receipts are never pruned).
        if now is not None and finding.observed_at > float(now):
            self._door_quarantine(
                finding, "future-dated",
                f"observed_at {finding.observed_at} is after the "
                f"supplied time {float(now)}: a finding dated in "
                f"the future quarantines itself at the door and "
                f"touches nothing else; correct the date and "
                f"propose again")
            raise ValueError(
                f"future-dated finding {finding.finding_id!r} "
                f"quarantined: observed_at {finding.observed_at} "
                f"is after the supplied time {float(now)}")
        # Countability at the door: undeclared lineage (parents
        # omitted) mints no root and stores nothing -- quarantine
        # receipt with the reason, teaching refusal. Declared
        # later, the same finding re-enters as a new evaluation;
        # the receipt stands beside it. (REGRADE-1 break 1: the
        # round-1 shape let such findings eat a counted budget
        # they could never spend.)
        if finding.parents is None:
            self._door_quarantine(
                finding, "undeclared-lineage",
                "lineage undeclared (parents omitted): omission "
                "mints no root, so the finding can never count; "
                "declare parents=() for an origin or name parents "
                "for a copy, and propose again -- the finding "
                "re-enters as a new evaluation and this receipt "
                "stands beside it")
            raise ValueError(
                f"lineage undeclared for finding "
                f"{finding.finding_id!r}: quarantined at the door "
                f"(receipt in the log); declare parents=() for an "
                f"origin or name parents for a copy")
        # Flood quota, stored: findings in EVERY state (pending,
        # work-queued, admitted) count against the per-bee cap.
        if not retry and self._bee_count(finding.bee_id) \
                >= self.per_bee_cap:
            raise ValueError(f"per-bee cap {self.per_bee_cap} reached for "
                             f"{finding.bee_id!r}: flooding is not search")
        if len(self._pending) + len(self._work_queue) >= self.batch_cap:
            raise ValueError("pending batch full: birds must select "
                             "before more gathering is admitted")
        # An origin finding's root is its own source, known at
        # the door: its stored count for the claim counts against
        # the per-root cap (derived roots resolve at selection,
        # where the admission cap already applies).
        root_group = None
        if finding.parents == ():
            root_group = self._root_group(
                finding.claim_key, _identity_keys(finding.source_id))
            if not retry and self._root_stored.get(
                    (finding.claim_key, root_group), 0) \
                    >= self.per_root_cap:
                raise ValueError(
                    f"per-root cap {self.per_root_cap} reached for "
                    f"root {root_group!r} on claim "
                    f"{finding.claim_key!r}: one source's stored "
                    f"findings are capped in every state")
        # Work budget (the guard stage's scheduling): assessing
        # this finding costs its quote, plus the claim text the
        # first time THAT TEXT is assessed for the claim. Over
        # the per-call budget the finding is QUEUED as
        # pending-assessment -- stored, receipted, visible in
        # claim state -- not refused, and never absent from the
        # record. Once a smaller finding has absorbed the text,
        # the same finding proposed again fits and is assessed.
        quote_folded = _folded_length(finding.quote)[0]
        texts = self._assessed_texts.setdefault(finding.claim_key, set())
        text_folded = 0 if finding.claim_text in texts \
            else _folded_length(finding.claim_text)[0]
        if quote_folded + text_folded > MAX_WORK_PER_PROPOSE:
            reason = (
                f"work budget: assessing this finding costs "
                f"{quote_folded + text_folded} folded chars "
                f"(quote {quote_folded}"
                + (f", claim text {text_folded} on first "
                   f"assessment of this text" if text_folded else "")
                + f"), over {MAX_WORK_PER_PROPOSE} per propose() "
                f"call; queued as pending-assessment, not refused "
                f"-- propose a smaller finding for the claim "
                f"first, or split the quote")
            if not retry:
                self._charge_storage(finding, root_group)
                self._register_stored(finding, root_group)
            self._work_queue[finding.finding_id] = (finding, reason)
            self._receipts.append({
                "kind": "work-queued",
                "claim_key": finding.claim_key,
                "finding_id": finding.finding_id,
                "finding_hash": _finding_hash(finding),
                "reason": reason, "folded_length": quote_folded,
                "observed_at": finding.observed_at})
            if finding.relation == "contradicts":
                self._shadow(finding, "pending assessment (work queue)")
            return finding.finding_id
        # Guard stage.
        texts.add(finding.claim_text)
        support, guard_kind = self._assess(finding)
        guard_pass = guard_kind in CORROBORATING and support > 0
        if finding.relation == "supports" and not guard_pass:
            self._guard_quarantine(finding, guard_kind, support,
                                    quote_folded)
        # Flood/storage quotas for the pending store.
        if not retry:
            self._charge_storage(finding, root_group)
            self._register_stored(finding, root_group)
        self._pending[finding.finding_id] = finding
        if finding.relation == "contradicts":
            self._shadow(finding, "pending selection")
        return finding.finding_id

    def _register_stored(self, finding, root_group):
        """Bookkeeping for a finding entering a stored state
        (pending or the work queue): its echo keys are seen, its
        bee's stored count rises. Storage bytes and the
        family/root representation are charged in
        _charge_storage, which runs first."""
        self._echo_seen |= finding.echo_keys()
        bee = _identity_keys(finding.bee_id)
        self._bee_counts[bee] = self._bee_counts.get(bee, 0) + 1
        if root_group is not None:
            key = (finding.claim_key, root_group)
            self._root_stored[key] = self._root_stored.get(key, 0) + 1

    def _root_group(self, claim_key, pair):
        """The group name of a root key pair among the claim's
        roots, grouped over every root pair the claim has seen:
        a respelled root shares its group with its spellings."""
        pairs = self._claim_root_pairs.setdefault(claim_key, set())
        pairs.add(pair)
        name_of, _groups = _pair_groups(pairs)
        return name_of[pair]

    def _record_root(self, claim_key, pairs):
        """Fold admitted roots into the claim's root pool and
        representation set (a derived finding's roots are known
        only at admission; from then on they are represented for
        the storage diversity rule)."""
        pool = self._claim_root_pairs.setdefault(claim_key, set())
        pool |= set(pairs)
        name_of, _groups = _pair_groups(pool)
        self._stored_roots.setdefault(claim_key, set()).update(
            name_of[tuple(p)] for p in pairs)

    def _door_quarantine(self, finding, guard_reason, reason):
        """A door refusal's quarantine receipt (undeclared
        lineage, future-dating): the finding stores NOTHING
        beyond this receipt. Door receipts are quota'd per
        (bee, claim) at the per-bee cap -- a bee whose findings
        keep failing the door leaves at most that many receipts
        per claim; past it the refusal raises without minting."""
        key = (_identity_keys(finding.bee_id), finding.claim_key)
        if self._door_receipts.get(key, 0) >= self.per_bee_cap:
            raise ValueError(
                f"door-receipt quota {self.per_bee_cap} reached "
                f"for {finding.bee_id!r} on claim "
                f"{finding.claim_key!r}: the door has receipted "
                f"this bee's refusals; fix the proposals")
        self._door_receipts[key] = self._door_receipts.get(key, 0) + 1
        return self._receipts.append({
            "kind": "quarantine", "claim_key": finding.claim_key,
            "finding_id": finding.finding_id,
            "finding_hash": _finding_hash(finding),
            "guard_reason": guard_reason, "reason": reason,
            "support": None,
            "token_count": len(token_list(finding.quote)),
            "folded_length": _folded_length(finding.quote)[0],
            "observed_at": finding.observed_at})

    def _guard_quarantine(self, finding, guard_kind, support,
                          quote_folded):
        """The receipt a guard-failing supports finding leaves:
        its content hash, the guard's reason, its support, its
        token count and its folded length. The token count is
        deliberate -- the first evidence step of the flagged
        language-exclusion joint: a quote the support tokeniser
        cannot see (its alphabet is [a-z0-9']) yields zero
        tokens, and the receipt now says so on the record
        instead of the finding vanishing behind a guard line.
        The tokeniser itself is not changed here. The receipt
        is append-only custody in the log; it never expires and
        is never pruned (fix round 2: the round-1 TTL prune is
        what erased receipts)."""
        return self._receipts.append({
            "kind": "quarantine", "claim_key": finding.claim_key,
            "finding_id": finding.finding_id,
            "finding_hash": _finding_hash(finding),
            "guard_reason": guard_kind, "support": support,
            "token_count": len(token_list(finding.quote)),
            "folded_length": quote_folded,
            "observed_at": finding.observed_at})

    def _shadow(self, finding, queueing_reason):
        """The contradiction shadow: a stored contradicting
        finding marks its claim disputed-pending FROM ADMISSION
        (ruling 2, item 2) -- receipt carrying its stance, its
        family (display spelling and canonical key), its hash,
        the queueing reason and its review state. A finding
        that moves queues supersedes its own shadow with a new
        one naming the move; admission reviews it (see _admit).
        The shadow is a marker in the receipt log and in
        claim_state(); it changes no count and no Nursery
        status by itself."""
        active = self._shadows.setdefault(finding.claim_key, {})
        if finding.finding_id in active:
            self._receipts.append({
                "kind": "shadow-superseded",
                "claim_key": finding.claim_key,
                "finding_id": finding.finding_id,
                "supersedes": active[finding.finding_id],
                "reason": f"finding moved: now {queueing_reason}"})
        effective = self._families.resolve(finding.evidence_family)
        digest = self._receipts.append({
            "kind": "contradiction-shadow",
            "claim_key": finding.claim_key,
            "finding_id": finding.finding_id,
            "finding_hash": _finding_hash(finding),
            "stance": finding.relation,
            "family": finding.evidence_family,
            "family_key": _identity(effective),
            "queueing_reason": queueing_reason,
            "review_state": "unreviewed",
            "observed_at": finding.observed_at})
        active[finding.finding_id] = digest
        return digest

    def _charge_storage(self, finding, root_group):
        """The storage stage: charge the finding's stored bytes
        against the per-claim and per-family stored-byte
        quotas, or refuse with teaching. DIVERSITY FIRST: a
        finding whose family group is new to the claim, or
        whose root group is new to the claim, is admitted ahead
        of bulk regardless of the totals -- the quotas bind
        repetition, never diversity, and never counting. The
        refusal names the bound, the standing totals, this
        finding's size, and the way out (shorten or split)."""
        size = len(finding.quote.encode("utf-8")) \
            + len(finding.claim_text.encode("utf-8"))
        claim_key = finding.claim_key
        group = self._family_group(claim_key, finding.evidence_family)
        fams = self._stored_families.setdefault(claim_key, set())
        roots = self._stored_roots.setdefault(claim_key, set())
        exempt = group not in fams \
            or (root_group is not None and root_group not in roots)
        claim_total = self._stored_bytes_claim.get(claim_key, 0)
        fam_totals = self._stored_bytes_family.setdefault(claim_key, {})
        family_total = fam_totals.get(group, 0)
        if not exempt:
            if claim_total + size > MAX_STORED_BYTES_PER_CLAIM:
                raise ValueError(
                    f"storage refusal: the claim's stored total "
                    f"stands at {claim_total} bytes and this "
                    f"finding's {size} bytes would bring it to "
                    f"{claim_total + size}, over the limit of "
                    f"{MAX_STORED_BYTES_PER_CLAIM} stored bytes "
                    f"per claim; bound hit: per-claim stored-byte "
                    f"quota"
                    + _expanding_phrase(finding.quote) +
                    f"; shorten the quote or split it across "
                    f"separate findings -- a finding from a new "
                    f"family or a new root is admitted ahead of "
                    f"bulk regardless of the totals")
            if family_total + size > MAX_STORED_BYTES_PER_FAMILY:
                raise ValueError(
                    f"storage refusal: family {group!r} already "
                    f"holds {family_total} stored bytes on this "
                    f"claim and this finding's {size} bytes would "
                    f"bring it to {family_total + size}, over "
                    f"the limit of {MAX_STORED_BYTES_PER_FAMILY} "
                    f"stored bytes per family; bound hit: "
                    f"per-family stored-byte quota"
                    + _expanding_phrase(finding.quote) +
                    f"; shorten the quote or split it across "
                    f"separate findings -- a finding from a new "
                    f"family or a new root is admitted ahead of "
                    f"bulk regardless of the totals")
        self._stored_bytes_claim[claim_key] = claim_total + size
        fam_totals[group] = family_total + size
        fams.add(group)
        if root_group is not None:
            roots.add(root_group)
        return size

    def _family_group(self, claim_key, family):
        """The group name of a family label among the claim's
        families, grouped by key pair as the fresh reading groups
        them: a respelled family shares its group with its other
        spellings. The label is grouped under BOTH its own key
        pair and its registry-resolved canonical id's pair, with
        a bridge pair joining the two: declared aliases of one
        canonical id merge, AND spellings that fold together
        merge even when the registry has (in collision) assigned
        them distinct canonical ids -- collisions merge
        conservatively for counting (ruling 2, item 4), the
        registry's flag names the collision, and no declaration
        can split what the fold joins."""
        raw = _identity_keys(family)
        resolved = _identity_keys(self._families.resolve(family))
        pairs = self._claim_family_pairs.setdefault(claim_key, set())
        pairs.add(raw)
        pairs.add(resolved)
        pairs.add((raw[0], resolved[0]))
        name_of, _groups = _pair_groups(pairs)
        return name_of[raw]

    def reader(self):
        """Keyless ledger reader for Dot/birds: counts, never minting."""
        return self._writer.reader()

    def pending(self):
        return sorted(self._pending)

    def pending_assessment(self):
        """Findings queued for assessment under the work bound:
        stored, receipted, visible -- pending assessment, not
        absent (ruling 2, item 1)."""
        return sorted(self._work_queue)

    def pending_assessment_reason(self, finding_id):
        entry = self._work_queue.get(finding_id)
        return entry[1] if entry else None

    def deferred(self):
        """Back-compat alias for pending_assessment(): the
        round-1 name for the work queue. A queued finding is
        pending assessment, never an evidence deferral -- the
        round-1 deferral of evidence is withdrawn (ruling 2)."""
        return self.pending_assessment()

    def deferred_reason(self, finding_id):
        return self.pending_assessment_reason(finding_id)

    def quarantine(self, claim_key):
        """The claim's quarantine receipts, from the append-only
        log: guard failures, door refusals (undeclared lineage,
        future-dating). Receipts never expire and are never
        pruned; each carries its receipt_hash."""
        return [r for r in self._receipts.for_claim(claim_key)
                if r.get("kind") == "quarantine"]

    def receipts(self, claim_key=None):
        """Receipts from the append-only log: every kind for one
        claim, or the whole log when no claim is named."""
        if claim_key is None:
            return [self._receipts.get(h)
                    for h in list(self._receipts._by_hash)]
        return self._receipts.for_claim(claim_key)

    def receipt(self, receipt_hash):
        """One receipt by its content hash, or None."""
        return self._receipts.get(receipt_hash)

    def claim_state(self, claim_key):
        """The claim's visible state, assembled from the stores
        and the receipt log: its Nursery status, whether a
        contradiction shadow marks it disputed-pending, the
        active shadows, its pending and pending-assessment
        findings, and its receipt hashes. A queued contradiction
        is visible HERE from admission -- never absent."""
        active = self._shadows.get(claim_key, {})
        return {
            "claim_key": claim_key,
            "nursery_status": self.nursery.associations.get(claim_key),
            "disputed_pending": bool(active),
            "shadows": sorted(active.values()),
            "pending": sorted(fid for fid, f in self._pending.items()
                              if f.claim_key == claim_key),
            "pending_assessment": sorted(
                fid for fid, (f, _r) in self._work_queue.items()
                if f.claim_key == claim_key),
            "receipts": self._receipts.hashes_for(claim_key),
        }

    def declare_family(self, canonical_id, spellings=()):
        """Declare a canonical family id and its spellings in
        the versioned registry (receipted; see FamilyRegistry).
        Returns the registry version after the declaration."""
        return self._families.declare(canonical_id, spellings)

    def family_registry(self):
        """A snapshot of the family registry: version, canonical
        families with their declared spellings, and the fold
        collisions currently flagged (never silently resolved)."""
        return self._families.snapshot()

    def _assess(self, finding):
        """The guard's verdict on a finding's content, cached per
        (claim text, quote, relation): a repeat assessment of the
        same content never re-pays the guard (Vesper Lumen's Q2
        ruling: guard results cached per finding). The cache is
        a CharBoundedCache (fix round 2, REGRADE-1 break 4): its
        total cached size is bounded in characters, however the
        findings are shaped."""
        key = (finding.claim_text, finding.quote, finding.relation)
        hit = self._guard_cache.get(key)
        if hit is None:
            hit = support_assessment(finding.claim_text, finding.quote)
            self._guard_cache.put(key, hit)
        return hit

    def _guard_ok(self, finding):
        """Guard + relation only, ignoring root overlap: whether a
        finding is witness-shaped at all. A bridging finding fails
        the root test precisely because it merges two witnesses;
        its spelling must still join the grouping universe, or the
        merge it proves would be lost."""
        support, guard_kind = self._assess(finding)
        return guard_kind in CORROBORATING and support > 0 \
            and finding.relation == "supports"

    def _witnesses(self, claim_key, extra=()):
        """ADMISSION-PATH ONLY (used by _corroborates to decide a
        new finding's admission-time flag): counted corroboration
        witnesses for a claim, in admission order: a finding counts
        only if it corroborates, its roots are
        disjoint from every counted witness, and its quote/hash/URI
        are new. Copies and relabels add no family. Root disjointness
        is dual-key (v7): roots are key pairs grouped over the union
        of counted and candidate pairs, so a spelling sharing either
        key with a counted root -- or bridging two of them -- is the
        same source, never a second witness. The reading path
        (corroboration(), rank()) does NOT use this: it recomputes
        fresh in _fresh(), because this pass's reliance on the
        stored flag and on admission order is exactly the order
        dependence the fresh reading removes. Admission behaviour
        here is unchanged from before the fresh reading existed."""
        # Grouping runs over ALL witness-shaped rows' pairs first
        # (guard-passing supports, counted or not): a bridging row
        # admitted later merges roots counted before it, so the
        # witness partition is order-independent -- the first row
        # of each group counts, later rows of the merged group do
        # not, whichever spelling arrived first.
        rows = [r for r in self._admitted.values()
                if r["claim_key"] == claim_key] + list(extra)
        universe, all_marks = set(), set()
        for row in rows:
            if row.get("guard_ok", row.get("corroborates")):
                universe |= {tuple(p) for p in row["witness_root_keys"]}
                all_marks |= _marks_of(row)
        name_of, _ = _pair_groups(universe)
        mark_of, _ = _pair_groups(all_marks)
        counted, groups_seen, marks = [], set(), set()
        for row in rows:
            if not row.get("corroborates"):
                continue
            pairs = {tuple(p) for p in row["witness_root_keys"]}
            mark = {mark_of[m] for m in _marks_of(row)}
            if {name_of[p] for p in pairs} & groups_seen \
                    or mark & marks:
                continue
            counted.append(row)
            groups_seen |= {name_of[p] for p in pairs}
            marks |= mark
        return counted

    def _fresh(self, claim_key):
        """The fresh reading: (counted witness rows in canonical
        order, exact?, distinct family groups among the counted)
        for a claim, computed from the admitted findings themselves. Eligibility is content alone -- a row
        counts as witness-shaped iff its stored guard verdict
        passes (guard_ok is a pure function of the finding's claim
        text and quote, decided by the guard, not by neighbours);
        the admission-time corroborates flag is never consulted,
        because it was decided against whatever was admitted
        before it and so carries arrival order inside it. Root,
        mark and family grouping runs over ALL eligible rows,
        counted or not, exactly as the admission path groups its
        universe: a bridging row merges groups whether or not it
        ends up counted, so the partition is a property of the
        admitted set, not of the order it arrived in. The counted
        set is the best pairing over that partition (see
        _pairing_search): exact at or under EXACT_WITNESS_CAP
        eligible rows when the search completes within
        EXACT_SEARCH_STEP_LIMIT steps, best-found (and stated)
        when the search stops on the step limit, canonical-greedy
        past the findings cap; the second return value says
        which, so no reader mistakes an inexact count for an
        exact one. The rows come back in canonical
        key order, so a reader summing their estimates sums the
        same values in the same order whatever order they were
        admitted in -- bit-identical aggregates for identical
        admitted sets."""
        rows = [r for r in self._admitted.values()
                if r["claim_key"] == claim_key and r.get("guard_ok")]
        if not rows:
            return [], True, 0
        universe, all_marks, fam_pairs = set(), set(), set()
        for row in rows:
            universe |= {tuple(p) for p in row["witness_root_keys"]}
            all_marks |= _marks_of(row)
            raw = _identity_keys(row["evidence_family"])
            resolved = _identity_keys(
                self._families.resolve(row["evidence_family"]))
            fam_pairs.add(raw)
            fam_pairs.add(resolved)
            fam_pairs.add((raw[0], resolved[0]))
        name_of, _ = _pair_groups(universe)
        mark_of, _ = _pair_groups(all_marks)
        fam_of, _ = _pair_groups(fam_pairs)
        axes = []
        for row in rows:
            axes.append((
                frozenset(name_of[tuple(p)]
                          for p in row["witness_root_keys"]),
                frozenset(mark_of[m] for m in _marks_of(row)),
                fam_of[_identity_keys(row["evidence_family"])],
                _row_canonical_key(row)))
        if len(rows) <= EXACT_WITNESS_CAP:
            chosen, exact = _pairing_search(axes)
        else:
            chosen, exact = _pairing_greedy(axes), False
        counted = [rows[i] for i in chosen]
        # Families counted in the same grouping the search used
        # (over every eligible row): a bridging spelling in an
        # uncounted row still merges the groups it bridges, here
        # as in the root partition -- recounting over the counted
        # rows alone would split them again and disagree with
        # the pairing that chose the set.
        families = len({axes[i][2] for i in chosen})
        return counted, exact, families

    def _fresh_witnesses(self, claim_key):
        """Counted witness rows under the fresh reading, in
        canonical order (see _fresh)."""
        return self._fresh(claim_key)[0]

    def corroboration(self, claim_key):
        """Distinct families among counted witnesses (not raw ledger),
        a family being one under any spelling sharing either key.
        Counted under the fresh reading (see _fresh): the same
        admitted findings give the same count in every arrival
        order, batch split and finding-id naming. Whether this
        count is the exact pairing or a stated fallback (past-cap
        greedy, or the best set a step-limited search had found
        when it stopped) is stated by corroboration_exact()."""
        return self._fresh(claim_key)[2]

    def corroboration_exact(self, claim_key):
        """Whether corroboration()'s count for a claim is the
        exact best pairing (True) or a stated fallback (False):
        the past-cap canonical greedy, or a search stopped on
        EXACT_SEARCH_STEP_LIMIT keeping its best-found set.
        Every surface that shows the count states this beside
        it -- rank() rows and admission receipt rows carry it as
        their corroboration_exact field, and this accessor
        states it for the bare corroboration() count, so no
        surface gives a bare number whose regime is unstated."""
        return self._fresh(claim_key)[1]

    def _roots_of(self, finding, nursery):
        """The finding's roots as (bare, full) key PAIRS, both keys
        always: an origin finding's pair is computed from its source
        as TYPED; a derived finding inherits the pairs the Nursery
        stored for its parents. The v6 fault was comparing the typed
        string on one side with the Nursery's folded label on the
        other; pairs on both sides close it."""
        roots = set()
        for parent in finding.parents:
            roots |= nursery.observations[parent].roots
        if not finding.parents:
            roots = {_identity_keys(finding.source_id)}
        return roots

    def _corroborates(self, finding, roots, extra=()):
        support, guard_kind = self._assess(finding)
        if not (guard_kind in CORROBORATING and support > 0
                and finding.relation == "supports"):
            return False
        counted = self._witnesses(finding.claim_key, extra)
        pairs_seen = set()
        marks = set()
        for row in counted:
            pairs_seen |= {tuple(p) for p in row["witness_root_keys"]}
            marks |= _marks_of(row)
        name_of, _ = _pair_groups(pairs_seen | set(roots))
        if {name_of[p] for p in roots} \
                & {name_of[p] for p in pairs_seen}:
            return False  # copy / shared lineage: investigation only
        own = _marks_of({"quote_norm": _norm_text(finding.quote),
                         "source_hash": finding.source_hash,
                         "source_uri": finding.source_uri})
        mark_of, _ = _pair_groups(marks | own)
        if {mark_of[m] for m in own} & {mark_of[m] for m in marks}:
            return False  # echo wearing new labels
        return True

    # -- the choke: bird quorum selection --------------------------------
    def select(self, batch_id, votes, *, now=0.0):
        """Birds select pending findings into Nursery + ledger.

        votes: {finding_id: [bird, ...]}. A finding is admitted only
        with >= quorum (>= 2) distinct birds, none of them its
        proposing bee. The whole batch is preflighted before any
        admission: a bad batch admits nothing and does not consume
        its batch id (atomic choke, no partial minting). Guard and
        lineage decide what admission means: corroborating support
        from a disjoint-root witness may corroborate; anything else
        is investigation/disputed only. Returns a canonical receipt;
        replaying batch_id is refused.
        """
        batch_id = _label(batch_id, "batch_id")
        if isinstance(now, bool) or not isinstance(now, (int, float)) or \
                not math.isfinite(float(now)):
            raise ValueError("now must be a finite number")
        if batch_id in self._batches:
            raise ValueError(f"batch {batch_id!r} already selected: "
                             "replay refused")
        if not isinstance(votes, dict) or not votes:
            raise ValueError("votes must be a non-empty dict")
        if len(votes) > self.batch_cap:
            raise ValueError("batch exceeds batch_cap")
        plan = []
        for finding_id in sorted(votes, key=lambda v: str(v)):
            if not isinstance(finding_id, str):
                raise ValueError("finding_id keys must be labels")
            finding = self._pending.get(finding_id)
            if finding is None:
                raise ValueError(f"unknown or already-admitted finding "
                                 f"{finding_id!r}")
            voters = votes[finding_id]
            if not isinstance(voters, (list, tuple)):
                raise ValueError("voters must be a list of birds")
            voters = [_label(v, "bird") for v in voters]
            # Grouped with the birds themselves, so two spellings of
            # one bird that share no key with each other are caught.
            bird_of, _ = _pair_groups(
                self._bird_pairs | {_identity_keys(v) for v in voters})
            voter_ids = [bird_of[_identity_keys(v)] for v in voters]
            if len(set(voter_ids)) != len(voter_ids):
                raise ValueError("duplicate bird vote: one bird, one vote")
            unknown = [v for v in voters if not self._is_bird(v)]
            if unknown:
                raise ValueError(f"not birds: {unknown!r} -- bees propose, "
                                 "only the three birds select")
            bee_keys = set(_identity_keys(finding.bee_id))
            if any(bee_keys & set(_identity_keys(v)) for v in voters):
                raise ValueError("a proposer cannot vote on its own "
                                 "finding: no self-selection through "
                                 "the choke")
            for parent in finding.parents or ():
                if parent not in self.nursery.observations:
                    raise ValueError(
                        f"parent {parent!r} not admitted yet: derived "
                        "findings wait for their lineage to enter")
            assoc = self.nursery.associations.get(finding.claim_key)
            if assoc is not None and assoc.status == "superseded":
                raise ValueError(
                    f"{finding.claim_key!r} superseded by "
                    f"{assoc.superseded_by!r}: select the canonical head")
            plan.append((finding, sorted(voters, key=_identity)))
        # Preflight the whole batch in admission order on a deep copy:
        # caps, echo witnesses, ledger duplicates, Nursery validity.
        # Any failure here admits nothing.
        # Bee stop signal: a contradicts finding in this batch with
        # >=1 bird vote holds supports admissions for that claim in
        # this batch (dissent with teeth, preserved pending, never
        # deleted). Contradiction itself still admits/demotes.
        # Stop symmetry: a stop signal needs the same bird quorum as
        # admission -- one vote dissents, it does not hold the batch.
        stop_claims = {_identity(f.claim_key) for f, v in plan
                       if f.relation == "contradicts" and len(v) >= self.quorum
                       and f.parents is not None}
        sim_nursery = copy.deepcopy(self.nursery)
        sim_root_counts = dict(self._root_counts)
        sim_pool = set(self._root_pairs_seen)
        sim_rows, sim_ledger_keys = [], set()
        decisions = []
        for finding, voters in plan:
            if len(voters) < self.quorum:
                decisions.append(("short", finding, voters, None))
                continue
            if finding.parents is None:
                decisions.append(("lineage", finding, voters, None))
                continue
            if finding.relation == "supports" and \
                    _identity(finding.claim_key) in stop_claims:
                decisions.append(("stop", finding, voters, None))
                continue
            roots = self._roots_of(finding, sim_nursery)
            root_names = self._root_names(roots, sim_pool)
            group_totals = self._root_group_totals(
                roots, sim_root_counts, sim_pool)
            capped = [n for n in sorted(group_totals)
                      if group_totals[n] >= self.per_root_cap]
            if capped:
                decisions.append(("capped", finding, voters, capped[0]))
                continue
            ledger_keys = {(_identity(finding.claim_key), k)
                           for k in _identity_keys(finding.source_hash)}
            dup = self._writer.db.execute(
                "SELECT 1 FROM grade_ledger WHERE claim_id=? "
                "AND source_hash=?", (finding.claim_key,
                                      finding.source_hash)).fetchone()
            if dup or ledger_keys & sim_ledger_keys:
                raise ValueError(
                    "duplicate in ledger: same claim and source hash "
                    "already minted, however relabelled or re-voted")
            sim_ledger_keys |= ledger_keys
            corroborates = self._corroborates(finding, roots, sim_rows)
            sim_nursery.observe(
                finding.finding_id, finding.claim_key, finding.quote,
                finding.source_id, parents=finding.parents,
                observed_at=finding.observed_at, vector=finding.vector,
                cues=finding.cues)
            if finding.relation == "contradicts":
                sim_nursery.contradict(
                    finding.claim_key, f"contra-{finding.finding_id}",
                    f"bee {finding.bee_id} via {finding.source_uri}",
                    source_id=finding.source_id)
            charged = frozenset(roots)
            sim_root_counts[charged] = sim_root_counts.get(charged, 0) + 1
            sim_pool |= roots
            sim_rows.append({
                "claim_key": finding.claim_key,
                "corroborates": corroborates,
                "guard_ok": self._guard_ok(finding),
                "witness_roots": sorted(root_names),
                "witness_root_keys": [list(p) for p in sorted(roots)],
                "evidence_family": finding.evidence_family,
                "quote_norm": _norm_text(finding.quote),
                "source_hash": finding.source_hash,
                "source_uri": finding.source_uri,
                "relation": finding.relation, "estimate": finding.estimate,
                "fidelity": finding.fidelity,
                "fidelity_basis": finding.fidelity_basis,
                "fidelity_n": finding.fidelity_n})
            decisions.append(("admit", finding, voters, corroborates))
        rows = []
        for kind, finding, voters, info in decisions:
            if kind == "short":
                rows.append({"finding_id": finding.finding_id,
                             "admitted": False, "voters": voters,
                             "reason": f"quorum {len(voters)} < "
                                       f"{self.quorum}"})
            elif kind == "lineage":
                rows.append({"finding_id": finding.finding_id,
                             "admitted": False, "voters": voters,
                             "reason": "lineage undeclared (parents omitted): held pending, omission mints no root; declare parents=() for an origin or name parents for a copy"})
            elif kind == "stop":
                rows.append({"finding_id": finding.finding_id,
                             "admitted": False, "voters": voters,
                             "reason": "stop signal: dissent in batch "
                                       "holds commitment (bee quorum)"})
            elif kind == "capped":
                rows.append({"finding_id": finding.finding_id,
                             "admitted": False, "voters": voters,
                             "reason": f"per-root cap {self.per_root_cap} "
                                       f"reached for {info!r}"})
            else:
                rows.append(self._admit(finding, voters, info,
                                        batch_id=batch_id, now=now))
        receipt = {"batch_id": batch_id, "rows": rows}
        receipt["receipt_hash"] = hashlib.sha256(json.dumps(
            receipt, sort_keys=True).encode()).hexdigest()
        self._batches[batch_id] = receipt["receipt_hash"]
        return receipt

    def _admit(self, finding, voters, corroborates, *, batch_id, now):
        roots = self._roots_of(finding, self.nursery)
        # Nursery first: born quarantined, always. Preflight has
        # already proven this admission on a deep copy.
        self.nursery.observe(
            finding.finding_id, finding.claim_key, finding.quote,
            finding.source_id, parents=finding.parents,
            observed_at=finding.observed_at, vector=finding.vector,
            cues=finding.cues)
        if finding.relation == "contradicts":
            self.nursery.contradict(
                finding.claim_key, f"contra-{finding.finding_id}",
                f"bee {finding.bee_id} via {finding.source_uri}",
                source_id=finding.source_id)
            # The shadow is REVIEWED by this admission: a
            # superseding receipt names the batch that reviewed
            # it, and the claim's disputed-pending mark clears
            # for this finding. The shadow receipt itself stays
            # in the log (append-only; ruling 2, item 2).
            active = self._shadows.get(finding.claim_key, {})
            if finding.finding_id in active:
                self._receipts.append({
                    "kind": "shadow-reviewed",
                    "claim_key": finding.claim_key,
                    "finding_id": finding.finding_id,
                    "supersedes": active.pop(finding.finding_id),
                    "reason": f"admitted by batch {batch_id}: the "
                              f"contradiction is now on the "
                              f"Nursery's disputed record"})
        verdict = finding.verdict
        if verdict == "proven":
            # verdict cap (Qwen 6f final grade): proven is not
            # bee/bird-mintable through Dot, corroborating or not
            verdict = ("working-but-certified" if corroborates
                       else "disputed")
        elif not corroborates and verdict == "working-but-certified":
            verdict = "disputed"  # guard/lineage-gated: investigation
        entry = self._writer.append(
            self._token, ts=f"t{now}", claim_id=finding.claim_key,
            claim_text=finding.claim_text, source_uri=finding.source_uri,
            source_hash=finding.source_hash,
            evidence_family=finding.evidence_family,
            grader=",".join(voters), rubric=f"dot-choke-v1:{batch_id}",
            verdict=verdict, quote=finding.quote,
            relation=finding.relation)
        root_names = self._root_names(roots, self._root_pairs_seen)
        charged = frozenset(roots)
        self._root_counts[charged] = self._root_counts.get(charged, 0) + 1
        self._root_pairs_seen |= roots
        self._record_root(finding.claim_key, roots)
        del self._pending[finding.finding_id]
        row = {"finding_id": finding.finding_id, "admitted": True,
               "claim_key": finding.claim_key, "voters": voters,
               "support": entry["support"],
               "guard_kind": entry["guard_kind"],
               "verdict": entry["verdict"],
               "corroborates": corroborates,
               "guard_ok": self._guard_ok(finding),
               "evidence_family": finding.evidence_family,
               "witness_roots": sorted(root_names),
               "witness_root_keys": [list(p) for p in sorted(roots)],
               "quote_norm": _norm_text(finding.quote),
               "quote_digest": hashlib.sha256(
                   finding.quote.encode("utf-8")).hexdigest(),
               "source_hash": finding.source_hash,
               "source_uri": finding.source_uri, "relation": finding.relation,
               "estimate": finding.estimate, "fidelity": finding.fidelity,
               "fidelity_basis": finding.fidelity_basis,
               "fidelity_n": finding.fidelity_n,
               "nursery_status": self.nursery.status(finding.claim_key),
               "roots": sorted(self.nursery.roots_for(finding.claim_key))}
        self._admitted[finding.finding_id] = row
        _counted, _exact, _families = self._fresh(finding.claim_key)
        row["corroboration"] = _families
        row["corroboration_exact"] = _exact
        return row

    def promote(self, claim_key):
        """Nursery provenance gate alone. Ranking never calls this."""
        return self.nursery.promote(_label(claim_key, "claim_key"))

    # -- Dot ranking: read-only salience, decomposition visible ----------
    def rank(self, cue_elements=(), *, now=0.0, seed_claims=(), limit=None):
        """Rank admitted claims for inspection. Mutates nothing.

        Score = corroboration families + lineage roots + ACT-R/diffusion
        salience, each term shown. Disputed claims keep a floor slot:
        if any disputed claim exists it appears in the returned list
        even past the limit, because dissent buried by heat is the
        funnel this joint refuses.
        """
        if limit is not None:
            limit = _exact_int(limit, "limit", 1, 100000)
        if isinstance(now, bool) or not isinstance(now, (int, float)) or \
                not math.isfinite(float(now)):
            raise ValueError("now must be a finite number")
        nursery_rows = {r["claim_key"]: r for r in self.nursery.rank(
            cue_elements, now=now, seed_claims=seed_claims)} \
            if self.nursery.associations else {}
        rows = []
        for key, nrow in nursery_rows.items():
            families = self.corroboration(key)  # Dot-gated, not raw ledger
            roots = len(self.nursery.roots_for(key))
            salience = nrow["score"]
            # The witness set is the fresh reading (see _fresh),
            # in canonical order: quorum and the combined estimate
            # are computed over the same set, summed in the same
            # order, whatever order the findings arrived in. The
            # Nursery's status is read, never derived from the
            # count -- promotion is the provenance gate's alone,
            # and a hot fresh count raises nothing here.
            counted, reading_exact, _ = self._fresh(key)
            # Stops counted by distinct root GROUP (dual-key), like
            # supporters are gated by disjoint roots -- copies and
            # respellings cannot flood dissent.
            stop_pairs = {tuple(p) for r in self._admitted.values()
                          if r["claim_key"] == key
                          and r.get("relation") == "contradicts"
                          for p in r.get("witness_root_keys", [])}
            stops = len(_pair_groups(stop_pairs)[1]) if stop_pairs else 0
            ballast = sum(1 for r in counted if r.get("estimate") is None)
            rows.append({
                "claim_key": key, "status": nrow["status"],
                "disputed_pending": bool(self._shadows.get(key)),
                "quorum": (dict(quorum_sensing(len(counted), stops),
                                state="held-by-stop")
                           if nrow["status"] == "disputed"
                           else quorum_sensing(len(counted), stops)),
                "many_wrongs": dict(many_wrongs(
                    [(r["estimate"], r.get("fidelity", 0.5))
                     for r in counted if r.get("estimate") is not None],
                    ballast=ballast),
                    fidelity_basis=_fidelity_label(counted),
                    fidelity_basis_detail=sorted(
                        {r.get("fidelity_basis", "declared")
                         for r in counted
                         if r.get("estimate") is not None}),
                    fidelity_n=sum(r.get("fidelity_n", 0) for r in counted
                                   if r.get("estimate") is not None)),
                "corroboration_families": families,
                "corroboration_exact": reading_exact,
                "roots": roots,
                "actr": nrow["actr"], "diffusion": nrow["diffusion"],
                "score": families + roots + salience,
                "truth": "refused: ranking is salience, not truth",
            })
        rows.sort(key=lambda r: (-r["score"], r["claim_key"]))
        if limit is None or len(rows) <= limit:
            return rows
        head, tail = rows[:limit], rows[limit:]
        if not any(r["status"] == "disputed" for r in head):
            dissent = next((r for r in tail if r["status"] == "disputed"),
                           None)
            if dissent is not None:
                head = head + [dissent]  # dissent floor slot
        return head

    def verify(self):
        return {"chain": self._writer.verify_chain(),
                "batches": dict(self._batches),
                "admitted": len(self._admitted),
                "pending": len(self._pending)}


def _finding(fid, bee, claim="sky", text="The sky is blue",
             quote="The sky is blue on clear days", family="weather",
             source="plant-a", parents=(), relation="supports",
             verdict="working-but-certified", vector=(1.0, 0.0),
             cues=("sky",), at=1.0):
    return Finding(fid, bee, claim, text, quote, f"plant://{fid}",
                   f"hash-{fid}", family, source, parents=parents,
                   relation=relation, verdict=verdict, observed_at=at,
                   vector=vector, cues=cues)


def self_test():
    with tempfile.TemporaryDirectory() as td:
        dot = DotRanker(str(Path(td) / "g.db"))
        dot.propose(_finding("f1", "bee-1"))
        # bee cannot select; quorum of birds required
        for i, bad in enumerate(({"f1": ["bee-1", "gather"]},
                                 {"f1": ["gather", "gather"]})):
            try:
                dot.select(f"bad{i}", bad); assert False, bad
            except ValueError:
                pass
        short = dot.select("short", {"f1": ["gather"]})
        assert short["rows"][0]["admitted"] is False  # quorum not met
        receipt = dot.select("b1", {"f1": ["gather", "sift"]})
        row = receipt["rows"][0]
        assert row["admitted"] and row["corroborates"]
        assert row["nursery_status"] == "quarantine"  # born quarantined
        try:
            dot.select("b1", {"f1": ["gather", "sift"]}); assert False
        except ValueError:
            pass  # replay refused
        print("choke quorum/quarantine/replay PASS")
        # echo collapse + hot ranking promotes nothing
        echo = _finding("f2", "bee-2", family="satellite",
                        source="sat-a")
        echo = Finding(echo.finding_id, echo.bee_id, echo.claim_key,
                       echo.claim_text, echo.quote, echo.source_uri,
                       "hash-f1", echo.evidence_family, echo.source_id,
                       parents=(), vector=echo.vector, cues=echo.cues)
        try:
            dot.propose(echo); assert False
        except ValueError:
            pass
        rows = dot.rank(("sky",), now=2.0)
        assert rows and rows[0]["status"] == "quarantine"
        assert dot.nursery.status("sky") == "quarantine"
        print("echo collapse, ranking promotes nothing PASS")
    print("dot_ranking self-test ALL PASS")


if __name__ == "__main__":
    self_test()
