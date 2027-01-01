# Nursery v10 — Specification

**Status:** spec only. No code is authorised by this document.
**Standing state while v10 is built:** v9 stays **unpromoted**; v7 stays the **standing copy**; v8 remains the candidate of record. Nothing in this spec changes that until the acceptance battery at the end of this document has passed in full and promotion is separately proposed.

**Sources.** Every requirement below names its source beside it:

- **[RULINGS]** — `~/workspace/guest-visits/grok/rulings-recorded-2026-12-31.md` — Patrick's rulings of Dec 31, 2026. Patrick's words are quoted verbatim where the file gives them.
- **[GRADE]** — `~/workspace/guest-visits/claude/v9-grade-2026-12-31.md` — Claude's grade of the v9 candidate, Dec 31, 2026: **FAIL — do not promote.** The conclusion stands. Her findings as published were run against her room's own repo copy (foreign commit `4c9cae94`); where the home reproduction diverges from them, this spec rests on the home-verified behaviour, not on her published strings.
- **[HOME]** — `~/workspace/guest-visits/claude/v9-check-home-reproduction-2026-12-31.md` — the home reproduction of her check against the deposited files (candidate sha256 `4735d731…`, sealed original `c15a87a0…` seal-verified, v8 `92280c7c…`).
- **[RERUN]** — `~/workspace/guest-visits/grok/live-rerun-home-reproduction-2026-12-31.md` — Grok's seven live-rerun claims, all seven reproduced at home (claim 3a exactly, per the Dec 31 ~13:51 CST addendum).

---

## 1. The trust standard everything else is judged by — derivability

**R1.1** Rollback's trust standard is **derivability**. Patrick, Dec 31, 2026, 20:26 CST: *"Derivability is your lean! Yes."* Rollback asks **"could the live machine have written this?"** — with the derivation's *rules* pinned, not its outputs. A state the live rules could have produced is admissible; a state no lawful path produces is not. **[RULINGS]**

**R1.2** The identity standard — a snapshot must equal what the derivation computes now — is **refused**. It is the standard under which the house's own P2.4/P2.5 fixes refused honest sealed histories. No v10 rollback check may be written as an equality check against a recomputed derivation where derivability is the ruled standard. **[RULINGS]**

**R1.3** Every rollback check in §§2–3 below — the "reopened" signed-verdict check and the corrects entitlement check named in the ruling, and the honest-history checks — is written against derivability per R1.1. **[RULINGS]**

*Test:* for each rollback check in the v10 build, a state reachable by a lawful sequence of live operations must be admissible, and a state no lawful sequence produces must not be. The honest-history constructions of §3 are the pinned positive cases; the forgery constructions of §§2–3 are the pinned negative cases.

---

## 2. "Reopened" — a signed materiality verdict is the first act

Design confirmed by Patrick, Dec 31, 2026, 20:30 CST: *"Confirm."* The Dec 26–27 design is his settled intent. **[RULINGS]**

**R2.1** A re-filing arrives in **materiality-pending**. Its first act is a **signed materiality verdict**. Nothing else about the candidacy is judged before that verdict exists. **[RULINGS]**

**R2.2** The verdict has exactly two shapes:
- **reopened** — the candidacy proceeds as an ordinary examination;
- **not reopened** — the re-filing's only outcome; the candidacy ends and the prior refusal stands untouched. **[RULINGS]**

**R2.3** **No signed verdict, no "reopened."** v10's check, in the ruling's own terms: no signed reopened-verdict in the record, no "reopened" in the snapshot — judged by derivability per §1. "Reopened" is a transition a verdict grants, never a label a snapshot carries. A snapshot whose materiality reads "reopened" with no signed verdict behind it must not be admitted as reopened. **[RULINGS]**

**R2.4** The not-reopened signer sits **under the conflict line**. **[RULINGS]**

**R2.5** Attempts are **metered**. **[RULINGS]**

**R2.6** There is **no re-presentation without further newness**: a candidacy ended by a not-reopened verdict may not be presented again unless something further and new arrives with it. **[RULINGS]**

*Defect this closes (home-verified):* Claude's finding 1 — that v9 accepts a candidacy whose materiality was rewritten from "pending" to "reopened" with no verdict behind it — does **not** reproduce at home in her published form: her refusal strings exist in no branch file, and at home the sealed original and v8 accept the forged snapshot at rollback too. What home observed, ungraded, is that the v9 promote road separates the honest re-filing from the forged one only by end status (honest → `quarantine`; forged → `working`), not by any signed-verdict check at rollback. **[HOME]** R2.3 is the ruled check that replaces that separation: the signed verdict in the record is the gate, on every road.

*Tests:*
- An honest re-filing whose materiality is still pending, with no verdict signed, does not proceed as reopened.
- A re-filing whose materiality reads "reopened" but for which no signed reopened-verdict exists in the record is not admitted as reopened — whether the word was rewritten in transit or written at filing.
- A re-filing carrying a signed reopened-verdict proceeds as an ordinary examination.
- A signed not-reopened verdict ends the candidacy; the prior refusal is byte-for-byte the refusal that stood before the re-filing; a second presentation of the same candidacy with nothing further and new is refused, and the attempt is counted on the meter.

---

## 3. Corrects — priced by entitlement, and honest histories roll back accepted

### 3A. Entitlement (existence is not entitlement)

**R3.1** A `corrects=` citation is priced by **entitlement**, not existence. The cited claim must be one the correction is entitled to cite — a claim that was **retired** (for an observation's correction) or **resolved** (for a contradiction's correction, per the honest case in R3.4). A citation naming a claim that merely exists does not file and does not roll back. **[GRADE finding 2; HOME probe 2; RERUN claim 2]**

**R3.2** **Self-citation is refused.** A snapshot in which an observation's `corrects` names that observation's own claim must be refused at rollback. Home-verified defect: v9's replay road **accepts** this construction (the snapshot is rehashed and rolled back) while the live road refuses it. **[RERUN claim 2 — REPRODUCED]**

**R3.3** **Unretired citation is refused.** A snapshot in which `corrects` names a claim that exists but was never retired must be refused at rollback. Home-verified defect: v9's replay road **accepts** this construction; the live road refuses both this and R3.2's construction with `corrects target '…' is not a retired claim`. The replay road and the live road must reach the same verdict on the same construction. **[RERUN claim 2 — REPRODUCED; GRADE finding 2, v9 cell reproduced at home per HOME probe 2]**

*Tests:* the two [RERUN] claim-2 constructions, run through both roads: live `observe(..., corrects=...)` and snapshot-rehash-then-`rollback`. Both roads refuse both constructions. Refusals are atomic (see §10, battery step 2).

### 3B. Honest sealed histories (the P2.4 / P2.5 re-cut)

**R3.4** A snapshot written by the sealed original's own lawful operations must roll back **accepted** on v10. Two pinned constructions, both home-verified as refused by v9 and accepted by the sealed original and v8:
- **(a) The inheritance.** A retired claim `r` is succeeded by an inheriting observation `a`, recorded by the sealed original's own `observe()` (the observation's parents set to the retired claim's parents; its `corrects=` names the retired claim). v9 refuses it — at home, via the pass-2 **P2.5** fix: `inherited_from does not match the replay derivation` (an equality check, refused as a standard by R1.2).
- **(b) The same hand doubts again.** `ada` contradicts claim `a` with `x`; the keeper resolves it; `ada` contradicts it again, recorded by the sealed original's own `contradict()` (parents set to the resolved contradiction's parents; `corrects=` names the resolved contradiction). v9 refuses it — at home, via the pass-2 **P2.4** fix: `contradict event re-files a contradiction this hand already filed and saw resolved in replay`. **[HOME probes 3a/3b — outcomes REPRODUCED, mechanisms as stated here]**

**R3.5** The P2.4 and P2.5 checks are **re-cut** so that both constructions in R3.4 roll back accepted, judged by derivability (§1): each is a state the live machine's own operations produce, so each is admissible. The re-cut must not reopen §§3A's forgeries: R3.2 and R3.3's constructions stay refused. **[RULINGS — derivability ruling, 20:26 CST; HOME]**

*Tests:* constructions (a) and (b), built by the sealed original's own operations exactly as in [HOME], roll back accepted on v10; the §3A forgery constructions, run in the same suite, roll back refused.

---

## 4. Claim 15 — witness binding

Ruled by Patrick, Dec 31, 2026, 20:32 CST: *"Bind the witness I concur."* The rule is Vesper Lumen's, recorded with her authorship intact. **[RULINGS]**

**R4.1** **Witness identity binds to wearer + root.** On a verdict line, the checker pair and the `source_id` must be **one identity**, bound **at the recording door**, or the line does not file. **[RULINGS]**

*Test:* a verdict line whose checker pair and `source_id` are not one identity — wearer and root bound at the recording door — is refused at the door and does not file; a line where they are one identity files.

---

## 5. One standing-threshold rule

Adopted by Patrick, Dec 31, 2026, 20:33 CST: *"Adopted."* Vesper Lumen's second amendment. **[RULINGS]**

**R5.1** The standing threshold is **one rule, stated once, that every gate reads**. This supersedes the threshold computed in pieces across `promotion_check()`, `_terms_met()`, and promote()'s inline birth-root gate: no gate may carry its own copy or its own computation of the threshold. (Claim 14's fix already gave the standing *counts* one home in `_standing_counts()`; this ruling gives the *threshold itself* one home.) **[RULINGS]**

*Test:* the threshold exists in exactly one place in the v10 source; every gate that applies it reads that one statement. A change to the one statement changes every gate's behaviour together, with no other edit.

---

## 6. Persistence as a single transaction

Adopted by Patrick, Dec 31, 2026, 20:34 CST: *"Adopt again!"* Vesper Lumen's third amendment; claim 16 closes on this ruling. **[RULINGS]**

**R6.1** From v10, **state and transition log land as one transaction**. This is adopted **as a format revision riding the v10 build, never as a patch** to an earlier version. The house's old history stays readable; the new history becomes unswappable. **[RULINGS]**

**R6.2** The three pinned old-snapshot behaviours are carried as **named migration duties**:
- **(a)** pre-log snapshots still **restore with an empty log**;
- **(b)** hand-rehashed snapshots still **roll back** (i.e. are refused at rollback — an edited-and-rehashed snapshot does not survive, because state and log no longer form the one transaction that was written);
- **(c)** current snapshots still pass through **`migrate_legacy_snapshot`**. **[RULINGS]**

*Tests:* one pinned test per duty: a pre-log snapshot restores with an empty log; a hand-rehashed snapshot is refused at rollback; a current-format snapshot passes `migrate_legacy_snapshot` and restores.

---

## 7. The é remedy — NFC before folding

Adopted by Patrick, Dec 31, 2026, 20:35 CST: *"Remedy."* Claude's remedy for her own round-5 wording's hole. No house pin held the old behaviour (whole battery searched, per VERDICTS-CLAUDE2.md). **[RULINGS]**

**R7.1** The inheritance key **NFC-normalises before folding, at all four inheritance trigger sites**. The two encodings of é — precomposed U+00E9, and decomposed e + U+0301 — are **one key**. A retired claim can no longer launder itself by being re-typed on a different keyboard. **[RULINGS]**

**R7.2** Genuine accent differences remain distinct, per claim 18: **café ≠ cafe**, and café vs cafè remain distinct. Normalisation unifies encodings of the same character; it does not strip accents. **[RULINGS]**

*Tests:* at each of the four trigger sites, the precomposed and decomposed spellings of the same accented name resolve to the one key; café and cafe resolve to different keys; café and cafè resolve to different keys.

---

## 8. The fold — one rule everywhere

Ruled by Patrick, Dec 31, 2026, 20:28 CST: *"Groks rule."* This amends the Dec 31 E5/N6 fold ruling at its edge and settles Grok's fold item as a design argument in his favour; the keeper's earlier "working as designed" read is superseded by the `c#` case. **[RULINGS]**

**R8.1** The fold is **one rule everywhere**: fold **only punctuation that sits between two letters or digits**. A symbol at the edge of a name is part of the name's identity. **[RULINGS]**

**R8.2** Consequences, pinned: `north-path` / `north_path` / `north path` fold to one root; **`c#` and `c` stay apart** — they are two roots, not one. The pre-ruling behaviour is home-verified: `quorum_by_root(["c#","c"], threshold=2)` returned 1 supporter with roots `['c']` and `copies_collapsed 1`. **[RULINGS; RERUN claim 3b — REPRODUCED, exactly]**

**R8.3** **Every fold site is re-cut to the single rule** (swarm_math and any other), with the `c#`/`c` case pinned. **[RULINGS]**

*Tests:* `quorum_by_root(["c#","c"], threshold=2)` reports 2 supporter roots, `['c#', 'c']`, no copies collapsed; the `north-path` spelling set still folds to one root; the rule as implemented is the same code at every fold site.

---

## 9. Worst-copy pricing — the poisoning construction

Standing rule (packet ruling E4): a root is priced by its **worst copy**. Home verification found the hole in it, exactly as Grok stated it. **[RERUN claim 3a — REPRODUCED, exactly, per addendum]**

**R9.1** Worst-copy pricing stands as the pricing rule. **[RULINGS — E4 as carried in RERUN's construction]**

**R9.2** The defect to close: worst-copy pricing discounts a poisoned root's **weight** but does not protect its **value**, and in the reproduced construction it actively disarms the honest root. The mechanism, with Grok's rows (`good = [(0.0, 0.0)] * 20`, measured fidelity 21/22; `bad = [(0.0, 100.0)] * 20`, measured fidelity 1/22):
1. **Value pull:** the root's copies collapse to a fidelity-weighted mean of values, so one bad-history copy at 42 pulls `honest-a`'s value to 42/22 ≈ 1.909.
2. **Weight stripping:** priced by its worst copy, `honest-a`'s fidelity falls from 21/22 to 1/22 — the honest root loses the weight that was holding the liar down.
3. **Aggregation:** final weights land at [0.25, 0.5, 0.25] — the liar's 42 carries a full quarter of the weight — and the estimate moves from the honest baseline **0.9767441860465116** to **10.977272727272727**, a shift of **+10.0005**. **[RERUN claim 3a addendum]**

**R9.3** v10's pricing must close the double damage in R9.2: a copy may not both pull its root's value toward itself and strip its root's weight by being its worst copy, in a way that leaves the poisoned value carrying undiminished aggregate weight. Grok's exact construction is pinned as a regression test. **[RERUN claim 3a]**

*Test:* the pinned construction — `[(0, good, "honest-a"), (0, good, "honest-b"), (42, bad, "liar")]`, then the same rows plus `(42, bad, "honest-a")` — is run on the v10 pricing code; the poisoned run must not reproduce the +10.0005 shift by the R9.2 mechanism. (The target value the fixed pricing *should* return is not fixed by any source — see Open, §11.)

---

## 10. §9 — the association actor

Ruled by Patrick, Dec 31, 2026, 20:19 CST: *"I'm with your leans here."* All four points settle on the keeper's leans as laid out in S9-BUILD.md. The build states and pins the existing behaviour as the rule — **no new power is created**. **[RULINGS]**

**R10.1 — Definition.** The association actor is a **root group acting as a unit through its own keys**. No execution power for evidence structures: associations hold and speak; they never execute an ending. **[RULINGS]**

**R10.2 — Door scope.** Nothing widens. Retire, supersede, and post-retirement resolution keep their paths (a)/(b)/(c) and recusal exactly as they stand. **[RULINGS]**

**R10.3 — Refusal shape.** A refused member files **in their own name**. No request record is created in an association's name, live or in replay. **[RULINGS]**

**R10.4 — Equivalence at the door.** Patrick's Dec 25 direct-key fence rule stands as §9's named exception to equivalence closure: a bridge spelling is the same key for standing and conflict checks, **never for ending a claim**. Authority cannot be laundered through a spelling. **[RULINGS]**

*Tests:* one pin per point — an association acting only through its own keys; an evidence structure attempting an ending is refused; each door path and recusal behaves as it stood before the build; a refused member's filing appears under the member's name and no association-named request record exists in state or replay; a bridge spelling counts for standing/conflict and is refused as an ending authority.

---

## 11. Candidate hygiene — test files runnable from the repo tree

**R11.1** Every test file shipped with the v10 candidate must **run from the repo tree**: exit 0 when run with `python3` both from the repo root and from inside the candidate directory, resolving its comparison files from the tree it ships in. **[RERUN claim 1 — REPRODUCED]**

*Defect this closes:* in the v9 candidate, six of eight test files exit 1 with `FileNotFoundError` from both working directories — `test_fixes.py`, `test_fixes_claude.py`, `test_fixes_claude2.py` (missing `castle-memory-test/castle-memory-test/castle/nursery.py`), `test_fixes_round2.py`, `test_fixes_round3.py`, `test_fixes_round4.py` (missing `castle-nursery-v2/`, `castle-nursery-v3/`, `castle-nursery-v4/` `nursery.py`). Only `test_fixes_fatecheck.py` and `test_fixes_grok_audit.py` exit 0. **[RERUN claim 1]**

*Test:* the full candidate test set, run from the repo tree in both working directories, exits 0 across the board — no `FileNotFoundError` for any path.

---

## 12. Standing shapes carried into v10 unchanged

**R12.1 — The refusal shape (the Qwen doctrine).** Patrick's shape, Dec 25, 2026, borrowed from Qwen's multiple-answer habit — *"I borrowed the idea from Qwen she's helping without helping"*: a refusal offers **"the two best or most proven"** rather than a bare no. It is already built into `refuse()`; v10 carries it unchanged. Patrick, Dec 31, 2026: *"Remember I already mentioned our machine is like Qwen in such a case, provides 2 good answers!"* The doctrine's fix-direction application to the swarm's N7 conflicting-copies item (carry both answers; a split must never read as dispersion 0.0 certainty) is recorded in [RULINGS] and rides the swarm's road, not this build. **[RULINGS]**

**R12.2 — Claim 5, "dot".** Settled by Patrick, Dec 31, 2026: the reserved name `"dot"` is Dot the Librarian, incorporated under her charter — she may feed the record as an observation source; she never mints, acts, grades, or executes. **No rename**; the code string stands and the pin battery holds it. v10 changes nothing here. **[RULINGS]**

---

## 13. Open — gaps the sources leave

Nothing below is a requirement. Each is a gap in the sources, listed rather than filled:

1. **The fixed worst-copy target value.** [RERUN] reproduces the poisoning construction and its exact floats, but no source states what estimate correct pricing *should* return for the poisoned construction. R9.3 pins the mechanism's closure, not a number.
2. **The metering in R2.5.** The ruling says attempts are metered; no source states the meter's unit, limit, or what a counted attempt consists of.
3. **"Further newness" in R2.6.** The ruling requires further newness for re-presentation; no source defines what counts as new.
4. **The four inheritance trigger sites in R7.1** are named in the ruling only as "all four trigger sites"; the sources do not enumerate them. The build must identify them; this spec cannot.
5. **Claude's published check as an instrument.** Her `check_v9.py` as transcribed crashes at home on probe 1a (its atomicity assertion fires because the sealed rollback is *accepted* at home), and her published refusal strings exist in no branch file. **[HOME]** The acceptance battery therefore runs home-replicated probes built from the constructions in [HOME] and [RERUN], not her script as published. Whether a corrected version of her script is re-issued is her road, not this spec's.
6. **The sealed lineage's own rollback acceptance.** At home, the sealed original and v8 also accept the §2/§3 forgery constructions at rollback. [HOME] records this as observed, ungraded. The sealed original is sealed; v10's checks govern v10. Whether anything is owed for the sealed lineage is not settled by any source.
7. **§9 sequencing.** The ruling records that the §9 build "goes to Grok first for breaking, as he asked." Whether §9 lands inside the v10 build or as its own build beside it is not stated in the sources; §10 of this spec carries its requirements either way.

---

## 14. The acceptance battery — in order

v10 may be **proposed** for promotion only when every step below has passed, in this order. A failure at any step stops the battery; the candidate goes back, and the battery restarts from step 1 on the rebuilt candidate.

1. **Identity before verdict (the examiners' road).** Adopted by Patrick, Dec 31, 2026, 20:29 CST: *"Adopt."* — no guest grade binds the house unless the file was fetched whole from the branch in that same session and its hash was spoken before the verdict. The candidate's files are hashed and the hashes spoken before any grading begins. **[RULINGS]**
2. **Refusal atomicity, throughout.** Every refusal exercised in steps 3–6 leaves the state unchanged: snapshot hash after a refused rollback equals the hash before it. (This is the assertion shape of Claude's check, applied to the home-replicated probes.) **[GRADE — check_v9.py description; HOME §1]**
3. **The standing pin battery, unmoved.** The existing pin suites pass with their counts unmoved (the joint pin table — 634 held on joint3 — and the grade-ledger suites), except where a ruling in this spec explicitly re-cuts a check (P2.4/P2.5 per §3B; the fold per §8), in which case the re-cut pin and its ruling are named beside the changed count.
4. **The requirement tests.** Every *Test* paragraph in §§1–11 passes: the §2 verdict constructions (pending, forged-reopened, signed-reopened, not-reopened with re-presentation), the §3A forgery constructions on both roads, the §3B honest histories accepted, §4's witness line, §5's single threshold, §6's three migration duties, §7's é cases at all four sites, §8's `c#`/`c` and north-path pins, §9's pinned construction, §10's four §9 pins, §11's full test set from the repo tree.
5. **The sealed original's own check suite, applied to the candidate.** The candidate passes the sealed original's checks run against it (the pattern of row 6 of Claude's grade table, run at home on the deposited files). **[GRADE]**
6. **Home reproduction of every guest claim relied on.** Any examiner finding the promotion proposal rests on has been reproduced at home against the candidate's hashed files — the discipline of [HOME] and [RERUN], under the examiners' road of step 1. A finding that does not reproduce is recorded as not reproduced, with its conclusion graded separately from its evidence, exactly as the v9 grade was handled.
7. **The standing rule holds until the proposal is accepted.** Through the whole battery and after it: **v9 stays unpromoted, and v7 stays the standing copy.** Passing this battery makes v10 eligible to be *proposed* for promotion — nothing more. Promotion itself is a separate act, on Patrick's word.

---

*Assembled Dec 31, 2026, from the four sources named at the head of this document. No requirement in this spec comes from anywhere else; gaps are listed in §13, not filled.*
