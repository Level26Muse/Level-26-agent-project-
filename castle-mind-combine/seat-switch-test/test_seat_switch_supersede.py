#!/usr/bin/env python3
"""Seat-switch test for SUPERSEDED claims — the gap Claude named when
she closed the combined Mind's end-to-end check (Script Mind room,
Message 71, Dec 31, 2026, 00:05 CST).

Her check ran 30 random histories, 311 claims, nothing lost — but she
stated plainly that none of the 311 claims had been superseded, so
switching seats across a supersession was untested. This test closes
that gap, against the REAL Nursery (the public repo's nursery.py, the
same file Claude used), not a double: the supersession lives in the
Nursery's state, so only the real file can say whether it survives.

Four scenarios, each a sequence of Mind sessions over one throwaway
home, seated sessions always handed a FRESH Nursery instance (whose
state Mind's wake rolls back from the bundle — the real restart road):

  1. Main: claim A is born and rooted seated, promoted to "working",
     then superseded onto successor B through the Nursery's own
     fence (Mind.replace files the Mind's request; the other fence
     roots file theirs through Nursery.request_supersession — the
     Mind never signs for anyone else — and a second Mind.replace
     executes). Then: seat-less session, seated restart, a second
     seat-less save, seated restart. The supersession, the
     successor's standing, and the spent roots that travelled must
     be identical at every restart; the second seat-less save must
     not resurrect the superseded original.
  2. Supersede attempted while seat-less: Mind.replace in a seat-less
     session must mark nothing and lose nothing; on reattach the
     docketed supersede files exactly once, as the Mind's standing
     request, and the fence can still be completed afterwards.
  3. A superseded claim carrying an open contradiction: celia's
     doubt on A must travel to B exactly once (never lost, never
     duplicated — including across seat switches, where a re-filed
     supersede would carry it a second time), and B must read
     "disputed" in both the Nursery's view and the Mind's.
  4. The sole-author door: an unpromoted claim whose only creation
     root is the Mind supersedes in a single Mind.replace, and that
     too must survive the seat switch.

The Nursery file is imported READ-ONLY from the sealed experiment
package; bytecode writing is disabled so the import leaves no trace
there, and every Mind home below is a tempdir. Nothing under the
experiment folder is written.

Usage:
  python3 test_seat_switch_supersede.py            # against ../mind.py
  python3 test_seat_switch_supersede.py <mind.py>  # against another copy

Exit 0 = pass, 1 = fail.
"""

import importlib.machinery
import importlib.util
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True          # the sealed folder stays untouched

HERE = Path(__file__).resolve().parent
TARGET = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / "mind.py"
NURSERY_DIR = (Path.home() / "workspace" / "castle-memory-test"
               / "castle-memory-test" / "castle")
sys.path.insert(0, str(NURSERY_DIR))
from nursery import Nursery             # noqa: E402  (read-only import)

loader = importlib.machinery.SourceFileLoader("mind_under_test", str(TARGET))
spec = importlib.util.spec_from_loader("mind_under_test", loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)
Mind = mod.Mind

failures = []
checks = 0


def check(label, condition, observed):
    global checks
    checks += 1
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}: {observed}")
    if not condition:
        failures.append(label)


def attempts(mod):
    pairs = [("drinking water", "a river flood plain"),
             ("cool food", "a dry village"),
             ("light indoors", mod.HOME),
             ("raised water", "a mountain hamlet"),
             ("told time", mod.HOME),
             ("warm room", "a northern winter town"),
             ("cooked food", "a crowded camp"),
             ("far message", "a small island")]
    pairs += [(w, p) for w in mod.WANTS for p in mod.PLACES]
    seen, out = set(), []
    for pair in pairs:
        if pair not in seen:
            seen.add(pair)
            out.append(pair)
    return out


TRIES = attempts(mod)


def invent(mind, skip_keys=()):
    for want, place in TRIES:
        claim, _lines = mind.invent(want, place)
        if claim is not None and claim["key"] not in skip_keys:
            return claim
    return None


def find_claim(mind, key):
    return next((c for c in mind.m["inventions"] if c["key"] == key), None)


def nursery_dump(nursery):
    """The per-claim state this test answers for, nothing else."""
    out = {}
    for key, a in sorted(nursery.associations.items()):
        out[key] = {"status": a.status, "superseded_by": a.superseded_by,
                    "supersedes": list(a.supersedes),
                    "consumed": sorted(a.consumed_roots),
                    "contradictions": sorted(a.contradictions),
                    "roots": sorted(nursery.root_keys_for(key))}
    return out


def promote_via_reports(mind, claim):
    mind.report(claim, "ada", "I built it as drawn and it held.")
    mind.report(claim, "bruno", "I tried it independently; it held for me too.")


def fence_supersede(mind, nursery, old, new, reason):
    """Drive a supersession through the Nursery's own fence, the way
    the combined Mind is built to: the Mind asks (its replace files
    its own request), the other fence roots file their requests under
    their own names, and the Mind asks again — the second ask is the
    execution, once every promotion-time root has acted (path b)."""
    first = mind.replace(old, new, reason)
    after_first = nursery.status(old["key"])
    nursery.request_supersession(old["key"], new["key"],
                                 source_id="ada", reason="agreed")
    nursery.request_supersession(old["key"], new["key"],
                                 source_id="bruno", reason="agreed")
    second = mind.replace(old, new, reason)
    return first, after_first, second


# ----------------------------------------------------------------------
print(f"Module under test: {TARGET}")
print(f"Nursery (read-only): {NURSERY_DIR / 'nursery.py'}")

print("\nScenario 1 — promoted claim superseded through the fence, "
      "then seat-switched twice:")
home = tempfile.mkdtemp(prefix="seat-switch-supersede-1-")
n1 = Nursery()
m1 = Mind(home, seed=7, nursery=n1)
m1.wake()
a = invent(m1)
b = invent(m1, skip_keys={a["key"]})
if a is None or b is None:
    print("FAIL: scenario 1 could not invent two claims; cannot be built.")
    sys.exit(1)
key_a, key_b = a["key"], b["key"]
promote_via_reports(m1, a)
check("s1: the Nursery holds A at 'working' after two outside reports",
      n1.status(key_a) == "working", f"nursery={n1.status(key_a)!r}")
check("s1: the Mind agrees A is 'working'",
      m1.status(a) == "working", f"mind={m1.status(a)!r}")
spent_before = sorted(n1.associations[key_a].consumed_roots)
check("s1: promotion spent A's roots (they are on the record to travel)",
      len(spent_before) == 3, f"consumed={spent_before}")
first, after_first, second = fence_supersede(m1, n1, a, b, "a better design")
check("s1: the Mind's first replace only files its fence request",
      first is False and after_first == "working",
      f"first={first}, nursery after first={after_first!r}")
check("s1: once the fence completes, the second replace executes",
      second is True, f"second={second}")
check("s1: the Nursery marks A 'superseded' by B",
      n1.status(key_a) == "superseded"
      and n1.associations[key_a].superseded_by == key_b,
      f"status={n1.status(key_a)!r}, superseded_by={n1.associations[key_a].superseded_by!r}")
check("s1: the canonical head of A is B",
      n1.canonical_head(key_a) == key_b, f"head={n1.canonical_head(key_a)!r}")
check("s1: B records that it supersedes A",
      n1.associations[key_b].supersedes == [key_a],
      f"supersedes={n1.associations[key_b].supersedes}")
check("s1: A's spent roots travelled to B exactly (none lost, none doubled)",
      sorted(n1.associations[key_b].consumed_roots) == spent_before,
      f"B consumed={sorted(n1.associations[key_b].consumed_roots)}")
check("s1: the Mind marks A replaced by B and reads it 'superseded'",
      a["replaced_by"] == b["id"] and m1.status(a) == "superseded",
      f"replaced_by={a['replaced_by']}, mind={m1.status(a)!r}")
check("s1: the Mind's word on B matches the Nursery's exactly",
      m1.status(b) == n1.status(key_b),
      f"mind={m1.status(b)!r}, nursery={n1.status(key_b)!r}")
dump1 = nursery_dump(n1)
m1.sleep()

m2 = Mind(home, seed=7)                     # seat-less session
c = invent(m2, skip_keys={key_a, key_b})
a2 = find_claim(m2, key_a)
check("s1: seat-less, the Mind still reads A 'superseded' from its own record",
      a2 is not None and m2.status(a2) == "superseded",
      f"mind={m2.status(a2) if a2 else None!r}")
check("s1: seat-less work still gets made (a third invention)",
      c is not None and len(m2.m["inventions"]) == 3,
      f"inventions={len(m2.m['inventions'])}")
m2.sleep()

n3 = Nursery()                              # reattach: fresh Nursery,
m3 = Mind(home, seed=7, nursery=n3)         # rolled back from the bundle
dump3 = nursery_dump(n3)
check("s1: after the seat-less gap, A and B in the Nursery are byte-identical "
      "to the moment of supersession",
      all(dump3[k] == dump1[k] for k in (key_a, key_b)),
      f"A={dump3[key_a]}, B={dump3[key_b]}")
check("s1: the seat-less session's invention reached the Nursery on reattach",
      c is not None and dump3.get(c["key"], {}).get("status") == "quarantine",
      f"C={dump3.get(c['key']) if c else None}")
a3, b3 = find_claim(m3, key_a), find_claim(m3, key_b)
check("s1: after reattach the Mind reads A 'superseded' and B as the Nursery does",
      m3.status(a3) == "superseded" and m3.status(b3) == n3.status(key_b),
      f"A={m3.status(a3)!r}, B mind={m3.status(b3)!r} nursery={n3.status(key_b)!r}")
check("s1: replay across the gap refused nothing",
      m3.seat.refusals == [], f"refusals={m3.seat.refusals}")
m3.sleep()

m4 = Mind(home, seed=7)                     # second seat-less save
m4.sleep()
n5 = Nursery()
m5 = Mind(home, seed=7, nursery=n5)
dump5 = nursery_dump(n5)
a5 = find_claim(m5, key_a)
check("s1: a second seat-less save does not resurrect A — the whole Nursery "
      "state is unchanged",
      dump5 == dump3, f"claims={sorted(dump5)}")
check("s1: A is still 'superseded' in both records after the second save",
      n5.status(key_a) == "superseded" and m5.status(a5) == "superseded",
      f"nursery={n5.status(key_a)!r}, mind={m5.status(a5)!r}")
m5.sleep()

# ----------------------------------------------------------------------
print("\nScenario 2 — supersede attempted while seat-less:")
home = tempfile.mkdtemp(prefix="seat-switch-supersede-2-")
n1 = Nursery()
m1 = Mind(home, seed=7, nursery=n1)
m1.wake()
a = invent(m1)
promote_via_reports(m1, a)
key_a = a["key"]
m1.sleep()

m2 = Mind(home, seed=7)                     # seat-less
b = invent(m2, skip_keys={key_a})
a2 = find_claim(m2, key_a)
key_b = b["key"]
r = m2.replace(a2, b, "seat-less replace")
check("s2: a seat-less replace returns False and marks nothing — A is not "
      "recorded as replaced",
      r is False and a2["replaced_by"] is None and m2.status(a2) == "working",
      f"returned={r}, replaced_by={a2['replaced_by']}, mind={m2.status(a2)!r}")
m2.sleep()

n3 = Nursery()
m3 = Mind(home, seed=7, nursery=n3)
a3, b3 = find_claim(m3, key_a), find_claim(m3, key_b)
reqs = n3.supersession_requests(key_a)
check("s2: on reattach the Nursery still holds A at 'working' — the seat-less "
      "attempt did not execute",
      n3.status(key_a) == "working", f"nursery={n3.status(key_a)!r}")
check("s2: the docketed supersede filed exactly once, as the Mind's standing "
      "request for this pair",
      len(reqs) == 1 and reqs[0]["actor"] == "mind" and reqs[0]["target"] == key_b,
      f"requests={reqs}")
check("s2: the Mind's record agrees — A unmarked, still 'working'",
      a3["replaced_by"] is None and m3.status(a3) == "working",
      f"replaced_by={a3['replaced_by']}, mind={m3.status(a3)!r}")
n3.request_supersession(key_a, key_b, source_id="ada", reason="agreed")
n3.request_supersession(key_a, key_b, source_id="bruno", reason="agreed")
r3 = m3.replace(a3, b3, "complete the fence")
check("s2: the fence completed after reattach, the same replace executes",
      r3 is True and n3.status(key_a) == "superseded"
      and m3.status(a3) == "superseded",
      f"returned={r3}, nursery={n3.status(key_a)!r}, mind={m3.status(a3)!r}")
m3.sleep()
n4 = Nursery()
m4 = Mind(home, seed=7, nursery=n4)
a4 = find_claim(m4, key_a)
check("s2: and that supersession survives the next restart",
      n4.status(key_a) == "superseded" and m4.status(a4) == "superseded",
      f"nursery={n4.status(key_a)!r}, mind={m4.status(a4)!r}")
m4.sleep()

# ----------------------------------------------------------------------
print("\nScenario 3 — superseded claim carrying an open contradiction:")
home = tempfile.mkdtemp(prefix="seat-switch-supersede-3-")
n1 = Nursery()
m1 = Mind(home, seed=7, nursery=n1)
m1.wake()
a = invent(m1)
b = invent(m1, skip_keys={a["key"]})
key_a, key_b = a["key"], b["key"]
promote_via_reports(m1, a)
m1.doubt(a, "celia", "I went and looked myself. It does not hold.")
doubt_key = a["doubts"][0]["key"]
check("s3: before supersession the Nursery holds A 'disputed' on celia's doubt",
      n1.status(key_a) == "disputed"
      and sorted(n1.associations[key_a].contradictions) == [doubt_key],
      f"status={n1.status(key_a)!r}, contradictions={sorted(n1.associations[key_a].contradictions)}")
spent_before = sorted(n1.associations[key_a].consumed_roots)
first, _after_first, second = fence_supersede(m1, n1, a, b, "a mend for the doubted design")
check("s3: the fence supersedes a disputed claim (first ask requests, "
      "second executes)",
      first is False and second is True, f"first={first}, second={second}")
carried = n1.associations[key_b].contradictions
check("s3: celia's doubt travelled to B exactly once, still hers",
      sorted(carried) == [doubt_key]
      and carried[doubt_key]["source_id"] == "celia",
      f"B contradictions={ {k: v['source_id'] for k, v in carried.items()} }")
check("s3: B reads 'disputed' in the Nursery and in the Mind alike",
      n1.status(key_b) == "disputed" and m1.status(b) == "disputed",
      f"nursery={n1.status(key_b)!r}, mind={m1.status(b)!r}")
check("s3: A's spent roots travelled to B exactly, doubt and all",
      sorted(n1.associations[key_b].consumed_roots) == spent_before,
      f"B consumed={sorted(n1.associations[key_b].consumed_roots)}")
check("s3: the Mind keeps celia's doubt on A's own record (history not erased) "
      "and reads A 'superseded'",
      any(d["open"] and d["who"] == "celia" for d in a["doubts"])
      and m1.status(a) == "superseded",
      f"doubts={a['doubts']}, mind={m1.status(a)!r}")
dump1 = nursery_dump(n1)
m1.sleep()

m2 = Mind(home, seed=7)                     # seat-less gap
c = invent(m2, skip_keys={key_a, key_b})
m2.sleep()
n3 = Nursery()
m3 = Mind(home, seed=7, nursery=n3)
dump3 = nursery_dump(n3)
b3 = find_claim(m3, key_b)
check("s3: across the seat switch, A and B are unchanged — the carried doubt "
      "is neither lost nor carried a second time",
      all(dump3[k] == dump1[k] for k in (key_a, key_b)),
      f"B contradictions={dump3[key_b]['contradictions']}")
check("s3: after reattach the Mind still reads B 'disputed', as the Nursery does",
      m3.status(b3) == "disputed" and n3.status(key_b) == "disputed",
      f"mind={m3.status(b3)!r}, nursery={n3.status(key_b)!r}")
m3.sleep()
m4 = Mind(home, seed=7)                     # second seat-less save
m4.sleep()
n5 = Nursery()
m5 = Mind(home, seed=7, nursery=n5)
check("s3: a second seat-less save changes nothing — still exactly one "
      "carried doubt on B",
      nursery_dump(n5) == dump3,
      f"B contradictions={nursery_dump(n5)[key_b]['contradictions']}")
m5.sleep()

# ----------------------------------------------------------------------
print("\nScenario 4 — the sole-author door (unpromoted, Mind-born claim):")
home = tempfile.mkdtemp(prefix="seat-switch-supersede-4-")
n1 = Nursery()
m1 = Mind(home, seed=7, nursery=n1)
m1.wake()
a = invent(m1)
b = invent(m1, skip_keys={a["key"]})
key_a, key_b = a["key"], b["key"]
r = m1.replace(a, b, "my own draft, replaced by my own hand")
check("s4: a single replace executes through the door",
      r is True and n1.status(key_a) == "superseded"
      and n1.canonical_head(key_a) == key_b,
      f"returned={r}, nursery={n1.status(key_a)!r}")
m1.sleep()
m2 = Mind(home, seed=7)                     # seat-less save
m2.sleep()
n3 = Nursery()
m3 = Mind(home, seed=7, nursery=n3)
a3 = find_claim(m3, key_a)
check("s4: the door's supersession survives the seat switch",
      n3.status(key_a) == "superseded" and m3.status(a3) == "superseded",
      f"nursery={n3.status(key_a)!r}, mind={m3.status(a3)!r}")
m3.sleep()

# ----------------------------------------------------------------------
print()
if failures:
    print(f"RESULT: FAIL — {len(failures)} of {checks} check(s) failed: {failures}")
    sys.exit(1)
print(f"RESULT: PASS — {checks} checks, all passing. Superseded claims "
      "survive the seat switch on every road the Nursery allows: the "
      "fence, the seat-less request, the doubt-carrying successor, "
      "and the sole-author door.")
sys.exit(0)
