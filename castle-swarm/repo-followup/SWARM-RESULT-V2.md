# Castle Swarm v0 — RESULT V2: Grok break-check fix pass

Dec 31, 2026. Grok's break-check (filed at
`~/workspace/guest-visits/grok/swarm-v0-breakcheck-2026-12-31.md`)
returned HOLD: 11 breaks claimed (7 high, 4 medium) plus design
contradictions. This pass reproduced every claim against the actual
code FIRST, fixed what reproduced, and recorded a verdict for every
break — including the two that did not reproduce.

A note on Grok's citations: he was sent six files but NOT
swarm_math.py, yet cited its line numbers throughout, and several do
not match the real file (he cites quorum_by_root at 207-221; it is
defined at line 259). Where his mechanism was wrong but the defect
was real, the table says so. Where his claim failed against the
code, it is recorded NOT REPRODUCED with the evidence, and nothing
was "fixed" that was not broken.

## ⚠ swarm_math.py divergence — read this first

Break 10 could only be fixed inside swarm_math.py. Per the layer
rule, the fix is in the SWARM-FOLDER COPY ONLY. The two copies are
no longer byte-identical:

- swarm copy (this folder): sha256 `2977a87b067df5ee1811c864449a26443aa6635d3d91105abb5f5101aef8a4da`
- repo original (`repo/python/swarm_math.py`): sha256 `e8ea9b4dacd2de069515ca0ef3336397cf57640762473a39dab83ff3cbced55e` — UNCHANGED, not touched.

The divergence is exactly two blocks, both commented in the copy as
SWARM-COPY FIX: (1) `many_wrongs` computes mean / effective_n /
dispersion in normalised weights and scaled deviations (same
results, no underflow/overflow); (2) `many_wrongs_measured` returns
fidelity_basis `"none"` for zero rows instead of `"mixed:"`. The
repo original carries the same two defects; closing them there is a
separate ruling (it is a pinned joint — the pin battery), NOT done
here. The v0 drift check (hash equality) is replaced by: this diff
is the whole divergence, and any future re-copy must re-apply it
deliberately.

## Per-break verdicts

| # | Grok's claim (one line) | Verdict | Evidence (what actually happens) | Fix |
|---|---|---|---|---|
| 1 | One bee reaches quorum and moves the estimate: duplicate rows under one root count as multiple roots (42,42,0 → "two roots", estimate 28.0); a single finding reaches quorum after 2 duplicate rows | **NOT REPRODUCED** as claimed; adjacent defect reproduced | `quorum_by_root(["A","A","A"])` → state `gathering`, supporters=1, copies_collapsed=2. `many_wrongs_rooted` on 42/42/0 under root A → root_count=1; the 28.0 is that ONE root's documented within-root collapse, not two roots counted. **Adjacent hole, reproduced:** through the bird, ONE bee id under TWO root groups committed with supporters=2 — the bird never checked bee↔root identity | Bird: one bee id under two root groups in a batch is an identity conflict — its findings count as neither support nor estimate, its roots join the stop set, and the claim names it (`identity_conflicted_bees`, `excluded_findings`). Regression: TestBreak1Identity (2 tests) |
| 2 | Malformed history (3-tuples, 1-tuples, strings) passes the bee and crashes aggregate; batch lost | **REPRODUCED** | All six shapes tested passed `Bee.gather` (e.g. `[("how far?",42,42)]` stored verbatim; `"42"` stored as `(('4','2'),)`), then `aggregate` raised ValueError and the sink held **0** aggregate claims. (Actual messages are swarm_math's own — "history records must be (estimate, observed) pairs" — not the unpack error Grok quoted; the crash and the loss are as claimed) | Bee: history normalised through `swarm_math._history_rows` at gather — bad shapes refused at gather, good shapes land as (float, float) pairs. Bird: a bad hand-made finding no longer crashes the batch — the claim is filed with `estimate_error` set and every input named. Regression: TestBreak2HistoryValidation (3 tests) |
| 3 | A stop root freezes a batch for good, no release; the same bee re-files under a different root and commits | **REPRODUCED** mechanically | Held claim carried no batch id and no release field; `TinyBird` had no release path at all. Same bee name + new root + one other bee → `committed`, unflagged | Every aggregate now carries a deterministic `batch_id`; held claims carry `release_condition`; a committing batch names the held batches it releases (`releases_held`, by sink_seq); a bee that has filed under a different root before is flagged in the claim's `warnings`. **Not fixed, by design:** a root is declared, not proven — nothing at this layer can prevent a re-file under a genuinely new root. That is v0's stated upstream limit (provenance anchoring), unchanged. The release is record-linking, not an authorisation model. Regression: TestBreak3HeldRelease (2 tests) |
| 4 | A root on both sides is counted once for quorum and twice in the estimate (0 and 1 → estimate 0.5) | **REPRODUCED** in the both-sides form | Findings: root `dual` value 100 + roots b, c value 10, stop_roots=["dual"] → quorum correctly listed `dual` as conflicted, but the estimate came out **40.0** — dual's 100 steered the heading it had dissented from. (Grok's literal scenario — one root filing 0 and 1 → 0.5 — is the documented within-root collapse of a single witness, root_count=1; that part is design, not a double count) | Bird: findings whose root group is a stop or conflicted group are excluded from the estimate rows, and each exclusion is named in `excluded_from_estimate`. Dissent is now dissent in BOTH quorum and estimate. Regression: TestBreak4ConflictedEstimate (estimate is exactly 10.0, dual named) |
| 5 | A string value ("42") crashes the batch; the failure then poisons the file for a second bird | **REPRODUCED** in substance | `Bee.gather` accepted value `"42"` and filed it; `aggregate` raised ValueError ("estimate value must be finite"); 0 aggregate claims filed — batch lost. (The "file is read only / second bird" mechanism did not reproduce: the bird is stateless and never read the sink in v0. The crash-and-loss core did) | Bee: value validated at gather (finite non-bool number or None, normalised to float). Bird: a hand-made bad-value finding files with `estimate_error`, inputs named. Regression: TestBreak5ValueValidation (3 tests) |
| 6 | The bird drops ballast silently: root "home", ballast 0.03, fidelity 0.0833 → dropped, no record kept | **REPRODUCED** in substance | The bird never passed ballast at all: a batch with one value-less member present produced `estimate["ballast"] == 0` and the claim had no ballast field. (Grok's specific numbers don't map to the API — ballast is an integer count of uninformed members present, per swarm_math's contract, whose withdrawal clause names "ballast vanishing from the report". The defect he pointed at is real) | Bird: value-less, non-dissenting members are counted as ballast, named in `ballast_inputs`, passed to `many_wrongs_measured(ballast=…)`, and recorded in the claim. Regression: TestBreak6Ballast |
| 7 | No root or batch is ever read back; read_all mishandles a missing trailing newline; the held batch loses its only finding | **NOT REPRODUCED** | `read_all` returned all 3 records from a file whose last line had NO trailing newline. `run_round` reads the sink back (7 claims). The held aggregate names its inputs, and bee-fern's finding is on file as its own candidate claim. Nothing is lost on any of the three sub-claims | None. No code changed for this break |
| 8 | Root spelling variants split one bee into several: north-path / north_path / north path / north-path. / Cyrillic а / trailing NUL / trailing U+2800 all commit as distinct roots | **REPRODUCED** | The 7 spellings produced **7 distinct groups**; `quorum_by_root` over them → `committed`, supporters=7. One root wearing invisible variants is 7 bees | Wrapper layer (`bee.validate_root`, also enforced by the bird on every finding and stop root): characters in categories Cc, Cs, Co and U+2800 are refused — the NUL and Braille-blank variants are dead. **Left open, with reason:** hyphen/underscore/space/period variants and Cyrillic homoglyphs remain distinct roots. That is the house fold's spelling policy inside the pinned joint; folding punctuation together at the wrapper would merge legitimately distinct roots, and homoglyph folding is a policy ruling, not a defect fix. Belongs with the upstream provenance ruling. Regression: TestBreak8RootValidation (3 tests) |
| 9 | bee.py mangles dict-shaped history that swarm_math accepts: `tuple(p)` on a dict stores its keys, then aggregate crashes | **REPRODUCED** | History `[{"estimate": 10, "observed": 10}]` was stored as `(('estimate', 'observed'),)` and aggregate raised ValueError; `swarm_math._history_rows` accepts the same dict natively as `[(10.0, 10.0)]` | Same fix as Break 2: gather normalises through `_history_rows`. Regression: TestBreak9DictHistory (2 tests) |
| 10 | many_wrongs crashes on inputs its own validation lets through: ZeroDivisionError at 1e-200 fidelities; OverflowError at ±1e200; `many_wrongs_measured([])` returns basis `"mixed:"` | **REPRODUCED** — all three, exactly | `many_wrongs([(1.0,1e-200),(2.0,1e-200)])` → ZeroDivisionError (sum(w·w) underflows to 0.0). `many_wrongs([(1e200,1.0),(-1e200,1.0)], bound=1e201)` → OverflowError in (v−mean)². Empty measured → `"mixed:"`. Note: through the bird's own wiring these were unreachable (measured_fidelity clamps fidelity to [0.01, 1]; the default bound refuses \|value\| > 1e6) — they bit direct callers of the joint | **Swarm-folder copy of swarm_math.py ONLY** (see the divergence warning at the top): normalised weights for mean/effective_n, scaled deviations for dispersion — mathematically identical results, no under/overflow; basis `"none"` for zero rows. Regression: TestBreak10MathEdges (3 tests) |
| 11 | Sink and objects aren't durable or tamper-safe: duplicate sink_seq across instances; failed dumps leave seq gaps; read_all returns a forged "standing" line; bee.sources assignable after construction; Finding mutable | **REPRODUCED** — all four sub-claims | Two sinks on one file both issued sink_seq=1. An unserialisable claim consumed a seq (next record was seq 3 — gap at 2). A hand-appended `{"status": "standing"}` line was returned by read_all. `bee.sources = frozenset(["forbidden"])` then gathering from "forbidden" SUCCEEDED; `finding.root = "other"` succeeded | claims.py: sink_seq derived from the file under an exclusive flock at write time; record serialised before writing; write flushed + fsync'd; the returned record is parsed back from the exact line written; read_all refuses any record whose status is not "candidate", loudly. bee.py: `root` and `sources` are read-only properties; Finding is `@dataclass(frozen=True)`. Also from Grok's "other improvements": non-blank bee name enforced; TinyBird threshold must be an int ≥ 2 and fidelity_scale a positive finite number. Regression: TestBreak11SinkDurability (5 tests) |

## Design contradictions

| Contradiction | Disposition |
|---|---|
| round.py used the default fidelity_scale=1.0 on pace estimates while test_3 used 50.0 | **FIXED.** round.py now passes `fidelity_scale=50.0` explicitly, with the reason stated in the code and the module docstring: at 1.0, both imperfect routes' scores flatten to 0 (fidelity 0.20 each) and the proven route's 0.60 has to be capped to 0.40 — Grok's weights [0.25, 0.5, 0.25] confirmed by hand-recompute. At 50.0 the routes measure 0.796 / 0.756 / 0.656, no cap bites, and the round estimate moves 38.00 → 37.07. test_5 now asserts the round's own weights (north-path > south-guess; estimate > plain average) — the check Grok noted was missing |
| TaskCard.stop documented but connected to nothing; round.py passed stop_roots by hand | **WIRED.** Card → `Finding.stop` → the bird counts that root as a stop root for the batch. round.py now raises bee-fern's stop by its card and passes no stop_roots. Regression: TestStopCardWiring |
| swarm_math's withdrawal clause ("ballast vanishing from the report withdraws this joint") vs the bird always dropping ballast | **CLOSED** by the Break 6 fix |
| RESULT.md: a root on both sides counts as dissent — quorum followed it, the estimate ignored it | **CLOSED** by the Break 4 fix |
| "Never declares its own fidelity" vs the bee supplying its own history | **Stated boundary, unchanged.** History is still caller-supplied custody — swarm_math's own header says so ("history itself is still caller-supplied custody, not proven here"). What changed is shape: the bee can no longer file a history the bird cannot read (Breaks 2/9). The truth of a history remains unproven at this layer, as in v0 |
| Grok's fuzz counts (88 poison crashes, 225 dropped ballast, 164 spelling splits…) | **Not verifiable as counts** — his fuzz and batch mix are not available. The crash class is closed by construction and test (see Fuzz below); the counts themselves are neither confirmed nor denied |

## Test output (verbatim)

`python3 test_swarm.py` — 37 tests: the original 10, plus 27 new
(26 regression/wiring tests and the in-suite fuzz). All pass.

```
test_empty_measured_basis_is_none (__main__.TestBreak10MathEdges.test_empty_measured_basis_is_none) ... ok
test_huge_values_no_overflow (__main__.TestBreak10MathEdges.test_huge_values_no_overflow) ... ok
test_tiny_fidelities_no_zero_division (__main__.TestBreak10MathEdges.test_tiny_fidelities_no_zero_division) ... ok
test_failed_serialise_leaves_no_gap (__main__.TestBreak11SinkDurability.test_failed_serialise_leaves_no_gap) ... ok
test_finding_is_frozen (__main__.TestBreak11SinkDurability.test_finding_is_frozen) ... ok
test_membrane_not_widenable_by_assignment (__main__.TestBreak11SinkDurability.test_membrane_not_widenable_by_assignment) ... ok
test_read_all_refuses_forged_standing (__main__.TestBreak11SinkDurability.test_read_all_refuses_forged_standing) ... ok
test_two_sinks_no_duplicate_seq (__main__.TestBreak11SinkDurability.test_two_sinks_no_duplicate_seq) ... ok
test_bird_duplicate_root_still_one_supporter (__main__.TestBreak1Identity.test_bird_duplicate_root_still_one_supporter) ... ok
test_one_bee_two_roots_is_identity_conflict (__main__.TestBreak1Identity.test_one_bee_two_roots_is_identity_conflict) ... ok
test_bird_files_batch_with_bad_history_finding (__main__.TestBreak2HistoryValidation.test_bird_files_batch_with_bad_history_finding) ... ok
test_gather_refuses_string_history (__main__.TestBreak2HistoryValidation.test_gather_refuses_string_history) ... ok
test_gather_refuses_three_tuple_history (__main__.TestBreak2HistoryValidation.test_gather_refuses_three_tuple_history) ... ok
test_bee_changing_roots_is_flagged (__main__.TestBreak3HeldRelease.test_bee_changing_roots_is_flagged) ... ok
test_held_batch_released_by_later_commit (__main__.TestBreak3HeldRelease.test_held_batch_released_by_later_commit) ... ok
test_conflicted_root_excluded_from_estimate (__main__.TestBreak4ConflictedEstimate.test_conflicted_root_excluded_from_estimate) ... ok
test_bird_files_batch_with_string_value (__main__.TestBreak5ValueValidation.test_bird_files_batch_with_string_value) ... ok
test_gather_refuses_bool_value (__main__.TestBreak5ValueValidation.test_gather_refuses_bool_value) ... ok
test_gather_refuses_string_value (__main__.TestBreak5ValueValidation.test_gather_refuses_string_value) ... ok
test_ballast_counted_and_named (__main__.TestBreak6Ballast.test_ballast_counted_and_named) ... ok
test_plain_root_accepted (__main__.TestBreak8RootValidation.test_plain_root_accepted) ... ok
test_root_with_braille_blank_refused (__main__.TestBreak8RootValidation.test_root_with_braille_blank_refused) ... ok
test_root_with_nul_refused (__main__.TestBreak8RootValidation.test_root_with_nul_refused) ... ok
test_dict_history_aggregates (__main__.TestBreak9DictHistory.test_dict_history_aggregates) ... ok
test_dict_history_normalised (__main__.TestBreak9DictHistory.test_dict_history_normalised) ... ok
test_5_stub_round_end_to_end (__main__.TestFullRound.test_5_stub_round_end_to_end) ... ok
test_fuzz_300_random_batches (__main__.TestFuzz.test_fuzz_300_random_batches) ... ok
test_3_proven_route_outweighs_guesser (__main__.TestManyWrongs.test_3_proven_route_outweighs_guesser) ... ok
test_2_bird_files_held_batch_not_deleted (__main__.TestQuorum.test_2_bird_files_held_batch_not_deleted) ... ok
test_2_commits_at_threshold (__main__.TestQuorum.test_2_commits_at_threshold) ... ok
test_2_holds_on_stop_signal (__main__.TestQuorum.test_2_holds_on_stop_signal) ... ok
test_4_many_wrongs_rooted_collapses (__main__.TestRootCollapse.test_4_many_wrongs_rooted_collapses) ... ok
test_4_same_root_copies_are_one_bee (__main__.TestRootCollapse.test_4_same_root_copies_are_one_bee) ... ok
test_bee_membrane_refuses_outside_source (__main__.TestSink.test_bee_membrane_refuses_outside_source) ... ok
test_sink_refuses_standing (__main__.TestSink.test_sink_refuses_standing) ... ok
test_stop_card_holds_batch_without_hand_passed_roots (__main__.TestStopCardWiring.test_stop_card_holds_batch_without_hand_passed_roots) ... ok
test_1_self_test_green_via_wiring (__main__.TestSwarmMathWiring.test_1_self_test_green_via_wiring) ... ok

----------------------------------------------------------------------
Ran 37 tests in 2.091s

OK
```

(The round receipt printed by test_5 follows the OK in the raw
output; it is identical to the standalone receipt below apart from
the temp path.)

## Fuzz

Two passes, different seeds and mixes. Batch contents: random
findings (0–5) drawn from 3 bee ids and 5 root spellings (with a
deliberate duplicate), values including None, strings, bools, NaN,
1e200 and a set; histories including good pairs, 3-tuples and bare
strings; random stop cards, stop roots, and question mismatches.

- In-suite (`test_fuzz_300_random_batches`, seed 20261231): **300
  batches, 0 crashes, 0 lost batches** — every call filed exactly
  one candidate claim naming every input; sink count matched the
  call count after every batch.
- Standalone (seed 777): **500 batches, 0 crashes, 0 lost batches.**
  States: 24 committed, 70 gathering, 406 held-by-stop; 150 batches
  filed with `estimate_error` recorded (poisoned numbers/histories,
  filed — not crashed); 122 batches carried an identity conflict.
  The held-by-stop skew is the generator's, not a finding: stop
  cards at 20%, stop-root draws, and 3 bee ids over 4 root groups
  manufacture dissent deliberately.

## Round receipt (fixed code, `python3 round.py`)

```
=== CASTLE SWARM v0 — ROUND RECEIPT ===
gathered: bee-moss (root north-path, via north-path-survey): Counted the north path twice: 42 paces both times. [value=42.0]
gathered: bee-pebble (root north-path, via north-path-survey): Counted the north path twice: 42 paces both times. [value=42.0]
gathered: bee-sedge (root east-measure, via east-tape): Tape along the east fence: 38 paces, tape sagging. [value=38.0]
gathered: bee-wren (root south-guess, via south-guess): Eyeball from the south fence: about 30 paces. [value=30.0]
quorum: state=committed supporters=3 stop_signals=0 threshold=2 copies_collapsed=1
estimate: 37.07 (plain average 36.67; roots=3, copies_collapsed=1, fidelity_basis=measured-history)
filed: bird-aggregate candidate claim sink_seq=5 state=committed
gathered: bee-fern (root fern-stop, via gate-peek): Latch looks down from the porch, cannot confirm.
quorum: state=held-by-stop supporters=0 stop_signals=1 threshold=2 dissent_preserved=True
filed: bird-aggregate candidate claim sink_seq=7 state=held-by-stop (held batch kept on the record)
sink: 7 candidate claims on file at /tmp/round_claims.jsonl
=== END RECEIPT ===
```

What changed in the receipt: the estimate (37.07, was 38.00) — at
the stated scale of 50.0 the proven route still pulls the heading
above the plain average, but the middling route is no longer
flattened into the guesser, so the pull is smaller and honest. The
held batch is now raised by bee-fern's stop CARD, not by the runner
passing stop_roots by hand; its claim carries a batch_id and a
release_condition.

## Files

| file | bytes | what changed |
|---|---|---|
| bee.py | 6,909 | validate_root; read-only root/sources; frozen Finding with stop; gather validates value and normalises history via _history_rows; non-blank name |
| bird.py | 12,154 | identity-conflict and question-mismatch exclusion; dissent excluded from estimate; ballast counted/named/passed; batch_id; releases_held + root-change warnings from sink history; failed/estimate_error filing — no lost batches; constructor validation |
| claims.py | 3,588 | seq from file under flock; serialise-before-write; flush+fsync; returned record parsed from the written line; read_all refuses non-candidate records |
| round.py | 6,140 | fidelity_scale=50.0 explicit and explained; bee-fern's stop raised by TaskCard.stop |
| swarm_math.py | 16,152 | **COPY ONLY:** Break 10 fixes (2 blocks, commented). Diverges from the repo original — see the warning at the top |
| test_swarm.py | 20,691 | original 10 tests untouched in intent (test_5 extended with the round-weights assertions) + 27 new |
| RESULT-V2.md | this file | |

## Honest remaining limits

- **Roots are still declared, not proven** (Break 3 and 8 residues).
  A bee that re-files under a genuinely new root commits; the swarm
  now FLAGS a bee id that changes roots, but preventing it is
  provenance anchoring, which sits upstream and is not built here —
  same limit v0 stated, now with a tripwire.
- **Punctuation and homoglyph root spellings remain distinct roots**
  (north_path ≠ north-path ≠ north path; Cyrillic а ≠ Latin a).
  Invisible variants are refused; visible ones are the house fold's
  policy in the pinned joint.
- **History custody is unchanged**: shape is now enforced at the
  door, but a well-shaped false history still measures as fidelity.
  Provenance of histories is upstream.
- **The swarm copy of swarm_math.py diverges from the pinned repo
  original** by the two Break-10 blocks. The repo original carries
  the same defects. Any re-copy from the repo must re-apply them
  deliberately; closing them in the repo is a separate ruling.
- **releases_held is record-linking by question**, not an
  authorisation model: any later committing batch on the same
  question names earlier held batches as released. Until the
  Nursery adapter exists, "released" is a statement on the record,
  not a state change in a held claim (claims are append-only; the
  held claim itself is never rewritten — by design).
- **The bird reads the sink history on every aggregate** (release
  linking + root-change flags). Fine at v0 scale; it is O(file) per
  batch and will not scale to a real swarm.
- **A poisoned estimate fails as a whole**: if one row's history is
  malformed, the batch files with estimate_error and no estimate,
  even if other rows were clean. The batch and its inputs are never
  lost, but per-row salvage is not attempted in v0.
- Everything else from v0's RESULT.md still stands: stub sources
  only, no models, claims land in the local JSONL sink (not the
  Nursery), no concurrency or death-and-regrow supervisor, no box
  deploy, no repo deposit. Nothing was pushed anywhere.
