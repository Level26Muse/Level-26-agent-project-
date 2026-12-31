#!/usr/bin/env python3
"""Castle Host H1 -- a daemon wrapping the Nursery, unchanged.

Implements DESIGN-HOST-H1.md (Patrick's commission, Dec 26, 2026):
one daemon holding one Nursery in memory; every call serialized
through the one process; a state-changing call is answered only
after its event is journaled and flushed, its snapshot written to
a temporary file, hash-verified, atomically renamed over the
current generation (the prior verified generation retained), and
the directory flushed (design section 3).  On any failure the
library is rolled back to the last verified snapshot; if that
rollback cannot be verified the daemon exits rather than serve
state that differs from the durable record.

The host invents no semantics: it dispatches the library's own
public verbs and refuses unknown ones.  The one verb withheld is
`rollback` -- state replacement is the host's own recovery
mechanism, and exposing it would let a caller rewrite the record
outside the write discipline.  The host adds no caller, signer,
or standing of its own; the reserved names `dot` and `keeper`
receive exactly the library's own treatment.

The wire has no caller authentication, deliberately, and the
consequence is named so nobody mistakes it for an oversight:
any process on the box that can open a loopback connection can
call every verb the host dispatches, state-changing ones
included, under any signer name the library itself accepts.
Caller identity and its key registry are H2's scope (design
sections 1 and 9), and H1 does not fake them in the meantime.
Ruled by Patrick, Dec 31, 2026: this design stands -- caller
identity is H2's founding job when H2 is commissioned, not an
H1 patch. The boundaries H1 actually holds are the loopback
bind, the single-writer lock, and the write discipline above.

Choices the design paper leaves open (recorded in RESULT.md):
the wire is newline-delimited JSON over TCP on 127.0.0.1, the
default port is 8791, and a first-ever snapshot is created only
by the deliberate `init` command -- the daemon itself never
creates an empty nursery (design section 4).
"""

import argparse
import copy
import dataclasses
import fcntl
import hashlib
import importlib.util
import json
import os
import shutil
import signal
import socket
import socketserver
import sys
import threading

sys.dont_write_bytecode = True

DEFAULT_PORT = 8791
DEFAULT_NURSERY = os.path.expanduser(
    "~/workspace/castle-nursery-v7/nursery.py")

LOCK_NAME = "host.lock"
JOURNAL_NAME = "events.jsonl"
CURRENT_NAME = "snapshot.current.json"
PREVIOUS_NAME = "snapshot.previous.json"
TMP_PREFIX = "snapshot.tmp."

EXIT_LOCK_HELD = 4        # another daemon holds the lock (design 5)
EXIT_UNVERIFIED = 3       # no generation verifies / rollback failed


def log(msg):
    sys.stderr.write("castle-host: %s\n" % msg)
    sys.stderr.flush()


def load_nursery_module(path):
    spec = importlib.util.spec_from_file_location("castle_nursery", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module   # dataclasses look the module up
    spec.loader.exec_module(module)
    return module


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_hash_of(state):
    """The library's own construction (nursery.snapshot): sha256 of
    the canonical JSON of the state dict."""
    blob = json.dumps(state, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(blob).hexdigest()


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def verify_snapshot_dict(module, snap):
    """A snapshot dict verifies iff its sha256 matches its state
    under the library's construction AND the library accepts it
    into a fresh Nursery whose own snapshot hashes identically."""
    if not isinstance(snap, dict) or "sha256" not in snap \
            or "state" not in snap:
        return False
    if snapshot_hash_of(snap["state"]) != snap["sha256"]:
        return False
    probe = module.Nursery()
    try:
        probe.rollback(copy.deepcopy(snap))
    except Exception:
        return False
    return probe.snapshot()["sha256"] == snap["sha256"]


def read_generation(module, path):
    """Return the snapshot dict at path if it verifies, else None."""
    try:
        with open(path, "rb") as f:
            snap = json.loads(f.read().decode())
    except Exception:
        return None
    if verify_snapshot_dict(module, snap):
        return snap
    return None


class HostError(Exception):
    pass


class Host:
    """One Nursery, one lock, the section-3 write discipline."""

    def __init__(self, module, state_dir):
        self.module = module
        self.state_dir = state_dir
        self.nursery = None
        self.verified_snapshot = None     # last verified snapshot dict
        self.verified_hash = None         # its sha256
        self.journal_seq = 0
        self.call_lock = threading.Lock()
        self._journal = None

    # -- startup (design section 4) --------------------------------

    def load_initial(self):
        """Load the newest generation that verifies, current first.
        Returns the loaded snapshot dict, or None if generations
        exist but none verifies, or no generation exists at all.
        Never creates state."""
        for name in (CURRENT_NAME, PREVIOUS_NAME):
            path = os.path.join(self.state_dir, name)
            if os.path.exists(path):
                snap = read_generation(self.module, path)
                if snap is not None:
                    if name != CURRENT_NAME:
                        log("current generation did not verify; "
                            "loaded previous generation")
                    return snap
        return None

    def adopt(self, snap):
        self.nursery = self.module.Nursery()
        self.nursery.rollback(copy.deepcopy(snap))
        if self.nursery.snapshot()["sha256"] != snap["sha256"]:
            raise HostError("loaded state does not hash to its "
                            "snapshot after rollback")
        self.verified_snapshot = snap
        self.verified_hash = snap["sha256"]

    def open_journal(self):
        path = os.path.join(self.state_dir, JOURNAL_NAME)
        self.journal_seq = 0
        if os.path.exists(path):
            # The sequence resumes from the highest sequence in
            # the file, never from a line count: a call appends
            # more than one record, so lines and sequences part
            # company (audit H1.2, Dec 31 2026).
            with open(path, "rb") as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        seq = json.loads(line.decode())["seq"]
                    except Exception:
                        continue   # a torn line spends no number
                    if isinstance(seq, int) \
                            and seq > self.journal_seq:
                        self.journal_seq = seq
        self._journal = open(path, "a", buffering=1)

    def clean_temps(self):
        for name in os.listdir(self.state_dir):
            if name.startswith(TMP_PREFIX):
                try:
                    os.unlink(os.path.join(self.state_dir, name))
                except OSError:
                    pass

    # -- the write discipline (design section 3) --------------------

    def _journal_append(self, record):
        self._journal.write(json.dumps(record, sort_keys=True) + "\n")
        self._journal.flush()
        os.fsync(self._journal.fileno())

    def _write_snapshot_durable(self, snap):
        """Steps 3-4: temp file, flush, verify, retain prior
        generation, atomic rename, directory flush."""
        tmp = os.path.join(self.state_dir,
                           TMP_PREFIX + str(os.getpid()))
        blob = json.dumps(snap, sort_keys=True).encode()
        with open(tmp, "wb") as f:
            f.write(blob)
            f.flush()
            os.fsync(f.fileno())
        written = read_generation(self.module, tmp)
        if written is None or written["sha256"] != snap["sha256"]:
            raise HostError("temporary snapshot failed verification")
        current = os.path.join(self.state_dir, CURRENT_NAME)
        previous = os.path.join(self.state_dir, PREVIOUS_NAME)
        if os.path.exists(current):
            # Previous is the last verified generation, and only a
            # current that itself verifies may be promoted into it:
            # after a corrupt current falls back to previous, the
            # first write must not copy the corrupt bytes over the
            # one good generation left (audit H1.1, Dec 31 2026).
            if read_generation(self.module, current) is not None:
                prev_tmp = tmp + ".prev"
                shutil.copyfile(current, prev_tmp)
                with open(prev_tmp, "rb") as f:
                    os.fsync(f.fileno())
                os.replace(prev_tmp, previous)
                fsync_dir(self.state_dir)
            else:
                log("current generation does not verify; previous "
                    "generation left untouched")
        os.replace(tmp, current)
        fsync_dir(self.state_dir)

    def _rollback_to_verified(self):
        """Roll the library back to the last verified snapshot and
        verify the hash.  Returns True iff the served state is
        provably the durable state."""
        try:
            self.nursery.rollback(copy.deepcopy(self.verified_snapshot))
        except Exception:
            return False
        return self.nursery.snapshot()["sha256"] == self.verified_hash

    def _fatal(self, msg):
        log("FATAL: %s -- exiting rather than serve unverified state"
            % msg)
        os._exit(EXIT_UNVERIFIED)

    # -- call path (design section 2) -------------------------------

    def call(self, verb, args, kwargs):
        with self.call_lock:
            return self._call_locked(verb, args, kwargs)

    def _call_locked(self, verb, args, kwargs):
        if verb == "health":
            return {"alive": True,
                    "snapshot_sha256": self.verified_hash,
                    "canonical_hash": self.nursery.canonical_hash(),
                    "nursery_sha256": self.nursery_sha256}
        if not isinstance(verb, str) or verb.startswith("_") \
                or verb == "rollback":
            raise HostError("unknown verb %r: refused, never "
                            "improvised" % (verb,))
        fn = getattr(self.nursery, verb, None)
        if fn is None or not callable(fn):
            raise HostError("unknown verb %r: refused, never "
                            "improvised" % (verb,))
        before_hash = self.nursery.canonical_hash()
        before_transitions = len(self.nursery.transition_log)
        try:
            result = fn(*args, **kwargs)
        except Exception:
            # A failed call: the paper's rule is rollback to the
            # last verified snapshot, verified, or the daemon exits.
            if not self._rollback_to_verified():
                self._fatal("rollback after failed call %r could "
                            "not be verified" % verb)
            raise
        changed = self.nursery.canonical_hash() != before_hash \
            or len(self.nursery.transition_log) != before_transitions
        if not changed:
            return result            # read-only: nothing is written
        snap = self.nursery.snapshot()
        seq = self.journal_seq + 1
        record = {"seq": seq, "verb": verb, "args": list(args),
                  "kwargs": kwargs,
                  "snapshot_sha256": snap["sha256"]}
        try:
            # Section 3, step 2: the event is journaled and flushed
            # before the snapshot is written -- but the record
            # claims no outcome yet, and the sequence number is
            # spent by the attempt itself.  The ok record is
            # appended only after the snapshot is durable, so the
            # journal never records a success the disk did not
            # take, and no sequence is ever reused (audit H1.2,
            # Dec 31 2026).
            self._journal_append(dict(record, started=True))
            self.journal_seq = seq
            self._write_snapshot_durable(snap)
            self._journal_append(dict(record, ok=True))
        except Exception as exc:
            try:
                self._journal_append({"seq": seq, "ok": False,
                                      "error": str(exc)})
            except Exception:
                pass
            if not self._rollback_to_verified():
                self._fatal("rollback after failed write of %r "
                            "could not be verified" % verb)
            raise HostError("write of %r failed before "
                            "acknowledgement: %s" % (verb, exc))
        self.verified_snapshot = snap
        self.verified_hash = snap["sha256"]
        return result


def jsonable(value):
    if dataclasses.is_dataclass(value) and \
            not isinstance(value, type):
        return jsonable(dataclasses.asdict(value))
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


MAX_LINE_BYTES = 1 << 20    # a request is a call, not a document
REQUEST_TIMEOUT = 30        # seconds a line may take to arrive


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        # A caller that parks a half-sent line holds this thread,
        # not the daemon: the read carries a deadline, and handler
        # threads are daemon threads, so shutdown never waits on
        # a parked caller (audit H1.4, Dec 31 2026).
        self.connection.settimeout(REQUEST_TIMEOUT)
        while True:
            try:
                raw = self.rfile.readline(MAX_LINE_BYTES + 1)
            except OSError:
                return            # deadline passed, or peer left
            if not raw:
                return
            if len(raw) > MAX_LINE_BYTES:
                resp = {"ok": False,
                        "error": "HostError: request line over %d "
                                 "bytes: refused" % MAX_LINE_BYTES}
                try:
                    self.wfile.write(json.dumps(resp).encode()
                                     + b"\n")
                    self.wfile.flush()
                except OSError:
                    pass
                return            # the stream cannot be resynced
            line = raw.strip()
            if not line:
                continue
            try:
                req = json.loads(line.decode())
                if not isinstance(req, dict):
                    raise HostError("request must be a JSON object")
                args = req.get("args")
                kwargs = req.get("kwargs")
                if args is None:
                    args = []
                if kwargs is None:
                    kwargs = {}
                if not isinstance(args, list) \
                        or not isinstance(kwargs, dict):
                    # A bare string here would unpack character by
                    # character into the library's verbs (a full
                    # rollback rides on the TypeError); types are
                    # checked at the wire, before any call is made.
                    raise HostError("request args must be a list "
                                    "and kwargs an object")
                result = self.server.host.call(
                    req.get("verb"), args, kwargs)
                resp = {"ok": True, "result": jsonable(result)}
            except Exception as exc:
                resp = {"ok": False,
                        "error": "%s: %s" % (type(exc).__name__, exc)}
            try:
                self.wfile.write(json.dumps(resp).encode() + b"\n")
                self.wfile.flush()
            except OSError:
                return


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


def acquire_lock(state_dir):
    """The single-instance lock: an OS-held flock on an open
    descriptor, held for the daemon's life (design section 5).
    Returns the open file object, or None if another daemon holds
    it.  Lock existence is never the test; possession is."""
    path = os.path.join(state_dir, LOCK_NAME)
    f = open(path, "a+")
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def cmd_init(state_dir, nursery_path):
    os.makedirs(state_dir, exist_ok=True)
    lock = acquire_lock(state_dir)
    if lock is None:
        log("init refused: the lock is held (a daemon is running?)")
        return EXIT_LOCK_HELD
    for name in (CURRENT_NAME, PREVIOUS_NAME):
        if os.path.exists(os.path.join(state_dir, name)):
            log("init refused: a snapshot generation already exists "
                "in %s -- birth happens once" % state_dir)
            return 2
    module = load_nursery_module(nursery_path)
    host = Host(module, state_dir)
    snap = module.Nursery().snapshot()
    if not verify_snapshot_dict(module, snap):
        log("init failed: a fresh snapshot does not verify")
        return EXIT_UNVERIFIED
    host._write_snapshot_durable(snap)
    host.open_journal()
    log("born: fresh nursery snapshot %s in %s"
        % (snap["sha256"], state_dir))
    return 0


def cmd_serve(state_dir, nursery_path, port):
    os.makedirs(state_dir, exist_ok=True)
    lock = acquire_lock(state_dir)
    if lock is None:
        log("refused: another castle-host holds the lock for %s; "
            "exiting at once" % state_dir)
        return EXIT_LOCK_HELD
    module = load_nursery_module(nursery_path)
    host = Host(module, state_dir)
    host.nursery_sha256 = file_sha256(nursery_path)
    host.clean_temps()
    snap = host.load_initial()
    if snap is None:
        log("refused: no snapshot generation verifies in %s; the "
            "daemon never creates an empty nursery" % state_dir)
        return EXIT_UNVERIFIED
    host.adopt(snap)
    host.open_journal()
    server = Server(("127.0.0.1", port), Handler)
    server.host = host

    def stop(signum, frame):
        log("signal %d: stopping; an in-flight call finishes or "
            "fails unacknowledged" % signum)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    log("serving on 127.0.0.1:%d, snapshot %s, nursery %s"
        % (port, host.verified_hash, host.nursery_sha256))
    try:
        server.serve_forever()
    finally:
        server.server_close()
    log("stopped; last verified snapshot %s" % host.verified_hash)
    return 0


def send_request(port, request):
    with socket.create_connection(("127.0.0.1", port),
                                  timeout=30) as sock:
        f = sock.makefile("rwb")
        f.write(json.dumps(request).encode() + b"\n")
        f.flush()
        line = f.readline()
    return json.loads(line.decode())


def client_call(port, verb, args=(), kwargs=None):
    return send_request(port, {"verb": verb, "args": list(args),
                               "kwargs": kwargs or {}})


def cmd_health(port, state_dir, nursery_path):
    """The heartbeat line (design section 6): alive only when the
    daemon answers AND the hash it serves is a verified generation
    on disk.  The watch reports; it does not repair."""
    try:
        resp = client_call(port, "health")
    except Exception:
        print("not alive: daemon does not answer")
        return 1
    if not resp.get("ok"):
        print("not alive: health call refused")
        return 1
    served = resp["result"]["snapshot_sha256"]
    try:
        module = load_nursery_module(nursery_path)
    except Exception:
        print("not alive: the nursery library cannot be loaded")
        return 1
    for name in (CURRENT_NAME, PREVIOUS_NAME):
        path = os.path.join(state_dir, name)
        if not os.path.exists(path):
            continue
        # Verified means the library's own verification -- the
        # hash matching the state it rides on is not enough: a
        # crafted state can hash to itself and still be state the
        # library refuses to load (audit H1.3, Dec 31 2026).
        snap = read_generation(module, path)
        if snap is not None and snap["sha256"] == served:
            print("alive: daemon answers over verified snapshot %s"
                  % served)
            return 0
    print("not alive: served hash %s matches no verified "
          "generation on disk" % served)
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="castle-host")
    parser.add_argument("--nursery", default=DEFAULT_NURSERY,
                        help="path to the nursery library to wrap")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("state_dir")
    p = sub.add_parser("serve")
    p.add_argument("state_dir")
    p = sub.add_parser("call")
    p.add_argument("verb")
    p.add_argument("args_json", nargs="?", default="[]")
    p.add_argument("kwargs_json", nargs="?", default="{}")
    p = sub.add_parser("health")
    p.add_argument("state_dir")
    args = parser.parse_args(argv)
    if args.cmd == "init":
        return cmd_init(args.state_dir, args.nursery)
    if args.cmd == "serve":
        return cmd_serve(args.state_dir, args.nursery, args.port)
    if args.cmd == "call":
        resp = client_call(args.port, args.verb,
                           json.loads(args.args_json),
                           json.loads(args.kwargs_json))
        print(json.dumps(resp, indent=2, sort_keys=True))
        return 0 if resp.get("ok") else 1
    if args.cmd == "health":
        return cmd_health(args.port, args.state_dir, args.nursery)
    return 2


if __name__ == "__main__":
    sys.exit(main())
