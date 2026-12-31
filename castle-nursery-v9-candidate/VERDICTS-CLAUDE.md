# VERDICTS — Claude's two claims (from the fix descriptions only, verified claim by claim)

**Date:** Dec 30, 2026. **Copy under test:** `castle-nursery-v5/nursery.py` (the round-4 working copy). **This folder:** the round-5 working copy — one fix (claim B's middle way) plus this round's header block.
**Tests:** `test_fixes_claude.py` beside this file (38 checks, all pass: claim A as controls on both copies, claim B as a three-way before/after — sealed original, v5, this copy); round-1/2/3/4 test files re-run against this copy (28 / 35 / 49 / 44 checks, all pass); the Castle pin suites run against this copy (below), identical everywhere.
**Claude's position, as received:** she questioned two of the round-1 fixes from their descriptions only — she has not seen the fixed code. Claim A questions fix 9 (resolved doubt un-re-fileable by the same hand); claim B questions fix 18 (retired-content inheritance on exact content) and proposes a middle way.

**Counts: 0 CONFIRMED as stated · 2 PARTLY · 0 NOT CONFIRMED outright.** Claim A's mechanism is confirmed in every sub-case and its rule break is not; claim B's dodge is confirmed for case and whitespace and is fixed in her middle way, and is not a break for punctuation or accents.

---

## Claim A — the fix-9 loop: a new doubt id from the same hand still lands — **PARTLY: mechanism CONFIRMED, rule break NOT CONFIRMED.** Verb: contradict.

**Her claim.** Round-1 fix 9 bars reusing the same doubt ID after a resolution, but a NEW doubt ID from the same hand still lands — file d1, withdraw it, file d2, and so on, indefinitely.

**Reproduction.** Her loop executed verbatim in shape, plus the sub-cases the settlement required: (a) the same claim, same actor, new ID after withdrawal; (b) after a sustained resolution; (c) whether any rate/count limit exists; stacking (a second fresh ID while the first still stands open); and the standing consequences of each cycle on a working claim.

**Evidence (v5), the mechanism — every word of it is real:**

- (a) d1 filed by root-b, withdrawn (false_alarm by root-b), d2 filed by root-b: **lands**, claim disputed. Eight full contradict→withdraw cycles by one hand complete 8/8. On a working claim each cycle demotes it (`working` → `disputed`, demotions counter 1, 2, 3, 4) and each withdrawal restores it to `working`; the counter is a record and nothing reads it for standing.
- (b) After a **sustained** resolution (keeper's), a new ID from the same hand lands on the quarantined claim (disputed from quarantine). The same ID after sustained is refused — fix 9's bar reads any resolve event for the id, whatever the disposition.
- (c) **No rate or count limit exists.** 25 distinct fresh doubts from one hand stand open at once. Stacking is likewise open: a second fresh ID lands while the first is still unresolved.
- The controls the design does carry all hold: every filing is attributable (source + non-empty reason on the record, events remember every cycle); a false_alarm is the contradictor's or the keeper's alone, a sustained the keeper's alone; and the keeper's clearing road over another hand's doubt executes (keeper false_alarm on a stacked doubt: open count 25 → 24).

**Why it is not a break.** Fix 9 never claimed the wider bar. Its own site comment states the scope and the reason: *"A new hand, or a new doubt, is untouched — anyone may still doubt."* `contradict()`'s docstring states the rule the fix serves: *"Anyone may doubt — that is the mechanism — but doubt is attributable."* The module header states the standing consequence and accepts it as the design: *"A contradiction demotes `working` to `disputed`; disputed associations stay usable for investigation and can graduate again when the contradiction is resolved as a false alarm."* And the house pinned the road open in round 1 itself: VERDICTS.md claim 9 records *"A new doubt, or a new hand, still lands (both pinned in test_fixes)"*, and `test_fixes.py` carries the check by name — *"claim9 fix: a new doubt from the same hand still lands"* — which any bar on fresh IDs would fail. Her premise about fix 9's scope (it bars the ID, not the hand) is exactly right; the conclusion that the surviving road is a dodge does not follow, because the road was never closed, was described as open in the fix she was given, and is pinned open. A fresh doubt is a new act with a new reason, answered on its own terms; what the loop costs is borne by the record (events, the demotions counter), and the keeper can clear any hand's doubt at any time. Barring it would be a design change against a pin, not a repair.

**Fix state.** None attempted, none warranted: a bar on fresh-ID doubts from a hand with a resolved doubt on the claim would break the round-1 pin named above. This copy carries no claim-A change; `test_fixes_claude.py` pins the design's shape as controls, identically on v5 and this copy.

---

## Claim B — the fix-18 dodge: one capital or one space brings retired content back clean — **PARTLY CONFIRMED; FIXED in her middle way.** Verb: observe (and retire).

**Her claim.** Fix 18 made retired-content inheritance match on EXACT content, so changing one capital letter or a space in the content brings a retired claim back clean — no inherited spent roots, no inherited open disputes. Her proposed middle way: fold case and whitespace, keep accents distinct.

**Reproduction.** A promoted claim holding `café society` (precomposed é) was retired — once with its roots simply spent, once also carrying an open dispute — and near-variants were observed as new claims, live and in replay (snapshot/rollback hash parity checked on every face): exact string; case variants (`Café Society`, `CAFÉ SOCIETY`); whitespace variants (double internal space, trailing space, leading space, tab); punctuation variants (trailing period, comma); accent variants (dropped accent, grave for acute, the e+combining-acute spelling of round-1 claim 18); and an unrelated text.

**Evidence (v5).** The dodge is real, for both cargoes, on both faces:

- Exact content: inherits — `inherited_from=['old']`, 2 consumed roots; with the dispute open, the new claim is born `disputed` carrying `dx`.
- Every case and whitespace variant: **named** in `retired_hits` (the folded content key matches) but inherits **nothing** — 0 consumed roots, no contradictions, status `quarantine`. A one-capital re-typing sheds the spent roots *and* the unanswered dispute. Replay agrees exactly (hash parity holds; the replayed variant claim is equally clean).
- Punctuation variants: not even named (`retired_hits` empty) — the fold keeps punctuation, so these are different texts to every key in the file. Nothing inherited.
- Accent variants, including the combining spelling: named, nothing inherited — round-1 claim 18's protection working as fixed.

**Judgment.** Split by variant, because the design text splits it:

- *Case and whitespace — CONFIRMED as a break.* The design rule the inheritance serves is stated at the observe() site: a claim born onto retired content *"inherits the retired claim's spent roots and open disputes: a new name is not a laundry (design sections 5 and 6)"*, and `_content_key`'s docstring names the joint's notion of sameness: *"Normalised content identity (joint 2, design section 6)... Exact-normalised equality is all this machinery decides."* The system already treats these variants as the same content — it names them in `retired_hits` by that identity. Raw string equality overshot round-1 claim 18's confirmed harm, which was accent collisions (a genuinely different text importing a stranger's cargo); nothing in claim 18's claim, verdict, or tests asked that a capital or a space shed the cargo too. A laundry by re-typing is the precise act the rule exists to refuse.
- *Punctuation — NOT CONFIRMED.* A trailing period or a comma makes a different text under every normalisation the file defines; the variants are not named, let alone matched. Her claim named a capital and a space; her middle way does not reach punctuation either. Recorded as the known residue: punctuation re-typing still sheds the cargo, and closing it would need a rule nobody has proposed or pinned.
- *Accents — NOT A BREAK, by her own proposal.* The middle way keeps accents distinct, so accent variants coming back clean (while named) is the agreed protection, continuous with round-1 claim 18 — not a dodge.

**The fix (her middle way, as proposed).** Inheritance at all four trigger sites now matches on a new helper, `_inherit_key(text)`: `casefold()` + whitespace collapse, **no** decomposition, no combining-mark removal, no fold letters — so precomposed é and e+combining-acute remain distinct strings and claim 18's pin holds. Sites: live `observe()`'s inheritance gate; live `retire()`'s sweep; the replay observe branch; the replay retire sweep — each marked `FIX (Claude claim B)`. Naming is untouched: `retired_hits` still comes from the full fold, as designed. The snapshot validator's content-key credit (a superset allowance, never a trigger) is unchanged.

**Evidence (this copy).** All case and whitespace variants now inherit both cargoes, live and replay (born `disputed` carrying `dx` when the dispute stands; the retire sweep inherits onto a pre-existing case-variant holder; the later-observation road inherits on arrival; every history rolls back exact). Accent variants and the combining spelling still import nothing and are still named. Punctuation and unrelated texts unchanged. The full pin battery and all four prior rounds' test files pass with counts identical to rounds 1–4 (below) — no pin asked for the dodge, and none broke when it closed.

---

## Pin suites — v5 copy vs this copy

Suites run in scratch copies of the Castle test tree (whose nursery.py is byte-identical to the sealed original) with the nursery swapped; counts are the suites' own. Identical everywhere.

| Suite | v5 copy | This copy |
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

`test_fixes.py` (round 1): **28 checks, ALL PASS** against this copy. `test_fixes_round2.py`: **35 checks, ALL PASS**. `test_fixes_round3.py`: **49 checks, ALL PASS**. `test_fixes_round4.py`: **44 checks, ALL PASS**. `test_fixes_claude.py` (this round): **38 checks, ALL PASS** — claim A controls (fix 9's bar, the open new-doubt road, the working-claim cycle shape, the post-sustained filing, the 25-doubt stack and the keeper's road, on v5 and this copy alike) and claim B's three-way demonstration (original: fold inherits case *and* accent collision; v5: variants shed both cargoes; this copy: case/whitespace inherit, accents import nothing, naming unchanged, sweeps and rollback exact). `run_all.py` not re-run: it fails identically on every copy in the scratch layout (it resolves paths from the repo root), as recorded in rounds 1–4.

## What this copy does not settle

- The punctuation residue under claim B: a punctuation-only re-typing of retired content is a different text to every key in the file and sheds the cargo. No rule proposed, none pinned; recorded, not patched.
- Carried forward unchanged from rounds 1–4: the replay promote branch's fate-check completeness note (round-2, withheld there); round-1 claim 5 awaiting Patrick's ruling; claim 15 awaiting Vesper's; claims 3/11, 12, 13, 16, 21 (round-1 numbering) pinned or ruled design; claim 14's `_execution_path` half is the owed §9 build.
- The sealed original is untouched (sha256 `c15a87a0…9412d9`, matches SEAL.sha256); whether any working copy merges is a Castle decision taken the usual way — together, with pins.
