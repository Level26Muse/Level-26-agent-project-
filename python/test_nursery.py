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
n8.resolve("alpha", "c1", source_id="keeper", disposition="sustained")
check("sustained returns to quarantine", n8.status("alpha") == "quarantine")
check("consuming gate: spent roots cannot re-graduate",
      not n8.promote("alpha")["eligible"])
n8.observe("a3", "alpha", "alpha", "root-fresh", observed_at=2.0,
           vector=(0.99, 0.01), cues=("alpha-cue",))
n8.promote("alpha")
check("re-graduates on a fresh root", n8.status("alpha") == "working")

# 9. Rollback is exact; tampered snapshots refused.
snap = n8.snapshot()
n8.contradict("alpha", "c2", "later doubt")
n8.observe("b2", "beta", "beta copy", "root-y", parents=("b1",),
           vector=(0.0, 1.0))
check("rollback restores hash", n8.rollback(snap) == snap["sha256"])
check("rollback restores status", n8.status("alpha") == "working")
check("rollback removes later observation", "b2" not in n8.observations)
import copy
tampered = copy.deepcopy(snap)
tampered["state"]["associations"]["alpha"]["status"] = "quarantine"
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


# 12. Grok eight invariants.
# (1) Canonical: arrival order does not change the canonical hash.
def build(order):
    n = Nursery()
    rows = [("o1", "alpha", "root-a", (1.0, 0.0)),
            ("o2", "beta", "root-b", (0.0, 1.0)),
            ("o3", "alpha", "root-z", (0.99, 0.01))]
    for i in order:
        oid, key, root, vec = rows[i]
        n.observe(oid, key, key, root, observed_at=float(i),
                  vector=vec, cues=("c",))
    return n
check("canonical hash order-independent",
      build([0, 1, 2]).canonical_hash() == build([2, 1, 0]).canonical_hash())
# (2) Supersession: tombstone retained, head canonical, no promotion.
ns = seeded()
ns.observe("a2", "alpha", "alpha", "root-z", vector=(0.99, 0.01))
ns.promote("alpha")
ns.observe("a9", "alpha-v2", "alpha revised", "root-a", vector=(1.0, 0.0))
ns.supersede("alpha", "alpha-v2", source_id="keeper")
check("superseded tombstone retained",
      ns.status("alpha") == "superseded" and "a1" in ns.observations)
check("canonical head follows supersession",
      ns.canonical_head("alpha") == "alpha-v2")
check("tombstone cannot promote", not ns.promote("alpha")["eligible"])
check("tombstone excluded from rank",
      all(r["claim_key"] != "alpha" for r in ns.rank([], now=1.0)))
for name, fn in [
        ("observe into tombstone refused",
         lambda: ns.observe("ax", "alpha", "x", "r")),
        ("double supersession refused",
         lambda: ns.supersede("alpha", "beta", source_id="k")),
        ("supersede into tombstone refused",
         lambda: ns.supersede("beta", "alpha", source_id="k")),
        ("self supersession refused",
         lambda: ns.supersede("beta", "beta", source_id="k"))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
# (3) Consuming: check consumes nothing; promote consumes; idempotent.
nc = seeded()
nc.observe("a2", "alpha", "alpha", "root-z", vector=(0.99, 0.01))
for _ in range(5):
    nc.promotion_check("alpha")
check("check consumes nothing", nc.promote("alpha")["eligible"])
promotions = nc.associations["alpha"].promotions
nc.promote("alpha")
check("re-promote working is idempotent",
      nc.associations["alpha"].promotions == promotions)
# (4) Gate terms shown, all required.
gate = seeded().promotion_check("alpha")
check("gate shows roots/fresh/consumed/margin",
      {"roots", "fresh_roots", "consumed_roots", "hopfield", "reasons"}
      <= set(gate) and gate["reasons"])
# (5) Bounds enforced everywhere.
for name, fn in [
        ("alpha bound", lambda: Nursery(alpha=1.0)),
        ("beta bound", lambda: Nursery(beta=0)),
        ("decay bound", lambda: Nursery(decay=3)),
        ("min_roots bound", lambda: Nursery(min_roots=0)),
        ("margin bound", lambda: Nursery(margin_threshold=3)),
        ("eta bound", lambda: Nursery(oja_eta=2)),
        ("observed_at bound",
         lambda: seeded().observe("z", "z", "z", "r", observed_at=-1)),
        ("strength bound",
         lambda: seeded().consolidate("alpha", "beta", source_id="k",
                                      strength=2)),
        ("decay rate bound",
         lambda: seeded().decay_edges(2, source_id="k"))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
_extreme = Nursery(tau=20, noise=0.01)
_extreme.observe("o", "c", "c", "r", observed_at=0.0)
check("probability bounded at extremes",
      0.0 <= _extreme.actr_activation("c", [], now=1e6)["probability"]
      <= 1.0)
nx = seeded()
check("diffusion mass conserved with isolated node",
      abs(sum(nx.diffusion(["alpha"]).values()) - 1.0) < 1e-9)
# (6) Echo: same-root repeats and retrieval add nothing.
ne = seeded()
before = ne.canonical_hash()
for i in range(20):
    ne.observe(f"e{i}", "alpha", "alpha", "root-a",
               parents=("a1",), vector=(1.0, 0.0))
check("echo copies add no roots",
      ne.roots_for("alpha") == frozenset({"root-a"}))
check("echo cannot promote", not ne.promote("alpha")["eligible"])
snap_e = ne.snapshot()
for _ in range(50):
    ne.retrieve((1.0, 0.0)); ne.rank(["shared"], now=10.0)
check("retrieval echo leaves snapshot hash unchanged",
      ne.snapshot()["sha256"] == snap_e["sha256"])
# (7) Hash covers config; structural inconsistency refused.
other = Nursery(beta=9.0)
try:
    other.rollback(snap_e); check("config-mismatch rollback refused", False)
except ValueError:
    check("config-mismatch rollback refused", True)
import hashlib as _h, json as _j
bad = copy.deepcopy(snap_e)
bad["state"]["associations"]["alpha"]["consumed_roots"] = ["ghost"]
bad["sha256"] = _h.sha256(_j.dumps(bad["state"], sort_keys=True)
                          .encode()).hexdigest()
try:
    ne.rollback(bad); check("rehashed inconsistency refused", False)
except ValueError:
    check("rehashed inconsistency refused", True)
# (8) Decay: activation falls with age; edge decay is status-neutral.
nd = seeded()
young = nd.actr_activation("alpha", [], now=10.0)["activation"]
old = nd.actr_activation("alpha", [], now=1000.0)["activation"]
check("activation decays with age", old < young)
nd.consolidate("alpha", "beta", source_id="keeper")
status_before = nd.status("alpha")
shrunk = nd.decay_edges(0.5, source_id="keeper")
check("edge decay halves weight",
      abs(list(shrunk.values())[0] - 0.05) < 1e-12)
check("decay changes no status", nd.status("alpha") == status_before)
check("full decay prunes edges", nd.decay_edges(1.0, source_id="k") == {})

# 13. Gemini Nursery joint: laundering / rollback / diffusion / NaN /
# tombstone / honest use.
# Honest: single corroborated claim, no rival, graduates + retrieves.
nh = Nursery()
nh.observe("h1", "only", "only", "r1", vector=(1.0, 0.0))
nh.observe("h2", "only", "only", "r2", vector=(1.0, 0.0))
check("honest single claim graduates", nh.promote("only")["eligible"]
      and nh.status("only") == "working")
check("honest single retrieve not blend",
      not nh.retrieve((1.0, 0.0))["abstain"])
check("working check already_working",
      nh.promotion_check("only")["already_working"])
# False alarm restores working, root set still spent; sustained traps.
nh.contradict("only", "f1", "false alarm")
check("false alarm restores working",
      nh.resolve("only", "f1", source_id="k") == "working")
nh.contradict("only", "f2", "real")
nh.resolve("only", "f2", source_id="k", disposition="sustained")
check("sustained needs fresh root",
      nh.status("only") == "quarantine"
      and not nh.promote("only")["eligible"])
nh.observe("h3", "only", "only", "r3", vector=(1.0, 0.0))
check("fresh root re-graduates", nh.promote("only")["eligible"])
for name, fn in [
        ("unknown resolve refused",
         lambda: nh.resolve("only", "nope", source_id="k")),
        ("duplicate contradiction refused",
         lambda: (nh.contradict("only", "d", "x"),
                  nh.contradict("only", "d", "y")))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
# Laundering: parents from another claim / tombstone, label whitespace.
nl = seeded()
for name, fn in [
        ("cross-claim parent laundering refused",
         lambda: nl.observe("x1", "alpha", "alpha", "copier",
                            parents=("b1",), vector=(1.0, 0.0))),
        ("string parents refused",
         lambda: nl.observe("x2", "alpha", "alpha", "c", parents="a1")),
        ("string cues refused",
         lambda: nl.observe("x3", "alpha", "alpha", "c", cues="shared"))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
nl.observe("w1", "alpha", "alpha", " root-a ", vector=(1.0, 0.0))
check("whitespace source is same root",
      nl.roots_for("alpha") == frozenset({"root-a"}))
# Degenerate centroid + cross-claim dimension mismatch.
ndg = Nursery()
ndg.observe("d1", "deg", "deg", "r1", vector=(1.0, 0.0))
ndg.observe("d2", "deg", "deg", "r2", vector=(-1.0, 0.0))
check("degenerate centroid blocks, no raise",
      not ndg.promote("deg")["eligible"]
      and ndg.hopfield_margin("deg")["margin_status"]
      == "degenerate_centroid")
ndm = seeded()
ndm.observe("m1", "gamma", "g", "r3", vector=(1.0, 0.0, 0.0))
try:
    ndm.promotion_check("alpha"); check("dimension mismatch refused", False)
except ValueError:
    check("dimension mismatch refused", True)
# Diffusion: negative edge does not diffuse positive; bounds/seeds.
nn = Nursery()
nn.observe("n1", "alpha", "a", "r1")
nn.observe("n2", "beta", "b", "r2")
for _ in range(50):
    nn.consolidate("alpha", "beta", source_id="k", strength=-1.0)
diff_neg = nn.diffusion(["alpha"])
check("negative edge does not diffuse",
      diff_neg["beta"] == 0.0 and abs(sum(diff_neg.values()) - 1) < 1e-9)
for name, fn in [
        ("diffusion steps bound", lambda: nn.diffusion(["alpha"], steps=0)),
        ("diffusion tol NaN refused",
         lambda: nn.diffusion(["alpha"], tol=float("nan"))),
        ("diffusion unknown seed refused",
         lambda: nn.diffusion(["alpha", "ghost"])),
        ("retrieve threshold bound",
         lambda: seeded().retrieve((1.0, 0.0), margin_threshold=-1)),
        ("bool min_roots refused", lambda: Nursery(min_roots=True)),
        ("bool beta refused", lambda: Nursery(beta=True)),
        ("bool vector refused",
         lambda: Nursery().observe("z", "z", "z", "r", vector=(True, 0))),
        ("NaN strength refused",
         lambda: nn.consolidate("alpha", "beta", source_id="k",
                                strength=float("nan")))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
# Rollback: rehashed cycle / NaN edge / fabricated roots / working.
import hashlib as _h2, json as _j2
def rehashed(state):
    return {"sha256": _h2.sha256(_j2.dumps(
        state, sort_keys=True, allow_nan=False).encode()).hexdigest(),
        "state": state}
nr = seeded()
snap_r = nr.snapshot()
def mutated(fn):
    st = copy.deepcopy(snap_r["state"]); fn(st); return rehashed(st)
rollback_breaks = [
    ("rollback supersession cycle refused", lambda st: (
        st["associations"]["alpha"].update(
            status="superseded", superseded_by="beta"),
        st["associations"]["beta"].update(
            status="superseded", superseded_by="alpha"),
        st["associations"]["alpha"].update(supersedes=["beta"]),
        st["associations"]["beta"].update(supersedes=["alpha"]))),
    ("rollback fabricated roots refused", lambda st:
        st["observations"]["a1"].update(roots=["root-a", "ghost"])),
    ("rollback fabricated working refused", lambda st:
        st["associations"]["alpha"].update(status="working")),
    ("rollback unknown edge refused", lambda st:
        st["edges"].append(["alpha", "ghost", 0.5])),
    ("rollback parent cycle refused", lambda st: (
        st["observations"]["a1"].update(parents=["a1"]))),
]
for name, fn in rollback_breaks:
    try:
        nr.rollback(mutated(fn)); check(name, False)
    except ValueError:
        check(name, True)
nan_state = copy.deepcopy(snap_r["state"])
nan_state["edges"] = [["alpha", "beta", float("nan")]]
try:
    nr.rollback({"sha256": "0" * 64, "state": nan_state})
    check("rollback NaN edge refused", False)
except ValueError:
    check("rollback NaN edge refused", True)
check("rollback honest snapshot still exact",
      nr.rollback(snap_r) == snap_r["sha256"])
# Tombstone: resolve/actr refused, head still works.
nt = seeded()
nt.contradict("alpha", "c1", "doubt")
nt.supersede("alpha", "beta", source_id="keeper")
for name, fn in [
        ("resolve tombstone refused",
         lambda: nt.resolve("alpha", "c1", source_id="k")),
        ("actr tombstone refused",
         lambda: nt.actr_activation("alpha", [], now=1.0))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)

# Supersession laundering: spent roots + contradictions travel.
nsup = Nursery()
nsup.observe("s1", "old", "x", "src-a", vector=(1.0, 0.0))
nsup.observe("s2", "old", "x", "src-b", vector=(1.0, 0.0))
nsup.promote("old")
nsup.contradict("old", "c1", "doubt")
nsup.observe("t1", "new", "x", "src-a", vector=(1.0, 0.0))
nsup.observe("t2", "new", "x", "src-b", vector=(1.0, 0.0))
nsup.supersede("old", "new", source_id="keeper")
check("supersession carries dispute", nsup.status("new") == "disputed")
nsup.resolve("new", "c1", source_id="k", disposition="sustained")
check("supersession cannot re-spend roots",
      not nsup.promote("new")["eligible"])
nsup.observe("t3", "new", "x", "src-c", vector=(1.0, 0.0))
check("successor fresh root graduates",
      nsup.promote("new")["eligible"] and nsup.status("new") == "working")
check("carried-consumed snapshot rollbacks exact",
      nsup.rollback(nsup.snapshot()) == nsup.snapshot()["sha256"])
# Tombstone ghost does not vote in ACT-R fan.
ng = Nursery()
ng.observe("g1", "live", "x", "r1", cues=("shared",))
ng.observe("g2", "dead", "x", "r2", cues=("shared",))
ng.observe("g3", "head", "x", "r3")
before_fan = ng.actr_activation("live", ["shared"], now=10.0)["association"]
ng.supersede("dead", "head", source_id="keeper")
after_fan = ng.actr_activation("live", ["shared"], now=10.0)["association"]
check("tombstone excluded from fan", after_fan > before_fan)

print(f"nursery suite ALL PASS ({PASS} checks)")
