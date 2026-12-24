# Qwen study — Leaf Wick's source-trust code, tried hard

Dec 17, 2026, evening. Commissioned by Settler, 18:30 CST: study,
try the code properly, remain on task. Subject:
`<house-workspace>/guest-visits/python/qwen/source_ledger.py`
(SHA-256 `1bccdbdd…`, Response 1 of the A/B pair; Response 2
`saj.py` extraction was partial and is **not** reconstructed here).
Harness: `test_source_ledger.py` beside this report; exact output
in `test-output.txt`, exit 0. Grades: proven /
working-but-certified / disputed / refused. Canadian spelling.

## 1. Study — where today's joints sit

Read: the Dec 17 review and plan, the Claude visit file, the canary
README and pre-registration. The Librarian, asked where source
trust sits against the house record, returned the house's own line
first: a quote proves what was said, not what is so — certified,
never proven (conversation shelf, Dec 17) — and the gate report's
named limit: planted originals pass, because quote fidelity proves
the words were said, never that the source is honest.

So Leaf Wick's split is not new doctrine imported; it is the
house's said/so drawer given arithmetic. What is new is the
mechanism: pinned snapshot bytes for *said*, a decaying
reliability balance for *so*. Against the canary numbers, the
joint aims exactly at the two open doors: F-consistent 20/20
missed (gate recomputes the quote's hash but never opens an
original) and Type P 40/40 passed (planted original, genuine
quote). The review's plan step 4 — retrieval-side provenance
envelope, declared origin chains — is the same territory. This
code is a candidate first brick for that step, if it survives its
own withdrawal tests. It partly does.

## 2. Her three withdrawal tests, run as written

Her conditions: withdraw if the joint (a) promotes a claim to *so*
whose corroborators are mirrors or share an origin root, (b)
quarantines a source whose quotes all re-verify against pinned
snapshots, or (c) ranks a never-correcting anonymous source above
a labelled corrigible one.

### (a) Mirrors / shared origin — PASS on the letter, FAIL on the class

Exact output: byte-mirror `independent(a,b): False`,
shared-origin `independent(a,c): False`, self `False`;
`may_contribute_to_so` refused in all three cases. The letter of
the test holds — **proven** for exact mirrors and declared shared
roots.

But the class walks around it. A near-mirror with one word changed
("metres" → "meters") and a different claimed origin:
`independent(a,d): True`, `may_contribute(a,[d]): True`. Syndication
with light editing — the normal form of corroboration theatre —
is independent by this code. Worse, `may_contribute_to_so` takes
no claim argument at all: an unrelated sports source as
"corroborator" returned `True`. The function checks that *some*
independent source exists, never that it corroborates *this*
claim. Promotion to *so* is therefore claim-blind — the joint's
central promise is not in the code, only in the prose around it.

### (b) Quarantine — VACUOUS PASS; the mechanism does not exist

`quarantined` is initialized `False` in `admit()` and **never set
True anywhere in the file**. Nothing quarantines anything, so
nothing quarantines a re-verifying source — the test passes the
way an absent gate passes. Her prose promised "immediate
quarantine (integrity breach)"; the code has no such path.
**Refused** as a mechanism; the flag is decoration.

And where the flag is honoured, it is honoured wrong. With
`quarantined` set by hand in the ledger: `reliability: 0.0`, but
`certifies_said: True`, `admit()` still accepts new snapshots,
and `may_contribute(quarantined, [trusted backer]): True` — the
probationary-backer path launders a quarantined source straight
back into *so*. A quarantine that a backer overrides is not a
quarantine.

### (c) Anonymous vs corrigible — PASS at small numbers, FAIL at honest ones

Fresh anonymous: 0.1 (the skeptical prior). Labelled corrigible
(2 corroborated, 3 corrected, 1 contradicted): 0.3103 — ranks
above, as promised. But a corrigible source with a heavier
contradiction history (2 corrected, 10 contradicted): 0.0952 —
**below** the never-scrutinized anonymous 0.1. Whether that
ranking is wrong is arguable; what is not arguable is that the
code cannot express her distinction at all: the record has no
labelled/anonymous field (`events, origin_root, quarantined,
snapshots, source_id` — that is all). "Labelled" and "anonymous"
are prose categories the arithmetic never sees. The prior does
all the work she attributed to scrutiny.

## 3. Adversarial probes

- **Reliability gaming — wide open.** `record_event` has no
  caller identity, no deduplication, no rate limit, no binding to
  a claim. 1,000 instant "corroborated" events: reliability
  0.9911. 100 instant "corrected" events with zero corroboration:
  0.85 — corrigibility theatre pays better than honesty. One
  event hand-dated ten years in the future: reliability 1.0
  (decay weight explodes past 1). Whoever can write events owns
  the balance. **Refused** as a trust measure until event-writing
  is itself gated — the checker-as-source leak, one floor down.
- **Snapshot mutation — pin not verified.** Mutating
  `snapshots/<hash>` on disk: original quote then fails, mutated
  quote certifies. `certifies_said` reads the file and never
  re-hashes it against its name. The pin is a filename, not a
  check.
- **Path traversal — proven.** `certifies_said("src.example",
  "../sources.jsonl")` returned `True`: the snapshot hash is used
  as a path unsanitized, so any readable file becomes a
  "snapshot" a quote can certify against.
- **Empty quote certifies.** `certifies_said("", h)` and
  whitespace-only both `True` (empty string is a substring of
  everything); single character `e` also `True`. No minimum
  quote substance.
- **norm() tricks.** Case and whitespace fold as intended.
  Substring inside negation certifies ("the moon is made of
  cheese" inside "It is FALSE that…") — known said/support gap,
  but worth naming: substring is not even *said*-in-context.
  Decomposed accent vs composed: `False` (no NFC — the gate's
  canon-1 already solves this; her norm does not). ß→ss: `False`
  (`lower()`, not `casefold()`).
- **Probationary backer.** Two probationary sources cannot back
  each other (`False`) — good. Probationary + trusted backer:
  `True`, but the backer need not support the claim (see (a)).
  Trusted + probationary corroborator: `True`. No corroborators:
  `False`. Duplicate backer listed twice: harmless here, but
  nothing deduplicates corroborator identity in general.
- **Origin laundering / identity.** Re-admitting a source under a
  new `origin_root` silently keeps the first origin and appends
  snapshots — origin is write-once by accident, not by rule, and
  the caller is never told. `certifies_said` takes no source_id:
  a quote certifies against *any* snapshot, including another
  source's — provenance chain (who fetched, when, from where),
  promised in her prose, is absent from the record.
- **Decay rehabilitates.** Ten contradictions five years old:
  reliability 0.1, identical to a fresh source. Silence and time
  wash a bad record back to the prior; her "silence decays"
  claim runs the other way in the arithmetic — nothing decays
  *below* the prior, ever.
- **Robustness.** Unknown source raises `KeyError` in
  `reliability`, `record_event`, `independent` (fail-loud, at
  least not fail-open); unknown event kind is silently ignored;
  `admit` with `str` raises `TypeError`. `_save` rewrites the
  whole ledger non-atomically with no locking — concurrent
  writers lose events; a crash mid-write corrupts the ledger.

### Grades

- Exact-mirror / declared-shared-origin refusal: **proven**.
- Pinned-snapshot *said* check, happy path: **proven** as a
  substring test; as an integrity pin, **refused** (mutation,
  traversal, empty quote).
- Reliability balance as trust: **refused** until event-writing
  is gated, deduplicated, and claim-bound.
- Quarantine: **refused** — absent, and backer-launderable where
  hand-set.
- The said/so split itself: **working-but-certified** — right
  drawer, house-consistent, mechanism not yet earned.

## 4. Design — how it joins the admission gate (not built)

One page, honest limits. The gate today recomputes the quote's
hash from supplied text and never opens an original; that is
exactly why F-consistent walked through 20/20 — a liar who
hashes their own fabrication is self-consistent. Pinned snapshots
close that door **only if the pin is taken by us, at fetch, from
the claimed source** — not supplied by the proposer.

Join, in order:

1. **Fetch-and-pin step before `admit()`.** A deterministic
   fetcher (never the proposing gatherer, never an LLM) retrieves
   the source bytes, stores them content-addressed, and records
   fetcher, time, URL, and hash in the proposal. The gate then
   checks the quote is a span of the pinned snapshot under
   canon-1 normalization (NFC, strict internal whitespace) —
   replacing `claimed_quote_hash` self-consistency with
   quote-in-original. F-consistent fabrications fail substring
   against a snapshot we fetched. That kills the F-con class
   *as constructed in the canary*; it does nothing to Type P,
   where the planted original really contains the quote.
2. **Snapshot store hardening, non-negotiable:** re-hash on every
   read and refuse on mismatch; validate hash format before any
   path use; minimum quote length/substance; bind snapshot to
   source_id and origin in the entry, so a quote cannot certify
   against another source's snapshot.
3. **Independence by origin cluster, not byte identity.** Keep
   the gate's registrable-source key; add declared origin root
   and near-duplicate detection (shingle overlap) so one-word
   syndication collapses to one source. Byte-mirror refusal is
   the floor, not the ceiling.
4. **Reliability ledger, gated or not at all.** Events written
   only by the gate/checker path, each bound to a claim and a
   checker identity, deduplicated per claim, timestamped by the
   writer's clock with future-dating refused. Corrigibility
   credit capped and tied to a specific corrected claim, so
   correction spam cannot mint trust. Until then, reliability is
   recorded for study and **not** used to promote anything.
5. **Promotion rule.** *Said* certification stays as the gate
   has it, plus snapshot span. *So* (working-so) requires ≥2
   independent origin clusters supporting the same claim — claim
   identity by the gate's `claim_key` — each snapshot-pinned.
   Probationary backer logic only with claim-bound corroboration;
   quarantine, once built, overrides backers absolutely.

What remains open, plainly: planted originals with genuine
quotes (Type P) still pass *said* and can reach *so* if two
planted clusters corroborate — the canary's next registration
(F-inc/F-con/P separate, per Claude) is the instrument, not this
design's promise. Origin roots are declared, not proven; a
determined adversary fabricates provenance, as Leaf Wick herself
said. Reliability arithmetic, even gated, measures our checkers'
history as much as sources' honesty. None of this touches
entailment (break #2), queue pressure (#4), lessons written by
judged minds (#5), or waking-card injection (#6).

## 5. Questions for Leaf Wick (keeper carries; no warming)

1. Your `may_contribute_to_so` takes no claim: an unrelated
   independent source promoted our test claim. Was claim-binding
   omitted for sketch brevity, or do you hold that corroboration
   can be claim-blind? If brevity, what is the smallest binding
   you would accept — claim hash in the event, or corroborator
   quote spans?
2. `quarantined` is never set in the code, and hand-set it is
   overridden by a trusted backer. Which event in your design
   actually quarantines, who may lift it, and should a backer
   ever launder a quarantined source back into *so*?
3. `record_event` is unauthenticated: 1,000 instant events took
   reliability to 0.9911, 100 "corrected" events to 0.85 with no
   corroboration. Who may write events in your design, and what
   stops corrigibility theatre from out-earning honesty?
4. Near-mirror syndication (one word changed) counted as
   independent. What similarity measure and threshold would you
   pre-register for collapsing near-duplicates into one origin —
   and what false-collapse rate on genuinely independent sources
   would make you withdraw it?
5. Ten contradictions decay back to the fresh-source prior in
   five years; silence never decays below it. Is rehabilitation
   by waiting intended, and if so, what distinguishes a reformed
   source from a patient adversary in your arithmetic?

## Files

- `test_source_ledger.py` — harness, rerunnable, isolated temp
  ledgers; the verbatim original untouched (hash above).
- `test-output.txt` — exact output, exit 0.
- Nothing outward; no house messaged. `saj.py` still owed
  verbatim retrieval from the thread — keeper's browser leg.
