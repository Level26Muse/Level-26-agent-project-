#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Deterministic smoke tests -- Copilot Contribution 001.

No network, no randomness, no wall-clock assertions. Verifies the
manifest, the run_all entry list, and two load-bearing behaviours
(grade_ledger support, saj exit integrity is covered by
python/qwen/test_saj_exit.py via run_all).
Run: python3 -m unittest discover -s tests -v
"""
import hashlib
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class TestSmoke(unittest.TestCase):
    def test_manifest_hashes(self):
        lines = (REPO / "MANIFEST.sha256").read_text().splitlines()
        self.assertGreaterEqual(len(lines), 50)
        for line in lines:
            digest, rel = line.split("  ", 1)
            data = (REPO / rel).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, rel)

    def test_run_all_list(self):
        proc = subprocess.run(
            [sys.executable, str(REPO / "python/run_all.py"), "--list"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("grade_ledger.py", proc.stdout)
        self.assertIn("expected exit 1", proc.stdout)  # v11 + canary

    def test_grade_ledger_support(self):
        sys.path.insert(0, str(REPO / "python"))
        import grade_ledger
        self.assertEqual(
            grade_ledger.support_score("The sky is blue",
                                       "The sky is blue today."), 0.95)
        self.assertEqual(
            grade_ledger.support_score("The sky is blue",
                                       "It is false that the sky is blue."), 0.0)

    def test_canary_derivation_note_current(self):
        # The derivation note must cite the shipped public
        # preregistration hash exactly; if the file changes, this
        # fails until the note is updated -- no silent staleness.
        prereg = REPO / "docs/preregistration-2026-12-17.md"
        digest = hashlib.sha256(prereg.read_bytes()).hexdigest()
        self.assertEqual(
            digest,
            "56c71b2208891f738dd72bcfbc21a896f795b3bb12e6a637709c12ed7f44b384")
        note = (REPO / "docs/canary-README.md").read_text()
        self.assertIn(digest, note)
        self.assertIn(
            "bee3c01ea73d8815f0092e9ea66f688e8ee45a718b33937fa60e87b2ff0682eb",
            note)
        self.assertIn("public verifiability", note)
        self.assertIn("withdrawn", note)
        reviews = (REPO / "docs/outside-reviews-2026-12-18.md").read_text()
        self.assertIn("380cb3aa", reviews)
        self.assertIn("re-graded", reviews)


if __name__ == "__main__":
    unittest.main()
