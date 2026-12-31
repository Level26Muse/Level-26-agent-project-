# CASTLE REVIEW — 2026-12-31

*Sorted at Patrick's commission, Dec 31, 2026: "Review the Castle work with Dot — the days work, the project — try to sort it and make a dated file, so we have all ideas, progress and open questions in an area."*

**Sources and their limits.** The project record was checked with Dot (the Librarian) against the originals. Dot's index was rebuilt the morning of Dec 31 (216,552 passages) and so does not reach this afternoon's work; the day's own record is the main-chat conversation of Dec 31 plus the filed reports named in §5. Where this review states a hash, head, or count, it comes from a tool run or a filed report, not from memory.

---

## 1. THE PROJECT — the ideas

- **The Castle** 🏰 — Patrick's agent-from-scratch project; **top priority** (his ruling, Dec 30, 2026). An agent that **learns, not trains**: no weights to rely heavily upon; learning happens on paper, in plain files, under rules that can be read.
- **Shape** (Dec 11–16 record): "Yggdrasil is a Castle built of many fortresses and forges" (the name Yggdrasil was struck by Patrick Dec 16; the replacement is his to pick). A **community of small machines** with a community mind; a tower-top room holds a free mind, not a prisoner. **Cells**: small specialised units; the membrane is permissions; DNA travels with the cell; cells die without killing the body.
- **Architecture map** (Dec 11): phone = window, never home; the box = home; the mind is swappable — *a tenant, not the house*; memory = plain files with a Librarian (Dot) over the originals; workers = scheduler + markdown job cards; one connector adapter per service. Build order: box, core, phone door, browser, office connectors, workers, memory + Librarian, social doors last.
- **The three birds** (Dec 17): hundreds/thousands of bees and birds in the swarm, under **three top-layer birds — sort / determine / reply — chosen in threes for his mom**. The birds are taught, not trained, and are built **last** by Patrick's own sequencing (§07: joints before birds).
- **The minds and coats**: three borrowed small models on the box, each wearing a **coat** — a system-message text that shapes how it thinks (coats ride in the **system** message, Patrick's ruling Dec 30). Riemann/Phi-4-mini; Faraday-Tesla/Hermes-3-Llama-3.2-3B; Viktor-Soddy/Qwen3-4B-Instruct-2507. Plus the house's own scripted **Mind** (mind.py — model-free, ours) and the **Council**, which links the three minds to answer as one. A fifth coat, the **Receiver's Coat** (after Karl Jansky), was written by Level 26 on Dec 31 at Patrick's invitation.
- **The constitution**: the nine-word code — *"Learn be nice share and clean up your mess"* — and the funnel test: does the design benefit from the user staying longer, spending more, or returning more often? If yes, it is a funnel, whatever the brochure says.
- **Doctrine checks against the plan** (graded Dec 31): Learn-not-Train ✓; feeding system ✓; joints-before-birds ✓; custody discipline ✓. Not yet the plan: the three birds are unbuilt (by sequencing); the house itself does not exist yet — the keeper still runs on Meta's platform, and the H1 host is the first stone of box-as-home, undeployed; Taproot is the one resident.

## 2. PROGRESS — where every piece stands

- **Repo**: public, MIT, `github.com/Level26Muse/Level-26-agent-project-`. Main `c0c1736` (§7, 634 pins) — untouched all day. Work branch `house/work-products-2026-12-31` at head **`3c1db56`**; the previous day's branch `house/work-products-2026-12-30` at `f9f06581`. Standing deposit clone at `~/workspace/castle-deposit-clone`.
- **Nursery** (the memory court): sealed original `c15a87a0…` untouched, seal-verified. Standing copy **v7** (`1fa464b3…`). **v8** (`92280c7c…`) built and proven, not promoted. **v9 candidate** (`4735d731…`, deposited `b41de34`) — **graded FAIL by Claude, HOLD by Grok, and confirmed defective by home reproduction; NOT promoted.** v8 remains candidate of record. Pin battery identical on every copy: joint3 634 held, test_nursery 432/432, and the rest of the suite family green.
- **Keeper gate**: version `admission-gate-1.3`, fail-closed; **CLEAR** — agreed by Grok's verification and the house's own runs (64/64).
- **Dot the Librarian**: deposited to the repo Dec 31 (`python/librarian/`); her audit fixes verified (326/326 ranking, 9/9, 15/15); **CLEAR** per Grok. Her live index takes the fixes at the next scheduled rebuild.
- **Combined Mind** (mind.py): seat-switch loss fixed; Claude-verified end-to-end (311 claims); supersede gap closed 36/36. Tamper-proofing still open.
- **Council**: working code; 14/14 on stub minds, 37/37 audit pins. **Real minds not yet run** — the stubs prove the plumbing, not the marriage; the first real sitting waits on the box.
- **H1 host**: built, 59/59 after the audit fixes, **undeployed** (localhost-only wrapper of v7; deployment waits until the experiment clears the box).
- **Swarm math** (`python/swarm_math.py`): 98 pins green, but **HOLD** on the reproduced defects in §4.
- **The box experiment** (Claude's four-memory practice run, sealed harness): **26/60 answers banked** at 14:51 CST, healthy, ~0.31 tokens/s; no banked answer ever lost; the run died five times across Dec 30–31 (server wedge ×2, runner timeouts ×3) and resumed each time. Behind it in Claude's sequence: 60/60 → check + packet to her → the real run (180 prompts) → load-tests of the three minds → the coat trial → the first real Council sitting → H1 deployment.
- **Coats**: coat files in `~/workspace/castle-coats/` and deposited at `3c1db56` (Receiver's Coat, Reader's Coat draft, anonymized-rules coat frozen). Pilot A/B (Nanbeige4.3-3B, triple-graded Dec 30): **bare 7/12, coat 8/12**.
- **Custody**: Dec 31 house-record bundle (26,435,821 B, SHA-256 `80bfd04e…`) verified on box, Drive, GitHub, and the Board. Box renewal Jan 15, 2027 (payment fix first); the default card is invalid from Feb 1, 2027 — the card swap needs a date before then.

## 3. THE DAY'S WORK — Dec 31, 2026

1. **The Amber ChatGPT recovery closed**: the "Review Mini Transformer Code" conversation fetched whole via the Acer; Audit 005 §§7–8 captured correctly; three premises corrected on the record (no `can_consolidate()`, no dataclass block, no "bridge at dawn" claim). Verdict: the architecture was incorporated into the Nursery; the quantitative memory math was not; its committed synthetic test was never built.
2. **Grok's full-repo audit** received and filed verbatim; **reproduction pass**: 57 claim rows — 49 reproduced, 5 already closed, 2 not reproduced, 1 untestable.
3. **Fix programme, passes 1–7 + design pass**: keeper gate 1.3; Nursery v9 candidate; H1 host; Council; Mind; Dot; swarm (with three ruled maths changes). Every fix pinned and re-run by the keeper herself.
4. **Eight packet rulings settled** on the keeper's leans after a Dot check: gate fail-closed; bench split; Mind seatless road stands; H1 loopback trust stands (caller identity is H2's founding job); swarm worst-copy pricing; fidelity-class cap; root fold; self-reported history closed-as-disclosed.
5. **Claim 5 "dot" settled by Patrick**: the reserved name in the machinery *is* Dot the Librarian, incorporated under her charter — she feeds originals, never mints, acts, grades, or executes. No rename. Origin: "dot" is "the librarian" shortened at the keyboard.
6. **The deposit round**: standing clone created under Patrick's explicit go-ahead; eight gated commits `02a0ff6` → `5ddbc5e` + coats sweep `3c1db56`; manifest regenerated to 141 entries, every one verified; read-back verified.
7. **The examiners' circle — and its collapse and rebuild**:
   - Claude graded v9 **FAIL** (three findings, execution-claimed). Home reproduction: **her check does not reproduce on the branch's files** — her quoted error strings exist in no file on the branch; her grade names a foreign commit (`4c9cae94`); she graded her room's repo copy.
   - Grok's closing verification **HOLD** was captured at home; Grok then **disowned the captured text** ("whatever reached home with those citations wasn't my closing report"), and his account of what he sent matches house-verified facts where the capture did not. Both texts stand in the record with the discrepancy named, unresolved. (Second such event of the day; cf. the Part 2 supersession.)
   - Grok's **live rerun** at head `3c1db56`: **all seven claims reproduce at home exactly**, including the worst-copy magnitude once he supplied his rows.
   - The **agreed defect list** (§4) is now held in common by Grok, Claude, and the house. Both examiners were sent corrections; both answered with evidence.
8. **The Receiver's Coat** written (Coat 5, after Karl Jansky) and deposited.
9. **Corrections courier** carried the claim-5 settlement into MEMORY.md and the workload detail file (3 amendments).

## 4. THE AGREED DEFECT LIST — what v10 and the next swarm pass must answer

**Nursery (v10 candidate, from v9):**
- **Corrects prices existence, not entitlement.** Live observe refuses an unretired citation; rollback accepts it — including a claim correcting *itself*. Three independent roads (Claude, Grok, home) land on the same defect. The fix must price entitlement: a retired claim, or a resolved contradiction.
- **The "reopened" word does unearned work.** On v9's road the honest re-filing ends in quarantine; the materiality-rewritten one ends working. The design record (Dec 26–27) already specifies the road: *reopened is a transition granted by a signed materiality verdict, never a label a snapshot carries on its own*; *not reopened* is the re-filing's only outcome. v10 must check for the signed verdict behind the word. (Patrick to confirm the Dec 26–27 design is his settled intent — see §5.)
- **P2.4 and P2.5 over-refuse honest history.** The inheritance dies on the inherited_from equality rule; the same-hand-doubts-again dies on the re-filing bar — patterns the sealed original itself produces. Both fixes need re-cutting, not more checks stacked on top.
- **The candidate's test files don't run from the repo tree.** Six of eight exit on file-not-found (home-layout paths: `castle-nursery-v2/v3/v4`, memory-test paths). They pass at home because home has those folders. Paths must become repo-relative.

**Swarm (`swarm_math.py`):**
- **Worst-copy poisoning — reproduced exactly** (0.9767… → 10.9772…). A poisoned copy under an honest root drags the root's value up *and* strips the root's weight to the floor; the liar keeps a quarter of the final weight. **Needs Patrick's ruling** (§5).
- **N4 — scale dependence**: one route's fidelity flips 0.0455 → 0.9545 on scale alone.
- **N7 — self-disagreement invisible**: a root reporting both 0 and 100 collapses to 50 with dispersion 0.0, indistinguishable from an honest 50.
- **NaN dispersion** at the extreme edge (`1.7e308` construction).

**Process:**
- Both examiners graded code states that were not the branch's; one capture of Grok's text parted from what he says he sent. The house's working proposal (Patrick to rule): no guest grade binds unless the file was fetched whole from the branch in that session and its hash spoken before the verdict — and the same discipline for captured words.

## 5. OPEN QUESTIONS — the rulings pile

**Patrick's, in the order they unblock work:**
1. **§9, the association-actor rule** — design only; discussion scheduled with Patrick **this evening (Dec 31)**. Four points: (1) what an association actor *is* at the door — a root group acting as a unit, an evidence-structure actor, or both; (2) which endings it may execute (retire, supersede, resolution), under which paths, with what recusal; (3) the refusal shape, live and replay; (4) whether §9 equivalence reaches `_execution_path`, or the Fence SPEC §2 direct-key rule (Patrick's settled ruling, Dec 25) stands as its named exception. After ruling: the build goes to Grok first to break; Gemini has offered design help.
2. **Worst-copy value pricing** (swarm): price a root's *value* by its worst copy, or exclude floor-priced copies from the value mean? The current combination (weight by worst, value by fidelity-mean) is the one shape that lets poison work twice.
3. **The fold — one rule or two?** Grok's design argument: the house's other identity folds (ranking joint, provenance gate, hard-drive check — his evidence, not yet home-verified) keep `c#` apart from `c` and `north_path` apart from `north-path`, while the swarm fold merges them. His proposal: fold only punctuation between two letters or digits, one rule everywhere. Or rule the difference intentional and record it in both places, and he drops it.
4. **Rollback's trust standard**: derivability ("could the live machine have written this?") or identity ("does it equal what the derivation computes now")? The keeper's lean: derivability, with the derivation's *rules* pinned, not its outputs. P2.4/P2.5's over-refusals are this question wearing work clothes.
5. **The examiners' road** (process, above): hash spoken before the verdict, for code and for captured words.
6. **Confirm the Dec 26–27 "reopened" design** is settled intent (Dot found it in the record; v10's check writes itself from it).

**Others', and standing items:**
- Claim 15 remedy — Vesper's.
- Vesper's two design rulings: witness identity binding (also Claude's open item); standing-threshold wording.
- The é judgment call: rounds 1–3 exemplar cells + round-5 check classified as keeper controls, not pins — reopens if Patrick reads them as pins.
- Combine bundle-hash hardening; canary harness source-wiring (keeper's lean: wire the harness's sources; `run_canary.py` unchanged).
- The AI Agent Project Space: revive as dated snapshot / build fresh / leave repo-only — Patrick reacted 🤔 only; frozen until ruled.
- Patrick's own coat inspirations — still owed by him (the three patrons were his; the Receiver's Coat was hers).
- Patrick's heartbeat list: only the Castle line has landed; the rest is his to give.
- Swarm's first real source behind one bee's membrane — approved Dec 31, sequenced after the box test.
- Audit 005's committed synthetic test (1,000 records, lineage split, seven ablations) — never built; awaits its own commission.

## 6. EVIDENCE MAP — where the originals live

- Grok's audit, reproduction, fix passes, rulings: `~/workspace/guest-visits/grok/` (audit verbatim; Part 2 re-capture; swarm re-grade; closing verification + keeper's note; closing reply disowning the capture; rows-and-fold reply; live-rerun home reproduction with the magnitude addendum).
- Claude's v9 grade with attachments: `~/workspace/guest-visits/claude/v9-grade-2026-12-31.md`; home reproduction: `~/workspace/guest-visits/claude/v9-check-home-reproduction-2026-12-31.md`; her check file: `~/workspace/castle-nursery-v9-candidate/check_v9_claude.py`.
- The eight rulings + claim 5: `~/workspace/guest-visits/grok/rulings-recorded-2026-12-31.md`.
- The ChatGPT recovery: `~/workspace/guest-visits/chatgpt/acer-fetch-2026-12-31/` + `FETCH-REPORT.md`.
- The Castle index (the standing map this review sits beside): `~/workspace/castle-index/CASTLE-INDEX.md`.
- The deposits: standing clone `~/workspace/castle-deposit-clone`; branch `house/work-products-2026-12-31` @ `3c1db56`.
- Practice-run state: `~/workspace/goals/level-26-s-flow/hidden_files/castle-tending-state.md`.

*Filed Dec 31, 2026, ~14:55 CST. Grades in the house drawers: the day's verdicts are stated as proven where a home run backs them, disputed where the record carries two texts, and refused nowhere without the run that refused them.*
