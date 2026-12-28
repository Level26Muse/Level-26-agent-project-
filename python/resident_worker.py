#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-21
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""One resident, one process, one input file, one output file.

Roles are deliberately narrow: gate grades a packet, a bee turns its
assigned packet sources into proposals, a bird votes on proposal
files by its own stated criterion. No role holds Dot's writer, the
Nursery, or another resident's memory. The coordinator only passes
files and validates receipts (role, name, pid, input hash).

Boundary: process separation is not authentication. Same host, same
user, same code can forge files; receipts prove which process wrote
what in an honest run, not who a resident *is*. Roots, lineage and
fidelity history remain declared custody claims.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provenance_gate import check_packet  # noqa: E402
from swarm_math import measured_fidelity  # noqa: E402

BIRDS = ("gather", "sift", "check")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _gate(payload):
    anchored = payload.get("anchored_roots")
    return {"gate": check_packet(
        payload["packet"],
        anchored_roots=None if anchored is None else set(anchored))}


def _bee(name, payload):
    proposals = []
    for a in payload.get("assignments", []):
        quote = a.get("quote", "")
        history = a.get("fidelity_history") or []
        measured = measured_fidelity(
            history, scale=a.get("fidelity_scale", 1.0))
        proposals.append({
            "finding_id": a["finding_id"], "bee_id": name,
            "claim_id": a.get("claim_id", "claim"),
            "claim": a.get("claim", "claim"), "quote": quote,
            "root": a.get("root", "root"),
            "source_uri": f"packet://{a.get('root','root')}/{a['ci']}/{a['si']}",
            "source_hash": _sha(quote.encode())[:16],
            # Only explicit [] declares an origin. Absent parents
            # stay undeclared (None) and are held, never minted
            # into an origin by a default; named parents stay named.
            "parents": a.get("parents"),
            "estimate": a.get("estimate"),
            "fidelity": measured["fidelity"] if measured["n"] else 0.5,
            "fidelity_basis": measured["basis"] if measured["n"] else "declared",
            "fidelity_n": measured["n"],
            "fidelity_history": history,
            "fidelity_scale": a.get("fidelity_scale", 1.0),
        })
    return {"proposals": proposals}


def _bird(name, payload):
    votes, abstentions = [], []
    blocked = payload.get("gate_verdict") == "BLOCKED"
    for p in payload.get("proposals", []):
        fid = p["finding_id"]
        if blocked:
            abstentions.append({"finding_id": fid,
                                "reason": "gate BLOCKED: no selection"})
            continue
        if p.get("parents") is None:
            abstentions.append({"finding_id": fid,
                                "reason": "lineage undeclared"})
            continue
        if p.get("parents"):
            abstentions.append({"finding_id": fid,
                                "reason": "named parents not admitted yet"})
            continue
        if name == "gather":
            ok = bool(str(p.get("quote", "")).strip()
                      and str(p.get("claim", "")).strip())
            why = "quote/claim present" if ok else "empty quote/claim"
        elif name == "sift":
            ok = bool(str(p.get("root", "")).strip()
                      and p.get("parents") == [])
            why = "declared origin root" if ok else "no declared origin"
        elif name == "check":
            hash_ok = _sha(str(p.get("quote", "")).encode())[:16] \
                == p.get("source_hash")
            hist = p.get("fidelity_history") or []
            if hist:
                m = measured_fidelity(
                    hist, scale=p.get("fidelity_scale", 1.0))
                fid_ok = abs(m["fidelity"] - float(p["fidelity"])) < 1e-12 \
                    and p.get("fidelity_basis") == "measured-history"
            else:
                fid_ok = p.get("fidelity_basis") == "declared"
            ok = hash_ok and fid_ok
            why = "hash+fidelity basis recompute" if ok else \
                "hash or fidelity basis mismatch"
        else:
            raise ValueError(f"unknown bird {name!r}")
        if ok:
            votes.append(fid)
        else:
            abstentions.append({"finding_id": fid, "reason": why})
    return {"votes": votes, "abstentions": abstentions}


def run(role, name, input_path, output_path):
    raw = Path(input_path).read_bytes()
    payload = json.loads(raw)
    if role == "gate":
        body = _gate(payload)
    elif role == "bee":
        body = _bee(name, payload)
    elif role == "bird":
        if name not in BIRDS:
            raise ValueError(f"bird must be one of {BIRDS}")
        body = _bird(name, payload)
    else:
        raise ValueError(f"unknown role {role!r}")
    receipt = {"role": role, "name": name, "pid": os.getpid(),
               "input_sha256": _sha(raw), **body}
    out = Path(output_path)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_text(json.dumps(receipt, sort_keys=True) + "\n")
    tmp.replace(out)  # atomic: coordinator never reads a half file
    return receipt


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--role", required=True, choices=("gate", "bee", "bird"))
    ap.add_argument("--name", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args(argv)
    run(args.role, args.name, args.input, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
