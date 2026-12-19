import sqlite3, tempfile, unittest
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
