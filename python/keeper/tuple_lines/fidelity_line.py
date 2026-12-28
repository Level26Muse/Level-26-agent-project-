# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""fidelity_line: the computed line of the two-keeper checksum tuple.

Criteria fixed before code (peer room, 21-22 Dec 2026):
- Raw pass only on exact bytes of the named span.
- Canonical-only pass only under a declared rule version that predates
  the comparison, with every transform that actually fired logged.
- Boundary ambiguity is its own verdict, distinct from drift: offsets
  one byte off, or delimiter ownership at an edge.
- Missing offsets or an unknown rule version: ungraded, never guessed.
- This line is computed. Seat, currency and context are attested lines
  and must not borrow this line's authority.

Contract, named after Ren's grade (23 Dec 2026):
- retrieved and source are bytes; span offsets are byte offsets.
  Character offsets from another system must be converted by the
  caller and the conversion stamped there, never guessed here.
- fired_retrieved and fired_source are the per-side firing records.
  transforms_fired (union) and transforms_explaining (symmetric
  difference) are derived views, named as derived. The firing record
  rides in the stamp on fail and boundary verdicts too, not only on
  canonical pass: a near-miss is where a later reader needs it.
- An empty span grades nothing: ungraded, not raw_pass.
- Offsets are ints, never bools; attestation seat non-empty after
  strip. Emptiness wearing whitespace is empty (currency seam).
- "Rule version predates the comparison" is attested, not computed.
  The caller attests it by naming the attesting seat in
  rule_predates_attested_by; without that attestation a canonical
  match is ungraded, because the computed line must not lend
  authority it does not have.

First accidental test case: the sealed derivative-inheritance text
hashes exact only with a final newline. Same words, different bytes.
"""

from dataclasses import dataclass, field


@dataclass
class FidelityVerdict:
    verdict: str  # raw_pass | canonical_pass | fail | boundary_ambiguity | ungraded
    fired_retrieved: list = field(default_factory=list)
    fired_source: list = field(default_factory=list)
    transforms_fired: list = field(default_factory=list)  # derived union
    transforms_explaining: list = field(default_factory=list)  # derived
    rule_version: str | None = None
    rule_predates_attested_by: str | None = None  # attested, not computed
    span: tuple | None = None  # byte offsets
    reason: str = ""


def _trim_final_newline(data: bytes):
    if data.endswith(b"\n"):
        return data[:-1], True
    return data, False


def _crlf_to_lf(data: bytes):
    if b"\r\n" in data:
        return data.replace(b"\r\n", b"\n"), True
    return data, False


CANONICAL_RULES = {
    "v1": [
        ("crlf_to_lf", _crlf_to_lf),
        ("trim_final_newline", _trim_final_newline),
    ],
}


def _canonicalise(data: bytes, rule_version):
    fired = []
    for name, fn in CANONICAL_RULES[rule_version]:
        data, did = fn(data)
        if did:
            fired.append(name)
    return data, fired


def fidelity_line(retrieved: bytes, source: bytes, span_start=None,
                  span_end=None, canonical_rule_version=None,
                  rule_predates_attested_by=None):
    """Grade retrieved bytes against source[span_start:span_end].

    Offsets are byte offsets. rule_predates_attested_by names the seat
    attesting the rule version predates this comparison; it is an
    attested field riding in the stamp, not a computed fact.
    """
    if not isinstance(retrieved, (bytes, bytearray)) or not isinstance(source, (bytes, bytearray)):
        return FidelityVerdict("ungraded", reason="contract is bytes; convert and stamp at caller")
    retrieved, source = bytes(retrieved), bytes(source)
    if span_start is None or span_end is None:
        return FidelityVerdict("ungraded", reason="missing offsets")
    if isinstance(span_start, bool) or isinstance(span_end, bool) \
            or not isinstance(span_start, int) or not isinstance(span_end, int):
        return FidelityVerdict("ungraded", reason="offsets must be ints, never bools")
    if not (0 <= span_start <= span_end <= len(source)):
        return FidelityVerdict("ungraded", span=(span_start, span_end),
                               reason="offsets outside source")
    span_bytes = source[span_start:span_end]
    if span_start == span_end:
        return FidelityVerdict("ungraded", span=(span_start, span_end),
                               reason="empty span grades nothing")

    if retrieved == span_bytes:
        return FidelityVerdict("raw_pass", span=(span_start, span_end))

    fired_r, fired_s, fired, explaining = [], [], [], []
    if canonical_rule_version is not None:
        if canonical_rule_version not in CANONICAL_RULES:
            return FidelityVerdict("ungraded", span=(span_start, span_end),
                                   rule_version=canonical_rule_version,
                                   reason="unknown canonical rule version")
        canon_retrieved, fired_r = _canonicalise(retrieved, canonical_rule_version)
        canon_span, fired_s = _canonicalise(span_bytes, canonical_rule_version)
        order = [n for n, _ in CANONICAL_RULES[canonical_rule_version]]
        fired = sorted(set(fired_r) | set(fired_s), key=order.index)
        explaining = sorted(set(fired_r) ^ set(fired_s), key=order.index)
        if canon_retrieved == canon_span:
            stamp = dict(fired_retrieved=fired_r, fired_source=fired_s,
                         transforms_fired=fired,
                         transforms_explaining=explaining,
                         rule_version=canonical_rule_version,
                         span=(span_start, span_end))
            if not (isinstance(rule_predates_attested_by, str)
                    and rule_predates_attested_by.strip()):
                return FidelityVerdict(
                    "ungraded", **stamp,
                    reason="canonical match, rule-predates not attested")
            return FidelityVerdict(
                "canonical_pass", **stamp,
                rule_predates_attested_by=rule_predates_attested_by)

    # Boundary ambiguity: exact source bytes at a neighbouring span.
    for shift_start, shift_end in ((span_start - 1, span_end - 1),
                                   (span_start + 1, span_end + 1),
                                   (span_start - 1, span_end),
                                   (span_start, span_end + 1),
                                   (span_start + 1, span_end),
                                   (span_start, span_end - 1)):
        if 0 <= shift_start <= shift_end <= len(source):
            if retrieved == source[shift_start:shift_end] and retrieved != b"":
                return FidelityVerdict(
                    "boundary_ambiguity", fired_retrieved=fired_r,
                    fired_source=fired_s, transforms_fired=fired,
                    transforms_explaining=explaining,
                    rule_version=canonical_rule_version,
                    span=(span_start, span_end),
                    reason=f"exact at neighbouring span {(shift_start, shift_end)}")

    if canonical_rule_version is None:
        return FidelityVerdict("fail", span=(span_start, span_end),
                               reason="not raw-exact, no canonical rule declared")
    return FidelityVerdict("fail", fired_retrieved=fired_r,
                           fired_source=fired_s, transforms_fired=fired,
                           transforms_explaining=explaining,
                           rule_version=canonical_rule_version,
                           span=(span_start, span_end),
                           reason="differs after canonicalisation")
