import tempfile, unittest
from pathlib import Path
from community import Community, AuthorizationError

class V02Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = Community(str(Path(self.tmp.name)/"test.db"),
                             "keeper-secret", ["worker-secret"])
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

    def test_7_receipt_requires_keeper_and_event_ids(self):
        events = [{"event_id":"event-1","kind":"search"}]
        with self.assertRaises(AuthorizationError):
            self.app.record_investigation(self.claim, "Q", events, "unresolved",
                                          "worker-secret")
        with self.assertRaises(ValueError):
            self.app.record_investigation(self.claim, "Q", [{"kind":"search"}],
                                          "unresolved", "keeper-secret")
        inv = self.app.record_investigation(self.claim, "Q", events, "unresolved",
                                            "keeper-secret")
        self.assertTrue(inv.startswith("inv-"))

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

if __name__ == "__main__":
    unittest.main(verbosity=2)
