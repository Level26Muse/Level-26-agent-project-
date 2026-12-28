# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""currency_line v3: successor after Glimmer's breaks-first grade, 2026-12-24.

Old bytes/grade historical. Repairs, each named by her probe:
1. As-of teeth: every link carries link_date (ISO date). Links dated
   after as_of are excluded from this verdict and named in
   links_after_as_of, never silently counted. A link with no date
   that would otherwise govern is ungraded: its relation to as_of
   cannot be checked. Dates compared as ISO strings only when both
   parse as YYYY-MM-DD; otherwise ungraded, not guessed.
2. Contested non-ending links: contested corrects/narrows governing
   this use -> disputed, reason names them. Contested anywhere in
   considered links never passes silently.
3. One validation rule, stamped: malformed links poison the packet
   ONLY if they target this claim (typed-ness, authority, date all
   checked for target-matching links, before use filtering).
   Links targeting other claims are ignored whole, malformed or
   not: they are not this packet's evidence. Empty claim_id ->
   ungraded (grading nothing is not a pass).

v3 seams (Glimmer, same day): uses must be tuple/list of strings --
a bare string substring-matches and is ungraded, never scope-guessed;
whitespace-only seats/scopes/uses are empty; a fail reason names any
contested qualifier beside the clean ending. Date-only contract:
as_of/link_date are YYYY-MM-DD; intraday supersession is outside
this line, and a time component is ungraded, named not truncated.

Carried bounds: pass only "no known supersession in [searched scope]
for this use at this as-of"; typed links only; newer does not win;
contested ending disputed not failed; verdict is packet plus use;
searcher seat attested, not computed, not registry-checked.
"""

import datetime
from dataclasses import dataclass, field

LINK_TYPES = ("supersedes", "corrects", "retracts", "narrows")
ENDING_TYPES = ("supersedes", "retracts")
VALIDATION_RULE = ("malformed target-matching links poison the packet; "
                   "other-claim links ignored whole")


@dataclass
class Link:
    link_type: str
    target_claim_id: str
    authority_seat: str
    uses: tuple = ()
    contested: bool = False
    link_date: str | None = None  # ISO YYYY-MM-DD, required if governing
    note: str = ""


@dataclass
class CurrencyVerdict:
    verdict: str  # pass | fail | disputed | ungraded
    claim_id: str | None = None
    use: str | None = None
    as_of: str | None = None
    searched_scope: str | None = None
    searched_by: str | None = None
    validation_rule: str = VALIDATION_RULE
    links_considered: list = field(default_factory=list)
    links_after_as_of: list = field(default_factory=list)
    reason: str = ""


def _iso_date(s):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def currency_line(claim_id, use=None, as_of=None, searched_scope=None,
                  searched_by=None, links=()):
    base = dict(claim_id=claim_id, use=use, as_of=as_of,
                searched_scope=searched_scope, searched_by=searched_by)
    if not (isinstance(claim_id,str) and claim_id.strip()):
        return CurrencyVerdict("ungraded", reason="empty claim_id; grading nothing", **base)
    if not (isinstance(use,str) and use.strip()):
        return CurrencyVerdict("ungraded", reason="no use declared at use site", **base)
    as_of_date = _iso_date(as_of) if as_of else None
    if not as_of:
        return CurrencyVerdict("ungraded", reason="no as-of point", **base)
    if as_of_date is None:
        return CurrencyVerdict("ungraded", reason=f"as_of {as_of!r} not ISO YYYY-MM-DD", **base)
    if not (isinstance(searched_scope,str) and searched_scope.strip()):
        return CurrencyVerdict("ungraded", reason="no searched scope stated", **base)
    if not (isinstance(searched_by,str) and searched_by.strip()):
        return CurrencyVerdict("ungraded",
                               reason="search unattested; searcher seat not named", **base)

    considered, after = [], []
    for link in links:
        if link.target_claim_id != claim_id:
            continue  # other claim: ignored whole, malformed or not
        # Target-matching: malformed poisons, before use filtering.
        if link.link_type not in LINK_TYPES:
            return CurrencyVerdict(
                "ungraded", links_considered=considered, links_after_as_of=after,
                reason=f"untyped link {link.link_type!r} targeting this claim", **base)
        if not (isinstance(link.authority_seat,str) and link.authority_seat.strip()):
            return CurrencyVerdict(
                "ungraded", links_considered=considered, links_after_as_of=after,
                reason="link targeting this claim without authority seat", **base)
        if isinstance(link.uses, str) or not isinstance(link.uses, (tuple, list)) \
                or not all(isinstance(u, str) and u.strip() for u in link.uses):
            return CurrencyVerdict(
                "ungraded", links_considered=considered, links_after_as_of=after,
                reason="uses must be a tuple/list of use names, not a bare string",
                **base)
        if link.uses and use not in link.uses:
            continue  # governs another use; validated, then set aside
        link_date = _iso_date(link.link_date) if link.link_date else None
        if link.link_date and link_date is None:
            return CurrencyVerdict(
                "ungraded", links_considered=considered, links_after_as_of=after,
                reason=f"link_date {link.link_date!r} not ISO YYYY-MM-DD", **base)
        if link_date is None:
            return CurrencyVerdict(
                "ungraded", links_considered=considered, links_after_as_of=after,
                reason="governing link without link_date; relation to as-of unchecked",
                **base)
        if link_date > as_of_date:
            after.append(link)  # future to this verdict: named, not counted
            continue
        considered.append(link)

    ending = [l for l in considered if l.link_type in ENDING_TYPES]
    clean_ending = [l for l in ending if not l.contested]
    contested_any = [l for l in considered if l.contested]

    if clean_ending:
        kinds = ", ".join(sorted({l.link_type for l in clean_ending}))
        contested_note = ""
        if contested_any:
            ck = ", ".join(sorted({l.link_type for l in contested_any}))
            contested_note = f"; contested {ck} link(s) also in scope, named not silent"
        return CurrencyVerdict(
            "fail", links_considered=considered, links_after_as_of=after,
            reason=f"{kinds} for use {use!r} in searched scope at {as_of}{contested_note}",
            **base)
    if contested_any:
        kinds = ", ".join(sorted({l.link_type for l in contested_any}))
        return CurrencyVerdict(
            "disputed", links_considered=considered, links_after_as_of=after,
            reason=f"contested {kinds} link(s) govern use {use!r}; authority disputed",
            **base)

    narrowing = [l for l in considered if l.link_type in ("narrows", "corrects")]
    note = ""
    if narrowing:
        kinds = ", ".join(sorted({l.link_type for l in narrowing}))
        note = f"; {kinds} link(s) in scope narrow/correct but do not end standing"
    if after:
        note += f"; {len(after)} link(s) dated after as-of excluded and named"
    return CurrencyVerdict(
        "pass", links_considered=considered, links_after_as_of=after,
        reason=(f"no known supersession in [{searched_scope}] "
                f"for use {use!r} at {as_of}{note}"), **base)
