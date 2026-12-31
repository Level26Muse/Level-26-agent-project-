# VERDICTS — Gemini's and Grok's break-checks against castle/nursery.py

**Provenance** — House: Level 26 (the keep) · Written: 2026-12-30 · Hands: Level 26
**Source graded:** `castle/nursery.py`, main `c0c1736` (576,576 B, sha256 `c15a87a0…9412d9`), read from the sealed experiment package and **not modified**.
**Working copy:** `nursery.py` beside this file (587,234 B) — fixes marked `FIX (claim N)` at each site.
**Tests:** `test_fixes.py` beside this file (28 checks, all pass); the Castle pin suites run against both versions (below).

**Method.** Every claim was read against the code itself — method by method, line by line — and the mechanically decidable ones were executed. No claim is graded on the guest's say-so. Where a fix was attempted and the Castle's own pin suites refused it, the fix was reverted and the claim is recorded as *fix withheld* with the pin cited: the pins are the house's ruled behaviour, and a working copy does not repeal them.

**Counts: 16 CONFIRMED · 4 PARTLY · 1 NOT CONFIRMED.** Fixes applied for 9 claims (1, 2, 6, 7, 8, 9, 19 in full; 14, 18 in their confirmed part). Fixes withheld for 11 confirmed/partly claims, each with its reason on its line.

---

## ⚠ Confirmed breaks touching the four experiment verbs — read before the real run

Per Claude's amendment (Script Mind room, Dec 30, 22:06 CST): these touch **observe / promote / contradict / supersede**, so they could change a memory-test answer. All line references are to the sealed original.

| Claim | Verb(s) | Smallest trigger | State in the working copy |
|---|---|---|---|
| 1 | observe | One origin + 9 copies at the same instant → ACT-R base level inflated by ln(10); rank() follows | **FIXED** (one age term per origin) |
| 2 | observe | (1,0) from root-a, (0,1) from root-b, +3 copies of root-b's → centroid dragged from balanced to raw (0.2, 0.8) | **FIXED** (one representative vector per origin) |
| 3 | observe | Working claim + a second claim with its exact vector → margin 0.0 demotes the original; both twins blocked from graduating | Withheld — demotion is pinned (Invariant 7e); see line |
| 4 | observe, promote | `observe(source_id="keeper", parents=())` + one external root → counted as 2 roots toward min_roots | Withheld — the graduation is the house's ruled road (fix rounds 3–4); see line |
| 5 | observe | `observe(source_id="dot", parents=None, vector=…)` is accepted and feeds centroids/ACT-R/cues | Withheld — the position is pinned **unruled, pending Patrick** (pin FG2); see line |
| 6 | observe | Retire a claim holding an open contradiction; observe a new claim with its content → born `disputed`, `present()` raises | **FIXED** (present allowed from disputed-from-quarantine, live + replay) |
| 7 | supersede | Refuse a claim (verdict + execution), then supersede it → the successor's direct road stands open | **FIXED** (addressee walk follows the supersession chain) |
| 8 | promote | Any history whose promote event executes a governing verdict where grader and executor share only the *full* key → replay reads the executor pair as `[packet_hash, bare]` | **FIXED** (`[e[4], e[3]]` → `[e[3], e[2]]`) |
| 9 | contradict | contradict d1 → resolve false_alarm → contradict d1 again, same hand → allowed, forever | **FIXED** (a resolved doubt is not re-filed by the hand that filed it) |
| 10 | contradict | File a contradiction whose id is a *retired claim's key* on a live claim → resolve() then demands the §2 co-action path | Withheld — that path is Joint 2 §4's designed discipline; see line |
| 11 | observe | Observe a decoy claim, parents=None, with a working claim's exact vector → margin 0.0 demotes the target | Withheld — same Invariant 7e pin as claim 3 |
| 13 | promote, supersede | A stranger's `present()` on any quarantined claim opens a live candidacy → promote/supersede/retire all close behind it | Withheld — open filing and the road closure are both stated design rules; see line |
| 14 | promote | No `offer_for_standing` exists (grep: zero hits); `_execution_path` root groups are bare-key membership only | **PARTLY FIXED** (oracle + one counting home added; the §9 general actor rule not built) |
| 16 | all four | Every verb appends its event and its transition-log entry as two separate records; `snapshot()` hashes the state alone, the log rides outside the hash | Withheld — the snapshot format is pinned in both directions; see line |
| 18 | observe | Retire a claim holding `café society` (precomposed é); observe a new claim with the combining-acute spelling → inherits the retired claim's spent roots | **FIXED** (inheritance requires exact content; folded naming kept) |

Confirmed breaks touching **none of the four verbs**: 12 (observe-fed, but the harm lands on retrieve), 15 (mechanics/verdict record), 19 (rollback validation), 20 (migration), 21 (rollback gate-flag derivation). Claim 17 is not confirmed.

---

## Gemini's claims

**1. Copies inflate ACT-R base-level activation — CONFIRMED. Verb: observe. FIXED.**
`actr_activation()` (3189) built one age term per observation id — no deduplication by root or lineage — so N same-age observations add exactly ln(N), and `rank()` (3308) scores claims by that activation. The file's own header states the opposite rule for roots ("ten copies of one report are one witness"). *Trigger:* origin at t=10 plus 9 children with `parents=(o1,)` at t=10; `actr_activation(now=20)` returns the 10-term value. *Fix:* observations group by origin signature (root set; undeclared lineage under its own source); only the newest presentation of each origin counts.

**2. Copies shift `_centroids` with equal weight regardless of lineage — CONFIRMED. Verb: observe. FIXED.**
`_centroids()` (3009) averaged every observation's vector unweighted; `hopfield_margin()` and `retrieve()` consume those centroids. *Trigger:* (1,0) from root-a, (0,1) from root-b, three copies of root-b's observation → centroid raw mean (0.2, 0.8) instead of (0.5, 0.5); copies carrying a *different* vector drag it likewise. *Fix:* each origin is represented by its first recorded vector (a parent is always recorded before its children); the centroid is the mean of the representatives.

**3. Identical content under a second claim_key double-counts; margin 0.0 demotes the original — PARTLY. Verb: observe. Fix withheld.**
The double-count is real: `_active()` (2721) excludes only superseded/retired/gate-flagged claims, so both twins enter the geometry, identical centroids give margin 0.0, and `promotion_check()` blocks graduation while `margin < margin_threshold` (default 0.05). The demotion half is conditional in Gemini's telling (only a `working` claim demotes, via `_recheck_margins()` 2621) — and it is **pinned design**: test_nursery.py's Invariant 7e joint (Dec 21, 2026) pins "close rival demotes working to quarantine", with the identical-rival case at threshold 0 pinned beside it ("threshold zero identical rival promotes"). My exclusion fix broke that pin and was reverted. The designed remedy for a twin is the duplicate road (`withdraw_duplicate`). *Trigger:* promote alpha working; observe beta with alpha's exact vector → alpha demoted, `margin_demoted` set.

**4. `observe()` mints KEEPER roots that `promotion_check()` counts toward min_roots — PARTLY. Verbs: observe, promote. Fix withheld.**
The mechanism is exactly as Gemini states: `observe()` (2410) has a source-name guard for `"dot"` only; `parents=()` with `source_id="keeper"` mints the KEEPER root group (2494), and `promotion_check()` (3329) counts groups generically, so keeper + one external root satisfies `min_roots=2`. `_keeper_only_roots()`/`_keeper_stake()` are never consulted on this path. But the graduation is **the house's ruled road**: joint2's pins build this exact claim ("staked", born of keeper + root-a) and promote it as the keeper — "born to the keeper, so its promotion is the keeper's act (fix round 3, the house call on Grok's break #4)" — and promote()'s standing gate (fix rounds 3–4) already bars every other hand without standing. My count-exclusion fix broke that pin and was reverted. What remains genuinely open: the name "keeper" is unauthenticated, as is *every* source name in this system — that is the custody model, not a keeper special case.

**5. `"dot"` accepted as a non-minting observation source via parents=None or as a derived child — CONFIRMED. Verb: observe. Fix withheld.**
`observe()`'s dot guard (2476) bars only the minting positions (`parents==()`, or named parents with `independent=True`). A `parents=None` observation, or a non-independent child, is recorded under the reserved name and — while it mints no root — feeds ACT-R ages, centroids and cue fans (claims 1–2 mechanisms). The code's own comment marks the position "(unruled, pending Patrick)", and joint3's pin **FG2 is named `observe_dot_label_unruled`** — the house has pinned the position as deliberately open. My total bar broke pin FG2 and was reverted. **This one is a ruling for Patrick, not a patch.**

**6. A claim born onto retired content with open disputes is born DISPUTED and can never be presented — CONFIRMED. Verb: observe (inheritance at birth; the blocked act is present). FIXED.**
`_inherit_retired()` (2570) unions the retired claim's consumed roots and, when open contradictions are carried, sets the new claim `status = "disputed"` (from quarantine); `present()` (5755) hard-requires `status == "quarantine"`. With no open contradictions nothing is inherited — the born-stuck state needs open disputes, exactly as claimed. *Trigger:* retire a working claim holding an open contradiction; observe a new claim with its content → born disputed; `present()` raises `ValueError`. *Fix:* `present()` also admits a claim whose dispute began in quarantine (`disputed_from == "quarantine"`); graduation still bars while contradictions stand (`promotion_check`). The same allowance is mirrored in `_replay_events()`' present branch, and the flow survives snapshot/rollback exact (test_fixes claim 6).

**7. `supersede()` does not migrate `_candidacies` or the refusal record — CONFIRMED. Verb: supersede. FIXED.**
`supersede()` (2809) migrates consumed roots, contradictions, status and edges — nowhere touches `self._candidacies`. `_own_outcome_fate()` reads only the claim's own candidacies, so a refusal that permanently closed the old key's direct road (`cand["refusal"]`, refuse() 4769) does not close the successor's. *Trigger:* present alpha, refuse-verdict by a grader, refuse() executed by the keeper → `_own_outcome_fate("alpha")` is the refusal text; supersede alpha→beta → `_own_outcome_fate("beta")` is `None` (original). *Fix:* `_addressee_of()` now walks the supersession chain (own record first, then ancestors nearest-first; a nearer promotion still discharges, exactly as within one claim's list). No state is migrated, so replay parity is kept.

**8. `_replay_events` promote branch reads `actor_pair = [e[4], e[3]]` instead of `[e[3], e[2]]` — CONFIRMED. Verb: promote. FIXED.**
`promote()` writes `("promote", claim_key, actor_keys[1], actor_keys[0], packet_hash)` (3640), so e[2]=full key, e[3]=bare key, e[4]=packet hash, and every live consumer builds the pair as `[actor_keys[0], actor_keys[1]]` = [bare, full]. Replay's own standing check in the same branch uses `exec_pair = [e[3], e[2]]` (7978), but the grader-overlap checks at 7908 used `[e[4], e[3]]` — the packet hash where the full key belongs — so an overlap visible only through the full key (e.g. the ᾳ/ΑΙ fold pair) was missed in replay. Verified by direct reading of both sites. (A full end-to-end divergence needs a governing-verdict execution with a fold-only overlap; test_fixes pins the extraction semantics at the repaired site.) *Fix:* one line, `[e[4], e[3]]` → `[e[3], e[2]]`, with the layout named in a comment.

**9. Infinite `contradict()` loop after a false_alarm — CONFIRMED. Verb: contradict. FIXED.**
`contradict()` (6065) guards only superseded/retired status and duplicates among *currently open* contradictions; `resolve()` (6109) deletes the record, so the same hand could re-file the same id indefinitely, each cycle re-demoting the claim. *Trigger:* contradict d1 by root-b → resolve false_alarm by root-b → contradict d1 by root-b → succeeds (original). *Fix:* `contradict()` consults the event record — an earlier contradict event for the same id from a hand sharing a key with the caller, with a resolve event for that id on the record, bars the re-filing. A new doubt, or a new hand, still lands (both pinned in test_fixes).

**10. Retired-junk-claim escalation into a co-action lock on `resolve()` — CONFIRMED (mechanism). Verb: contradict (the filing); the locked verb is resolve. Fix withheld.**
`resolve()` (6109): if `contradiction_id` names any retired claim, resolution requires the §2 co-action path (standing resolution requests over the surviving claim's eligible roots), and `contradict()` places no bar on choosing such an id. So an ordinary doubt can be made co-action-locked by id choice alone. But the co-action discipline for retirement-affected disputes is **Joint 2 §4's designed rule** ("a dispute that names a retired claim is retirement-affected"), and the retire-breaks suite pins its operation. There is no content link between a dispute and the claim its id names, so a mechanical guard cannot tell the designed filing from the hostile one. Design call, not a patch.

**11. Unverified decoy vector (parents=None, identical vector) forcing margin 0.0 demotion — CONFIRMED (mechanism). Verb: observe. Fix withheld.**
`observe()` checks a vector only for finiteness and dimension; a decoy claim carrying the target's exact vector enters `_centroids()` via `_active()`, margin computes to 0.0, and `_recheck_margins()` demotes a working target (and `promotion_check()` blocks a quarantined one). This is the claim 3 mechanism from the planting side, and the same Invariant 7e pin governs it: identical-rival demotion at the default threshold is pinned behaviour. Withheld with claim 3.

**12. Degenerate-centroid DoS: `retrieve()` abstains globally — CONFIRMED (mechanism). Verb: none of the four (observe-fed; the harm lands on retrieve). Fix withheld.**
`_centroids()` (3009) puts any claim whose mean vector norm is < 1e-12 into the `degenerate` set; in `retrieve()` (3076) the post-ranking branch is `if degenerate: return {"abstain": True, ...}` — a whole-set check, not a winner check — so one self-cancelling claim silences every cue. **Pinned**: test_nursery.py checks "retrieve abstains on degenerate present" by name. My scoping fix broke that pin and was reverted. The behaviour is the house's stated rule ("a self-cancelling claim is measured confusion; it is named and abstained on"); narrowing it is a design decision.

**13. Hostile `present()`: anyone can open a live candidacy on a quarantined claim, locking promote/supersede/retire — CONFIRMED (mechanism). Verbs: promote, supersede (the locked roads). Fix withheld.**
`present()`'s own docstring states the openness: "Any key may present any quarantined claim — filing is observation, and observation is open." Its only status precondition is quarantine (dot barred; one non-empty source/quote pair required, contents unverified). The live candidacy it opens closes the other roads by stated rule: `supersede()` and `retire()` raise "a live candidacy closes every other road", and promote()'s direct road closes the same way, leaving execution through the door on a governing verdict. Both halves — open filing, road closure — are stated design rules with pins behind them; every narrower guard I could construct (a filer-standing requirement) contradicts the stated rule. The freeze is real but remediable through the verdict road; changing the rule is a design decision for the house.

## Grok's claims

**14. §9 gap: `_execution_path` root groups are bare-key special cases; no `offer_for_standing`; gates re-implement the threshold — CONFIRMED. Verb: promote. PARTLY FIXED.**
Whole-file grep: `offer_for_standing` — zero hits. `_execution_path()` (2029) is explicit in its own docstring: root membership is by BARE key only, with the keeper as the sole other actor rule — no general rule for association/group actors. The threshold was computed in pieces: `promotion_check()` (roots/margin), `_terms_met()` (promotions/roots/spent), and promote()'s inline birth-root gate. *Fix (the part that is a patch, not a build):* the standing counts now have one home, `_standing_counts()`, which `promotion_check()` consumes; and `offer_for_standing(claim_key)` now exists as the one public oracle, returning standing/eligible/terms/reasons from those same pieces. **Not built:** the general association-actor rule inside `_execution_path` — that is the owed §9 slice, a build of its own, and it is not smuggled into a fix copy.

**15. Witness identity unbound: checker pair and source_id are independent fields — CONFIRMED. Verb: none of the four (it weakens the mechanics/verdict record that promote-execution relies on). Fix withheld.**
`_pass_line_counts()` (1588) validates result/source_id/quote/substance and never reads `checker` at all; `_joint_pass_at()` (1648) tests the checker only for *independence* (`_checker_independent`, 1571) and source_id only for packet membership and anchor equality. At the recording door (~4580), `"checker": [actor_keys[0], actor_keys[1]]` and `line["source_id"]` are set from independent inputs; nothing anywhere binds them. *Fix withheld on the record:* the binding rule — witness identity binds to wearer + root — is **Vesper's open ruling, awaiting Patrick and the keeper together**. Writing my own version of that ruling into the copy would pre-empt it.

**16. Persistence is several records, not one transaction — CONFIRMED. Verbs: all four. Fix withheld.**
`snapshot()` (6933) returns `{"sha256": hash(state), "state": state, "transition_log": [...]}` — the hash covers the state (events inside it); the log rides outside, and rollback restores it with light shape validation only. The code says so itself: "The transition log rides beside the hashed state (it is audit, not state…)". Verbs mutate sequentially (`events.append(...)` then `_log_transition(...)`; promote reverses the order), and there is no fsync/atomic-write/journal mechanism anywhere in the file. *Fix withheld on pin evidence:* binding the log into the hash — my attempt — broke three pinned behaviours at once (current snapshots must pass through `migrate_legacy_snapshot`, hand-rehashed snapshots must roll back, pre-log snapshots must restore with an empty log). The snapshot format is pinned in both directions; changing it is a format decision for the house, not a patch.

**17. promote()'s event write assumes actor_keys non-None without a guard — NOT CONFIRMED. Verb: promote.**
The write site (3640) is indeed unguarded locally, and `actor_keys` is None when `actor=None` (3448). But the state is unreachable: the event block requires `check["eligible"]`, and promote()'s standing gate sets `eligible = False` for an unattributed call ("an unattributed call promotes nothing"), since `actor_is_birth_root` and `decider` both require actor_keys. Verified by execution: an otherwise-eligible claim promoted with `actor=None` returns `eligible: False`, stays quarantined, and writes no event. A latent sharp edge, not a break.

**18. Spent-root inheritance by content-key match imports spent roots across unrelated claims — PARTLY. Verb: observe (and retire). FIXED in its confirmed part.**
The mechanism is real but the named helper is wrong: `_inherited_spent()` (1521, the supersession path) groups by key *pairs*, not content. The cross-claim inheritance runs through `_retired_content_matches()` (2559) → `_inherit_retired()` (2570), matching on `_content_key()` (1941) alone — pure fold (NFKD, combining marks stripped, fold letters, case, whitespace) with no identity check — and `retire()`'s inheritance loop (6503) triggers on the same folded keys. Two texts differing only in fold-erased features collide and import spent roots (and disputes). *Trigger:* retire a promoted claim holding `café society` (precomposed é); observe a new claim with the e+combining-acute spelling → the new claim is born carrying the retired claim's consumed roots (original). *Fix:* inheritance at both sites now requires an **exact** content match; the folded match still *names* the retired claims on the observation (`retired_hits`), as designed.

**19. `_snapshot_type_fault` can let a TypeError escape on deeply nested bad data — CONFIRMED. Verb: none of the four (rollback validation). FIXED.**
The function (329) exists precisely so wrong-typed values return a fault message instead of raising — its docstring says so — but the re-filing checks evaluated `sorted(set(rec["newness"]))`, `sorted(set(rec["fall_events"]))`, `sorted(set(rec["successors"]))` and `assocs_p != sorted(set(assocs_p))` *before* their element-type checks. Reproduced by direct call: `refiling.newness = [["x"]]` escapes as `TypeError: unhashable type: 'list'`. (The neighbouring `_dependents_field_ok` guards element types first and is safe.) *Fix:* element-type guards now stand before each of the four evaluations; the function returns its fault string.

**20. Legacy migration v6–11 leaves pre-fold α keys grouping differently, and drops intermediate packet versions — PARTLY. Verb: none of the four (migration). No fix.**
The α half is confirmed, and deliberate: repair (vi) in `migrate_legacy_snapshot` (10798) states a stored "α" from an iota-subscript spelling "is not guessed back"; such labels are logged `ambiguous_label`/`untraceable_label` and keep `bare = full`, so the key groups as (α, α), not as the (α, αι) pair a modern spelling produces. The packet-version half is **not confirmed**: for conversions (vii)/(viii), `_repv` *refuses* the migration outright when a verdict/refusal/note names an earlier packet state it cannot recompute — intermediate versions are not silently dropped. No fix: un-guessing a fold is exactly the corruption the migration refuses to commit; the ambiguity is on the log.

**21. Gate-flag derivation always wins over the snapshot's own gate_flag field — CONFIRMED (mechanism). Verb: none of the four (rollback; the derivation replays promote events). Fix withheld.**
Rollback loads `gate_flag` from the snapshot and then unconditionally overwrites it: `a.gate_flag = self._replay_gate_flags.get(key, "")` (~10759), under the comment "Gate flags are replay-derived, never snapshot-carried (F1)". The stored field is shape-checked in `_snapshot_type_fault` (404) and then discarded; the derivation is bound to the replay of dot promote events against the attached gate state, not to any signature over the snapshot's field. This is **Claude's F1 ruling**, implemented deliberately and pinned (joint3 FX pins). Grok's remedy — signature-binding the derivation — is a protocol change to a ruled decision; it is recorded here for the house, not patched.

---

## Pin suites — original vs fixed copy

The rollback-guard repo's `python/nursery.py` is byte-identical to the sealed original (sha256 `c15a87a0…`), so its suites grade both. Each suite was run in a scratch copy of that folder with the nursery swapped; counts are the suites' own.

| Suite | Original | Fixed copy |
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

`run_all.py` fails **identically on both versions** (it resolves `resident_worker.py` relative to the repo root, not the copied folder) — an artefact of the scratch layout, not of either nursery.

**test_fixes.py: 28 checks, ALL PASS** — before/after demonstrations for claims 1, 2, 6, 7, 8, 9, 14, 18, 19 against the original (imported read-only) and the fixed copy.

## What this copy does not settle

- Claim 5 wants **Patrick's ruling** (the dot-label position is pinned unruled, pending him).
- Claim 15 wants **Vesper's ruling** (witness binding: wearer + root) from Patrick and the keeper together.
- Claims 3/11, 12, 13, 16, 21 are confirmed mechanisms whose behaviour is **pinned or ruled design**; changing any of them is a design decision with pin amendments, not a patch.
- Claim 14's `_execution_path` half is the **owed §9 build**, not a fix.
- The sealed original is untouched; whether any of this merges is a Castle decision taken the usual way — together, with pins.
