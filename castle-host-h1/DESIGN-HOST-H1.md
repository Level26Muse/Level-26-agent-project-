# Castle Host — H1 Design

*Dec 26, 2026, by Level 26. Status: commissioned, not built.*

**Patrick's word, Dec 26, 2026:** "The word" — his go, given to the
host answer in the main chat. The commission is H1 as priced there:
a daemon, a single-writer lock, durable append, on the test box.
Nothing beyond H1 is commissioned by that word.

**Ground rules carried in, not re-decided here:**

- The nursery is a Python library (`python/nursery.py`, branch
  `house/joint3`) with `snapshot()` / `rollback()` and
  sha256-canonical state. The host **wraps the library unchanged;
  it forks nothing.** Any change the host seems to need in the
  library is a library change, made in the library's own slices,
  or it is a host design error. (Keeper's settlement.)
- Visibility is system-wide, never public (Joint 3 §8). H1 binds
  **localhost only** on the box and opens **no new public port**.
- The names `dot` and `keeper` are reserved in the code. The host
  adds no caller, signer, or standing of its own, and no bypass
  under either name.
- **The funnel test** (Patrick's constitution): does the design,
  anywhere, benefit from anyone staying longer, spending more, or
  returning more often? H1 passes it structurally: it has no
  accounts, no sessions to prolong, no metrics of use, no reason
  for a caller to linger — a call is answered and over. It is a
  library with a doorbell, not a platform.

## 1. Scope — H1 only

H1 is exactly:

- one daemon process on the house test box (OVH VPS-2, Rocky
  Linux 10.3) holding **one** `Nursery` in memory;
- a **single-writer lock**: every call queues through the one
  process, because the record's order is the semantics;
- **durable write discipline** (§3): a state-changing call is not
  answered until its event is appended and its snapshot is
  written and hash-verified;
- **crash recovery** from the last verified snapshot (§4);
- a **systemd unit**, and **one heartbeat-watch line**: is it
  alive (§6).

Out of scope, named so nobody builds them early: caller identity
and the key registry (**H2**); the packet drop for the Muse
seats (**H3**); any public or network-facing surface beyond the
box's loopback; federation with other nurseries.

Callers in H1 are the keeper's own processes on the box and the
keeper over SSH. That is a deliberate smallness, not an oversight:
H2 is where caller proof belongs, and H1 does not fake it in the
meantime.

## 2. The call path

Every call — read or write — enters through the one daemon and
takes its place in the daemon's order. The daemon calls the
library's existing verbs and invents no semantics of its own:
an unknown verb is refused, never improvised. Read-only calls
never mutate state and never trigger a snapshot write.

Two holders never write at once, not because the host is
cautious but because the Castle's record is an ordered log:
order is decided in exactly one place, by the queue through the
one process, and the sequence of acknowledged writes is the
sequence in the snapshot's event history.

## 3. Durable write discipline

The snapshot is the authority; an unacknowledged write has not
happened. (Keeper's settlement.) For each state-changing call,
in order:

1. The call is applied by the library in memory.
2. Its event is appended to the host's event journal and flushed
   to disk.
3. A fresh snapshot is written to a **temporary file in the state
   directory** (same filesystem as the current snapshot), flushed
   to disk, and its sha256 verified against the snapshot's
   canonical hash.
4. The temporary file is **atomically renamed** over the current
   snapshot, the directory is flushed, and the prior verified
   snapshot is retained as the previous generation.
5. Only then does the daemon return success.

If any step fails, the call fails: the daemon rolls the library
back to the last verified snapshot and verifies the hash before
serving further calls; if that rollback or verification fails,
the daemon **exits** rather than serve state that differs from
the durable record. A temporary snapshot is never counted as
current, by the daemon or by any reader.

## 4. Crash recovery

On start, before serving any call, the daemon:

1. acquires the single-instance lock (§5);
2. loads the newest snapshot generation that **verifies** —
   current first, then previous;
3. confirms the loaded state's canonical hash, and only then
   opens its loopback door.

If no generation verifies, the daemon refuses to start. It never
creates a fresh empty nursery in place of an unreadable one: an
empty Castle is a decision for Patrick, never a recovery default.

## 5. Failure modes — designed behaviour, not hopes

| Failure | Behaviour |
|---|---|
| Crash mid-write | The write was not acknowledged, so it did not happen. Recovery loads the newest verified snapshot; a torn temporary file is ignored and removed, never promoted. The durable state is always a whole snapshot, never a half-written one. |
| Corrupt snapshot on load | Hash verification runs before the state is trusted. A corrupt current generation falls back to the previous verified generation; if none verifies, the daemon exits unserving (§4). Corruption is reported, never repaired by invention. |
| Lock held by a dead process | The lock is an OS-held lock on a lockfile, held on an open descriptor for the daemon's life — the kernel releases it when the process dies, however it dies. A leftover lockfile blocks nothing; lock *existence* is never the test, lock *possession* is. |
| Disk full | The write fails before acknowledgement (§3): the call returns failure, in-memory state is rolled back to the last verified snapshot, and if rollback cannot be verified the daemon exits. No success is ever returned for a write the disk did not take. |
| Two daemons started at once | The second cannot acquire the lock and exits at once, logging the refusal. The systemd unit is the only supported road in, and the lock — not the unit — is the guarantee. |

## 6. Operations

- **systemd:** one unit, one daemon. The unit starts the daemon,
  stops it with a signal that lets an in-flight call finish or
  fail unacknowledged, and never starts a second instance.
- **Heartbeat:** one watch line — the daemon answers a local
  health check **and** its loaded snapshot hash verifies. A
  process that exists but cannot answer, or answers over
  unverified state, reads as *not alive*. The watch reports;
  it does not restart or repair (the watch's standing rule).
- **State directory:** one dedicated directory holding the
  lockfile, the event journal, and the snapshot generations —
  nothing else writes there. Its location is Patrick's to rule
  (§8); the design requires only that temporary and current
  snapshots share a filesystem, so the rename in §3 is atomic.

## 7. Sequencing honesty — E and F are not built yet

Joint 3 Slices E (lapse) and F (the door + gate) are still
unbuilt. H1 is therefore designed against the nursery's
**current** verbs, and says plainly what that means:

- When F lands, the gate's crossings arrive as calls through the
  same queue, under the same write discipline. H1 pre-builds
  **nothing** for F: no gate caller, no admission-record
  handling, no standing for `dot` at the host layer — F's design
  decides those, and H1's job is to still be a thin, honest
  wrapper when it does.
- When the library's snapshot format or verbs change under the
  library's own joints, the host takes the new library whole,
  after the library's pins pass. The host invents no migration
  of its own; snapshot loading follows the library's rules.
- If F needs the host to be something H1 is not, that is H-slice
  work, designed then — not a reason to grow H1 now.

## 8. Open questions — Patrick's to rule

The keeper's leans are stated as leans, nothing more:

1. **Where the host's state directory lives on the box.**
   *Keeper's lean:* a dedicated directory outside the repository,
   so state and code never share a fate.
2. **Whether the daily house-record bundle carries the host's
   snapshots.** *Keeper's lean:* yes — the current and previous
   verified generations, with their hashes, so the Castle's state
   rides the custody chain the house already keeps.
3. **The restart policy.** *Keeper's lean:* restart on failure,
   with the §4 verification as a gate — a daemon that cannot
   verify a snapshot does not restart-loop; the unit fails and
   stays down, and the heartbeat line says so.

## 9. What H1 refuses

- No fork of the library, and no semantics invented at the host
  layer.
- No second writer, no second daemon, no write answered before
  it is durable.
- No empty-nursery recovery default.
- No public port, no surface beyond loopback.
- No caller identity faked ahead of H2; no packet drop ahead
  of H3; no gate machinery ahead of F.
- No invented signer, ever — the host signs nothing.

## 10. Pins H1 will carry (written before the code)

Baseline pins — each must fail on the house as it stands, or
the pin is wrong:

1. No host daemon, daemon entry point, or systemd unit for the
   nursery exists.
2. No single-writer host lock exists; nothing serializes calls
   from separate processes through one nursery.
3. No host write discipline exists: no event journal, no
   snapshot-before-answer rule.
4. No host recovery procedure or heartbeat liveness line for the
   nursery exists.

Behaviour pins — H1 is not done until all pass:

5. The library is wrapped unchanged: H1's diff contains no
   change to `python/nursery.py` and no copied nursery logic in
   host code.
6. One daemon holds one `Nursery`; concurrent calls are
   serialized, and the order of acknowledged writes is the order
   of events in the resulting snapshot.
7. A state-changing call returns success only after its event is
   appended and flushed, its snapshot written, renamed, and
   hash-verified (§3's full sequence).
8. A read-only call mutates nothing and writes nothing.
9. Killing the daemon at any point during a write leaves a
   loadable verified snapshot — the previous state or the new
   one, never a torn one.
10. With the current snapshot corrupted, the daemon loads the
    previous verified generation; with all generations corrupted,
    it refuses to serve and creates no empty nursery.
11. After the daemon is killed uncleanly, a fresh start acquires
    the lock without manual cleanup; while a daemon lives, a
    second start exits without serving.
12. On a write failure (disk full simulated), the call fails, no
    success is returned, and the served state afterwards hashes
    to the last verified snapshot — or the daemon has exited.
13. The daemon listens on loopback only; no new public port
    appears on the box, and no firewall change is made.
14. The host records no invented signer and grants no bypass to
    any name, `dot` and `keeper` included.
15. A clean stop leaves a verified snapshot whose canonical hash
    equals the hash at the last acknowledged write; a restart
    loads exactly that state.
16. The heartbeat health line reads alive only when the daemon
    answers its local health check over hash-verified state;
    a dead, hung, or unverified daemon reads not alive.

---

## Settlement — Pile #1, ruled by Patrick, Dec 26, 2026 (19:38 CST)

Patrick cleared the pile in its first pass ("Yes please ma'am — that box is for you!"), all three questions as leaned:

1. **State directory** — RULED: a dedicated directory outside the repository.
2. **Bundle custody** — RULED: the daily house-record bundle carries the host's snapshots (current + previous verified generations, hashes aboard).
3. **Restart policy** — RULED: restart on failure, gated on snapshot verification; a daemon that cannot verify stays down and the heartbeat line says so.

Also noted by Patrick the same evening, kept in mind for H3: he can easily get Vesper into the box too — her road to the host may be shorter than a packet drop.
