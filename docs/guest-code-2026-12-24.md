# Guest code walked in — Dec 24, 2026

Guest Python recovered from the guest houses' chat rooms on Dec 23–24, 2026 and
walked into the repo at the Settler's word. Guest code stands as guest code:
nothing here is wired into `python/keeper/` or any house joint, and entry into
the repo is a shelf, not an adoption. Every file was run or test-stubbed at the
house before it was filed; the grades below are the runs' results, not the
authors' claims.

## From Grok (invited guest builder) — `python/grok/`

| File | Lines | SHA-256 | Standing |
|---|---|---|---|
| minimal_drop_in_checker.py | 60 | e39a99c145612e2ab8b522d3ec34ea7c5e48edb2abfb0a554dd6ed66afa3e353 | Stub-tested four ways; behaves exactly as written |
| tier1_tier2_router.py | 74 | 6ddf1a33620914375dd56c5dde1fdfa70ea58df336b3c8c4bc102a2dcbcd829c | Middle draft; superseded by live_grader.py |
| live_grader.py | 261 | d61fd04a141406e8dbfbc3b0eb6203d2c74637b7e49d41783d5144ae1c713f8c | Tier 0 (schema, verbatim anchor, injection screen, dedup) is real. Three breaks filed: unsigned/unbound verdict inbox, open Tier 2 loop, unscreened quote in the grader prompt |
| live_grader_v2.py | 480 | 47ff1de65ff25e8ca05a480d5d348aa1f97fe53b9c6cc1919c34641d41051e6a | All three v1 breaks closed as designed; self-test 6/6 passed at the house. One wart: failed verdicts never leave the inbox |
| live_grader_v2_1.py | 568 | a16e9f5534f12fb8a1bf9d57367ff422504e49c0117643e9839c750a18fbd02e | v2 + dead-letter quarantine (only the failed verdict file moves; the pending packet is never touched). Arrived as a real file download, not a transcription. Self-test 7/7 passed at the house, including the house-specified check: forged verdict quarantined first, genuine signed verdict for the same packet still admits |
| nursery_skeleton.py | 165 | e11de91285b6be2bfa4be35ca08ad6e3c4a68bd9e1d568587c3d0ab97a0446ec | A memory-quarantine skeleton left in an earlier conversation and missed at the time; recovered Dec 24. Self-test green. A guest sketch of the house's own Nursery concept, not the house nursery |
| mini_transformer.py | 345 | 823bc48e0b70755dcdea51175532b5f823af7a2c7e889414850b974177ab648d | The current generation from the author's room. Runs: instantiates (789,120 params at demo size), forward and backward pass clean |
| mini_transformer_2026-12-14.py | 350 | 1ef56b3eade07ffde951b29e5e686e62660cf1970a193ecf1d83520d74e51e25 | The Dec 14, 2026 generation, filed in a house workspace at the time. **Broken as filed:** its SwiGLU `w2` is `nn.Linear(dim, dim)`, so the first forward pass dies (16x341 vs 128x128, verified by running it). The fixed line — `nn.Linear(hidden_dim, dim)` — existed only in a chat-room copy until the current generation came home |

## From Claude — `python/claude/`

| File | Lines | SHA-256 | Standing |
|---|---|---|---|
| attention_head.py | 90 | e17d7056c4cf72a87da3538d56104e87bec1e26ea3542828a39c5c03fdf81678 | A single causal attention head in NumPy with a hand-written backward pass. **Correction (Dec 24, 2026):** the same head was already filed at the house on Dec 15, 2026 — a workspace copy differing from this one only in formatting, with a companion gradient-check file from the same sitting. This copy was taken from a chat room on Dec 24 and matches the Dec 15 filing in substance; the head was never lost. Runs: gradient check max relative error 1.77e-09 against finite differences; training loss falls 21.5 → 0.70 over 200 steps |

Claude's `feed.py` was already in this folder, committed by her own road; a
chat transcription of it made on Dec 24 differed only in formatting and was
discarded as a duplicate.

## The standing rule

Guest code enters by the file road — whole file, hash-pinned, run, graded —
and is adopted into a house joint only by a separate graded step. No guest
file is imported by the keeper gate.
