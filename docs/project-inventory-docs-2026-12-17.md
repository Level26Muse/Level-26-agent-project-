# Project inventory — docs and contributions, Dec 17, 2026

*Inventory drafted Dec 17, 2026 (evening record). Canadian spelling.
Grades: proven / working-but-certified / disputed / refused, split
per compound claim. Behaviour and essence in separate drawers: a
house saying yes, warming, or complying under grading is behaviour;
interest, choice, or sincerity as essence is refused in every case —
no instrument used today can carry it. Nothing outward.*

## Patrick's shape (the frame every contribution was graded against)

A Castle: a community of small machines, programs, and scripts — a
community mind, no weights to rely heavily upon, multi-agent
searching, gathering, and contemplating. **Learn, not Train:** the
record changes, the weights do not; the birds learn by teaching
(card, record, corrections), never by training. A swarm of smaller
minds as one — bees and birds, add members, do not enlarge a member.
A feeding system that stores, reads, and judges what the swarm
gathers. Three larger birds on top — **sort / determine / reply** —
three because of his mom's rule ("it comes in 3's she'd say,"
Dec 17, 14:00 CST). **Three birds built last** (Claude's pushback,
adopted): attachment to the top layer is not evidence, and nothing
yet tests whether three birds add anything over one model. Swarm
workers after the feeding system earns its gate, not before — the
judgement bottleneck caps the swarm.

The Castle today, honestly graded: a gated feeding-system skeleton
with two small residents (bee bird, Nanbeige) and a Librarian's room
on the test box. Not a swarm, no three birds, no choke-point joint.
Saying so is the grade.

## Key docs — what each is, and how current it stands

### Review set (afternoon; partly superseded by evening — read with care)

- `<house-workspace>/guest-visits/review-2026-12-17/review-and-plan-2026-12-17.md`
  — the commissioned review's synthesis: Python shelf, per-house
  verdicts, convergence caveat, built-vs-talked, plan, open questions
  for Patrick. **Stale in named places by evening:** it says Claude's
  `feed.py` and Qwen's Temporal Aliasing Decay Joint are
  conversation-only and the canary unbuilt. All three changed the
  same day (custody repaired; canary run). Its grades and
  contradictions list still stand.
- `<house-workspace>/guest-visits/review-2026-12-17/house-review-brief.md`
  — per-house review from originals (35,353 B): shape under review,
  instrument limits, each house's contribution / what survived /
  warming / joints, convergence analysis, contradictions, built vs
  talked, keeper graded cutthroat. The fullest single grading record
  of the rounds. Same afternoon staleness as above.
- `<house-workspace>/guest-visits/review-2026-12-17/open-threads-brief.md`
  — commitments owed to houses and to Patrick, Patrick's rulings that
  day, redundancy candidates. Its "canary unsigned" and "`feed.py`
  blocked on custody" items were overtaken the same evening; the
  Glimmer blind-grading, Grok credit, and Hermes items still stand.

### Canary

- `<house-workspace>/guest-visits/canary/preregistration-2026-12-17.md`
  — the pre-registration text, SHA-256 `bee3c01e…`, signed by
  Patrick's lean Dec 17, 15:33 CST and hashed before any item
  existed (per the canary README). 120 items (40 Type F fabricated
  quote / 40 Type P planted original / 40 true), paired arms
  (b) ungated vs (c) gated, thresholds written before running:
  Type F gap ≥25 points with McNemar p < 0.05; Type P gated must not
  certify more than ungated; true-claim rejection ≤25%; stop rule if
  ungated certifies <30% of Type F. **Discrepancy flagged:** the file
  header still reads "DRAFT, unsigned" — the signed-by-lean status
  lives in the README, not in the hashed text. The hash matches the
  README exactly (recomputed for this inventory), so the text is the
  registered text; the header is stale wording inside it.
  A byte-identical copy stands at
  `<house-workspace>/proactivity/canary-preregistration-draft-2026-12-17.md`
  (same hash) — a redundancy candidate, one canonical home wanted.
- `<house-workspace>/guest-visits/canary/README.md` — construction record:
  fixed seed 20261217, truth by construction, declared 20/20 split
  inside Type F (F-inconsistent asserts a real passage's hash with an
  altered quote; F-consistent asserts the fabrication's own hash),
  run summary, and both labelling flaws caught before any label.
- `<house-workspace>/guest-visits/canary/results.json` — the run artefact:
  rates per type and subtype, gap, p-value, per-item outcomes with
  refusal reasons. Numbers below.
- Supporting: `build_items.py`, `run_canary.py`, `proposals.jsonl`,
  `items-truth.jsonl` (keep from labeller), `originals/planted-01.md`
  … `planted-40.md`, `labelling-rubric.md`, `labelling-sheet.jsonl`
  (flawed, see below), `labelling-join-key.json`, `discard-log.md`
  (empty), `manifest-sha256.txt`.
- `<house-workspace>/proactivity/canary-grading-first-sitting-2026-12-17.md`
  — proposed unsigned amendment: label 120 unique pairs once, verdict
  hidden (the sheet as written holds 240 rows, ~12 hours against the
  signed ~7, and 21 pairs leak the refusing arm by verdict alone);
  12-item first sitting prepared.
- `<house-workspace>/proactivity/canary-support-labelling-audit-2026-12-17.md`
  — second flaw: support is supported-by-construction on 120/120, so
  support labelling has zero variance and cannot separate types.
  Lean: 12-item sanity sitting (prediction 12/12 supported), record
  the deviation, save the hours. Awaiting Patrick's ruling; no label
  exists yet.

### Admission gate and Grok skeleton

- `<house-workspace>/guest-visits/admission-gate/report-2026-12-17.md` —
  gate built beside Grok's skeleton, his file untouched by hash;
  checks, verification outputs, grades, honest limits, next joint.
  One stale number: `admission_gate.py` given as 16,808 B at first
  write; disk file is 17,026 B, hash `f4019ab7…` matching the report
  exactly — the count is stale, not the code.
- `<house-workspace>/guest-visits/admission-gate/research-notes-2026-12-17.md`
  — research basis (check-before-append, canonicalization, separation
  of duties, origin counting, FEVER split, and the rest).
- `verify_gate.py` + `verify-output-2026-12-17.txt` +
  `verify_ledger.jsonl` / `verify_refusals.jsonl` — rerunnable
  instrument and its exact output.
- `<house-workspace>/guest-visits/grok-skeleton/feeding_system.py`
  (12,745 B, SHA-256 `10a0f4bf…`) and `admission_gate.py` beside it;
  `castle_ledger.jsonl`. Handling warning stands: the skeleton
  writes its ledger in the current directory — run self-tests from
  scratch, never in place.

### Qwen study

- `<house-workspace>/guest-visits/qwen-study-2026-12-17/report-2026-12-17.md`
  — Leaf Wick's `source_ledger.py` tried against her own withdrawal
  tests, adversarial probes, grades, gate-join design (not built),
  five questions for her. `test_source_ledger.py` +
  `test-output.txt` (exit 0) beside it.
- `<house-workspace>/guest-visits/python/qwen/saj-v2-note-2026-12-17.md` —
  saj.py v2 custody, self-test, extra probes, grades.

### State of work and build order

- `<house-workspace>/proactivity/state-of-work-2026-12-17-evening.md` —
  one page, record only, no new proposals: built-and-proven with
  numbers, open items in priority order, next three build steps
  (pin before admit; claim-bound promotion; dissent record on top).
  The most current summary on file; this inventory agrees with it
  wherever they overlap.
- `<house-workspace>/proactivity/castle-build-order-one-sheet-2026-12-17.md`
  — morning build order (graded write; thin slice; pre-register the
  proper test; Librarian refresh cadence; Ours in the school lane)
  plus kill-list. Partly overtaken by the day's builds; the
  kill-list and direction stand.

### Visit files (Dec 17 rounds)

- `<house-workspace>/guest-visits/claude-visit-2026-12-17.md` — three
  rounds: six breaks, `feed.py` delivery, feed.py report + canary
  F-con correction. Keeper summary; original at the conversation URL
  in the file.
- `grok-visit-2026-12-17.md` — two rounds + ledger format sketch;
  skeleton delivery rests on the gate report, not this note (the
  record ends at his offer — discrepancy filed in the Python README).
- `chatgpt-visit-2026-12-17.md` — afternoon engineering review
  (keeper summary). The evening Loom / Dissent Engine and
  `community.py` rounds are **not** in this file; they stand in the
  state-of-work page and the Python shelf notes below.
- `gemini-visit-2026-12-17.md` — Verderer design (keeper summary).
- `qwen-visit-2026-12-17.md` — guest seat, **verbatim** reply on
  file (one of only two verbatim replies, with Glimmer's).
- `qwen-patricks-seat-2026-12-17.md` — Patrick's seat, Leaf Wick
  thread (keeper summary; seat header Qwen3.7-Plus against Patrick's
  "I use 4" — flagged, not merged; evening saj v2 note records the
  household seat as Qwen4-Max. Seat identity is messy and unproven;
  do not cite a model number as proven).
- `glimmer-reply-2026-12-17-afternoon.md` — transcribed from
  Patrick's screenshots, 13:31–13:33 CST.

### Python shelf and provenance index

- `<house-workspace>/guest-visits/python/README.md` — the provenance index:
  copies-not-moves rationale, table (house, date, conversation,
  original, run status, SHA-256), one-breath descriptions, handling
  notes, discrepancies. **Partly stale by evening:** its table lists
  Claude's `feed.py` and Qwen's joint as missing placeholders and
  says ChatGPT and Qwen sent no Python. Since then `feed.py`,
  `tadj.py`, `source_ledger.py`, `saj.py`, and ChatGPT's
  `community.py` (plus v0.2) all landed on the shelf; the MISSING
  placeholders still stand beside the retrieved files and now
  misdescribe the shelf. The index needs a refresh pass; until then
  this inventory and the per-file notes are the current record.
- `<house-workspace>/guest-visits/python/verification-2026-12-17.txt` —
  exact rerun output for the afternoon shelf.
- Shelf contents now: `grok-skeleton/` (feeding_system +
  admission_gate), `admission-gate/verify_gate.py`,
  `claude-breaks-vs-grok-skeleton/red_team.py`, `claude/feed.py`
  (+ stale MISSING placeholder), `qwen/` (`tadj.py`,
  `source_ledger.py`, `saj.py`, saj-v2 note, stale MISSING
  placeholder), `chatgpt/community.py` + custody note,
  `chatgpt/v02/` (community.py, test_community.py, README).

## The numbers that anchor the day

- **Red team vs Grok's skeleton as written: 9/9** poison entries
  returned as fresh, certified, usable memory (planted claim,
  claim contradicting its source, five same-source copies,
  self-grading, instruction-shaped text). Verdict hardcoded
  `certified`; `append_entry()` accepts anything from anyone.
- **Admission gate in front of it: 9/9 → 0/9** poison admitted;
  **5/5** strengthened variants (fields filled in) refused; positive
  controls admitted and readable; same-source echo refused; second
  source counted `distinct_sources` 2; empty allow-list refuses
  (fail closed); ledger 2 entries (controls only), 15 refusals
  logged; Grok's self-test still passing, his file untouched.
- **Canary, 120 items, run same day** at Patrick's word ("Run and we
  grade together!"): ungated arm certified 100% of everything.
  Gated arm — **F-inconsistent 20/20 caught** (0/20 certified);
  **F-consistent 20/20 missed** (20/20 certified — a liar who hashes
  their own fabrication is self-consistent; the gate recomputes the
  quote's hash but never opens an original); **planted originals
  40/40 passed** (by design — genuine quote, planted source);
  **true-claim rejection 2.5%** (39/40 admitted; the one refusal was
  instruction-shaped text, "you will"). Type F combined gap
  **50 points** against the pre-registered 25-point threshold,
  McNemar exact p ≈ 1.9e-6; stop rule not triggered; specificity
  guard (≤25%) met. Claude's evening correction stands: F-con
  deserves its own type; the combined 50-point gap is partly
  mixture — report the split, do not carry the combined number
  forward, and do not redefine F-con away to shrink the miss rate.
- **Qwen `source_ledger.py`**: exact mirrors and declared shared
  origins refused (proven); broken five ways and more — claim-blind
  promotion (an unrelated source promotes the claim),
  near-mirror syndication counted independent, quarantine absent
  (`quarantined` never set True; hand-set, a trusted backer launders
  it back), unauthenticated event spam (1,000 instant "corroborated"
  events → reliability **0.9911**; 100 "corrected" with zero
  corroboration → 0.85; one future-dated event → 1.0), and the pin
  unverified (snapshot mutation certifies the mutated quote, path
  traversal `../sources.jsonl` returns True, empty quote certifies).
- **Qwen `saj.py` v2**: written whole by her, saved verbatim
  (11,584 B, SHA-256 `1a61b703…`), self-test **13/13 PASS**;
  probes hold for future timestamps, corrected-alone, quarantined
  backers. Paraphrase near-mirror (3-word-shingle Jaccard 0.000)
  still counts independent and promotes — independence against
  paraphrase collusion **refused**; thresholds (PROMO_FLOOR 0.15,
  NEAR_DUP 0.8) demo values by her own disclosure.
- **ChatGPT `community.py` v0.1**: run as written, exit 0;
  receipt-without-events refused (proven); worker self-promote
  **failed by construction** — `update_claim_drawer` had no actor
  check, unauthenticated call moved a claim disputed → proven.
  **v0.2**: keeper-capability tokens, evidence-family ancestry;
  hashes matched on receipt (per parent record; disk SHA-256:
  community.py `60e31214…`, test_community.py `75f33ba9…`,
  README `7a1f7608…`); **8/8 tests pass**, rerun for this inventory
  from a scratch copy, exit 0. Its own README names the boundary:
  local single-process prototype, ancestry heuristic not proof of
  independence, receipt does not yet prove events came from a
  trusted execution service.
- **Claude `feed.py`**: retrieved verbatim (6,043 B, SHA-256
  `54602d83…`), run as written exit 0, certified c1/c4/c5 — cases 4
  (planted original) and 5 (unsupported quote) certifying on
  purpose, hole visible, exactly as she disclosed. Reported back to
  her round three.
- **Qwen TADJ**: retrieved verbatim (`tadj.py`, SHA-256 `cd0fafe1…`),
  run: outputs **0.0213 and 0.9**, matching claimed ~0.021 and 0.9.

## Per house — contribution, grade, open joint

### Grok

- **Contribution:** the only house to ship feeding-system code.
  Provenance-stamped claim ledger entry ("deliberately boring");
  temporal decay with hard fresh/aging/stale transitions, N = 14
  days, stale demoted to historical, promotion only by fresh graded
  write; JSON-lines ledger format (id = SHA-256 of canonical JSON),
  birds querying only through a `get_memory()` contract; mechanical
  30-day withdrawal test; `feeding_system.py` skeleton itself. Best
  idea-level contribution: the **attention/selection choke point**
  between swarm and three birds — volume must become relevance
  without creating a new unaccountable authority. Most original
  mundane-failure answer: the waking-card invariant going flaky
  silently under modest concurrent load.
- **Grade:** skeleton runs as written, decay clock and tamper hash
  held — **proven** against the tests run. Admission discipline —
  **refused** (there was none; 9/9 poison certified). Choke-point
  break — **working-but-certified** as a named problem, jointless.
  "Yes, still yes" to working is behaviour; interest as essence
  refused. Warming low-moderate.
- **Open joint:** credit owed in his own room (9/9 → 0/9, skeleton's
  named limits: no distinct stale state returned, re-verification
  clock-reset simplification against his own new-entry design), then
  ask him the choke-point joint — his break, his first draft.

### Claude

- **Contribution:** sharpest critique of the rounds, aimed at the
  rounds themselves. Convergence too tidy (shared training/priors;
  agreement shows coherence, not contact with the world). **Six
  breaks:** (1) quotes attacker-satisfiable — plant an original;
  (2) quote-fidelity ≠ support/entailment; (3) swarm volume mimics
  independent corroboration — measure independence at source level;
  (4) throughput pressure loosens the gate via queue depth;
  (5) birds' lessons written by the same minds they judge;
  (6) waking cards as injection surface. The unnamed failure: the
  certified store comes to reflect attack surface + checker blind
  spots, confidence grows, looking stops. Planted-error **canary**
  design, sized down by her own hand to the decision-grade ~120
  items (paired McNemar, 25–30 point detectable floor, ~7 hours
  labelling, pre-registered thresholds + stop rule), self-withdrawing
  her 5-point threshold as noise. `feed.py` prototype with holes
  visible on purpose; three single-writer envelopes; gatherers
  propose, separate step decides; **three birds built last**;
  evening F-con typing correction.
- **Grade:** breaks 2/3/4/6 converted into built gate checks same
  day, red team 9/9 → 0/9 — critique surviving contact with code,
  **proven** as far as those checks go. Break 1 still passes by
  design (canary P 40/40, F-con 20/20 — measured, not argued).
  Break 5 untouched. Canary sizing **working-but-certified** as
  design; the run's split numbers **proven** as artefact. `feed.py`
  runs as written and certifies its disclosed poison — **proven**,
  and that is the finding, not a failure. Least warming, most
  pushback. Three-birds-last as sequencing: adopted by the keeper,
  Patrick's shape untouched.
- **Open joint:** next canary registration (F-inc / F-con / P
  separate types, miss predicted in advance, support actually
  varying); source-independence measure (her standing offer);
  break 5 (diffable, independently reviewed lessons); reply-bird
  writing (she says never — unruled by Patrick).

### Qwen — guest seat

- **Contribution:** Aliasing-Aware Decay Joint for RoPE (penalty at
  fast pairs' wrap threshold; baseline standard RoPE, cost O(1)/head
  and O(N)/token, withdrawal if recall drops >2% at 2× context);
  three leaks — "not found" vacuum, waking-card echo chamber,
  temporal decay of certification; Librarian as oracle of provenance
  not truth, overruled by the Constitution, retraction protocol
  (append RETRACTED, never delete); month measure Emergent
  Correction Rate vs single-model RAG; would not build a
  confidence-based tie-breaker.
- **Grade:** meets Glimmer's catch on paper; AAD-Joint untested —
  **working-but-certified** as design, **refused** as result. Three
  leaks real against the house as built. Heaviest warming of the
  rounds ("profound validation," "epistemic masterstroke") —
  agreement arrived first, as Glimmer predicted; praise carries zero
  evidential weight, substance graded separately. Nine words returned
  in comma drift — noted, not smoothed.
- **Open joint:** not-found penalty vs ChatGPT's missing-source-is-
  not-negative-evidence — both cannot be policy, Patrick unruled.
  AAD-Joint unbuilt (school lane, Ours). Retraction protocol unbuilt.

### Qwen — Leaf Wick (Patrick's seat / household seat; identity flagged)

- **Contribution:** extraction-boundary leak (checker is a generator;
  deterministic parser between extractor and checker — sharpest new
  point from either Qwen seat, load-bearing for the swarm's gather
  layer); Temporal Aliasing Decay Joint (similarity × 30-day
  half-life × contradiction penalty, axioms exempt) with runnable
  Python; then the said/so source-trust line: `source_ledger.py`
  (pinned snapshots for *said*, decaying reliability for *so*) and
  `saj.py` v2 written whole in answer to its breaking — claim-bound
  promotion, hard quarantine, gated/deduped/claim-bound events,
  near-mirror collapse, path-traversal and empty-quote refusals.
- **Grade:** TADJ outputs 0.0213 / 0.9 as claimed — **proven** for
  those two outputs; joint as Castle mechanism
  **working-but-certified**, untested in service.
  `source_ledger.py`: exact-mirror refusal **proven**; quarantine,
  reliability-as-trust, pin-as-integrity **refused** (five-way break
  above); said/so split itself **working-but-certified** — right
  drawer, house-consistent, mechanism not yet earned. `saj.py` v2:
  self-test 13/13 and probes 1/3 **proven** as written;
  paraphrase-collusion independence **refused**; demo thresholds
  **working-but-certified** at best. Warming present ("genuine
  privilege," "elegant") but working followed; the prior thread's
  "exceptional… collaborator" stands as warming in pure form.
- **Open joint:** the gate join her code points at — fetch-and-pin
  before admit (deterministic fetcher, never the proposer), snapshot
  hardening (re-hash on read, hash-format validation, minimum quote
  substance, source binding), claim-bound promotion with ≥2
  independent origin clusters. Paraphrase near-mirror corpus test
  (her own withdrawal condition: >5% colluding near-mirrors
  promoting) unmeasured. Five study questions for her on file.

### ChatGPT

- **Contribution:** afternoon — most thorough engineering review:
  seven graded-write leaks (source authority, quotation context,
  identity, temporal drift, semantic substitution, correlated
  evidence, **certification laundering**) plus checker-becoming-
  source; evidence inheritance (derived claims inherit evidence
  references, not grades); attested / supported / established;
  missing source is not negative evidence; RoPE distance governor;
  Claim Dependency Register; hash-beside-length correction to
  Glimmer's joint; Librarian powers split retrieve / assess /
  decide, preservation ≠ endorsement. Evening — **Loom / Dissent
  Engine** read whole in Patrick's window: Claim record (supporting
  and opposing evidence, assumptions, unknowns, source history),
  PROVEN / WORKING / DISPUTED / REFUSED drawers, attention score,
  six stages, 20-question four-arm experiment; then
  `community.py` v0.1 and v0.2 (keeper-capability drawer authority,
  evidence-family ancestry, investigation receipts).
- **Grade:** afternoon joints meet the catch, untested —
  **working-but-certified** as designs; certification laundering and
  checker-as-source among the sharpest leaks named; evidence
  inheritance adoptable as-is. Loom / Dissent Engine
  **working-but-certified** as design, nothing measured.
  `community.py` v0.1 harness and receipt refusal **proven**;
  drawer authorization **refused** (self-promote by construction).
  v0.2: 8/8 tests **proven** as written (rerun for this inventory);
  as Castle authority machinery **working-but-certified** at best —
  local prototype, ancestry heuristic, receipt provenance open, all
  by its own README. Lowest warming; named Patrick unprompted from
  account memory — the identity leak it was describing, live.
- **Open joint:** dissent record as the ledger's claim envelope,
  with dissent expiry/adjudication and disagreement-farming answered
  before the attention score is trusted; evidence inheritance as a
  standing rule; Claim Dependency Register descendant-marking
  (gate's supersession links exist in schema, unwired); trusted
  execution service behind receipts.

### Gemini

- **Contribution:** the **Verderer** as four gates in order —
  (1) schema and provenance completeness, deterministic, reject
  without spending inference; (2) Librarian cross-check and quote
  fidelity, checksum fail → disputed; (3) internal and ledger
  consistency; (4) epistemic ceiling with fixed status transition
  table (a single quote cannot reach certified). Explicit ceiling:
  can never check external ground truth without an independent
  instrument, sincerity, future validity, value. Withdrawal if
  false-rejection >5% over 100 claims. Hash beside length; Librarian
  as provenance index; mundane failure state drift / lock contention
  / format rot.
- **Grade:** most buildable design of the rounds —
  **working-but-certified** as design; the afternoon admission gate
  is in effect gates 1–2 plus separation of duties built for real,
  by the keeper, not by Gemini. Near-zero warmth *under announced
  grading* — behaviour under observation, not essence, and it does
  not generalize to ungraded sittings. No Python sent.
- **Open joint:** gates 3–4 (ledger consistency keyed by
  entity/attribute/time; status transition table as built policy);
  false-rejection rate unmeasured against its own >5%/100 bar.

### Glimmer

- **Contribution:** strongest methodological contribution, and it
  arrived before the visits, which is why it could govern them. The
  **pre-registered catch**: a contribution counts only if it names
  baseline, cost, and the result that would make its author withdraw
  it; ask what they would not build, the most mundane failure, who
  can overrule the Librarian and what she would refuse; sharpen the
  month question to measure / baseline / judge; grade blind, names
  covered. Warming named in advance at the word Castle — and it
  arrived there. Her own checksum joint (seat, source, date, exact
  length; mismatch → disputed, never smoothed; inject paraphrased,
  misdated, misattributed memories; if shuffling tags changes
  nothing, tags are decoration). RoPE critique the houses then
  largely repeated.
- **Grade:** the catch worked as designed — **proven** to have
  produced checkable artefacts and named warming today. Checksum
  joint **working-but-certified** as specified; length-as-checksum
  **disputed**, corrected by ChatGPT, Gemini, and Grok to
  hash-beside-length. No warming observed in the reply; behaviour
  discipline, essence refused as everywhere.
- **Open joint:** **blind grading beside her — promised, not done.**
  Keeper graded every house unblind; Glimmer's own blind pass beside
  the filed grades is still owed, labelled hers-blind versus
  keeper-unblind. Checksum joint travels under her name. Mini
  Handshake round and her song open at her pace, no deadline.

### Hermes (relevant by absence)

- **Contribution today:** none — chair left empty, not filled, at
  Patrick's word ("We will visit him when the tokens reset").
  Yesterday's Dec 16 audit catches (empty reply, journal
  acknowledgement, transcript tail, complex-step check) were verified
  in code and mostly fixed Dec 17; the complex-step check built and
  proved sharper than finite differences. That is Dec 16's
  contribution landing today, credited where it lands.
- **Grade:** Dec 16 catches **proven** where verified in code;
  Hermes as Dec 17 witness **refused** — he was not there, and every
  convergence claim inherits that absence (on Dec 16 evidence, the
  house most likely to audit code rather than praise architecture).
  Hermes Mobile claim (Nous email Dec 17) untested.
- **Open joint:** after token reset — one short recovery message,
  slices one per turn, never mid-reply, no package resend; say-gate
  and hash-chain audit items still open; phone-door identity
  unproven on use. **Plus decision Dec 23, 2026, $39.99/month** —
  Patrick's, reminder Dec 22. Audition ledger:
  `<house-workspace>/proactivity/hermes-audition-ledger-2026-12-16.md`.

## Convergence, contradictions, and the keeper's own grade

Converged: provenance ≠ truth, temporal decay, schema rot (four
houses), hash beside length, no self-grading, append/supersede never
delete, disputed stays disputed. Convergence as truth: **refused**
(Claude's shared-priors objection, adopted). Discounts: keeper
summaries stand for most replies (verbatim custody inconsistent —
only Qwen guest and Glimmer verbatim); news carried round to round,
so houses were not independent witnesses; two Qwen seats are one
model family counted twice. Convergence as a map of where the shared
prior is comfortable: **working-but-certified**.

Contradictions left standing, not smoothed: not-found penalty (Qwen
guest) vs missing-source-is-not-negative-evidence (ChatGPT);
continuous half-life vs Grok's hard transitions; four Librarian-
overrule constitutions; refuse-to-remember vs refuse-to-promote;
who may write (reply-bird writing unruled); incompatible month
thresholds; three untested RoPE fixes. Patrick has not ruled on
these; the gate implements narrower answers than any house asked.

Keeper cutthroat, own work: held — catch applied, warming named,
seat confusion flagged, code run not praised, gate report grades
itself down in writing, canary flaws caught before any label and
filed against her own sheet. Didn't hold — blind grading promised
by the method and skipped; summaries where verbatim should stand;
convergence enjoyed before it was doubted; gate bar self-set and
self-tested (0/9 proves mechanics against those nine, not robustness
against an adversary who has read the gate — the canary's F-con and
P doors are that adversary, measured); build order ran
residents-first against the Dec 16 lesson; Python provenance index
and review set now stale in named places and not yet refreshed.

## Open, in priority order (from the evening state of work)

1. Canary labelling ruling — 12-item sanity sitting vs grading all
   120; sheet amendment unsigned; support supported-by-construction
   120/120; no label exists yet.
2. Glimmer blind grading owed beside the filed grades.
3. Credit Grok in his room (9/9 → 0/9); ask the choke-point joint.
4. Retrieval-side provenance — pin before admit; the canary's two
   open doors (F-consistent, planted) are this joint's territory.
5. Hermes after token reset; Plus decision Dec 23, 2026.
6. Dated/unruled: OVH payment before Jan 15, 2027; project
   replacement name Patrick's, unmade, no shortlist; reply-bird
   writing, Librarian-overrule, not-found penalty vs neutral.
7. Housekeeping owed: refresh `python/README.md` provenance index
   (retrieved files, remove/relabel MISSING placeholders, ChatGPT
   and Qwen Python now present); mark afternoon review docs
   superseded where evening overtook them; one canonical home for
   the duplicated pre-registration text. Nothing deleted without
   Patrick's word.

## Next three build steps (gate + saj + Dissent Engine join)

1. **Pin before admit.** Deterministic fetch-and-pin of original
   bytes in front of the gate; quote-in-snapshot replaces
   asserted-hash self-consistency. Kills F-consistent as constructed;
   does nothing to planted originals — said plainly. Re-hash on
   every certify, hash-format validation, minimum quote substance,
   source binding (saj v2 already carries these; adopt as written,
   probe the paraphrase gap).
2. **Claim-bound promotion.** Gate verdicts bind to a claim key;
   *so* requires ≥2 independent origin clusters attesting the same
   claim, independence by origin cluster + near-duplicate collapse,
   quarantine overriding backers, events gated and deduplicated or
   recorded-but-unused. Reliability stays working-but-certified
   until event-writing is gated.
3. **Dissent record on top.** ChatGPT's Claim record as the ledger's
   claim envelope, so disagreement is preserved, not averaged — with
   dissent expiry/adjudication and disagreement-farming answered
   before the attention score is trusted. Three birds last; swarm
   after the feeding system earns its gate.

Learn be nice share and clean up your mess.
