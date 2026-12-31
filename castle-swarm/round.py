#!/usr/bin/env python3
"""Round runner: one full swarm round, end to end, on stub sources.

No network, no model calls. Stub sources are plain dicts standing in
for real doors; each bee reads only its own stub through its membrane.

Toy question: "How many paces from the porch to the gate?"
Four bees report numeric estimates by different routes:
  - bee-moss   (root: north-path) — a proven route: its history is exact.
  - bee-pebble (root: north-path) — a COPY under the same root: same
    route, same answer. It must collapse into bee-moss's one vote.
  - bee-sedge  (root: east-measure) — a middling route: fair history.
  - bee-wren   (root: south-guess) — a guesser: its history is poor.
One further bee (bee-fern, root: fern-stop) raises a stop signal on a
SECOND question in the same round — by its task card (TaskCard.stop),
not by the runner passing stop_roots by hand — so the receipt shows
a held batch beside a committed one. Nothing held is deleted.

The bird's fidelity_scale is stated explicitly: 50.0. The stub
histories err in whole paces (errors up to 15), and at the swarm_math
default of 1.0 every imperfect route's score flattens to 0 — the
middling route and the guesser became indistinguishable. At 50.0 the
three routes measure 0.80 / 0.76 / 0.66 and the estimate moves.

Run:  python3 round.py [claims-file]     (default: ./claims.jsonl)
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bee import Bee, TaskCard
from bird import TinyBird
from claims import FileClaimSink

QUESTION = "How many paces from the porch to the gate?"
HELD_QUESTION = "Is the gate latched?"

# Stub sources: source name -> {question -> [raw findings]}.
# A raw finding: text, optional value, optional history of
# (estimate, observed) pairs for that bee's route.
STUB_SOURCES = {
    "north-path-survey": {
        QUESTION: [{
            "text": "Counted the north path twice: 42 paces both times.",
            "value": 42.0,
            "history": [(42.0, 42.0), (41.0, 42.0), (42.0, 42.0)],
        }],
    },
    "east-tape": {
        QUESTION: [{
            "text": "Tape along the east fence: 38 paces, tape sagging.",
            "value": 38.0,
            "history": [(38.0, 42.0), (40.0, 42.0), (39.0, 44.0)],
        }],
    },
    "south-guess": {
        QUESTION: [{
            "text": "Eyeball from the south fence: about 30 paces.",
            "value": 30.0,
            "history": [(30.0, 42.0), (25.0, 40.0), (35.0, 44.0)],
        }],
    },
    "gate-peek": {
        HELD_QUESTION: [{
            "text": "Latch looks down from the porch, cannot confirm.",
            "value": None,
            "history": [],
        }],
    },
}


def stub_gather(source, question):
    return STUB_SOURCES.get(source, {}).get(question, [])


def run_round(claims_path):
    sink = FileClaimSink(claims_path)
    # fidelity_scale=50.0, stated: pace histories err by whole paces;
    # see the module docstring for what the 1.0 default did to them.
    bird = TinyBird("bird-sorter", sink, threshold=2, fidelity_scale=50.0)

    bees = [
        Bee("bee-moss", "north-path", ["north-path-survey"], stub_gather, sink),
        Bee("bee-pebble", "north-path", ["north-path-survey"], stub_gather, sink),
        Bee("bee-sedge", "east-measure", ["east-tape"], stub_gather, sink),
        Bee("bee-wren", "south-guess", ["south-guess"], stub_gather, sink),
        Bee("bee-fern", "fern-stop", ["gate-peek"], stub_gather, sink),
    ]

    receipt = []
    receipt.append("=== CASTLE SWARM v0 — ROUND RECEIPT ===")

    # Batch 1: the paces question. Two roots support, no stop.
    findings = []
    for bee in bees[:4]:
        got = bee.gather(TaskCard(QUESTION, sorted(bee.sources)[0]))
        findings.extend(got)
        for f in got:
            receipt.append(
                f"gathered: {f.bee} (root {f.root}, via {f.route}): "
                f"{f.text} [value={f.value}]")
    agg = bird.aggregate(QUESTION, findings)
    q = agg["quorum"]
    receipt.append(
        f"quorum: state={q['state']} supporters={q['supporters']} "
        f"stop_signals={q['stop_signals']} threshold={q['threshold']} "
        f"copies_collapsed={q['copies_collapsed']}")
    est = agg["estimate"]
    if est is not None:
        receipt.append(
            f"estimate: {est['estimate']:.2f} (plain average "
            f"{est['plain_average']:.2f}; roots={est['root_count']}, "
            f"copies_collapsed={est['copies_collapsed']}, "
            f"fidelity_basis={est['fidelity_basis']})")
    receipt.append(
        f"filed: bird-aggregate candidate claim sink_seq={agg['sink_seq']} "
        f"state={agg['state']}")

    # Batch 2: the latch question. bee-fern gathers under a stop card
    # (TaskCard.stop=True): its root is a stop root for the batch by
    # the card, and the same root also filed the batch's only finding,
    # so it is dissent on both sides -> held-by-stop, filed, kept.
    held_findings = bees[4].gather(
        TaskCard(HELD_QUESTION, "gate-peek", stop=True))
    for f in held_findings:
        receipt.append(
            f"gathered: {f.bee} (root {f.root}, via {f.route}): {f.text}")
    held = bird.aggregate(HELD_QUESTION, held_findings)
    hq = held["quorum"]
    receipt.append(
        f"quorum: state={hq['state']} supporters={hq['supporters']} "
        f"stop_signals={hq['stop_signals']} threshold={hq['threshold']} "
        f"dissent_preserved={hq['dissent_preserved']}")
    receipt.append(
        f"filed: bird-aggregate candidate claim sink_seq={held['sink_seq']} "
        f"state={held['state']} (held batch kept on the record)")

    total = len(sink.read_all())
    receipt.append(f"sink: {total} candidate claims on file at {claims_path}")
    receipt.append("=== END RECEIPT ===")
    return receipt, sink


def main(argv):
    claims_path = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "claims.jsonl")
    receipt, _ = run_round(claims_path)
    print("\n".join(receipt))


if __name__ == "__main__":
    main(sys.argv)
