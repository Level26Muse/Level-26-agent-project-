# tadj.py, expanded — a Castle Mind memory-weighting module

**Base:** `tadj.py` by Leaf Wick (Qwen), Dec 17, 2026 — Patrick's word
(Dec 30, 2026): *"It is good, improve expand make it better."*
**Expansion:** Level 26, Dec 30, 2026, at Patrick's order.

Qwen's idea in one line: a memory's retrieval weight is not its raw
similarity — it is similarity aged by a 30-day half-life and suppressed
when a newer, higher-confidence claim contradicts it. Foundational
cards do not age. This expansion grows that single weight into a small
working store the Librarian can actually rank with, in the same world
as its siblings (`saj.py`, `hive.py`, `source_ledger.py`): saj decides
what may count as *so*, the ledger tracks which sources may be
trusted — tadj weights what gets retrieved first.

## Kept verbatim from Qwen's original

- `temporal_aliasing_decay(similarity_score, doc_age_days,
  contradiction_penalty=0.0, is_foundational=False)` — same name, same
  signature, same defaults, same arithmetic.
- The 30-day half-life and the foundational exemption.
- The non-linear aliasing suppression: a penalty of 1.0 zeroes a card.
- Both documented examples, with their documented outputs: the old
  contradicted card returns **~0.021**; the foundational card returns
  **0.9**. `test_tadj.py` pins both.

## Improved (same behaviour, harder edges)

- **Input guards.** Similarity and contradiction penalty are clamped
  to [0, 1]; a negative age counts as 0 instead of *increasing* a
  card's weight; a non-positive half-life raises `ValueError` rather
  than dividing by zero.
- **Configurable half-life.** `half_life_days` is now a parameter of
  the function and of the store, defaulting to Qwen's 30 days.
- **No import-time side effects.** The original printed its examples
  on import. They now run only under `if __name__ == "__main__":`,
  with the same output lines.

## Expanded (the store)

- **Card record** — `card_id`, normalised `key`, `text`, recorded
  `similarity` with its `similarity_source` named, `confidence`,
  `lineage`, `foundational` flag, `born_ts`, `status`
  (`live` / `disputed` / `corrected`), a copy count, its contradiction
  events, and correction links (`corrects` / `corrected_by`).
- **`CardStore.register_card(...)`** — registers a card and returns
  its id. The same claim from the same lineage arriving again is a
  **copy**: the same id comes back, the copy is counted on the card,
  and no weight is added. Copies never stack.
- **`CardStore.record_contradiction(target, challenger)`** —
  Qwen's aliasing made real. The event is recorded and the target is
  marked **disputed** — never silently deleted. The *penalty* only
  bites when the challenger is both newer and higher-confidence, and
  multiple challengers combine non-linearly
  (`1 − ∏(1 − c)`). Recording the same challenger twice is deduped.
- **`CardStore.correct_card(...)`** — the replacement is registered
  standing beside the original, linked both ways. The original's
  status becomes `corrected` and its weight falls to a quarter
  (`CORRECTED_FACTOR`) of what it would otherwise be. It stays in the
  record and in `rank()`, flagged `"struck": True` — corrections
  stand beside, struck through, never erased.
- **`CardStore.weight(card_id)` / `CardStore.rank(...)`** — the live
  graded weight of one card, and all cards in graded order with their
  age, penalty, status, and lineage showing.

Borrowed from the Castle combine's amendments where they fit a
weighting module: copies adding no weight, refusals of erasure
(corrections and disputes mark, never delete), and identity carried
as lineage on every card. The combine's standing rule and its
one-transaction persistence belong to the Mind that hosts this
module, not to the weighting itself, and are not dragged in.

## Undecided, plainly

- **Persistence.** The store is in-memory. Saving is the host Mind's
  business (the combine's hash-bound bundle); whether tadj ever gets
  its own on-disk form is not settled.
- **Similarity is supplied, not computed.** There is no embedding or
  text index in here; a card's similarity is recorded at registration
  (with its source named) or passed per-call to `rank()`. Where the
  Castle's real similarity comes from is an open question.
- **A fallen challenger does not lift a penalty.** If a contradicting
  card is itself later corrected, the penalty it imposed stays as
  recorded. Retraction rules are undecided.
- **Lineage matching is exact-string.** Two spellings of one lineage
  are two lineages here; saj's origin-root discipline is the stricter
  house pattern if this ever needs hardening.
- **CORRECTED_FACTOR = 0.25 is a chosen constant, not a calibrated
  one** — like saj's demo floor, it wants labeled data before it
  means anything in production.
