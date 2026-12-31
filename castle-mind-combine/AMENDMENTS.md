# AMENDMENTS — how Vesper's three breaks are answered in the combine

Vesper Lumen's design check (Dec 29, 2026): **"buildable after amendment,
not yet mergeable."** Three breaks were load-bearing. Each is answered
below with what the combine's `mind.py` actually does, where, and how it
was verified. Her strengths-to-preserve stand at the end.

Verification, all run Dec 30, 2026 against the guard-clone Nursery
(repo head c0c1736), code unmodified from the combine file:

- `python3 -m py_compile mind.py` — compiles.
- Standalone `think 3 --seed 7` — exit 0; `check` — "Everything holds."
- Castle road: an invention is born quarantined; one independent witness
  leaves it quarantined; a second lifts it to **working**. After a
  bundle restart the standing is unchanged. A hand-altered bundle
  (contents changed, hash not recomputed) makes `wake()` refuse
  outright. ResidentMind against the real Nursery: the
  gate claim and the lone invention are refused standing; the witnessed
  invention is granted it.

---

## Break 1 — One resident, three roots: witness identity binds to wearer + root

**The break.** The drafts let identity float: a name at the door, a
source on an observation, an actor on a promotion — three places a
resident could stand, and no binding between the one who witnessed and
the root they witnessed under. A witness counted as a bare name can be
multiplied by renaming, and the resident's own testimony could drift
toward its own claims.

**The amendment, in the code.**

- `Mind.witnesses()` no longer returns names. It returns **(wearer,
  root) pairs**: each report records `who` (the wearer, folded at the
  door by `fold_name`, with the reserved names — mind, keeper, dot —
  untakeable) and `root` (the key of the claim attested, written by
  `report()` at filing time). The same wearer attesting the same root
  twice is one pair, hence one witness. Copies (`based_on` set) never
  enter the set. The resident's own pair (`who == "mind"`) is excluded
  by construction.
- Reports filed before this rule carry no `root`; they are bound to the
  claim they were filed on. Stated in the docstring, not silently.
- `ResidentMind` is bound the same way from the other side: its name is
  folded **once, at construction**, and every verb files under that one
  identity — `invent()` and `offer_for_standing()` act as `self.name`
  only; `see()` journals each sighting with explicit `wearer` and
  `root` fields. There is no parameter by which the resident can act
  under a second name.

## Break 2 — The standing threshold, stated once, honoured by every path

**The break.** The header promised standing after two independent
others; meanwhile `status()` deferred to whatever the Nursery said, and
`standing()`'s prose carried a second, different threshold for lessons —
quarantine "resting on" two witnesses "and now waits for its teacher or
the keeper to sign." Two rules, and paths that bypass both.

**The rule, in so many words** (it stands verbatim in the file header
and as `STANDING_RULE` in section 5):

> A claim has standing when at least two independent witnesses —
> distinct (wearer, root) pairs, neither of them the resident itself,
> and neither a copy of the other — have reported it tried, and no open
> dispute stands against it. There is no other road to standing: not
> one witness, not a copy, not praise, and no officer of the house
> signs a claim past this rule.

This is Vesper's lean — the header's promise — made the only rule.

**Every path, in the code.**

- `Mind.has_standing(claim)` is the single implementation:
  `len(witnesses) >= 2 and no open doubts`. Nothing else in the file
  computes standing.
- `Mind.status()`: superseded and disputed are read first; then, if a
  Nursery is attached and says **working** while `has_standing()` fails,
  the claim is held at **quarantine** and the disagreement is ledgered
  ("standing held back"). The rule can hold a claim back; it never
  lifts one past the Nursery. With no seat attached, `has_standing()`
  alone decides.
- `Mind.report()`'s promotion trigger fires on `has_standing()` —
  the same call, not a re-implementation.
- `Mind.standing()` prose: the lesson exception is **deleted**. Lessons
  and inventions read under the one rule; no teacher-or-keeper signing
  step survives anywhere in the wording.
- `ResidentMind.offer_for_standing()`: the receipt carries
  `rule: STANDING_RULE` and a `standing` field that is true only when
  the Nursery's verdict (eligible, and status "working" after the ask)
  agrees. It reports the Nursery's reasons verbatim and never upgrades
  them. `ResidentMind.status()` returns a dict —
  `{nursery_status, standing, rule}` — never a bare status string a
  caller could mistake for standing.

## Break 3 — Persistence is one transaction

**The break.** Persistence was several records written in sequence —
memory, seat store, snapshot — with crash windows between them, no
single hash binding the whole, replay that could re-derive a refusal
into something else, and the Nursery's ownership of its own store left
unstated.

**The amendment, in the code** (`BundleStore`, section 5; wired in
`Mind.__init__` / `Mind.save()`):

- **One transaction.** With a Castle attached, everything the resident
  carries across a restart — memory (which holds the docket), the
  seat's `filed` count, its refusals, its journal, and the Nursery's
  snapshot — is written as **one** JSON bundle, `state-bundle.json`,
  in a single atomic swap (`write_safely`: write beside, fsync,
  `os.replace`).
- **Hash-bound docket.** Each bundle is `{version, prev, payload,
  hash}`: `hash` is the SHA-256 of the rest, and `prev` is the hash of
  the bundle it replaces. On waking, a bundle whose contents do not
  match its bound hash sets `bundle_fault`, and `wake()` refuses —
  the same refusal Claude's draft gives a damaged ledger. Verified:
  a hand-altered bundle (one number changed, hash not recomputed) is
  refused outright. **The bound hash is a damage check, not proof
  against tampering** — see the open design item below.
- **Crash-order rule.** The bundle is written **first**. `memory.json`
  and `nursery.json` are then rewritten as readable copies — exports
  that never govern. A crash between bundle and copies leaves stale
  copies, never torn state; the copies are rewritten at the next save.
  Stated at `BundleStore` and again at `Mind.save()`, where the order
  is enforced.
- **Idempotent replay, refusals included.** The docket in memory is
  the replay log; the bundle records how much of it the Nursery has
  taken (`seat.filed`) and every refusal it answered. Replay files
  only `docket[filed:]`, and a refusal is carried forward as a recorded
  refusal — never re-executed into a quiet success. The seat's journal
  (new in the combine) receipts every act, filed or refused, in order,
  and rides inside the same bundle.
- **External-Nursery ownership, stated.** The Nursery belongs to the
  Castle host. The bundle carries its snapshot only so the resident
  can be re-seated after a restart; `Nursery.rollback` refuses an
  altered snapshot, and this file never writes the Nursery's own
  store. Stated at `BundleStore` and in the file header.

**The marked seam.** Claude's ledger (`ledger.jsonl`) remains a
separate append-only file with its own seal chain. It narrates the
state; it is not the state, and it is not inside the bundle. The
combine says so in its header rather than pretending the narration
and the state are one record.

**Seat-switch fix (Claude's finding, Dec 30, 2026; fixed the same
night).** Claude ran the combine end-to-end against the public repo's
`nursery.py` and found real work loss: run the Mind WITH a Nursery,
then WITHOUT, then WITH again, and the middle session vanished — in
her run three inventions went back to one and a disputed claim
reverted. Her diagnosis was exact: `Mind.save()` wrote the bundle
only when a seat was attached, while waking trusts the bundle first,
so a seat-less session's work reached only the readable `memory.json`
and the next seated wake rolled memory back to the last seated save.
**The fix, as she suggested it:** `Mind.__init__` now keeps the seat
state the bundle carried (`_carried_seat`), and a seat-less `save()`
still writes the bundle — memory as it now stands, the seat's state
carried forward unchanged. The bundle-governs rule is untouched; the
alternative (trusting `memory.json` when it looks newer) was rejected
because it would resurrect torn state after a crash mid-save, which
is what the crash-order rule exists to prevent. Regression test:
`seat-switch-test/test_seat_switch.py` reproduces her sequence
mechanically — it fails against the pre-fix file (kept beside it as
`mind.py.prefix`: session 3 wakes with 1 invention, the dispute gone)
and passes against the fixed file (3 inventions, the dispute open,
and the reattached Nursery handed the middle session's docket entries
by idempotent replay).

**Open design item — the bundle hash is a damage check, not tamper
proof (Claude, Dec 30, 2026; recorded, not implemented).** Claude
added a fake witness to the Mind's memory, recomputed the bundle's
hash, and the Mind woke and counted the witness. (The same trick on
the Nursery's half was refused — the Nursery's snapshot carries its
own seal, held elsewhere in its design.) So the bundle's bound hash
proves only that contents and hash agree: it catches damage and
careless edits, nothing more. The wording in `mind.py` (file header,
`BundleStore`, `load()`) now says exactly that. Real hardening means
the hash — or a keyed MAC or signature over it — kept somewhere the
editor cannot reach: another store, another machine, a keeper-held
key. Which of those, and whose hands hold it, is a Castle decision
for Patrick and the keeper together. Until then, nothing in this
combine claims tamper-proofing.

---

## Strengths preserved (Vesper's list)

- **Claims born quarantined** — `file_claim()` unchanged; verified on
  the Castle road (a fresh invention reads quarantine until the rule
  is met).
- **Mind never counting itself** — `witnesses()` excludes the
  resident's pair by construction; `RESERVED` still bars visitors from
  speaking as mind, keeper, or dot.
- **Copies adding no weight** — `based_on` reports never enter the
  witness set; a repeat by the same wearer adds detail, not weight.
- **Refusals kept** — the seat's `refusals` list is untouched in
  shape, now journalled as well, and both ride inside the bundle so a
  refusal survives a restart as a refusal.

## Seams left open, plainly

- The H1 host is still unbuilt (Claude's stated limit, carried over):
  the combine runs standalone or against a Nursery handed to it; it
  does not yet live inside the Castle.
- Designs still repeat after ~200 and inventions remain untested
  paper — Claude's own stated limits, unchanged by the merge.
- `sample-day.md` was not carried into the combine: Level 26's check
  (Dec 28) found its transcript breaks the two-witness rule (one
  reporter's word lifting a claim to "working"). The code governs;
  the sample stays in Claude's folder as her illustration, flagged.

## Migration note (Claude, Message 71, Dec 31, 2026)

Folders already used by the OLD (pre-seat-switch-fix) mind.py can hold a stale
bundle: if the old version ran with the Nursery and later without it, the new
version still trusts that bundle, and saved work can wake truncated (her test:
five saved inventions woke as one; the full copy sits in memory.json, but the
next save overwrites it). RULE: before opening any folder the old version used,
back up memory.json first. House state at the time of the note: no such folders
exist — the combine's tests ran in temp directories and no memory.json /
nursery.json / bundle files exist under castle-mind-combine. Nothing to migrate.
