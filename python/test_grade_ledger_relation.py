# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Relation gate in corroboration() (Gemini's diff 4, Dec 19, 2026;
applied Dec 24, 2026 at the custody sitting).

A row whose relation is not 'supports' must never mint corroboration,
however good its verdict, support, guard, and hash are. Before the fix,
a 'contradicts' twin of a supporting row (different evidence family,
valid entry hash, support > 0, corroborating guard kind) raised the
claim's corroboration count from 1 to 2; with the fix it stays 1.
Probe verified both ways on the day the fix landed.
"""
import tempfile
from pathlib import Path

from grade_ledger import GradeLedgerWriter

base = dict(ts="2026-12-24T00:00:00Z", claim_id="c1",
            claim_text="The sky is blue", source_uri="plant://sky",
            source_hash="h1", evidence_family="weather", grader="g",
            rubric="v1", verdict="proven", quote="The sky is blue today",
            relation="supports")

with tempfile.TemporaryDirectory() as td:
    W = GradeLedgerWriter(str(Path(td) / "g.db"), "tok")
    W.append("tok", **base)
    assert W.corroboration("c1") == 1, W.corroboration("c1")
    W.append("tok", **dict(base, source_hash="h2",
                           evidence_family="satellite",
                           relation="contradicts"))
    assert W.corroboration("c1") == 1, W.corroboration("c1")
    W.append("tok", **dict(base, source_hash="h3",
                            evidence_family="ground",
                            relation="supports"))
    assert W.corroboration("c1") == 2, W.corroboration("c1")

print("ALL PASS: relation gate holds (contradicts mints nothing)")
