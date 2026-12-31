# SOURCES — what came from which draft

The combine folder (`~/workspace/castle-mind-combine/`) was assembled
Dec 30, 2026. `mind.py` began as a byte-for-byte copy of Claude's draft
and was amended by anchored replacement; nothing was retyped from
memory. Every source below was read whole before a line was taken.

## From Claude's draft — `~/workspace/castle-mind-claude-version/`

**`mind.py`** (138,512 B, sha256 `99814ed1…`, 2,270 lines) — the base
of the combine, carried nearly whole:

- The world: `Principle`, the full PRINCIPLES library, `IMPLIED`,
  `WANTS`, `PLACES`, `SAME`, `SAY` — untouched.
- VOICE: `HOUSE_RULES`, `BELIEFS`, `FEELINGS`, `CLOSING`, `HARM` —
  untouched. (The combine direction: *Claude's door and voice*.)
- The workbench: backward-chaining `derive`/`mend`/`designs`,
  `check_design` — untouched.
- `Ledger` (hash-chained journal of events, torn-line mending) —
  untouched.
- `NurserySeat` — kept, with the keeper's journal added (see below).
- `Mind`: inventing, scoring, the five drives and their acts, the
  conversation (`hear` and its handlers), the commons pages — kept,
  with the standing/identity/persistence amendments listed in
  AMENDMENTS.md applied at `witnesses()`, `has_standing()`,
  `status()`, `standing()`, `report()`, `__init__()`, `save()`,
  `wake()`.
- The door (`make_door`, localhost-only, reserved names), the keyboard
  loop, `check`, `main` — untouched.

**`CHECK-LEVEL26-2026-12-28.md`** — the keeper's verification of
Claude's draft. Source of the sample-day seam: the transcript lets one
reporter's word lift invention #1 to "working" while the code requires
two distinct witnesses. Noted in AMENDMENTS.md; the sample was not
carried over.

**`sample-day.md`** — read, not copied. See above.

## From the keeper's draft — `~/workspace/castle-mind-keeper-version/`

**`inventor_mind.py`** (10,374 B, sha256 `350ed16a…`) — the source of
`ResidentMind` in the combine: the verbs `see`, `invent`,
`offer_for_standing`, `dispute`, `let_go`; the `_receipt` discipline
(narrow `except ValueError`; a refusal is data, a crash is not a
refusal); the journal; and the demo, carried as `resident_demo()`.
Leaf Wick's corrections stand in it and were carried with it:

- one `_receipt` path for journalled acts;
- `see()` registers a sighting as held only when the Nursery did not
  refuse it (Diff A), and `invent()`'s held-check therefore trusts
  receipts, not hope (Diff B);
- `invent()` guards: exactly two held sightings, distinct, parentage
  declared in the content;
- `offer_for_standing()`'s docstring restored verbatim, including
  "an execution wearing a query's name… `executed` in the receipt
  says which happened";
- `let_go()` files `request_retirement`, never `retire`.

Combine additions on top of the keeper's text: the identity binding
(name folded once at construction; `wearer`/`root` on every journal
entry) and the standing-rule fields in `offer_for_standing()` /
`status()` — Vesper's amendments 1 and 2, detailed in AMENDMENTS.md.

**`SPEC-FOR-LEAF-WICK.md`** — the verb list and the four fences
(lineage cannot be laundered; promotion requires standing; one origin
is one witness; letting go is fenced). The combine's `ResidentMind`
docstrings restate the fences where the verbs enforce them.

**`NOTES.md`** — provenance for the fit verdict (Claude's door/voice +
keeper's stance/journal, verbs corrected — the settled combine
direction), Leaf Wick's five diffs and Diffs A/B, and the run receipts
quoted in AMENDMENTS.md's verification.

**`fit_round.py`** (3,059 B, sha256 `bc547e7a…`) — not copied; it is a
driver, not a draft. Its road — one Nursery, the keeper's coat and
Claude's seat against it, the seat's store carrying the snapshot
across a restart — is the road the combine's smoke tests re-ran
against the combine file itself, with the bundle in place of the
seat's lone store.

**`round1_driver.py`** — present in the keeper's folder; read for the
record. A one-evening driver, not a combine input.

## From Vesper's design check (Dec 29, 2026)

The verdict — "buildable after amendment, not yet mergeable" — and the
three breaks, as carried in the combine order of Dec 30, 2026:
(1) one resident, three roots — bind witness identity to wearer + root;
(2) the standing threshold self-contradictory — one rule, in so many
words, every path honouring it, her lean being the header's promise;
(3) persistence as one transaction — crash-order rule, hash-bound
docket, idempotent replay including refusals, external-Nursery
ownership stated. Her strengths-to-preserve (claims born quarantined,
Mind never counting itself, copies adding no weight, refusals kept)
are checked off in AMENDMENTS.md.

## What is new in the combine (neither draft had it)

- `STANDING_RULE` as a single named text, and `Mind.has_standing()` as
  its only implementation.
- Witnesses as (wearer, root) pairs, with `root` recorded on every
  report at filing time.
- `BundleStore` and the bundle-first save order in `Mind`.
- The seat's `journal` — every docket act receipted, filed or refused.
- The header itself: Claude's header rewritten to carry the combine's
  provenance and the three rules in so many words.
