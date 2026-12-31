# VERDICTS — Round 4 (Gemini's round-4 claims, verified claim by claim)

**Date:** Dec 30, 2026. **Copy under test:** `castle-nursery-v4/nursery.py` (the round-3 working copy). **This folder:** the round-4 working copy — no code change; the header block recording this round is the only difference from v4.
**Tests:** `test_fixes_round4.py` beside this file (44 checks, all pass, controls against the v4 copy and this one); round-1/2/3 test files re-run against this copy (28 / 35 / 49 checks, all pass); the Castle pin suites run against this copy (below), identical everywhere.
**Gemini's round-4 marks on the earlier claims, as received:** her three round-3 claims are CLOSED in v4 — taken as she gave it, not re-graded here. This round settles only her one new claim.

**Counts: 0 CONFIRMED · 0 PARTLY · 1 NOT CONFIRMED.**

---

## Claim 1 — an open dispute laundered through supersession — **NOT CONFIRMED**. Verbs: supersede, then promote.

**Her claim.** Promotion from quarantine to working requires no unresolved contradiction, and standing cannot be restored or earned while one stands. Yet: build c1 with at least `min_roots` independent origins and non-conflicting vectors; `contradict("c1", "d1", "doubt", source_id="s3")` so c1 is disputed with open contradiction d1; `supersede("c1", "c2", source_id="keeper", reason="move")` onto a target c2 that already has at least `min_roots` independent roots (or bring c2 to `min_roots`); then `promote("c2", actor="keeper")` — c2 thereby earns working standing while c1's contradiction stands unresolved. The dispute is shed onto the tombstone; the successor graduates clean.

**Reproduction.** Her trigger executed verbatim in shape (variant A in the tests), plus every variant the settlement required: the keeper path with and without a root's standing request (A, A2); c2 rooted before and after the supersede (A, B); a successor already working (C); a promoted ancestor (K); fence path (b), all promotion-time roots together, no keeper hand (D); fence path (c), the keeper alone after the public delay on a rootless ancestor (I); the narrow sole-author door under another hand's doubt and under the author's own (E/F); a two-hop supersession chain (G); a contradiction-id collision on the successor (J); the design's own road as control (H); and the replay face inspected directly (L).

**Evidence (v4), the trigger itself.** The supersede executes (on s1's standing request — path (a); see A2 below). The successor does **not** come out clean:

- c2's `contradictions` after the supersede: `['d1']` — the ancestor's open contradiction, carried. c1 keeps its own copy on the tombstone; nothing is shed anywhere.
- c2's status: `disputed`, `disputed_from='quarantine'` — the migration demotes the successor the moment the carried doubt lands.
- `promote("c2", actor="keeper")` returns `eligible=False`, reasons `['1 unresolved contradiction(s)']`; c2 stays disputed. No event is written.
- The history rolls back exact, and rolled into a fresh nursery the replayed c2 carries `['d1']`, stands disputed, and its `promotion_check` refuses identically (variant L; hash matches).

The migration is the same code on both faces: live `supersede()` carries `old.contradictions` into `new.contradictions` (prefixing on collision — variant J: the successor's own `d1` survives and the carried copy lands as `c1:d1`; both block, "2 unresolved contradiction(s)"), and the replay supersede branch performs the identical carry and demotion. The site carries the design's sentence in its own comment: *"Identity change is not laundering: spent roots and unresolved contradictions travel to the successor, so re-observing the same sources under a new name cannot re-spend them or shed a dispute onto the tombstone."* The module header states the promotion term she cites — "no unresolved contradiction" — and `promotion_check` enforces it against the successor's own, now-inherited, contradiction set. Her premise (the successor is a new claim the ancestor's dispute does not reach) is the reading the design text refuses in so many words.

**Evidence, the variants.** Every road the fence allows was driven; the dispute rides all of them:

- **A2 (her trigger as literally written).** `supersede(..., source_id="keeper")` with no root request, while eligible roots stand, is refused by the fence itself (`ValueError`: supersession needs the fence of design section 2). The keeper-alone road exists only where no eligible root exists (path (c), variant I) — and there too the dispute rides and promotion is refused; the early attempt, before the 200-event public delay, is refused.
- **B (roots after).** c2 at one root for the supersede, second root landed after: c2 carries `d1` from the moment of the supersede; the later root changes nothing; promotion refused.
- **C (working successor).** With orthogonal geometry c2 graduates honestly first (`promotions=1`). The supersede then demotes it: status `disputed`, `disputed_from='working'`, `demotions=1`, carrying `d1`. Promotion refused on two terms (the contradiction, and the consuming gate). The design's road out is not a fresh promotion: the contradictor's false-alarm resolution **on the head** restores c2 to `working` with `promotions` still 1 — restoration, not re-graduation, exactly as `resolve()`'s docstring and the header state it.
- **K (promoted ancestor).** c1 promoted, then contradicted (disputed from working), then superseded on path (a): c2 carries `d1`, stands disputed, promotion refused.
- **D (path (b)).** On a promoted c1, s1's request plus s2's execution — no keeper hand anywhere in the act — executes the supersede; c2 carries `d1`; promotion refused. (On an *unpromoted* c1 this path does not exist: the fence of a never-promoted claim is its creation roots alone — probe-verified, `s2` is not among them — which is why the path-(b) run stands on a promoted ancestor.)
- **E/F (the sole-author door).** The door never executes on a disputed claim at all: `_narrow_door` requires status `quarantine`, and a contradicted claim stands `disputed` — whose-ever the doubt is, another hand's (E) or the author's own (F). The call degrades to a filed `supersede_request` event and returns it; c1 stays disputed, c2 untouched. There is no door-shaped variant of the laundering to grade.
- **G (chain).** c1 → c2 → c3: `d1` rides both hops; the final head stands disputed carrying it; promotion refused.

**Evidence, the control (H).** On her trigger's exact shape, after the supersede the contradictor withdraws on the head — `resolve("c2", "d1", source_id="s3", disposition="false_alarm")` — and only then does `promote("c2", actor="keeper")` pass, on c2's own roots, with the contradiction set empty. Standing follows the dispute being *answered*, on the claim that now carries it — the design's stated road, working as stated. Nothing in any variant earns standing while a carried contradiction stands unresolved.

**Fix state.** None. No fix was attempted and none is needed: the claimed mechanism is the precise mechanism the code names and refuses, in live code and in replay, on every fence path. This copy differs from v4 only in its header block, which records this round; the round-4 test file is a controls file (44 checks, identical expectations on both copies) rather than a before/after file, because there is no before/after in behaviour to show.

---

## Pin suites — v4 copy vs this copy

Suites run in scratch copies of the Castle test tree (whose nursery.py is byte-identical to the sealed original) with the nursery swapped; counts are the suites' own. Identical everywhere — expected, as the only difference is a header comment, and verified rather than assumed.

| Suite | v4 copy | This copy |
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

`test_fixes.py` (round 1): **28 checks, ALL PASS** against this copy. `test_fixes_round2.py`: **35 checks, ALL PASS**. `test_fixes_round3.py`: **49 checks, ALL PASS**. `test_fixes_round4.py`: **44 checks, ALL PASS** (controls on both copies: her trigger, the fence-refusal control, variants B/C/D/I/E/F/G/J/K, the honest-road control H, the replay inspection L). `run_all.py` not re-run: it fails identically on every copy in the scratch layout (it resolves paths from the repo root), as recorded in rounds 1–3.

## What this copy does not settle

- Carried forward unchanged from rounds 1–3: the replay promote branch's fate-check completeness note (round-2 claim 1, withheld there); round-1 claim 5 awaiting Patrick's ruling; claim 15 awaiting Vesper's; claims 3/11, 12, 13, 16, 21 (round-1 numbering) pinned or ruled design; claim 14's `_execution_path` half is the owed §9 build.
- The sealed original is untouched (sha256 `c15a87a0…9412d9`, matches SEAL.sha256); whether any working copy merges is a Castle decision taken the usual way — together, with pins.
