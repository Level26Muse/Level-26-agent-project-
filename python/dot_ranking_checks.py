"""Pins for the Grok-audit Dot breaks (Dec 31, 2026): D1 and D2.

Kept beside test_dot_ranking.py rather than inside it, so the
326-check battery the Nursery battery counts stays exactly 326;
these checks pin what the audit broke, in the same style.

D1: promote() promoted a claim whose every countable support
stood retracted -- rank() hid it, the gate signed it anyway.
D2: gate_crossings was plain SQLite outside the hash chain --
a directly inserted row was honoured while verify()["chain"]
stayed True -- and the crossing was committed before
nursery.promote ran, so a SIGKILL mid-crossing left the
phantom row the promote docstring warns about.

Run: python3 dot_ranking_checks.py
"""
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from dot_ranking import DotRanker, _finding  # noqa: E402

C = 0


def check(name, cond):
    global C
    C += 1
    if not cond:
        print(f"FAIL {name}")
        sys.exit(1)
    print(f"  ok {name}")


def happy_dot(td, name="g.db"):
    dot = DotRanker(str(Path(td) / name))
    dot.propose(_finding("f1", "bee-1"))
    dot.select("b1", {"f1": ["gather", "sift"]})
    dot.propose(_finding("f5", "bee-3", family="satellite",
                         source="sat-a", at=2.0,
                         quote="Satellite pass: the sky "
                               "is blue over the field"))
    dot.select("b5", {"f5": ["gather", "sift"]})
    return dot


def pin_d1_retracted_never_promotes():
    with tempfile.TemporaryDirectory() as td:
        dot = happy_dot(td)
        w = dot._writer
        rows = [d for d in w._rows()
                if d.get("claim_id") == "sky"
                and d.get("relation") == "supports"
                and d.get("verdict") in ("proven",
                                         "working-but-certified")
                and (d.get("support") or 0) > 0]
        for i, d in enumerate(rows):
            w.retract(dot._token, entry_hash=d["entry_hash"],
                      claim_id="sky", grader="keeper",
                      reason="pin", ts=f"t9{i}")
        assert w.standing("sky") == "retracted"
        refused = False
        try:
            dot.promote("sky")
        except ValueError:
            refused = True
        check("D1: retracted claim refused at the gate",
              refused and dot.nursery.status("sky") == "quarantine")
        check("D1: rank() and promote() agree -- the claim "
              "the ranker hides is not promoted",
              [r["claim_key"] for r in dot.rank(("sky",), now=3.0)]
              == [])


def pin_d1_unsupported_never_promotes():
    with tempfile.TemporaryDirectory() as td:
        dot = DotRanker(str(Path(td) / "g.db"))
        # Attribution: admitted for investigation, verdict
        # disputed -- a gate packet exists, but no countable
        # support ever stood.
        dot.propose(_finding(
            "f3", "bee-1", claim="rain", text="Rain is falling",
            quote="John says rain is falling today",
            family="wire", source="wire-a", vector=(0.0, 1.0),
            cues=("rain",)))
        dot.select("b3", {"f3": ["gather", "check"]})
        assert dot.gate_packet_hash("rain") is not None
        assert dot._writer.standing("rain") == "unsupported"
        refused = False
        try:
            dot.promote("rain")
        except ValueError:
            refused = True
        check("D1: unsupported claim refused at the gate", refused)


def pin_d2_forged_row_not_honoured():
    with tempfile.TemporaryDirectory() as td:
        dot = happy_dot(td)
        db = sqlite3.connect(str(Path(td) / "g.db"))
        db.execute("INSERT INTO gate_crossings "
                   "(claim_key, packet_hash) VALUES (?, ?)",
                   ("forged-claim", "f" * 64))
        db.commit()
        db.close()
        check("D2: a directly planted crossing row is not "
              "honoured",
              dot.gate_crossing_recorded("forged-claim",
                                         "f" * 64) is False)
        v = dot.verify()
        check("D2: verify() covers the crossings -- a forged "
              "row breaks its chain",
              v["gate_crossings"] is False and v["chain"] is False)


def pin_d2_honest_crossing_chain():
    with tempfile.TemporaryDirectory() as td:
        dot = happy_dot(td)
        ph = dot.gate_packet_hash("sky")
        r = dot.promote("sky")
        check("D2: an executed crossing records, chained",
              r["eligible"]
              and dot.gate_crossing_recorded("sky", ph))
        v = dot.verify()
        check("D2: verify() green over honest crossings",
              v["gate_crossings"] is True and v["chain"] is True)
        # The chain is in the ledger file, not the instance:
        # a fresh Dot on the same path honours the crossing.
        dot2 = DotRanker(str(Path(td) / "g.db"))
        check("D2: the crossing survives a reopen, verified "
              "from the file",
              dot2.gate_crossing_recorded("sky", ph)
              and dot2.verify()["gate_crossings"] is True)


_CHILD = r"""
import sys, time
sys.path.insert(0, sys.argv[2])
from dot_ranking import DotRanker, _finding
dot = DotRanker(sys.argv[1] + "/g.db")
dot.propose(_finding("f1", "bee-1"))
dot.select("b1", {"f1": ["gather", "sift"]})
dot.propose(_finding("f5", "bee-3", family="satellite",
                     source="sat-a", at=2.0,
                     quote="Satellite pass: the sky "
                           "is blue over the field"))
dot.select("b5", {"f5": ["gather", "sift"]})
def slow(*a, **k):
    print("CHILD READY", flush=True)
    time.sleep(60)
dot.nursery.promote = slow
dot.promote("sky")
"""


def pin_d2_kill_leaves_no_phantom():
    with tempfile.TemporaryDirectory() as td:
        child = subprocess.Popen(
            [sys.executable, "-c", _CHILD, td, str(HERE)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        line = child.stdout.readline()
        assert "CHILD READY" in line, line
        child.kill()  # SIGKILL: no cleanup can run
        child.wait()
        dot = DotRanker(str(Path(td) / "g.db"))
        ph = dot.gate_packet_hash("sky")
        check("D2: a kill mid-crossing leaves no phantom row",
              dot.gate_crossing_recorded("sky", ph) is False)


if __name__ == "__main__":
    pin_d1_retracted_never_promotes()
    pin_d1_unsupported_never_promotes()
    pin_d2_forged_row_not_honoured()
    pin_d2_honest_crossing_chain()
    pin_d2_kill_leaves_no_phantom()
    print(f"dot_ranking_checks: {C} checks, ALL PASS")
