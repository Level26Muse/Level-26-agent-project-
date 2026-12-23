"""Folded-length bounds -- the foldquote joint (Dec 22, 2026).

One shared early-abort validator for quote / claim / packet size,
imported by provenance_gate, nursery, dot_ranking and
no_hard_drive alike (imported, not mirrored -- the house rule from
the gate-limit joint).

Why folded length: every quote cap in the house was a RAW cap of
10,000 chars, but grading cost tracks what a quote UNFOLDS to.
U+FDFA (the Arabic ligature) expands 18x under the house fold, so a
legal raw 9,999-char quote folds to ~180,000 chars and -- measured
in ROUND2 -- cost ~16.8 s to grade for one source, ~26 minutes for
a 100-source claim, because the guard re-cleaned the expanded
string ~98 times per (claim, quote). These bounds measure the
folded string, which is the string the graders actually work on.

Interim numbers (Vesper Lumen's final ruling, Dec 22 2026,
against the post-cache cost curve):

  per quote        10,000 folded chars
  per claim        10,000 folded chars, aggregate over its quotes
  per packet       10,000 folded chars, aggregate over claim texts
                   and quotes
  claim text       10,000 folded chars, counted toward the packet
  per packet       20,000 RAW chars, aggregate (interim, stated)
  per packet       100 sources and 100 claims (entry ceilings)

Every refusal names WHICH bound was hit.

There is NO expansion-ratio criterion: a high ratio is legitimate
in real testimony (Arabic honorifics, compatibility characters);
the ratio is diagnostic only and is named in the refusal. There is
NO wall-clock timeout: the bounds are deterministic counts.

Refusals teach: a size refusal names itself as a size refusal,
states folded and raw lengths, names the most common expanding
character and its count where one exists, and instructs the author
to shorten or split. The refused text itself is never truncated
or altered -- the full text stays in the record; it is simply not
graded at that size.
"""

import unicodedata
from collections import Counter

MAX_QUOTE_FOLDED = 10000
MAX_CLAIM_FOLDED = 10000
MAX_PACKET_FOLDED = 10000
MAX_CLAIM_TEXT_FOLDED = 10000
# Interim (Vesper's final ruling): a packet's aggregate RAW length
# is also bounded, until the pairing work below no longer carries
# raw strings; the bound stays afterwards as a stated bound.
MAX_PACKET_RAW = 20000
# Entry ceilings: entry overhead is its own dimension (~10-14 ms
# per tiny source measured in ROUND2) and length caps do not
# cover it, so entries are counted too.
MAX_SOURCES_PER_PACKET = 100
MAX_CLAIMS_PER_PACKET = 100

# Folded lengths are counted exactly up to this cap; past it the
# count is reported as a lower bound (">1000000"). One pass over
# the expanded string is cheap; the cap exists so the validator
# itself can never become the stall it prevents.
_COUNT_CAP = 1000000

_FOLD = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
         "ł": "l", "þ": "th", "ð": "d", "ı": "i",
         "ħ": "h", "ŧ": "t"}


class FoldedSizeError(ValueError):
    """A size refusal: the folded text is over its bound."""


def _full_char_len(ch):
    """The length of one character's folded form under the house
    FULL fold (gate / Nursery / Dot identities): NFKD, the iota
    subscript (U+0345) rewritten to a whole iota BEFORE the mark
    strip -- the full keys' construction (the bare keys drop the
    mark; the full keys, the folded texts the graders name and
    count by, keep it as a letter) -- Cf/Mn dropped, then
    casefold with the house letter map applied per casefolded
    character, exactly as the modules' _fold does."""
    n = 0
    for d in unicodedata.normalize("NFKD", ch):
        if d == "\u0345":
            d = "\u03b9"
        if unicodedata.category(d) in ("Cf", "Mn"):
            continue
        for x in d.casefold():
            n += len(_FOLD.get(x, x))
    return n


def _nhd_char_len(ch):
    """The length of one character's folded form under
    NoHardDrive's quote fold, a different construction: casefold
    only (no decomposition, no mark strip), Cf dropped,
    punctuation mapped to a space (one char for one char). It
    keeps what the full fold drops -- a standalone combining
    mark stays a character, and 'İ' casefolds to two."""
    return sum(1 for x in ch.casefold()
               if unicodedata.category(x) != "Cf")


def _folded_char_len(ch):
    """One character's folded length: the larger of the two
    house fold constructions above, so the count is an upper
    bound on every folded key the four modules build (each
    module's whitespace/punctuation collapsing only shortens
    from there). Fix round 1 (Claude's grade of 813cccd,
    break 4): the first counter dropped U+0345 with the other
    marks and so counted the BARE length -- 'ᾳ' (U+1FB3)
    counted 1 but folds to 2 ('αι'), and 9,999 of them passed
    the 10,000 bound as 9,999 while folding to 19,998, in all
    four modules at once, because all four share this counter.
    The NHD construction has the same shape at 'İ' and at
    standalone marks; the max closes both."""
    return max(_full_char_len(ch), _nhd_char_len(ch))


def folded_length(text):
    """The folded length of text: the length of its folded text,
    counted exactly, with early abort at _COUNT_CAP. Returns
    (count, capped): capped is True when the true length exceeds
    _COUNT_CAP and count is the cap.

    The count runs per DISTINCT character -- occurrences times
    that character's folded length, summed. Folding is a
    per-character map, so the total is exact, and a text of one
    repeated expanding character costs one fold, not one walk
    over the whole expansion: the first counter yielded every
    folded character (~180,000 for a 9,999-char ligature quote),
    so refusing one monster quote cost ~0.4 s and a claim of
    100 of them ~15-18 s (Claude's grade, break 5). Whitespace
    is NOT collapsed, so the count stays an upper bound on the
    folded key length -- the safe direction for a size bound."""
    total = 0
    for ch, n in Counter(text).items():
        total += n * _folded_char_len(ch)
        if total >= _COUNT_CAP:
            return _COUNT_CAP, True
    return total, False


def expanding_character(text):
    """The most common character whose folded form is longer than
    the character itself, as (char, count, counted per-char length,
    house-fold per-char length), or None. Diagnostic only -- never
    a refusal criterion. Counted per distinct character, as
    folded_length is.

    Two lengths ride because the two house constructions disagree
    on a real set of characters (27 letters in Claude's sweep at
    the fix-round-2 grade): the counted length is the larger of
    the constructions (the bound's safe direction), but the
    HOUSE FOLD's own length -- the gate's key construction -- can
    be smaller ('İ' counts 2 toward the bound; the gate's key
    holds 1). Fix round 1 worded the refusal with the counted
    length as "folds to N chars each", which is false for the
    gate's key on exactly those characters (REGRADE-1 break 10).
    Callers wording a refusal must state both when they differ."""
    counts = Counter(text)
    best, growth = None, {}
    for ch, n in counts.items():
        per = _folded_char_len(ch)
        if per > 1:
            growth[ch] = per
            if best is None or n > counts[best]:
                best = ch
    if best is None:
        return None
    return best, counts[best], growth[best], _full_char_len(best)


def _expanding_phrase(text):
    """The refusal wording for the text's expanding character, or
    "" when there is none: exact about both constructions (see
    expanding_character) -- "folds to" names the house fold's own
    length, and where the counted length is larger it is named as
    counted, never dressed as the fold."""
    ex = expanding_character(text)
    if ex is None:
        return ""
    ch, count, per, full = ex
    if full == per:
        return (f"; the expanding character {ch!r} "
                f"(U+{ord(ch):04X}) appears {count} times and "
                f"folds to {per} chars each")
    if full == 0:
        return (f"; the expanding character {ch!r} "
                f"(U+{ord(ch):04X}) appears {count} times and "
                f"folds away entirely under the house fold "
                f"(counted at {per} chars each toward the bound "
                f"-- the larger of the house constructions)")
    return (f"; the expanding character {ch!r} "
            f"(U+{ord(ch):04X}) appears {count} times and "
            f"folds to {full} chars each under the house fold "
            f"(counted at {per} chars each toward the bound "
            f"-- the larger of the house constructions)")


def _describe(kind, text, folded, capped, limit, scope, bound):
    shown = f">{folded}" if capped else str(folded)
    # Counting honesty (fix round 1, Vesper's addendum): the
    # count is an UPPER bound on the folded key -- whitespace
    # runs are counted uncollapsed and dropped characters are
    # counted where a sibling construction keeps them -- so the
    # wording says "counted at", never "folds to": a text can
    # be refused whose folded key is shorter than the count.
    msg = (f"size refusal: {kind} counted at {shown} folded "
           f"chars (raw {len(text)} chars) -- an upper bound: "
           f"the folded key can only be shorter -- over the "
           f"limit of {limit} folded chars per {scope}; "
           f"bound hit: {bound}")
    msg += _expanding_phrase(text)
    msg += (f"; shorten the {kind} or split it across separate "
            f"{scope}s -- the full text stays in the record, "
            f"ungraded at this size")
    return msg


def check_folded(text, kind, limit, scope, bound):
    """Refuse (FoldedSizeError, a ValueError) when text folds past
    limit. Returns the folded length when it stands."""
    folded, capped = folded_length(text)
    if capped or folded > limit:
        raise FoldedSizeError(
            _describe(kind, text, folded, capped, limit, scope,
                      bound))
    return folded


def check_quote(quote):
    """The per-quote bound, shared by every module that grades one."""
    return check_folded(quote, "quote", MAX_QUOTE_FOLDED, "quote",
                        "per-quote folded bound")


def check_claim_text(text):
    """The claim-text bound; the length counts toward the packet."""
    return check_folded(text, "claim text", MAX_CLAIM_TEXT_FOLDED,
                        "claim", "claim-text folded bound")


def _cached_size(obj):
    """The character size of a cache key or value: a string is
    its length; a tuple/list/set is the sum of its parts (the
    house's key pairs and guard verdicts ride in tuples); any
    other leaf counts a flat 8. Fix round 2: the first version
    measured a non-string value as the sum of its parts' lengths
    and a key as len(key), which for tuple keys was the tuple's
    arity -- Dot's guard cache (tuple keys, (float, str) values)
    could not be bounded by it at all."""
    if isinstance(obj, str):
        return len(obj)
    if isinstance(obj, (tuple, list, frozenset, set)):
        return sum(_cached_size(part) for part in obj)
    if isinstance(obj, dict):
        return sum(_cached_size(k) + _cached_size(v)
                   for k, v in obj.items())
    return 8


class CharBoundedCache:
    """A memo dict bounded by TOTAL cached characters (keys
    plus values), not only by entry count (fix round 1,
    Vesper's addendum): entry-count bounds alone let a stream
    of distinct near-cap strings grow cache memory without
    limit -- raw keys plus expanded values, ~30,000 chars an
    entry at the legal caps. A value past the per-value
    threshold is never stored (a refused monster's folded keys
    are ~180,000 chars; Claude measured 200 refused quotes
    holding 139 MB in an unbounded-lifetime cache), and an
    insert that would pass the total cap is skipped; the
    computed value is returned either way."""

    def __init__(self, max_chars=2000000, max_value_chars=20000):
        self._store = {}
        self._chars = 0
        self.max_chars = max_chars
        self.max_value_chars = max_value_chars

    def get(self, key):
        return self._store.get(key)

    def put(self, key, value):
        if key in self._store:
            return
        vsize = _cached_size(value)
        if vsize > self.max_value_chars:
            return
        size = _cached_size(key) + vsize
        if self._chars + size > self.max_chars:
            return
        self._store[key] = value
        self._chars += size

    @property
    def chars(self):
        return self._chars

    def __len__(self):
        return len(self._store)


class FoldBudget:
    """An aggregate folded-length budget over many texts (one
    claim's quotes, or one packet's claim texts and quotes).
    add() returns the running total or raises FoldedSizeError
    naming the scope, the running total, and the limit."""

    def __init__(self, limit, scope, bound=None):
        self.limit = limit
        self.scope = scope
        self.bound = bound or f"per-{scope} aggregate folded bound"
        self.total = 0

    def add(self, text, kind):
        folded, capped = folded_length(text)
        if capped or self.total + folded > self.limit:
            shown = f">{folded}" if capped else str(folded)
            # Fix round 2 (REGRADE-1 break 9): this refusal's own
            # docstring promised the running total, and the message
            # carried neither the number nor the expanding
            # character. Both are stated now: the total standing,
            # this text's counted length, and the total the add
            # would reach.
            raise FoldedSizeError(
                f"size refusal: {kind} counted at {shown} folded "
                f"chars (raw {len(text)} chars) -- an upper "
                f"bound: the folded key can only be shorter; "
                f"the {self.scope} total stands at {self.total} "
                f"counted folded chars and this {kind} would "
                f"bring it to {self.total + folded}, over the "
                f"limit of {self.limit} folded chars per "
                f"{self.scope}; "
                f"bound hit: {self.bound}"
                + _expanding_phrase(text) +
                f"; shorten it or split it across separate "
                f"{self.scope}s -- the full text stays in the "
                f"record, ungraded at this size")
        self.total += folded
        return self.total
