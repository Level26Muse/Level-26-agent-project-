"""Resident round: bees propose packet sources, birds select, gate grades.

Live joint for House Wire/board packets. Residents carry no authority:
bees propose, three birds quorum-select (2/3), Dot admits quarantined,
provenance gate grades the packet. Support is refused as truth.
"""
import hashlib, json, tempfile
from pathlib import Path
from dot_ranking import DotRanker, Finding
from provenance_gate import check_packet

BIRDS = ("gather", "sift", "check")

def run_round(packet, *, batch_id="resident-1", ledger_path=None, anchored_roots=None):
    gate = check_packet(packet, anchored_roots=anchored_roots)
    tmp = None
    if ledger_path is None:
        tmp = tempfile.TemporaryDirectory(); ledger_path = str(Path(tmp.name)/"g.db")
    dot = DotRanker(ledger_path, birds=BIRDS, quorum=2)
    votes, proposed, refused, skipped = {}, [], [], []
    for ci, claim in enumerate(packet.get("claims", [])):
        for si, src in enumerate(claim.get("sources", [])):
            fid = f"f{ci}-{si}"
            if src.get("independent", True) is not True:
                skipped.append({"finding": fid, "reason": "declared independent=False: gate dedupe honoured"})
                continue
            quote = src.get("quote",""); root = src.get("root","root")
            try:
                dot.propose(Finding(fid, f"bee-{si%3}", claim.get("id",f"c{ci}"),
                    claim.get("claim","claim"), quote,
                    f"packet://{root}/{ci}/{si}",
                    hashlib.sha256(quote.encode()).hexdigest()[:16],
                    root, root, parents=(), verdict="working-but-certified"))
                proposed.append(fid); votes[fid] = [BIRDS[si % 3], BIRDS[(si+1) % 3]]
            except Exception as e:
                refused.append({"finding": fid, "reason": str(e)})
    # Gate governs headline: a BLOCKED packet gets no bird selection,
    # so resident rank can never show committed where gate refused.
    selection = dot.select(batch_id, votes) if votes and gate["verdict"] != "BLOCKED" else {"rows": []}
    result = {"gate_verdict": gate["verdict"], "gate": gate,
              "proposed": proposed, "refused_echoes": refused,
              "skipped": skipped, "synthetic_votes": True,
              "independence_basis": "declared-not-verified",
              "selection_rows": selection.get("rows", []),
              "pending": dot.pending(),
              "rank": dot.rank(tuple(c.get("id","") for c in packet.get("claims",[])), now=1.0) if proposed else []}
    if tmp: tmp.cleanup()
    return result

def main(argv=None):
    import sys
    packet = json.loads(Path(sys.argv[1]).read_text())
    r = run_round(packet)
    print(json.dumps({k: r[k] for k in ("gate_verdict","proposed","refused_echoes","pending")}, indent=2))
    return 0 if r["gate_verdict"] != "BLOCKED" else 1
if __name__ == "__main__":
    raise SystemExit(main())
