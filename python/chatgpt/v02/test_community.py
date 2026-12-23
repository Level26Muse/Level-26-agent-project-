import os, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path
from community import Community, AuthorizationError

class V02Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name)/"test.db")
        self.app = Community(self.db_path,
                             "keeper-secret", ["worker-secret"],
                             "execution-secret")
        self.claim = self.app.create_claim("Test proposition", "worker-secret")

    def tearDown(self):
        self.app.close()
        self.tmp.cleanup()

    def test_1_worker_cannot_promote_to_proven(self):
        with self.assertRaises(AuthorizationError):
            self.app.update_claim_drawer(self.claim, "proven", "worker-secret")
        self.assertEqual(self.app.claim(self.claim)["drawer"], "disputed")

    def test_2_unauthenticated_caller_rejected(self):
        with self.assertRaises(AuthorizationError):
            self.app.update_claim_drawer(self.claim, "proven", "bad-token")
        self.assertEqual(self.app.claim(self.claim)["drawer"], "disputed")

    def test_3_keeper_can_update_drawer(self):
        self.app.update_claim_drawer(self.claim, "working-but-certified", "keeper-secret")
        self.assertEqual(self.app.claim(self.claim)["drawer"], "working-but-certified")

    def test_4_paraphrase_chain_is_one_family(self):
        a = self.app.record_evidence(self.claim, "A", "Original", "worker-secret",
                                     source_id="source-1")
        b = self.app.record_evidence(self.claim, "B", "Paraphrase", "worker-secret",
                                     parent_ids=[a])
        c = self.app.record_evidence(self.claim, "C", "Further paraphrase", "worker-secret",
                                     parent_ids=[b])
        groups = self.app.evidence_families([a,b,c])
        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0]["evidence_ids"]), {a,b,c})

    def test_5_distinct_sources_are_separate_families(self):
        a = self.app.record_evidence(self.claim, "A", "A", "worker-secret", source_id="A")
        b = self.app.record_evidence(self.claim, "B", "B", "worker-secret", source_id="B")
        self.assertEqual(len(self.app.evidence_families([a,b])), 2)

    def test_6_receipt_without_events_rejected(self):
        with self.assertRaises(ValueError):
            self.app.record_investigation(self.claim, "Question", [], "unresolved",
                                          "keeper-secret")

    def test_7_receipt_requires_keeper_and_authentic_event(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        with self.assertRaises(AuthorizationError):
            self.app.record_investigation(self.claim, "Q", [event],
                                          "unresolved", "worker-secret")
        with self.assertRaises(ValueError):
            self.app.record_investigation(self.claim, "Q", [{"kind":"search"}],
                                          "unresolved", "keeper-secret")
        inv = self.app.record_investigation(self.claim, "Q", [event],
                                            "unresolved", "keeper-secret")
        self.assertTrue(inv.startswith("inv-"))

    def test_9_only_execution_capability_mints_events(self):
        for token in ("keeper-secret", "worker-secret", "bad-token"):
            with self.assertRaises(AuthorizationError):
                self.app.record_execution_event(
                    self.claim, "search", {"query": "Q"}, token)

    def test_10_invented_event_rejected(self):
        forged = {"event_id": "event-invented", "claim_id": self.claim,
                  "kind": "search", "detail": {"query": "Q"},
                  "created": "2026-12-18T00:00:00+00:00",
                  "content_hash": "0" * 64, "signature": "0" * 64}
        with self.assertRaisesRegex(ValueError, "Invented"):
            self.app.record_investigation(self.claim, "Q", [forged],
                                          "unresolved", "keeper-secret")

    def test_11_cross_claim_event_rejected(self):
        other = self.app.create_claim("Other", "worker-secret")
        event = self.app.record_execution_event(
            other, "search", {"query": "Q"}, "execution-secret")
        with self.assertRaisesRegex(ValueError, "Cross-claim"):
            self.app.record_investigation(self.claim, "Q", [event],
                                          "unresolved", "keeper-secret")

    def test_12_altered_event_rejected(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        for field, value in (("kind", "fetch"),
                             ("detail", {"query": "changed"}),
                             ("created", "2026-12-18T00:00:00+00:00"),
                             ("content_hash", "0" * 64),
                             ("signature", "0" * 64)):
            altered = dict(event, **{field: value})
            with self.assertRaisesRegex(ValueError, "Altered"):
                self.app.record_investigation(
                    self.claim, "Q", [altered], "unresolved",
                    "keeper-secret")

    def test_13_event_cannot_be_replayed_across_investigations(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        self.app.record_investigation(self.claim, "Q", [event],
                                      "unresolved", "keeper-secret")
        with self.assertRaisesRegex(ValueError, "already bound"):
            self.app.record_investigation(self.claim, "Q again", [event],
                                          "unresolved", "keeper-secret")

    def test_14_registry_tamper_breaks_signature(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        raw = sqlite3.connect(self.db_path)
        raw.execute(
            "UPDATE execution_events SET detail=? WHERE id=?",
            ('{"query":"tampered"}', event["event_id"]))
        raw.commit(); raw.close()
        tampered = dict(event, detail={"query": "tampered"})
        with self.assertRaisesRegex(ValueError, "Unauthentic"):
            self.app.record_investigation(self.claim, "Q", [tampered],
                                          "unresolved", "keeper-secret")

    def test_8_invalid_or_cross_claim_parent_rejected(self):
        other = self.app.create_claim("Other", "worker-secret")
        parent = self.app.record_evidence(other, "A", "Other evidence",
                                          "worker-secret", source_id="other-source")
        with self.assertRaises(ValueError):
            self.app.record_evidence(self.claim, "B", "Child", "worker-secret",
                                     parent_ids=[parent])
        with self.assertRaises(ValueError):
            self.app.record_evidence(self.claim, "B", "Missing parent", "worker-secret",
                                     parent_ids=["ev-missing"])

    def _raw_sql(self, *statements):
        raw = sqlite3.connect(self.db_path)
        for sql, params in statements:
            raw.execute(sql, params)
        raw.commit(); raw.close()

    def test_15_direct_sql_cannot_promote_drawer(self):
        self._raw_sql(
            ("UPDATE claims SET drawer='proven' WHERE id=?", (self.claim,)))
        claim = self.app.claim(self.claim)
        self.assertEqual(claim["drawer"], "disputed")
        self.assertEqual(claim["raw_drawer"], "proven")
        self.assertTrue(claim["drawer_tampered"])

    def test_16_direct_sql_forged_claim_and_transition_ignored(self):
        self._raw_sql(
            ("INSERT INTO claims VALUES('claim-forged','Forged','proven',"
             "'2026-12-18','2026-12-18')", ()),
            ("INSERT INTO drawer_transitions VALUES('drawer-forged',?,"
             "'proven','2026-12-18','',?)", (self.claim, "0" * 64)))
        self.assertEqual(self.app.claim("claim-forged")["drawer"], "disputed")
        claim = self.app.claim(self.claim)
        self.assertEqual(claim["drawer"], "disputed")
        self.assertTrue(claim["drawer_tampered"])

    def test_17_keeper_transition_after_tamper_repairs_cache(self):
        self._raw_sql(
            ("UPDATE claims SET drawer='proven' WHERE id=?", (self.claim,)))
        self.app.update_claim_drawer(
            self.claim, "working-but-certified", "keeper-secret")
        claim = self.app.claim(self.claim)
        self.assertEqual(claim["drawer"], "working-but-certified")
        self.assertEqual(claim["raw_drawer"], "working-but-certified")
        self.assertFalse(claim["drawer_tampered"])

    def test_18_deleting_transitions_rolls_back_never_promotes(self):
        self.app.update_claim_drawer(self.claim, "proven", "keeper-secret")
        self.assertEqual(self.app.claim(self.claim)["drawer"], "proven")
        self._raw_sql(
            ("DELETE FROM drawer_transitions WHERE claim_id=?", (self.claim,)))
        claim = self.app.claim(self.claim)
        self.assertEqual(claim["drawer"], "disputed")
        self.assertTrue(claim["drawer_tampered"])

    def test_19_execution_and_invalid_drawer_rejected(self):
        with self.assertRaises(AuthorizationError):
            self.app.update_claim_drawer(
                self.claim, "proven", "execution-secret")
        with self.assertRaises(ValueError):
            self.app.update_claim_drawer(
                self.claim, "certain", "keeper-secret")
        self.assertEqual(self.app.claim(self.claim)["drawer"], "disputed")
        self.assertFalse(hasattr(self.app, "db"))

    def test_20_forged_evidence_cannot_form_family_or_parent(self):
        self._raw_sql(
            ("INSERT INTO evidence VALUES('ev-forged',?,'mallory',"
             "'Forged support','source-forged','[]','2026-12-18')",
             (self.claim,)),
            ("INSERT INTO evidence_signatures VALUES('ev-forged','worker',?)",
             ("0" * 64,)))
        self.assertIsNone(self.app.evidence("ev-forged"))
        with self.assertRaisesRegex(ValueError, "Unauthentic evidence"):
            self.app.evidence_families(["ev-forged"])
        with self.assertRaisesRegex(ValueError, "Invalid parent"):
            self.app.record_evidence(
                self.claim, "B", "Child of forged", "worker-secret",
                parent_ids=["ev-forged"])

    def test_21_tampered_evidence_and_unknown_claim_rejected(self):
        evidence_id = self.app.record_evidence(
            self.claim, "A", "Original", "worker-secret",
            source_id="source-A")
        self.assertTrue(self.app.evidence(evidence_id)["verified"])
        for sql, params in (
                ("UPDATE evidence SET content='Changed' WHERE id=?",
                 (evidence_id,)),
                ("UPDATE evidence SET source_id='source-B' WHERE id=?",
                 (evidence_id,)),
                ("UPDATE evidence SET parent_ids='[\"ev-x\"]' WHERE id=?",
                 (evidence_id,))):
            self._raw_sql((sql, params))
            self.assertIsNone(self.app.evidence(evidence_id))
            with self.assertRaisesRegex(ValueError, "Unauthentic evidence"):
                self.app.evidence_families([evidence_id])
        with self.assertRaises(KeyError):
            self.app.record_evidence(
                "claim-missing", "A", "Nowhere", "worker-secret",
                source_id="source-A")

    def test_22_genuine_investigation_receipt_verifies(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        inv = self.app.record_investigation(
            self.claim, "Q", [event], "supported", "keeper-secret")
        receipt = self.app.investigation(inv)
        self.assertTrue(receipt["verified"])
        self.assertFalse(receipt["tampered"])
        self.assertEqual(receipt["events"], [event])

    def test_23_forged_or_tampered_investigation_unverified(self):
        self._raw_sql(
            ("INSERT INTO investigations VALUES('inv-forged',?,'Q','[]',"
             "'supported','2026-12-18')", (self.claim,)),
            ("INSERT INTO investigation_signatures VALUES('inv-forged',?)",
             ("0" * 64,)))
        self.assertFalse(self.app.investigation("inv-forged")["verified"])
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        inv = self.app.record_investigation(
            self.claim, "Q", [event], "unresolved", "keeper-secret")
        self._raw_sql(
            ("UPDATE investigations SET result='supported' WHERE id=?",
             (inv,)))
        self.assertFalse(self.app.investigation(inv)["verified"])

    def test_24_unbinding_event_breaks_receipt_verification(self):
        event = self.app.record_execution_event(
            self.claim, "search", {"query": "Q"}, "execution-secret")
        inv = self.app.record_investigation(
            self.claim, "Q", [event], "unresolved", "keeper-secret")
        self.assertTrue(self.app.investigation(inv)["verified"])
        self._raw_sql(
            ("UPDATE execution_events SET investigation_id=NULL "
             "WHERE id=?", (event["event_id"],)))
        receipt = self.app.investigation(inv)
        self.assertFalse(receipt["verified"])
        self.assertTrue(receipt["tampered"])

    def test_25_bare_string_parents_refused_by_name(self):
        # F5: a string is not a list of one-character parents, and
        # an empty one is not an origin.
        a = self.app.record_evidence(self.claim, "A", "Original",
                                     "worker-secret", source_id="source-1")
        for bad in (a, "a", ""):
            with self.assertRaises(ValueError) as caught:
                self.app.record_evidence(self.claim, "B", "Copy",
                                         "worker-secret", source_id="source-2",
                                         parent_ids=bad)
            self.assertIn(f"parent_ids must be a list of evidence IDs, "
                          f"got the bare string {bad!r}",
                          str(caught.exception))
            self.assertIn("one-character", str(caught.exception))
        rows = self.app._db.execute("SELECT COUNT(*) FROM evidence")
        self.assertEqual(rows.fetchone()[0], 1)
        b = self.app.record_evidence(self.claim, "B", "Copy",
                                     "worker-secret", source_id="source-2",
                                     parent_ids=[a])
        self.assertEqual(self.app.evidence(b)["parent_ids"], [a])

    def test_26_v01_bare_string_parents_refused_by_name(self):
        # v01 opens community.db in the working directory on import,
        # so it runs in its own process and a throwaway directory.
        code = """
import community_v01 as v
claim = v.create_claim("p")
for bad in ("ab", ""):
    try:
        v.record_evidence(claim, "w", "c", None, bad)
    except ValueError as exc:
        assert f"got the bare string {bad!r}" in str(exc), exc
        assert "one-character" in str(exc), exc
    else:
        raise AssertionError(f"accepted {bad!r}")
v.record_evidence(claim, "w", "c", None, ["ab"])
rows = [r["parent_ids"] for r in v.db.execute("SELECT * FROM evidence")]
assert rows == ['["ab"]'], rows
"""
        home = str(Path(__file__).resolve().parent.parent)
        run = subprocess.run([sys.executable, "-c", code], cwd=self.tmp.name,
                             env=dict(os.environ, PYTHONPATH=home),
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
