# VERDICTS — The fate-check: the replay promote branch's chain fate (the round-2 withheld item, built)

**Provenance** — House: Level 26 (the keep) · Written: 2026-12-31 · Hands: Level 26
**Source graded:** `castle-nursery-v7/nursery.py` (617,922 B, sha256 `1fa464b3fabcc921ebd8ad6aa86728537b7c43f140aeaafdf2d54eedbeb06949`) — the standing copy after rounds 1–6. The sealed original was not touched and was never imported by the fix or the new tests (sha256 `c15a87a0a46c01f56deb8f8b5c05df4b5ea60bf234177b73e0ad9844619412d9`, verified at the end, below).
**Working copy:** `nursery.py` beside this file (620,413 B, sha256 `92280c7c6b3a1adbb631cc58285d760248add2829729d499452b80ddd5a446d1`) — the one change is marked `FIX (fate-check)` at its site in the replay promote branch, beside the round-2 NOTE it answers.
**Tests:** `test_fixes_fatecheck.py` beside this file (26 checks, all pass: the gap demonstrated on v7 in three shapes, the fix refusing all three, and eleven controls); rounds 1–6 test files re-run against this copy (28 / 35 / 49 / 44 / 38 / 25 checks, all pass, counts unchanged); the Castle pin battery run against both copies (below), identical everywhere.

**Method.** The gap was demonstrated by execution before any patch: a forged snapshot, built from live-produced parts, that v7's rollback accepts whole. The fix was then built to the smallest shape that refuses the demonstration and nothing else — gated to the direct road, on live's own precedence — and the whole battery was run on both copies and compared line by line.

---

## The gap, as recorded

From `VERDICTS-ROUND2.md`, claim 1, the withheld paragraph (verbatim):

> **Withheld, with reason.** Extending the replay *promote* branch's fate check to the chain (it still reads the claim's own candidacies) was tried and reverted: at a legitimate door promotion on a successor, the successor's re-filing candidacy still stands open in replay, the walk continues past it to the ancestor's refusal, and the check condemned the very road live completes — live's gate discharges the fate through the re-filing's judged materiality, a state that branch does not model. The gap is a validator completeness note (a forged direct-promote history on a successor is refused only where its effects diverge from the state), recorded here and in a comment at the site; it is not part of Gemini's claim as executed, and it was not patched blind.

And in round 2's open-items list (verbatim):

> - The replay promote branch's fate check still reads the claim's own candidacies where live reads the chain (claim 1, withheld above) — a validator completeness gap, modelled wrongly once and not patched blind.

Carried forward unchanged in `VERDICTS-ROUND3.md`, `VERDICTS-ROUND4.md`, `VERDICTS-CLAUDE.md` and `VERDICTS-CLAUDE2.md` ("the replay promote branch's fate-check completeness note (round-2, withheld there)"). The record's description was sufficient to build from; the code reading that settled the shape is in the fix section below.

## The demonstration (before the fix)

The round-2 claim-1 prefix, built live on v7: gamma promoted (a standing shelf); alpha presented, refused on the merits by a grader, `refuse()` executed by the keeper; beta observed and superseding alpha. Then the tail is forged: instead of beta's re-filing road, a single direct promote event on beta — the event exactly as live writes it, `['promote', 'beta', 'keeper', 'keeper', '']`, taken from a parallel build — and beta's state record carrying exactly the fields a promotion writes (status `working`, promotions 1, consumed roots the two root pairs, disputed_from `""`, margin_demoted false), taken from that same parallel build, in which the identical promotion was lawful because no refusal stood in its chain. The snapshot hash is recomputed over the spliced state. The forged snapshot is everywhere self-consistent except for the fate it carries.

Executed on v7:

- **Live:** `promote("beta", actor="keeper")` on the refused chain returns `eligible: False` — "refused: a standing refusal closes the direct road permanently; the road back is a re-filing that answers it (joint 3, sections 4 and 5)" — and beta stays in quarantine. Live's gate (`_own_outcome_fate` via `_addressee_of_keyed`) walks the supersession chain and finds alpha's refusal.
- **Replay (v7):** `rollback(forged)` **accepts** — it returns the forged snapshot's own hash (`9ced0b97c7590e9faab5e863622f477f7d47e258efb723db520609d7b5b5e6be`, matching the recomputed sha256). The promote branch's fate checks read only beta's own candidacies — beta has none — so the chain's fate is never consulted, and a history live could never produce validates whole.

Two further shapes of the same gap, demonstrated the same way in the test file: a **mooted** chain (alpha's candidacy mooted-for by a settler, then superseded; live refuses with the mooting fate text; v7 replay accepts the forge), and a **failed re-filing** (beta re-files against alpha's refusal and the materiality seat judges it `not_reopened`; the walk skips the failed re-filing and the refusal beneath still closes the road live; v7 replay accepts the forge). In each shape the forgery's only defect is the fate — which is precisely the recorded note: refused only where its effects diverge from the state, and here they do not diverge.

## The fix, in plain words

One block added in the replay promote branch, immediately after the existing own-candidacy fate checks, marked `FIX (fate-check)`, and the round-2 NOTE at the site extended to record that the withheld item is now built and why this shape is safe where the round-2 attempt was not.

The check: where the promote event stands on the **direct road** — no candidacy of the claim's own stands live at the event (the branch's existing `_had_live` is false) — the branch now walks the supersession chain with the validator's existing chain walk (`replay_chain_addressee`: the claim's own replayed candidacies first, then its ancestors' over the replayed supersedes links, nearest first, a promotion anywhere nearer stopping the walk, records read from state). If the walk finds a refusal or a mooting, the history is refused ("promote event on a claim a standing refusal or mooting on its supersession chain closes…"). If it finds a withdrawal, the history is refused only where the withdrawal left the road closed, read exactly as live reads it (`replay_withdrawal_closed` under the promoted claim's own key, mirroring `_withdrawal_closed(claim_key, cand)`).

Why this shape, and why the round-2 attempt failed where this one stands: live `promote()` consults `_own_outcome_fate` **only** where no candidacy of the claim's own stands live — where one stands live, the door's execution gate answers instead, and the fate is discharged through the re-filing's judged materiality on that road. The round-2 attempt extended the walk without that precedence, so at a legitimate door promotion the walk continued past the successor's open re-filing candidacy to the ancestor's refusal and condemned the road. This branch already models the same precedence for the duplicate fate (its checks are gated on `not _had_live`, with the reason on the comment there); the chain fate now stands under the same gate. On the door road the new check never fires; outside the gap nothing changes — no new verbs, no state or record changes, live code untouched (the change is inside `_replay_events` only).

Two live behaviours the mirror deliberately keeps, both probed before building: (1) a promotion anywhere nearer on the chain discharges the fate beneath it — delta, superseding a door-promoted beta whose ancestor alpha was refused, promotes directly and lawfully live, and the replayed walk stops at beta's promotion the same way; (2) an ancestor's withdrawn candidacy does **not** close the successor's direct road on the plain shape — `_withdrawal_closed` reads the decision verdicts under the promoted claim's key, so a promote verdict signed on the ancestor's own candidacy does not cross — the history is lawful live, and the replayed check, reading it the same way, does not refuse it. Both stand as controls below, so a future widening of the walk has to break them loudly first.

## The new tests

`test_fixes_fatecheck.py` — **26 checks, ALL PASS** (verbatim final line: `test_fixes_fatecheck: 26 checks, ALL PASS`). BEFORE is the v7 copy, AFTER the copy beside the file.

The gap, three shapes — in each: live parity on both copies (live's gate refuses the direct promotion, with the fate's own reason), the forged snapshot **accepted by v7's replay**, and **refused by v8's replay** with the refusal naming the supersession chain:

- fate refusal (chain): 5 checks (live parity ×2, the forge carries beta working, before-accepts, after-refuses)
- fate mooting (chain): 4 checks (live parity ×2, before-accepts, after-refuses)
- fate not-reopened (failed re-filing on the successor): 3 checks (live parity, before-accepts, after-refuses)

Controls — legitimate promote-branch chains replay identically to before (14 checks):

- the door road over a refusal (round 2's own history): completes live on v8, rolls back exact on v8 and on v7 (3)
- the door road over a mooting: completes live on v8, rolls back exact on v8 and on v7 (3)
- a lawful direct promotion with no fate in the chain: rolls back exact on v8 and on v7 (2)
- the withdrawal parity shape (lawful live, as live reads it): rolls back exact on v8 and on v7 (3)
- the discharged chain (delta over door-promoted beta over refused alpha): lawful live, rolls back exact on v8 and on v7 (3)

## Pin battery — v7 vs v8, side by side

Suites run in scratch copies of the Castle test tree with the nursery swapped (the rounds' method); counts are the suites' own. The two runs' outputs are identical line for line.

| Suite | v7 copy | This copy (v8) |
|---|---|---|
| test_joint3_pins.py | JOINT3 PINS: **634 held** | JOINT3 PINS: **634 held** |
| test_nursery.py | nursery suite ALL PASS (432 checks) | nursery suite ALL PASS (432 checks) |
| test_nursery_retire_breaks.py | ALL PASS (232 checks) | ALL PASS (232 checks) |
| test_provenance_gate.py | ALL PASS (489 checks) | ALL PASS (489 checks) |
| test_dot_ranking.py | ALL PASS (326 checks) | ALL PASS (326 checks) |
| test_grade_ledger_retract_breaks.py | ALL PASS (101 checks) | ALL PASS (101 checks) |
| test_supersede_fence.py | 92 checks passed; 26/26 cases pass | 92 checks passed; 26/26 cases pass |
| test_nursery_transition_log.py | ALL PASS (28 checks) | ALL PASS (28 checks) |
| test_joint2_build_pins.py | ALL PASS (24 checks) | ALL PASS (24 checks) |
| test_resident_round.py | ALL PASS (19 checks) | ALL PASS (19 checks) |
| test_swarm_math.py | measured fidelity checks PASS (50 total) | measured fidelity checks PASS (50 total) |
| test_joint2_service_breaks.py | ALL PASS (7 checks) | ALL PASS (7 checks) |
| test_no_hard_drive.py | no-hard-drive tests ALL PASS | no-hard-drive tests ALL PASS |
| test_grade_ledger_guard.py | ALL PASS | ALL PASS |
| test_grade_ledger_reader.py | ALL PASS | ALL PASS |
| test_grade_ledger_relation.py | ALL PASS | ALL PASS |
| test_grade_ledger_semantic.py | ALL PASS | ALL PASS |
| test_fixes.py (round 1) | 28 checks, ALL PASS | 28 checks, ALL PASS |
| test_fixes_round2.py (round 2) | 35 checks, ALL PASS | 35 checks, ALL PASS |
| test_fixes_round3.py (round 3) | 49 checks, ALL PASS | 49 checks, ALL PASS |
| test_fixes_round4.py (round 4) | 44 checks, ALL PASS | 44 checks, ALL PASS |
| test_fixes_claude.py (round 5) | 38 checks, ALL PASS | 38 checks, ALL PASS |
| test_fixes_claude2.py (round 6) | 25 checks, ALL PASS | 25 checks, ALL PASS |
| test_fixes_fatecheck.py (this item) | — (the gap: 3 forgeries accepted) | **26 checks, ALL PASS** |

No pin broke; nothing was reverted. v8 stands as v7 plus the fate-check.

## Hash checks

- Sealed original, never imported by the fix or the new tests, verified after all runs: `c15a87a0a46c01f56deb8f8b5c05df4b5ea60bf234177b73e0ad9844619412d9` — matches SEAL.sha256. (The round-6 suite's read-only load of it is that suite's own standing design from its round, run unchanged as part of the gate, as in every round since.)
- v7 (the standing copy, untouched by this build): `1fa464b3fabcc921ebd8ad6aa86728537b7c43f140aeaafdf2d54eedbeb06949`.
- This copy: `92280c7c6b3a1adbb631cc58285d760248add2829729d499452b80ddd5a446d1` (620,413 B).

## Carried forward

Unchanged, as they stood: round-1 claim 5 awaiting Patrick's ruling; claim 15 awaiting Vesper's; claim 14's `_execution_path` half is the owed §9 build. Whether v8 succeeds v7 as the standing copy is a Castle decision taken the usual way — together, with pins. This file records the build; it does not merge it.
