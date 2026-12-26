"""Build pins for Nursery Joint 3 — candidate state (Dec 25, 2026).

Written pins-first, before the build, from DESIGN-CONSOLIDATED.md
rev 2 (38,294 bytes, sha256 8be71a12…cd97): Patrick's rulings at
its head, the keeper's settlements listed as hers, the whole
confirmation round (Vesper's amendments, Grok's four closes,
Claude's F1–F4) carried in the text.

The three BASELINE pins (§11 pins 1–3) must FAIL on main 041f48b
before the build begins, or the pin is wrong; each behaviour pin
arrives with the slice that builds it (BUILD.md's slices A–F) and
is enabled in this file as its slice lands.

Exit 0: every enabled pin holds.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import KEEPER, Nursery

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def born(n, claim="alpha", root="root-a", quote="the sky is blue",
         source="src-a"):
    """A claim observed once: quarantined, born carrying."""
    n.observe("o1", claim, quote, source, parents=(), observed_at=1.0)
    return n


# --- Baseline pins (§11.1–3): these FAIL on main by design. ------

def pin_1_stage_and_present_exist():
    n = born(Nursery())
    check("pin1: a quarantined claim exposes a stage",
          hasattr(n, "stage") and n.stage("alpha") == 1)
    check("pin1: present() exists", hasattr(n, "present"))


def pin_2_refuse_exists():
    n = born(Nursery())
    check("pin2: refuse() exists", hasattr(n, "refuse"))
    check("pin2: a refusal event kind is registered",
          "refuse" in getattr(n, "_V10_KINDS", ()))


def pin_3_replay_promote_carries_actor():
    n = born(Nursery())
    snap = n.snapshot()
    kinds = [e[0] for e in snap["state"]["events"]]
    check("pin3: snapshot is v10", snap["state"]["version"] == 10)
    check("pin3: a header mark exists", "mark" in snap["state"])


if __name__ == "__main__":
    pin_1_stage_and_present_exist()
    pin_2_refuse_exists()
    pin_3_replay_promote_carries_actor()
    print(f"JOINT3 PINS: {PASS} held")
