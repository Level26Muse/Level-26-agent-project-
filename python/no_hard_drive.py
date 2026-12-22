#!/usr/bin/env python3
"""No-hard-drive joint (Patrick, Dec 18, 2026 night).

Patrick's shape, in his words in substance: he has no hard drive and
cannot store memory or truth; he has to search information and decide
what is true to the best of his ability. That is how the machine
should work or think.

So this joint stores NO truth and NO conclusion cache:

  search  -> every decide() call searches afresh through an injected
             searcher (the bees). A second ask searches again; if the
             sources changed, the decision can change. Nothing here
             answers from yesterday.
  decide  -> grade each fresh quote with grade_ledger's guards.
             Decide only on asserted (not hedged) support from >=2
             independent evidence families, and even then the drawer
             caps at working-but-certified -- never proven, because a
             search result is not territory. Independence is counted,
             not assumed from labels alone: the same normalised quote
             under two family labels, the same source id, or a
             case-variant family label is one witness, not two.
             The count is a best pairing: an id/quote-
             independent set maximising the family count, then
             the source count, chosen canonically by the fixed
             source rule (original id, quote, family), so the
             decision never depends on the order the searcher
             happened to return (keeper's ruling, Dec 22, 2026).
             The pairing search is exact up to a measured cap
             on candidates (EXACT_PAIRING_CAP); past it, a
             canonical-greedy fallback lists the families --
             marked possibly incomplete in the receipt -- while
             the default two-family decision stays exact by a
             pair check, seeded into the greedy pass so receipt
             and decision agree.
             Source ids and family labels are canonicalised with the
             house fold (NFKD, Cf/Mn format and combining characters
             removed, the ø/æ/œ/ß/đ/ł/þ/ð fold, casefold, whitespace
             collapsed -- the Nursery's _label shape), so "a", "a "
             and "A" are one source, not three. Each label carries
             two keys, with a Greek iota subscript dropped and
             written out in full; a match on either is the same
             source, so ᾳ, α and ΑΙ cannot mint two. An empty or
             whitespace-only family label is no family at all: a
             source carrying one is recorded but never counts as a
             supporting witness (Gemini Dec 21, 2026 secondary
             breaks, verified repo-live: all three id spellings and
             the empty family decided pre-patch).
             Normalisation maps every punctuation character to a
             space, deletes every Unicode Cf format character
             (soft hyphen, ZWSP/ZWNJ/ZWJ, word joiner, BOM, bidi
             controls -- delete, not space), and collapses
             whitespace, so comma/semicolon/hyphen and invisible-
             character variants of one quote are one witness
             (Qwen Dec 19, 2026: edge-only stripping let an
             internal comma mint a second witness; then Cf
             characters, neither P* nor whitespace, did the same).
  abstain -> no sources, one family only, attribution/question/
             hypothetical/hedge only, stale sources, or any veto --
             asserted contradiction OR a role-reversal flag anywhere
             in the fresh search, even beside asserting families:
             decision=abstain, drawer=disputed. Abstaining is a
             result, not a failure.
  stale   -> when a max age is set the gate fails CLOSED: missing,
             unparseable, timezone-naive/non-comparable, or
             future-dated observed_at/searched_at is stale (recorded,
             never counted), and age is exact seconds, not whole
             days. No max age set means no staleness gate is claimed.
  receipt -> what persists is a receipt, not truth: claim/query
             hashes, source ids/families/quote hashes, scores, guard
             kinds, decision, and the caller-supplied search time.
             A receipt alone cannot answer a later question --
             answer_from_receipt() always abstains and demands a
             fresh search. Receipts are HMAC-sealed with a key held
             OUTSIDE the receipt (constructor hmac_key= or env
             NO_HARD_DRIVE_HMAC_KEY, never stored in the receipt):
             an unkeyed plain-hash seal is forgeable by anyone, so
             without a key verify() fails closed and authenticity
             is refused, not implied. A key holder can mint receipts;
             that is the named boundary, as with grade_ledger.

Thresholds are invariants, not dials: min_families < 2 or
min_support < 0.8 is refused at construction, and the instance is
frozen -- assigning _min_families (or a cache) after construction
raises, and deleting an attribute raises too: __delattr__ is
closed alongside __setattr__, because a deleted _min_families
left the instance standing but broken (del succeeded pre-patch,
verified repo-live). (In-process introspection can still reach
private state -- object.__delattr__ included -- as everywhere in
this repo; a process/service split is the real boundary and is
not claimed.)

Boundary, plainly: the searcher is injected; this module does not
itself fetch the web, and a lying or captured searcher feeds it
lying quotes. Family labels are supplied, not proven independent --
dedup catches identical quotes/ids/labels, not coordinated sources
paraphrasing one origin. Support scoring is lexical (grade_ledger)
and refused as a truth measure. What is proven here is only the
discipline: no cache, no stored truth, fresh search or abstain.

Withdrawal rule (pre-stated): withdraw this joint if any test shows
a decide() answered without searching, a receipt answering alone,
an abstain case deciding (veto, hedge, stale, duplicate-quote
independence included), a canonical-variant source id or family
label minting a second witness, an empty family counting as a
witness, a forged/unkeyed receipt verifying, a threshold lowered
after construction, an attribute deleted off a constructed
instance, or a decision above working-but-certified. Punctuation/Cf dedup is two-sided (Qwen
Dec 19, 2026): withdraw it if any comma/semicolon/hyphen or Cf
variant pair still decides as two witnesses, or if genuinely
distinct labelled quote pairs collapse to one normalised key
above 5% on a labelled set of >=50 pairs (distinct = differing
lexical content, not punctuation/Cf alone). ZWJ watch: ZWJ
(U+200D) is Cf and is deleted like the rest; where ZWJ is
meaning-bearing (Indic conjuncts, emoji sequences) deletion
could in principle collapse genuinely distinct quotes to one
key -- conservative for deciding (one witness, abstain), and
the labelled distinct arm is lexical English, not ZWJ-bearing
scripts, so the watch stands. Role veto as a class guard is
refused: it inherits grade_ledger's unchanged detector, whose
adverb-between-endpoints and global passive-exemption walks
still decide; the flag/veto is kept, the gap labelled.
"""
import hashlib
import hmac
import math
import json
import os
import unicodedata
from dataclasses import dataclass
from datetime import datetime

try:  # same-dir import when run as a script / from python/
    from grade_ledger import guard_fired, support_assessment
    from fold_bounds import (CharBoundedCache, FoldBudget,
                             MAX_CLAIM_FOLDED,
                             check_claim_text as _check_claim_text_folded,
                             check_quote as _check_quote_folded)
except ImportError:  # package-style import
    from python.grade_ledger import guard_fired, support_assessment
    from python.fold_bounds import (
        CharBoundedCache, FoldBudget, MAX_CLAIM_FOLDED,
        check_claim_text as _check_claim_text_folded,
        check_quote as _check_quote_folded)
from functools import lru_cache

DECIDE_MIN_FAMILIES = 2
DECIDE_MIN_SUPPORT = 0.8
CONTRADICTION_KINDS = {"strong", "semantic-negation", "antonym-contradiction"}
# Veto set: any of these in the fresh search abstains the whole
# decision, regardless of asserting families beside it. Role-reversal
# is a flag/abstain in grade_ledger; here it vetoes, it does not
# merely fail to support.
VETO_KINDS = CONTRADICTION_KINDS | {"role-reversal"}
# Only unhedged assertion decides. Hedge (0.8075 for "Maybe ...")
# corroborates in grade_ledger's ledger sense; it does not decide
# here -- a maybe from two families is still a maybe.
DECIDING_KINDS = {"asserted", "double-negation"}


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _key_bytes(key):
    if key is None:
        key = os.environ.get("NO_HARD_DRIVE_HMAC_KEY") or None
    if key is None:
        return None
    return key.encode() if isinstance(key, str) else bytes(key)


_IDENTITY_FOLD = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss",
                  "đ": "d", "ł": "l", "þ": "th", "ð": "d", "ı": "i",
                  "ħ": "h", "ŧ": "t"}


def _identity_keys(value):
    """The two canonical keys of a source id or family, (bare, full).

    House fold: NFKD, every Cf format and Mn combining character
    removed, casefolded, the _IDENTITY_FOLD letters mapped,
    whitespace collapsed. "a", "a " and "A" are one source;
    "søren" and "soren" are one source.

    The keys differ only on the Greek iota subscript (U+0345).
    "ᾳ" is written "ΑΙ" in capitals and plain "α" where the mark
    is dropped, and no single key matches both without also
    merging "α" with "αι". So bare drops the mark, full rewrites
    it to a whole iota, and two labels sharing either key are the
    same source (see _identity_groups). Not covered: one label
    that drops one iota subscript and writes another out in full.

    Non-strings and labels whose bare key is empty return
    ("", ""): an iota mark with no letter under it is no identity,
    like any other lone combining mark."""
    if not isinstance(value, str):
        return "", ""
    decomposed = unicodedata.normalize("NFKD", value)

    def fold(text):
        cleaned = "".join(ch for ch in text
                          if unicodedata.category(ch) not in ("Cf", "Mn"))
        return " ".join("".join(_IDENTITY_FOLD.get(ch, ch)
                                for ch in cleaned.casefold()).split())
    bare = fold(decomposed)
    if not bare:
        return "", ""
    return bare, fold(decomposed.replace("\u0345", "\u03b9"))


def _norm_identity(value):
    """The full key: the one spelling used to name an identity."""
    return _identity_keys(value)[1]


def _identity_groups(values):
    """Map every identity key in values to one name per source.

    Sharing a key is not transitive ("ᾳ" matches "α" and "ΑΙ",
    which do not match each other), so labels are grouped before
    anything is counted: a first-match scan would let the order of
    the search results decide. Where a bridging spelling is
    present the group is one source -- the abstain direction."""
    return _group_keys(_identity_keys(value) for value in values)


def _group_keys(key_pairs):
    """Map every key to its group's name; pairs sharing a key join."""
    group_of = {}
    for keys in key_pairs:
        group = set(keys).union(*(group_of.get(k, ()) for k in keys))
        for key in group:
            group_of[key] = group
    return {key: max(group) for key, group in group_of.items()}


def _canonical_key(src, quote_rank):
    """The fixed source rule: the source's ORIGINAL id spelling,
    then its quote, then its family, then observed_at. Original
    spellings, never folded group names alone -- alpha and
    alpha-with-iota-subscript share a group, and a group-led key would tie
    them and fall back to position, the disease this joint
    removes. observed_at rides last: it is read only by the
    staleness filter (candidacy, already decided before the
    pairing) and is not recorded in the receipt, so it can only
    separate sources that are otherwise interchangeable; every
    field the count or the receipt reads (id, quote, family) is
    ahead of it. It is compared by repr, never raw: a missing
    timestamp (None) is a legitimate value here -- the staleness
    check already treats one without failing -- and a raw None
    compared beside a timestamp string crashed the pairing sort
    with TypeError when a search returned the same source twice,
    once with no timestamp and once with one (Claude's grade of
    the best-pairing joint, Dec 22, 2026). repr is a total order
    over every value the field can carry, so the key stays a
    function of content alone.

    The quote rides as its integer RAW-LEXICOGRAPHIC RANK among
    the decide() call's distinct candidate quotes (fix round 1
    of the foldquote joint): the rank is order-isomorphic to
    the raw string, so the counted set is main's exactly, while
    the string itself never rides in a sort key. The folded key
    that rode here in 813cccd changed which source counts
    whenever folded order and raw order disagreed (Claude's
    grade, break 1) -- the rank carries the raw ORDER, not the
    raw string, and not the folded key."""
    return (src.source_id, quote_rank, src.family,
            repr(src.observed_at))


# Exact-search cap, in candidates entering the pairing. Set from
# MEASURED worst-case timing of _pairing_exact on adversarial
# generated inputs in this environment (Dec 22, 2026; the
# measurement table rides in the joint's diff note): random
# id/quote/family pools at half and third size and complete-
# bipartite block shapes, hundreds of instances per size. The
# cap is the largest size whose measured worst case stayed
# comfortably inside a fraction of a second, rounded down --
# past it, decide() falls back as _pairing_fallback describes
# rather than risk a stall on a pathological search result.
EXACT_PAIRING_CAP = 24


def _pairing_exact(axes):
    """Indices of the counted witnesses, exactly: an id/quote-
    independent set of candidates maximising (distinct families,
    then size), canonical by the fixed source rule. axes[i] is
    (id group, quote group, family group, canonical key).

    Why this equals the best the old first-come pass could do:
    a first-come pass over any search order counts an id/quote-
    independent set, so its family count is some independent
    set's family count and never beats the maximum here; and
    listing a maximising set first makes the old pass count
    every member of it, so the best order reached exactly this
    family count. The pairing certifies nothing the best honest
    ordering did not already yield -- it only stops an unlucky
    search order from spending a shared id or quote on one
    family and starving another (keeper's ruling, Dec 22, 2026,
    on Claude's finding). Families are what decide() decides
    on, so they are the objective; source count breaks the tie
    toward the fuller witness set. Caution, recorded not
    hidden: family labels are supplied, not proven independent
    (the module's standing boundary) -- the tie-break inherits
    that residual, as the count always did.

    The search is a branch-and-bound over the id/quote conflict
    graph (families make it a coloured matching, not the gate's
    plain matching, so it is genuinely harder and is capped --
    see EXACT_PAIRING_CAP). Candidates are visited in canonical
    key order, include-branch before exclude-branch, and the
    incumbent is replaced only on a strict (families, size)
    improvement: the first set to reach the optimum in that
    order is the lexicographically smallest optimal set by
    canonical key, and later ties are pruned unseen. The kept
    set is therefore a function of the search's content alone,
    never of the order the searcher returned it in."""
    n = len(axes)
    order = sorted(range(n), key=lambda i: axes[i][3])
    conflicts = [set() for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            if axes[a][0] == axes[b][0] or axes[a][1] == axes[b][1]:
                conflicts[a].add(b)
                conflicts[b].add(a)
    best = [(-1, -1)]
    best_set = [frozenset()]

    def search(avail, chosen, fams):
        fams_bound = len(fams | {axes[j][2] for j in avail})
        if (fams_bound, len(chosen) + len(avail)) <= best[0]:
            return  # cannot strictly improve; ties here would
            # be lexicographically later in canonical order
        if not avail:
            best[0] = (len(fams), len(chosen))
            best_set[0] = frozenset(chosen)
            return
        v = avail[0]
        rest = avail[1:]
        search([u for u in rest if u not in conflicts[v]],
               chosen + [v], fams | {axes[v][2]})
        search(rest, chosen, fams)

    search(order, [], frozenset())
    return set(best_set[0])


def _pairing_greedy(axes, seed=()):
    """Canonical greedy over the candidates: the seed indices
    count first, then the rest in canonical key order, a
    candidate counting when its id group and quote group are
    both unspent. The listing order is discarded before the
    pass (the walk is over canonical keys), so the result is
    order-invariant -- but it is a greedy result: it can
    undercount the families an exact pairing would find. That
    undercount is the stated cost of the past-cap fallback."""
    order = sorted(range(len(axes)), key=lambda i: axes[i][3])
    chosen, spent_ids, spent_quotes = [], set(), set()
    for i in list(seed) + [j for j in order if j not in seed]:
        if axes[i][0] in spent_ids or axes[i][1] in spent_quotes:
            continue
        spent_ids.add(axes[i][0])
        spent_quotes.add(axes[i][1])
        chosen.append(i)
    return chosen


def _find_pair(axes):
    """The first pair, in canonical key order, of candidates
    differing in id group, quote group AND family group -- or
    None. Two such sources are two independent families by
    themselves, so at the default threshold of 2 the decision
    is exactly 'a pair exists', at any candidate count."""
    order = sorted(range(len(axes)), key=lambda i: axes[i][3])
    if len({axes[i][2] for i in order}) < 2:
        return None  # one family in the whole search: no pair
    for pos, i in enumerate(order):
        for j in order[pos + 1:]:
            if axes[i][0] != axes[j][0] and axes[i][1] != axes[j][1] \
                    and axes[i][2] != axes[j][2]:
                return (i, j)
    return None


def _pairing_fallback(axes, min_families):
    """Past the exact cap: (chosen indices, pair or None).

    The receipt's family list comes from the canonical greedy
    pass and may be incomplete -- that is the cost, stated here
    and in the receipt's reason. But at the default threshold
    of 2 the DECISION stays exact: it is the pair check, and
    when a pair exists the greedy pass is seeded with it, so
    the receipt's families always contain the pair's families
    and receipt and decision cannot disagree. At higher
    thresholds the greedy count decides as well, and can
    undercount: a search whose families only an exact pairing
    would have found abstains. Both behaviours are
    order-invariant: everything runs on canonical keys."""
    if min_families == 2:
        pair = _find_pair(axes)
        return _pairing_greedy(axes, seed=pair or ()), pair
    return _pairing_greedy(axes), None


# Foldquote joint: both folds are pure; memoised on exact inputs.
# Fix round 1 (Claude's grade, break 5; Vesper's addendum): the
# memos are CharBoundedCaches -- bounded by total cached
# characters, and a value past the folded bound's own scale is
# never stored -- a refused monster quote's folded key runs to
# ~180,000 chars, and a full cache of those is gigabytes of
# refused text retained for the process's life. Legal keys
# cache as before; an oversize result is recomputed on the
# rare repeat.
_norm_quote_cache = CharBoundedCache()


def _norm_quote(quote):
    """Witness key: casefold, delete every Unicode Cf format
    character (soft hyphen U+00AD, ZWSP/ZWNJ/ZWJ U+200B-U+200D,
    word joiner U+2060, BOM U+FEFF, bidi controls -- delete, not
    space, so "bl<ZWSP>ue" joins to "blue" and "blue<ZWSP>today"
    stays "bluetoday", never inventing a word break), map every
    Unicode punctuation character (category P*: comma, semicolon,
    hyphen, quotes, apostrophe, slash, brackets...) to a space,
    collapse whitespace. Punctuation/Cf variants of one quote
    share a key; quotes differing in words/numbers keep distinct
    keys. ZWJ watch: deleted like all Cf; where ZWJ carries
    meaning (Indic conjuncts, emoji sequences) deletion could
    collapse distinct quotes -- one witness/abstain direction,
    labelled, not covered by the lexical distinct-pair arm."""
    hit = _norm_quote_cache.get(quote)
    if hit is not None:
        return hit
    key = _norm_quote_fold(quote)
    _norm_quote_cache.put(quote, key)
    return key


def _norm_quote_fold(quote):
    spaced = "".join(
        " " if unicodedata.category(ch).startswith("P") else ch
        for ch in quote.casefold()
        if unicodedata.category(ch) != "Cf")
    return " ".join(spaced.split())


_quote_keys_cache = CharBoundedCache()


def _quote_keys(quote):
    """The two keys of a quote, (bare, full), grouped as identities
    are: full is _norm_quote (casefolding already writes the iota
    subscript out), bare is the same with the subscript dropped. So
    "σοφίᾳ" and "σοφία" are one witness saying one thing (keeper's
    ruling, Dec 22 2026). Quotes without the mark have one key."""
    hit = _quote_keys_cache.get(quote)
    if hit is not None:
        return hit
    keys = _quote_keys_fold(quote)
    _quote_keys_cache.put(quote, keys)
    return keys


def _quote_keys_fold(quote):
    full = _norm_quote(quote)
    decomposed = unicodedata.normalize("NFD", quote)
    if "\u0345" not in decomposed and "\u037a" not in decomposed:
        return full, full
    stripped = decomposed.replace("\u0345", "").replace("\u037a", "")
    return _norm_quote(unicodedata.normalize("NFC", stripped)), full


@dataclass(frozen=True)
class Source:
    """One fresh search result. observed_at is caller/searcher time
    (ISO string). When a max age is set it must parse timezone-aware
    and not lie in the future, else the source is stale (fail
    closed); see NoHardDrive._stale."""
    source_id: str
    family: str
    quote: str
    observed_at: str = ""


@dataclass(frozen=True)
class Receipt:
    claim_hash: str
    query_hash: str
    searched_at: str
    decision: str            # "decide" | "abstain"
    drawer: str              # working-but-certified | disputed
    reason: str
    families: tuple          # supporting families, sorted
    entries: tuple           # (source_id, family, quote_hash, support, guard_kind)
    receipt_hash: str = ""   # HMAC-SHA256 hex, key held outside receipt

    def _body(self):
        return {k: getattr(self, k) for k in
                ("claim_hash", "query_hash", "searched_at", "decision",
                 "drawer", "reason", "families", "entries")}

    def sealed(self, hmac_key=None):
        """Seal with an external key. Without a key the receipt is
        left unsealed (receipt_hash="") -- a plain hash anyone can
        recompute proves nothing, so it is not dressed as a seal."""
        body = self._body()
        key = _key_bytes(hmac_key)
        digest = ""
        if key is not None:
            msg = json.dumps(body, sort_keys=True, default=list).encode()
            digest = hmac.new(key, msg, hashlib.sha256).hexdigest()
        return Receipt(**{**body, "families": tuple(self.families),
                          "entries": tuple(tuple(e) for e in self.entries),
                          "receipt_hash": digest})

    def verify(self, hmac_key=None):
        """True only for an HMAC seal under the supplied/env key.
        Unkeyed, wrong-key, and tampered receipts all fail closed."""
        key = _key_bytes(hmac_key)
        if key is None or not self.receipt_hash:
            return False
        return hmac.compare_digest(
            self.sealed(key).receipt_hash, self.receipt_hash)


class NoHardDrive:
    """Search/decide/abstain with no truth store.

    __slots__ holds only the searcher, thresholds, and receipt key;
    the instance is frozen after construction, so thresholds cannot
    be lowered and no cache can be attached. There is no cache
    attribute to leak yesterday's answer from.
    """
    __slots__ = ("_searcher", "_min_families", "_min_support",
                 "_max_age_days", "_hmac_key")

    def __setattr__(self, name, value):
        raise AttributeError(
            "NoHardDrive is frozen: thresholds are invariants, "
            "no cache attaches")

    def __delattr__(self, name):
        raise AttributeError(
            "NoHardDrive is frozen: thresholds are invariants, "
            "no attribute deletes")

    def __init__(self, searcher, min_families=DECIDE_MIN_FAMILIES,
                 min_support=DECIDE_MIN_SUPPORT, max_age_days=None,
                 hmac_key=None):
        if not callable(searcher):
            raise TypeError("searcher must be callable: query -> [Source]")
        if min_families < DECIDE_MIN_FAMILIES:
            raise ValueError(
                f"min_families {min_families} < {DECIDE_MIN_FAMILIES}: "
                "one family deciding is refused")
        if not DECIDE_MIN_SUPPORT <= min_support <= 0.95:
            raise ValueError(
                f"min_support {min_support} outside "
                f"[{DECIDE_MIN_SUPPORT}, 0.95]")
        if max_age_days is not None and (
                isinstance(max_age_days, bool)
                or not isinstance(max_age_days, (int, float))
                or not math.isfinite(max_age_days)
                or max_age_days < 0):
            raise ValueError(
                "max_age_days must be a finite number >= 0 or None: "
                "NaN would make every staleness comparison False "
                "and silently disable the gate, inf would never "
                "trip it, and a bool is not a day count")
        object.__setattr__(self, "_searcher", searcher)
        object.__setattr__(self, "_min_families", min_families)
        object.__setattr__(self, "_min_support", min_support)
        object.__setattr__(self, "_max_age_days", max_age_days)
        object.__setattr__(self, "_hmac_key", _key_bytes(hmac_key))

    @staticmethod
    def _parse_aware(text):
        """Timezone-aware datetime or None (naive/unparseable)."""
        if not text:
            return None
        try:
            parsed = datetime.fromisoformat(
                str(text).replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return None
        return parsed if parsed.tzinfo is not None else None

    def _stale(self, source, searched_at):
        if self._max_age_days is None:
            return False  # no gate set, none claimed
        seen = self._parse_aware(source.observed_at)
        now = self._parse_aware(searched_at)
        if seen is None or now is None:
            return True  # fail closed: unparseable/naive/missing
        age_seconds = (now - seen).total_seconds()
        if age_seconds < 0:
            return True  # future-dated source is not fresh evidence
        return age_seconds > self._max_age_days * 86400

    def decide(self, claim, query=None, searched_at=""):
        """Fresh search, then decide or abstain. Returns a Receipt.

        The receipt is the only artefact; the decision inside it is
        a record of this search, not stored truth for next time.
        """
        query = query or claim
        sources = list(self._searcher(query))  # ALWAYS search; no cache
        # Foldquote joint: this module had NO quote cap at all --
        # the bypass, closed with the shared validator before any
        # guard work runs on a quote: per-quote bound, per-claim
        # aggregate, and the claim-text bound, each refused as a
        # teaching size refusal (FoldedSizeError is a ValueError).
        _check_claim_text_folded(claim)
        _claim_budget = FoldBudget(MAX_CLAIM_FOLDED, "claim")
        for _src in sources:
            _check_quote_folded(_src.quote)
            _claim_budget.add(_src.quote, "quote")
        entries, supporting, vetoes = [], set(), []
        candidates = []
        for src in sources:
            support, kind = support_assessment(claim, src.quote)
            fired = {k for k, _ in guard_fired(claim, src.quote)}
            entries.append((src.source_id, src.family, _sha(src.quote),
                            support, kind))
            if self._stale(src, searched_at):
                continue  # stale evidence is recorded, never counted
            if fired & VETO_KINDS and (support == 0.0
                                       or "role-reversal" in fired):
                vetoes.append(sorted(fired & VETO_KINDS)[0])
                continue
            if kind in DECIDING_KINDS and support >= self._min_support:
                # An empty/whitespace family is no family: the
                # source is recorded above but is never a supporting
                # witness, and it does not consume the quote/id
                # either -- a real family's later use of the same
                # quote or id still counts on its own.
                if _norm_identity(src.family):
                    candidates.append(src)
        # Independence counted: identical normalised quote, same
        # source id or same family (either identity key) = one
        # witness. Quotes are grouped by either key too, before
        # counting. The count itself is a best pairing, never
        # first-come: at or under EXACT_PAIRING_CAP candidates it
        # is exact (maximise families, then sources, canonically
        # by the fixed source rule); past the cap it is the
        # canonical-greedy fallback with an exact pair check at
        # the default threshold, as _pairing_fallback states.
        # Either way the supporting families are a function of
        # the fresh search's content, not of the order the
        # searcher happened to return it in.
        quotes = _group_keys(_quote_keys(src.quote) for src in candidates)
        ids = _identity_groups(src.source_id for src in candidates)
        fams = _identity_groups(src.family for src in candidates)
        quote_rank = {q: i for i, q in enumerate(sorted(
            {src.quote for src in candidates}))}
        axes = [(ids[_norm_identity(src.source_id)],
                 quotes[_norm_quote(src.quote)],
                 fams[_norm_identity(src.family)],
                 _canonical_key(src, quote_rank[src.quote]))
                for src in candidates]
        cap_note = ""
        if len(candidates) <= EXACT_PAIRING_CAP:
            chosen = _pairing_exact(axes)
        else:
            chosen, _pair = _pairing_fallback(axes, self._min_families)
            cap_note = (f"; past the exact pairing cap of "
                        f"{EXACT_PAIRING_CAP} candidates: family "
                        f"list is canonical-greedy, possibly "
                        f"incomplete")
        for i in chosen:
            supporting.add(axes[i][2])
        if vetoes:
            decision, drawer, reason = "abstain", "disputed", \
                f"veto in fresh search ({', '.join(sorted(set(vetoes)))}); " \
                "abstain regardless of asserting families"
        elif len(supporting) >= self._min_families:
            decision, drawer, reason = "decide", "working-but-certified", \
                f"{len(supporting)} independent families assert; " \
                "capped below proven: search is not territory" \
                + cap_note
        elif supporting:
            decision, drawer, reason = "abstain", "disputed", \
                f"only {len(supporting)} supporting family; " \
                f"need {self._min_families} independent" + cap_note
        else:
            decision, drawer, reason = "abstain", "disputed", \
                "no asserted support in fresh search" + cap_note
        return Receipt(_sha(claim), _sha(query), searched_at, decision,
                       drawer, reason, tuple(sorted(supporting)),
                       tuple(entries)).sealed(self._hmac_key)

    def answer_from_receipt(self, receipt):
        """A receipt is provenance, not truth. It never answers."""
        if not receipt.verify(self._hmac_key):
            return ("abstain", "disputed",
                    "receipt does not verify under key; re-search")
        return ("abstain", "disputed",
                "receipt records a past search; truth is not stored -- re-search")


def self_test():
    calls = []
    world = {"sky": [Source("a", "weather", "The sky is blue today"),
                     Source("b", "optics", "The sky is blue on clear days")]}
    def searcher(q):
        calls.append(q)
        return world.get("sky", [])
    mind = NoHardDrive(searcher, hmac_key="self-test-key")
    r = mind.decide("The sky is blue", searched_at="2026-12-18T22:53:00Z")
    assert r.decision == "decide" and r.drawer == "working-but-certified", r
    assert r.verify("self-test-key") and len(calls) == 1
    assert not r.verify() and not r.verify("wrong-key")
    print("decide on 2 families, capped certified, HMAC verifies PASS",
          r.families)
    world["sky"] = [Source("a", "weather", "The sky is not blue today")]
    r2 = mind.decide("The sky is blue", searched_at="2026-12-18T22:54:00Z")
    assert len(calls) == 2 and r2.decision == "abstain", r2
    print("re-search changed answer, contradiction abstains PASS")
    assert mind.answer_from_receipt(r)[0] == "abstain"
    forged = Receipt(r.claim_hash, r.query_hash, r.searched_at, "decide",
                     "proven", r.reason, r.families, r.entries).sealed()
    assert not forged.verify("self-test-key")
    print("receipt alone never answers; unkeyed forged seal refused PASS")
    print("no-hard-drive self-test ALL PASS")


if __name__ == "__main__":
    self_test()
