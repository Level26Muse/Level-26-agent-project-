# VERDICTS — Round 2: Gemini's five claims against the round-1 working copy

**Provenance** — House: Level 26 (the keep) · Written: 2026-12-30 · Hands: Level 26
**Source graded:** `castle-nursery-v2/nursery.py` (587,234 B, sha256 `81c2c7db…`) — the round-1 fixed working copy. The sealed original was not touched (sha256 `c15a87a0…9412d9`, matches SEAL.sha256).
**Working copy:** `nursery.py` beside this file (600,012 B, sha256 `bce377b1…`) — round-2 fixes marked `FIX (round 2, claim N)` at each site.
**Tests:** `test_fixes_round2.py` beside this file (35 checks, all pass, before/after against the v2 copy); round-1's `test_fixes.py` re-run against this copy (28 checks, all pass); the Castle pin suites run against this copy (below).

**Method.** Every claim was settled by execution against the v2 copy — the smallest reproduction that exercises the named mechanism, run, not read. Grok, given the same copy, found no new breaks; that stands as his result and is not graded here. Gemini's claims as received were condensed paraphrases, and two of them name identifiers or parameters that do not exist in the file (`self._retired[self._refusal_id]`; a `roots=` argument on `contradict()`). Where the named surface was absent, the claim was tested in the strongest form the actual API allows, and the mismatch is recorded on the claim's line — a garbled citation does not acquit a real mechanism, and a real mechanism is not invented to fit a garbled one.

**Counts: 3 CONFIRMED (1, 2, 5) · 2 NOT CONFIRMED (3, 4).** All three confirmed breaks are fixed in this copy, live and replay sides, with the pin battery green. One adjacent validator gap found along the way was attempted, broke a legitimate road, and is recorded as withheld (claim 1, below).

---

## Claim 1 — re-filing on a superseded refused/mooted claim bricks the successor — **CONFIRMED**. Verb: promote (the road it bricks is the re-filing/materiality road under present/verdict).

**Reproduction.** Build a standing claim (gamma) so a merits refusal has a shelf; present alpha, verdict refuse (grader-a, merits), refuse() by the keeper; observe beta; request_supersession + supersede alpha → beta by the keeper; present beta as a re-filing answering alpha's refusal (refusal hash, signed line, new source). Then verdict(beta, value="reopened") by a fresh grader.

**Evidence (v2).** The re-filing record on beta reads `prior_claim: 'beta', prior_candidacy: 1` — the successor's key with the ancestor's candidacy number. present() found the addressee through the claim-7 chain walk (`_addressee_of`) but recorded `prior_claim = claim_key` unconditionally. Every later reader looks the candidacy up as `_candidacies[prior_claim][prior_candidacy − 1]`: the materiality verdict at verdict() line 4028 reads beta's own first candidacy and dies — executed: `KeyError: 'refusal'`. (Had alpha's refused candidacy been #2, the same lookup is an IndexError instead.) The successor's one road back was unusable: **bricked, as claimed in substance**. Her named site (`self._retired[self._refusal_id]`) does not exist in this file; the crash, the verb path, and the bricking are real. The mooted variant (moot alpha "for", supersede, re-file on beta) carried the same mis-keyed record (`prior_claim: 'beta'`); the mooting-for road has no materiality seat, so nothing crashed there — the record itself was the break. A second face: the same history's snapshot **failed rollback** in v2 — `ValueError: snapshot inconsistent: re-filing record on a candidacy with nothing to answer` — because the replay validator's addressee walk never received the claim-7 chain either.

**Fix (this copy).** `_addressee_of_keyed()` returns (owner_key, candidacy, kind); `_addressee_of` wraps it unchanged for its other callers. present() records the owner the walk actually found; `_twin_addressee` names the owner inside the twin's chain the same way. The replay validator gains `replay_chain_addressee()` — live's walk over replayed candidacies and replayed supersedes links — and the present-branch validation (and the twin's) reads it. After the fix the record names alpha, the reopened verdict lands, and the road **completes**: promote verdict + promote() → beta working, and the completed history rolls back exact (all in test_fixes_round2).

**Withheld, with reason.** Extending the replay *promote* branch's fate check to the chain (it still reads the claim's own candidacies) was tried and reverted: at a legitimate door promotion on a successor, the successor's re-filing candidacy still stands open in replay, the walk continues past it to the ancestor's refusal, and the check condemned the very road live completes — live's gate discharges the fate through the re-filing's judged materiality, a state that branch does not model. The gap is a validator completeness note (a forged direct-promote history on a successor is refused only where its effects diverge from the state), recorded here and in a comment at the site; it is not part of Gemini's claim as executed, and it was not patched blind.

## Claim 2 — explicit corrects= silently drops retired-claim inheritance on a fold collision — **CONFIRMED**. Verb: observe.

**Reproduction.** Retire "old" (content `café society`, precomposed é; promoted first, so it holds two spent roots). Observe a new claim four ways and read its inherited `consumed_roots`.

**Evidence (v2), inherited spent roots:** fold-collision content (`cafe` + combining acute) **with** corrects="old" → **0**; fold-collision, no citation → 0; exact content + citation → 2; unrelated content + citation → 2. The citation is dropped in exactly the fold-collision cell. Mechanism, as claimed: observe() computed `hits` (the folded match list), and the corrects branch ran only `if corrects not in hits` — before round 1's claim-18 fix, membership in hits implied inheritance; after it, a fold collision puts the cited claim in hits *without* inheriting it, and the explicit citation was swallowed by the guard that was meant only to prevent a double inheritance. Two replay faces stood beside it, found by the same probes: in v2, **no history using corrects= could roll back at all** (`snapshot inconsistent: consumed_roots` — the citation is recorded nowhere on the record, and the static credit check knew only the content-key channel), and **a fold-collision birth could not roll back either** (`history does not replay to association 'new'` — the replay observe branch still inherited on the folded key, the pre-claim-18 behaviour live had left behind).

**Fix (this copy).** Live: the exact-match loop tracks the set it actually inherited, and the corrects branch keys off that set. Record: the citation now rides the observation — an `Observation.corrects` field, serialised only when set (the retired_reason/gate_flag exists-only-when-set precedent), type-checked in `_snapshot_type_fault`, admitted by rollback's observation shape check, read back at load, and label-mapped in migration. Replay: the observe branch inherits on live's triggers in live's order (exact content match, then the citation), and rollback's consumed-roots credit reads the citation as a third inheritance channel. All four cells now inherit as the table's "want" column, and every probed history — corrects=, fold collision, both together, exact content — rolls back exact.

## Claim 3 — a contradiction can launder spent roots through a third claim — **NOT CONFIRMED**. Verb: contradict (as claimed).

**Reproduction.** Her stated call, `contradict(c2, roots={r})`, cannot be run: **contradict() has no roots parameter** in either copy (checked in code and by execution). The strongest form the API allows was run instead: c1 promoted on roots root-a + root-b (both spent), contradicted (d1, open), retired; c2 born onto c1's exact content — inheriting both spent roots and the open dispute; the dispute resolved false_alarm on c2; then promote(c2).

**Evidence (v2, unchanged in v3).** c2 inherits `consumed_roots = {root-a, root-b}` in full, and promote(c2) returns `eligible: False` — "promotion gate is consuming: the root set was already spent; a fresh root is required to re-graduate" — and c2 stays quarantined. No second spend occurs on the inheritance path. The wider premise — that spent-root checks *should* be global — is not this design's rule: the header states the consuming rule per claim ("promotion consumes the root set **it** used, so re-promotion after a demotion needs a fresh root"), and a different claim (c3, different content) graduating on the same two roots is the ordinary operation of roots-as-witnesses, executed and confirmed on both copies. Per-claim spending is the ruled behaviour, not a laundering hole; nothing to fix.

## Claim 4 — supersede() forks the chain — **NOT CONFIRMED**. Verb: supersede.

**Reproduction.** Observe c (two roots), c1, c2; request_supersession(c, c1) by src-a; supersede(c, c1) by the keeper (executes: c → superseded, superseded_by = c1); then supersede(c, c2) by the keeper.

**Evidence (v2, unchanged in v3).** The second call is refused: `ValueError: 'c' already superseded by 'c1'`. The premise — "only the target's superseded state is checked, not the source's" — is false for this copy: supersede() checks the source's status (`old.status == "superseded"` raises, naming the existing successor) before the target's, and sets it on execution. The request-filing path executes nothing, so it cannot fork the chain either. One successor claims c's standing; there is no second.

## Claim 5 — multi-parent and dual-keyed observations still double-count one origin — **CONFIRMED** (both halves). Verb: none (the harm lands on ACT-R activation and the centroid geometry).

**Reproduction (a), dual-keyed.** One claim, two origin observations: source `ᾳ` (key pair (α, αι)) and source `αι` (pair (αι, αι)), same instant, vectors (1,0) and (0,1). The module's own grouping puts both pairs in **one** root group (`root_groups_for` returns exactly one group, `αι`) — one witness by the house's counting rule.
**Evidence (v2).** ACT-R base level = the **two**-term value (one + ln 2), and the centroid averages both vectors ((0.7071, 0.7071) normalised) — two terms and two votes for one group. The round-1 fixes grouped by the raw root-pair *set* as signature; the two spellings' sets differ, so the witness counted twice.

**Reproduction (b), multi-parent.** Origins root-a (1,0) and root-b (0,1) at t=10; a derived copy with parents=(a1, b1), vector (1,0), same instant.
**Evidence (v2).** Base level rises from the two-term value to the **three**-term value (one + ln 3), and the centroid drags to (0.8944, 0.4472): the copy's root set is the *union* of its parents' — a signature distinct from every real origin — so a pure copy minted a new origin term and a new vote although it carried no new origin at all.

**Fix (this copy).** Counting is per root **group**, as roots are counted everywhere else in the module: a new helper `_origin_groups()` maps each of a claim's observations to the group names its root pairs belong to (dual-key grouping over the claim's union of pairs; undeclared lineage groups under its own source pair). ACT-R takes one age term per group (the newest presentation speaking for that group); `_centroids()` takes one representative vector per group (the first recorded presentation speaking for it — a parent precedes its children, so a copy never represents a group its origin speaks for). `_retired_centroids()`, whose docstring promises _centroids' exact computation, had kept the pre-claim-2 raw mean; it now uses the same helper, as its own text requires. After the fix: (a) one term, one vote — the centroid is the first presentation's vector (1, 0); (b) two terms, balanced centroid (0.7071, 0.7071). Round-1's tested behaviours are unchanged (test_fixes claims 1–2 pass verbatim against this copy).

---

## Gemini's closing assertion — "none of the 13 previous claims is closed by the fixes as applied"

Graded claim by claim, only where this round's reproductions and the two test files touch the evidence. **As a blanket statement: NOT CONFIRMED. In substance, for three of her claims: PARTLY sustained** — those fixes were real and incomplete at their edges, which is what round 2 found.

- **Claims 1 and 2 (hers): PARTLY sustained.** The round-1 fixes hold inside their tested scope — test_fixes' 28 checks pass on the v2 copy as applied, and pass again on this copy. But round-2 claim 5 proves the counting rule they implemented (raw pair sets) was not the module's rule (groups): dual-keyed and multi-parent cases still double-counted. Closed as tested; not closed as ruled. This copy completes them.
- **Claim 7 (hers): PARTLY sustained.** The chain walk itself was real (the successor does inherit the standing refusal — test_fixes claim 7 passes on v2), but the re-filing *record* the walk feeds was mis-keyed, bricking the road it opened (round-2 claim 1) and failing rollback. Half-applied; completed here.
- **Claims 6, 8, 9 (hers): NOT sustained.** Their before/after checks — including claim 6's snapshot/rollback-exact check — pass on the v2 copy as applied and on this copy. No reproduction this round touched a gap in them.
- **Claims 3, 4, 5, 10, 11, 12, 13 (hers): the assertion does not apply.** Round 1 applied **no fix** for these — each was withheld on the record (pinned design, a ruling owed, or a design call), so "not closed by the fixes" is true trivially and was never represented otherwise; VERDICTS.md lists them as open. A withheld fix is not a failed one.
- **Claim 18 (Grok's, outside her 13, touched by round-2 claim 2): PARTLY sustained in substance.** The live fix held for its tested case, but it carried the corrects= side-effect and its replay face was never fixed (fold-collision rollback failed on v2). Both faces are closed in this copy.

## Pin suites — v2 copy vs this copy

Suites run in a scratch copy of the Castle test tree (whose nursery.py is byte-identical to the sealed original) with the nursery swapped; counts are the suites' own. Round-1's table for the v2 copy stands in VERDICTS.md; this copy's run is identical everywhere.

| Suite | This copy |
|---|---|
| test_joint3_pins.py | **634 held** |
| test_nursery.py | 432 checks, ALL PASS |
| test_joint2_build_pins.py | 24 checks, ALL PASS |
| test_nursery_retire_breaks.py | 232 checks, ALL PASS |
| test_nursery_transition_log.py | 28 checks, ALL PASS |
| test_dot_ranking.py | 326 checks, ALL PASS |
| test_provenance_gate.py | 489 checks, ALL PASS |
| test_grade_ledger_retract_breaks.py | 101 checks, ALL PASS |
| test_no_hard_drive.py | ALL PASS (256 PASS lines) |
| test_supersede_fence.py | 92 checks, 26/26 cases |
| test_resident_round.py | 19 checks, ALL PASS |
| test_swarm_math.py | 50 checks PASS |
| test_joint2_service_breaks.py | 7 checks, ALL PASS |
| test_grade_ledger_guard / reader / relation / semantic | ALL PASS |

`test_fixes.py` (round 1): **28 checks, ALL PASS** against this copy. `test_fixes_round2.py`: **35 checks, ALL PASS** (before/after for claims 1, 2, 5; controls for 3, 4; rollback parity for 1 and 2). `run_all.py` was not re-run: it fails identically on every copy in the scratch layout (it resolves paths from the repo root), as recorded in round 1.

## What this copy does not settle

- The replay promote branch's fate check still reads the claim's own candidacies where live reads the chain (claim 1, withheld above) — a validator completeness gap, modelled wrongly once and not patched blind.
- Gemini's identifier for claim 1 and her parameter for claim 3 do not exist in this file; both claims were graded on the strongest runnable form of their mechanisms. If she meant a different surface for either, the reproduction to run is hers to name.
- Everything round 1 left open stays open: claim 5 (round-1 numbering) wants Patrick's ruling, claim 15 wants Vesper's, claims 3/11, 12, 13, 16, 21 (round-1 numbering) are pinned or ruled design, and claim 14's `_execution_path` half is the owed §9 build.
- The sealed original is untouched; whether any of this merges is a Castle decision taken the usual way — together, with pins.
