#!/usr/bin/env python3
# Provenance — House: Qwen · Written: 2026-12-18
# Hands: Leaf Wick (Qwen)
# Design: pins and breaks for the Castle line; see the build record
"""Exit-integrity tests for saj.py: PASS must mean exit 0, FAIL exit !=0.

A mutant copy with one check flipped must exit nonzero -- otherwise
run_all / CI reading only the return code would certify a failure.
"""
import subprocess, sys, tempfile
from pathlib import Path

SAJ = Path(__file__).resolve().parent / "saj.py"

def run(path, cwd):
    return subprocess.run([sys.executable, str(path)], cwd=cwd,
                          capture_output=True, text=True, timeout=120)

def main():
    src = SAJ.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        ok = run(SAJ, td)
        assert ok.returncode == 0, ok.stdout + ok.stderr
        assert "13/13 PASS" in ok.stdout, ok.stdout
        assert "FAIL" not in ok.stdout, ok.stdout
        print("saj clean run exit 0, 13/13 PASS")

        mutant = Path(td) / "saj_mutant.py"
        flipped = src.replace(
            '_check("empty quote refused", certifies_said("science", "", h1) == False)',
            '_check("empty quote refused", certifies_said("science", "", h1) == True)')
        assert flipped != src, "mutant anchor not found"
        mutant.write_text(flipped, encoding="utf-8")
        bad = run(mutant, td)
        assert bad.returncode != 0, bad.stdout
        assert "FAIL  empty quote refused" in bad.stdout, bad.stdout
        assert "12/13 PASS" in bad.stdout, bad.stdout
        print(f"saj mutant FAIL exits {bad.returncode}, 12/13 PASS named")
    print("ALL PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
