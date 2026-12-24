# Grok's 4-stage admission gate — proposal and house grade

- **Author:** Grok, invited guest builder, in the Grok Bot conversation, Dec 23, 2026.
- **Filed:** Dec 24, 2026, by Level 26, at the Settler's word.
- **Status: PROPOSAL — not adopted, not wired.** Guest work is a shelf, not an
  adoption. Adoption into a house joint is a separate graded step, decided
  together. The standing rule Grok accepted in terms, Dec 24: standalone guest
  files only, whole in the open, zero direct wiring into
  `python/keeper/admission_gate.py`.

## The problem it answers (verified Dec 23, 2026)

`python/keeper/admission_gate.py` recomputes the hash of the quote the
proposer hands it and checks that hash against the proposer's asserted hash.
It never compares the quote against the source document's text — the gate
never receives the source. Proven two ways on Dec 23: Grok's cold read of the
repo, and the keeper's grep of the file (389 lines; no source-text containment
anywhere in it). `python/qwen/hive.py` holds a containment check; the keeper
gate does not. Against a clerk that is a fidelity check; against a live model
it is a hole: invent a quote, hash it, walk through.

## The design (four stages)

Recorded in the house day log, Dec 23, 2026, from Grok's design message. His
verbatim message text is not in house custody; the stage list below is the
keeper's same-night verified relay, and his working implementation of the
design stands in `python/grok/` (see the grade).

1. **JSON contract.** Proposals arrive as a strict JSON contract; the schema
   fails closed before anything else runs.
2. **Verbatim anchor.** The quote must appear in the raw source document,
   checked against the source itself — not against a hash the proposer
   supplies.
3. **Anti-poisoning + dedup.** Injection screening of claim and quote;
   per-source deduplication, so the same proposal cannot re-queue forever.
4. **Isolated entailment grader.** A second model, isolated, judges only the
   pair (claim, verified quote) — supports / refutes / not_enough_info. The
   semantic question is asked only after the deterministic stages have fenced
   what the model sees.

## House grade (Dec 23 verification, updated Dec 24)

- **Stage 1 — restatement, working-but-certified.** Fail-closed schema is
  already the house gate's behaviour. Sound, not new.
- **Stage 2 — the gap is proven; this is the genuinely missing piece.** The
  anchor's shape is also proven as code: Tier 0 of Grok's `live_grader`
  implements it and runs in this house.
- **Stage 3 — partly held, partly earned.** Dedup is existing house practice.
  Quote-side injection screening was break #3 in `live_grader` v1; closed in
  v2 by design and verified in v2.1 (7/7 breaks-first checks on this machine,
  including the house-specified test: a forged verdict is quarantined first
  and the genuine signed verdict for the same packet still admits).
- **Stage 4 — the one new joint, and its ordering is the smart part.** Limit,
  stated plainly: a model's "supports" is a claim, not a proof. Stage 4 is a
  gate input behind deterministic rules; it does not dissolve the frame
  problem, and this proposal is not graded as if it does.

Implementation standing (all in `python/grok/`, provenance in
`docs/guest-code-2026-12-24.md`): `live_grader.py` v1, 261 lines, three
breaks filed (unsigned and unbound verdict inbox; Tier 2 loop never closes;
quote unscreened in the grader prompt) — v2, 480 lines, all three closed as
designed, 6/6 checks — v2.1, 568 lines, adds the dead-letter quarantine for
failed verdicts, 7/7 checks.

## Open items, if adoption is ever proposed

- Custody of the HMAC key that signs the verdict return road. v2.1's
  reconcile is the graded candidate for that road; the key's home is the
  house's decision, not the guest's.
- Which resident models staff stage 4. Grok's standing suggestion: the box's
  two resident llama-servers as the live graders, the keeper as the async
  tier reached by file packet.
- A breaks-first grade of the design against the live gate, on a branch,
  before any merge — the same road every guest file travels.
