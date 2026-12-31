# Castle Swarm v0 — RESULT

Built Dec 31, 2026, at Patrick's order ("How do we build worker bees
and tiny birds, a worker swarm? This is mostly where I intended bee
and bird math!"). First working slice: small, proven, stub sources
only. Python 3 stdlib only (tested on Python 3.12.3).

## What was built

- **Bee** (`bee.py`) — a gatherer cell. Takes a `TaskCard` (question +
  source), gathers through its one read path, returns `Finding`s that
  carry provenance (bee, root, route, estimate/outcome history).
  Membrane: it may read only the sources in its `sources` set — a
  card naming any other source raises `PermissionError` — and it may
  write only through the claim sink, only as candidate claims. A bee
  never judges its own finding's truth and never declares its own
  fidelity (history is filed raw; fidelity is measured downstream).
- **Tiny bird** (`bird.py`) — a sorter/aggregator cell. Takes one
  batch of findings on one question, applies `swarm_math`:
  `quorum_by_root` for commitment (copies under one root count as one
  bee; a root on both sides is dissent) and `many_wrongs_measured`
  for estimates (fidelity measured from history, never declared;
  same-root copies collapse; no root may hold majority weight). Files
  exactly ONE candidate claim per batch, naming all its inputs. A stop
  signal that is not outnumbered holds the batch (`held-by-stop`) —
  the held batch is still filed with its inputs named. Held is a
  state, never a deletion.
- **Claim sink** (`claims.py`) — the seam to the Nursery.
  `FileClaimSink` is append-only JSONL and enforces the one rule that
  matters: everything filed through it is status `candidate`; any
  other status is refused with `ValueError`. Standing is the Nursery's
  to earn, never the swarm's to declare.
- **Round runner** (`round.py`) — one full round on stub sources, no
  network, no models. Five bees, one bird, two batches: the paces
  question (proven route + same-root copy + middling route + guesser)
  commits; the latch question is held by a stop signal. Prints the
  receipt below.
- **swarm_math.py** — COPIED verbatim from
  `~/workspace/castle-fence-build-2026-12-25/repo/python/swarm_math.py`,
  provenance header intact, byte-identical (sha256
  `e8ea9b4dacd2de069515ca0ef3336397cf57640762473a39dab83ff3cbced55e`
  on both copies). Why a copy, not an import: the swarm folder stays
  self-contained and runnable anywhere (a cell that can be carried and
  can die without the body), and the original stays untouched under
  its own custody. The cost, stated plainly: two copies can drift —
  the hash above is the drift check.

## The Nursery seam

The standing v7 Nursery was NOT imported: it is a 620 KB sealed
standing copy, and v0 must not pretend to its authority. Instead
`claims.py` defines the thin interface — `file_candidate(claim) ->
record` — that a future adapter can implement against the real
Nursery without bees or birds changing. Everything the swarm files
today lands in `claims.jsonl` as candidate claims, which is where
Nursery-born claims start too.

## File list

| file | bytes | role |
|---|---|---|
| swarm_math.py | 15,184 | the bee/bird math joint (copy, provenance intact) |
| bee.py | 3,322 | gatherer cell + TaskCard + Finding |
| bird.py | 2,841 | aggregator cell (quorum + many-wrongs) |
| claims.py | 2,071 | claim sink (candidate-only, JSONL) |
| round.py | 5,442 | stub round runner + receipt |
| test_swarm.py | 5,201 | the test suite |
| claims.jsonl | 4,772 | output of the standalone round run below |
| RESULT.md | this file | |

## Test output (verbatim)

`python3 test_swarm.py` — 10 tests, all pass:

```
test_5_stub_round_end_to_end (__main__.TestFullRound.test_5_stub_round_end_to_end) ... ok
test_3_proven_route_outweighs_guesser (__main__.TestManyWrongs.test_3_proven_route_outweighs_guesser) ... ok
test_2_bird_files_held_batch_not_deleted (__main__.TestQuorum.test_2_bird_files_held_batch_not_deleted) ... ok
test_2_commits_at_threshold (__main__.TestQuorum.test_2_commits_at_threshold) ... ok
test_2_holds_on_stop_signal (__main__.TestQuorum.test_2_holds_on_stop_signal) ... ok
test_4_many_wrongs_rooted_collapses (__main__.TestRootCollapse.test_4_many_wrongs_rooted_collapses) ... ok
test_4_same_root_copies_are_one_bee (__main__.TestRootCollapse.test_4_same_root_copies_are_one_bee) ... ok
test_bee_membrane_refuses_outside_source (__main__.TestSink.test_bee_membrane_refuses_outside_source) ... ok
test_sink_refuses_standing (__main__.TestSink.test_sink_refuses_standing) ... ok
test_1_self_test_green_via_wiring (__main__.TestSwarmMathWiring.test_1_self_test_green_via_wiring) ... ok

Ran 10 tests in 0.004s

OK
```

The five required checks map to: (1) `test_1_self_test_green_via_wiring`
— swarm_math's own self-test passes through the swarm's wiring;
(2) `test_2_*` — quorum commits at threshold (2 distinct roots) and
holds on stop signals, at both the math level and the bird level
(held batch filed, inputs intact); (3) `test_3_*` — many-wrongs
weights the proven-route bee above the guesser (shown at 3 roots:
with only 2 roots, swarm_math's 50% cap forces equal weights by
design — no single estimate may hold majority weight); (4)
`test_4_*` — same-root copies collapse to one bee in both quorum and
aggregation; (5) `test_5_*` — the full stub round end-to-end.

## Round receipt (verbatim, `python3 round.py`)

```
=== CASTLE SWARM v0 — ROUND RECEIPT ===
gathered: bee-moss (root north-path, via north-path-survey): Counted the north path twice: 42 paces both times. [value=42.0]
gathered: bee-pebble (root north-path, via north-path-survey): Counted the north path twice: 42 paces both times. [value=42.0]
gathered: bee-sedge (root east-measure, via east-tape): Tape along the east fence: 38 paces, tape sagging. [value=38.0]
gathered: bee-wren (root south-guess, via south-guess): Eyeball from the south fence: about 30 paces. [value=30.0]
quorum: state=committed supporters=3 stop_signals=0 threshold=2 copies_collapsed=1
estimate: 38.00 (plain average 36.67; roots=3, copies_collapsed=1, fidelity_basis=measured-history)
filed: bird-aggregate candidate claim sink_seq=5 state=committed
gathered: bee-fern (root fern-stop, via gate-peek): Latch looks down from the porch, cannot confirm.
quorum: state=held-by-stop supporters=0 stop_signals=1 threshold=2 dissent_preserved=True
filed: bird-aggregate candidate claim sink_seq=7 state=held-by-stop (held batch kept on the record)
sink: 7 candidate claims on file at /home/hatch/workspace/castle-swarm/claims.jsonl
=== END RECEIPT ===
```

Reading the receipt: four bees gathered on the paces question, but
the same-root copy collapsed, so quorum counted 3 supporters; the
fidelity-weighted estimate (38.00) sits above the plain average
(36.67), pulled toward the proven route's 42 and away from the
guesser's 30 — and swarm_math still labels it heading, not truth.
The latch batch was held by bee-fern's stop signal and filed anyway,
dissent preserved.

## Honest limits — what v0 does NOT do

- **No real sources.** Stub sources are in-file dicts. No bee has yet
  read a file, a feed, a page, or the web; wiring a real source means
  writing a `gather_fn` and naming it in a bee's membrane.
- **No models.** No bee or bird calls any model, borrowed or ours.
  Aggregation is pure swarm_math; judgement-by-model is not in v0.
- **Not the Nursery.** Claims land in a local JSONL sink as
  candidates. Nothing here promotes, disputes, or retires claims —
  that is the Nursery's work, behind the seam in `claims.py`.
- **Roots are declared, not proven.** A bee's root is a string it is
  built with; invented roots would game quorum exactly as
  swarm_math's own header warns. Provenance anchoring sits upstream
  and is not built here.
- **Fidelity scale default.** The bird passes swarm_math's default
  error scale (1.0) unless constructed with `fidelity_scale`; for
  big-unit estimates the histories must live in units where that
  scale is meaningful, or the caller must set it.
- **One process, one round, no scheduling.** Bees run sequentially in
  the runner; there is no concurrency, no retry, no death-and-regrow
  supervisor yet — cells are *shaped* to die safely (no state outside
  the sink), but nothing yet kills or regrows them.
- **No box deploy, no repo deposit.** v0 lives only in
  `~/workspace/castle-swarm/`. Nothing was pushed anywhere.
