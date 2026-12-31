#!/usr/bin/env python3
"""Castle Host H1 -- proof suite for DESIGN-HOST-H1.md.

Drives the daemon as separate processes (the lock, the kill, and
the serialization claims are cross-process claims) and maps each
check to the design paper's behaviour pins (section 10).

Run:  python3 test_host.py
Prints one line per check and a final count; exits nonzero on any
failure.
"""

import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = os.path.join(HERE, "host.py")
NURSERY_PATH = os.path.expanduser(
    "~/workspace/castle-nursery-v7/nursery.py")
sys.path.insert(0, os.path.dirname(NURSERY_PATH))
import nursery as NURSERY_LIB  # noqa: E402  (read-only import)

RESULTS = []


def check(name, condition, detail=""):
    RESULTS.append((name, bool(condition)))
    print("%s %s %s" % ("PASS" if condition else "FAIL", name,
                        ("-- " + detail) if (detail and not condition)
                        else ""))


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def run_cli(args, **kw):
    return subprocess.run([sys.executable, HOST] + args,
                          capture_output=True, text=True, timeout=60,
                          **kw)


def client_call(port, verb, args=(), kwargs=None):
    req = {"verb": verb, "args": list(args), "kwargs": kwargs or {}}
    with socket.create_connection(("127.0.0.1", port),
                                  timeout=30) as sock:
        f = sock.makefile("rwb")
        f.write(json.dumps(req).encode() + b"\n")
        f.flush()
        line = f.readline()
    return json.loads(line.decode())


class Daemon:
    def __init__(self, state_dir, port):
        self.state_dir = state_dir
        self.port = port
        self.proc = None

    def start(self, wait=True):
        self.proc = subprocess.Popen(
            [sys.executable, HOST, "--port", str(self.port),
             "serve", self.state_dir],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        if wait:
            deadline = time.time() + 20
            while time.time() < deadline:
                if self.proc.poll() is not None:
                    raise RuntimeError(
                        "daemon exited early rc=%s: %s"
                        % (self.proc.returncode,
                           self.proc.stderr.read()))
                try:
                    r = client_call(self.port, "health")
                    if r.get("ok"):
                        return self
                except OSError:
                    time.sleep(0.1)
            raise RuntimeError("daemon did not come up")

    def health(self):
        return client_call(self.port, "health")["result"]

    def stop(self, sig=signal.SIGTERM):
        if self.proc and self.proc.poll() is None:
            self.proc.send_signal(sig)
            return self.proc.wait(timeout=20)
        return None

    def kill9(self):
        return self.stop(sig=signal.SIGKILL)


def fresh_state(tmp, name):
    d = os.path.join(tmp, name)
    os.makedirs(d)
    r = run_cli(["init", d])
    assert r.returncode == 0, r.stderr
    return d


def snapshot_file(state_dir, name="snapshot.current.json"):
    with open(os.path.join(state_dir, name), "rb") as f:
        return json.loads(f.read().decode())


def snapshot_file_hash(state_dir, name="snapshot.current.json"):
    snap = snapshot_file(state_dir, name)
    blob = json.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    return snap["sha256"], hashlib.sha256(blob).hexdigest()


HISTORY = [
    ("observe", ["o1", "alpha", "the sky is blue", "root-a"],
     {"parents": [], "observed_at": 1.0}),
    ("observe", ["o2", "alpha", "the sky is blue", "root-b"],
     {"parents": [], "observed_at": 2.0}),
    ("promote", ["alpha"], {"actor": "root-a"}),
    ("contradict", ["alpha", "d1", "a standing doubt"],
     {"source_id": "root-c"}),
    ("observe", ["o3", "beta", "the sky is blue, take two", "root-a"],
     {"parents": [], "observed_at": 3.0}),
    ("request_supersession", ["alpha", "beta"],
     {"source_id": "root-a", "reason": "alpha was a draft of beta"}),
    ("supersede", ["alpha", "beta"],
     {"source_id": "keeper", "reason": "alpha was a draft of beta"}),
]


# ----------------------------------------------------------------

def test_wrapped_unchanged(tmp):
    src = open(HOST).read()
    for verb in ("observe", "promote", "contradict", "supersede",
                 "retire", "resolve", "verdict"):
        check("pin5: host defines no %s of its own" % verb,
              ("def %s(" % verb) not in src)
    check("pin5: host dispatches the library (getattr on nursery)",
          "getattr(self.nursery, verb" in src)
    d = fresh_state(tmp, "unchanged")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        check("pin5: daemon serves the nursery's own file (hash)",
              daemon.health()["nursery_sha256"]
              == file_sha256(NURSERY_PATH))
    finally:
        daemon.stop()


def test_single_writer(tmp):
    d = fresh_state(tmp, "lock")
    port = free_port()
    a = Daemon(d, port).start()
    try:
        b = subprocess.Popen(
            [sys.executable, HOST, "--port", str(free_port()),
             "serve", d],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        rc = b.wait(timeout=20)
        err = b.stderr.read()
        check("pin11: second daemon exits at once while first lives",
              rc == 4 and "another castle-host holds the lock" in err,
              "rc=%s err=%s" % (rc, err))
        check("pin11: first daemon still serving after refusal",
              a.health()["alive"] is True)
        # Concurrent writers: 4 processes x 5 writes each.
        workers = []
        for w in range(4):
            script = (
                "import subprocess, sys, json\n"
                "ok = 0\n"
                "for i in range(5):\n"
                "    k = %d * 5 + i\n"
                "    r = subprocess.run([sys.executable, %r, "
                "'--port', %r, 'call', 'observe', "
                "json.dumps(['obs%%d' %% k, 'claim%%d' %% k, "
                "'content %%d' %% k, 'root-a']), "
                "json.dumps({'parents': [], 'observed_at': 1.0})],"
                " capture_output=True, text=True)\n"
                "    ok += (r.returncode == 0)\n"
                "print(ok)\n" % (w, HOST, str(port)))
            workers.append(subprocess.Popen(
                [sys.executable, "-c", script],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True))
        total = sum(int(p.communicate()[0].strip()) for p in workers)
        check("pin6: 20 concurrent writes from 4 processes all "
              "acknowledged", total == 20, "total=%s" % total)
        journal = [json.loads(l) for l in
                   open(os.path.join(d, "events.jsonl")) if l.strip()]
        writes = [j for j in journal if j.get("ok")]
        obs_order = [j["args"][0] for j in writes
                     if j["verb"] == "observe"]
        snap = snapshot_file(d)
        events = [e for e in snap["state"]["events"]
                  if e and e[0] == "observe"]
        snap_order = [e[1] for e in events
                      if e[1] in set(obs_order)]
        check("pin6: acknowledged order == snapshot event order",
              obs_order == snap_order and len(obs_order) == 20,
              "journal=%d snapshot=%d" % (len(obs_order),
                                          len(snap_order)))
        seqs = [j["seq"] for j in writes]
        check("pin6: journal sequences are a strict total order",
              seqs == sorted(seqs) and len(set(seqs)) == len(seqs))
    finally:
        a.stop()


def test_durable_kill9(tmp):
    d = fresh_state(tmp, "kill9")
    port = free_port()
    daemon = Daemon(d, port).start()
    acked = []
    for i in range(5):
        r = client_call(port, "observe",
                        ["k%d" % i, "kc%d" % i, "durable %d" % i,
                         "root-a"],
                        {"parents": [], "observed_at": 1.0})
        assert r["ok"], r
        acked.append(daemon.health()["snapshot_sha256"])
    daemon.kill9()
    daemon2 = Daemon(d, port).start()
    try:
        check("pin9: after kill -9, restart serves the last "
              "acknowledged state exactly",
              daemon2.health()["snapshot_sha256"] == acked[-1])
        stored, recomputed = snapshot_file_hash(d)
        check("pin9: stored snapshot verifies after kill -9",
              stored == recomputed == acked[-1])
    finally:
        daemon2.stop()
    # Burst phase: continuous writes, kill mid-stream.
    daemon3 = Daemon(d, port).start()
    writer_script = (
        "import socket, json, sys\n"
        "s = socket.create_connection(('127.0.0.1', PORT))\n"
        "f = s.makefile('rwb')\n"
        "n = 0\n"
        "for i in range(100000):\n"
        "    req = {'verb': 'observe', 'args': "
        "['b%d' % i, 'bc%d' % i, 'burst', 'root-a'], "
        "'kwargs': {'parents': [], 'observed_at': 1.0}}\n"
        "    f.write(json.dumps(req).encode() + b'\\n'); f.flush()\n"
        "    resp = json.loads(f.readline().decode())\n"
        "    assert resp['ok'], resp\n"
        "    n += 1\n"
        "    print(n, flush=True)\n").replace("PORT", str(port))
    writer = subprocess.Popen(
        [sys.executable, "-c", writer_script],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(1.5)
    daemon3.kill9()
    try:
        writer.wait(timeout=10)
    except subprocess.TimeoutExpired:
        writer.kill()
    # A torn temporary, planted by hand, must be ignored/removed.
    torn = os.path.join(d, "snapshot.tmp.99999")
    with open(torn, "w") as f:
        f.write('{"sha256": "deadbeef", "state": ')
    daemon4 = Daemon(d, port).start()
    try:
        journal = [json.loads(l) for l in
                   open(os.path.join(d, "events.jsonl")) if l.strip()]
        ok_hashes = {j["snapshot_sha256"] for j in journal
                     if j.get("ok")}
        ok_hashes.add(acked[-1])
        loaded = daemon4.health()["snapshot_sha256"]
        check("pin9: burst kill leaves a whole verified snapshot "
              "(an acknowledged state, never a torn one)",
              loaded in ok_hashes, "loaded=%s" % loaded)
        stored, recomputed = snapshot_file_hash(d)
        check("pin9: generation on disk verifies after burst kill",
              stored == recomputed)
        check("pin9: torn temporary removed at recovery",
              not os.path.exists(torn))
    finally:
        daemon4.stop()


def test_localhost_only(tmp):
    d = fresh_state(tmp, "loopback")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        found = []
        for proc_file in ("/proc/net/tcp", "/proc/net/tcp6"):
            try:
                lines = open(proc_file).read().splitlines()[1:]
            except OSError:
                continue
            for line in lines:
                parts = line.split()
                addr, prt = parts[1].rsplit(":", 1)
                if int(prt, 16) == port and parts[3] == "0A":
                    found.append(addr)
        check("pin13: daemon listens, and only on 127.0.0.1",
              found == ["0100007F"], "listen addrs=%s" % found)
        host_ip = subprocess.run(["hostname", "-I"],
                                 capture_output=True,
                                 text=True).stdout.split()
        if host_ip:
            # A bare TCP connect is not evidence here: sandboxes
            # may interpose a gatekeeper that completes handshakes
            # itself.  The daemon is reachable on the interface
            # only if the daemon itself answers its health verb.
            reached = False
            try:
                s = socket.create_connection((host_ip[0], port),
                                             timeout=3)
                s.settimeout(3)
                s.sendall(json.dumps(
                    {"verb": "health", "args": [],
                     "kwargs": {}}).encode() + b"\n")
                reply = s.recv(4096)
                s.close()
                reached = b'"snapshot_sha256"' in reply
            except OSError:
                reached = False
            check("pin13: the daemon itself does not answer on "
                  "the external interface", not reached)
    finally:
        daemon.stop()


def test_e2e_equivalence(tmp):
    direct = NURSERY_LIB.Nursery()
    for verb, args, kwargs in HISTORY:
        getattr(direct, verb)(*args, **kwargs)
    d = fresh_state(tmp, "e2e")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        all_ok = True
        for verb, args, kwargs in HISTORY:
            r = client_call(port, verb, args, kwargs)
            all_ok = all_ok and r.get("ok", False)
        check("e2e: every history call acknowledged through host",
              all_ok)
        check("e2e: final snapshot hash identical to direct drive",
              daemon.health()["snapshot_sha256"]
              == direct.snapshot()["sha256"])
        check("e2e: canonical hash identical to direct drive",
              daemon.health()["canonical_hash"]
              == direct.canonical_hash())
        r = client_call(port, "status", ["beta"])
        check("e2e: successor status through host == direct",
              r["ok"] and r["result"] == direct.status("beta"))
        r = client_call(port, "contradict",
                        ["beta", "d2", "borrowed name"],
                        {"source_id": "dot"})
        check("pin14: reserved name 'dot' gets the library's own "
              "refusal, no host bypass",
              not r["ok"] and "reserved" in r["error"])
        r = client_call(port, "frobnicate", [])
        check("section2: unknown verb refused, never improvised",
              not r["ok"] and "unknown verb" in r["error"])
        r = client_call(port, "rollback", [{}])
        check("host: rollback is not a caller verb", not r["ok"])
    finally:
        daemon.stop()


def test_readonly_writes_nothing(tmp):
    d = fresh_state(tmp, "readonly")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        client_call(port, "observe", ["r0", "rc", "seed", "root-a"],
                    {"parents": [], "observed_at": 1.0})
        journal_path = os.path.join(d, "events.jsonl")
        snap_path = os.path.join(d, "snapshot.current.json")
        before = (os.path.getsize(journal_path),
                  file_sha256(snap_path))
        for verb, args, kwargs in (
                ("status", ["rc"], {}),
                ("canonical_head", ["rc"], {}),
                ("promotion_check", ["rc"], {}),
                ("canonical_hash", [], {}),
                ("health", [], {})):
            r = client_call(port, verb, args, kwargs)
            assert r["ok"], (verb, r)
        after = (os.path.getsize(journal_path),
                 file_sha256(snap_path))
        check("pin8: read-only calls write nothing (journal and "
              "snapshot byte-identical)", before == after)
    finally:
        daemon.stop()


def test_recovery_corruption(tmp):
    d = fresh_state(tmp, "corrupt")
    port = free_port()
    daemon = Daemon(d, port).start()
    hashes = []
    for i in range(2):
        client_call(port, "observe",
                    ["c%d" % i, "cc%d" % i, "gen %d" % i, "root-a"],
                    {"parents": [], "observed_at": 1.0})
        hashes.append(daemon.health()["snapshot_sha256"])
    daemon.stop()
    current = os.path.join(d, "snapshot.current.json")
    with open(current, "wb") as f:
        f.write(b"garbage, not json")
    daemon2 = Daemon(d, port).start()
    try:
        check("pin10: corrupt current -> previous verified "
              "generation loads",
              daemon2.health()["snapshot_sha256"] == hashes[0])
    finally:
        daemon2.stop()
    previous = os.path.join(d, "snapshot.previous.json")
    with open(previous, "wb") as f:
        f.write(b"garbage too")
    before = sorted(os.listdir(d))
    r = run_cli(["--port", str(port), "serve", d])
    after = sorted(os.listdir(d))
    check("pin10: all generations corrupt -> daemon refuses to "
          "serve (exit 3)", r.returncode == 3,
          "rc=%s" % r.returncode)
    check("pin10: refusal creates no empty nursery (no new files)",
          before == after, "%s vs %s" % (before, after))
    empty = os.path.join(tmp, "empty")
    os.makedirs(empty)
    r = run_cli(["--port", str(port), "serve", empty])
    check("section4: empty state dir -> daemon refuses rather "
          "than birth an empty nursery",
          r.returncode == 3
          and not os.path.exists(
              os.path.join(empty, "snapshot.current.json")))


def test_health_line(tmp):
    d = fresh_state(tmp, "health")
    port = free_port()
    r = run_cli(["--port", str(port), "health", d])
    check("pin16: no daemon -> health reads not alive",
          r.returncode == 1 and "not alive" in r.stdout)
    daemon = Daemon(d, port).start()
    try:
        r = run_cli(["--port", str(port), "health", d])
        check("pin16: daemon answering over verified state -> "
              "alive", r.returncode == 0 and "alive" in r.stdout)
        for name in ("snapshot.current.json",
                     "snapshot.previous.json"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                with open(p, "wb") as f:
                    f.write(b"corrupted under a live daemon")
        r = run_cli(["--port", str(port), "health", d])
        check("pin16: daemon answering over state no disk "
              "generation verifies -> not alive",
              r.returncode == 1 and "not alive" in r.stdout)
    finally:
        daemon.kill9()
    r = run_cli(["--port", str(port), "health", d])
    check("pin16: dead daemon -> not alive", r.returncode == 1)


def test_clean_stop(tmp):
    d = fresh_state(tmp, "cleanstop")
    port = free_port()
    daemon = Daemon(d, port).start()
    for verb, args, kwargs in HISTORY:
        r = client_call(port, verb, args, kwargs)
        assert r["ok"], r
    last = daemon.health()
    rc = daemon.stop()
    stored, recomputed = snapshot_file_hash(d)
    check("pin15: clean stop exits 0 and leaves a verified "
          "snapshot at the last acknowledged hash",
          rc == 0 and stored == recomputed
          == last["snapshot_sha256"])
    daemon2 = Daemon(d, port).start()
    try:
        check("pin15: restart loads exactly the stopped state",
              daemon2.health()["canonical_hash"]
              == last["canonical_hash"])
    finally:
        daemon2.stop()


def test_write_failure(tmp):
    d = fresh_state(tmp, "diskfull")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        r = client_call(port, "observe",
                        ["w0", "wc0", "first", "root-a"],
                        {"parents": [], "observed_at": 1.0})
        assert r["ok"], r
        canon_before = daemon.health()["canonical_hash"]
        current = os.path.join(d, "snapshot.current.json")
        os.unlink(current)
        os.mkdir(current)      # the snapshot's road is obstructed
        r = client_call(port, "observe",
                        ["w1", "wc1", "second", "root-a"],
                        {"parents": [], "observed_at": 1.0})
        check("pin12: obstructed snapshot write -> call fails, "
              "no success returned", not r["ok"])
        check("pin12: daemon survives on the last verified state "
              "(rollback verified, hash unchanged)",
              daemon.health()["canonical_hash"] == canon_before)
        r = client_call(port, "status", ["wc0"])
        check("pin12: prior acknowledged work still served",
              r["ok"] and r["result"] == "quarantine")
    finally:
        daemon.kill9()


def test_backup_survives_corrupt_current(tmp):
    # Audit H1.1: a corrupt current must not take the last good
    # backup with it on the first write after the fallback.
    d = fresh_state(tmp, "backup")
    port = free_port()
    daemon = Daemon(d, port).start()
    hashes = []
    for i in range(2):
        client_call(port, "observe",
                    ["g%d" % i, "gc%d" % i, "gen %d" % i, "root-a"],
                    {"parents": [], "observed_at": 1.0})
        hashes.append(daemon.health()["snapshot_sha256"])
    daemon.stop()
    current = os.path.join(d, "snapshot.current.json")
    with open(current, "wb") as f:
        f.write(b"garbage, not json")
    daemon2 = Daemon(d, port).start()
    try:
        check("audit H1.1: fallback loads previous after corrupt "
              "current",
              daemon2.health()["snapshot_sha256"] == hashes[0])
        client_call(port, "observe",
                    ["g2", "gc2", "gen 2", "root-a"],
                    {"parents": [], "observed_at": 1.0})
        gen3 = daemon2.health()["snapshot_sha256"]
        try:
            stored, recomputed = snapshot_file_hash(
                d, "snapshot.previous.json")
            prev_ok = stored == recomputed == hashes[0]
        except Exception:
            prev_ok = False
        check("audit H1.1: first write after fallback leaves the "
              "last good backup intact and verified", prev_ok)
        stored, recomputed = snapshot_file_hash(d)
        check("audit H1.1: current is the new verified generation",
              stored == recomputed == gen3)
    finally:
        daemon2.stop()


def test_journal_honesty(tmp):
    # Audit H1.2: the journal never records a success before the
    # commit lands, and sequence numbers are never reused.
    d = fresh_state(tmp, "journal")
    port = free_port()
    daemon = Daemon(d, port).start()
    try:
        r = client_call(port, "observe",
                        ["j0", "jc0", "first", "root-a"],
                        {"parents": [], "observed_at": 1.0})
        assert r["ok"], r
        current = os.path.join(d, "snapshot.current.json")
        os.unlink(current)
        os.mkdir(current)      # obstruct the snapshot's road
        r = client_call(port, "observe",
                        ["j1", "jc1", "second", "root-a"],
                        {"parents": [], "observed_at": 1.0})
        check("audit H1.2: obstructed write fails, as pin12",
              not r["ok"])
        journal = [json.loads(l) for l in
                   open(os.path.join(d, "events.jsonl")) if l.strip()]
        by_seq = {}
        for j in journal:
            by_seq.setdefault(j["seq"], []).append(j)
        failed_seq = max(by_seq)
        recs = by_seq[failed_seq]
        check("audit H1.2: no ok record exists for the failed "
              "write", all(j.get("ok") is not True for j in recs))
        check("audit H1.2: the failed write is recorded as an "
              "attempt and a failure",
              recs[0].get("started") is True
              and any(j.get("ok") is False for j in recs))
        started = [j["seq"] for j in journal if j.get("started")]
        check("audit H1.2: started sequences are unique and "
              "strictly increasing",
              bool(started) and started == sorted(started)
              and len(set(started)) == len(started))
        check("audit H1.2: every ok record follows a started "
              "record of the same sequence",
              all(any(j.get("started") for j in by_seq[j2["seq"]])
                  for j2 in journal if j2.get("ok") is True))
        max_seq = max(by_seq)
    finally:
        daemon.kill9()
    os.rmdir(os.path.join(d, "snapshot.current.json"))
    daemon2 = Daemon(d, port).start()
    try:
        r = client_call(port, "observe",
                        ["j2", "jc2", "third", "root-a"],
                        {"parents": [], "observed_at": 1.0})
        assert r["ok"], r
        journal = [json.loads(l) for l in
                   open(os.path.join(d, "events.jsonl")) if l.strip()]
        new_seqs = [j["seq"] for j in journal if j.get("started")]
        new_last = new_seqs[-1] if new_seqs else None
        check("audit H1.2: after restart the sequence resumes "
              "from the highest sequence in the file",
              new_last == max_seq + 1,
              "new=%s max_before=%s" % (new_last, max_seq))
    finally:
        daemon2.stop()


def test_health_rejects_library_rejected(tmp):
    # Audit H1.3: a crafted state whose sha256 matches itself is
    # still not a verified snapshot; health must run the library's
    # own verification, not a hash self-check.
    d = fresh_state(tmp, "healthcraft")
    state = {"version": 999, "bogus": True}
    blob = json.dumps(state, sort_keys=True,
                      allow_nan=False).encode()
    crafted = {"sha256": hashlib.sha256(blob).hexdigest(),
               "state": state}
    with open(os.path.join(d, "snapshot.current.json"), "w") as f:
        f.write(json.dumps(crafted, sort_keys=True))
    previous = os.path.join(d, "snapshot.previous.json")
    if os.path.exists(previous):
        os.unlink(previous)
    port = free_port()
    stub = (
        "import socket, json\n"
        "srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET,"
        " socket.SO_REUSEADDR, 1)\n"
        "srv.bind(('127.0.0.1', %d)); srv.listen(5)\n"
        "reply = json.dumps({'ok': True, 'result': {"
        "'snapshot_sha256': %r, 'canonical_hash': 'x',"
        " 'nursery_sha256': 'y'}}).encode() + b'\\n'\n"
        "while True:\n"
        "    conn, _ = srv.accept()\n"
        "    conn.makefile('rb').readline()\n"
        "    conn.sendall(reply); conn.close()\n"
        % (port, crafted["sha256"]))
    proc = subprocess.Popen([sys.executable, "-c", stub],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.time() + 10
        while True:
            try:
                s = socket.create_connection(("127.0.0.1", port),
                                             timeout=2)
                s.close()
                break
            except OSError:
                if time.time() > deadline:
                    raise
                time.sleep(0.1)
        r = run_cli(["--port", str(port), "health", d])
        check("audit H1.3: daemon answering over a snapshot the "
              "library rejects -> not alive",
              r.returncode == 1 and "not alive" in r.stdout,
              "rc=%s out=%s" % (r.returncode, r.stdout.strip()))
    finally:
        proc.kill()


def test_wire_robustness(tmp):
    # Audit H1.4: wire types are validated before any call, lines
    # are capped, a parked half-line cannot hold shutdown -- and
    # the absence of caller proof is the stated H1 boundary
    # (design sections 1 and 9: caller identity is H2's scope),
    # pinned here as designed behaviour, not as a fix.
    d = fresh_state(tmp, "wire")
    port = free_port()
    daemon = Daemon(d, port).start()
    parked = None
    try:
        canon = daemon.health()["canonical_hash"]

        def raw(payload):
            with socket.create_connection(("127.0.0.1", port),
                                          timeout=15) as s:
                f = s.makefile("rwb")
                f.write(payload)
                f.flush()
                return json.loads(f.readline().decode())

        r = raw(json.dumps({"verb": "status", "args": "c1",
                            "kwargs": {}}).encode() + b"\n")
        check("audit H1.4: args as a bare string refused at the "
              "wire, library never called",
              not r["ok"] and "args must be a list" in r["error"],
              "reply=%s" % r)
        check("audit H1.4: the refused call triggers no rollback "
              "(served state untouched)",
              daemon.health()["canonical_hash"] == canon)
        req = json.dumps(
            {"verb": "observe",
             "args": ["big1", "bigclaim", "padded", "root-a"],
             "kwargs": {"parents": [], "observed_at": 1.0}}
        ).encode()
        r = raw(b" " * (2 << 20) + req + b"\n")
        check("audit H1.4: a single line over the cap is refused",
              not r["ok"] and "line over" in r["error"],
              "reply=%s" % r)
        r = client_call(port, "status", ["bigclaim"])
        check("audit H1.4: the refused line changed no state",
              not r["ok"])
        r = raw(json.dumps(
            {"verb": "observe",
             "args": ["n1", "nocredclaim", "plain", "root-a"],
             "kwargs": {"parents": [], "observed_at": 1.0}}
        ).encode() + b"\n")
        check("design boundary: a bare local call with no "
              "credential mutates state -- H1 holds no caller "
              "proof, by design (H2's scope)", r["ok"])
        parked = socket.create_connection(("127.0.0.1", port),
                                          timeout=10)
        parked.sendall(b'{"verb": "health", "ar')   # never finished
        start = time.time()
        try:
            daemon.stop()
            stopped = True
        except subprocess.TimeoutExpired:
            stopped = False
            daemon.kill9()
        check("audit H1.4: shutdown completes with a half-sent "
              "line parked", stopped and time.time() - start < 15,
              "stopped=%s" % stopped)
    finally:
        if parked is not None:
            parked.close()
        daemon.kill9()


def main():
    nursery_before = file_sha256(NURSERY_PATH)
    tmp = tempfile.mkdtemp(prefix="castle-host-h1-test-")
    tests = [test_wrapped_unchanged, test_single_writer,
             test_durable_kill9, test_localhost_only,
             test_e2e_equivalence, test_readonly_writes_nothing,
             test_recovery_corruption, test_health_line,
             test_clean_stop, test_write_failure,
             test_backup_survives_corrupt_current,
             test_journal_honesty,
             test_health_rejects_library_rejected,
             test_wire_robustness]
    try:
        for t in tests:
            print("== %s" % t.__name__)
            t(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check("pin5: nursery.py hash unchanged across the whole suite",
          file_sha256(NURSERY_PATH) == nursery_before)
    failed = [n for n, ok in RESULTS if not ok]
    print("\ntest_host: %d checks, %s"
          % (len(RESULTS),
             "ALL PASS" if not failed else
             "%d FAILED: %s" % (len(failed), failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
