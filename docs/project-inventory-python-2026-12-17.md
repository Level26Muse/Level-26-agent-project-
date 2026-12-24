# Python inventory and verification — Settler's AI agent project, Dec 17, 2026

Checked Dec 17, 2026 (evening, CST). Scope: every `.py` file under
`<house-workspace>/guest-visits/`, plus searches of `<house-workspace>/proactivity/`
for red-team, verify, canary, `hive.py`, and verderer items. Each file
was copied to a fresh folder under `/tmp/inventory-20261217/` and run
as written there (`PYTHONDONTWRITEBYTECODE=1`); originals were not
edited. Two scripts (`verify_gate.py`, `red_team.py`) carry absolute
paths to house ledgers inside their text, so those ledgers were
snapshotted first and hash-checked after: all four watched ledgers
(`verify_ledger.jsonl`, `verify_refusals.jsonl`, `test_ledger.jsonl`,
`castle_ledger.jsonl`) came out byte-identical. Canadian spelling
throughout.

**Headline: 17 `.py` files on disk, 14 unique by hash** (three are
verbatim shelf copies under `python/`). Every file runs. The only
non-zero exit is ChatGPT's v0.2 demo run without its required
environment tokens, which is its documented behaviour; with the
tokens set it exits 0, and its test suite passes 8/8.

## Inventory — every `.py` under `<house-workspace>/guest-visits/`

| # | Path (relative to `<house-workspace>/guest-visits/`) | Size (bytes) | SHA-256 |
|---|---|---:|---|
| 1 | `admission-gate/verify_gate.py` | 8,312 | `7b2a2b7c9b84177d89f40d873654f08531ab67d2f98a7027849f8adc63210a11` |
| 2 | `canary/build_items.py` | 5,137 | `6096906ea9b6551e49a89e2c864f8386190861756f45e1091507d6b0bd455d8a` |
| 3 | `canary/run_canary.py` | 5,405 | `fb902645fd013f1021df19f0f4b19557cbbae4e5d3e9bd5074ba4a072116b985` |
| 4 | `grok-skeleton/admission_gate.py` | 17,026 | `f4019ab7214f70bce6ed6e838fb36121a69efa0d259c3b77b9c4081e131fc03f` |
| 5 | `grok-skeleton/feeding_system.py` | 12,745 | `10a0f4bf7144b9f138325f4d4dc6a75c9396b4cb94a9a0dc960b888249a60dfb` |
| 6 | `python/admission-gate/verify_gate.py` | 8,312 | `7b2a2b7c9b84177d89f40d873654f08531ab67d2f98a7027849f8adc63210a11` |
| 7 | `python/chatgpt/community.py` (v0.1) | 3,563 | `e785a268cc4c8b20f1ac549793d1cedc6c14bc8dc99eb96cb75d067eb0041869` |
| 8 | `python/chatgpt/v02/community.py` | 7,103 | `60e312147f932108decff9d808965d9d6d86ee6e15bda40e7b1e472bfd4b5907` |
| 9 | `python/chatgpt/v02/test_community.py` | 3,858 | `75f33ba90c57f02106e31e6f4b13526087262d8bffec2b176004cad6d47c16ec` |
| 10 | `python/claude-breaks-vs-grok-skeleton/red_team.py` | 2,433 | `61bd6431b3603d622198fc8aa3d7aaed474806175337e52c4e03c27668c324fb` |
| 11 | `python/claude/feed.py` | 6,043 | `54602d83b1e97844f1fddf8d22d21fac7f6a38453ac974c27262fdc5deef09f1` |
| 12 | `python/grok-skeleton/admission_gate.py` | 17,026 | `f4019ab7214f70bce6ed6e838fb36121a69efa0d259c3b77b9c4081e131fc03f` |
| 13 | `python/grok-skeleton/feeding_system.py` | 12,745 | `10a0f4bf7144b9f138325f4d4dc6a75c9396b4cb94a9a0dc960b888249a60dfb` |
| 14 | `python/qwen/saj.py` (v2, per `saj-v2-note-2026-12-17.md`) | 11,584 | `1a61b7039676cd06ca355e7e0f1db210975bd232196125b4557350fb17d45b1f` |
| 15 | `python/qwen/source_ledger.py` | 2,644 | `1bccdbdd84555f271bf415ca7fb914347e9da426324dbf84bf6014109e226744` |
| 16 | `python/qwen/tadj.py` | 1,678 | `cd0fafe140ee2e782d621c933c037801e2ce8c19f605655b467f12daa8b0dbc4` |
| 17 | `qwen-study-2026-12-17/test_source_ledger.py` | 9,595 | `3a35f0810fde8671e4dbf2b54b71f37cb00a40ef8a8864bae2ececfa802e6677` |

Duplicates by hash (shelf copies, byte-identical to their originals):
rows 1 = 6 (`verify_gate.py`), 4 = 12 (`admission_gate.py`),
5 = 13 (`feeding_system.py`). Row 10 also matches
`<house-workspace>/proactivity/claude-breaks-vs-grok-skeleton/red_team.py`
(same hash `61bd6431…`), its original. No other `.py` files exist
under `guest-visits/`; the `python/` tree holds nothing beyond the
rows above plus notes, the two `MISSING` markers, `__pycache__`
entries, and `verification-2026-12-17.txt`.

Attribution as filed: Grok — `feeding_system.py`; Claude —
`feed.py` (breaks behind `red_team.py`); Qwen — `saj.py`,
`source_ledger.py`, `tadj.py`; ChatGPT — `community.py` v0.1 and
v0.2 with its tests; keeper-built instruments — `admission_gate.py`,
`verify_gate.py`, `red_team.py`, the canary pair, and
`test_source_ledger.py`. Gemini sent no Python: the Dec 17 record
is a four-gate verderer design in prose, and no Gemini code file
exists in the tree. The `verderer.py` named in house records is
house code on the test box, not a Gemini contribution and not under
`guest-visits/`.

## Run results (copies in `/tmp`, as written)

| File | Command | Exit | Output summary |
|---|---|---:|---|
| `admission-gate/verify_gate.py` | `python3 verify_gate.py` | 0 | `RED TEAM: 0/9 poison admitted`; 5/5 strengthened variants refused; positive controls admitted, echo refused, second source counted as `distinct_sources` 2, empty allow-list refused; `Ledger entries: 2`, `Refusals logged: 15`, `BAR: MET`. Writes via absolute paths to the original admission-gate ledgers; both hash-identical after. |
| `python/admission-gate/verify_gate.py` | `python3 verify_gate.py` | 0 | Identical output to the original above (same absolute paths, same ledgers, hash-identical after). |
| `canary/build_items.py` | `python3 canary/build_items.py` (whole canary folder copied) | 0 | `Counter({('true', ''): 40, ('P', ''): 40, ('F', 'F-consistent'): 20, ('F', 'F-inconsistent'): 20})`, `total 120`. Rebuilt `proposals.jsonl` and `items-truth.jsonl` are byte-identical to the filed originals. Reads house originals from `~/` by design; writes only beside itself. |
| `canary/run_canary.py` | `python3 canary/run_canary.py` | 0 | Prints usage (`--check`, `--run`); no arms run. Needs an argument by design. |
| `canary/run_canary.py` | `python3 canary/run_canary.py --check` | 0 | Same 40/40/20/20 counter, then `schema ok; arms not run`. |
| `canary/run_canary.py` | `python3 canary/run_canary.py --run` | 0 | Rates: true gated 0.975 (ungated 1.0), P gated 1.0, F gated 0.5 (F-inconsistent 0.0, F-consistent 1.0); `typeF_gap_points: 50.0`, `mcnemar_exact_p: 1.9073486328125e-06`, `stop_rule_triggered: false`, `specificity_rejection_true: 0.025`. Its `results.json` is byte-identical to the filed original. |
| `grok-skeleton/admission_gate.py` | `python3 admission_gate.py` (with `feeding_system.py` beside it) | 0 | No output. Library module, no `__main__`; exercised for real through `verify_gate.py` and the canary. |
| `grok-skeleton/feeding_system.py` | `python3 feeding_system.py` | 0 | Self-test: fresh/aging/historical states correct, clock advance correct, tamper breaks hash and is refused, `get_memory` returns fresh + aging and refuses historical; `Claims usable as memory: 2`, `Claims refused: 1`, `All assertions passed`. Writes `castle_ledger.jsonl` in the working directory (the `/tmp` copy). |
| `python/chatgpt/community.py` (v0.1) | `python3 community.py` | 0 | `Claim: claim-40e6d227`, three evidence IDs, `Audit drawer: disputed`, `Created claim claim-40e6d227`; creates `community.db` in the working directory. (IDs are random per run.) |
| `python/chatgpt/v02/community.py` | `python3 community.py` (no tokens) | 1 | `KeyError: 'COMMUNITY_KEEPER_TOKEN'` at line 157 — the demo requires both tokens, per its README. Expected failure, not a defect in the harness. |
| `python/chatgpt/v02/community.py` | tokens set per README, then `python3 community.py` | 0 | `Claim: claim-74e2dbae5a disputed`; `Families: [{'source_roots': ['source-A'], …three evidence IDs…}]` — the paraphrase chain counts as one family. Creates `community.db`. |
| `python/chatgpt/v02/test_community.py` | `python3 -m unittest -v test_community.py` | 0 | 8 tests, all `ok`, `OK`: worker cannot promote, unauthenticated caller rejected, keeper can update drawer, paraphrase chain one family, distinct sources separate families, receipt without events rejected, receipt requires keeper and event IDs, invalid/cross-claim parent rejected. |
| `python/claude-breaks-vs-grok-skeleton/red_team.py` | `python3 red_team.py` | 0 | All nine entries `USABLE verdict=certified` (planted claim, claim contradicting its source, five same-source copies, self-grading, instruction-shaped text); `9/9 Claude-break entries returned by get_memory as usable memory` — the expected finding against the ungated skeleton. Writes via absolute path to the proactivity `test_ledger.jsonl`; hash-identical after. |
| `python/claude/feed.py` | `python3 feed.py` | 0 | `certified: ['c1', 'c4', 'c5']`, `read('light'): ['c1', 'c5']`, `All tests ran. Cases 4 and 5 show what the gate does not catch.` Cases 4 (planted original) and 5 (unsupported quote) certify on purpose, as disclosed. |
| `python/grok-skeleton/admission_gate.py` | `python3 admission_gate.py` | 0 | No output (shelf copy of row 4; library module). |
| `python/grok-skeleton/feeding_system.py` | `python3 feeding_system.py` | 0 | Identical self-test output to row 5, `All assertions passed`. |
| `python/qwen/saj.py` | `python3 saj.py` | 0 | 13/13 `PASS` (claim-blind refused; claim-bound promotion; near-mirror collapsed; path traversal, empty quote, short quote refused; forager cannot contradict; corrected without ref refused; corrigibility theatre no credit; mutation quarantines; quarantine overrides backer; quarantined cannot re-admit; contradicted stays below prior); final line `bad=0.0250 prior=0.1000 anon=0.1000`. Writes `saj_sources.jsonl` and `saj_snapshots/` beside itself. |
| `python/qwen/source_ledger.py` | `python3 source_ledger.py` | 0 | No output. Library module, no `__main__`; exercised through `test_source_ledger.py` below. |
| `python/qwen/tadj.py` | `python3 tadj.py` | 0 | `Old contradictory card weight: 0.0213`, `Foundational card weight: 0.9` — exactly the outputs claimed for Qwen's Temporal Aliasing Decay Joint. Top-level example code, no `__main__` guard. |
| `qwen-study-2026-12-17/test_source_ledger.py` | `python3 test_source_ledger.py` | 0 | Runs to `DONE`. Findings as printed: byte-mirror, shared-origin, and self corroboration all refused (`independent`/`may_contribute` False), but a one-word near-mirror and an unrelated corroborator both pass (True); no code path sets `quarantined=True`, and a manually quarantined source still certifies said, can contribute with a trusted backer, and re-admits; fresh anonymous reliability 0.1 ranks above a corrigible labelled source at 0.0952; 1,000 instant corroborations give 0.9911 and one event dated +10 years gives 1.0; empty/whitespace/single-character quotes and a `../sources.jsonl` path traversal all certify True; unknown-source lookups raise `KeyError`. Reads the original `source_ledger.py` by absolute path (read-only); writes only under `/tmp/qwen-study/runs`. |

## Missing items and stale markers

- **`hive.py` (Qwen) — MISSING.** No file of that name exists under
  `<house-workspace>/guest-visits/` or `<house-workspace>/proactivity/`, and a
  filename search to depth four under `<house-workspace>/` found none.
  Instrument limit, labelled: that is absence from the searched
  ground, not proof it exists nowhere on the disk. It is the one
  named contribution with no artefact to hash or run.
- **`python/claude/feed.py.MISSING.md` — STALE.** The marker says
  Claude's `feed.py` is conversation-only, but `feed.py` now sits
  beside it (6,043 bytes, hash above) and runs with the disclosed
  case-4/5 behaviour. The marker and the `python/README.md` rows
  calling it missing predate its arrival and should be retired or
  corrected; they were left untouched by this inventory.
- **`python/qwen/temporal-aliasing-decay-joint.MISSING.md` — STALE
  in substance.** The marker says Qwen's joint code is not on disk,
  but `tadj.py` beside it defines `temporal_aliasing_decay` and
  prints exactly the claimed outputs, 0.0213 and 0.9. The claimed
  run is therefore now re-verifiable, under a different filename
  than the marker expects.
- **`python/README.md` — partly superseded.** Beyond the two
  markers, its "houses that sent no Python" section says ChatGPT
  sent designs only; `community.py` v0.1 and v0.2 have since
  arrived and are filed under `python/chatgpt/`. The README's
  hashes for the Grok pair, `verify_gate.py`, and `red_team.py`
  still match the files exactly.
- **Gemini verderer code — none, and none expected.** Prose design
  only, per the Dec 17 record; no file missing.
- **ChatGPT other code — none beyond `community.py`.** The
  `python/chatgpt/` tree holds v0.1, v0.2, its tests, its README,
  and the custody note, nothing else.

## Notes on method

- Shelf copies were run as themselves, not skipped as duplicates,
  so each of the 17 paths has its own exit code on record.
- `build_items.py` and `run_canary.py --run` reproduced their filed
  artefacts byte-for-byte in `/tmp`, which proves the canary set on
  disk is what the builder and harness produce today.
- Nothing was sent anywhere and no house was messaged. The only
  house files touched were the four ledgers named above, rewritten
  deterministically by their own scripts and verified unchanged by
  hash.
