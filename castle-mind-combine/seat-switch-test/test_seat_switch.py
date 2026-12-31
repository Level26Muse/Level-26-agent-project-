#!/usr/bin/env python3
"""Regression test for Claude's seat-switch finding (Script Mind room,
Dec 30, 2026, 22:18 CST).

Her run, in her words' substance: the combined Mind run WITH a Nursery
attached, then WITHOUT, then WITH again loses the middle session — in
her run three inventions went back to one, and a disputed claim went
back to "quarantine". Her diagnosis: save() only updates the bundle
when a Nursery is attached, but wake() always trusts the bundle first.

This test mechanically reproduces that sequence against the real
Mind / NurserySeat / BundleStore code paths:

  session 1 (seat attached): invent claim A, two witnesses -> "working";
                             sleep.
  session 2 (no seat):       invent two more claims (three in total);
                             doubt claim A -> "disputed"; sleep.
  session 3 (seat attached): wake; the middle session's work must all
                             still be there — three inventions, claim A
                             disputed — and the reattached Nursery must
                             be handed the middle session's docket
                             entries (idempotent replay across the gap).

The Nursery is a test double. That is deliberate and narrow: the bug
lives in Mind's bundle handling, not in the Nursery's internals, and
the double only supplies what NurserySeat calls — snapshot/rollback
(with its own seal, refused when altered, as the real rollback does),
the docket verbs, and a status() that raises KeyError for every key,
the path NurserySeat.status already turns into None. Standing is
therefore judged by the Mind's own rule throughout, exactly as in the
standalone dispute test. Nothing under ~/workspace/proactivity/ and no
sealed experiment file is touched.

Usage:
  python3 test_seat_switch.py              # against ../mind.py (fixed)
  python3 test_seat_switch.py mind.py.prefix   # against the pre-fix copy

Exit 0 = pass, 1 = fail. Against the pre-fix code the session-3 checks
fail: the bundle still holds session 1's memory, so the middle
session's inventions and dispute are gone.
"""

import copy
import hashlib
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / "mind.py"

loader = importlib.machinery.SourceFileLoader("mind_under_test", str(TARGET))
spec = importlib.util.spec_from_loader("mind_under_test", loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)
Mind = mod.Mind


class FakeNursery:
    """The smallest Nursery the seat can sit on. See the header for why
    a double is honest here, and what it does and does not model."""

    def __init__(self):
        self.state = {"log": []}     # one entry per docket act filed

    def _record(self, op, claim_key):
        self.state["log"].append({"do": op, "claim": claim_key})

    def observe(self, **args):
        self._record("observe", args.get("claim_key"))
        return {}

    def contradict(self, **args):
        self._record("contradict", args.get("claim_key"))
        return {}

    def resolve(self, **args):
        self._record("resolve", args.get("claim_key"))
        return {}

    def supersede(self, **args):
        self._record("supersede", args.get("old_key"))
        return {}

    def promote(self, **args):
        self._record("promote", args.get("claim_key"))
        return {"eligible": True, "reasons": []}

    def status(self, key):
        raise KeyError(key)          # unknown here; NurserySeat turns this into None

    def snapshot(self):
        body = {"state": copy.deepcopy(self.state)}
        body["seal"] = hashlib.sha256(
            json.dumps(body["state"], sort_keys=True).encode("utf-8")).hexdigest()
        return body

    def rollback(self, snap):
        body = {"state": snap["state"]}
        seal = hashlib.sha256(
            json.dumps(body["state"], sort_keys=True).encode("utf-8")).hexdigest()
        if seal != snap.get("seal"):
            raise ValueError("the Nursery's snapshot does not match its seal")
        self.state = copy.deepcopy(snap["state"])


failures = []


def check(label, condition, observed):
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}: {observed}")
    if not condition:
        failures.append(label)


def invent_until(mind, count, attempts):
    """Walk (want, place) pairs until `count` new claims exist."""
    made = []
    for want, place in attempts:
        if len(made) >= count:
            break
        claim, _lines = mind.invent(want, place)
        if claim is not None:
            made.append(claim)
    return made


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


def main():
    print(f"Module under test: {TARGET}")
    home = tempfile.mkdtemp(prefix="seat-switch-test-")
    print(f"Mind home (throwaway): {home}")
    tries = attempts(mod)

    # --- session 1: seat attached -------------------------------------
    print("\nSession 1 (Nursery attached):")
    nursery1 = FakeNursery()
    m1 = Mind(home, seed=7, nursery=nursery1)
    print(f"  wake(): {m1.wake()}")
    first = invent_until(m1, 1, tries)
    if not first:
        print("FAIL: session 1 could not invent a claim; scenario cannot be built.")
        return 1
    claim_a = first[0]
    key_a = claim_a["key"]
    m1.report(claim_a, "ada", "I built it as drawn and it held.")
    m1.report(claim_a, "bruno", "I tried it independently; it held for me too.")
    check("session 1: claim A stands 'working' before sleep",
          m1.status(claim_a) == "working", f"status={m1.status(claim_a)!r}")
    check("session 1: one invention on the record",
          len(m1.m["inventions"]) == 1, f"inventions={len(m1.m['inventions'])}")
    m1.sleep()
    filed_after_s1 = m1.seat.filed
    print(f"  slept; docket entries filed to the Nursery: {filed_after_s1}")

    # --- session 2: no seat --------------------------------------------
    print("\nSession 2 (no Nursery):")
    m2 = Mind(home, seed=7)
    check("session 2: no seat attached", m2.seat is None, f"seat={m2.seat!r}")
    more = invent_until(m2, 2, tries)
    check("session 2: two more inventions made",
          len(more) == 2 and len(m2.m["inventions"]) == 3,
          f"made={len(more)}, inventions={len(m2.m['inventions'])}")
    claim_a2 = next(c for c in m2.m["inventions"] if c["key"] == key_a)
    m2.doubt(claim_a2, "celia", "I went and looked myself. It does not hold.")
    check("session 2: claim A reads 'disputed' before sleep",
          m2.status(claim_a2) == "disputed", f"status={m2.status(claim_a2)!r}")
    m2.sleep()

    # --- session 3: seat attached again ---------------------------------
    print("\nSession 3 (Nursery attached again):")
    nursery3 = FakeNursery()
    m3 = Mind(home, seed=7, nursery=nursery3)
    print(f"  wake(): {m3.wake()}")
    check("session 3: all three inventions survive the seat switch",
          len(m3.m["inventions"]) == 3, f"inventions={len(m3.m['inventions'])}")
    claim_a3 = next((c for c in m3.m["inventions"] if c["key"] == key_a), None)
    check("session 3: claim A is still on the record", claim_a3 is not None,
          f"found={claim_a3 is not None}")
    if claim_a3 is not None:
        check("session 3: claim A is still 'disputed', not rolled back",
              m3.status(claim_a3) == "disputed", f"status={m3.status(claim_a3)!r}")
        check("session 3: celia's doubt is still open under her name",
              any(d["open"] and d["who"] == "celia" for d in claim_a3["doubts"]),
              f"doubts={claim_a3['doubts']}")
        check("session 3: the two witnesses' reports were not erased",
              len(claim_a3["reports"]) == 2, f"reports={len(claim_a3['reports'])}")
    contra = [e for e in nursery3.state["log"]
              if e["do"] == "contradict" and e["claim"] == key_a]
    check("session 3: the reattached Nursery was handed the middle "
          "session's contradict entry (replay across the gap)",
          len(contra) == 1, f"nursery log={nursery3.state['log']}")

    print()
    if failures:
        print(f"RESULT: FAIL — {len(failures)} check(s) failed: {failures}")
        return 1
    print("RESULT: PASS — the middle (seat-less) session's work survives "
          "the seat switch: nothing was rolled back to the last seated save.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
