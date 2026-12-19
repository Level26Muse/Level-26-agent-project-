#!/usr/bin/env python3
"""No-hard-drive joint tests. Withdrawal: any decide() without a
fresh search, a receipt answering alone, an abstain case deciding
(veto/hedge/stale/duplicate-independence included), a forged or
unkeyed receipt verifying, a threshold lowered after construction,
or a drawer above working-but-certified withdraws the joint.

Qwen re-grade Dec 18, 2026 (252e1ea6) breaks covered by name:
stale fail-open + TypeError + future + .days threshold; role-reversal
not a veto; hedge-only deciding at 0.8075; unkeyed receipt seal
forged to proven; identical quote under two families deciding;
_min_families=1 assignment deciding on one family."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from no_hard_drive import NoHardDrive, Receipt, Source

CLAIM = "The sky is blue"
GOOD = [Source("a", "weather", "The sky is blue today"),
        Source("b", "optics", "The sky is blue on clear days")]
KEY = "test-receipt-key"

def mind(sources, **kw):
    kw.setdefault("hmac_key", KEY)
    calls = []
    def searcher(q):
        calls.append(q)
        return list(sources() if callable(sources) else sources)
    return NoHardDrive(searcher, **kw), calls

def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    assert cond, name

# decide: 2 independent families, capped below proven
m, calls = mind(GOOD)
r = m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
check("decide 2 families", r.decision == "decide")
check("drawer capped certified, never proven",
      r.drawer == "working-but-certified")
check("searched once", len(calls) == 1)
check("receipt verifies under key", r.verify(KEY))
check("receipt fails without key (fail closed)", not r.verify())
check("receipt fails under wrong key", not r.verify("wrong"))
check("receipt holds hashes not quotes",
      all(len(e[2]) == 64 for e in r.entries)
      and CLAIM not in str(r.entries))

# no cache: every ask searches; changed world changes answer
world = {"s": list(GOOD)}
m, calls = mind(lambda: world["s"])
assert m.decide(CLAIM).decision == "decide"
world["s"] = []
r = m.decide(CLAIM)
check("second ask re-searched", len(calls) == 2)
check("empty fresh search abstains (no stored truth)",
      r.decision == "abstain" and r.drawer == "disputed")

# abstain cases, each must not decide
cases = [
    ("no sources", []),
    ("one family only", GOOD[:1]),
    ("same family twice is echo", [GOOD[0],
     Source("c", "weather", "The sky is blue again today")]),
    ("case-variant family is echo", [GOOD[0],
     Source("c", "Weather", "The sky is blue again today")]),
    ("identical quote, two families, one witness",
     [Source("a", "weather", "The sky is blue today"),
      Source("b", "optics", "The sky is blue today")]),
    ("identical quote normalised, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("b", "optics", "the sky  is blue today.")]),
    ("same source id, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("a", "optics", "The sky is blue on clear days")]),
    ("attribution only", [Source("a", "weather", "He claims the sky is blue"),
                          Source("b", "optics", "The sky is blue, according to John")]),
    ("question only", [Source("a", "weather", "Is the sky blue?"),
                       Source("b", "optics", "Is the sky blue today?")]),
    ("hypothetical only", [Source("a", "weather", "If the sky is blue we sail"),
                           Source("b", "optics", "Suppose the sky is blue")]),
    ("hedge only, two families (0.8075 does not decide)",
     [Source("a", "weather", "Maybe the sky is blue"),
      Source("b", "optics", "Maybe the sky is blue today")]),
    ("hedge plus one asserted family",
     [Source("a", "weather", "Maybe the sky is blue"), GOOD[1]]),
    ("contradiction beats support", GOOD + [
        Source("c", "satellite", "The sky is not blue today")]),
    ("semantic negation", GOOD + [
        Source("c", "satellite", "It is false that the sky is blue")]),
]
for name, srcs in cases:
    m, _ = mind(srcs)
    r = m.decide(CLAIM)
    check(f"abstain: {name}", r.decision == "abstain" and r.drawer == "disputed")

# role-reversal: flag alone abstains, and VETOES beside asserting families
m, _ = mind([Source("a", "news", "The man bit the dog by accident"),
             Source("b", "court", "The man bit the dog yesterday")])
r = m.decide("The dog bit the man")
check("abstain: role-reversal flag", r.decision == "abstain")
m, _ = mind([Source("a", "news", "The dog bit the man today"),
             Source("b", "court", "The dog bit the man yesterday"),
             Source("c", "wire", "The man bit the dog by accident")])
r = m.decide("The dog bit the man")
check("abstain: role-reversal vetoes asserting families",
      r.decision == "abstain" and "veto" in r.reason)

# stale gate fails closed (max_age set): every bad-time shape abstains,
# recorded in entries, never counted, never crashes
def stale_case(name, observed, searched, max_age=30):
    m, _ = mind([Source("a", "weather", "The sky is blue today",
                        observed_at=observed),
                 Source("b", "optics", "The sky is blue on clear days",
                        observed_at=observed)],
                max_age_days=max_age)
    r = m.decide(CLAIM, searched_at=searched)
    check(f"abstain stale fail-closed: {name}",
          r.decision == "abstain" and len(r.entries) == 2)

stale_case("old", "2026-01-01T00:00:00Z", "2026-12-18T22:53:00Z")
stale_case("unparseable observed", "not-a-date", "2026-12-18T22:53:00Z")
stale_case("missing observed", "", "2026-12-18T22:53:00Z")
stale_case("date-only naive observed", "2026-12-18", "2026-12-18T22:53:00Z")
stale_case("naive observed, aware searched",
           "2026-12-18T22:00:00", "2026-12-18T22:53:00Z")
stale_case("aware observed, naive searched",
           "2026-12-18T22:00:00Z", "2026-12-18T22:53:00")
stale_case("missing searched_at", "2026-12-18T22:00:00Z", "")
stale_case("future-dated observed",
           "2027-01-01T00:00:00Z", "2026-12-18T22:53:00Z")
# exact age, not whole days: 30d + 1h exceeds a 30-day gate
stale_case("30d1h exceeds 30d gate",
           "2026-11-18T21:53:00Z", "2026-12-18T22:53:00Z")
# fresh aware sources inside the gate still decide
m, _ = mind([Source("a", "weather", "The sky is blue today",
                    observed_at="2026-12-18T22:00:00Z"),
             Source("b", "optics", "The sky is blue on clear days",
                    observed_at="2026-12-01T22:53:00Z")],
            max_age_days=30)
r = m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
check("decide: fresh aware sources inside gate", r.decision == "decide")

# receipt alone never answers; tampered/forged receipts fail verify
m, _ = mind(GOOD)
r = m.decide(CLAIM)
check("receipt alone abstains", m.answer_from_receipt(r)[0] == "abstain")
tampered = Receipt(r.claim_hash, r.query_hash, r.searched_at, "decide",
                   "proven", r.reason, r.families, r.entries, r.receipt_hash)
check("tampered receipt fails verify", not tampered.verify(KEY))
check("tampered receipt abstains",
      m.answer_from_receipt(tampered)[0] == "abstain")
forged_unkeyed = Receipt(r.claim_hash, r.query_hash, r.searched_at,
                         "decide", "proven", r.reason, r.families,
                         r.entries).sealed()
check("forged proven, unkeyed seal, fails verify",
      not forged_unkeyed.verify(KEY) and not forged_unkeyed.verify())
forged_wrong_key = Receipt(r.claim_hash, r.query_hash, r.searched_at,
                           "decide", "proven", r.reason, r.families,
                           r.entries).sealed("attacker-key")
check("forged proven, wrong key, fails verify",
      not forged_wrong_key.verify(KEY))
check("forged receipt abstains",
      m.answer_from_receipt(forged_wrong_key)[0] == "abstain")
# unkeyed mind: receipt unauthenticated, verify fails closed, still abstains
m2, _ = mind(GOOD, hmac_key=None)
r2 = m2.decide(CLAIM)
check("unkeyed receipt does not verify", not r2.verify() and not r2.receipt_hash)
check("unkeyed receipt abstains", m2.answer_from_receipt(r2)[0] == "abstain")

# thresholds are invariants: refused low at construction, frozen after
for kw in ({"min_families": 1}, {"min_support": 0.5},
           {"min_support": 0.99}, {"max_age_days": -1}):
    try:
        mind(GOOD, **kw)
        check(f"threshold refused {kw}", False)
    except ValueError:
        check(f"threshold refused {kw}", True)
m, _ = mind(GOOD)
for attr, val in (("_min_families", 1), ("_min_support", 0.0),
                  ("_max_age_days", None), ("cache", {})):
    try:
        setattr(m, attr, val)
        check(f"frozen: {attr} assignment refused", False)
    except AttributeError:
        check(f"frozen: {attr} assignment refused", True)
check("no cache attribute", not hasattr(m, "cache")
      and not hasattr(m, "__dict__"))

print("no-hard-drive tests ALL PASS")
