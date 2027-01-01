#!/usr/bin/env python3
"""Regression pins for the Grok-audit mind.py breaks (fix pass 5,
Dec 31, 2026). One pin per fixed break; each pin fails against the
pre-fix file and passes against the fixed one.

  M2a  fold_name folds accents: 'Vespér' is 'Vesper', so one person
       cannot witness twice under two spellings of a name.
  M2c  fold_name follows Patrick's fold rule (Dec 31, 2026): edge
       symbols are identity ('C#' is not 'C'), and interior
       punctuation still joins ('Mary Jane' is 'Mary-Jane').
  M2b  report() folds the wearer's name and refuses the reserved
       names, exactly as hear() does at the door: 'Mind'/'MIND' file
       nothing and mint no standing.
  M3   A Nursery retirement outranks an open doubt in status():
       retired + doubted reads 'retired', not 'disputed'.
  M4   The promote reason in the docket names the witnesses; it does
       not embed raw (wearer, root) tuples.
  M5   A state bundle of the wrong shape (a JSON list, an object with
       no hash/payload) sets bundle_fault instead of crashing __init__.
  M6a  Ledger.add fsyncs the ledger line before it is counted.
  M6b  write_safely fsyncs the parent folder after the swap, not
       only the file.
  M6c  The door's /say handler reads mind.focus under mind.lock
       (structural pin: a lock is not observable single-threaded).

M1 is NOT pinned here: its prescribed cap contradicts the file's own
STANDING_RULE and two pinned suites (see the fix-pass report). The
/say "from" field is a design note for Patrick, not a pin.

Usage:
  python3 test_grok_audit.py              # against ../mind.py (fixed)
  python3 test_grok_audit.py <path>       # against another copy

Exit 0 = pass, 1 = fail.
"""

import importlib.machinery
import importlib.util
import inspect
import json
import os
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
Mind.write_page = lambda self, claim: None     # no commons pages in a pin

failures = []


def check(label, condition, observed):
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}: {observed}")
    if not condition:
        failures.append(label)


def fresh_mind():
    return Mind(tempfile.mkdtemp(prefix="grok-audit-pin-"), seed=7)


def claim(n=1):
    return {"id": n, "key": f"mind-{n}", "claim": "a test claim", "reports": [],
            "doubts": [], "replaced_by": None, "asked": False, "by": "mind"}


class StubSeat:
    def __init__(self, told):
        self.told = told

    def status(self, key):
        return self.told

    def file(self, docket):
        return 0


print(f"Module under test: {TARGET}")

print("\nM2a — accents fold to one witness:")
check("fold_name('Vespér') == 'vesper'", mod.fold_name("Vespér") == "vesper",
      f"fold={mod.fold_name('Vespér')!r}")
m, c = fresh_mind(), claim()
m.report(c, "Vesper", "It held.")
m.report(c, "Vespér", "It held.")
check("Vesper + Vespér are ONE witness", len(m.witnesses(c)) == 1 and not m.has_standing(c),
      f"witnesses={sorted(m.witnesses(c))}, standing={m.has_standing(c)}")

print("\nM2c — the fold rule: edge symbols are identity, interior joins:")
check("fold_name('C#') == 'c#', not 'c'", mod.fold_name("C#") == "c#",
      f"fold={mod.fold_name('C#')!r}")
check("fold_name('C#') != fold_name('C')", mod.fold_name("C#") != mod.fold_name("C"),
      f"c#={mod.fold_name('C#')!r}, c={mod.fold_name('C')!r}")
check("interior punctuation joins: 'Mary Jane' == 'Mary-Jane'",
      mod.fold_name("Mary Jane") == mod.fold_name("Mary-Jane") == "mary-jane",
      f"space={mod.fold_name('Mary Jane')!r}, hyphen={mod.fold_name('Mary-Jane')!r}")

print("\nM2b — report() folds and refuses reserved names, as hear() does:")
m, c = fresh_mind(), claim()
r1 = m.report(c, "Mind", "It held.")
r2 = m.report(c, "MIND", "It held.")
check("'Mind'/'MIND' file no reports", len(c["reports"]) == 0,
      f"reports={len(c['reports'])}, replies={r1!r} / {r2!r}")
check("no standing is minted", not m.has_standing(c) and m.status(c) == "quarantine",
      f"standing={m.has_standing(c)}, status={m.status(c)!r}")
m.report(c, "Ada", "It held.")
check("names are stored folded", c["reports"][0]["who"] == "ada",
      f"stored who={c['reports'][0]['who']!r}")

print("\nM3 — retirement outranks doubt:")
m, c = fresh_mind(), claim()
m.seat = StubSeat("retired")
m.doubt(c, "celia", "I went and looked myself. It does not hold.")
check("retired + open doubt reads 'retired'", m.status(c) == "retired",
      f"status={m.status(c)!r}")
m2, c2 = fresh_mind(), claim()
m2.doubt(c2, "celia", "I went and looked myself. It does not hold.")
check("control: doubt alone still reads 'disputed'", m2.status(c2) == "disputed",
      f"status={m2.status(c2)!r}")

print("\nM4 — the promote reason names witnesses, not tuples:")
m, c = fresh_mind(), claim()
m.report(c, "ada", "I built it and it held.")
m.report(c, "bob", "It held for me too.")
reasons = [e["args"]["reason"] for e in m.m["docket"] if e["do"] == "promote"]
check("reason is the two names in words",
      reasons == ["two independent outside reports: ada and bob"],
      f"reasons={reasons!r}")

print("\nM5 — a wrong-shaped bundle sets bundle_fault, never crashes:")
for body in ("[]", "{}"):
    home = tempfile.mkdtemp(prefix="grok-audit-bundle-")
    Path(home, "state-bundle.json").write_text(body, encoding="utf-8")
    try:
        mm = Mind(home, seed=7)
        check(f"bundle {body} -> bundle_fault set", bool(mm.bundle_fault),
              f"bundle_fault={mm.bundle_fault!r}")
    except Exception as exc:
        check(f"bundle {body} -> bundle_fault set", False, f"raised {type(exc).__name__}: {exc}")
home = tempfile.mkdtemp(prefix="grok-audit-bundle-ok-")
first = Mind(home, seed=7)
first.sleep()
second = Mind(home, seed=7)
check("control: a sound bundle still loads clean", second.bundle_fault == "",
      f"bundle_fault={second.bundle_fault!r}")

print("\nM6a — Ledger.add fsyncs:")
home = tempfile.mkdtemp(prefix="grok-audit-ledger-")
led = mod.Ledger(Path(home) / "ledger.jsonl")
calls = []
real_fsync = os.fsync
os.fsync = lambda fd: calls.append(fd)
try:
    led.add("test", "ada", note="x")
finally:
    os.fsync = real_fsync
check("at least one fsync per add", len(calls) >= 1, f"fsync calls={len(calls)}")

print("\nM6b — write_safely fsyncs file and folder:")
home = tempfile.mkdtemp(prefix="grok-audit-ws-")
calls = []
os.fsync = lambda fd: calls.append(fd)
try:
    mod.write_safely(Path(home) / "f.txt", "hello")
finally:
    os.fsync = real_fsync
check("at least two fsyncs (file, then folder)", len(calls) >= 2, f"fsync calls={len(calls)}")

print("\nM6c — /say reads mind.focus under mind.lock (structural):")
module_src = inspect.getsource(mod)
post_at = module_src.find("def do_POST")
door_src = module_src[post_at:] if post_at != -1 else ""
check("do_POST found", bool(door_src), f"found={bool(door_src)}")
if door_src:
    lock_at = door_src.find("with mind.lock:")
    focus_at = door_src.find("mind.focus")
    check("the focus read sits under the lock",
          lock_at != -1 and focus_at > lock_at,
          f"lock_at={lock_at}, focus_at={focus_at}")

print()
if failures:
    print(f"RESULT: FAIL — {len(failures)} check(s) failed: {failures}")
    sys.exit(1)
print("RESULT: PASS — all Grok-audit pins hold.")
