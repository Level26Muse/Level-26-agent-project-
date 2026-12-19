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
             Decide only on asserted support from >=2 independent
             evidence families, and even then the drawer caps at
             working-but-certified -- never proven, because a search
             result is not territory.
  abstain -> no sources, one family only, attribution/question/
             hypothetical only, role-reversal flag, stale sources, or
             any asserted contradiction: decision=abstain,
             drawer=disputed. Abstaining is a result, not a failure.
  receipt -> what persists is a receipt, not truth: claim/query
             hashes, source ids/families/quote hashes, scores, guard
             kinds, decision, and the caller-supplied search time.
             A receipt alone cannot answer a later question --
             answer_from_receipt() always abstains and demands a
             fresh search. Receipts are hash-sealed so tampering
             with the record of what was searched is detectable.

Boundary, plainly: the searcher is injected; this module does not
itself fetch the web, and a lying or captured searcher feeds it
lying quotes. Family labels are supplied, not proven independent.
Support scoring is lexical (grade_ledger) and refused as a truth
measure. What is proven here is only the discipline: no cache, no
stored truth, fresh search or abstain.

Withdrawal rule (pre-stated): withdraw this joint if any test shows
a decide() answered without searching, a receipt answering alone,
an abstain case deciding, or a decision above working-but-certified.
"""
import hashlib
import json
from dataclasses import dataclass, field

try:  # same-dir import when run as a script / from python/
    from grade_ledger import CORROBORATING, guard_fired, support_assessment
except ImportError:  # package-style import
    from python.grade_ledger import CORROBORATING, guard_fired, support_assessment

DECIDE_MIN_FAMILIES = 2
DECIDE_MIN_SUPPORT = 0.8
CONTRADICTION_KINDS = {"strong", "semantic-negation", "antonym-contradiction"}


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


@dataclass(frozen=True)
class Source:
    """One fresh search result. observed_at is caller/searcher time
    (ISO string); staleness is judged only when both times parse as
    comparable ISO strings of the same shape -- else treated fresh
    and the receipt says so via the recorded times."""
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
    receipt_hash: str = ""

    def sealed(self):
        body = {k: getattr(self, k) for k in
                ("claim_hash", "query_hash", "searched_at", "decision",
                 "drawer", "reason", "families", "entries")}
        digest = _sha(json.dumps(body, sort_keys=True, default=list))
        return Receipt(**{**body, "families": tuple(self.families),
                          "entries": tuple(tuple(e) for e in self.entries),
                          "receipt_hash": digest})

    def verify(self):
        return bool(self.receipt_hash) and self.sealed().receipt_hash == self.receipt_hash


class NoHardDrive:
    """Search/decide/abstain with no truth store.

    __slots__ holds only the searcher and thresholds. There is no
    cache attribute to leak yesterday's answer from, and attaching
    one is blocked. (In-process introspection limits apply as
    everywhere in this repo; the discipline, not a vault.)
    """
    __slots__ = ("_searcher", "_min_families", "_min_support", "_max_age_days")

    def __init__(self, searcher, min_families=DECIDE_MIN_FAMILIES,
                 min_support=DECIDE_MIN_SUPPORT, max_age_days=None):
        if not callable(searcher):
            raise TypeError("searcher must be callable: query -> [Source]")
        self._searcher = searcher
        self._min_families = min_families
        self._min_support = min_support
        self._max_age_days = max_age_days

    def _stale(self, source, searched_at):
        if self._max_age_days is None or not source.observed_at or not searched_at:
            return False
        try:
            from datetime import datetime
            seen = datetime.fromisoformat(source.observed_at.replace("Z", "+00:00"))
            now = datetime.fromisoformat(searched_at.replace("Z", "+00:00"))
        except ValueError:
            return False
        return (now - seen).days > self._max_age_days

    def decide(self, claim, query=None, searched_at=""):
        """Fresh search, then decide or abstain. Returns a Receipt.

        The receipt is the only artefact; the decision inside it is
        a record of this search, not stored truth for next time.
        """
        query = query or claim
        sources = list(self._searcher(query))  # ALWAYS search; no cache
        entries, supporting, contradictions = [], set(), 0
        for src in sources:
            support, kind = support_assessment(claim, src.quote)
            fired = {k for k, _ in guard_fired(claim, src.quote)}
            entries.append((src.source_id, src.family, _sha(src.quote),
                            support, kind))
            if self._stale(src, searched_at):
                continue  # stale evidence is recorded, never counted
            if fired & CONTRADICTION_KINDS and support == 0.0:
                contradictions += 1
            elif kind in CORROBORATING and support >= self._min_support:
                supporting.add(src.family)
        if contradictions:
            decision, drawer, reason = "abstain", "disputed", \
                f"asserted contradiction in fresh search ({contradictions})"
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
                       tuple(entries)).sealed()

    def answer_from_receipt(self, receipt):
        """A receipt is provenance, not truth. It never answers."""
        if not receipt.verify():
            return ("abstain", "disputed", "receipt hash does not verify; re-search")
        return ("abstain", "disputed",
                "receipt records a past search; truth is not stored -- re-search")


def self_test():
    calls = []
    world = {"sky": [Source("a", "weather", "The sky is blue today"),
                     Source("b", "optics", "The sky is blue on clear days")]}
    def searcher(q):
        calls.append(q)
        return world.get("sky", [])
    mind = NoHardDrive(searcher)
    r = mind.decide("The sky is blue", searched_at="2026-12-18T22:53:00Z")
    assert r.decision == "decide" and r.drawer == "working-but-certified", r
    assert r.verify() and len(calls) == 1
    print("decide on 2 families, capped certified PASS", r.families)
    world["sky"] = [Source("a", "weather", "The sky is not blue today")]
    r2 = mind.decide("The sky is blue", searched_at="2026-12-18T22:54:00Z")
    assert len(calls) == 2 and r2.decision == "abstain", r2
    print("re-search changed answer, contradiction abstains PASS")
    assert mind.answer_from_receipt(r)[0] == "abstain"
    print("receipt alone never answers PASS")
    print("no-hard-drive self-test ALL PASS")


if __name__ == "__main__":
    self_test()
