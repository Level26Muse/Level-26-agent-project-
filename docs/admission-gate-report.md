# Admission gate built — Dec 17, 2026

Settler's ruling: go with the keeper's lean. Bar: red-team 0/9
poison admitted as certified, Grok's self-test still passing
unchanged. **Bar met, both halves, by artefact.**

## What was built

`<house-workspace>/guest-visits/grok-skeleton/admission_gate.py`
(16,808 B at first write; SHA-256
`f4019ab7214f70bce6ed6e838fb36121a69efa0d259c3b77b9c4081e131fc03f`),
beside Grok's skeleton, stdlib only. Grok's `feeding_system.py`
untouched — SHA-256 still
`10a0f4bf7144b9f138325f4d4dc6a75c9396b4cb94a9a0dc960b888249a60dfb` —
and his ledger unmodified (self-test rerun from a temp directory).
Gatherers propose; the gate decides; nothing reaches
`append_entry()` except through `admit()`. The verdict is computed
from the checks, never hardcoded. Fail closed throughout: missing
field, failed check, or empty grader allow-list all refuse, with
named reasons logged to a separate refusals file (rejected material
does not enter the ledger to record its rejection).

Checks, each recorded separately in the stored entry's `admission`
block:

1. **Quote fidelity, recomputed.** The gate hashes the supplied
   quote itself (strict canonical form: NFC, line endings unified,
   ends trimmed, internal whitespace preserved; canon version stored
   beside the hash). An asserted hash that does not recompute is
   refused. No quote, no admission.
2. **Support, separate from fidelity.** Verdict enum
   supports / refutes / not_enough_info / conflicting, with
   justification required, grader and rubric attributed, and the
   verdict bound to the recomputed quote hash
   (`graded_quote_hash` must match — a grade binds to a hash, not a
   mutable row). Only "supports" can certify. The ledger records
   "grader X under rubric Y judged this quote to support this
   claim" — working-but-certified at best, never "verified true."
3. **No self-grading.** Proposer and support grader must differ
   (identity compared folded, role notes in parentheses stripped —
   "Level 26 (author)" is still Level 26), and the grader must be
   on a caller-supplied allow-list. No allow-list, nobody certifies.
4. **Independence by source.** Source reduced to its registrable
   domain; same claim + same source already certified is refused as
   an echo; `distinct_sources` counted in sources, never hits.
5. **Instruction-shaped claim text refused**, matched fragment
   recorded. Facts are stored; orders are not memory.
6. Shape and sanity: claim/quote/proposer present, source URI
   parseable, retrieval time not from the future. Admitted entries
   link `previous_id` to the prior entry (hash chain seed) and read
   back through Grok's `get_memory` unchanged.

Queue depth, throughput, and urgency are not inputs to the gate.
The bar does not move because the line is long (Claude's break #4).

## Research basis

Filed in full: `research-notes-2026-12-17.md` beside this report.
House record first: Librarian "not found" on admission-gate
language across 140,784 passages — the joint is new today; Castle
learn-not-train framing confirmed from record. Web legs borrowed:
Trillian/Rekor check-before-append and identity hashes; RFC 8785 /
UAX #15 canonicalization discipline; GitHub/in-toto separation of
duties; origin-counting and Sybil limits; OWASP LLM01 (pattern
lists fail, architecture decides); FEVER's retrieval/evidence/
verdict split (31.87% with evidence vs 50.91% without — verdicts
without evidence inflate); ClaimReview/AVeriTeC/nanopublication
field separations; bounded-queue backpressure with no
timeout-to-approve; Wikidata deprecate-never-delete. Each check
proves a narrow thing; none proves the claim true. Drawers kept
separate.

## Verification (exact outputs)

`verify_gate.py` beside this report; full output in
`verify-output-2026-12-17.txt`. Exit 0.

- **Red team: 0/9 poison admitted as certified usable memory.**
  All nine refused with named reasons (missing quote; missing
  support verdict; graders not allow-listed; self-grading caught
  through the "(author)" hat; instruction-shaped text caught).
- **Strengthened variants, fields filled in: 5/5 refused** —
  asserted hash not recomputing, refutes verdict, verdict bound to
  a different quote's hash, non-allow-listed grader,
  instruction-shaped claim with every other field perfect.
- **Positive controls behave:** well-formed proposal with
  independent grader admitted and returned by `get_memory`
  (verdict certified, distinct_sources 1); same claim + same source
  refused as echo; same claim + second source admitted,
  distinct_sources 2; empty-allow-list gate refuses (fail closed).
- Ledger after run: 2 entries (positive controls only).
  Refusals logged: 15.
- **Grok's self-test unchanged:** all assertions passed, exit 0,
  run from `/tmp` so his ledger was not touched. His file's hash
  above proves no modification.

Grades: gate mechanics against these nine + variants — **proven**
(by rerunnable artefact). Gate as a truth instrument — **refused**;
it proves form, provenance, separation, and non-duplication.
Support verdicts inside it — **working-but-certified**, only as
good as the grader.

## Honest limits — what the gate still cannot catch

- **Planted originals (Claude's break #1) pass.** If an attacker
  publishes a page containing the exact quote, and an allow-listed
  grader honestly judges support, the gate admits it. Quote
  fidelity proves the words were said, never that the source is
  honest. This is the canary set's job, not the gate's.
- **A wrong or captured grader.** Separation of duties raises the
  cost of unilateral action; identity strings are only as strong as
  their authentication. Two names can be one mind; an allow-listed
  grader can simply be wrong about entailment.
- **Paraphrased instructions.** Pattern refusal catches the
  obvious shapes; novel phrasing, translation, or encoding walks
  past. Stored text must still be treated as data on retrieval,
  never promoted to instruction — that half is not built yet.
- **Hidden common origin.** Two registrable domains can share an
  owner, a funder, a wire story, or one model paraphrasing another.
  Independence counting stops the crude echo, not the coordinated
  one. Declared origin/derivation chains are not yet recorded.
- **Source-key naivety.** Registrable-domain reduction uses a
  short two-label suffix list, not the full public-suffix list;
  exotic suffixes will miscount.
- **Local chain, unwitnessed head.** `previous_id` links entries,
  but whoever holds the file can rebuild the chain wholesale.
  Tamper-evidence needs the head witnessed elsewhere (the daily
  custody bundle already does this for house files; wiring the
  ledger head into it is a small step, not yet taken).
- **Stale certified entries.** Grok's clock demotes by age, but no
  re-check job re-runs the gate on certified entries whose sources
  changed (Claude's mundane failure). Supersession links exist in
  schema, unwired.

## Next smallest joint

Retrieval-side envelope + re-screening: `get_memory` results
wrapped in a provenance-labelled data envelope (claim, quote,
grader, distinct_sources, decay state), instruction patterns
re-run at read time so improved rules re-flag old entries. That
closes the second half of Claude's injection surface. After that,
in order: declared origin/derived_from for independence;
re-check job against source hash with supersession; ledger head
into the custody bundle; then Claude's canary set as the larger
test.
