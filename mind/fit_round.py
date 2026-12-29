"""First fitting: Claude's door on the keeper's corrected coat.

One Nursery, two doors. The keeper's InventorMind (as corrected by
Leaf Wick's diffs) perceives and invents; Claude's NurserySeat files
the independent witness the invention needs, through her docket; her
seat's store then carries the Nursery's snapshot across a restart,
and a fresh coat reads the standing back. Neither draft edited.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/hatch/workspace/proactivity/repo-rollback-guard-2026-12-22/repo/python")
sys.path.insert(0, "/home/hatch/workspace/castle-mind-keeper-version")
sys.path.insert(0, "/home/hatch/workspace/castle-mind-claude-version")

from nursery import Nursery
from inventor_mind import InventorMind
from mind import NurserySeat

store = Path("/tmp/fit_store.json")
if store.exists():
    store.unlink()

nursery = Nursery()
coat = InventorMind(nursery=nursery)
seat = NurserySeat("/home/hatch/workspace/proactivity/repo-rollback-guard-2026-12-22/repo",
                   store=store, nursery=nursery)

first = coat.see("gate-sticks-in-frost",
                 "The farm gate sticks when the frost is hard.",
                 "sensor-a", parents=(), vector=(1.0, 0.0))
second = coat.see("gate-sticks-in-frost",
                  "Gate would not move this morning; frost on the hinge.",
                  "sensor-b", parents=(first,), independent=True,
                  vector=(1.0, 0.0))
metal = coat.see("metal-shrinks-in-cold",
                 "Steel contracts measurably below -20C.",
                 "handbook", parents=(), vector=(0.0, 1.0))
born = coat.invent(
    "frost-sticking-is-contraction", (second, metal),
    "Join of 'gate-sticks-in-frost' and 'metal-shrinks-in-cold': "
    "the gate sticks in frost because the hinge metal contracts "
    "and binds.",
    vector=(0.7071, 0.7071))
print("coat offers, one root ->",
      coat.offer_for_standing("frost-sticking-is-contraction",
                              "only its inventor has seen it"))

# Her door files the witness mine cannot file for itself.
seat.file([{"do": "observe",
            "args": {"obs_id": "seat-witness-1",
                     "claim_key": "frost-sticking-is-contraction",
                     "content": "Measured the hinge cold: clearance gone "
                                "at -18C, back at thaw.",
                     "source_id": "seat-witness",
                     "parents": [born], "independent": True}}])
print("seat filed:", seat.filed, "refusals:", seat.refusals)
print("coat offers, witnessed ->",
      coat.offer_for_standing("frost-sticking-is-contraction",
                              "a birth root offers; two roots stand"))

# Her store carries the whole Nursery across a restart.
seat.save()
saved = json.loads(store.read_text(encoding="utf-8"))
nursery2 = Nursery()
nursery2.rollback(saved["snapshot"])
coat2 = InventorMind(nursery=nursery2)
print("after restart, fresh coat reads status:",
      nursery2.status("frost-sticking-is-contraction"))
print("FIT ROUND DONE")
