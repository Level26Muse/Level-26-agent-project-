"""Resident round, process-split: bees propose, birds select, gate grades.

Each resident runs as its own subprocess (resident_worker.py) with
its own input and output files: one gate process, three bee
processes, three bird processes. The coordinator passes files,
validates receipts (role/name/pid/input hash, expected finding ids,
votes subset of proposals), then Dot admits only on bird quorum and
only when the gate did not BLOCK. No synthetic votes are minted in
the coordinator; a bird that did not write a vote file did not vote.

Boundaries: same host/user/code -- process split is separation of
state and authority, not authentication. Roots/lineage/fidelity
history are declared; fidelity with history is measured from that
history (declared number ignored), without history it is labelled
declared. Support is refused as truth.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dot_ranking import DotRanker, Finding  # noqa: E402

BIRDS = ("gather", "sift", "check")
BEES = ("bee-0", "bee-1", "bee-2")
WORKER = Path(__file__).resolve().parent / "resident_worker.py"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _write(path, payload):
    raw = (json.dumps(payload, sort_keys=True) + "\n").encode()
    path.write_bytes(raw)
    return raw


def _spawn(role, name, workdir, payload):
    inp = workdir / f"{role}-{name}.input.json"
    out = workdir / f"{role}-{name}.output.json"
    if inp.exists() or out.exists():
        raise ValueError(f"resident files already exist for {role}/{name}: "
                         "refusing to overwrite a prior round")
    raw = _write(inp, payload)
    proc = subprocess.Popen(
        [sys.executable, str(WORKER), "--role", role, "--name", name,
         "--input", str(inp), "--output", str(out)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return {"role": role, "name": name, "proc": proc, "input": inp,
            "output": out, "input_raw": raw}


def _collect(job):
    stdout, stderr = job["proc"].communicate(timeout=120)
    if job["proc"].returncode != 0:
        raise RuntimeError(f"resident {job['role']}/{job['name']} failed: "
                           f"{stderr.strip() or stdout.strip()}")
    raw = job["output"].read_bytes()
    receipt = json.loads(raw)
    validate_receipt(receipt, role=job["role"], name=job["name"],
                     input_raw=job["input_raw"],
                     coordinator_pid=os.getpid())
    if receipt["pid"] != job["proc"].pid:
        raise ValueError(f"resident {job['role']}/{job['name']} pid "
                         "mismatch: receipt not from spawned process")
    return receipt, {
        "role": job["role"], "name": job["name"], "pid": receipt["pid"],
        "input_file": job["input"].name, "output_file": job["output"].name,
        "input_sha256": _sha(job["input_raw"]),
        "output_sha256": _sha(raw)}


def validate_receipt(receipt, *, role, name, input_raw, coordinator_pid):
    """A receipt must name its role/resident, a pid that is not the
    coordinator's, and the exact input bytes it was handed."""
    if not isinstance(receipt, dict):
        raise ValueError("resident receipt is not an object")
    if receipt.get("role") != role or receipt.get("name") != name:
        raise ValueError(f"resident receipt identity mismatch: "
                         f"{receipt.get('role')}/{receipt.get('name')} "
                         f"!= {role}/{name}")
    pid = receipt.get("pid")
    if type(pid) is not int or pid <= 0 or pid == coordinator_pid:
        raise ValueError("resident receipt pid is not a separate process")
    if receipt.get("input_sha256") != _sha(input_raw):
        raise ValueError("resident receipt input hash mismatch: "
                         "output does not answer the file it was given")
    return True


def run_round(packet, *, batch_id="resident-1", ledger_path=None,
              anchored_roots=None, workdir=None):
    tmp = None
    if workdir is None:
        tmp = tempfile.TemporaryDirectory(prefix="castle-residents-")
        work = Path(tmp.name)
        retained = False
    else:
        work = Path(workdir)
        work.mkdir(parents=True, exist_ok=True)
        if any(work.iterdir()):
            raise ValueError("resident workdir not empty: refusing to "
                             "mix rounds in one set of files")
        retained = True
    ledger_tmp = None
    if ledger_path is None:
        ledger_tmp = tempfile.TemporaryDirectory()
        ledger_path = str(Path(ledger_tmp.name) / "g.db")
    try:
        receipts = []
        gate_receipt, rec = _collect(_spawn("gate", "gate", work, {
            "packet": packet,
            "anchored_roots": None if anchored_roots is None
            else sorted(anchored_roots)}))
        receipts.append(rec)
        gate = gate_receipt["gate"]

        assignments = {bee: [] for bee in BEES}
        skipped = []
        expected = {}
        for ci, claim in enumerate(packet.get("claims", [])):
            for si, src in enumerate(claim.get("sources", [])):
                fid = f"f{ci}-{si}"
                if src.get("independent", True) is not True:
                    skipped.append({"finding": fid, "reason":
                                    "declared independent=False: "
                                    "gate dedupe honoured"})
                    continue
                bee = BEES[si % 3]
                assignment = {
                    "finding_id": fid, "ci": ci, "si": si,
                    "claim_id": claim.get("id", f"c{ci}"),
                    "claim": claim.get("claim", "claim"),
                    "quote": src.get("quote", ""),
                    "root": src.get("root", "root"),
                    "estimate": src.get("estimate"),
                    "fidelity_history": src.get("fidelity_history") or [],
                    "fidelity_scale": src.get("fidelity_scale", 1.0)}
                # Absent parents travel as explicit None (undeclared,
                # held); only a declared [] is an origin claim.
                assignment["parents"] = src.get("parents")
                assignments[bee].append(assignment)
                expected[fid] = bee

        bee_jobs = [_spawn("bee", bee, work,
                           {"assignments": assignments[bee]})
                    for bee in BEES]
        proposals = []
        for job in bee_jobs:
            receipt, rec = _collect(job)
            receipts.append(rec)
            for p in receipt.get("proposals", []):
                if p.get("bee_id") != job["name"] or \
                        expected.get(p.get("finding_id")) != job["name"]:
                    raise ValueError("bee proposal identity mismatch: "
                                     "a bee proposed outside its file")
                proposals.append(p)
        if {p["finding_id"] for p in proposals} != set(expected):
            raise ValueError("bee proposals do not cover assignments")

        dot = DotRanker(ledger_path, birds=BIRDS, quorum=2)
        proposed, refused = [], []
        for p in proposals:
            parents = p.get("parents")  # absent = undeclared, held
            try:
                if isinstance(parents, str):
                    # F5: tuple("ab") is ("a", "b") and tuple("") is
                    # (), a declared origin. Refused by name instead.
                    raise ValueError(
                        f"parents must be a list of finding ids, got "
                        f"the bare string {parents[:128]!r}: a string "
                        f"is not a list of one-character parents; "
                        f"write [\"id\"] for one parent, [] for an "
                        f"origin, null if undeclared")
                dot.propose(Finding(
                    p["finding_id"], p["bee_id"], p["claim_id"],
                    p["claim"], p["quote"], p["source_uri"],
                    p["source_hash"], p["root"], p["root"],
                    parents=None if parents is None else tuple(parents),
                    verdict="working-but-certified",
                    estimate=p.get("estimate"),
                    fidelity=p.get("fidelity", 0.5),
                    fidelity_history=tuple(
                        tuple(r) if not isinstance(r, dict) else
                        (r["estimate"], r.get("observed", r.get("outcome")))
                        for r in p.get("fidelity_history") or []),
                    fidelity_scale=p.get("fidelity_scale", 1.0)))
                proposed.append(p["finding_id"])
            except Exception as e:
                refused.append({"finding": p["finding_id"],
                                "reason": str(e)})

        bird_jobs = [_spawn("bird", bird, work, {
            "proposals": proposals, "gate_verdict": gate["verdict"]})
            for bird in BIRDS]
        votes = {}
        abstentions = {}
        for job in bird_jobs:
            receipt, rec = _collect(job)
            receipts.append(rec)
            abstentions[job["name"]] = receipt.get("abstentions", [])
            for fid in receipt.get("votes", []):
                if fid not in expected:
                    raise ValueError(f"bird {job['name']} voted for "
                                     f"unknown finding {fid!r}")
                if fid in proposed:
                    votes.setdefault(fid, []).append(job["name"])

        selection = dot.select(batch_id, votes) \
            if votes and gate["verdict"] != "BLOCKED" else {"rows": []}
        pids = [r["pid"] for r in receipts]
        return {
            "gate_verdict": gate["verdict"], "gate": gate,
            "proposed": proposed, "refused_echoes": refused,
            "skipped": skipped, "synthetic_votes": False,
            "process_split": True,
            "process_receipts": receipts,
            "distinct_pids": len(set(pids)) == len(pids),
            "files_retained": retained,
            "workdir": str(work) if retained else None,
            "independence_basis":
                "process-separated-files; roots/lineage declared",
            "votes": votes, "abstentions": abstentions,
            "selection_rows": selection.get("rows", []),
            "pending": dot.pending(),
            "rank": dot.rank(
                tuple(c.get("id", "") for c in packet.get("claims", [])),
                now=1.0) if proposed else []}
    finally:
        if tmp:
            tmp.cleanup()
        if ledger_tmp:
            ledger_tmp.cleanup()


def main(argv=None):
    packet = json.loads(Path(sys.argv[1]).read_text())
    r = run_round(packet)
    print(json.dumps({k: r[k] for k in
                      ("gate_verdict", "proposed", "refused_echoes",
                       "pending", "process_split", "distinct_pids")},
                     indent=2))
    return 0 if r["gate_verdict"] != "BLOCKED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
