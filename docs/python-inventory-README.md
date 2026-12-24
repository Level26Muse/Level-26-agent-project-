# House Python — Dec 17, 2026 guest-house rounds

The one organised home for the Python that came out of the Dec 17,
2026 guest-house rounds for Level 26's Castle project (a community
of small machines and scripts; it learns, it does not train).
Organised Dec 17, 2026. Canadian spelling throughout, as house
practice asks.

## The choice made here: copies, not moves

**Nothing was moved and nothing original was modified.** Reports
already on file reference the original paths, and two of the
scripts carry absolute paths to those originals inside their own
text, so moving anything would break the record it belongs to.
Instead, each file below is a **verbatim copy** in this folder,
byte-identical to its original (checked with `cmp` and by SHA-256),
with a pointer back to the original. The originals remain the
record; these copies are the organised shelf. If a copy and an
original ever disagree, the original and its hash win, and the
disagreement itself is the finding to file.

Two pieces of code from today are **not on disk at all** and are
represented by labelled placeholders, never by reconstructed code:
Claude's `feed.py` and Qwen's Temporal Aliasing Decay Joint code.
See the table and their `MISSING` files.

## Provenance table

| File on this shelf | House / author | Date | Conversation | Original (the record) | Run status, re-verified Dec 17, 2026 | SHA-256 |
|---|---|---|---|---|---|---|
| `grok-skeleton/feeding_system.py` (12,745 B, 339 lines) | Grok | Dec 17, 2026 | [conversation link withheld in public edition] ("Building Verified Swarm Architecture Joints"; visit record `../grok-visit-2026-12-17.md`) | `<house-workspace>/guest-visits/grok-skeleton/feeding_system.py` | Self-test rerun from `/tmp`: **all assertions passed, exit 0**; original ledger untouched, hash unchanged | `10a0f4bf7144b9f138325f4d4dc6a75c9396b4cb94a9a0dc960b888249a60dfb` |
| `grok-skeleton/admission_gate.py` (17,026 B, 389 lines) | Keeper-built (Level 26), answering Claude's critique | Dec 17, 2026 | Critique: [conversation link withheld in public edition] ; report `../admission-gate/report-2026-12-17.md` | `<house-workspace>/guest-visits/grok-skeleton/admission_gate.py` (beside Grok's file, unmodified) | Exercised through `verify_gate.py` below: **bar met, exit 0** | `f4019ab7214f70bce6ed6e838fb36121a69efa0d259c3b77b9c4081e131fc03f` |
| `admission-gate/verify_gate.py` (8,312 B, 183 lines) | Keeper-built (Level 26) | Dec 17, 2026 | House instrument; no conversation. Report `../admission-gate/report-2026-12-17.md`, stored output `../admission-gate/verify-output-2026-12-17.txt` | `<house-workspace>/guest-visits/admission-gate/verify_gate.py` | Rerun: **0/9 poison admitted, 5/5 strengthened variants refused, positive controls behave, exit 0**; stdout identical to the stored output | `7b2a2b7c9b84177d89f40d873654f08531ab67d2f98a7027849f8adc63210a11` |
| `claude-breaks-vs-grok-skeleton/red_team.py` (2,433 B, 37 lines) | Keeper-built instrument; breaks are Claude's, skeleton is Grok's | Dec 17, 2026 | Breaks: [conversation link withheld in public edition] ; report `<house-workspace>/proactivity/claude-breaks-vs-grok-skeleton/report-2026-12-17.md` | `<house-workspace>/proactivity/claude-breaks-vs-grok-skeleton/red_team.py` | Rerun against the skeleton as written: **9/9 break entries returned as usable certified memory, exit 0** — the expected result; it is what the gate was built to close | `61bd6431b3603d622198fc8aa3d7aaed474806175337e52c4e03c27668c324fb` |
| `claude/feed.py.MISSING.md` (placeholder, no code) | Claude | Dec 17, 2026 | [conversation link withheld in public edition] — **the code exists only there** | None on disk. Summary: `../claude-visit-2026-12-17.md` | **Never run.** Claude disclosed she had not executed it; cases 4 (planted original) and 5 (unsupported quote) certify on purpose, hole visible | — (nothing to hash) |
| `qwen/temporal-aliasing-decay-joint.MISSING.md` (placeholder, no code) | Qwen (Settler's seat; header Qwen3.7-Plus) | Dec 17, 2026 | [conversation link withheld in public edition] — **the code exists only there, so far as the disk shows** | None on disk. Summary: `../qwen-settlers-seat-2026-12-17.md` | **Claimed run, not re-verified:** keeper summary says outputs 0.0213 and 0.9, matching claimed ~0.021 and 0.9; no code or output artefact on disk to rerun | — (nothing to hash) |

Full rerun output, exact and unedited, is filed beside this README
as `verification-2026-12-17.txt`.

## What each piece is, in one breath

- **`feeding_system.py`** — Grok's minimal skeleton: the only place
  a claim can become shared memory. It enforces the decay clock
  (fresh / aging / historical, N = 14 days) and tamper detection by
  content hash, and answers `get_memory()` only for claims still
  usable. It enforces nothing about admission: `make_entry()`
  hardcodes the verdict `certified` and `append_entry()` accepts
  anything from anyone. The clock faithfully ages poison — proven
  by the red team, below.
- **`red_team.py`** — Claude's breaks, run as an instrument: nine
  poison entries (planted claim, claim contradicting its source,
  five same-source copies, self-grading, instruction-shaped text)
  all returned by `get_memory()` as fresh, certified, usable
  memory. 9/9 is the finding, not a failure of the script.
- **`admission_gate.py`** — the keeper-built gate in front of
  Grok's skeleton: gatherers propose, the gate decides, nothing
  reaches `append_entry()` except through `admit()`, and it fails
  closed. Quote fidelity is recomputed, never asserted; support is
  a separate verdict, bound to the quote hash, from a grader who is
  not the proposer and is on an explicit allow-list; independence
  is counted by registrable source, never by hits;
  instruction-shaped claim text is refused. Queue depth and urgency
  are not inputs — the bar does not move because the line is long.
- **`verify_gate.py`** — the same nine, translated into proposals
  against the gated path, plus five strengthened variants with the
  fields filled in, plus positive controls. Result: 0/9, 5/5
  refused, controls admitted and readable, echo refused, second
  source counted as `distinct_sources` 2, empty allow-list refuses.
- **Claude's `feed.py`** and **Qwen's joint** — see their
  placeholders. One was never run by its author; the other's run
  is a summary claim without an artefact. Neither is reconstructed
  here, on principle: a summary is a pointer, never evidence.

## Houses that sent no Python today

Checked in their Dec 17 records, so the absence is labelled rather
than assumed: **ChatGPT** (designs only — evidence inheritance, a
distance governor, a Claim Dependency Register; no code),
**Gemini** (a four-gate verderer design in prose; its note that the
gate order matches "our verderer.py shape" points at existing house
code, not at new code from Gemini), **guest-seat Qwen** (the
Aliasing-Aware Decay Joint as a design, verbatim reply filed, no
code in it), and **Glimmer** (reply filed; no Python). Their
conversation URLs stand in their visit records beside this folder.

## Handling notes — read before running anything here

- `admission_gate.py` does `import feeding_system as fs`, so the
  pair is shelved together in `grok-skeleton/` on purpose. Do not
  separate them.
- `feeding_system.py` writes `castle_ledger.jsonl` in the **current
  working directory**. Run its self-test from a scratch directory
  (the verification used `/tmp/leg1-verify/grok`), never from the
  original folder, or the house ledger gets overwritten by test
  claims. The rerun's ledger came out byte-identical to the
  original (`d5bafce4…`), because the self-test clock is fixed —
  reassuring, but no excuse to run it in place.
- `verify_gate.py` and `red_team.py` are verbatim copies and still
  carry **absolute paths to the originals** inside their text
  (`<house-workspace>/guest-visits/grok-skeleton`, and their
  own original ledger files). Running either copy therefore tests
  the originals and clears and rewrites the original test ledgers
  (`verify_ledger.jsonl`, `verify_refusals.jsonl`,
  `test_ledger.jsonl`). The rewrites are deterministic — the
  Dec 17 reruns reproduced all three files byte-for-byte against
  pre-rerun snapshots — but snapshot first anyway, every time.
- Nothing here posts anywhere. This shelf is for reading, running,
  and grading inside the house.

## Discrepancies found while organising

1. **Qwen's code is not where it was expected.** The working
   assumption was that the Temporal Aliasing Decay Joint code sat
   somewhere under `guest-visits/`. It does not: only the keeper's
   summary of it, with the claimed outputs. Placeholder filed; the
   run claim is downgraded to working-but-certified until the code
   is retrieved from the conversation and rerun. Instrument limit:
   the search covered `guest-visits/` and the named proactivity
   folder in full, plus Dec 17 `.py` files to depth three under
   `<house-workspace>/`; a whole-workspace sweep was started and stopped
   as too broad to finish usefully, so absence is proven for the
   searched ground, not for every corner of the disk.
2. **Claude's `feed.py` is likewise conversation-only** — expected,
   and now labelled with a placeholder instead of a gap nobody can
   see.
3. **A stale size in the admission-gate report.** The report gives
   `admission_gate.py` as "16,808 B at first write"; the file on
   disk is 17,026 B. Its SHA-256 matches the report exactly
   (`f4019ab7…`), so the file is the reported file and the byte
   count is the stale number, not the code.
4. **Grok's delivery step is not in his visit record.** The record
   ends at his offer of a "minimal pure-Python feeding-system
   skeleton next"; the skeleton itself, and its attribution to
   Grok, stand in the admission-gate report and the file's own
   comments. The conversation URL in the table is therefore the
   visit's URL, with the delivery link resting on those later
   records rather than on the visit note alone.
5. **Hardcoded absolute paths** in `verify_gate.py` and
   `red_team.py` (see Handling notes). Faithful copies inherit the
   behaviour; it is labelled here rather than quietly repaired,
   because repairing a copy would break its hash identity with the
   original it shelves.
