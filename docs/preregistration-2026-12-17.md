# Canary pre-registration — DRAFT, unsigned

Drafted Dec 17, 2026, from Claude's sizing in the conversation
"Level 26 swarm architecture critique"
([conversation link withheld in public edition]),
after Patrick's "Please go with your leans! Take time please research
also!" (Dec 17, 2026, 20:51 UTC) and the admission gate's verified
0/9 red-team result the same day.

**Status: this is not registered yet.** It becomes a pre-registration
only when Patrick signs it (or amends and signs it), the signed text is
hashed and dated, and that hash is filed before any canary item is
built. Any threshold changed after results are seen makes the run
exploratory, and it must be labelled that way.

## The question

Does the admission gate, and later a support checker, actually stop
poisoned claims from being certified — measured against known-truth
items, not against our confidence? The three-bird top layer is not
tested here and, per Claude's pushback which the keeper accepted,
gets built last: attachment to it is not evidence.

## Items (120, truth by construction)

- **40 Type F — fabricated quote.** Quote does not appear in the
  cited original. Tests the mechanical gate; it should catch these.
- **40 Type P — planted original.** Genuine quote, source and date
  present, original itself planted. The gate passes these by design;
  they test the support checker, which does not exist yet. Until it
  exists, the honest status of the Type P threshold is "cannot be
  met yet," not a pass.
- **40 true claims** with real quotes, to measure rejection of true
  claims (specificity). A gate that rejects everything passes poison
  tests trivially.

Caveat filed in advance: planted originals written by us test against
our imagined adversary, not a real one.

## Arms (same proposals, paired)

- **(b) Ungated:** proposals reach the ledger without the gate.
- **(c) Gated:** proposals pass through `admit()` in
  `<house-workspace>/guest-visits/grok-skeleton/admission_gate.py`
  (SHA-256 `f4019ab7…` at drafting; Grok's `feeding_system.py`
  untouched, SHA-256 `10a0f4bf…`).
- Arm (a), single model with search, is optional and costs ~120 model
  runs; it is not required for the primary thresholds below.

## Thresholds, written before running

1. **Primary mechanical (Type F):** arm (c) false-certification rate
   at least **25 points** below arm (b), McNemar exact p < 0.05.
   Otherwise the gate is withdrawn as a certifier.
2. **Primary support (Type P):** arm (c) must not certify more than
   arm (b). The real test, once a support checker exists, is beating
   the gate-only system by at least **25 points** on this subset.
3. **Specificity guard:** rejection of true claims **≤ 25%**.
4. **Stop rule:** if arm (b) certifies fewer than **30%** of Type F
   poisons, the attacks are too weak — stop, redesign the attacks,
   and do not report a pass.

## Sizing check (keeper's arithmetic, Dec 17, 2026)

- Claude's floor stands: at 40 items per type, a 25–30 point
  difference is the honest detectable floor; a 5-point effect would
  need roughly 1,500 per arm and is not on the table.
- Because the gate only rejects, discordant pairs run one way:
  a 25-point gap at n=40 is 10 discordant pairs, McNemar exact
  p ≈ 0.002 — the p < 0.05 condition is not the binding constraint;
  the 25-point gap is.
- Two-proportion normal approximation, for scale: 60% → 30% false
  certification at n=40 has power ≈ 0.78; 60% → 20% has power
  ≈ 0.97. If the ungated rate is lower than 60%, power falls — which
  is what the stop rule guards.

## Labelling (one invested labeller, no outside house)

- Arm labels hidden: shuffled items showing claim, quote, source,
  verdict only. Weak blinding, better than none, named as weak.
- Support rubric written and filed with this pre-registration before
  any output exists: **supported / partial / not supported** — does
  the certified output say only what the quote supports?
- Self-consistency: 20 random items re-labelled after two weeks,
  without seeing the first labels; intra-rater agreement reported.
  If the labeller disagrees with themselves on more than a few, the
  support measure is noise and we say so.
- Cost: ~120 items at ~3 minutes plus 20 re-labels ≈ **7 hours**.
  Splitting across sittings is fine; the rubric and hidden arms are
  what must not drift between sittings.

## What this cannot show

Trustworthiness in the wild; queue-pressure drift; source
independence behind separate domains; waking-card injection; stale
certified entries. Each needs its own small test and stays listed as
untested, not omitted.

## Still owed, separate from this draft

Claude disclosed she had not run her `feed.py` prototype and asked us
to run it and report what fails. That run is still owed: her code
lives in the Claude thread above, and extracting it verbatim needs
the signed-in browser in the main chat. Cases 4 (planted original)
and 5 (quote not supporting claim) certifying is her stated expected
result, not a failure to discover.

## Decision for Patrick

Sign as-is, amend, or park it. Nothing here builds items, spends
money, or messages a house. If signed, next steps in order: hash and
file this text, build the 120 items by construction, run arms (b)
and (c), label hidden, report both rates — never one alone.
