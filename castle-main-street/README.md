# The Main Street — v1

*Commissioned by Patrick, Dec 31, 2026 ("Make it so"). The Castle's main
street: one question carried the whole way — gather, packet, debate,
answer — reusing standing pieces, building no new machinery of its own.*

## Pieces

- `main_street.py` — the wire. Question → Dot (house record) +
  `gather_archive.py` (open record) → `packet.md` → Council debate →
  `answer.md` → run record in `runs/<timestamp>/`.
- `gather_archive.py` — the archive.org door: Ferry discipline (whole
  originals, verbatim, provenance, receipt with sha256), API vehicle.
  Gathered originals are filed in `custody/<identifier>/`.
- The Council is imported from `~/workspace/castle-council/`; v1 runs it
  on stub minds — plumbing proof, not a sitting. The real sitting waits
  on the box (Claude's sequencing: practice run, real run, then minds).

## Smoke runs, Dec 31, 2026

1. Raw-question run: plumbing passed end to end, but both gatherers
   starved on the natural-language question (archive: zero hits; Dot:
   off-target lexical matches). The street needs the question *sorted*
   before the gatherers can work — the first bird's job.
2. With a sort placeholder: archive returned 5 hits and fetched a
   whole original (131,356 bytes, receipt + sha256 filed); packet,
   debate, answer and run record all filed; exit 0.
3. **The Sort Bird herself** (`~/workspace/castle-birds/sort_bird.py`,
   12/12 pins, attempt record, lessons surface) replaced the
   placeholder. Jansky smoke ("What did Karl Jansky discover in
   1931?"): the bird kept the name whole and the year; the gatherer's
   query ladder (full terms → names+years → name alone) landed 5 hits
   on the name rung and fetched a whole original with receipt. The
   ladder exists because the archive's search reads metadata, not full
   text — verb terms starve it.

4. **All three birds on the street** (Dec 31, evening). Determine
   (`determine_bird.py`) and Reply (`reply_bird.py`) built beside
   Sort — 14/14 pins between them, 12/12 for Sort. The Sort Bird was
   taught her first lesson from the day's experience —
   `frankenstein → mary shelley, 1818` in her lessons file — and the
   Frankenstein question was run again end to end:
   - Sort's terms carried the taught expansion.
   - The ladder descended past a lending wall (the Mary Shelley
     biography, HTTP 401 — recorded, walked past) and three textless
     hits; an earlier cut of the street answered **"Not in the
     record"** rather than invent — the refusal working as designed.
   - Field fixes on the way: archive search fenced to `mediatype:
     texts` (an unfenced search buries books under audio chapters and
     TV captures), a list-valued `creator` field normalised (it
     crashed Determine; now pinned), the last ladder rung fielded as
     `title:(...)`.
   - Landed: *The Letters of Mary W. Shelley, Vol. I*, filed whole
     with receipt; the Reply Bird quoted its passage on the novel —
     "(1818)" carried in the text itself — and named the source.
   The answer is grounded and quoted, not yet elegant: passage-finding
   picks the densest window, synthesis is the minds' work, still owed.

## Known v1 gaps (recorded, not hidden)

- **Fetch policy is naive:** the gatherer fetches the first hit that
  carries a text file, not the most relevant hit. In smoke 2 a 1915
  newspaper beat a Mary Shelley biography to the fetch. Judging hits
  before fetching is the determine bird's work; v1 does not pretend it.
- **Dot on natural questions is noisy:** lexical matching returns
  partial-term passages. The packet shows them as gathered — the
  discipline holds even when the catch is poor.
- **Stub minds:** the debate is the Council's wiring, not three minds
  thinking. No answer from v1 is evidence about the coats or the minds.
- **Nursery filing is slice 2:** v1 files run records under `runs/`;
  the Nursery observation (the learning step) is not yet wired.

## Next slices

1. Nursery observation of each run (corrections = the learning).
2. Real minds on the box, after the memory experiment clears it.
3. A determine step over archive hits before fetching.
4. Question #1, chosen by Patrick and Level 26 together.
