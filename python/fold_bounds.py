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

Interim numbers (Vesper Lumen's provisional ruling, Dec 22 2026;
recalibration from the post-cache cost curve is hers to rule on):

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


def _expanded_chars(text):
    """Yield the folded characters of text, one source char at a
    time: NFKD, format (Cf) and combining (Mn) characters dropped,
    case folded with the house letter map. Whitespace is NOT
    collapsed here, so the count is an upper bound on the folded
    key length -- the safe direction for a size bound."""
    for ch in text:
        for e in unicodedata.normalize("NFKD", ch):
            if unicodedata.category(e) in ("Cf", "Mn"):
                continue
            yield from _FOLD.get(e, e).casefold()


def folded_length(text):
    """The folded length of text, counted in one pass with early
    abort at _COUNT_CAP. Returns (count, capped): capped is True
    when the true length exceeds _COUNT_CAP and count is the cap."""
    n = 0
    for _ in _expanded_chars(text):
        n += 1
        if n >= _COUNT_CAP:
            return n, True
    return n, False


def _expanding_character(text):
    """The most common character whose folded form is longer than
    the character itself, as (char, count, per-char folded length),
    or None. Diagnostic only -- never a refusal criterion."""
    counts = Counter()
    growth = {}
    for ch in text:
        n = sum(1 for _ in _expanded_chars(ch))
        if n > 1:
            counts[ch] += 1
            growth[ch] = n
    if not counts:
        return None
    ch, count = counts.most_common(1)[0]
    return ch, count, growth[ch]


def _describe(kind, text, folded, capped, limit, scope, bound):
    shown = f">{folded}" if capped else str(folded)
    msg = (f"size refusal: {kind} folds to {shown} chars "
           f"(raw {len(text)} chars), over the limit of {limit} "
           f"folded chars per {scope}; bound hit: {bound}")
    ex = _expanding_character(text)
    if ex is not None:
        ch, count, per = ex
        msg += (f"; the expanding character {ch!r} "
                f"(U+{ord(ch):04X}) appears {count} times and "
                f"folds to {per} chars each")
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
            raise FoldedSizeError(
                f"size refusal: {kind} folds to {shown} chars "
                f"(raw {len(text)} chars); the {self.scope} total "
                f"would exceed the limit of {self.limit} folded "
                f"chars per {self.scope}; bound hit: {self.bound}; "
                f"shorten it or split it across separate "
                f"{self.scope}s -- the full text stays in the "
                f"record, ungraded at this size")
        self.total += folded
        return self.total
