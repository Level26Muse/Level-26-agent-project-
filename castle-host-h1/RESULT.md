# Castle Host H1 — build result

Built in the sandbox, 2026-12-31, to `DESIGN-HOST-H1.md` (Patrick's
commission, Dec 26, 2026). Nothing was deployed to the box.

## What was built

- **`host.py`** — the daemon, the client, and the CLI in one file
  (the paper names no module layout). It loads the Nursery library
  from `~/workspace/castle-nursery-v7/nursery.py` (override with
  `--nursery` or `CASTLE_HOST_NURSERY` is not implemented; the
  `--nursery` flag is) and drives it unchanged: one `Nursery` in
  memory, every call serialized through one lock in the one
  process, dispatch by `getattr` on the library's public verbs,
  unknown verbs refused. The §3 write discipline is implemented as
  written: apply in memory → journal append + fsync → snapshot to
  a temporary file in the state directory + fsync → verify the
  temp file (hash recomputed under the library's own construction
  **and** accepted by `rollback()` into a scratch Nursery with an
  identical resulting hash) → prior generation retained → atomic
  rename over the current snapshot → directory fsync → only then
  success. Any failure rolls the library back to the last verified
  snapshot and verifies its hash; an unverifiable rollback exits
  the daemon (code 3) rather than serve divergent state. Startup
  is §4 as written: flock first (a second daemon exits at once,
  code 4), torn temporaries removed, newest verifying generation
  loaded (current, then previous), and no generation verifying —
  or none existing — means refusal, never an empty nursery.
- **`castle-host.service`** — the systemd unit (§1, §6): one
  daemon, SIGTERM stop, `Restart=on-failure` with exit codes 3
  and 4 in `RestartPreventExitStatus`, encoding the ruled restart
  policy (restart gated on verification; no restart loop). Written
  for the box deploy; **not installed** — nothing deploys in this
  task, and its paths are placeholders for install time.
- **`test_host.py`** — the proof suite: **43 checks, ALL PASS**
  (verbatim final line: `test_host: 43 checks, ALL PASS`). The
  daemon is driven as separate processes throughout, because the
  lock, kill, and serialization claims are cross-process claims.

## The paper's pins, mapped to the tests that prove them

Baseline pins 1–4 described the house *before* the build ("each
must fail on the house as it stands"); they are not re-tested —
the build existing is their resolution. Behaviour pins:

| Pin | Proven by |
|---|---|
| 5 — library wrapped unchanged | host.py defines no nursery verb of its own (7 source checks) and dispatches via `getattr`; the daemon reports the nursery file's sha256 and it equals the file's; **nursery.py's hash is identical before and after the whole suite** (final check) |
| 6 — one daemon, serialized calls, acknowledged order == snapshot event order | 4 client processes × 5 writes: all 20 acknowledged; journal order of the writes equals the snapshot's event order exactly; journal sequences a strict total order |
| 7 — success only after journal + snapshot durable and verified | the §3 sequence in `Host._call_locked` / `_write_snapshot_durable`; exercised by every write in the suite, and its failure half by pin 12 |
| 8 — read-only calls write nothing | `status`, `canonical_head`, `promotion_check`, `canonical_hash`, `health`: journal size and snapshot file bytes byte-identical before/after |
| 9 — kill at any point leaves a whole verified snapshot | kill −9 after 5 acknowledged writes → restart serves exactly the 5th hash; kill −9 mid-burst (100k-write loop) → restart loads a hash that is one of the acknowledged states, disk generation verifies, planted torn temporary removed at recovery |
| 10 — corrupt current → previous; all corrupt → refusal, no empty nursery | both halves executed; refusal is exit 3 and the state directory gains no files |
| 11 — dead holder's lock blocks nothing; live holder refuses a second daemon | second daemon exits at once with code 4 and the refusal logged while the first keeps serving; every kill −9 above is followed by a clean re-acquisition with no manual cleanup |
| 12 — write failure: call fails, no success, served state is the last verified snapshot or the daemon has exited | snapshot path obstructed (current generation replaced by a directory): the write returns failure, the daemon's canonical hash is unchanged, prior acknowledged work still served |
| 13 — loopback only | socket table while running: the only listener is `0100007F` (127.0.0.1); the daemon does not answer its health verb on the machine's external address (a bare connect is not used as evidence — this sandbox interposes a gatekeeper that completes handshakes itself, and its refusal text, not the daemon, is what a probe reaches) |
| 14 — no invented signer, no bypass for any name | a `contradict` signed `dot` through the host returns the library's own "'dot' is reserved" refusal verbatim in substance; the e2e history (which includes a `keeper`-signed supersede) lands byte-identical to the direct drive, so `keeper` receives no host-layer privilege either |
| 15 — clean stop leaves the last acknowledged verified snapshot; restart loads exactly it | SIGTERM exits 0; on-disk hash == last acknowledged hash; restarted daemon's canonical hash identical |
| 16 — heartbeat reads alive only over verified state | four cases: no daemon → not alive; daemon over verified state → alive; daemon alive in memory but no disk generation verifying → not alive; dead daemon → not alive |

End-to-end (the brief's claim 5): the scripted history — observe,
observe (the two declared-origin roots), promote, contradict,
observe the successor, request_supersession, supersede — executed
through the host lands **identical** to the same history executed
directly against the library: same snapshot sha256, same
canonical hash, same successor status (alpha superseded, beta
disputed — the doubt travelled). `rollback` is refused as a
caller verb, and an unknown verb is refused, never improvised
(§2).

## Spec gaps found — quoted, and what was done at each

The paper under-specifies four points. At each, the rest was
built and the gap is recorded here rather than silently filled;
the resolutions are the builder's, labelled as such.

1. **No wire or CLI is specified.** The paper says the daemon
   "opens its loopback door" (§4) and "answers a local health
   check" (§6) but names no protocol, port, or message format.
   *Builder's choice:* newline-delimited JSON over TCP on
   127.0.0.1 (requests `{"verb", "args", "kwargs"}`, responses
   `{"ok", "result"|"error"}`), default port **8791**, a Python
   client (`client_call`) and a minimal CLI (`init`, `serve`,
   `call`, `health`).
2. **How the first snapshot comes to exist is not specified.**
   §4: "If no generation verifies, the daemon refuses to start.
   It never creates a fresh empty nursery in place of an
   unreadable one: an empty Castle is a decision for Patrick,
   never a recovery default." Read strictly, a daemon that can
   never birth its first snapshot can never start.
   *Builder's resolution:* the daemon refuses on an empty state
   directory too (tested); birth is a separate, deliberate
   operator act — `host.py init` — which takes the lock, refuses
   if any generation already exists, and writes exactly one fresh
   verified snapshot. The daemon itself creates nothing, ever.
3. **How the host tells a read from a write is not specified.**
   §2 asserts "Read-only calls never mutate state and never
   trigger a snapshot write" without a test. *Builder's rule,*
   taken from the library's own distinction (`canonical_hash()`:
   "Events and retrieval counts are history, not state"): a call
   is state-changing iff the canonical hash changes or the
   transition log grows; anything else is served as a read.
   Recorded consequence: `retrieve()` moves only history (an
   event marker and the counter) in memory, so under this rule
   those markers reach disk with the next write's snapshot — the
   snapshot remains the authority, as §3 states.
4. **`rollback` is a library verb the host withholds.** §2 says
   "The daemon calls the library's existing verbs," and
   `rollback(snapshot)` is one; but a caller wielding it could
   replace the served state outside the §3 discipline and the
   journal. *Builder's choice:* refused as a caller verb;
   `rollback` is used only inside the host, for recovery and for
   failure handling, exactly where the paper puts it (§3, §4).

Two smaller builder's choices, recorded: exit codes (3 =
unverified/refusal, 4 = lock held) are mine — the paper names
behaviours, not codes — and the journal entry for a write carries
the resulting snapshot's hash and is appended before the snapshot
file is written, following §3's step order (journal is step 2,
snapshot step 3); a write that then fails appends a second line
marking that sequence `ok: false`, so the journal records
failures too rather than pretending they were not attempted.

The §8 questions stand as ruled in the paper's settlement (state
directory outside the repository; snapshots ride the daily
bundle; restart on failure gated on verification). The unit
encodes the restart ruling; the other two are deploy-time
matters for the box, and nothing deployed in this task.

## Hash checks

- v7 `nursery.py` before the build and after the full suite:
  `1fa464b3fabcc921ebd8ad6aa86728537b7c43f140aeaafdf2d54eedbeb06949`
  — unchanged (also asserted inside the suite as its final check).
- Sealed experiment copy, verified at the end and never imported
  by this build:
  `c15a87a0a46c01f56deb8f8b5c05df4b5ea60bf234177b73e0ad9844619412d9`
  — matches `SEAL.sha256`.

## Files

- `host.py` — daemon + client + CLI.
- `castle-host.service` — systemd unit (not installed).
- `test_host.py` — proof suite (43 checks, ALL PASS).
- `RESULT.md` — this file.
- `DESIGN-HOST-H1.md` — the commission, untouched.
