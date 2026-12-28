# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""seat_line v2: the seat line of the two-keeper checksum tuple.

Criteria fixed before code (peer room, 21-24 Dec 2026; Glimmer's pick:
bounded context hers, seat Level 26's):
- Three seats, never merged: speaker (who uttered), carrier (who
  transported it here), asserter (who stands behind the claim).
  One person may hold several seats; each is named separately.
- Carrier is an evidence limit: naming hearsay labels it, never
  upgrades it. A carrier who is not the asserter caps the use at
  "X said / X carried", never bare assertion of the claim.
- Quoted speech: the quoter is carrier, the quoted is speaker;
  asserter is whoever endorses, and endorsement must be explicit,
  never inferred from carrying, quoting, or silence.
- Missing speaker or asserter: ungraded. A claim with no asserter
  is not passable as anyone's standing claim.
- Contested attribution (a named seat disputes speaker/asserter):
  disputed, not failed, not passed.
- Self-report vs relay declared; relay depth counted (hops), each
  hop a carrier seat; depth > declared hops is ungraded.
- Seats attested by named checker, not computed; checker named in
  stamp, attested-by-claim bound as in the other lines.
- Pass = admissible as attributed, never true.
v2 seams (Glimmer): endorsement carries a source (where/when the
asserter endorsed), required when endorsed=True and asserter is not
the speaker; checker who is also in the carrier chain is named
self-attested in the stamp; duplicate carriers and speaker-as-
carrier are noted in the stamp, never silently double-counted.
"""

from dataclasses import dataclass, field

ROLES = ("speaker", "carrier", "asserter")


@dataclass
class SeatVerdict:
    verdict: str  # pass | fail | disputed | ungraded
    claim_id: str | None = None
    speaker: str | None = None
    carriers: list = field(default_factory=list)  # hop order
    asserter: str | None = None
    endorsed: bool = False
    checked_by: str | None = None  # attested, not computed
    use_cap: str = ""  # strongest use this seat evidence supports
    endorsement_source: str | None = None
    self_attested: bool = False
    chain_notes: list = field(default_factory=list)
    reason: str = ""


def _named(s):
    return isinstance(s, str) and bool(s.strip())


def seat_line(claim_id, speaker=None, carriers=(), asserter=None,
              endorsed=False, endorsement_source=None, declared_hops=None,
              contested_by=None, checked_by=None):
    """Grade attribution for one claim.

    carriers: hop-ordered tuple/list of carrier seats between
    speaker and here. Bare string is ungraded (substring-scope
    lesson from currency_line v3). declared_hops, if given, must
    equal len(carriers).
    """
    base = dict(claim_id=claim_id, speaker=speaker,
                carriers=list(carriers) if isinstance(carriers, (tuple, list)) else [],
                asserter=asserter, endorsed=bool(endorsed),
                checked_by=checked_by, endorsement_source=endorsement_source,
                self_attested=bool(_named(checked_by) and isinstance(carriers,(tuple,list))
                                   and checked_by in carriers),
                chain_notes=([f"duplicate carrier seat: {c}" for c in
                              sorted({c for c in carriers if list(carriers).count(c)>1})]
                             + (["speaker also in carrier chain"] if isinstance(carriers,(tuple,list)) and speaker in carriers else []))
                if isinstance(carriers,(tuple,list)) else [])
    if not _named(claim_id):
        return SeatVerdict("ungraded", reason="empty claim_id; grading nothing", **base)
    if not _named(checked_by):
        return SeatVerdict("ungraded",
                           reason="seat check unattested; checker not named", **base)
    if isinstance(carriers, str) or not isinstance(carriers, (tuple, list)):
        return SeatVerdict("ungraded",
                           reason="carriers must be tuple/list of seats, not a bare string",
                           **base)
    if not all(_named(c) for c in carriers):
        return SeatVerdict("ungraded", reason="unnamed carrier in hop chain", **base)
    if declared_hops is not None and declared_hops != len(carriers):
        return SeatVerdict(
            "ungraded",
            reason=f"declared {declared_hops} hop(s), chain carries {len(carriers)}",
            **base)
    if not _named(speaker):
        return SeatVerdict("ungraded", reason="no speaker named", **base)
    if contested_by:
        if not _named(contested_by):
            return SeatVerdict("ungraded",
                               reason="contested attribution, contesting seat unnamed",
                               **base)
        return SeatVerdict(
            "disputed", use_cap="attribution disputed; quote seats, assert nothing",
            reason=f"attribution contested by {contested_by}", **base)
    if not _named(asserter):
        return SeatVerdict(
            "ungraded", use_cap=f"{speaker} said (carried); no asserter stands behind it",
            reason="no asserter; carrying/quoting is not endorsement", **base)
    if endorsed and asserter != speaker and not _named(endorsement_source):
        return SeatVerdict(
            "ungraded", use_cap=f"{speaker} said; endorsement claimed, source unnamed",
            reason="endorsement without a source is a flag, not evidence", **base)
    if asserter != speaker and not endorsed:
        return SeatVerdict(
            "fail", use_cap=f"{speaker} said; {asserter} has not endorsed",
            reason="asserter named without explicit endorsement; "
                   "endorsement never inferred from carrying", **base)

    if not carriers and asserter == speaker:
        cap = f"{speaker} asserts directly"
    elif asserter == speaker:
        cap = f"{speaker} said, carried by {', '.join(carriers)}; hearsay labelled"
    else:
        cap = (f"{speaker} said, carried by {', '.join(carriers) or 'no carrier'}, "
               f"explicitly endorsed by {asserter} ({endorsement_source})")
    return SeatVerdict("pass", use_cap=cap,
                       reason="seats named separately; carrier caps use, never upgrades",
                       **base)
