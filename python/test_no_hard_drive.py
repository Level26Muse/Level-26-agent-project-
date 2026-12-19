#!/usr/bin/env python3
"""No-hard-drive joint tests. Withdrawal: any decide() without a
fresh search, a receipt answering alone, an abstain case deciding,
or a drawer above working-but-certified withdraws the joint."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from no_hard_drive import NoHardDrive, Receipt, Source

CLAIM = "The sky is blue"
GOOD = [Source("a", "weather", "The sky is blue today"),
        Source("b", "optics", "The sky is blue on clear days")]

def mind(sources, **kw):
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
check("receipt verifies", r.verify())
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
    ("attribution only", [Source("a", "weather", "He claims the sky is blue"),
                          Source("b", "optics", "The sky is blue, according to John")]),
    ("question only", [Source("a", "weather", "Is the sky blue?"),
                       Source("b", "optics", "Is the sky blue today?")]),
    ("hypothetical only", [Source("a", "weather", "If the sky is blue we sail"),
                           Source("b", "optics", "Suppose the sky is blue")]),
    ("contradiction beats support", GOOD + [
        Source("c", "satellite", "The sky is not blue today")]),
    ("semantic negation", GOOD + [
        Source("c", "satellite", "It is false that the sky is blue")]),
    ("role reversal flag", None),  # filled below, different claim
]
for name, srcs in cases:
    if srcs is None:
        continue
    m, _ = mind(srcs)
    r = m.decide(CLAIM)
    check(f"abstain: {name}", r.decision == "abstain" and r.drawer == "disputed")

m, _ = mind([Source("a", "news", "The man bit the dog by accident"),
             Source("b", "court", "The man bit the dog yesterday")])
r = m.decide("The dog bit the man")
check("abstain: role-reversal flag", r.decision == "abstain")

# stale sources recorded, never counted
m, _ = mind([Source("a", "weather", "The sky is blue today",
                    observed_at="2026-01-01T00:00:00Z"),
             Source("b", "optics", "The sky is blue on clear days",
                    observed_at="2026-01-01T00:00:00Z")],
            max_age_days=30)
r = m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
check("abstain: stale only", r.decision == "abstain" and len(r.entries) == 2)

# receipt alone never answers; tampered receipt fails verify
m, _ = mind(GOOD)
r = m.decide(CLAIM)
check("receipt alone abstains", m.answer_from_receipt(r)[0] == "abstain")
tampered = Receipt(r.claim_hash, r.query_hash, r.searched_at, "decide",
                   "proven", r.reason, r.families, r.entries, r.receipt_hash)
check("tampered receipt fails verify", not tampered.verify())
check("tampered receipt abstains",
      m.answer_from_receipt(tampered)[0] == "abstain")

# no truth store to attach
check("no cache attribute", not hasattr(m, "cache")
      and not hasattr(m, "__dict__"))
try:
    m.cache = {}
    check("slots block cache", False)
except AttributeError:
    check("slots block cache", True)

print("no-hard-drive tests ALL PASS")
