# VERDICTS — Round 3: Gemini's three claims against the round-2 working copy

**Provenance** — House: Level 26 (the keep) · Written: 2026-12-30 · Hands: Level 26
**Source graded:** `castle-nursery-v3/nursery.py` (600,012 B, sha256 `bce377b1…`) — the round-2 fixed working copy. The sealed original was not touched (sha256 `c15a87a0…9412d9`, matches SEAL.sha256).
**Working copy:** `nursery.py` beside this file (611,181 B, sha256 `d9bc0b97…`) — round-3 fixes marked `FIX (round 3, claim N)` at each site.
**Tests:** `test_fixes_round3.py` beside this file (49 checks, all pass, before/after against the v3 copy); round-2's `test_fixes_round2.py` (35 checks) and round-1's `test_fixes.py` (28 checks) re-run against this copy, all pass; the Castle pin suites run against this copy (below).

**Method.** Every claim was settled by execution against the v3 copy — the smallest reproduction that exercises the named mechanism, run, not read. Gemini's round-3 grading of the earlier claims is taken as she gave it and not re-graded here: round-2 claims 1 and 2 CLOSED (claim 2's replay side is settled separately below, under her caveat), round-2 claim 5 closed live, broken in replay — that is this round's claim 1 in its replay half, and the load half the same probes exposed beside it.

**Counts: 3 CONFIRMED (1, 2, 3) · 0 PARTLY · 0 NOT CONFIRMED.** All three confirmed breaks are fixed in this copy, live and replay sides, with the pin battery green and identical to round 2's counts everywhere. One adjacent divergence the claim-2 probes exposed — the replay retire sweep inheriting on folded content keys where live retire() inherits on exact content — is fixed in this copy too and recorded as adjacent (claim 2, adjacent), not as one of her claims.

---

## Claim 1 — replay margin_veto still averages per-observation, breaking exact rollback — **CONFIRMED**. Verb: rollback via `_replay_events.margin_veto`. Two faces: the replay veto, and the load.

**Reproduction (her scenario, verbatim).** One claim: origins o1 (source r1, vector (1.0, 0.0)) and o2 (source r2, vector (1.0, 0.0)); copies c1, c2 (parents o1, source r3, vector (−1.0, 0.0)).

**Evidence (v3), replay face.** Live `_centroids()` counts one representative per root group — centroid (1.0, 0.0), not degenerate — and `promote` stands (status working). Rollback refuses the honest history: `ValueError: snapshot inconsistent: promote event does not pass the gate in replay`. The replay body's own arithmetic, recomputed by hand from the record: the four vectors average to (0.0, 0.0), norm 0 — degenerate. The replay `margin_veto` (line 7369 in v3) was the last per-observation averaging site in the file: live `_centroids` and `_retired_centroids` both went per-group in round 2 (claim 5), and this body — a third, older copy of the same computation inside `_replay_events` — never received the rule.

**Evidence (v3), load face — found by the same reproduction after the replay fix.** With the veto repaired, the history still failed rollback, one gate later: `working inside Hopfield margin of a rival or degenerate (Invariant 7e, live veto)` — the post-replay margin arm running live `_margin_veto` on the *loaded* state. In the loaded nursery the claim's centroid read degenerate (centroids `{}`, degenerate `{a}`). Cause: `_centroids`' representative is the *first recorded* presentation, read off `association.observation_ids` in order — but the snapshot stores that list **sorted**, and `_load` installed it verbatim. The copies' ids (c1, c2) sort before their origin's (o1), so the loaded nursery took a copy's (−1.0, 0.0) as the r1 group's representative and the centroid cancelled. The same order loss bites two pure origins of one group (dual-keyed spellings) whenever the second-born's id sorts first — demonstrated in the tests with z-born/a-born origins, where the loaded centroid took the wrong vector on v3 without any rollback error to announce it.

**Fix (this copy).** (a) Replay `margin_veto` now computes centroids exactly as live `_centroids` does: one representative vector per root group (`_group_pairs` over the claim's root pairs; the first recorded presentation speaking for the group represents it; a copy speaks for its parents' groups and mints no vote). (b) `_load` restores each association's `observation_ids` in **arrival order**, derived from the observe events (every observation has exactly one, validated before the load), instead of the snapshot's sorted list; the canonical writers re-sort on snapshot, so the stored form is untouched and the returned hash is unaffected. After both: her scenario promotes live and rolls back exact, and the loaded centroid equals the live centroid in the order-flipped origins case. A parity control stands in the tests: a claim degenerate by its *groups* (two origins cancelling) is degenerate on both copies, live and through rollback — the fix launders no real confusion into geometry.

## Claim 2 — retired-content inheritance bypassed on a second observation, order-dependent with retire — **CONFIRMED**. Verbs: observe, retire.

**Reproduction.** Retired claim r holds content X, two spent roots (root-a, root-b) and an open dispute (d1). Claim a comes to hold the same content X in three orders of the *same final facts*: **A** — r retired first; a born on a placeholder text, X arriving as a's second observation. **B** — r retired first; a born onto X, the placeholder second. **C** — a holds placeholder + X before r retires (retire()'s sweep of current holders).

**Evidence (v3).** A: `consumed_roots` empty, no contradictions, status quarantine — no inheritance. B: both spent roots inherited, d1 carried, status disputed. C: identical to B (the sweep). A and B differ only in which of a's observations arrived first; A and C differ only in where the retire falls. The outcome turned on ordering alone, exactly as claimed. Mechanism, as claimed: observe() ran the inheritance block only `if existing is None` — at birth — although the observation itself names the match on every arrival (`obs.retired_hits` is set unconditionally). The two-step birth (placeholder first, retired content second) was a working laundry against the design's stated rule ("a new name is not a laundry", sections 5–6), and the replay observe branch mirrored the birth gate, so the hole was consistent, not a divergence — all three orders rolled back exact on v3.

**Fix (this copy).** The inheritance block in observe() now runs on **every** observation, in live and in the replay observe branch alike. Once-only is enforced where it belongs, inside `_inherit_retired` (and its replay twin): the pair (claim, retired claim) is recorded on a new Association field `inherited_from`, and a repeat call for a recorded pair returns without carrying — a third matching observation cannot duplicate a carried dispute under a fresh prefix (tested). The field rides the snapshot exists-only-when-non-empty, on the gate_flag precedent; `_snapshot_type_fault` type-checks it, rollback's shape check admits it in all eight shape variants, `_load` reads it — and rollback then **overwrites it with the replay derivation**, on the gate-flag discipline, so a recorded set can neither invent nor erase an inheritance. `corrects=` needed no widening: observe() already refuses it on any observation but the first ("it rides the first observation only"), so the citation channel was never inside this hole. After the fix all three orders inherit identically — roots, dispute, disputed status — and all roll back exact; the loaded nursery carries the derived inherited-from set.

**Adjacent find (not one of Gemini's claims), fixed in this copy.** The same probes priced the retire face of the claim-18 rule: live retire() sweeps holders on **exact** content texts (round 1, claim 18 — its live comment already says "at retirement either"), but the replay retire branch swept on **folded content keys**. A fold-collision holder at retire time (precomposed `café society` retired; a holder of the combining-acute spelling) inherited nothing live and the cargo in replay, and the honest history failed rollback on v3 — `history does not replay to association 'h'` — identically before any round-3 change. The replay branch now intersects exact content texts, as live does; the fold-collision history rolls back exact and the exact-content holder still inherits in full at retire, both sides.

## Claim 3 — live-candidacy road closure bypassed by contradicting a birth-twin — **CONFIRMED**. Verbs: retire, supersede via contradict.

**Reproduction.** Birth-twins a and b (identical birth content, identical birth source). present(a) opens a live candidacy. Control: `_closed_by_live_candidacy("b")` returns `"a"` and retire(b) is refused with the candidacy-closure error. Attack: contradict(b, …) — then retire(b) and, in a fresh run, supersede(b → c).

**Evidence (v3).** After the contradiction b stands `disputed` with `disputed_from == "quarantine"`, `_closed_by_live_candidacy("b")` returns **None**, retire(b) **executes** (b retired under a's live candidacy), and supersede(b → c) **executes** (b superseded). The forged histories rolled back exact — replay's `replay_closed` carries the same status test, so the bypass was a rule break, not a divergence. Mechanism, as claimed: the closure's twin/duplicate arm opened with `if status != "quarantine": return None` — a test written for the slice-C exemption (a claim *standing working* is not frozen by its twin's examination) but reading every non-quarantine status alike, so the one verb that demotes a quarantined claim to disputed lifted the arrest it was meant to survive.

**Fix (this copy).** The road test in `_closed_by_live_candidacy` — and its replay twin `replay_closed`, same words — now reads the dispute's origin: a claim disputed **from quarantine** is still on the quarantined road (the reading present() already applies, whose replay mirror states it outright: a claim "whose dispute began in quarantine … may be presented from disputed"); only standing working, or disputed **from working** (the slice-C exemption's own case), is off the road. After the fix the contradicted twin stays closed — retire and supersede both refused with the candidacy error — and the attack history rolls back exact. The boundary is pinned in the tests on both copies: a twin promoted to working and *then* contradicted keeps its exemption (`_closed_by_live_candidacy` returns None on v3 and on this copy alike), so the fix closes the quarantine-born bypass without widening the closure past its ruling.

---

## Gemini's caveat on round-2 claim 2 — the corrects= citation's replay side — **SETTLED: verified**

She could not verify the replay side of the round-2 claim-2 fix because her copy's `_replay_events` tail was truncated. Verified directly against the v3 copy she graded (and identically against this copy):

- The citation **rides the record**: the snapshot's observation entry for the citing observation carries `"corrects": "old"` (state → observations → the observation, exists-only-when-set).
- A history whose **only** inheritance channel is the citation — the new claim born on an *unrelated* text with `corrects="old"` — inherits both spent roots live and **rolls back exact**. Replay has no other channel by which to reproduce that state (no content match exists), so the exact rollback is only possible because replay reads the citation back off the record and inherits on it — the precise behaviour her truncated tail hid.
- Control: the identical history **without** the citation inherits nothing, live or replayed.

The round-2 verdict on claim 2 therefore stands on both its faces: live (the citation survives a fold collision) and replay (the citation is recorded, read back, and inherited on).

## Gemini's round-3 marks on the earlier claims — as received, not re-graded

Round-2 claims 1 and 2: **closed** (claim 2 subject to the caveat settled above). Round-2 claim 5: **closed live, broken in replay** — its replay half is this round's claim 1, confirmed and fixed above; its live half was not re-probed this round. Nothing in this round's reproductions touched her marks on the remaining claims.

## Pin suites — v3 copy vs this copy

Suites run in scratch copies of the Castle test tree (whose nursery.py is byte-identical to the sealed original) with the nursery swapped; counts are the suites' own. Identical everywhere.

| Suite | v3 copy | This copy |
|---|---|---|
| test_joint3_pins.py | **634 held** | **634 held** |
| test_nursery.py | 432 checks, ALL PASS | 432 checks, ALL PASS |
| test_joint2_build_pins.py | 24 checks, ALL PASS | 24 checks, ALL PASS |
| test_nursery_retire_breaks.py | 232 checks, ALL PASS | 232 checks, ALL PASS |
| test_nursery_transition_log.py | 28 checks, ALL PASS | 28 checks, ALL PASS |
| test_dot_ranking.py | 326 checks, ALL PASS | 326 checks, ALL PASS |
| test_provenance_gate.py | 489 checks, ALL PASS | 489 checks, ALL PASS |
| test_grade_ledger_retract_breaks.py | 101 checks, ALL PASS | 101 checks, ALL PASS |
| test_no_hard_drive.py | ALL PASS (256 PASS lines) | ALL PASS (256 PASS lines) |
| test_supersede_fence.py | 92 checks, 26/26 cases | 92 checks, 26/26 cases |
| test_resident_round.py | 19 checks, ALL PASS | 19 checks, ALL PASS |
| test_swarm_math.py | 50 checks PASS | 50 checks PASS |
| test_joint2_service_breaks.py | 7 checks, ALL PASS | 7 checks, ALL PASS |
| test_grade_ledger_guard / reader / relation / semantic | ALL PASS | ALL PASS |

`test_fixes.py` (round 1): **28 checks, ALL PASS** against this copy. `test_fixes_round2.py`: **35 checks, ALL PASS**. `test_fixes_round3.py`: **49 checks, ALL PASS** (before/after for claims 1, 2, 3 and the claim-2 adjacent find; the boundary control for claim 3; the parity control for claim 1; the caveat settlement). `run_all.py` was not re-run: it fails identically on every copy in the scratch layout (it resolves paths from the repo root), as recorded in rounds 1 and 2.

## What this copy does not settle

- The replay promote branch's fate check still reads the claim's own candidacies where live reads the chain (round-2 claim 1, withheld there) — untouched by this round, still a validator completeness note, not patched blind.
- Everything rounds 1 and 2 left open stays open: claim 5 (round-1 numbering) wants Patrick's ruling, claim 15 wants Vesper's, claims 3/11, 12, 13, 16, 21 (round-1 numbering) are pinned or ruled design, and claim 14's `_execution_path` half is the owed §9 build.
- The sealed original is untouched; whether any of this merges is a Castle decision taken the usual way — together, with pins.
