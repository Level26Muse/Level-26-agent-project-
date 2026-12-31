#!/usr/bin/env python3
"""Castle Swarm v0 tests. Run: python3 test_swarm.py  (or -v).

The TestBreak* classes are the regression suite for the 2026-12-31
Grok break-check fix pass (RESULT-V2.md): one class per break, each
test failing on the v0 code and passing on the fixed code.
"""
import dataclasses
import io
import math
import os
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import swarm_math
from bee import Bee, Finding, TaskCard
from bird import TinyBird
from claims import FileClaimSink
from round import run_round


class TestSwarmMathWiring(unittest.TestCase):
    def test_1_self_test_green_via_wiring(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            swarm_math.self_test()
        self.assertIn("ALL PASS", buf.getvalue())


class TestQuorum(unittest.TestCase):
    def test_2_commits_at_threshold(self):
        out = swarm_math.quorum_by_root(["root-a", "root-b"], threshold=2)
        self.assertEqual(out["state"], "committed")
        self.assertEqual(out["supporters"], 2)

    def test_2_holds_on_stop_signal(self):
        out = swarm_math.quorum_by_root(
            ["root-a", "root-b"], ["root-c", "root-d"], threshold=2)
        self.assertEqual(out["state"], "held-by-stop")
        self.assertTrue(out["dissent_preserved"])

    def test_2_bird_files_held_batch_not_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            sink = FileClaimSink(os.path.join(d, "c.jsonl"))
            bird = TinyBird("bird-t", sink)
            bee = Bee("bee-1", "root-a", ["s"],
                      lambda s, q: [{"text": "x", "value": None}], sink)
            findings = bee.gather(TaskCard("q?", "s"))
            rec = bird.aggregate("q?", findings,
                                 stop_roots=["root-b", "root-c"])
            self.assertEqual(rec["state"], "held-by-stop")
            self.assertEqual(rec["status"], "candidate")
            self.assertEqual(len(rec["inputs"]), 1)  # held, not deleted


class TestManyWrongs(unittest.TestCase):
    def test_3_proven_route_outweighs_guesser(self):
        # Three roots: with only two, many_wrongs' 50% cap (no single
        # estimate may hold majority weight) forces equal weights by
        # design, so fidelity weighting is shown at n=3 roots.
        proven_history = [(42.0, 42.0), (41.0, 42.0), (42.0, 42.0)]
        middle_history = [(38.0, 42.0), (40.0, 42.0), (39.0, 44.0)]
        guesser_history = [(30.0, 42.0), (25.0, 40.0), (35.0, 44.0)]
        out = swarm_math.many_wrongs_measured([
            (42.0, proven_history, "aaa-proven"),
            (38.0, middle_history, "mmm-middle"),
            (30.0, guesser_history, "zzz-guesser"),
        ], scale=50.0)
        # weights are in sorted-root order: aaa-proven first, zzz-guesser last
        self.assertGreater(out["weights"][0], out["weights"][2])
        self.assertGreater(out["estimate"], out["plain_average"])
        self.assertLess(abs(out["estimate"] - 42.0),
                        abs(out["plain_average"] - 42.0))


class TestRootCollapse(unittest.TestCase):
    def test_4_same_root_copies_are_one_bee(self):
        out = swarm_math.quorum_by_root(
            ["one-root", "one-root", "one-root"], threshold=2)
        self.assertEqual(out["supporters"], 1)
        self.assertEqual(out["copies_collapsed"], 2)
        self.assertEqual(out["state"], "gathering")  # 1 bee is not a quorum

    def test_4_many_wrongs_rooted_collapses(self):
        out = swarm_math.many_wrongs_rooted([
            (10.0, 0.9, "one-root"),
            (10.0, 0.9, "one-root"),
            (0.0, 0.5, "other-root"),
        ])
        self.assertEqual(out["root_count"], 2)
        self.assertEqual(out["copies_collapsed"], 1)


class TestSink(unittest.TestCase):
    def test_sink_refuses_standing(self):
        with tempfile.TemporaryDirectory() as d:
            sink = FileClaimSink(os.path.join(d, "c.jsonl"))
            with self.assertRaises(ValueError):
                sink.file_candidate({"kind": "x", "status": "standing"})

    def test_bee_membrane_refuses_outside_source(self):
        bee = Bee("bee-m", "root-m", ["allowed"], lambda s, q: [])
        with self.assertRaises(PermissionError):
            bee.gather(TaskCard("q?", "not-allowed"))


class TestFullRound(unittest.TestCase):
    def test_5_stub_round_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "claims.jsonl")
            receipt, sink = run_round(path)
            text = "\n".join(receipt)
            self.assertIn("ROUND RECEIPT", text)
            self.assertIn("state=committed", text)
            self.assertIn("state=held-by-stop", text)
            claims = sink.read_all()
            # 5 bee findings + 2 bird aggregates
            self.assertEqual(len(claims), 7)
            self.assertTrue(all(c["status"] == "candidate" for c in claims))
            aggs = [c for c in claims if c["kind"] == "bird-aggregate"]
            self.assertEqual(len(aggs), 2)
            self.assertEqual(aggs[0]["state"], "committed")
            self.assertEqual(aggs[0]["quorum"]["copies_collapsed"], 1)
            self.assertIsNotNone(aggs[0]["estimate"])
            self.assertEqual(aggs[1]["state"], "held-by-stop")
            # round.py now states fidelity_scale=50.0: the proven
            # route must outweigh the guesser in the round's own
            # weights (at the old silent default of 1.0 both imperfect
            # routes flattened to the same fidelity).
            est = aggs[0]["estimate"]
            w = dict(zip(est["roots"], est["weights"]))
            self.assertGreater(w["north-path"], w["south-guess"])
            self.assertGreater(est["estimate"], est["plain_average"])
            print(text)


def _sink(d):
    return FileClaimSink(os.path.join(d, "c.jsonl"))


class TestBreak1Identity(unittest.TestCase):
    """Break 1: as claimed (duplicate rows under one root) it did NOT
    reproduce — test_4 already pins that. The adjacent hole did: one
    bee id under two root groups counted twice. Fixed in the bird:
    identity conflict is dissent, named in the claim."""

    def test_bird_duplicate_root_still_one_supporter(self):
        with tempfile.TemporaryDirectory() as d:
            bird = TinyBird("b", _sink(d))
            fs = [Finding("q?", "t", "bee-1", "root-a", "s", value=5.0)
                  for _ in range(3)]
            rec = bird.aggregate("q?", fs)
            self.assertEqual(rec["quorum"]["supporters"], 1)
            self.assertEqual(rec["state"], "gathering")

    def test_one_bee_two_roots_is_identity_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            bird = TinyBird("b", _sink(d))
            fs = [Finding("q?", "t", "bee-x", "root-a", "s", value=5.0),
                  Finding("q?", "t", "bee-x", "root-b", "s", value=5.0)]
            rec = bird.aggregate("q?", fs)
            self.assertEqual(rec["identity_conflicted_bees"], ["bee-x"])
            self.assertEqual(rec["quorum"]["supporters"], 0)
            self.assertNotEqual(rec["state"], "committed")
            self.assertEqual(len(rec["excluded_findings"]), 2)


class TestBreak2HistoryValidation(unittest.TestCase):
    """Break 2: malformed history passed gather and crashed the
    bird's batch. Fixed at the bee (shape refused at gather) and at
    the bird (a bad hand-made finding files a claim, never a crash
    that loses the batch)."""

    def test_gather_refuses_three_tuple_history(self):
        bee = Bee("b", "root-a", ["s"], lambda s, q: [
            {"text": "t", "value": 5.0, "history": [("how far?", 42, 42)]}])
        with self.assertRaises(ValueError):
            bee.gather(TaskCard("q?", "s"))

    def test_gather_refuses_string_history(self):
        bee = Bee("b", "root-a", ["s"], lambda s, q: [
            {"text": "t", "value": 5.0, "history": ["abc"]}])
        with self.assertRaises(ValueError):
            bee.gather(TaskCard("q?", "s"))

    def test_bird_files_batch_with_bad_history_finding(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bird = TinyBird("b", sink)
            bad = Finding("q?", "t", "bee-1", "root-a", "s", value=5.0,
                          history=(("how far?", 42, 42),))
            good = Finding("q?", "t", "bee-2", "root-b", "s", value=5.0,
                           history=((5.0, 5.0),))
            rec = bird.aggregate("q?", [bad, good])
            self.assertIsNotNone(rec["estimate_error"])
            self.assertEqual(len(rec["inputs"]), 2)  # named, not lost
            self.assertEqual(rec["status"], "candidate")


class TestBreak3HeldRelease(unittest.TestCase):
    """Break 3: held batches had no id and no way back. Fixed: every
    aggregate carries a batch_id, a committing batch names the held
    batches it releases, and a bee that changes roots is flagged."""

    def test_held_batch_released_by_later_commit(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bird = TinyBird("b", sink)
            held = bird.aggregate(
                "q?", [Finding("q?", "t", "bee-1", "root-a", "s")],
                stop_roots=["root-x", "root-y"])
            self.assertEqual(held["state"], "held-by-stop")
            self.assertTrue(held["batch_id"])
            self.assertIn("release_condition", held)
            commit = bird.aggregate("q?", [
                Finding("q?", "t", "bee-1", "root-a", "s"),
                Finding("q?", "t", "bee-2", "root-b", "s")])
            self.assertEqual(commit["state"], "committed")
            self.assertIn(held["sink_seq"], commit["releases_held"])

    def test_bee_changing_roots_is_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bird = TinyBird("b", sink)
            bird.aggregate("q?", [
                Finding("q?", "t", "bee-same", "root-old", "s"),
                Finding("q?", "t", "bee-2", "root-b", "s")])
            rec = bird.aggregate("q?", [
                Finding("q?", "t", "bee-same", "root-new", "s"),
                Finding("q?", "t", "bee-2", "root-b", "s")])
            self.assertTrue(any("bee-same" in w for w in rec["warnings"]))


class TestBreak4ConflictedEstimate(unittest.TestCase):
    """Break 4: a root on both sides dissented in quorum but still
    steered the estimate. Fixed: dissent is excluded from BOTH, and
    the exclusion is named in the claim."""

    def test_conflicted_root_excluded_from_estimate(self):
        with tempfile.TemporaryDirectory() as d:
            bird = TinyBird("b", _sink(d))
            fs = [Finding("q?", "t", "bee-d", "dual", "s", value=100.0),
                  Finding("q?", "t", "bee-b", "root-b", "s", value=10.0),
                  Finding("q?", "t", "bee-c", "root-c", "s", value=10.0)]
            rec = bird.aggregate("q?", fs, stop_roots=["dual"])
            self.assertEqual(rec["quorum"]["conflicted_roots"], ["dual"])
            self.assertEqual(rec["estimate"]["estimate"], 10.0)
            self.assertEqual(
                [e["root"] for e in rec["excluded_from_estimate"]], ["dual"])


class TestBreak5ValueValidation(unittest.TestCase):
    """Break 5: a string value passed gather and crashed the batch.
    Fixed at the bee (refused at gather) and at the bird (the batch
    is filed with estimate_error, never lost)."""

    def test_gather_refuses_string_value(self):
        bee = Bee("b", "root-a", ["s"],
                  lambda s, q: [{"text": "t", "value": "42"}])
        with self.assertRaises(ValueError):
            bee.gather(TaskCard("q?", "s"))

    def test_gather_refuses_bool_value(self):
        bee = Bee("b", "root-a", ["s"],
                  lambda s, q: [{"text": "t", "value": True}])
        with self.assertRaises(ValueError):
            bee.gather(TaskCard("q?", "s"))

    def test_bird_files_batch_with_string_value(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bird = TinyBird("b", sink)
            rec = bird.aggregate("q?", [
                Finding("q?", "t", "bee-1", "root-a", "s", value="42")])
            self.assertIsNotNone(rec["estimate_error"])
            self.assertEqual(len(rec["inputs"]), 1)


class TestBreak6Ballast(unittest.TestCase):
    """Break 6: the bird never passed ballast, so uninformed members
    vanished from the estimate's accounting. Fixed: ballast is
    counted, named, and passed through."""

    def test_ballast_counted_and_named(self):
        with tempfile.TemporaryDirectory() as d:
            bird = TinyBird("b", _sink(d))
            fs = [Finding("q?", "t", "bee-a", "root-a", "s", value=10.0,
                          history=((10.0, 10.0),)),
                  Finding("q?", "t", "bee-b", "root-b", "s", value=12.0,
                          history=((12.0, 12.0),)),
                  Finding("q?", "present, no number", "bee-c", "root-c",
                          "s", value=None)]
            rec = bird.aggregate("q?", fs)
            self.assertEqual(rec["ballast"], 1)
            self.assertEqual(rec["estimate"]["ballast"], 1)
            self.assertEqual([b["bee"] for b in rec["ballast_inputs"]],
                             ["bee-c"])


class TestBreak8RootValidation(unittest.TestCase):
    """Break 8 (wrapper half): invisible spelling variants — control
    characters and the Braille blank — are refused at the bee, so one
    root cannot wear them as several. (Punctuation and homoglyph
    spellings stay distinct roots by the house fold's policy.)"""

    def test_root_with_nul_refused(self):
        with self.assertRaises(ValueError):
            Bee("b", "north-path\x00", ["s"], lambda s, q: [])

    def test_root_with_braille_blank_refused(self):
        with self.assertRaises(ValueError):
            Bee("b", "north-path⠀", ["s"], lambda s, q: [])

    def test_plain_root_accepted(self):
        bee = Bee("b", "north-path", ["s"], lambda s, q: [])
        self.assertEqual(bee.root, "north-path")


class TestBreak9DictHistory(unittest.TestCase):
    """Break 9: bee.py mangled dict-shaped history into key strings.
    Fixed: gather normalises through swarm_math._history_rows, which
    accepts the dict form natively."""

    def test_dict_history_normalised(self):
        bee = Bee("b", "root-a", ["s"], lambda s, q: [
            {"text": "t", "value": 10.0,
             "history": [{"estimate": 10, "observed": 10}]}])
        findings = bee.gather(TaskCard("q?", "s"))
        self.assertEqual(findings[0].history, ((10.0, 10.0),))

    def test_dict_history_aggregates(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bee = Bee("b", "root-a", ["s"], lambda s, q: [
                {"text": "t", "value": 10.0,
                 "history": [{"estimate": 10, "outcome": 12}]}], sink)
            bird = TinyBird("b", sink)
            rec = bird.aggregate("q?", bee.gather(TaskCard("q?", "s")))
            self.assertIsNone(rec["estimate_error"])


class TestBreak10MathEdges(unittest.TestCase):
    """Break 10: many_wrongs crashed on inputs its own validation
    let through. Fixed in the SWARM COPY of swarm_math.py only (see
    RESULT-V2.md): normalised weights, scaled dispersion, basis
    'none' for no rows."""

    def test_tiny_fidelities_no_zero_division(self):
        out = swarm_math.many_wrongs([(1.0, 1e-200), (2.0, 1e-200)])
        self.assertAlmostEqual(out["estimate"], 1.5)
        self.assertAlmostEqual(out["effective_n"], 2.0)
        self.assertAlmostEqual(out["dispersion"], 0.5)

    def test_huge_values_no_overflow(self):
        out = swarm_math.many_wrongs([(1e200, 1.0), (-1e200, 1.0)],
                                     bound=1e201)
        self.assertTrue(math.isclose(out["dispersion"], 1e200,
                                     rel_tol=1e-9))
        self.assertAlmostEqual(out["estimate"], 0.0)

    def test_empty_measured_basis_is_none(self):
        self.assertEqual(swarm_math.many_wrongs_measured([])["fidelity_basis"],
                         "none")


class TestBreak11SinkDurability(unittest.TestCase):
    """Break 11: sink sequence races, seq gaps, forged records read
    back, and a membrane widenable by assignment. All fixed."""

    def test_two_sinks_no_duplicate_seq(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "c.jsonl")
            s1, s2 = FileClaimSink(path), FileClaimSink(path)
            self.assertEqual(s1.file_candidate({"kind": "a"})["sink_seq"], 1)
            self.assertEqual(s2.file_candidate({"kind": "b"})["sink_seq"], 2)

    def test_failed_serialise_leaves_no_gap(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            sink.file_candidate({"kind": "ok"})
            with self.assertRaises(TypeError):
                sink.file_candidate({"kind": "bad", "payload": {1, 2}})
            self.assertEqual(
                sink.file_candidate({"kind": "ok2"})["sink_seq"], 2)

    def test_read_all_refuses_forged_standing(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "c.jsonl")
            sink = FileClaimSink(path)
            sink.file_candidate({"kind": "ok"})
            with open(path, "a", encoding="utf-8") as fh:
                fh.write('{"kind": "forged", "status": "standing", '
                         '"sink_seq": 99}\n')
            with self.assertRaises(ValueError):
                sink.read_all()

    def test_membrane_not_widenable_by_assignment(self):
        bee = Bee("b", "root-a", ["allowed"], lambda s, q: [])
        with self.assertRaises(AttributeError):
            bee.sources = frozenset(["forbidden"])
        with self.assertRaises(AttributeError):
            bee.root = "other"

    def test_finding_is_frozen(self):
        f = Finding("q?", "t", "b", "r", "s")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            f.root = "other"


class TestStopCardWiring(unittest.TestCase):
    """Design contradiction: TaskCard.stop was documented but
    connected to nothing. Fixed: the card's signal rides the finding
    and the bird counts the bee's root as a stop root."""

    def test_stop_card_holds_batch_without_hand_passed_roots(self):
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bee = Bee("bee-fern", "fern-stop", ["gate-peek"],
                      lambda s, q: [{"text": "cannot confirm"}], sink)
            findings = bee.gather(TaskCard("latched?", "gate-peek",
                                           stop=True))
            self.assertTrue(findings[0].stop)
            bird = TinyBird("b", sink)
            rec = bird.aggregate("latched?", findings)
            self.assertEqual(rec["state"], "held-by-stop")
            self.assertIn("fern-stop", rec["stop_roots"])


class TestFuzz(unittest.TestCase):
    """Fuzz: random batches through bird.aggregate — zero crashes,
    zero lost batches. Every call files exactly one candidate claim
    naming every input, however poisoned the batch."""

    def test_fuzz_300_random_batches(self):
        rng = random.Random(20261231)
        roots = ["root-a", "root-b", "root-c", "dual", "root-a"]
        bees = ["bee-1", "bee-2", "bee-3"]
        values = [None, 10.0, 42.0, "42", True, float("nan"), 1e200,
                  {1, 2}, -5.0, 0.0]
        histories = [(), ((10.0, 10.0),), (("x", 1.0),),
                     ((1.0, 2.0, 3.0),), ("ab",), ((7.0, 9.0),)]
        with tempfile.TemporaryDirectory() as d:
            sink = _sink(d)
            bird = TinyBird("bird-fuzz", sink, fidelity_scale=50.0)
            for i in range(300):
                n = rng.randrange(0, 6)
                findings = [
                    Finding(rng.choice(["q?", "q?", "other?"]),
                            f"finding {j}", rng.choice(bees),
                            rng.choice(roots), "s",
                            value=rng.choice(values),
                            history=rng.choice(histories),
                            stop=rng.random() < 0.2)
                    for j in range(n)]
                stops = [r for r in roots if rng.random() < 0.2]
                rec = bird.aggregate("q?", findings, stop_roots=stops)
                self.assertEqual(rec["status"], "candidate")
                self.assertEqual(len(rec["inputs"]), n)
                self.assertEqual(len(sink.read_all()), i + 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
