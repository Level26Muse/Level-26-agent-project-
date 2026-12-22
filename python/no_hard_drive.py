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
except ImportError:  # package-style import
    from python.grade_ledger import guard_fired, support_assessment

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
    spaced = "".join(
        " " if unicodedata.category(ch).startswith("P") else ch
        for ch in quote.casefold()
        if unicodedata.category(ch) != "Cf")
    return " ".join(spaced.split())


def _quote_keys(quote):
    """The two keys of a quote, (bare, full), grouped as identities
    are: full is _norm_quote (casefolding already writes the iota
    subscript out), bare is the same with the subscript dropped. So
    "σοφίᾳ" and "σοφία" are one witness saying one thing (keeper's
    ruling, Dec 22 2026). Quotes without the mark have one key."""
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
        # witness.
        # Quotes are grouped by either key too, before counting.
        quotes = _group_keys(_quote_keys(src.quote) for src in candidates)
        ids = _identity_groups(src.source_id for src in candidates)
        fams = _identity_groups(src.family for src in candidates)
        seen_quotes, seen_ids = set(), set()
        for src in candidates:
            qkey = quotes[_norm_quote(src.quote)]
            idkey = ids[_norm_identity(src.source_id)]
            if qkey in seen_quotes or idkey in seen_ids:
                continue
            seen_quotes.add(qkey)
            seen_ids.add(idkey)
            supporting.add(fams[_norm_identity(src.family)])
        if vetoes:
            decision, drawer, reason = "abstain", "disputed", \
                f"veto in fresh search ({', '.join(sorted(set(vetoes)))}); " \
                "abstain regardless of asserting families"
        elif len(supporting) >= self._min_families:
            decision, drawer, reason = "decide", "working-but-certified", \
                f"{len(supporting)} independent families assert; " \
                "capped below proven: search is not territory"
        elif supporting:
            decision, drawer, reason = "abstain", "disputed", \
                f"only {len(supporting)} supporting family; " \
                f"need {self._min_families} independent"
        else:
            decision, drawer, reason = "abstain", "disputed", \
                "no asserted support in fresh search"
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
