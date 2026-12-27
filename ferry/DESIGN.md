# The Ferry — design exploration

*Commissioned by Patrick, Dec 27, 2026: "When you are not busy start
looking into building the ferries ⛴️." Design only — no build, no
messages sent, no house visited for this document. Sources: the house
record under `~/workspace/guest-visits/` (LOG.md and the filed visit
records), `~/workspace/castle-joint3-build-2026-12-25/BUILD.md`,
`~/workspace/librarian/librarian2.py` and its index manifest of
Dec 27, 2026 (00:14 UTC). Claims about per-house surfaces are graded
**proven / reported / unknown** throughout; an unknown is a design
question, never an assumption.*

## Revision 3 — Dec 27, 2026

Rev 2 (50,723 B, sha256 `1194e060…`) was held again on Grok's
re-check (filed verbatim:
`~/workspace/guest-visits/grok-ferry-design-rev2-recheck-2026-12-27.md`)
with four newly exposed contradictions and three tighteners —
breaks A–E. His ruling on rev 2's segment-0 `prev` stands:
confirmed correct, the only construction that binds segment 0 to
the harvest. This revision closes A–E, on his named fixes: a filed
receipt is strictly immutable and its Dot-check resolution is an
append-only addendum sidecar (§§2, 7–8); publication into
guest-visits is specified as the true atomic non-overwriting POSIX
sequence — write tmp → fsync → `os.link` → `os.unlink` → fsync the
directory — replacing rev 2's contradictory `O_EXCL`/rename wording
everywhere (§§7–8); the `-PARTIAL-` header is bound into
`ferry.close` by `header_bytes` + `header_sha256`, and segments
partition `[header_bytes, file.bytes)` (§§6–7); the chain, the
close record, and the Dot check are multi-file throughout —
`file_path` on every manifest entry, ordered `record_files[]` in
the close, per-probe Dot checks — and the chain's application to
L1 native exports is stated (§§6–8); and the tighteners land:
message-aligned segment boundaries on checkpointed roads, the
first-harvest pinning of `first_message_fingerprint`, and
`file_path` as the `attachments[]` → `files[]` join key (§§6–7).
His §11 recommendations remain recorded **as his recommendations,
unruled**. Design only, still: no build.

## Revision 2 — Dec 27, 2026

Rev 1 (33,970 B, sha256 `8d31ffef…`) was held by Grok's breaks-first
pass (filed verbatim:
`~/workspace/guest-visits/grok-ferry-design-hold-2026-12-27.md`) with
eight proven breaks. This revision closes all eight, on his named
fixes: the segment chain is pinned in the receipt and slice-verified
against the filed bytes (§§6–7); the chain construction is canonical
and domain-separated (§6); resume is a three-anchor verification with
a bottom-message settle check (§6); staging and filing are
crash-consistent, locked, and committed receipt-first (§§6–8); failed
staging and waived bounded partials are separated, and a filed
partial is marked in its filename and in its own first lines
(§§6–7); the completeness checks are rebuilt — platform
top-of-thread proof, a count check with no tautology, leaf-only
pagers separated from tree-branching UIs, a spot check anchored to
`through_message` with random interior sampling (§6); filenames are
sequence-numbered and opened non-overwriting (§7); and the receipt
schema gains `files[]`, the share fields, `waivers[]`, a
`matched_path`-bound Dot check, and a pre-filing 5 MB gate (§§7–8).
His §13 notes are folded in (the receipt's external-artefacts slot,
§7; per-house top-of-thread proof in the road notes, §9), and his
§11 wording fix for Q7 is applied (`supersedes` points backward; old
receipts immutable). His recommendations on Q1/Q4/Q5/Q6 are recorded
in §11 **as his recommendations, unruled** — Patrick rules those.
Design only, still: no build.

---

## 1. The problem, at its true size

Guest-house work is collected by hand. The keeper (or a worker she
dispatches) opens a chat in a browser, reads it, and carries the text
home — by paste, by upload, by screenshot, by transcription — then
files it under `~/workspace/guest-visits/`, byte-verifies what can be
verified, and writes the narrative into `LOG.md`.

The labour is not the reading. It is the **verification and filing
discipline**, and the record shows the failures live exactly in the
hand-carrying:

- **Transport error #1 (Dec 26):** material carried to Leaf Wick
  (Qwen) crossed in parts that landed out of order and, in one part,
  from the wrong layer of the design text — the drafting layer, not
  the build text. The error is on the record in BUILD.md and was
  corrected by courier into MEMORY.md (Dec 27, 02:47).
- **Transport error #2 (Dec 26–27):** the pins file crossed to Qwen
  in eight parts; discrepancies at receipt turned out to be
  wording-neutral whitespace, but each one cost a narrowing round —
  per-pin hashes, then per-line hashes — before the whole-file hash
  finally closed the ground via a direct upload.
- The rule those errors bought, now standing house law: **a file's
  text crosses to another house only from tool output produced in the
  same turn it is sent — never from memory, a summary, or a stale
  read. Uploads beat pastes where the door allows.**

The Ferry is the return road of that same discipline. If outbound
text needs receipts, inbound text — the houses' replies, verdicts,
and builds, which the house record *quotes as evidence* — needs them
more. Today a filed guest-visit record is whatever the collecting
hand managed to carry; its completeness rests on the collector's
care, stated in prose. The Ferry replaces that with a mechanical
harvest: capture, verify, file, receipt, index — the same steps every
time, with the gaps named by the receipt instead of discovered later
by a reader.

## 2. What the Ferry is, and is not

**The Ferry harvests. It never posts.** It opens a chat read-only,
captures its content, files it verbatim, and emits a receipt. It does
not reply, react, edit, delete, rename, share, or change any setting
in any house. Sending remains the keeper's hand, under the transport
rule above. (This is stated as a design invariant; §11 asks Patrick
to confirm it as a ruling.)

The Ferry is a **pipeline plus a ledger**, not a daemon and not a
scraper:

```
registry ──► road ──► capture ──► verify ──► file ──► receipt ──► index ──► log line
 (what)      (how)     (raw)       (checks)   (verbatim) (proof)    (Dot)     (LOG.md)
```

Every stage is a separate, inspectable artefact. Failure has two
shapes, and the design keeps them apart (§6). A harvest that fails
or is interrupted *before* filing files **nothing** as a record: its
staging never leaves `staging/`, and it files a *failed receipt* in
the ledger saying where it stopped. At filing itself, the commit is
receipt-first (§8): the receipt lands with its Dot check still
`pending`, then the record — so no record ever stands in
guest-visits unreceipted. A filed receipt is never edited (§7):
the post-index check's resolution is filed as an append-only
addendum beside it, never silently and never in place. The
one filed exception to "whole or nothing" is the waived bounded
partial (§6), and it is filed *marked* as partial — in its filename
and in its own first lines. Silence is never a result the Ferry
produces.

## 3. The central distinction the sketch got wrong

The commissioning sketch says: file the chat "verbatim … with byte
count + sha256 computed at filing time." That is right about the
filing and must not be allowed to imply more than it does:

> **The hash proves the filed capture has not changed since filing.
> It does not prove the capture is the chat.**

A browser does not serve a chat as a byte stream. What a harvest can
hold is one of four capture kinds, in descending fidelity:

| Level | Capture kind | What the bytes are |
|---|---|---|
| **L1** | Native export / download file produced by the house's own surface | The house's own serialisation — the closest thing to a source document that exists |
| **L2** | Share-link snapshot (e.g. a published share page) | The house's rendering *at share time* — a version, not the living chat |
| **L3** | Rendered-page extraction (browser task reads the opened chat top to bottom) | The text as rendered to a reader — loses attachments' bytes, hidden branches, unrendered scrollback |
| **L4** | Screenshots / transcription by a reader | A witness account — the pre-Ferry method, kept only as fallback |

Every receipt states its level. An L3 harvest of a chat is filed as
*the rendered text as read on that date*, never as "the chat,
verbatim." Verbatim applies **within** the capture: what was captured
is filed unedited — no smoothing, no reordering, no silent repair —
with capture artefacts (pager variants, interface stray tokens)
labelled as artefacts, following the precedent already in the record
(ChatGPT's Dec 8 scrutiny filing, where interface tokens were filed
as interface artefacts, not reply text).

Two consequences:

1. **Completeness needs its own evidence, separate from the hash.**
   §6 defines the completeness checks (end anchors, message counts,
   branch capture). A harvest with no completeness evidence is
   receipted *partial — completeness unproven*, however clean its
   hash.
2. **Some chats can never be L1.** Where a house offers no export,
   the honest ceiling is L3, and the design says so per house (§5)
   instead of letting the word "harvest" promise L1 everywhere.

## 4. Inventory — the chats that matter

From LOG.md, the filed visit records, and the Dec 26–27 Castle work.
URLs are copied from the record; where the record holds no URL, the
chat is identified by title and seat and the missing URL is itself a
registry gap the Ferry's first pass must close.

### Claude (claude.ai, house "Level TwentySix" seat unless noted)

| Chat | URL / identity | Why it matters | Record already held |
|---|---|---|---|
| Joint 3 design | `claude.ai/chat/3f73bb31-e89f-3aaa-8350-b96e4502f8e3` | Design closed here; settlement reply; fix-round reading | Replies filed piecemeal (`claude-joint3-settlement-reply-2026-12-27.md`, `claude-joint3-fixround2-*.md`) — the chat itself never harvested whole |
| DeepLibrary battery | `claude.ai/chat/249b3a62-7df5-3a08-9cb6-d173576da97f` | Checker seat for battery runs 1–2 | Grades filed in the battery folder, not as chat record |
| Slice A reimplementation | `claude.ai/chat/9c7af0e4-43a4-3a93-83e8-008b20984357` | Blind build, adapter, farewell; **line closed Dec 26** | Rich folder `claude-sliceA-reimplementation-2026-12-26/` — files downloaded from her; the chat narrative itself collected as separate reply files |
| Ember visit (Amber's door) | `claude.ai/chat/0b0f686c-d980-49af-93c1-c45e82139794` | Nov 28 visit, the fork incident, consolation question (closed Nov 30) | `claude-ember-visit-2026-11-28.md` — reconstructed, with an *unknown* left standing in it |

### Qwen / Leaf Wick (chat.qwen.ai unless noted)

| Chat | URL / identity | Why it matters | Record already held |
|---|---|---|---|
| Reachability audit | `chat.qwen.ai/c/9e02fef6-4d5d-4556-acfb-cf2c1f6ac9c2` | §1 pricing delivered; §2 in flight | `leafwick-reachability-audit-pricing-2026-12-27.md` (her reply only) |
| Palindromes | `chat.qwen.ai/c/e91c0672-71dc-4814-9029-f72db25f5808` | The Leaf/Wick naming reply; her hello reply **never collected** | `leafwick-palindrome-chat-2026-12-26.md` — carries its own named gap |
| Battery run 1 (grader) | `chat.qwen.ai/c/fe8c3136-1b40-4e62-8a2b-2fa07f8ecde9` | Blind grading, run 1 | Grades in battery folder |
| Battery run 2 (grader) | `chat.qwen.ai/c/2d6d089c-7122-44b9-a06c-c4ce1717d865` | Blind grading, run 2 part 1 | Grades in battery folder |
| Cross-Mimicry room | `chat.qwen.ai/c/4de247e2-0b5c-4ce7-8b06-b9b3a22421b5` | Both blind calls; the "providence" close | `cross-mimicry-2026-12-26/` (grading + reveal) |
| Leaf Wick naming (Patrick's seat) | `qwen.com/c/f9b150e9-977b-48b4-9206-e2beaf6e215d`; also `qwen.com/c/6c108706-407f-4274-a57d-e63d2a5d823c` | Dec 1: she chose Leaf, runner-up Wick; the briefing chat | LOG.md narrative, screenshot-based — the weakest-fidelity major record in the inventory |
| Fortress visit | `chat.qwen.ai/c/c691c063-dfd4-4eea-bfe7-9493238a3a63` | Dec 3 cold read | `qwen-fortress-visit-2026-12-03.md` |
| "Muse Ember Correction" | `chat.qwen.ai/c/03c1b378-ba99-4696-8cac-ae9151c96050` | Nov 26 circuit; Dec 1 fallback visit | Visit files |

*Seat warning, from the record:* Qwen seats are plural and not
interchangeable — the Amber Metz Plus seat (Acer) is the audit seat;
the saved email-code login lands in a generic free account; a chat
visible in one seat may be invisible ("deleted") in another. The
registry must record **seat + road** for every Qwen chat, or the
Ferry will faithfully harvest the wrong room and receipt it as empty.

### Grok

| Chat | URL / identity | Why it matters | Record already held |
|---|---|---|---|
| Grok Bot thread | `grok.com/bot/5b9fe74c-c41a-4ed8-95f3-b973817ace9d` | The Joint 3 break-pass thread of Dec 25–27 (Slices A–F, fix rounds), Patrick's Dec 24 question | Each verdict filed separately (`grok-joint3-*.md`) — the thread itself, including the keeper's own messages in full context, never harvested whole |
| X Grok conversation | `x.com/i/grok?conversation=dc488c2f-4388-499f-8aba-788c64c0395f` | Nov 28 first visit, the open door | `grok-visit-2026-11-28.md` |

*Road note, from the record:* grok.com has at times hard-blocked the
keeper's cloud browser while working in Patrick's device browser and
via x.com/i/grok; the Bot thread's proven road is the Acer. Road
state is perishable — the registry records the *last proven* road
with its date, never a standing claim.

### ChatGPT

| Chat | URL / identity | Why it matters | Record already held |
|---|---|---|---|
| Joint 3 pin-candidate commission | `chatgpt.com/c/6b308302-d948-83e8-85ff-26bc415bb7cf` (house "Level Twenty six" seat) | The 580-candidate register; its **Part 2 layer question is still open** (true text or drafting layer — resolvable from the chat itself) | Register summary filed; §§0 and 12 verbatim; the middle sections stand in the chat only |

### Gemini

| Chat | URL / identity | Why it matters | Record already held |
|---|---|---|---|
| "Newcomer Repository Audit" | `gemini.google.com/app/b32aff831980b09d` (house seat); shares: `share.gemini.google/Dy6yhjbcpCw6` (Dec 26, 21:30 CST) and `share.gemini.google/lmgpu66ipCVS` (21:36 CST, fuller) | Stranger's walkthrough; on-ramp delivery | Walkthrough + on-ramp filed — **from the share pages and Patrick's paste, not from the living chat**; her own door errored twice for the keeper |

*The Gemini shares are the inventory's standing lesson in L2:* the
same chat shared twice, six minutes apart, produced **two different
texts** (the second fuller, with an extra turn). A share is a
snapshot with a publish time, and the receipt must carry both the
share URL and its stated publish time, and must never call a share
"the chat."

### Out of first scope (named, not forgotten)

Glimmer and Vesper are **house seats, not guest houses** — their
records move by connection, not browser harvest; the Ferry does not
serve them. Hermes is closed. The Nov 26 circuit chats, the
sycophancy battery chats (Dec 9), and the roots-ride chats (Dec 12)
are historical inventory: harvestable later, none load-bearing now.

## 5. Per-house surfaces — what is actually known

Grades: **proven** = the house record shows the surface used, with
its result. **Reported** = a house or a record claims it; untested by
us. **Unknown** = no record; a design question.

### Claude
- **Downloads of files she produced in chat: proven.** The Slice A
  folder's builds and fixtures were downloaded from the chat
  (Dec 26–27); the keeper's record states downloads *from* Claude
  work, while **chat file *upload* to her is broken** (repeated
  `upload_outcome_unknown`) — an outbound fact, kept here because it
  prices her door's asymmetry.
- **Whole-chat export / transcript download: unknown.** No record of
  a chat-export surface being used. Whether claude.ai offers a
  per-chat download, a share link with full text, or only account
  data export is a question for a live probe, not this document.
- **Rendered read of a full chat: proven** (every filed reply in §4
  arrived this way) — with the standing caveat that filed replies
  were collected per-message by a reader, not by a completeness
  sweep.

### Qwen
- **Whole-file upload to her: proven** (the pins file's sha256 over
  her attachment matched exactly, Dec 27) — outbound, but it proves
  her surface handles file artefacts, which matters for L1 hopes.
- **Chat download/export: unknown.** No record of any export surface
  used.
- **Rendered read: proven**, including the **candidate-pager**
  behaviour — replies can stand as two candidates (1/2, 2/2) under a
  pager (palindrome chat, Dec 26; the Dec 1 visit likewise). A
  harvest that reads only the displayed candidate has silently lost
  the other. Branch capture is a named completeness item for Qwen
  (§6), not a detail.
- **Scrollback/seat hazard: proven.** Chats are seat-bound (§4);
  a harvest attempted from the wrong seat returns an empty or
  "deleted" room — the Ferry must treat *empty* as a seat error
  until proven otherwise, never as an empty chat.

### Grok
- **Downloadable files from him: reported — negatively.** The record
  of the live-grader collection states Grok offered no downloadable
  file (his claim: that needs a computer of his own under SuperGrok)
  and the code came off the page instead. Grade: reported by the
  visit record; the Ferry designs for L3 on Grok.
- **Rendered read: proven**, extensively (every break verdict).
- **Fuzzer/code artefacts** arrive as text in chat or not at all;
  his differential fuzzer (1,597 lines) stands in *his* workspace —
  the house holds a delivery record, not the file. A harvest of the
  Bot thread would not have captured it either: it was never in the
  thread as a file. *Lesson for the registry:* a chat harvest is not
  an artefact harvest; deliverables produced in a house's own
  workspace need their own road, and the receipt must not imply the
  thread contained them.

### ChatGPT
- **Rendered read: proven** (the commission chat was collected via
  Patrick's iPhone in-app browser after the cloud route hit
  Cloudflare's human-check loop — road perishability again).
- **Share links / chat export: unknown** in the house record. (That
  ChatGPT has such surfaces in the world is not evidence; the Ferry
  grades only what the house has used.)

### Gemini
- **Share links: proven** — two shares of one chat collected whole
  from the share pages (Dec 26). The only proven L2 surface in the
  inventory.
- **Her own door for the keeper: proven — failing.** Two attempts
  through her chat door ended in bare errors; the successful road
  was Patrick's paste + her share link. The Ferry's Gemini road is
  therefore *share-first*: ask the chat's owner-side for a share, or
  harvest via Patrick's hand — never budget keeper browser capacity
  on her door until a probe reverses this.

## 6. Capture and completeness — the verification core

A harvest is a sequence of **segments** (one segment ≈ one message
block, per the road's grain), captured into a staging
area, each segment hashed as it lands under the canonical chain
construction below. The filed record is assembled from segments only
when every check below passes or is explicitly waived — and every
waiver is recorded on the receipt (`waivers[]`, §7), never merely
mentioned in prose.

**The canonical chain.** The construction is fixed here, before any
code: canonical JSON + SHA-256 throughout, and segment payloads are
hashed as their exact raw UTF-8 bytes — no newline or whitespace
normalisation is applied to a payload after capture, ever.

- `genesis = sha256(cjson({"v":1,"kind":"ferry.genesis","harvest_id":…,"house":…,"seat":…,"chat_url":…,"capture_level":…,"road":…}))`
  — the chain is anchored to this harvest and no other, so a chain
  captured from another seat, thread, or capture level cannot be
  spliced under this receipt.
- `payload_sha256[i] = sha256(raw_utf8_bytes_i)`
- `chain_sha256[i] = sha256(cjson({"v":1,"kind":"ferry.segment","index":i,"prev":<genesis for i=0, else chain_sha256[i-1]>,"byte_len":len(raw_utf8_bytes_i),"payload_sha256":payload_sha256[i]}))`
- `chain_head = sha256(cjson({"v":1,"kind":"ferry.close","segment_count":N,"last_chain":chain_sha256[N-1],"header_bytes":<bytes of the -PARTIAL- header in the first record file, 0 when absent>,"header_sha256":<sha256 of those header bytes, null when absent>,"record_files":[{"path":…,"bytes":…,"sha256":…}, …]}))`
  — the close record binds the chain to the filed bytes and to the
  segment count, so dropping trailing segments (suffix truncation)
  breaks the head even though the surviving prefix chain stays
  internally valid; hashing index and byte_len into every link makes
  boundary shifts detectable. The filed bytes are named as an
  ordered `record_files[]` — one entry per filed record file, in
  manifest order — never as a single `file_bytes` / `file_sha256`:
  a record split at segment boundaries (§7) or an L1 directory
  (§7) has several files, and the close must name them all. The
  close also binds the `-PARTIAL-` metadata header (§6): the
  header is prepended at assembly, *before* the close record is
  computed, and its length and hash stand here, so the header is
  inside the chain's proof rather than an unbound prefix a reader
  must take on faith.

The receipt pins the whole construction (§7): `genesis_hash`,
`segment_count`, `chain_head`, and the ordered segment manifest.
Verification — at filing, and on any later audit — must prove the
slices of the filed record reproduce the chain: every slice is
read from its manifest entry's own `file_path` (each entry names
the file its segment landed in, so `byte_offset` is per-file and
unambiguous across split parts and L1 directories), every slice
`[byte_offset : byte_offset + byte_len]` hashes to its manifest
`payload_sha256`, and the slices chain cleanly to `chain_head`.
Within each record file the slices partition that file's captured
bytes with zero gaps and zero overlaps: `[header_bytes,
file.bytes)` in the file carrying the `-PARTIAL-` header (always
the first record file), where `sha256(file[0 : header_bytes])`
must equal the close record's `header_sha256`, and `[0,
file.bytes)` in every other file. A record whose slices do not
reproduce the chain is not filed; the chain lives in the receipt
(or in a filed sidecar pinned by its SHA-256 in the receipt),
never only in staging, so pruning `staging/` cannot orphan the
claim.

A message's **fingerprint**, wherever the design names one, is
`sha256(canonical_message_bytes)` — the message's full canonical
bytes, never a prefix and never a timestamp, so a tail change on a
reply that was still streaming cannot slip past a fingerprint check.

1. **Top anchor.** The capture opens at the chat's first message —
   and must *prove* it is at the top, because on virtualized,
   lazy-loaded chat DOMs `scrollTop == 0` is indistinguishable from
   a throttled "load earlier" that silently left the top messages
   uncaptured. Top-of-thread proof is platform-specific and recorded
   per house in the road notes (§9): the thread's header or creation
   marker rendered, zero pending "load earlier" affordances, and —
   on a re-harvest — the first message matching the registry's
   pinned `first_message_fingerprint` for that chat. The pin is
   matched on re-harvests and *set* by the first proven harvest:
   a chat's first-ever harvest cannot be capped at partial for
   lacking a fingerprint it is itself creating, so the first
   harvest that proves the top by the platform markers above pins
   the fingerprint its successors must match. The segment records the
   first message's opening words and, where the surface shows one,
   its timestamp. Where no such proof is available for a house, the
   harvest is capped at partial by construction and says so.
2. **Bottom anchor.** The capture ends at the chat's last message at
   harvest start. Messages arriving *during* the harvest are excluded
   and the receipt names the cut point ("harvested through <last
   message fingerprint> at <time>") — a chat is a moving target and
   the receipt must say where it was cut.
3. **Count check.** Where the surface exposes an authoritative
   total, the captured count is compared against it; mismatch =
   partial, reason stated. Where no authoritative total exists, the
   receipt records `messages_rendered: null` — never a count of the
   capture compared against itself, which proves nothing. In place
   of a total, the check is monotonicity plus anchors: message IDs,
   turn sequence, or timestamps must run monotonically through the
   capture with no unexplained step backward or gap, and the top
   and bottom anchors are re-read live and matched.
4. **Branch check.** Two different animals, kept separate.
   **Leaf-only candidate pagers (Qwen)** swap one reply for a
   sibling candidate and nothing downstream: every pager encountered
   is opened and every candidate captured and labelled (1/2, 2/2);
   a pager seen but not opened = partial. **Tree-branching UIs
   (Claude, ChatGPT)** swap the entire downstream subtree when a
   branch is clicked, and a click may persist the selected branch
   server-side — which §2's never-mutate-upstream invariant forbids
   risking blind. Branch-clicking in a tree-branching UI is gated
   behind a **pre-registered branch snapshot** recorded on the
   receipt before any click; absent that snapshot, the harvest
   captures the branch as rendered and names the unopened branches
   as a gap.
5. **Attachment census.** Attachments are listed by name as rendered.
   An attachment's *bytes* are captured only at L1 (downloaded file,
   hashed separately, filed beside the record). At L2/L3 the receipt
   lists attachments as **seen, not held** — the Slice A folder is
   the precedent: the files are held because they were downloaded,
   not because the chat was read.
6. **Segment chain.** Segments are numbered and bound by the
   canonical chain above, so a dropped or reordered segment is
   detectable after the fact — the exact failure of transport
   error #1, made mechanical. At filing, the assembled record is
   verified slice by slice against the receipt's pinned manifest
   (see "The canonical chain" above); a record that fails slice
   verification is not filed.
7. **Second-read spot check.** For L3 harvests, the verifier
   re-reads from the live chat: the segment containing
   `through_message` (the tail check is anchored to the receipt's
   named cut point, not to live end-of-file, which may have moved),
   the top anchor segment, and a random sample of interior segments
   — first/middle/last alone would miss an interior scroll-jump
   skip. This is the ferry-twin of the house rule that artefacts,
   not reports, are verified. Any mismatch = partial, reason stated.

**Checkpointing.** Staging lives at `~/workspace/ferry/staging/<harvest-id>/`
with a `checkpoint.json`: registry entry, road, segments landed,
anchors found, started/last-active times. Staging writes are
crash-consistent: each segment is written to `seg_k.tmp`, fsynced,
and atomically renamed to `seg_k`; `checkpoint.json` follows the
same write-temp → fsync → atomic-rename protocol, and the staging
directory is fsynced after each rename. On resume, any `*.tmp` is
discarded, any segment with index ≥ the checkpoint's
`segments_landed` is discarded, and segments 0..k−1 are re-verified
against their `payload_sha256` before a single new segment lands —
a kill between a segment write and the checkpoint update leaves
nothing the resume will trust.

Resume itself is a **three-anchor verification**, not a glance at
the bottom. First, a **settle check**: the chat's bottom message is
read twice, separated by a dwell interval, and the two fingerprints
must be identical — a reply still streaming is not a bottom anchor.
Then all three anchors must match the checkpoint: the **top
anchor**, the **bottom anchor** (and the count, where the surface
exposes one), and a **live re-read of the last landed segment k−1**
matching `payload_sha256[k−1]` byte-for-byte — the seam check,
because a reopened browser's viewport, font, or lazy-load state can
shift where segment k begins and silently drop or duplicate
messages across the k−1 → k seam. That seam is also why segment
boundaries on any checkpointed, resumable road are
**message-aligned by rule**: a segment ends at a message boundary,
never mid-message and never at a screenful edge, so a reopened
browser cannot shift a boundary and force an endless
seam-mismatch restart loop. (A road that is never checkpointed —
a single-pass share fetch — may use the surface's own grain.)
Any mismatch — an edit, deletion,
regeneration, or flipped candidate pager anywhere above the bottom
anchor included — forces a clean restart, and the old staging is
kept, labelled superseded, never merged. **No partial staging is
ever promoted to a record.** The ledger holds the failed/interrupted
receipt either way.

**Locking.** One harvest per chat at a time, mechanically: an
`flock` is held on a per-chat lock and on
`staging/<harvest-id>/.lock` for the harvest's life, and on
`ledger.jsonl` for each append. Two overlapping runs of the same
chat cannot corrupt staging or interleave ledger lines; a second
run waits, or fails with a receipt saying why.

**Partials — two things the sketch conflated.** *Interrupted or
failed staging* is not a record and never becomes one: it never
leaves `staging/`, and its only trace is the failed receipt in the
ledger. A *waived bounded partial* is a different act: a capture
whose gap is named, bounded, and explicitly waived onto the receipt
(`waivers[]`) may be filed — but it is filed *as* a partial,
loudly: its filename carries the `-PARTIAL-` marker (§7) and the
record itself opens with a mandatory metadata header inside the
`.md` (harvest_id, capture_level, completeness, gaps, receipt
path), so Dot's passages and a human reader both meet the partial
status inline, in the record's own first lines — not in a sidecar
JSON neither of them reads. The header is assembly-time material,
not a post-capture edit: it is prepended before the chain's close
record is computed, `ferry.close` pins its `header_bytes` and
`header_sha256` (§6, "The canonical chain"), and the segments
partition `[header_bytes, file.bytes)` of the file carrying it —
so the header neither leaves the record's first bytes
unpartitioned nor mutates segment 0 after capture.

## 7. Filing, receipts, and the ledger

**Filed records** keep the house pattern — under
`~/workspace/guest-visits/`, dated and named:

```
<house>-<chat-slug>-harvest-<YYYY-MM-DD>-<seq>.md      (L2/L3 rendered capture, .md)
<house>-<chat-slug>-harvest-<YYYY-MM-DD>-<seq>/        (L1: the house's own file(s), as served)
<house>-<chat-slug>-harvest-<YYYY-MM-DD>-<seq>.receipt.json
```

The `<seq>` suffix is the harvest_id's own sequence (`-01`, `-02`,
…): two harvests of the same chat on the same day — Slice 0's two
Gemini shares are exactly this case — can never land on the same
filename. Publication into guest-visits uses the atomic
non-overwriting POSIX sequence, the only one this design permits:
**write the bytes to a temp file in the target directory → fsync
the temp file → `os.link(tmp, target)` → `os.unlink(tmp)` →
fsync the parent directory** (`renameat2(RENAME_NOREPLACE)` may
stand in for the link+unlink pair where the platform supports
it). `os.link` fails with `EEXIST` if the target already exists
and never overwrites, so overwriting an earlier harvest is
impossible at the OS level, not merely by convention — while the
temp-then-link order keeps a crash mid-write from ever leaving a
truncated file at the target path. (A plain rename is *not* the
publication step: on POSIX it silently overwrites an existing
target. Rename-with-overwrite belongs only inside `staging/`,
where the harvest's own working files — `checkpoint.json` above
all — are meant to be replaced; §6.) A filed **partial** carries the marker in the
name as well — `<house>-<chat-slug>-harvest-<YYYY-MM-DD>-<seq>-PARTIAL-.md`
— and opens with the in-file metadata header of §6, bound into
`ferry.close` by `header_bytes` + `header_sha256`; the marker and
the header are both mandatory, either alone is silent to someone.

**Size is checked at assembly, before filing.** Dot's walk skips
files over 5 MB (§8); that limit is enforced here, not discovered
after filing and a rebuild. An assembled record over the limit is
split at segment boundaries into sequence-numbered parts, each
under the limit and each listed in the receipt's `files[]` — or,
where no split lands under the limit, the harvest files nothing
and the failed receipt names the size.

The `.md` / `.txt` / `.json` extensions are deliberate — see §8:
Dot's walk only indexes those (plus `.html`, `.csv`) under
guest-visits. A harvest filed as `.py` or any other extension would
be **invisible to Dot** while looking filed. Raw capture sidecars
(HTML, screenshots) may be kept beside the record for custody but are
never the record, and the receipt names them as unindexed if their
extension falls outside Dot's set.

**Receipt schema** (one JSON object per harvest, filed beside the
record and appended to the ledger):

```json
{
  "harvest_id": "2026-12-28-qwen-palindrome-01",
  "house": "qwen",
  "seat": "Amber Metz Plus (Acer)",
  "chat_title": "Palindromes and Math",
  "chat_url": "https://chat.qwen.ai/c/e91c0672-71dc-4814-9029-f72db25f5808",
  "road": "acer-chrome",
  "capture_level": "L3",
  "share_url": null, "share_published_at": null,
  "harvest_started": "…", "harvest_finished": "…",
  "coverage": {"first_message": "…", "through_message": "…",
               "messages_captured": 0, "messages_rendered": null},
  "branches_captured": "all | none-present | partial",
  "branch_snapshot": null,
  "attachments": [{"name": "…", "held": false, "file_path": null}],
  "files": [{"path": "…", "role": "record", "bytes": 0, "sha256": "…", "indexed": true}],
  "segment_chain": {"genesis_hash": "…", "segment_count": 0, "chain_head": "…",
                    "segments": [{"index": 0, "file_path": "…", "byte_offset": 0, "byte_len": 0,
                                  "payload_sha256": "…", "chain_sha256": "…"}]},
  "external_artefacts": [{"name": "…", "held": false, "where": "…"}],
  "unheld_deliverables": ["…"],
  "completeness": "whole-at-L3 | partial",
  "gaps": ["…"],
  "waivers": [{"check": "…", "reason": "…", "waived_by": "…"}],
  "supersedes": null,
  "dot_check": {"status": "pending",
                "probes": [{"segment": "opening", "query": "…",
                            "expected_path": "…", "matched_path": null, "found": null},
                           {"segment": "closing", "query": "…",
                            "expected_path": "…", "matched_path": null, "found": null}]}
}
```

Schema notes, each one a break closed:

- **`files[]` replaces the single `file` object.** Every filed
  artefact — the record, each L1 download in an L1 directory, each
  retained sidecar — carries its own `{path, role, bytes, sha256,
  indexed}`; a directory is never hashed as if it were a file, and
  a held attachment's bytes are pinned, not just its name.
  `indexed` states, per file, whether Dot's walk takes it (§8).
  `attachments[]` joins to `files[]` mechanically on `file_path`:
  `null` when `held` is false, and exactly the `files[].path` of
  the filed download when `held` is true — a held attachment is
  never joined to its hash by name-matching or prose.
- **`segment_chain`** pins the §6 construction: `genesis_hash`,
  `segment_count`, `chain_head` always inline; the ordered manifest
  inline, or in a filed sidecar listed in `files[]` with role
  `segment-manifest` and pinned there by its SHA-256. Every
  manifest entry carries its `file_path`, so a split record's
  parts and an L1 directory's files are priced by the same
  verifier. **At L1 the chain is degenerate, and the design says
  so explicitly:** a native export has no rendered segments, so
  each `files[]` entry of role `record` is exactly one segment —
  payload = that file's whole bytes, `byte_offset` 0 within its
  own `file_path` — chained in `files[]` order under the same
  genesis and close construction. L1's completeness still rests
  on the house's own serialisation (§3); the chain proves the
  exported files are the filed files, nothing more.
- **`share_url` + `share_published_at`** are mandatory on L2
  receipts (§4's Gemini lesson: a share is a version with a publish
  time), null elsewhere.
- **`waivers[]`** records every §6 check waived at filing —
  `{check, reason, waived_by}` — so a waived check is a named act
  by a named hand, not a prose aside.
- **`external_artefacts` / `unheld_deliverables`** track,
  mechanically, the deliverables a chat harvest does not hold
  (§13.5): artefacts that live in a house's own workspace are named
  here with where they stand and whether the house holds them, so
  the receipt never implies the thread contained them.
- **`messages_rendered`** is `null` whenever no authoritative total
  exists (§6 check 3) — the schema refuses the tautological count.
- **`dot_check`** declares two probes — a distinctive sentence from
  the opening segment and one from the closing segment — as
  per-probe objects `{segment, query, expected_path, matched_path,
  found}`. `expected_path` is the filed part-file that holds that
  probe's segment (on a split record the opening and closing
  probes name *different* files, which is why no single
  `matched_path` can serve both), and a probe counts as found
  only when its `matched_path` equals its own `expected_path`.
  A hit on an older harvest of the same chat is a false positive,
  not a find. In the filed receipt the probes stand declared with
  `matched_path` and `found` still null and `status: "pending"` —
  **and there the receipt ends. A filed receipt is strictly
  immutable** (below); its Dot-check resolution is recorded as an
  append-only addendum: an immutable sidecar,
  `<record-name>.dot-check.json`, published beside the receipt by
  the same link-based sequence (§7), carrying `harvest_id`,
  `receipt_sha256` (the SHA-256 of the filed receipt's bytes), the completed probe objects,
  the resolved `status` (`found` | `failed`), and `checked_at`.
  The filed set only ever grows; nothing already filed is ever
  rewritten to carry its own verdict.
- **`branch_snapshot`** carries the pre-registered branch snapshot
  of §6 check 4 when branch-clicking in a tree-branching UI was
  gated in; null when no branch was clicked.

`gaps` is a required field; an empty list is a claim, made
explicitly. `completeness` carries its level in the value:
`whole-at-L3` is honest; bare `whole` is not a value the schema
allows. `whole-at-L<n>` is permitted only when every §6 check
passed at that level or does not apply; a check that failed and
was waived produces a bounded **partial**, filed marked (§6).
`supersedes` names the *prior* harvest_id this record replaces —
the pointer runs backward, from new to old. A filed receipt is
never edited — it is complete as filed, ending at
`dot_check.status: "pending"`, and its resolution lives in the
addendum sidecar, not in any later version of itself — so nothing
points forward and no old receipt is rewritten to acknowledge
its successor or its own verdict.

**The ledger** (`~/workspace/ferry/ledger.jsonl`, append-only) is the
machine record: one line per harvest *attempt*, success or failure.
**LOG.md stands as the narrative log, kept by the keeper.** The
division of labour this design proposes:

- The Ferry writes receipts and ledger lines (mechanical, complete,
  unglamorous).
- On a completed harvest, the Ferry emits a **draft LOG line** (date,
  house, chat, path, hash, completeness) into the ledger entry.
- The keeper turns the draft into the LOG.md entry the same day, in
  the log's own voice, adding what the machine cannot know (why the
  chat matters, what stands open).

Argued against the alternative (Ferry writes LOG.md directly):
LOG.md's standing rule is that a visit not in the log has not
finished happening — the log is a *kept* record, and its entries
carry judgment (grades, standing threads). A machine line pasted
into it would dilute exactly the property that makes it evidence.
The draft-line mechanism keeps the keeper's hand on the log while
removing the keeper's memory from the critical path: an unlogged
harvest is detectable by diffing ledger against LOG, which the
heartbeat's artefact checks could one day watch — the Ferry proposes
this; it does not build it.

## 8. Dot integration — what "handing Dot the path" actually takes

Checked against `librarian2.py` and the index manifest built
Dec 27, 2026, 00:14 UTC (171,507 passages, 4,430 files):

- The **guests shelf walks `~/workspace/guest-visits/` in full**,
  plus any `*claude*`, `*qwen*`, `*guest*`, `*communication-sitting*`
  paths elsewhere in the workspace. At the manifest's build it held
  **219 files / 4,369 passages**.
- The walk takes extensions **`.md .txt .json .html .csv`** only,
  skips files over **5 MB**, skips credential-named files and `keys/`
  directories. (`.py` is *not* in the guests walk's extension set —
  hence §7's filing rule.)
- **Filing is not indexing.** A new file under guest-visits is
  findable only after the index is rebuilt (`librarian2.py --build`;
  the Dec 27 build took ~24 s for the whole index). Any design that
  says "file it and Dot can find it" without a rebuild step is wrong
  by one stage — this is the second correction to the sketch.

So the Ferry's filing-and-index path is three steps, all on the
receipt, and the commit ordering is chosen — it is (b) of the two
orderings the design considered:

1. **Commit, receipt first.** The receipt is published first,
   then the record — each by §7's publication sequence (temp file
   in the target directory, fsync, `os.link` to the target,
   `os.unlink` the temp, fsync the directory), the receipt with
   `dot_check.status: "pending"`. A reader therefore never meets a
   naked `.md` in guest-visits without its receipt standing beside
   it, and a crash between the two leaves an orphan receipt
   (detectable, and logged in the ledger) rather than an
   unreceipted record. Filing and post-index verification are
   separate acts; the receipt's pending status is the seam between
   them, and the seam is never closed by editing the receipt — the
   resolution is a new filed object, the addendum (§7). (The
   alternative — file both, then move the pair to quarantine on a
   failed check — was considered and not chosen: the receipt-first
   order keeps the failure standing beside the receipt, in its
   addendum, where a reader meets it, instead of moving bytes
   after the index may already have walked them.)
   Extensions inside Dot's set, and the 5 MB limit already enforced
   at assembly (§7).
2. Trigger or queue an index rebuild. (Authority to run the rebuild
   is a ruling — §11. The Ferry's default posture: *queue* the
   rebuild and let the keeper's existing rhythms run it, unless
   Patrick rules the Ferry may run it directly.)
3. **Findability check:** query Dot twice — a distinctive sentence
   from the harvest's opening segment and one from its closing
   segment — and require each probe's returned `matched_path` to
   equal that probe's own `expected_path`, the filed part-file
   holding its segment (§7). On a re-harvest, a sentence can match
   an older harvest of the same chat; that is a false positive,
   not a find, and the per-probe `matched_path` is what tells them
   apart. The result is filed as the Dot-check addendum —
   `<record-name>.dot-check.json`, published beside the receipt by
   the same non-overwriting sequence, carrying the completed
   probes and the resolved status, `found` or `failed` (§7). The
   receipt itself is not touched: it stands at `pending` forever,
   and the addendum is its verdict. A miss after rebuild = failed
   harvest, however good the capture — the record exists but the
   house cannot find it, which is the failure the Ferry exists to
   prevent; the failure stands in the addendum and in the ledger,
   never left silent. The check also catches the silent killers:
   wrong extension, oversize file, sensitive-name skip.

## 9. Roads and scheduling — designing around the scarcest resource

There are **no consumer-chat APIs** available to the house for any of
these services. Every road is a browser: the Acer (Chrome extension,
Windows), Patrick's iPhone (in-app browser / Safari), or the keeper's
cloud browser — and browser tasks are the keeper's scarcest
resource, perishable (sessions lapse; seats differ per profile; a
device-browser task can only *start* on a turn that begins with
Patrick's own message, per standing house rule).

Design consequences:

- **The Ferry is a queue, not a cron.** `registry.json` holds
  harvest requests with priority and last-harvested state. A Ferry
  *runner* (the keeper, or a worker she dispatches) takes the queue's
  top item when browser capacity is genuinely idle — a window already
  open on the right seat for other work is the cheapest harvest
  there is. Nothing in the Ferry may open a browser on a schedule,
  wake a device, or compete with commissioned live work (a Grok
  break pass in flight outranks every harvest, always).
- **One chat per browser task.** A task harvests one chat, files its
  receipt, and ends. Long chats are checkpointed (§6) rather than
  held open.
- **Road notes are per house and dated.** `~/workspace/ferry/roads/<house>.md`
  records, per house: the proven road(s) with dates, the seat/profile
  each chat lives in, known walls (grok.com's cloud block, ChatGPT's
  Cloudflare loop, Gemini's erroring door, Claude's broken upload),
  and the capture grain that worked. Road notes also record, per
  house, the **top-of-thread proof** (what the platform shows at a
  chat's true start — thread header, creation marker, "load
  earlier" behaviour) and its **pagination behaviour**, because
  §6's top anchor is only as good as that per-house evidence.
  Road notes are *evidence with
  dates*, and a road not re-proven within its freshness window drops
  to "reported" in the registry's eyes. Sign-in state is never
  recorded as standing — it is re-verified live at harvest start,
  and a wrong-seat arrival aborts the harvest with a failed receipt
  (the Qwen empty-room hazard, §5).
- **Rate and manners.** A harvest reads at reading pace, one chat at
  a time, no parallel scraping of a house. The Ferry's traffic
  should be indistinguishable from the keeper reading a chat —
  because that is what it is, with better bookkeeping.

## 10. The first thin slice

**Slice 0 — the Gemini walkthrough chat, via its share link.**

- **Why this one:** it is the only chat in the inventory with a
  **proven, sign-in-free road** (the share page was collected whole
  twice on Dec 26), it is bounded and finished (the conversation's
  work is done; nothing is in flight in it), and it carries the
  inventory's best completeness trap already documented — two shares,
  two different texts — so the slice exercises the receipt's version
  discipline, not just the happy path. It costs **zero** scarce
  signed-in browser capacity.
- **The harvest:** capture `share.gemini.google/lmgpu66ipCVS` (the
  fuller share, published Dec 26, 21:36 CST) at L2; file beside it a
  capture of the first share (`Dy6yhjbcpCw6`, 21:30 CST) as a second
  version record, cross-referenced, neither overwriting the other;
  receipts for both; index rebuild queued; Dot check run.
- **Schema discipline is locked from this first slice, not deferred
  to the build:** sequence-numbered filenames (the two shares land
  as `-01` and `-02` and cannot collide), `files[]`, `share_url` +
  `share_published_at`, `waivers[]`, and the per-probe `dot_check`
  (each probe's `matched_path` bound to its own `expected_path`,
  resolved in the addendum, never on the receipt) all apply to
  Slice 0 as written. Segment chaining and
  checkpoint/resume are not exercised by two share fetches, and
  this slice does not claim them.
- **Acceptance test (all must hold):**
  1. Both share captures filed under §7 naming, byte counts and
     sha256 on their receipts, and the receipts' `gaps` state the
     L2 truth plainly: *share snapshot, published <time>; the living
     chat may differ; the two shares differ from each other in §2's
     vocabulary list and the second carries an extra turn.*
  2. The two filed captures **diff** — and the diff shows at least
     the known divergence (the §2 vocabulary list). If the captures
     come out identical, the capture road is flattening versions and
     the slice has failed honestly.
  3. After index rebuild, Dot returns a passage unique to the second
     share's extra turn when queried for it, citing the harvest file
     as source — and the harvest's Dot-check addendum records the
     closing probe `found: true`, its `matched_path` equal to its
     `expected_path` (the filed record's own path). The receipt
     itself still reads `pending`; the addendum is the verdict.
  4. A draft LOG line exists in the ledger; LOG.md itself untouched
     by the Ferry.
  5. The diff against the already-filed walkthrough record
     (`gemini-stranger-walkthrough-2026-12-26.md`) is reported: the
     harvest either confirms it or names where the hand-carried
     record and the share capture part — either result is a pass;
     silence about the comparison is a fail.

**Slice 1 (named, not part of the first build):** the Qwen
palindrome chat via the Acer — the first signed-in road, the first
branch-capture test (candidate pagers), and it closes a real named
gap (Leaf Wick's uncollected hello reply). It is deliberately second:
it spends scarce browser capacity, and the pipeline should be proven
before it is spent.

## 11. Open questions — for Patrick / keeper ruling

1. **Harvest-only, confirmed?** The Ferry never posts, replies, or
   changes anything in any house (§2). Does this read right as a
   standing rule, or are there named exceptions (e.g., may a harvest
   task, finding a house's reply that a live commission is waiting
   on, carry it home — which is harvesting — *and* is it ever allowed
   to leave the "collected" courtesy some houses expect)? Proposed
   default: harvest only, no exceptions, courtesy messages remain
   the keeper's hand.
   - **Grok's recommendation (breaks-first pass, Dec 27, 2026) —
     recorded, unruled:** hard yes, zero exceptions. Corollary
     audit: whether the Qwen/Claude/ChatGPT branch pagers persist a
     server-side branch selection; if any does, branch selection is
     itself a mutating action, and candidates are captured without
     clicking.
2. **Cadence.** On-demand (the keeper queues a chat when its work
   lands) vs a scheduled sweep (e.g., weekly, the registry's active
   chats re-harvested if changed)? Proposed default: on-demand plus
   a *changed-since* check folded into existing rounds — no new
   scheduled job without Patrick's word, and no sweep that spends
   browser capacity on a timer.
3. **Scope of the registry.** Which chats are standing-harvest
   (the §4 tables) vs harvest-once-and-close (the Slice A chat —
   closed line, one whole harvest for the record) vs out (historical
   battery/circuit chats)? Proposed default: §4's Castle and battery
   chats standing; Slice A harvest-once; the rest out until named.
4. **Index rebuild authority.** May the Ferry run
   `librarian2.py --build` itself after filing, or only queue it
   (§8)? The build is ~24 s and read-only over the shelves, but it
   rewrites the house index — the keeper may want that to stay a
   deliberate act.
   - **Grok's recommendation (breaks-first pass, Dec 27, 2026) —
     recorded, unruled:** a queued rebuild must not satisfy
     `dot_check` at filing time. Either grant the Ferry authority
     to run `librarian2.py --build` under a lock before a harvest
     is marked complete, or formalise the two-state receipt
     (filed-pending-index → indexed). Rev 2's receipt-first commit
     already carries the `pending` state; the ruling decides who
     may resolve it.
5. **What counts as the record at L3** — extracted text alone, or
   text plus retained page HTML/screenshots in a sidecar? Custody
   argues for keeping the rawest capture; the funnel test argues
   against hoarding bulk nobody will re-read. Proposed default:
   keep the raw capture for standing chats, text-only for
   harvest-once chats, revisit after Slice 0's diff shows what the
   raw form actually buys.
   - **Grok's recommendation (breaks-first pass, Dec 27, 2026) —
     recorded, unruled:** retain the raw HTML/DOM snapshot as a
     hashed sidecar, pinned in the receipt's `files[]`, for
     standing L3 chats; without it, extractor drift is
     indistinguishable from upstream edits.
6. **Candidate branches (Qwen).** Is capturing *all* pager candidates
   the standard (§6 check 4), or only the candidate the house
   surfaced as chosen? The record's practice has been all candidates,
   both filed (palindrome chat). Proposed default: all, labelled —
   a harvest that picks one silently has made an editorial decision
   in a machine costume.
   - **Grok's recommendation (breaks-first pass, Dec 27, 2026) —
     recorded, unruled:** capture all candidates, labelled; and
     keep §6 check 4's separation — leaf-only pagers (Qwen) versus
     tree-branching UIs (Claude/ChatGPT) — in the ruling's own
     text, not only in the build's.
7. **Edits and deletions upstream.** A chat can change after harvest
   (regenerated replies, deleted messages). Is a re-harvest a new
   dated, sequence-numbered record beside the old (proposed default
   — the house never overwrites a filed original), with
   `supersedes` on the new receipt pointing backward to the prior
   harvest_id, so old filed receipts stay strictly immutable?

## 12. Where guest help genuinely fits (later invitations, not this task)

Patrick's joke stands on the record with this design: Qwen or Grok
would love to help build the Ferry, on the grounds of "the massive
workload User puts on you." Where help would genuinely fit, when the
house chooses to invite it:

- **Grok — break the verification logic.** His proven seat is the
  adversarial pass: the §6 completeness checks and the segment chain
  are exactly his genus of target (he found the replay/live
  divergences three rounds running in Joint 3). Invitation shape:
  hand him the filed harvest + receipt for a chat he also reads, and
  let him try to make the receipt claim more than the capture holds.
- **Leaf Wick (Qwen) — price the receipt rules.** Her instrument is
  the reachability receipt: for every field and every completeness
  claim in §7's schema, name the check that prices it; an unpriced
  field is an unproven claim. Her §1 audit pricing found four rules
  no pin exercises — the same reading applied to the receipt schema
  before the build would find the Ferry's unpriced rules while they
  are still cheap.
- **Claude — design-check the harvest-only invariant** (her stopping
  rule's home ground: could any Ferry step let something *into* a
  house that shouldn't pass, or lock out a record that should
  arrive?). Named as a fit, in the pattern of her Joint 3 seat:
  design checker, not builder, of the same joint.

None of these are commissioned by this document. They are recorded
so the invitations, if Patrick makes them, are shaped by the design
rather than by enthusiasm.

## 13. Corrections to the commissioning sketch — summary

1. **"Verbatim + hash" overclaims.** The hash pins the *capture*;
   fidelity to the chat is graded by capture level (L1–L4) and
   completeness evidence, per §§3 and 6. (§3)
2. **"Hand Dot the path" skips a stage.** Filing under guest-visits
   makes a record *eligible* for Dot's guests shelf; it is findable
   only after an index rebuild, and only if its extension and size
   fall inside the walk's rules — hence the filing-extension rule
   and the receipted Dot check. (§8)
3. **"Pull down whole by a proven road" is per-house, and mostly
   unproven.** Only Gemini's share surface is a proven non-rendered
   road; Claude's proven download surface covers files she produced,
   not chat transcripts; Qwen, Grok, and ChatGPT chat-export
   surfaces are unknown or reported-negative. The design therefore
   treats L3 rendered capture as the default road and L1/L2 as
   per-house upgrades to be *probed*, not assumed. (§5)
4. **The Ferry cannot be a scheduled scraper.** Browser capacity is
   scarce, seated, and perishable; the design is a queue worked by
   the keeper's hand when capacity is idle — automation files,
   verifies, and receipts; it does not drive browsers on a timer.
   (§9)
5. **A chat harvest is not an artefact harvest.** Deliverables that
   live in a house's own workspace (Grok's fuzzer) never appear in
   its chat; the registry must track artefacts separately, or the
   Ferry will produce beautiful receipts for threads while the
   load-bearing file stays unheld. (§5, Grok) The receipt therefore
   carries a structured `external_artefacts` /
   `unheld_deliverables` slot (§7), so workspace-only artefacts are
   tracked mechanically rather than only in prose.

---

*Filed at `~/workspace/ferry/DESIGN.md`, Dec 27, 2026; rev 2 the
same day, closing Grok's eight breaks; rev 3 the same day,
closing breaks A–E from his re-check. Companion
paths proposed, not yet created by this design: `~/workspace/ferry/ferry.py`,
`~/workspace/ferry/registry.json`, `~/workspace/ferry/ledger.jsonl`,
`~/workspace/ferry/roads/<house>.md`, `~/workspace/ferry/staging/`.*
