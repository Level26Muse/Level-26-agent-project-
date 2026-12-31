# VERDICTS — Claude's follow-up claim on the round-5 inheritance key (the é hole)

**Date:** Dec 31, 2026. **Copy under test:** `castle-nursery-v6/nursery.py` (the round-5 working copy). **This folder:** the round-6 working copy — one fix (NFC normalisation of `_inherit_key`, her proposed formula) plus this round's header block.
**Tests:** `test_fixes_claude2.py` beside this file (25 checks, all pass: the key itself, her three cases, the hole demonstrated on v6, the sweep and later-observation faces); the round-5 set `test_fixes_claude.py` as amended (38 checks, all pass); rounds 1–4 test files re-run against this copy, three of them amended at the é cells only (28 / 35 / 49 / 44 checks, all pass, counts unchanged); the Castle pin suites run against this copy (below), identical everywhere.
**Claude's position, as received:** the round-5 middle way was built to her wording — `_inherit_key` = casefold + whitespace collapse, accents distinct, NO Unicode normalisation. Her follow-up reports a residual hole her own wording caused: precomposed é (U+00E9) and decomposed e + combining acute (U+0065 U+0301) are canonically equivalent and render identically, but the key treats them as different texts, so a retired claim re-typed with the other é spelling allegedly comes back clean. Her proposed remedy: NFC-normalise before folding, at all four trigger sites. Her caveat, which governed this round: *"If a house pin holds the current behaviour, that's a ruling for the house, not a patch."*

**Verdict: CONFIRMED — and PATCHED, because the pin check found no house pin holding the old behaviour.**

---

## The claim — a retired claim re-typed with the other é spelling comes back clean — **CONFIRMED.** Verb: observe (and retire).

**Reproduction.** A promoted claim holding `café society` (precomposed é) was retired — once with its roots simply spent, once also carrying an open dispute — and the decomposed spelling `café society` (e + U+0301) was observed as a new claim, live and in replay (snapshot/rollback hash parity checked on every face). The reverse direction (retire decomposed, observe precomposed) was run the same way, plus the exact-spelling control.

**Evidence (v6).** The hole is real, for both cargoes, in both directions, on both faces:

- `_inherit_key` keys the pair apart: `café society` ≠ `café society` (decomposed) — the keys differ exactly at the é.
- Every cross-spelling birth: **named** in `retired_hits` (the full fold treats them as the same content) but inherits **nothing** — `inherited_from` empty, 0 consumed roots, no contradictions, status `quarantine` — with and without the open dispute standing. Replay agrees exactly (hash parity holds; the replayed claim is equally clean).
- The exact-spelling control inherits in full (2 consumed roots, the dispute carried, born `disputed`).

**Judgment.** This is the round-5 case/whitespace dodge one level down, and the design text condemns it by the same rule: inheritance serves *"a new name is not a laundry (design sections 5 and 6)"*, and `_content_key`'s docstring names the joint's notion of sameness *"Normalised content identity (joint 2, design section 6)"*. The two spellings are not two texts that resemble each other; they are one character in two encodings — canonically equivalent, identically rendered, and already treated as the same content by the system's own fold, which names the match in `retired_hits`. Round-1 claim 18's confirmed harm was accent *collisions* — genuinely different texts (café vs cafe, café vs cafè) importing a stranger's cargo. The é pair is not an accent difference: the accent is present, identical, in both spellings. Holding the pair apart protected nothing claim 18 ever named; it only re-opened the laundry for anyone whose keyboard spells é the other way.

## The pin check (run before any patch, per her caveat)

The full pin battery and all prior test files were searched for anything that **holds** the old behaviour — an assertion that canonically equivalent spellings are distinct texts, or that the two é forms specifically must not inherit. Search terms: the café/cafe strings, U+0301, combining, precomposed/decomposed, canonical equivalence, NFC/NFD, and the inheritance assertions in every suite.

**No house pin holds it.** The pin battery (the Castle test tree: joint3, test_nursery, retire_breaks, provenance_gate, dot_ranking, retract_breaks, supersede_fence, transition_log, joint2_build, resident_round, swarm_math, service_breaks, no_hard_drive, and the four grade-ledger suites) contains no café-society pair and no combining-acute assertion at all. The only é hits in the battery are three, and none is about content inheritance:

- `test_grade_ledger_guard.py` — `("the cafe is open","The café is open.")` is one pair in the grade ledger's shape-parity support-assessment corpus; it exercises the ledger's semantic gate, not the Nursery's inheritance key.
- `test_provenance_gate.py` — the mirror pin *"the gate's fold IS the Nursery's fold on every name the Nursery accepts"*, over label **names** (`"café"`, `"é"` among them), pinning `_label_keys` against the gate's `_identity_keys`. Labels, not content; and the patch does not touch the fold, so the mirror stands as pinned.
- `test_no_hard_drive.py` — *"identity fold: Wéather == weather"*, a source-name identity check.

"Canonical" in `nursery.py` refers to the snapshot's canonical form and the labels' canonical keys — never to a ruling that two spellings of one content are distinct texts.

**What did assert it: the keeper's own round controls, and only those.**

- `test_fixes_claude.py` (round 5) asserted the combining spelling imports nothing — that check encoded Claude's original middle-way wording verbatim ("no decomposition"), and her follow-up correction supersedes her own wording. **Reversed in this copy:** the combining spelling moved to the inheriting set; `cafe society` and `cafè society` remain the pair that must stay separate. Count unchanged (38).
- The fold-collision exemplar cells of `test_fixes.py` (round 1, claim 18: "a fold collision imports nothing"), `test_fixes_round2.py` (round 2, claim 2: the no-citation X2 cell inherits 0) and `test_fixes_round3.py` (round 3, adjacent: the fold-collision holder inherits nothing at the sweep) used the combining spelling as their fold-collision exemplar and asserted the same non-inheritance against each round's fixed copy. These are the same keeper-control family — they encode the claim-18-era rule as it stood when each was written, a rule round 5 already refined once (raw exact → middle way) without breaking them only because the middle way happened to preserve the é cell. They are not house pins, and Claude's caveat turns on house pins. **Amended in this copy at the é cells only**, each amendment marked in its file: round 1's check now asserts the canonically identical spelling inherits in full while the accent-erased spelling imports nothing (one check, both facts); round 2's AFTER expectation for the no-citation X2 cell is 2 (the BEFORE copy, v2, still expects 0); round 3's AFTER holder inherits in full at the sweep (BEFORE, v3, unchanged). Counts unchanged (28 / 35 / 49). Round 4's file touches no é cell and is unamended (44).

Had any suite in the battery asserted the distinctness, this round would have stopped at the pin check and reported a ruling question for the house, per her caveat. None did.

## The fix (her remedy, as proposed)

`_inherit_key` now reads, exactly in her formula: `" ".join(unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).casefold()).split())` — NFC first, casefold, NFC again (casefolding can itself emit decomposed sequences), whitespace collapse. The helper is the single key all four trigger sites compare on, so the remedy lands at all four by construction; each site carries a `FIX (Claude é)` marker beside its round-5 marker: live `observe()`'s inheritance gate; live `retire()`'s sweep; the replay observe branch; the replay retire sweep. The helper's docstring states the distinction the key now draws: canonical equivalence is identity, not an accent difference — NFC never erases or changes an accent, it only settles how the same accent is spelled. Naming is untouched: `retired_hits` still comes from the full fold, as designed, and `_content_key` / `_label_keys` are unchanged (the provenance mirror pin above stands).

**Evidence (this copy).** The pair now inherits identically: both directions, with and without the open dispute, live and replay — born carrying both cargoes (`inherited_from=['old']`, 2 consumed roots, the dispute `dx` when it stands, status `disputed`), every history rolling back exact. Her third case — uppercase + decomposed é + extra spaces (`CAFÉ   SOCIETY`) — inherits both cargoes and rolls back exact. The sweep face (a decomposed-spelling holder already present when the precomposed retirement lands) and the later-observation road (born on other content, decomposed spelling arriving later) both inherit, live and replay. Accent erasure (`cafe society`) and accent change (`cafè society`) still import nothing and are still named. The full pin battery and all prior rounds' test files pass with counts identical to rounds 1–5 (below).

---

## Pin suites — v6 copy vs this copy

Suites run in scratch copies of the Castle test tree (whose nursery.py is byte-identical to the sealed original) with the nursery swapped; counts are the suites' own. Identical everywhere.

| Suite | v6 copy | This copy |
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

`test_fixes.py` (round 1, é cell amended): **28 checks, ALL PASS** against this copy. `test_fixes_round2.py` (é cell amended): **35 checks, ALL PASS**. `test_fixes_round3.py` (é cell amended): **49 checks, ALL PASS**. `test_fixes_round4.py` (unamended): **44 checks, ALL PASS**. `test_fixes_claude.py` (round 5, é check reversed): **38 checks, ALL PASS** — claim A controls and claim B's three-way demonstration, with the combining spelling now on the inheriting side. `test_fixes_claude2.py` (this round): **25 checks, ALL PASS** — the key itself (pair equal on the fix, apart on v6, café/cafe and café/cafè apart), case 1 (the pair inherits identically, both directions, dispute and no dispute, live and replay), the hole on v6 (both directions shed both cargoes, named only), the original on the fold (the pair inherits — claim 18's collision), case 2 (accent erasure and accent change import nothing, still named, rollback exact), case 3 (uppercase + decomposed + extra spaces inherits, rollback exact), and the sweep and later-observation faces. `run_all.py` not re-run: it fails identically on every copy in the scratch layout (it resolves paths from the repo root), as recorded in rounds 1–5.

## What this copy does not settle

- The punctuation residue carried from round 5: a punctuation-only re-typing of retired content is a different text to every key in the file and sheds the cargo. No rule proposed, none pinned; recorded, not patched. (NFC does not touch it: `café society.` still keys apart from `café society`.)
- Canonical equivalence beyond NFC's reach: compatibility-equivalent spellings that neither NFC nor casefold settles (e.g. fullwidth `Ａ` for "a" — verified: keys apart on v6 and this copy alike) remain different texts to `_inherit_key` — the fold names them, inheritance refuses them, exactly as before this round. Her remedy specified NFC, not NFKC; recorded as the known edge of the remedy as proposed. (The ﬀ ligature is not such a case: `casefold()` itself expands it to "ff", on v6 and this copy alike — checked by execution after an first draft of this file said otherwise; the draft was wrong, the check stands.)
- Carried forward unchanged from rounds 1–5: the replay promote branch's fate-check completeness note (round-2, withheld there); round-1 claim 5 awaiting Patrick's ruling; claim 15 awaiting Vesper's; claims 3/11, 12, 13, 16, 21 (round-1 numbering) pinned or ruled design; claim 14's `_execution_path` half is the owed §9 build.
- The sealed original is untouched (sha256 `c15a87a0…9412d9`, matches SEAL.sha256); whether any working copy merges is a Castle decision taken the usual way — together, with pins.
