#!/usr/bin/env python3
"""Falsifiable Nursery tests.

Pre-stated withdrawal: withdraw the Nursery joint if any of these is
accepted by an outside run -- (1) a claim graduates on one lineage
root, however many copies; (2) activation/diffusion ranking alone
promotes anything; (3) a contradiction fails to demote ``working``;
(4) rollback does not restore the exact snapshot hash; (5) retrieval
changes any edge weight or status; (6) a near-tie Hopfield blend is
returned as a named memory instead of an abstention. Genuine arm:
two independent roots, no contradiction, separated geometry must
graduate; disputed associations must stay rankable for investigation
and re-graduate after resolution.
"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import Nursery  # noqa: E402

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def seeded():
    n = Nursery()
    n.observe("a1", "alpha", "alpha", "root-a", observed_at=0.0,
              vector=(1.0, 0.0), cues=("shared", "alpha-cue"))
    n.observe("b1", "beta", "beta", "root-b", observed_at=0.0,
              vector=(0.0, 1.0), cues=("shared",))
    return n


# 1. Copies are one witness: lineage, not source count.
n = seeded()
for i in range(2, 12):
    n.observe(f"a{i}", "alpha", "alpha copy", f"copier-{i}",
              parents=("a1",), observed_at=float(i),
              vector=(1.0, 0.0), cues=("shared",))
check("ten copies one root", n.roots_for("alpha") == frozenset({"root-a"}))
check("one root cannot graduate", not n.promote("alpha")["eligible"])
check("still quarantine", n.status("alpha") == "quarantine")

# 2. Independent roots + separation graduate.
n.observe("a12", "alpha", "alpha", "root-z", observed_at=12.0,
          vector=(0.99, 0.01), cues=("alpha-cue",))
check("two roots eligible", n.promote("alpha")["eligible"])
check("graduated working", n.status("alpha") == "working")

# 3. Activation ranks but never promotes.
n2 = seeded()
for i in range(50):
    n2.observe(f"a{i+2}", "alpha", "alpha copy", f"copier-{i}",
               parents=("a1",), observed_at=100.0 + i,
               vector=(1.0, 0.0), cues=("shared", "alpha-cue"))
ranked = n2.rank(["alpha-cue"], now=200.0, seed_claims=["alpha"])
check("hot claim ranks first", ranked[0]["claim_key"] == "alpha")
check("ranking did not promote", n2.status("alpha") == "quarantine")
actr = n2.actr_activation("alpha", ["alpha-cue"], now=200.0)
check("actr probability in (0,1)", 0.0 < actr["probability"] < 1.0)

# 4. Fan penalty: a cue pointing at everything points weakly.
n3 = Nursery()
n3.observe("x1", "x", "x", "r1", observed_at=0.0, cues=("rare", "common"))
n3.observe("y1", "y", "y", "r2", observed_at=0.0, cues=("common",))
n3.observe("z1", "z", "z", "r3", observed_at=0.0, cues=("common",))
rare = n3.actr_activation("x", ["rare"], now=10.0)["association"]
common = n3.actr_activation("x", ["common"], now=10.0)["association"]
check("fan penalises common cue", rare > common)
check("fan arithmetic", abs((rare - common) - math.log(3)) < 1e-12)

# 5. Base level: frequency and recency both count, power-law decay.
n4 = Nursery()
n4.observe("old", "old-claim", "old", "r1", observed_at=0.0)
n4.observe("new", "new-claim", "new", "r2", observed_at=99.0)
old_b = n4.actr_activation("old-claim", [], now=100.0)["base_level"]
new_b = n4.actr_activation("new-claim", [], now=100.0)["base_level"]
check("recent outranks old at equal count", new_b > old_b)

# 6. Diffusion: restart keeps mass near seeds, sums to one.
n5 = seeded()
n5.observe("g1", "gamma", "gamma", "root-g", observed_at=0.0,
           vector=(-1.0, 0.0), cues=("gamma-cue",))
diff = n5.diffusion(["alpha"])
check("diffusion sums to one", abs(sum(diff.values()) - 1.0) < 1e-9)
check("seed keeps most mass", diff["alpha"] > diff["beta"] > diff["gamma"])

# 7. Hopfield margin: separated graduates, blended abstains.
n6 = Nursery(margin_threshold=0.05)
n6.observe("p1", "p", "p", "r1", vector=(1.0, 0.0))
n6.observe("p2", "p", "p", "r2", vector=(1.0, 0.0))
n6.observe("q1", "q", "q", "r3", vector=(0.999, 0.01))
check("near-duplicate rival blocks graduation",
      not n6.promote("p")["eligible"])
blend = n6.retrieve((1.0, 0.005))
check("blend abstains", blend["abstain"])
n7 = seeded()
hit = n7.retrieve((1.0, 0.0))
check("separated cue retrieves", not hit["abstain"]
      and hit["ranked"][0]["claim_key"] == "alpha")
check("self mass dominates", hit["ranked"][0]["mass"] > 0.99)

# 8. Contradiction demotes; disputed stays investigable; re-graduates.
n8 = seeded()
n8.observe("a2", "alpha", "alpha", "root-z", observed_at=1.0,
           vector=(0.99, 0.01), cues=("alpha-cue",))
n8.promote("alpha")
check("working before contradiction", n8.status("alpha") == "working")
n8.contradict("alpha", "c1", "rival report")
check("contradiction demotes", n8.status("alpha") == "disputed")
check("disputed still rankable",
      any(r["claim_key"] == "alpha"
          for r in n8.rank(["alpha-cue"], now=10.0)))
check("disputed cannot promote", not n8.promote("alpha")["eligible"])
n8.resolve("alpha", "c1")
check("resolved returns to quarantine", n8.status("alpha") == "quarantine")
n8.promote("alpha")
check("re-graduates on same evidence", n8.status("alpha") == "working")

# 9. Rollback is exact; tampered snapshots refused.
snap = n8.snapshot()
n8.contradict("alpha", "c2", "later doubt")
n8.observe("b2", "beta", "beta copy", "root-y", parents=("b1",),
           vector=(0.0, 1.0))
check("rollback restores hash", n8.rollback(snap) == snap["sha256"])
check("rollback restores status", n8.status("alpha") == "working")
check("rollback removes later observation", "b2" not in n8.observations)
tampered = {"sha256": snap["sha256"],
            "state": {**snap["state"], "retrievals": 999}}
try:
    n8.rollback(tampered)
    check("tampered snapshot refused", False)
except ValueError:
    check("tampered snapshot refused", True)

# 10. Retrieval is read-only; consolidation is explicit and capped.
n9 = seeded()
before = dict(n9.edges)
for _ in range(20):
    n9.retrieve((1.0, 0.0))
    n9.rank(["shared"], now=10.0, seed_claims=["alpha"])
check("retrieval changes no edges", n9.edges == before)
check("retrieval changes no status", n9.status("alpha") == "quarantine")
for _ in range(200):
    weight = n9.consolidate("alpha", "beta", source_id="keeper")
check("oja consolidation capped", weight <= n9.edge_cap)
check("consolidation logged with provenance",
      any(e[0] == "consolidate" and e[3] == "keeper" for e in n9.events))

# 11. Provenance refusals.
for name, fn in [
        ("anonymous observation refused",
         lambda: seeded().observe("z", "z", "z", "")),
        ("unknown parent refused",
         lambda: seeded().observe("z", "z", "z", "r", parents=("nope",))),
        ("duplicate id refused",
         lambda: seeded().observe("a1", "z", "z", "r")),
        ("zero vector refused",
         lambda: seeded().observe("z", "z", "z", "r", vector=(0.0, 0.0)))]:
    try:
        fn()
        check(name, False)
    except ValueError:
        check(name, True)

print(f"nursery suite ALL PASS ({PASS} checks)")
