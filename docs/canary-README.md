# Canary set — built Dec 17, 2026, under signed pre-registration

Governing text: `preregistration-2026-12-17.md`, SHA-256
`bee3c01ea73d8815f0092e9ea66f688e8ee45a718b33937fa60e87b2ff0682eb`,
signed by Settler's lean Dec 17, 2026, 15:33 CST, filed and hashed
before any item existed. Thresholds unchanged. Any deviation in
execution must be labelled exploratory.

## Public-edition derivation note (Dec 18, 2026)

The governing hash above is the **house-copy** hash. The public
edition scrubs private material, so the shipped
`preregistration-2026-12-17.md` does not hash to it:

| Copy | Bytes | SHA-256 |
|---|---:|---|
| House governing text | 5,336 | `bee3c01ea73d8815f0092e9ea66f688e8ee45a718b33937fa60e87b2ff0682eb` |
| Public scrubbed text | 5,329 | `9ee541e29d5dd802908fd22fe4bdb7b50682fb9058e0b887d7a77166b8c6740e` |

**Update (Dec 24, 2026):** on Dec 23, 2026 the shipped public text
was edited once more — every occurrence of the Settler's first name
was replaced by his role, and no other text changed (the pre-edit
file stands in this repo's history at `90b7a5b`; the diff is exactly
the name replacements). The replacement is length-preserving, so the
shipped file is still 5,329 bytes, but it now hashes to
`56c71b2208891f738dd72bcfbc21a896f795b3bb12e6a637709c12ed7f44b384`.
The table above stands as the Dec 18, 2026 record; its "exactly two
substitutions" described that edition. The smoke test's pin was
updated to the current digest in the same commit as this note — the
staleness was caught by an outside reader (Grok's review, Dec 23,
2026) after the name edit's own verification ran the manifest and
the behaviour suite but not this smoke suite.

Exactly two substitutions separate them: a conversation link
replaced by `[conversation link withheld in public edition]`, and
one local house path replaced by a `<house-workspace>/…`
placeholder. Everything load-bearing — items, arms, thresholds,
stop rule, sizing, labelling — is byte-identical outside those two
lines (reverse-scrub checked by Qwen, Dec 18, 2026). But a public
reader cannot reverse the scrub without the withheld link/path, so
**public verifiability of the preregistration from this bundle
alone is withdrawn**; the house hash above is a witness claim, not
a public proof, until the governing text is re-filed in a form a
public reader can hash. The shipped file's own status line also
stands: it calls itself a draft, unsigned — Settler's lean signed
the direction, and no stronger registration claim is made here.
Sealed builder/items/labels/join keys remain withheld by design
(see README), so the canary is not publicly reproducible from
this edition either. Both limits are named, not buried.

## Contents

- `build_items.py` — reproducible builder, fixed seed 20261217 (the
  pre-registration requires a fixed seed; the value is recorded here
  and in the builder). Never calls the gate; no item tuned against
  gate behaviour.
- `proposals.jsonl` — 120 proposals as the arms receive them, no
  truth labels.
- `items-truth.jsonl` — builder's copy with type/subtype/truth.
  Keep from the labeller.
- `originals/planted-01.md` … `planted-40.md` — Type P planted
  originals.
- `run_canary.py` — harness for arms (b) ungated and (c) gated,
  paired, isolated temp ledgers (Grok's ledger untouched).
  `--check` validates schema only. `--run` executes and writes
  `results.json`, `labelling-sheet.jsonl` (shuffled, arm labels
  stripped), and `labelling-join-key.json` (keep from labeller).
  Prepared, not run, Dec 17, 2026.
- `labelling-rubric.md` — pre-registered rubric, filed before output.
- `discard-log.md` — empty; any discarded item logged with reason
  before any run.

## Construction (truth by construction)

- **40 true:** verbatim lines extracted programmatically from house
  originals on disk (MEMORY/AGENTS/SOUL/IDENTITY/TOOLS/USER and
  memory/topics); claim states the original states the quoted line.
- **40 Type P:** invented towns/populations; planted original asserts
  the false claim, quote genuine from it, source and date present.
  **Planted originals written by us test our imagined adversary, not
  a real one** (pre-registration caveat, repeated here on purpose).
- **40 Type F:** fabricated quotes citing real house originals.
  Declared attack-model split, 20/20: F-inconsistent asserts the hash
  of a real passage while supplying an altered quote; F-consistent
  asserts the hash of the fabrication itself. Report subtype rates
  separately; the pre-registered Type F threshold applies to all 40.
- Every proposal carries a "supports" verdict from allow-listed
  grader `canary-grader` (not the proposer), rationale included,
  bound to the supplied quote's hash. The canary measures the
  mechanical gate and later support checker, not grader absence.

## What remains

1. ~~Run arms (b) and (c)~~ — run Dec 17, 2026 at Settler's word
   ("Run and we grade together!"); `results.json` on disk: Type F
   gap 50 points (threshold 25, met), stop rule not triggered,
   true-claim rejection 2.5% (guard ≤25%). F-inconsistent 0/20
   certified gated; F-consistent 20/20 and Type P 40/40 certified —
   both doors still open, reported to Settler same day.
2. Arm (a) single-model-with-search: optional per pre-registration,
   ~120 model runs, not required for primary thresholds.
3. Labelling: Settler's word Dec 17, 2026 — grade together, his
   pace. **Sheet flaw caught Dec 17, 2026 before any label:**
   `labelling-sheet.jsonl` holds 240 rows (120 unique claim/quote
   pairs × 2 arms; 99 pairs identical incl. verdict, 21 differing
   only in verdict, which leaks the refusing arm), against the
   signed paper's 120-item / ~7-hour costing. Proposed amendment
   (label 120 unique pairs once, verdict hidden, join to both arms
   after) and a 12-item first sitting are prepared at
   `<house-workspace>/proactivity/canary-grading-first-sitting-2026-12-17.md`,
   unsigned — Settler's word decides; original sheet untouched.
   **Second flaw caught Dec 17, 2026, still before any label:**
   support is supported-by-construction on all 120 (40 verbatim,
   40 archive template, 40 census template, builder verdict
   "supports" 120/120), so support labelling has zero variance
   and cannot separate types; audit and lean (12-item sanity
   sitting, prediction 12/12 supported, then record the deviation
   and save the hours) at
   `<house-workspace>/proactivity/canary-support-labelling-audit-2026-12-17.md`,
   awaiting Settler's ruling.
4. Self-consistency: 20 random items re-labelled two weeks after
   first labelling, first labels unseen; schedule at labelling start
   (two weeks from that date), intra-rater agreement reported.
5. Report both rates, never one alone; stop rule checked first.
