#!/usr/bin/env python3
"""Provenance gate checks: one ladder, echo, contradiction, shape.

Withdrawal: any packet earning proven, echo earning two roots, an
open contradiction clearing, or malformed shape passing withdraws
the joint. Run: python3 python/test_provenance_gate.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from provenance_gate import check_packet, correction_scan  # noqa: E402

fails = []
checks = 0


def eq(name, got, want):
    global checks
    checks += 1
    if got != want:
        fails.append(f"{name}: got {got!r} want {want!r}")


def packet(claims, name="t"):
    return {"packet": name, "claims": claims}


SKY = "The sky is blue"
A = {"root": "a", "quote": "The sky is blue."}
B = {"root": "b", "quote": "The sky is blue today."}

# Two independent roots: Nursery working, capped one-ladder ceiling.
r = check_packet(packet([{"id": "w", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A, B]}]))
eq("two roots earned ceiling", r["claims"][0]["earned_drawer"],
   "working-but-certified")
eq("two roots nursery working", r["claims"][0]["nursery_status"],
   "working")
eq("two roots clear at ceiling", r["verdict"], "CLEAR TO POST")
eq("receipt hash len", len(r["receipt_sha256"]), 64)

# One ladder: claiming proven blocks however many roots.
r = check_packet(packet([{"id": "w", "claim": SKY, "drawer": "proven",
                          "sources": [A, B]}]))
eq("proven claim blocked", r["verdict"], "BLOCKED")
eq("proven never earned", r["claims"][0]["earned_drawer"],
   "working-but-certified")

# Echo: same root twice is one witness, Nursery stays quarantined.
echo = {"root": "one", "quote": "The sky is blue today."}
r = check_packet(packet([{"id": "x", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "one",
                                       "quote": "The sky is blue."},
                                      echo]}]))
eq("echo one root", r["claims"][0]["roots"], ["one"])
eq("echo quarantined", r["claims"][0]["nursery_status"], "quarantine")

# Open contradiction disputes and blocks even with two roots.
r = check_packet(packet([{"id": "y", "claim": SKY, "drawer": "reported",
                          "sources": [A, B],
                          "contradictions": [
                              {"id": "c1", "reason": "grey at dawn",
                               "source": "checker"}]}]))
eq("contradiction earned", r["claims"][0]["earned_drawer"], "disputed")
eq("contradiction blocked", r["verdict"], "BLOCKED")

# Resolved contradiction does not dispute.
r = check_packet(packet([{"id": "y", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [A, B],
                          "contradictions": [
                              {"id": "c1", "reason": "grey at dawn",
                               "source": "checker", "resolved": True}]}]))
eq("resolved contradiction clears", r["verdict"], "CLEAR TO POST")

# Guard: hypothetical quote does not corroborate; cap + eyeball.
r = check_packet(packet([{"id": "z", "claim": SKY, "drawer": "reported",
                          "sources": [{"root": "a", "quote":
                                       "Suppose the sky were blue, "
                                       "rain falls."}]}]))
eq("hypothetical capped", r["claims"][0]["earned_drawer"],
   "working-but-certified")
eq("hypothetical blocked at reported", r["verdict"], "BLOCKED")

# No sources: refused, blocked.
r = check_packet(packet([{"id": "n", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": []}]))
eq("no sources refused", r["claims"][0]["earned_drawer"], "refused")
eq("no sources blocked", r["verdict"], "BLOCKED")

# Shape: duplicate ids, unknown drawer, empty quote, non-bool flags.
r = check_packet(packet([
    {"id": "d", "claim": SKY, "drawer": "working-but-certified",
     "sources": [A]},
    {"id": "d", "claim": SKY, "drawer": "working-but-certified",
     "sources": [B]}]))
eq("duplicate id blocked", r["verdict"], "BLOCKED")
eq("duplicate id named", any("duplicate" in e
                             for e in r["shape_errors"]), True)
r = check_packet(packet([{"id": "u", "claim": SKY, "drawer": "certain",
                          "sources": [A]}]))
eq("unknown drawer blocked", r["verdict"], "BLOCKED")
r = check_packet(packet([{"id": "e", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "a", "quote": "  "}]}]))
eq("empty quote blocked", r["verdict"], "BLOCKED")
r = check_packet(packet([{"id": "f", "claim": SKY,
                          "drawer": "working-but-certified",
                          "sources": [{"root": "a",
                                       "quote": "The sky is blue.",
                                       "independent": "yes"}]}]))
eq("non-bool independent blocked", r["verdict"], "BLOCKED")
r = check_packet({"packet": "empty", "claims": []})
eq("empty packet blocked", r["verdict"], "BLOCKED")
r = check_packet({"packet": "junk", "claims": "nope"})
eq("junk claims blocked", r["verdict"], "BLOCKED")

# Correction scan: terms + the word correction both required.
with tempfile.TemporaryDirectory() as td:
    report = Path(td) / "report.md"
    report.write_text("News only, no debt named.\n")
    eq("scan missing", correction_scan(report, ["prisoner"]),
       (["prisoner"], False))
    report.write_text("Correction: prisoner count fixed.\n")
    eq("scan clear", correction_scan(report, ["prisoner"]),
       ([], True))
    # CLI exit codes on a clear packet and a blocked scan.
    pkt = Path(td) / "packet.json"
    pkt.write_text(json.dumps(packet(
        [{"id": "w", "claim": SKY, "drawer": "working-but-certified",
          "sources": [A, B]}])))
    p = subprocess.run([sys.executable, str(HERE / "provenance_gate.py"),
                        str(pkt)], capture_output=True, text=True)
    eq("cli clear exit", p.returncode, 0)
    p = subprocess.run([sys.executable, str(HERE / "provenance_gate.py"),
                        "--correction-scan", str(report),
                        "--terms", "BepiColombo"],
                       capture_output=True, text=True)
    eq("cli correction exit", p.returncode, 1)

print("FAIL\n" + "\n".join(fails) if fails
      else f"ALL PASS ({checks} checks)")
sys.exit(1 if fails else 0)
