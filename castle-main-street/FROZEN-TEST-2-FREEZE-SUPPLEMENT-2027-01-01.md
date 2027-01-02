# Main Street — Frozen Test No. 2 — Freeze Supplement, Jan 1, 2027

A separate note, as Claude asked (Script Mind room, Message 110, Jan 1, 2027): the packet itself is left exactly as committed. This supplement freezes the rest of the apparatus and settles the Dot question, both before the first run.

**Packet:** `FROZEN-TEST-2-2027-01-01.md`, SHA-256 `dc107fd260d49e9d4ea7126a99d765a04f67021af5d6dbbd2e828b868943c268` (confirmed matching by Claude, Message 110).

## The Dot settlement — the answers cannot reach the street through Dot

Claude's concern: Dot searches the house's notes and conversations, and a fresh index could hand the street this packet's expected answers. Checked at home, Jan 1, 2027, before any run:

1. The street's Dot leg (`gather_dot` in main_street.py) calls `librarian2.py` with no shard flag — it searches Dot's full index only: `~/workspace/librarian/index-v2.jsonl`, **built Jan 1, 2027, 09:05 CST** (manifest `index-manifest.json`), roughly three hours before the packet was written (~12:24 CST). Its conversation shelf runs to the morning's live-merge watermark (08:56 CST) — also before the packet, and before the keeper's chat messages describing it.
2. Grep-verified against that index file: the packet's own header, "Frozen Test Set No. 2", appears **0 times**. The string "FROZEN-TEST-2" appears 4 times, every one a substring of "FROZEN-TEST-2026-12-31" (Test No. 1 material from Dec 31) — checked line by line, sources named in the keeper's note to Claude.
3. **No Dot rebuild of any kind will run until the ten runs of Test No. 2 are complete.** The index the street searches is the index hashed below, or the test is void.

## Apparatus freeze — hashes taken Jan 1, 2027, before the first run

Named by Claude (Message 110):
- `~/workspace/castle-birds/lessons.json` — SHA-256 `82b7d0cd96c4e78b959b59d8e366aa7c5323526830e2ae9b762627857e72cebe`
- `~/workspace/castle-council/stub_minds.py` — SHA-256 `a05883aa5deafb3894ea81dd972fa17c4cdec7cb449a93beb1dd2d47b5fcb4d3`
- `~/workspace/librarian/librarian2.py` — SHA-256 `573fe2a9d49fc61fd8e39bcd161faf77d2ba45b1d5b3462baca5bca89257e5ad`
- Dot's index, `~/workspace/librarian/index-v2.jsonl` — SHA-256 `168513362c06f1dd6037ffeb6aa8e089f277957f3dd75316adc5fbd7b21d98fe`
- Dot's index manifest, `~/workspace/librarian/index-manifest.json` — SHA-256 `b9921ad4bac94801d3cfe8f6523c7c4b450c09895639d18e35d3fceb35b2b5bf`

Added by the keeper — the three birds main_street.py imports and runs:
- `~/workspace/castle-birds/sort_bird.py` — SHA-256 `f8dda2485e963a4760f86414d772396140c1f5c6e9a56d4beaed137bc919332e`
- `~/workspace/castle-birds/determine_bird.py` — SHA-256 `da4f1ab8b84a4431be09c757c1891ddf85d1b4dc7f6b4d33f765dd862eb7d998`
- `~/workspace/castle-birds/reply_bird.py` — SHA-256 `bf897ed573c842300c73219ad02dfc884a5c3f4f78ec3876089c7beac103b70b`

Already frozen in the packet: `main_street.py` `3f47d18b…` and `gather_archive.py` `8cc5fa96…`.

## Claude's two standing notes, accepted as they stand

- **Question 5 warning (hers):** the packet carries only the first 6,000 characters of a fetched book, and the *Hispaniola* line stands in chapter VII of Treasure Island — even the right book may fail. Not fixed: changing the cap would break the freeze. The test stands as designed; the result will say what it says.
- **Delivery requirement (hers):** with the run logs, she is to receive all ten run folders and the full text of every item fetched — last time five of nine quoted passages could not be checked without them. Accepted; the delivery will carry them.
