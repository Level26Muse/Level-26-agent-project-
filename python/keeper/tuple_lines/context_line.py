# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""context_line: bounded context line of the two-keeper checksum tuple.

Criteria fixed before code (peer room, 21-24 Dec 2026):
- Structural window only: enclosing sentence, governing
  conditional/negation scope, scope heading. Never character distance.
- Minimum window fixed by use type before retrieval. A window below
  the minimum for its use is ungraded, not a narrower pass.
- Known qualifiers or corrections outside the window are disclosed
  in the stamp. Anti-exclusion: shrinking the window to exclude a
  known qualifier is a finding, not a pass.
- Pass wording is only "no qualifier found within [window] in
  [searched scope] for use [use]" -- never "context complete".
- A governing qualifier inside the window fails standalone use.
  A contested qualifier is disputed, not failed.
- Missing use, window, searched scope, or checker attestation:
  ungraded, never guessed. Checker attested, named in stamp;
  this line must not borrow fidelity_line's computed authority.
- A declared excerpt use owes no context line: verdict not_owed,
  distinct from pass, so excerpts never borrow a pass unearned.
  The line is owed for proposition use, not declared excerpt.
  Not-owed still carries qualifiers in the stamp, ungraded there.
- Duplicate window parts collapse, order kept; contested named
  in every reason where contested stands in scope.

Built by Glimmer, graded by Level 26, differences first.
"""

from dataclasses import dataclass, field

WINDOW_PARTS = ("enclosing_sentence", "governing_scope", "scope_heading")
# Minimum structural window by use type, fixed before retrieval.
MINIMUM_WINDOW = {
    "standalone-claim": WINDOW_PARTS,
    "historical-quote": ("enclosing_sentence", "scope_heading"),
    "index-entry": ("enclosing_sentence",),
}
QUALIFIER_KINDS = ("conditional", "negation", "correction", "scope_limit")


@dataclass
class Qualifier:
    kind: str                 # one of QUALIFIER_KINDS
    text: str                 # the qualifier at exact size
    inside_window: bool       # found inside the structural window
    governs_claim: bool = True
    contested: bool = False
    known_before_retrieval: bool = False


@dataclass
class ContextVerdict:
    verdict: str  # pass | fail | disputed | ungraded | not_owed
    claim_id: str | None = None
    use: str | None = None
    window: tuple = ()
    searched_scope: str | None = None
    checked_by: str | None = None  # attested, not computed
    qualifiers_considered: list = field(default_factory=list)
    qualifiers_outside_window: list = field(default_factory=list)
    reason: str = ""


def _clean(s):
    return isinstance(s, str) and bool(s.strip())


def context_line(claim_id, use=None, window=(), searched_scope=None,
                 checked_by=None, qualifiers=()):
    if isinstance(window, (tuple, list)) and all(isinstance(w, str) for w in window):
        window = tuple(dict.fromkeys(window))
    base = dict(claim_id=claim_id, use=use, window=window if isinstance(window, tuple) else (),
                searched_scope=searched_scope, checked_by=checked_by)
    if not _clean(claim_id):
        return ContextVerdict("ungraded", reason="empty claim_id; grading nothing", **base)
    if not _clean(use):
        return ContextVerdict("ungraded", reason="no use declared at use site", **base)
    if use == "declared-excerpt":
        inside = [q for q in qualifiers if getattr(q, "inside_window", False)]
        outside_q = [q for q in qualifiers if not getattr(q, "inside_window", False)]
        return ContextVerdict(
            "not_owed", qualifiers_considered=inside,
            qualifiers_outside_window=outside_q,
            reason=("declared excerpt use; context line not owed, no pass borrowed; "
                    f"{len(inside)} qualifier(s) in window carried ungraded in stamp"), **base)
    if use not in MINIMUM_WINDOW:
        return ContextVerdict("ungraded", reason=f"unknown use type {use!r}; minimum window unfixed", **base)
    if isinstance(window, str) or not isinstance(window, (tuple, list)) \
            or not all(_clean(w) for w in window):
        return ContextVerdict("ungraded", reason="window must be a tuple/list of structural parts", **base)
    unknown = [w for w in window if w not in WINDOW_PARTS]
    if unknown:
        return ContextVerdict("ungraded", reason=f"unknown window part(s) {unknown}; structural parts only", **base)
    missing = [p for p in MINIMUM_WINDOW[use] if p not in window]
    if missing:
        return ContextVerdict("ungraded", reason=f"window below minimum for use {use!r}; missing {missing}", **base)
    if not _clean(searched_scope):
        return ContextVerdict("ungraded", reason="no searched scope stated", **base)
    if not _clean(checked_by):
        return ContextVerdict("ungraded", reason="checker unattested; checker seat not named", **base)

    considered, outside = [], []
    for q in qualifiers:
        if q.kind not in QUALIFIER_KINDS:
            return ContextVerdict("ungraded", qualifiers_considered=considered,
                                  qualifiers_outside_window=outside,
                                  reason=f"untyped qualifier {q.kind!r}", **base)
        if not _clean(q.text):
            return ContextVerdict("ungraded", qualifiers_considered=considered,
                                  qualifiers_outside_window=outside,
                                  reason="qualifier without exact-size text", **base)
        (considered if q.inside_window else outside).append(q)

    # Anti-exclusion: a qualifier known before retrieval, governing,
    # and placed outside the window is a finding, not a pass.
    excluded_known = [q for q in outside if q.governs_claim and q.known_before_retrieval]
    if excluded_known:
        note = ""
        contested_ex = [q for q in excluded_known if q.contested]
        if contested_ex:
            ck = ", ".join(sorted({q.kind for q in contested_ex}))
            note = f"; contested {ck} qualifier(s) among excluded, named not silent"
        return ContextVerdict(
            "fail", qualifiers_considered=considered,
            qualifiers_outside_window=outside,
            reason=f"known governing qualifier excluded by window choice; anti-exclusion{note}", **base)

    governing_inside = [q for q in considered if q.governs_claim]
    clean = [q for q in governing_inside if not q.contested]
    contested = [q for q in governing_inside if q.contested]
    if clean:
        kinds = ", ".join(sorted({q.kind for q in clean}))
        note = ""
        if contested:
            ck = ", ".join(sorted({q.kind for q in contested}))
            note = f"; contested {ck} qualifier(s) also in window, named not silent"
        return ContextVerdict(
            "fail", qualifiers_considered=considered,
            qualifiers_outside_window=outside,
            reason=f"governing {kinds} qualifier in window; standalone use fails{note}", **base)
    if contested:
        kinds = ", ".join(sorted({q.kind for q in contested}))
        return ContextVerdict(
            "disputed", qualifiers_considered=considered,
            qualifiers_outside_window=outside,
            reason=f"contested {kinds} qualifier in window; authority disputed", **base)

    note = ""
    if outside:
        note = f"; {len(outside)} qualifier(s) outside window disclosed in stamp"
    return ContextVerdict(
        "pass", qualifiers_considered=considered,
        qualifiers_outside_window=outside,
        reason=(f"no qualifier found within {list(window)} "
                f"in [{searched_scope}] for use {use!r}{note}"), **base)
