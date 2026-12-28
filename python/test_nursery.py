#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-19
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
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
from nursery import Association, Nursery, SNAPSHOT_VERSION  # noqa: E402
from nursery import migrate_legacy_snapshot as _migrate  # noqa: E402

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


def seeded():
    n = Nursery()
    n.observe("a1", "alpha", "alpha", "root-a", observed_at=0.0,
              vector=(1.0, 0.0), cues=("shared", "alpha-cue"), parents=())
    n.observe("b1", "beta", "beta", "root-b", observed_at=0.0,
              vector=(0.0, 1.0), cues=("shared",), parents=())
    return n


def supersede_as_keeper(n, old, new, root, reason="revised"):
    """The unified fence (Dec 25, 2026): a root of the old claim
    files the request, the keeper executes. Stands in for the
    keeper-alone supersessions these fixtures were written
    against; the mechanics under test are unchanged."""
    n.request_supersession(old, new, source_id=root, reason=reason)
    return n.supersede(old, new, source_id="keeper", reason=reason)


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
# (Fix round 4 amendment: setup promotes in this file name the
# claim's birth root -- promotion requires standing, and an
# unattributed setup call no longer promotes. The checks still
# read the promotion terms exactly as written.)
n.observe("a12", "alpha", "alpha", "root-z", observed_at=12.0,
          vector=(0.99, 0.01), cues=("alpha-cue",), parents=())
check("two roots eligible",
      n.promote("alpha", actor="root-a")["eligible"])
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
n3.observe("x1", "x", "x", "r1", observed_at=0.0, cues=("rare", "common"), parents=())
n3.observe("y1", "y", "y", "r2", observed_at=0.0, cues=("common",), parents=())
n3.observe("z1", "z", "z", "r3", observed_at=0.0, cues=("common",), parents=())
rare = n3.actr_activation("x", ["rare"], now=10.0)["association"]
common = n3.actr_activation("x", ["common"], now=10.0)["association"]
check("fan penalises common cue", rare > common)
check("fan arithmetic", abs((rare - common) - math.log(3)) < 1e-12)

# 5. Base level: frequency and recency both count, power-law decay.
n4 = Nursery()
n4.observe("old", "old-claim", "old", "r1", observed_at=0.0, parents=())
n4.observe("new", "new-claim", "new", "r2", observed_at=99.0, parents=())
old_b = n4.actr_activation("old-claim", [], now=100.0)["base_level"]
new_b = n4.actr_activation("new-claim", [], now=100.0)["base_level"]
check("recent outranks old at equal count", new_b > old_b)

# 6. Diffusion: restart keeps mass near seeds, sums to one.
n5 = seeded()
n5.observe("g1", "gamma", "gamma", "root-g", observed_at=0.0,
           vector=(-1.0, 0.0), cues=("gamma-cue",), parents=())
diff = n5.diffusion(["alpha"])
check("diffusion sums to one", abs(sum(diff.values()) - 1.0) < 1e-9)
check("seed keeps most mass", diff["alpha"] > diff["beta"] > diff["gamma"])

# 7. Hopfield margin: separated graduates, blended abstains.
n6 = Nursery(margin_threshold=0.05)
n6.observe("p1", "p", "p", "r1", vector=(1.0, 0.0), parents=())
n6.observe("p2", "p", "p", "r2", vector=(1.0, 0.0), parents=())
n6.observe("q1", "q", "q", "r3", vector=(0.999, 0.01), parents=())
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
           vector=(0.99, 0.01), cues=("alpha-cue",), parents=())
n8.promote("alpha", actor="root-a")
check("working before contradiction", n8.status("alpha") == "working")
n8.contradict("alpha", "c1", "rival report", source_id="keeper")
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
           vector=(0.99, 0.01), cues=("alpha-cue",), parents=())
n8.promote("alpha", actor="root-a")
check("re-graduates on a fresh root", n8.status("alpha") == "working")

# 9. Rollback is exact; tampered snapshots refused.
snap = n8.snapshot()
n8.contradict("alpha", "c2", "later doubt", source_id="keeper")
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
         lambda: seeded().observe("z", "z", "z", "", parents=())),
        ("unknown parent refused",
         lambda: seeded().observe("z", "z", "z", "r", parents=("nope",))),
        ("duplicate id refused",
         lambda: seeded().observe("a1", "z", "z", "r", parents=())),
        ("zero vector refused",
         lambda: seeded().observe("z", "z", "z", "r", vector=(0.0, 0.0), parents=()))]:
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
                  vector=vec, cues=("c",), parents=())
    return n
check("canonical hash order-independent",
      build([0, 1, 2]).canonical_hash() == build([2, 1, 0]).canonical_hash())
# (2) Supersession: tombstone retained, head canonical, no promotion.
ns = seeded()
ns.observe("a2", "alpha", "alpha", "root-z", vector=(0.99, 0.01), parents=())
ns.promote("alpha", actor="root-a")
ns.observe("a9", "alpha-v2", "alpha revised", "root-a", vector=(1.0, 0.0), parents=())
supersede_as_keeper(ns, "alpha", "alpha-v2", "root-a")
check("superseded tombstone retained",
      ns.status("alpha") == "superseded" and "a1" in ns.observations)
check("canonical head follows supersession",
      ns.canonical_head("alpha") == "alpha-v2")
check("tombstone cannot promote", not ns.promote("alpha")["eligible"])
check("tombstone excluded from rank",
      all(r["claim_key"] != "alpha" for r in ns.rank([], now=1.0)))
for name, fn in [
        ("observe into tombstone refused",
         lambda: ns.observe("ax", "alpha", "x", "r", parents=())),
        ("double supersession refused",
         lambda: ns.supersede("alpha", "beta", source_id="keeper", reason="revised")),
        ("supersede into tombstone refused",
         lambda: ns.supersede("beta", "alpha", source_id="keeper", reason="revised")),
        ("self supersession refused",
         lambda: ns.supersede("beta", "beta", source_id="keeper", reason="revised"))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
# (3) Consuming: check consumes nothing; promote consumes; idempotent.
nc = seeded()
nc.observe("a2", "alpha", "alpha", "root-z", vector=(0.99, 0.01), parents=())
for _ in range(5):
    nc.promotion_check("alpha")
check("check consumes nothing",
      nc.promote("alpha", actor="root-a")["eligible"])
promotions = nc.associations["alpha"].promotions
nc.promote("alpha", actor="root-a")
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
         lambda: seeded().observe("z", "z", "z", "r", observed_at=-1, parents=())),
        ("strength bound",
         lambda: seeded().consolidate("alpha", "beta", source_id="keeper",
                                      strength=2)),
        ("decay rate bound",
         lambda: seeded().decay_edges(2, source_id="keeper"))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
_extreme = Nursery(tau=20, noise=0.01)
_extreme.observe("o", "c", "c", "r", observed_at=0.0, parents=())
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
canonical_e = ne.canonical_hash()
for _ in range(50):
    ne.retrieve((1.0, 0.0)); ne.rank(["shared"], now=10.0)
check("retrieval echo leaves canonical hash unchanged",
      ne.canonical_hash() == canonical_e)
check("retrievals counted in snapshot",
      ne.snapshot()["state"]["retrievals"] == 50)
check("rollback restores retrieval count",
      ne.rollback(snap_e) == snap_e["sha256"] and ne.retrievals == 0)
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
check("full decay prunes edges", nd.decay_edges(1.0, source_id="keeper") == {})

# 13. Gemini Nursery joint: laundering / rollback / diffusion / NaN /
# tombstone / honest use.
# Honest: single corroborated claim, no rival, graduates + retrieves.
nh = Nursery()
nh.observe("h1", "only", "only", "r1", vector=(1.0, 0.0), parents=())
nh.observe("h2", "only", "only", "r2", vector=(1.0, 0.0), parents=())
check("honest single claim graduates",
      nh.promote("only", actor="r1")["eligible"]
      and nh.status("only") == "working")
check("honest single retrieve not blend",
      not nh.retrieve((1.0, 0.0))["abstain"])
check("working check already_working",
      nh.promotion_check("only")["already_working"])
# False alarm restores working, root set still spent; sustained traps.
nh.contradict("only", "f1", "false alarm", source_id="keeper")
check("false alarm restores working",
      nh.resolve("only", "f1", source_id="keeper") == "working")
nh.contradict("only", "f2", "real", source_id="keeper")
nh.resolve("only", "f2", source_id="keeper", disposition="sustained")
check("sustained needs fresh root",
      nh.status("only") == "quarantine"
      and not nh.promote("only")["eligible"])
nh.observe("h3", "only", "only", "r3", vector=(1.0, 0.0), parents=())
check("fresh root re-graduates",
      nh.promote("only", actor="r1")["eligible"])
for name, fn in [
        ("unknown resolve refused",
         lambda: nh.resolve("only", "nope", source_id="keeper")),
        ("duplicate contradiction refused",
         lambda: (nh.contradict("only", "d", "x", source_id="keeper"),
                  nh.contradict("only", "d", "y", source_id="keeper")))]:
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
         lambda: nl.observe("x3", "alpha", "alpha", "c", cues="shared", parents=()))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
nl.observe("w1", "alpha", "alpha", " root-a ", vector=(1.0, 0.0), parents=())
check("whitespace source is same root",
      nl.roots_for("alpha") == frozenset({"root-a"}))
# Degenerate centroid + cross-claim dimension mismatch.
ndg = Nursery()
ndg.observe("d1", "deg", "deg", "r1", vector=(1.0, 0.0), parents=())
ndg.observe("d2", "deg", "deg", "r2", vector=(-1.0, 0.0), parents=())
check("degenerate centroid blocks, no raise",
      not ndg.promote("deg")["eligible"]
      and ndg.hopfield_margin("deg")["margin_status"]
      == "degenerate_centroid")
ndm = seeded()
try:
    ndm.observe("m1", "gamma", "g", "r3", vector=(1.0, 0.0, 0.0), parents=())
    check("dimension mismatch refused", False)
except ValueError:
    check("dimension mismatch refused", True)
# Diffusion: negative strength decays to zero, never negative; bounds/seeds.
nn = Nursery()
nn.observe("n1", "alpha", "a", "r1", parents=())
nn.observe("n2", "beta", "b", "r2", parents=())
for _ in range(50):
    nn.consolidate("alpha", "beta", source_id="keeper", strength=-1.0)
diff_neg = nn.diffusion(["alpha"])
check("negative strength from zero stays zero, does not diffuse",
      diff_neg["beta"] == 0.0 and abs(sum(diff_neg.values()) - 1) < 1e-9)
for name, fn in [
        ("diffusion steps bound", lambda: nn.diffusion(["alpha"], steps=0)),
        ("diffusion tol NaN refused",
         lambda: nn.diffusion(["alpha"], tol=float("nan"))),
        ("diffusion unknown seed refused",
         lambda: nn.diffusion(["alpha", "ghost"])),
        ("retrieve threshold bound",
         lambda: seeded().retrieve((1.0, 0.0), margin_threshold=-1)),
        ("retrieve threshold NaN refused",
         lambda: seeded().retrieve((1.0, 0.0),
                                   margin_threshold=float("nan"))),
        ("retrieve threshold inf refused",
         lambda: seeded().retrieve((1.0, 0.0),
                                   margin_threshold=float("inf"))),
        ("retrieve threshold above 2 refused",
         lambda: seeded().retrieve((1.0, 0.0), margin_threshold=2.5)),
        ("retrieve threshold string refused",
         lambda: seeded().retrieve((1.0, 0.0), margin_threshold="0.5")),
        ("retrieve threshold bool refused",
         lambda: seeded().retrieve((1.0, 0.0), margin_threshold=True)),
        ("bool min_roots refused", lambda: Nursery(min_roots=True)),
        ("bool beta refused", lambda: Nursery(beta=True)),
        ("bool vector refused",
         lambda: Nursery().observe("z", "z", "z", "r", vector=(True, 0), parents=())),
        ("NaN strength refused",
         lambda: nn.consolidate("alpha", "beta", source_id="keeper",
                                strength=float("nan")))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
# Invariant 4: the [0, 2] boundaries are valid thresholds, and the
# stored gate parameter is validated at the point of use too -- a
# mutated NaN stored threshold must not silently disable abstention.
_nb = seeded()
check("retrieve threshold 0.0 accepted",
      isinstance(_nb.retrieve((1.0, 0.0), margin_threshold=0.0), dict))
check("retrieve threshold 2.0 accepted",
      isinstance(_nb.retrieve((1.0, 0.0), margin_threshold=2.0), dict))
_nm = seeded()
_nm.margin_threshold = float("nan")
try:
    _nm.retrieve((1.0, 0.0))
    check("mutated stored threshold refused", False)
except ValueError:
    check("mutated stored threshold refused", True)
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
nt.contradict("alpha", "c1", "doubt", source_id="keeper")
supersede_as_keeper(nt, "alpha", "beta", "root-a")
for name, fn in [
        ("resolve tombstone refused",
         lambda: nt.resolve("alpha", "c1", source_id="keeper")),
        ("actr tombstone refused",
         lambda: nt.actr_activation("alpha", [], now=1.0))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)

# Invariant 2a (Gemini): resolve never acts on a tombstone, live or
# in rollback replay. Live resolve already refused; the replay branch
# of _replay_events did not -- a rehashed snapshot whose event log
# resolved a contradiction on the superseded claim was accepted,
# quietly clearing the tombstone's retained dispute record while the
# head still carried it. Pin the whole class.
import hashlib as _h2a, json as _j2a


def _rehashed(snap):
    blob = _j2a.dumps(snap["state"], sort_keys=True,
                      allow_nan=False).encode()
    snap["sha256"] = _h2a.sha256(blob).hexdigest()
    return snap


n2a = seeded()
n2a.contradict("alpha", "c1", "doubt", source_id="keeper")
supersede_as_keeper(n2a, "alpha", "beta", "root-a")
_ev_before = list(n2a.events)
try:
    n2a.resolve("alpha", "c1", source_id="keeper")
    check("2a resolve tombstone raises", False)
except ValueError as _e2a:
    check("2a resolve tombstone raises", True)
    check("2a error names canonical head", "'beta'" in str(_e2a))
check("2a refused resolve appends no event", n2a.events == _ev_before)
check("2a refused resolve mutates nothing",
      "c1" in n2a.associations["alpha"].contradictions
      and "c1" in n2a.associations["beta"].contradictions
      and n2a.associations["alpha"].status == "superseded"
      and n2a.associations["beta"].status == "disputed")
try:
    n2a.resolve("alpha", "c1", source_id="keeper",
                disposition="sustained")
    check("2a sustained resolve tombstone refused", False)
except ValueError:
    check("2a sustained resolve tombstone refused", True)
n2a.resolve("beta", "c1", source_id="keeper")
check("2a resolve on head still works",
      "c1" not in n2a.associations["beta"].contradictions)
check("2a honest snapshot rollback exact",
      n2a.rollback(n2a.snapshot()) == n2a.snapshot()["sha256"])
# Two-level chain: the error names the canonical head, not the
# direct successor.
n2b = Nursery()
n2b.observe("u1", "one", "x", "src-a", vector=(1.0, 0.0), parents=())
n2b.observe("u2", "one", "x", "src-b", vector=(1.0, 0.0), parents=())
n2b.contradict("one", "c1", "doubt", source_id="keeper")
n2b.observe("v1", "two", "x", "src-a", vector=(0.0, 1.0), parents=())
supersede_as_keeper(n2b, "one", "two", "src-a", "r1")
n2b.observe("w1", "three", "x", "src-a", vector=(1.0, 1.0), parents=())
supersede_as_keeper(n2b, "two", "three", "src-a", "r2")
try:
    n2b.resolve("one", "c1", source_id="keeper")
    check("2a chain resolve raises", False)
except ValueError as _e2b:
    check("2a chain resolve raises", True)
    check("2a chain error names canonical head",
          "'three'" in str(_e2b))
# Replay: a rehashed snapshot resolving on the tombstone is refused,
# even with the claimed state adjusted to replay's own arithmetic.
n2c = seeded()
n2c.contradict("alpha", "c1", "doubt", source_id="keeper")
supersede_as_keeper(n2c, "alpha", "beta", "root-a")
_forged2a = copy.deepcopy(n2c.snapshot())
_forged2a["state"]["events"].append(
    ["resolve", "alpha", "c1", "keeper", "false_alarm"])
_forged2a["state"]["associations"]["alpha"]["contradictions"] = {}
try:
    Nursery().rollback(_rehashed(_forged2a))
    check("2a rehashed resolve-on-tombstone rollback refused", False)
except ValueError:
    check("2a rehashed resolve-on-tombstone rollback refused", True)
check("2a honest tombstone snapshot rollback exact",
      Nursery().rollback(n2c.snapshot()) == n2c.snapshot()["sha256"])

# Supersession laundering: spent roots + contradictions travel.
nsup = Nursery()
nsup.observe("s1", "old", "x", "src-a", vector=(1.0, 0.0), parents=())
nsup.observe("s2", "old", "x", "src-b", vector=(1.0, 0.0), parents=())
nsup.promote("old", actor="src-a")
nsup.contradict("old", "c1", "doubt", source_id="keeper")
nsup.observe("t1", "new", "x", "src-a", vector=(1.0, 0.0), parents=())
nsup.observe("t2", "new", "x", "src-b", vector=(1.0, 0.0), parents=())
supersede_as_keeper(nsup, "old", "new", "src-a")
check("supersession carries dispute", nsup.status("new") == "disputed")
nsup.resolve("new", "c1", source_id="keeper", disposition="sustained")
check("supersession cannot re-spend roots",
      not nsup.promote("new")["eligible"])
nsup.observe("t3", "new", "x", "src-c", vector=(1.0, 0.0), parents=())
check("successor fresh root graduates",
      nsup.promote("new", actor="src-a")["eligible"]
      and nsup.status("new") == "working")
check("carried-consumed snapshot rollbacks exact",
      nsup.rollback(nsup.snapshot()) == nsup.snapshot()["sha256"])
# Tombstone ghost does not vote in ACT-R fan.
ng = Nursery()
ng.observe("g1", "live", "x", "r1", cues=("shared",), parents=())
ng.observe("g2", "dead", "x", "r2", cues=("shared",), parents=())
ng.observe("g3", "head", "x", "r3", parents=())
before_fan = ng.actr_activation("live", ["shared"], now=10.0)["association"]
supersede_as_keeper(ng, "dead", "head", "r2")
after_fan = ng.actr_activation("live", ["shared"], now=10.0)["association"]
check("tombstone excluded from fan", after_fan > before_fan)

# 14. Probe joint II: canonical labels, chain re-spend, rollback
# history/margin/types, vector scaling, rank generator, cue cap.
np2 = seeded()
np2.observe("c1", "alpha", "alpha", "Root-A", vector=(1.0, 0.0), parents=())
np2.observe("c2", "alpha", "alpha", "root-a\u200b", vector=(1.0, 0.0), parents=())
check("case/zero-width source is same root",
      np2.roots_for("alpha") == frozenset({"root-a"})
      and not np2.promote("alpha")["eligible"])
for name, fn in [
        ("empty content refused",
         lambda: seeded().observe("z", "z", "", "r", parents=())),
        ("zero-width claim refused",
         lambda: Nursery().observe("z", "\u200b", "x", "r", parents=())),
        ("falsy vector refused",
         lambda: Nursery().observe("z", "z", "x", "r", vector=0, parents=())),
        ("dict vector refused",
         lambda: Nursery().observe("z", "z", "x", "r",
                                   vector={1: 9, 0: 9}, parents=())),
        ("huge int beta refused as ValueError",
         lambda: Nursery(beta=10 ** 400)),
        ("cue count bound",
         lambda: Nursery().observe(
             "z", "z", "x", "r",
             cues=tuple(f"cue-{i}" for i in range(129)), parents=()))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
def _child_before_parent():
    n = Nursery()
    n.observe("p", "a", "x", "r1", observed_at=100.0, parents=())
    return n.observe("c", "a", "x", "r2", parents=("p",),
                     observed_at=0.0)
try:
    _child_before_parent(); check("child predates parent refused", False)
except ValueError:
    check("child predates parent refused", True)
# Vector scaling: huge and tiny both normalise, never zero-store.
nv = Nursery()
nv.observe("v1", "big", "x", "r1", vector=(1e308, 1e308), parents=())
nv.observe("v2", "tiny", "x", "r2", vector=(1e-320, 0.0), parents=())
check("huge vector normalised not zero",
      abs(nv.observations["v1"].vector[0] - 2 ** -0.5) < 1e-12)
check("tiny vector normalised",
      nv.observations["v2"].vector == (1.0, 0.0))
# Consuming gate across a supersession chain cannot re-spend.
nchain = Nursery()
for oid, claim, root in [("a1", "a", "s1"), ("a2", "a", "s2")]:
    nchain.observe(oid, claim, "x", root, vector=(1.0, 0.0), parents=())
nchain.promote("a", actor="s1")
for oid, claim, root in [("b1", "b", "s3"), ("b2", "b", "s4")]:
    nchain.observe(oid, claim, "x", root, vector=(1.0, 0.0), parents=())
supersede_as_keeper(nchain, "a", "b", "s1")
nchain.promote("b", actor="s3")
check("chain consumed union kept",
      nchain.associations["b"].consumed_roots
      == frozenset({("s1", "s1"), ("s2", "s2"), ("s3", "s3"), ("s4", "s4")}))
for oid, claim, root in [("c1", "c", "s1"), ("c2", "c", "s2")]:
    nchain.observe(oid, claim, "x", root, vector=(1.0, 0.0), parents=())
supersede_as_keeper(nchain, "b", "c", "s3")
check("chain cannot re-spend ancestor roots",
      not nchain.promote("c")["eligible"])
# Invariant 3: rollback must refuse a consumed set shrunk below the
# recursive supersession union, however the events are ordered.
snap_chain = nchain.snapshot()
def chain_mutated(fn):
    st = copy.deepcopy(snap_chain["state"]); fn(st)
    return {"sha256": _h2.sha256(_j2.dumps(
        st, sort_keys=True, allow_nan=False).encode()).hexdigest(),
        "state": st}
check("chain snapshot rollbacks exact",
      nchain.rollback(snap_chain) == snap_chain["sha256"])
try:
    nchain.rollback(chain_mutated(
        lambda st: st["associations"]["c"].update(
            consumed_roots=["s3", "s4"])))
    check("rollback refuses consumed shrunk at head", False)
except ValueError:
    check("rollback refuses consumed shrunk at head", True)
try:
    nchain.rollback(chain_mutated(
        lambda st: (st["associations"]["b"].update(
            consumed_roots=["s3", "s4"]),
            st["associations"]["c"].update(
                consumed_roots=["s3", "s4"]))))
    check("rollback refuses consumed shrunk mid-chain", False)
except ValueError:
    check("rollback refuses consumed shrunk mid-chain", True)
def _reorder_supersede(st):
    ev = st["events"]
    idx = [i for i, e in enumerate(ev) if e[0] == "supersede"]
    ev[idx[0]], ev[idx[1]] = ev[idx[1]], ev[idx[0]]
    st["associations"]["c"].update(consumed_roots=["s1", "s2"])
try:
    nchain.rollback(chain_mutated(_reorder_supersede))
    check("rollback refuses reordered supersede events", False)
except ValueError:
    check("rollback refuses reordered supersede events", True)
nrestore = Nursery()
check("rollback head still cannot re-spend after honest restore",
      nrestore.rollback(snap_chain) == snap_chain["sha256"]
      and not nrestore.promote("c")["eligible"])
# Disjoint-root supersession: the successor holds none of the old
# claim's observations and shares none of its roots; the spent roots
# it carries are justified by the recursive supersedes union alone,
# so an honest snapshot of that shape must roll back exact -- and a
# consumed root justified by neither own observations nor any
# supersede ancestor must still be refused.
ndis = Nursery()
ndis.observe("d1", "old", "x", "w1", vector=(1.0, 0.0), parents=())
ndis.observe("d2", "old", "x", "w2", vector=(1.0, 0.0), parents=())
ndis.promote("old", actor="w1")
ndis.observe("e1", "new", "x", "v1", vector=(0.0, 1.0), parents=())
ndis.observe("e2", "new", "x", "v2", vector=(0.0, 1.0), parents=())
supersede_as_keeper(ndis, "old", "new", "w1")
ndis.promote("new", actor="v1")
check("disjoint successor carries spent roots",
      ndis.associations["new"].consumed_roots
      == frozenset({("w1", "w1"), ("w2", "w2"), ("v1", "v1"), ("v2", "v2")}))
snap_dis = ndis.snapshot()
ndis_r = Nursery()
check("disjoint-root snapshot rollbacks exact",
      ndis_r.rollback(snap_dis) == snap_dis["sha256"]
      and ndis_r.associations["new"].consumed_roots
      == frozenset({("w1", "w1"), ("w2", "w2"), ("v1", "v1"), ("v2", "v2")})
      and ndis_r.status("new") == "working")
# Carry-only successor: never promoted, consumed is purely carried.
ncarry = Nursery()
ncarry.observe("f1", "old", "x", "u1", vector=(1.0, 0.0), parents=())
ncarry.observe("f2", "old", "x", "u2", vector=(1.0, 0.0), parents=())
ncarry.promote("old", actor="u1")
ncarry.observe("g1", "new", "x", "t1", vector=(0.0, 1.0), parents=())
supersede_as_keeper(ncarry, "old", "new", "u1")
snap_carry = ncarry.snapshot()
ncarry_r = Nursery()
check("carry-only disjoint snapshot rollbacks exact",
      ncarry_r.rollback(snap_carry) == snap_carry["sha256"]
      and ncarry_r.associations["new"].consumed_roots
      == frozenset({("u1", "u1"), ("u2", "u2")}))
# Two-level disjoint chain: grandchild carries both ancestors' roots.
ndeep = Nursery()
ndeep.observe("h1", "a", "x", "p1", vector=(1.0, 0.0), parents=())
ndeep.observe("h2", "a", "x", "p2", vector=(1.0, 0.0), parents=())
ndeep.promote("a", actor="p1")
ndeep.observe("i1", "b", "x", "q1", vector=(1.0, 0.0), parents=())
ndeep.observe("i2", "b", "x", "q2", vector=(1.0, 0.0), parents=())
supersede_as_keeper(ndeep, "a", "b", "p1")
ndeep.promote("b", actor="q1")
ndeep.observe("j1", "c", "x", "r1", vector=(0.0, 1.0), parents=())
ndeep.observe("j2", "c", "x", "r2", vector=(0.0, 1.0), parents=())
supersede_as_keeper(ndeep, "b", "c", "q1")
ndeep.promote("c", actor="r1")
snap_deep = ndeep.snapshot()
ndeep_r = Nursery()
check("two-level disjoint chain rollbacks exact",
      ndeep_r.rollback(snap_deep) == snap_deep["sha256"]
      and ndeep_r.associations["c"].consumed_roots
      == frozenset({("p1", "p1"), ("p2", "p2"), ("q1", "q1"), ("q2", "q2"), ("r1", "r1"), ("r2", "r2")}))
_dis_forged = copy.deepcopy(snap_dis["state"])
_dis_forged["associations"]["new"].update(
    consumed_roots=["ghost-root", "v1", "v2", "w1", "w2"])
try:
    ndis_r.rollback(rehashed(_dis_forged))
    check("rollback refuses unjustified consumed root", False)
except ValueError:
    check("rollback refuses unjustified consumed root", True)
# Carried contradiction collision never overwrites successor's own.
ncoll = Nursery()
ncoll.observe("o1", "old", "x", "r1", parents=())
ncoll.observe("n1", "new", "x", "r2", parents=())
ncoll.contradict("old", "c1", "old doubt", source_id="keeper")
ncoll.contradict("new", "c1", "new doubt", source_id="keeper")
ncoll.contradict("new", "old:c1", "new prefixed doubt", source_id="keeper")
supersede_as_keeper(ncoll, "old", "new", "r1")
check("carried contradiction collision keeps all",
      {v["reason"] for v in
       ncoll.associations["new"].contradictions.values()}
      == {"old doubt", "new doubt", "new prefixed doubt"})
check("supersede reason logged",
      any(e[0] == "supersede" and e[5] == "revised"
          for e in ncoll.events))
# Rank generator serves every claim; empty rank validates now.
nrank = seeded()
rows = nrank.rank((c for c in ["shared"]), now=10.0)
check("rank generator not exhausted",
      len(rows) == 2
      and abs(rows[0]["actr"] - rows[1]["actr"]) < 1e-12)
try:
    Nursery().rank(None, now=float("nan"))
    check("empty rank validates inputs", False)
except ValueError:
    check("empty rank validates inputs", True)
# Shared cues: one link however many; decay does not veto cue link.
ncue = Nursery()
ncue.observe("a", "a", "x", "r1",
             cues=tuple(f"shared-{i}" for i in range(10)), parents=())
ncue.observe("b", "b", "x", "r2",
             cues=tuple(f"shared-{i}" for i in range(10)), parents=())
ncue.observe("c", "c", "x", "r3", cues=("shared-0",), parents=())
diff_cue = ncue.diffusion(["a"], steps=1)
check("shared cue count capped at one link",
      abs(diff_cue["b"] - diff_cue["c"]) < 1e-12)
nveto = Nursery()
nveto.observe("a", "a", "x", "r1", cues=("x",), parents=())
nveto.observe("b", "b", "x", "r2", cues=("x",), parents=())
for _ in range(50):
    nveto.consolidate("a", "b", source_id="keeper", strength=-1.0)
check("negative strength decays edge, shared-cue link remains",
      nveto.edges[("a", "b")] == 0.0
      and nveto.diffusion(["a"], steps=1)["b"] > 0.0)
# ACT-R: future excluded, probability open interval at saturation.
nfut = Nursery(decay=2.0, tau=-20.0, noise=1e-9)
nfut.observe("f1", "f", "x", "r1", observed_at=1000.0, parents=())
try:
    nfut.actr_activation("f", [], now=0.0)
    check("future-only activation refused", False)
except ValueError:
    check("future-only activation refused", True)
p_sat = nfut.actr_activation("f", [], now=1000.0)["probability"]
check("probability strictly inside (0,1)", 0.0 < p_sat < 1.0)
# Retrieve: degenerate named + abstains; failed retrieve not counted.
ndeg2 = Nursery()
ndeg2.observe("d1", "deg", "x", "r1", vector=(1.0, 0.0), parents=())
ndeg2.observe("d2", "deg", "x", "r2", vector=(-1.0, 0.0), parents=())
ndeg2.observe("e1", "ok", "x", "r3", vector=(0.0, 1.0), parents=())
ret = ndeg2.retrieve((0.0, 1.0))
check("retrieve abstains on degenerate present",
      ret["abstain"] and "deg" in ret["reason"])
before_ret = ndeg2.retrievals
try:
    ndeg2.retrieve((1.0, 0.0, 0.0))
except ValueError:
    pass
check("failed retrieve not counted", ndeg2.retrievals == before_ret)
# Rollback probe breaks: disputed_from fabrication, promotions
# decoupling, margin-blind working, erased/nonsense events, demotion
# fabrication, tombstone edge, dimension mismatch, non-canonical types.
def rehashed2(state):
    return {"sha256": _h2.sha256(_j2.dumps(
        state, sort_keys=True, allow_nan=False).encode()).hexdigest(),
        "state": state}
nr2 = Nursery()
nr2.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0), parents=())
nr2.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0), parents=())
nr2.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0), parents=())
nr2.promote("alpha", actor="root-a")
snap2 = nr2.snapshot()
def mutated2(fn):
    st = copy.deepcopy(snap2["state"]); fn(st); return rehashed2(st)
rollback_breaks2 = [
    ("rollback disputed_from fabrication refused", lambda st: (
        st["observations"]["a2"].update(parents=["a1"],
                                       roots=["root-a"]),
        st["associations"]["alpha"].update(
            status="disputed", disputed_from="working",
            contradictions={"c1": "x"}, promotions=0, demotions=0,
            consumed_roots=[]),
        st["events"].__setitem__(
            slice(None), [e for e in st["events"]
                          if e[0] != "promote"]))),
    ("rollback promotions decoupled refused", lambda st:
        st["associations"]["beta"].update(promotions=5,
                                          consumed_roots=[])),
    ("rollback margin-blind working refused", lambda st:
        st["observations"]["b1"].update(vector=[1.0, 0.0])),
    ("rollback erased events refused", lambda st:
        st["events"].__setitem__(slice(None), [])),
    ("rollback nonsense event refused", lambda st:
        st["events"].append(["promote", "beta", "extra"])),
    ("rollback demotions fabricated refused", lambda st:
        st["associations"]["alpha"].update(demotions=999)),
    ("rollback unsorted observation_ids refused", lambda st:
        st["associations"]["alpha"].update(
            observation_ids=["a2", "a1"])),
    ("rollback int observed_at refused", lambda st:
        st["observations"]["a1"].update(observed_at=0)),
    ("rollback float version refused", lambda st:
        st["__setitem__"] if False else st.update(version=3.0)),
    ("rollback int config refused", lambda st:
        st["config"].update(beta=8)),
    ("rollback dimension mismatch refused", lambda st:
        st["observations"]["b1"].update(vector=[0.0, 0.0, 1.0])),
    ("rollback degenerate working refused", lambda st:
        st["observations"]["a2"].update(vector=[-1.0, 0.0])),
]
for name, fn in rollback_breaks2:
    try:
        nr2.rollback(mutated2(fn)); check(name, False)
    except ValueError:
        check(name, True)
check("rollback honest still exact after breaks",
      nr2.rollback(snap2) == snap2["sha256"]
      and nr2.status("alpha") == "working")
# Tombstone edge: live supersede migrates edges to head.
nedge = seeded()
nedge.observe("g1", "gamma", "x", "root-g", vector=(-1.0, 0.0), parents=())
nedge.consolidate("alpha", "gamma", source_id="keeper")
supersede_as_keeper(nedge, "alpha", "beta", "root-a")
check("edges migrate off tombstone",
      all("alpha" not in key for key in nedge.edges)
      and ("beta", "gamma") in nedge.edges)
check("migrated-edge snapshot rollbacks exact",
      nedge.rollback(nedge.snapshot()) == nedge.snapshot()["sha256"])
# Deep lineage rolls back iteratively.
ndeep = Nursery()
ndeep.observe("d0", "deep", "x", "r1", parents=())
for i in range(1, 3000):
    ndeep.observe(f"d{i}", "deep", "x", "copier",
                  parents=(f"d{i-1}",), observed_at=float(i))
snap_deep = ndeep.snapshot()
check("deep chain rollback exact",
      ndeep.rollback(snap_deep) == snap_deep["sha256"])

# --- Hermes joint: P1 verifier, P4 authority, P8 provenance,
# P11 consolidation echo, margin latch, validator fuzz. ---
# P1 genuine arm: declared independent verifier contributes root;
# undeclared child remains a copy.
np1 = Nursery()
np1.observe("a1", "claim", "x", "s1", vector=(1.0, 0.0), parents=())
np1.observe("a2", "claim", "verified x", "s2", parents=("a1",),
            independent=True, vector=(1.0, 0.0))
check("independent verifier is a root",
      np1.roots_for("claim") == {"s1", "s2"}
      and np1.promote("claim", actor="s1")["eligible"])
check("independent snapshot rollbacks exact",
      np1.rollback(np1.snapshot()) == np1.snapshot()["sha256"])
np1b = Nursery()
np1b.observe("a1", "claim", "x", "s1", parents=())
np1b.observe("a2", "claim", "copy x", "s2", parents=("a1",))
check("undeclared child still a copy",
      np1b.roots_for("claim") == {"s1"}
      and not np1b.promote("claim")["eligible"])
# P4: rival cannot be censored into junk by a stranger; margin
# blocker stands. Supersession travels the unified fence (Dec
# 25, 2026): a root of the old claim files, the keeper executes
# -- a single root of a promoted claim executes nothing alone.
# Honest successor still promotes.
np4 = Nursery()
np4.observe("r1", "rival", "x", "root-r1", vector=(1.0, 0.1), parents=())
np4.observe("r2", "rival", "x", "root-r2", vector=(1.0, 0.1), parents=())
np4.promote("rival", actor="root-r1")
np4.observe("t1", "target", "x", "root-t1", vector=(1.0, 0.0), parents=())
np4.observe("t2", "target", "x", "root-t2", vector=(1.0, 0.0), parents=())
np4.observe("j1", "junk", "junk", "mallory", parents=())
check("near-duplicate target blocked before attack",
      not np4.promotion_check("target")["eligible"])
for name, fn in [
        ("stranger supersede rival refused", lambda:
         np4.supersede("rival", "junk", source_id="mallory",
                       reason="because")),
        ("successor author supersede refused", lambda:
         np4.supersede("rival", "target", source_id="root-t1",
                       reason="mine now")),
        ("supersede without reason refused", lambda:
         np4.supersede("rival", "junk", source_id="keeper")),
        ("supersede blank reason refused", lambda:
         np4.supersede("rival", "junk", source_id="keeper",
                       reason="  "))]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
check("rival margin-demoted not censored, target still blocked",
      np4.status("rival") == "quarantine"
      and np4.associations["rival"].margin_demoted
      and not np4.promote("target")["eligible"])
_p4_filed = np4.supersede("rival", "target", source_id="root-r1",
                          reason="rival withdrawn by its root")
check("a single root of a promoted claim files, not executes",
      isinstance(_p4_filed, tuple)
      and _p4_filed[0] == "supersede_request"
      and np4.status("rival") == "quarantine")
np4.supersede("rival", "target", source_id="keeper",
              reason="rival withdrawn by its root")
check("old-root supersession clears margin, target promotes",
      np4.promote("target", actor="root-t1")["eligible"]
      and np4.status("target") == "working")
# P8: contradict carries contradictor; resolve authority split.
np8 = Nursery()
np8.observe("o1", "claim", "x", "alice", vector=(1.0, 0.0), parents=())
np8.observe("o2", "claim", "x", "bob", vector=(1.0, 0.0), parents=())
np8.promote("claim", actor="alice")
for name, fn in [
        ("contradict empty reason refused", lambda:
         np8.contradict("claim", "c0", "", source_id="mallory")),
        ("contradict without source refused", lambda:
         np8.contradict("claim", "c0", "doubt"))]:
    try:
        fn(); check(name, False)
    except (ValueError, TypeError):
        check(name, True)
np8.contradict("claim", "c1", "genuine doubt", source_id="carol")
check("contradictor recorded",
      np8.associations["claim"].contradictions["c1"]
      == {"reason": "genuine doubt", "source_id": "carol",
          "source_keys": ("carol", "carol")})
for name, fn in [
        ("owner cannot clear genuine doubt", lambda:
         np8.resolve("claim", "c1", source_id="alice")),
        ("stranger cannot clear doubt", lambda:
         np8.resolve("claim", "c1", source_id="mallory")),
        ("contradictor cannot sustain own doubt", lambda:
         np8.resolve("claim", "c1", source_id="carol",
                     disposition="sustained")),
        ("resolve without source refused", lambda:
         np8.resolve("claim", "c1"))]:
    try:
        fn(); check(name, False)
    except (ValueError, TypeError):
        check(name, True)
check("contradictor withdrawal restores working",
      np8.resolve("claim", "c1", source_id="carol") == "working")
np8.contradict("claim", "c2", "spam doubt", source_id="mallory")
check("keeper sustained spends root set",
      np8.resolve("claim", "c2", source_id="keeper",
                  disposition="sustained") == "quarantine"
      and not np8.promote("claim")["eligible"])
check("provenance snapshot rollbacks exact",
      np8.rollback(np8.snapshot()) == np8.snapshot()["sha256"])
# P11: one source, fifty calls, one push; fresh source pushes;
# decay epoch lets the same source push again.
np11 = seeded()
first = np11.consolidate("alpha", "beta", source_id="same")
for _ in range(49):
    last = np11.consolidate("alpha", "beta", source_id="same")
check("consolidation echo one push", first == last and first < 0.2)
second = np11.consolidate("alpha", "beta", source_id="other")
check("fresh source pushes again", second > first)
np11.decay_edges(0.5, source_id="keeper")
third = np11.consolidate("alpha", "beta", source_id="same")
check("decay epoch reopens source", third > second * 0.5)
check("edge-source snapshot rollbacks exact",
      np11.rollback(np11.snapshot()) == np11.snapshot()["sha256"])
# Margin latch: rival arriving demotes working; separation
# returning restores; honest snapshot rollbacks throughout.
nlatch = Nursery()
nlatch.observe("a1", "alpha", "x", "s1", vector=(1.0, 0.0), parents=())
nlatch.observe("a2", "alpha", "x", "s2", vector=(1.0, 0.0), parents=())
nlatch.promote("alpha", actor="s1")
nlatch.observe("b1", "beta", "near x", "s3", vector=(1.0, 0.01), parents=())
check("rival arrival demotes working (not latched)",
      nlatch.status("alpha") == "quarantine"
      and nlatch.associations["alpha"].margin_demoted)
check("latched-state snapshot rollbacks exact",
      nlatch.rollback(nlatch.snapshot()) == nlatch.snapshot()["sha256"])
nlatch.observe("b2", "beta", "far x", "s4", vector=(0.0, 1.0),
               observed_at=1.0, parents=())
nlatch.observe("b3", "beta", "far x", "s5", vector=(0.0, 1.0),
               observed_at=2.0, parents=())
check("separation returning restores working",
      nlatch.status("alpha") == "working")
# Validator fuzz (Hermes bar): 1000 random public-API sequences,
# snapshot-rollback identical hash, zero honest refusals, and no
# working claim without a passing gate after any sequence.
import random as _random
_rng = _random.Random(26)
_fuzz_refusals = 0
_fuzz_gate_breaks = 0
for _seq in range(1000):
    _n = Nursery()
    _claims = [f"c{i}" for i in range(4)]
    _oid = 0
    for _step in range(14):
        _op = _rng.randrange(9)
        _claim = _rng.choice(_claims)
        try:
            if _op <= 2:
                _oid += 1
                _ang = _rng.random() * 6.283185307179586
                import math as _math
                _n.observe(f"o{_oid}", _claim, "x",
                           _rng.choice(["s1", "s2", "s3", "keeper"]),
                           observed_at=float(_step),
                           vector=(_math.cos(_ang), _math.sin(_ang)),
                           cues=("cue",), parents=())
            elif _op == 3:
                _n.promote(_claim)
            elif _op == 4:
                _n.contradict(_claim, f"k{_seq}-{_step}", "doubt",
                              source_id="carol")
            elif _op == 5:
                _open = list(_n.associations.get(
                    _claim, Association(_claim)).contradictions)
                if _open:
                    _n.resolve(_claim, _open[0], source_id="keeper",
                               disposition=_rng.choice(
                                   ["false_alarm", "sustained"]))
            elif _op == 6:
                _other = _rng.choice(_claims)
                if _other != _claim:
                    _n.supersede(_claim, _other, source_id="keeper",
                                 reason="fuzz revision")
            elif _op == 7:
                _n.retrieve((1.0, 0.0))
            else:
                _other = _rng.choice(_claims)
                if _other != _claim:
                    _n.consolidate(_claim, _other,
                                   source_id=_rng.choice(
                                       ["s1", "s2", "keeper"]),
                                   strength=_rng.choice(
                                       [1.0, -1.0, 0.5]))
        except (ValueError, KeyError):
            pass
    for _key, _assoc in _n.associations.items():
        if _assoc.status == "working":
            _check = _n.promotion_check(_key)
            if _assoc.contradictions or len(
                    _n.roots_for(_key)) < _n.min_roots or (
                    _check["hopfield"]["margin"] is not None and
                    _check["hopfield"]["margin"]
                    < _n.margin_threshold) or _check["hopfield"][
                    "margin_status"] == "degenerate_centroid":
                _fuzz_gate_breaks += 1
    _snap = _n.snapshot()
    try:
        if _n.rollback(_snap) != _snap["sha256"]:
            _fuzz_refusals += 1
    except ValueError:
        _fuzz_refusals += 1
check("fuzz 1000 honest rollbacks zero refusals",
      _fuzz_refusals == 0)
check("fuzz no working without passing gate",
      _fuzz_gate_breaks == 0)

# No-geometry / no-rival graduation (Qwen eb19 coverage gap):
# margin is an anti-blend veto only -- no rival and no geometry
# are not applicable, never a trap for the first claim; paired
# controls: identical rival and degenerate centroid refuse.
_ng = Nursery()
_ng.observe("g1", "solo", "solo", "root-a", observed_at=0.0, parents=())
_ng.observe("g2", "solo", "solo", "root-z", observed_at=1.0, parents=())
check("no-geometry margin_status",
      _ng.hopfield_margin("solo")["margin_status"] == "no_geometry")
check("no-geometry two roots graduate",
      _ng.promote("solo", actor="root-a")["eligible"]
      and _ng.status("solo") == "working")
_nr = Nursery()
_nr.observe("r1", "lone", "lone", "root-a", observed_at=0.0,
            vector=(1.0, 0.0), parents=())
_nr.observe("r2", "lone", "lone", "root-z", observed_at=1.0,
            vector=(1.0, 0.0), parents=())
check("no-rival margin_status",
      _nr.hopfield_margin("lone")["margin_status"] == "no_rival")
check("no-rival two roots graduate",
      _nr.promote("lone", actor="root-a")["eligible"]
      and _nr.status("lone") == "working")
_nr.observe("r3", "twin", "twin", "root-a", observed_at=2.0,
            vector=(1.0, 0.0), parents=())
_nr.observe("r4", "twin", "twin", "root-z", observed_at=3.0,
            vector=(1.0, 0.0), parents=())
check("identical rival margin refuses",
      not _nr.promote("twin")["eligible"])
_dg = Nursery()
_dg.observe("d1", "cancel", "cancel", "root-a", observed_at=0.0,
            vector=(1.0, 0.0), parents=())
_dg.observe("d2", "cancel", "cancel", "root-z", observed_at=1.0,
            vector=(-1.0, 0.0), parents=())
check("degenerate centroid margin_status",
      _dg.hopfield_margin("cancel")["margin_status"]
      == "degenerate_centroid")
check("degenerate centroid refuses",
      not _dg.promote("cancel")["eligible"])
# Retrievals validated (Qwen e143): abstention is a completed
# retrieval (counted, marker logged); a refused/raising retrieve
# is not. Rollback refuses a counter that does not match its
# retrieve markers, even rehashed; snapshot v6, v5 refused.
_ab = Nursery()
_ab.observe("a1", "x", "x", "root-a", observed_at=0.0,
            vector=(1.0, 0.0), parents=())
_ab.observe("a2", "y", "y", "root-a", observed_at=0.0,
            vector=(1.0, 0.0), parents=())
_before = _ab.retrievals
_res = _ab.retrieve((1.0, 0.0))
check("abstention counted as retrieval",
      _res["abstain"] and _ab.retrievals == _before + 1)

# Retrievals forge (Qwen e143): rehashed counter/marker edits refuse.
import copy as _copy
import hashlib as _hashlib
import json as _json


def _rehashed(snap):
    blob = _json.dumps(snap["state"], sort_keys=True,
                       allow_nan=False).encode()
    snap["sha256"] = _hashlib.sha256(blob).hexdigest()
    return snap


def _refused(snap):
    try:
        Nursery().rollback(snap)
    except ValueError:
        return True
    return False


_rt = Nursery()
_rt.retrieve((1.0, 0.0))  # empty nursery: completed, counted
_rt.observe("r1", "x", "x", "root-a", observed_at=0.0,
            vector=(1.0, 0.0), parents=())
_rt.retrieve((1.0, 0.0))
_snap_rt = _rt.snapshot()
check("retrievals snapshot current version",
      _snap_rt["state"]["version"] == SNAPSHOT_VERSION
      and _snap_rt["state"]["retrievals"] == 2)
check("retrievals honest rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_rt))
      == _snap_rt["sha256"])
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["retrievals"] = 999
check("rehashed retrievals 999 refused", _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["retrievals"] = 0
check("rehashed retrievals erased refused", _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["events"].append(["retrieve"])
check("extra retrieve marker refused", _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["events"] = [e for e in _forge["state"]["events"]
                             if e != ["retrieve"]]
check("removed retrieve markers refused", _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["events"].append(["retrieve", "extra"])
_forge["state"]["retrievals"] += 1
check("malformed retrieve marker refused", _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap_rt)
_forge["state"]["version"] = 4
check("snapshot v4 refused", _refused(_rehashed(_forge)))
_pad = _copy.deepcopy(_snap_rt)
_pad["state"]["events"] += [["retrieve"]] * 997
_pad["state"]["retrievals"] = 999
check("padded markers+counter declared fabrication",
      not _refused(_rehashed(_pad)))
_before_events = len(_rt.events)
try:
    _rt.retrieve((1.0, 0.0, 0.0))
except ValueError:
    pass
check("raising retrieve logs no marker",
      len(_rt.events) == _before_events and _rt.retrievals == 2)

# Parents distinction: omitted != origin != derived.
_np=Nursery()
_np.observe("u1","claim","x","root-u")  # omitted: undeclared
_np.observe("u2","claim","x","root-v")  # omitted again
check("parents omitted mints no root", _np.roots_for("claim")==frozenset())
check("parents omitted cannot promote", not _np.promote("claim")["eligible"])
_np.observe("o1","claim","x","root-a",parents=())
check("parents=() declares one origin root", _np.roots_for("claim")==frozenset({"root-a"}))
_np.observe("c1","claim","x copy","copier",parents=("o1",))
check("named parents copy adds no root", _np.roots_for("claim")==frozenset({"root-a"}))
_np.observe("v1","claim","x verified","root-b",parents=("o1",),independent=True)
check("named parents independent adds root", _np.roots_for("claim")==frozenset({"root-a","root-b"}))
try:
    Nursery().observe("z","c","x","r",independent=True); _ind=False
except ValueError:
    _ind=True
check("independent without named parents refused", _ind)
_snap=_np.snapshot(); _np2=Nursery(); _np2.rollback(_snap)
check("parents null survives snapshot", _np2.observations["u1"].parents is None and _np2.observations["o1"].parents==())
# Gemini decay joint (Dec 21 2026): negative strength is true
# nonnegative decay in consolidate; snapshot refuses negative edges.
_gd = Nursery()
for _k in ("a", "b", "c"):
    _gd.observe(_k + "1", _k, _k, "root-" + _k, parents=())
_gd.consolidate("a", "b", source_id="keeper", strength=-1.0)
_gd.consolidate("a", "c", source_id="keeper", strength=0.8)
_gdiff = _gd.diffusion(["a"])
check("gemini attack edges nonnegative",
      _gd.edges[("a", "b")] == 0.0
      and abs(_gd.edges[("a", "c")] - 0.08) < 1e-12)
check("gemini attack diffusion bounded conserved",
      all(0.0 <= v <= 1.0 for v in _gdiff.values())
      and abs(sum(_gdiff.values()) - 1.0) < 1e-9
      and _gdiff["b"] == 0.0)
_gw = Nursery()
_gw.observe("a1", "a", "a", "root-a", parents=())
_gw.observe("b1", "b", "b", "root-b", parents=())
_gw.consolidate("a", "b", source_id="keeper", strength=1.0)
check("positive consolidation grows edge",
      abs(_gw.edges[("a", "b")] - 0.1) < 1e-12)
_gw.consolidate("a", "b", source_id="keeper-2", strength=-1.0)
check("negative strength decays 0.1 to 0.09",
      abs(_gw.edges[("a", "b")] - 0.09) < 1e-12)
check("decay snapshot rollback exact (replay decay rule)",
      Nursery().rollback(_gw.snapshot()) == _gw.snapshot()["sha256"])
_gforge = _copy.deepcopy(_gw.snapshot())
_gforge["state"]["edges"][0][2] = -0.1
check("snapshot negative edge refused even rehashed",
      _refused(_rehashed(_gforge)))

# Gemini Invariant 7e joint (Dec 21 2026): rollback refuses a
# working claim whose promotions are not exactly an int >= 1, or
# whose Hopfield margin is below the snapshot's threshold. The
# literal Gemini constructions (promotions=0, margin=0.0) were
# already refused at this head by the split checks (generic field
# check, working provenance terms, final margin check); the joint
# states the gate in one place at the working status and pins the
# whole class. Close-rival caveat, tested on the honest arm: live
# code never leaves a claim working inside a rival's margin -- a
# close rival demotes it to quarantine/margin_demoted, whose
# snapshot is honest at the same low margin; margin is measured
# against active rivals only, at the snapshot's own threshold, so
# threshold-0 and exactly-at-threshold promotions and a working
# claim close only to a tombstone all roll back exact.
def _i7e_base():
    n = Nursery()
    n.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
              parents=())
    n.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
              parents=())
    n.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0),
              parents=())
    n.promote("alpha", actor="root-a")
    return n


_i7e = _i7e_base()
_snap7e = _i7e.snapshot()
check("i7e honest promoted far rival rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap7e)) == _snap7e["sha256"])
for _val, _nm in ((0, "zero"), (1.0, "float"), (True, "bool"),
                  ("1", "str")):
    _forge = _copy.deepcopy(_snap7e)
    _forge["state"]["associations"]["alpha"]["promotions"] = _val
    if _val == 0:
        _forge["state"]["events"] = [
            e for e in _forge["state"]["events"] if e[0] != "promote"]
    check(f"i7e working promotions {_nm} refused",
          _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap7e)
_forge["state"]["observations"]["b1"]["vector"] = [1.0, 0.0]
check("i7e working margin zero refused",
      _refused(_rehashed(_forge)))
_forge = _copy.deepcopy(_snap7e)
_forge["state"]["observations"]["b1"]["vector"] = [0.96, 0.28]
check("i7e working margin 0.04 below threshold refused",
      _refused(_rehashed(_forge)))
_i7e_nr = Nursery()
_i7e_nr.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
                parents=())
_i7e_nr.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
                parents=())
_i7e_nr.promote("alpha", actor="root-a")
_snap_nr = _i7e_nr.snapshot()
check("i7e honest promoted no rival rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_nr))
      == _snap_nr["sha256"])
_i7e_t0 = Nursery(margin_threshold=0.0)
_i7e_t0.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
                parents=())
_i7e_t0.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
                parents=())
_i7e_t0.observe("b1", "beta", "x", "root-b", vector=(1.0, 0.0),
                parents=())
check("i7e threshold zero identical rival promotes",
      _i7e_t0.promote("alpha", actor="root-a")["eligible"]
      and _i7e_t0.status("alpha") == "working")
_snap_t0 = _i7e_t0.snapshot()
check("i7e threshold zero margin zero rollback exact",
      Nursery(margin_threshold=0.0).rollback(
          _copy.deepcopy(_snap_t0)) == _snap_t0["sha256"])
_i7e_at = Nursery(margin_threshold=1.0)
_i7e_at.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
                parents=())
_i7e_at.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
                parents=())
_i7e_at.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0),
                parents=())
check("i7e margin exactly at threshold promotes",
      _i7e_at.promote("alpha", actor="root-a")["eligible"]
      and _i7e_at.status("alpha") == "working")
_snap_at = _i7e_at.snapshot()
check("i7e margin exactly at threshold rollback exact",
      Nursery(margin_threshold=1.0).rollback(
          _copy.deepcopy(_snap_at)) == _snap_at["sha256"])
_i7e_cr = Nursery()
_i7e_cr.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
                parents=())
_i7e_cr.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
                parents=())
_i7e_cr.promote("alpha", actor="root-a")
_i7e_cr.observe("b1", "beta", "x", "root-b", vector=(1.0, 0.0),
                parents=())
check("i7e close rival demotes working to quarantine",
      _i7e_cr.status("alpha") == "quarantine"
      and _i7e_cr.associations["alpha"].margin_demoted)
_snap_cr = _i7e_cr.snapshot()
check("i7e margin-demoted snapshot rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_cr))
      == _snap_cr["sha256"])
_i7e_cr.observe("g1", "gamma", "x", "root-g", vector=(0.0, 1.0),
                parents=())
supersede_as_keeper(_i7e_cr, "beta", "gamma", "root-b",
                    "rival withdrawn")
check("i7e rival superseded away restores working",
      _i7e_cr.status("alpha") == "working")
_snap_rs = _i7e_cr.snapshot()
check("i7e restored working snapshot rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_rs))
      == _snap_rs["sha256"])
_i7e_tb = Nursery()
_i7e_tb.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
                parents=())
_i7e_tb.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
                parents=())
_i7e_tb.observe("g1", "gamma", "x", "root-g", vector=(1.0, 0.0),
                parents=())
_i7e_tb.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0),
                parents=())
supersede_as_keeper(_i7e_tb, "gamma", "beta", "root-g",
                    "gamma folded into beta")
check("i7e close tombstone does not block promotion",
      _i7e_tb.promote("alpha", actor="root-a")["eligible"]
      and _i7e_tb.status("alpha") == "working")
_snap_tb = _i7e_tb.snapshot()
check("i7e working close only to tombstone rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_tb))
      == _snap_tb["sha256"])

# Fanfix joint (Dec 21 2026): three arms.
# (1) Invariant 2b -- the ACT-R fan counts active claims only,
# through _active(), the one list every ranking path shares.
# Gemini's measurement (tombstone fan=2, association 1.3068...,
# delta exactly -ln(2) against a clean fan=1) is pinned both
# ways: a tombstone contributes nothing, and a successor counts
# once for cues its own observations carry -- the -ln(2) delta
# against the lone-claim nursery is the live successor's, never
# the tombstone's.
_ff_clean = Nursery()
_ff_clean.observe("l1", "live", "x", "r1", cues=("shared",),
                  parents=())
_ff_fan1 = _ff_clean.actr_activation("live", ["shared"],
                                     now=10.0)["association"]
_ff_direct = Nursery()
_ff_direct.observe("l1", "live", "x", "r1", cues=("shared",),
                   parents=())
_ff_direct.observe("h1", "head", "x", "r3", cues=("shared",),
                   parents=())
_ff_fan_direct = _ff_direct.actr_activation(
    "live", ["shared"], now=10.0)["association"]
_ff_tomb = Nursery()
_ff_tomb.observe("l1", "live", "x", "r1", cues=("shared",),
                 parents=())
_ff_tomb.observe("d1", "dead", "x", "r2", cues=("shared",),
                 parents=())
_ff_tomb.observe("h1", "head", "x", "r3", cues=("shared",),
                 parents=())
supersede_as_keeper(_ff_tomb, "dead", "head", "r2")
check("fanfix tombstone adds nothing, successor counts once",
      _ff_tomb.actr_activation("live", ["shared"], now=10.0)
      ["association"] == _ff_fan_direct
      and abs(_ff_fan_direct - (_ff_fan1 - math.log(2))) < 1e-12)
_ff_tomb2 = Nursery()
_ff_tomb2.observe("l1", "live", "x", "r1", cues=("shared",),
                  parents=())
_ff_tomb2.observe("d1", "dead", "x", "r2", cues=("shared",),
                  parents=())
_ff_tomb2.observe("h1", "head", "x", "r3", parents=())
supersede_as_keeper(_ff_tomb2, "dead", "head", "r2")
check("fanfix cue-less successor leaves fan at one",
      _ff_tomb2.actr_activation("live", ["shared"], now=10.0)
      ["association"] == _ff_fan1)
_ff_chain = Nursery()
_ff_chain.observe("l1", "live", "x", "r1", cues=("shared",),
                  parents=())
_ff_chain.observe("a1", "aa", "x", "r2", cues=("shared",),
                  parents=())
_ff_chain.observe("b1", "bb", "x", "r3", cues=("shared",),
                  parents=())
_ff_chain.observe("c1", "cc", "x", "r4", cues=("shared",),
                  parents=())
supersede_as_keeper(_ff_chain, "aa", "bb", "r2")
supersede_as_keeper(_ff_chain, "bb", "cc", "r3",
                    "revised again")
check("fanfix chain of tombstones counts only the head",
      _ff_chain.actr_activation("live", ["shared"], now=10.0)
      ["association"] == _ff_fan_direct)
check("fanfix rank actr matches direct construction",
      {r["claim_key"]: r["actr"]
       for r in _ff_tomb.rank(["shared"], now=10.0)}["live"]
      == {r["claim_key"]: r["actr"]
          for r in _ff_direct.rank(["shared"], now=10.0)}["live"])
# (2) Rollback roots shape matches live lineage semantics: a
# child of rootless (undeclared-lineage) ancestors honestly
# inherits an empty root set; the lineage recompute pins the
# exact roots, so the snapshot round-trips -- while an
# undeclared-lineage observation carrying roots stays refused.
_ff_roots = Nursery()
_ff_roots.observe("p1", "alpha", "x", "root-a")
_ff_roots.observe("p2", "alpha", "x", "root-b", parents=("p1",))
_ff_roots.observe("p3", "alpha", "x", "root-c", parents=("p2",))
_snap_roots = _ff_roots.snapshot()
check("fanfix child of rootless ancestors rollback exact",
      Nursery().rollback(_copy.deepcopy(_snap_roots))
      == _snap_roots["sha256"])
_forge = _copy.deepcopy(_snap_roots)
_forge["state"]["observations"]["p1"]["roots"] = ["root-a"]
check("fanfix undeclared lineage carrying roots refused",
      _refused(_rehashed(_forge)))
# (3) The 7e margin arm now runs through the live _margin_veto
# on the loaded state: the honest post-promotion close-rival
# snapshot (live code demoted the claim; the snapshot is
# quarantine at a low margin) round-trips exact, the restored
# working snapshot round-trips exact, and a rehashed snapshot
# that keeps a claim working inside a rival's margin is still
# refused -- by the same function that demotes live.
_ff_7e = Nursery()
_ff_7e.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
               parents=())
_ff_7e.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
               parents=())
_ff_7e.promote("alpha", actor="root-a")
_ff_7e.observe("b1", "beta", "x", "root-b", vector=(1.0, 0.0),
               parents=())
check("fanfix close rival demoted the working claim live",
      _ff_7e.status("alpha") == "quarantine"
      and _ff_7e.associations["alpha"].margin_demoted)
_snap_7e_demoted = _ff_7e.snapshot()
check("fanfix post-promotion close-rival snapshot exact",
      Nursery().rollback(_copy.deepcopy(_snap_7e_demoted))
      == _snap_7e_demoted["sha256"])
supersede_as_keeper(_ff_7e, "beta", "alpha", "root-b",
                    "rival folded into alpha")
check("fanfix rival superseded away restores working",
      _ff_7e.status("alpha") == "working")
_snap_7e_restored = _ff_7e.snapshot()
check("fanfix restored working snapshot exact",
      Nursery().rollback(_copy.deepcopy(_snap_7e_restored))
      == _snap_7e_restored["sha256"])
_forge = _copy.deepcopy(_snap7e)
_forge["state"]["observations"]["b1"]["vector"] = [1.0, 0.0]
check("fanfix working inside margin refused by live veto",
      _refused(_rehashed(_forge)))

# Migration joint (Dec 21 2026), three arms.
# Arm 3 verification at the parent head: rollback ALREADY refuses
# a snapshot carrying an edge to a superseded tombstone and
# duplicate edge entries (the negative-edge refusal was pinned by
# the decay joint); no code change, the two unpinned shapes are
# pinned here.
_i3 = Nursery()
_i3.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
            parents=())
_i3.observe("a2", "alpha", "x", "root-z", vector=(1.0, 0.0),
            parents=())
_i3.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0),
            parents=())
_i3.observe("g1", "gamma", "x", "root-g", vector=(-1.0, 0.0),
            parents=())
_i3.consolidate("alpha", "gamma", source_id="keeper", strength=0.8)
_i3.promote("alpha", actor="root-a")
supersede_as_keeper(_i3, "alpha", "beta", "root-a")
_snap_i3 = _i3.snapshot()
_tomb = _copy.deepcopy(_snap_i3)
_tomb["state"]["edges"].append(["alpha", "gamma", 0.1])
_tomb["state"]["edges"].sort()
check("rollback tombstone edge in snapshot refused",
      _refused(_rehashed(_tomb)))
_i3b = Nursery()
_i3b.observe("a1", "alpha", "x", "root-a", vector=(1.0, 0.0),
             parents=())
_i3b.observe("b1", "beta", "x", "root-b", vector=(0.0, 1.0),
             parents=())
_i3b.consolidate("alpha", "beta", source_id="keeper", strength=0.8)
_snap_dup = _i3b.snapshot()
_d1 = _copy.deepcopy(_snap_dup)
_d1["state"]["edges"].append(list(_d1["state"]["edges"][0]))
check("rollback duplicate edge entry refused",
      _refused(_rehashed(_d1)))
_d2 = _copy.deepcopy(_snap_dup)
_e0 = list(_d2["state"]["edges"][0]); _e0[2] = 0.5
_d2["state"]["edges"].append(_e0)
_d2["state"]["edges"].sort()
check("rollback duplicate edge entry other weight refused",
      _refused(_rehashed(_d2)))
_d3 = _copy.deepcopy(_snap_dup)
_d3["state"]["edge_sources"].append(
    _copy.deepcopy(_d3["state"]["edge_sources"][0]))
check("rollback duplicate edge_sources entry refused",
      _refused(_rehashed(_d3)))
# Arm 2 verification at the parent head: Gemini's 7e close-rival
# false-reject (margin=0.000051 on her patched copy) does NOT
# reproduce against the actual head -- the fanfix arm already
# unified the rollback margin arm with the live _margin_veto.
# Pinned at Gemini's literal geometry: a rival at margin ~5.1e-5
# demotes the working claim live and the demoted snapshot rolls
# back exact. No fix without a reproduction.
_i2 = Nursery()
_i2.observe("a1", "claim", "x", "root-a", vector=(1.0, 0.0),
            parents=())
_i2.observe("a2", "claim", "x", "root-z", vector=(1.0, 0.0),
            parents=())
_i2.promote("claim", actor="root-a")
_i2.observe("r1", "rival", "x", "root-r", vector=(0.999949, 0.0101),
            parents=())
_mgn = _i2.hopfield_margin("claim")["margin"]
check("gemini literal close rival margin tiny but positive",
      _mgn is not None and 0.0 < _mgn < _i2.margin_threshold)
check("gemini literal close rival demoted, snapshot exact",
      _i2.status("claim") == "quarantine"
      and _i2.associations["claim"].margin_demoted
      and Nursery().rollback(_copy.deepcopy(_i2.snapshot()))
      == _i2.snapshot()["sha256"])
# Arm 1: migrate_legacy_snapshot, the explicit opt-in repair
# path. Rollback stays reject-all: every legacy shape below is
# refused by rollback, and migration either repairs it into an
# exact rollback or refuses it too. Repairs are only (i) clamp
# a negative edge to 0.0, (ii) demote an unearned working status
# (to disputed when contradictions are carried, else
# quarantine; never an upgrade), (iii) drop tombstone edges,
# (iv) dedup duplicate edges keeping the minimum weight.
def _mig_refused(snap):
    try:
        _migrate(_copy.deepcopy(snap))
    except ValueError:
        return True
    return False


_mv = _i7e_base()
_mv.contradict("beta", "c9", "held for investigation",
               source_id="root-a")
_snap_mv = _mv.snapshot()
_before_mv = _copy.deepcopy(_snap_mv)
_migrated, _actions = _migrate(_snap_mv)
check("migration valid snapshot unchanged, empty log",
      _actions == [] and _migrated["sha256"] == _snap_mv["sha256"]
      and _snap_mv == _before_mv)
check("migration never upgrades a status",
      all(_migrated["state"]["associations"][k]["status"]
          == v["status"]
          for k, v in _before_mv["state"]["associations"].items()))
_bad_hash = _copy.deepcopy(_snap_mv)
_bad_hash["state"]["associations"]["beta"]["demotions"] = 7
check("migration hash mismatch refused (integrity)",
      _mig_refused(_bad_hash))
_v5 = _copy.deepcopy(_snap_mv)
_v5["state"]["version"] = 5
check("migration version 5 refused (no version path)",
      _mig_refused(_rehashed(_v5)))
# (i) clamp: the pre-fix consolidate formula stored -0.1 for a
# negative-strength push on an absent edge; current replay of
# that history yields 0.0, so the clamp is exact.
_mc = Nursery()
_mc.observe("a1", "a", "x", "root-a", parents=())
_mc.observe("b1", "b", "x", "root-b", parents=())
_mc.consolidate("a", "b", source_id="keeper", strength=-1.0)
_legacy = _mc.snapshot()
_legacy["state"]["edges"][0][2] = -0.1
_legacy = _rehashed(_legacy)
check("legacy negative edge refused by rollback",
      _refused(_copy.deepcopy(_legacy)))
_migrated, _actions = _migrate(_legacy)
check("migration clamps negative edge to zero, logged",
      _migrated["state"]["edges"][0][2] == 0.0
      and [a[0] for a in _actions] == ["clamp_negative_edge"]
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
check("migration recomputes hash, input untouched",
      _migrated["sha256"] != _legacy["sha256"]
      and _legacy["state"]["edges"][0][2] == -0.1)
# (i) a clamp that disagrees with replay is refused, not forced:
# this history replays to 0.09, so a -0.1 state edge has no
# honest repair.
_mc2 = Nursery()
_mc2.observe("a1", "a", "x", "root-a", parents=())
_mc2.observe("b1", "b", "x", "root-b", parents=())
_mc2.consolidate("a", "b", source_id="keeper", strength=1.0)
_mc2.consolidate("a", "b", source_id="keeper-2", strength=-1.0)
_forge_c = _mc2.snapshot()
_forge_c["state"]["edges"][0][2] = -0.1
check("migration clamp disagreeing with replay refused",
      _mig_refused(_rehashed(_forge_c)))
# (ii) unearned working: status claimed, promotion never ran.
_mw = Nursery()
_mw.observe("a1", "alpha", "x", "root-a", parents=())
_mw.observe("a2", "alpha", "x", "root-z", parents=())
_legacy = _mw.snapshot()
_legacy["state"]["associations"]["alpha"]["status"] = "working"
_legacy = _rehashed(_legacy)
check("legacy unearned working refused by rollback",
      _refused(_copy.deepcopy(_legacy)))
_migrated, _actions = _migrate(_legacy)
check("migration demotes unearned working to quarantine",
      _migrated["state"]["associations"]["alpha"]["status"]
      == "quarantine"
      and [a[0] for a in _actions] == ["demote_unearned_working"]
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
# (ii) working carrying contradictions: live semantics assign
# disputed, from working.
_md = _i7e_base()
_md.contradict("alpha", "c1", "dusk report", source_id="root-b")
_legacy = _md.snapshot()
_legacy["state"]["associations"]["alpha"]["status"] = "working"
_legacy = _rehashed(_legacy)
check("legacy working-with-contradictions refused by rollback",
      _refused(_copy.deepcopy(_legacy)))
_migrated, _actions = _migrate(_legacy)
check("migration demotes working-with-contradictions to disputed",
      _migrated["state"]["associations"]["alpha"]["status"]
      == "disputed"
      and _migrated["state"]["associations"]["alpha"]
      ["disputed_from"] == "working"
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
# (iii) tombstone edge dropped, with its edge_sources entry.
_mt = _copy.deepcopy(_snap_i3)
_mt["state"]["edges"].append(["alpha", "gamma", 0.1])
_mt["state"]["edges"].sort()
_mt["state"]["edge_sources"].append(
    ["alpha", "gamma", [["keeper", 1]]])
_mt["state"]["edge_sources"].sort()
_mt = _rehashed(_mt)
check("legacy tombstone edge refused by rollback",
      _refused(_copy.deepcopy(_mt)))
_migrated, _actions = _migrate(_mt)
check("migration drops tombstone edge and its sources",
      all("alpha" not in (e[0], e[1])
          for e in _migrated["state"]["edges"])
      and all("alpha" not in (s[0], s[1])
              for s in _migrated["state"]["edge_sources"])
      and {a[0] for a in _actions}
      == {"drop_tombstone_edge", "drop_tombstone_edge_sources"}
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
# (iv) dedup by min: exact when the minimum is the replayed
# weight, refused when it is not.
_e = list(_snap_dup["state"]["edges"][0])
_mdd = _copy.deepcopy(_snap_dup)
_mdd["state"]["edges"] = [[_e[0], _e[1], 0.5], [_e[0], _e[1], _e[2]]]
_mdd = _rehashed(_mdd)
_migrated, _actions = _migrate(_mdd)
check("migration dedups duplicate edges keeping min",
      _migrated["state"]["edges"] == [[_e[0], _e[1], _e[2]]]
      and [a[0] for a in _actions] == ["dedup_edge"]
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
_bad_dd = _copy.deepcopy(_snap_dup)
_bad_dd["state"]["edges"] = [[_e[0], _e[1], 0.05],
                             [_e[0], _e[1], 0.5]]
check("migration dedup min disagreeing with replay refused",
      _mig_refused(_rehashed(_bad_dd)))
# No repair in scope: a margin forgery is refused by migration
# too -- the helper repairs four shapes, not arbitrary states.
_forge_m = _copy.deepcopy(_snap7e)
_forge_m["state"]["observations"]["b1"]["vector"] = [1.0, 0.0]
check("migration refuses forgery with no repair in scope",
      _mig_refused(_rehashed(_forge_m)))
# Foldfix arm 1 (Claude blind grade, claim 2 break, reproduced):
# the migration rebuild writes edges in canonical sorted order;
# a pure re-order was a silent repair -- changed snapshot, empty
# action list. The re-sort is now logged, so an empty action
# list again means the migration changed nothing.
_mr = Nursery()
_mr.observe("o1", "alpha", "alpha claim", "src-a", parents=(),
            observed_at=0.0, vector=(1.0, 0.0), cues=("shared",))
_mr.observe("o2", "beta", "beta claim", "src-b", parents=(),
            observed_at=1.0, vector=(0.0, 1.0), cues=("shared",))
_mr.observe("o3", "gamma", "gamma claim", "src-c", parents=(),
            observed_at=2.0, vector=(0.7, 0.7), cues=("shared",))
_mr.consolidate("alpha", "beta", source_id="src-a", strength=1.0)
_mr.consolidate("alpha", "gamma", source_id="src-a", strength=1.0)
_snap_mr = _mr.snapshot()
_migrated, _actions = _migrate(_snap_mr)
check("migration sorted edges log no re-sort",
      _actions == [] and _migrated["sha256"] == _snap_mr["sha256"])
_rev = _copy.deepcopy(_snap_mr)
_rev["state"]["edges"] = list(reversed(_rev["state"]["edges"]))
_rev = _rehashed(_rev)
check("reversed edges refused by rollback",
      _refused(_copy.deepcopy(_rev)))
_migrated, _actions = _migrate(_rev)
check("migration logs edge re-sort, migrated rolls back",
      [a[0] for a in _actions] == ["resort_edges"]
      and _migrated["state"]["edges"] == _snap_mr["state"]["edges"]
      and Nursery().rollback(_copy.deepcopy(_migrated))
      == _migrated["sha256"])
# Foldfix arm 2 (Claude blind grade, claim 3 caveat, reproduced):
# a None edge endpoint beside a normal edge escaped migrate as a
# raw TypeError from sorted(); malformed endpoints now refuse in
# the helper's ValueError shape, naming "edge endpoints" as
# rollback does.
_none_edge = _copy.deepcopy(_snap_mr)
_none_edge["state"]["edges"] = [[None, "beta", 0.1],
                                ["alpha", "gamma", 0.2]]
_none_edge = _rehashed(_none_edge)
try:
    _migrate(_copy.deepcopy(_none_edge))
    _exc = None
except Exception as _e:  # noqa: BLE001 - the type IS the check
    _exc = _e
check("migration None endpoint refused as ValueError "
      "(no TypeError leak)",
      isinstance(_exc, ValueError) and "edge endpoints" in str(_exc))
# Foldfix arm 4 (Claude outside-claims): centroid/margin
# arithmetic is order-independent by construction -- math.fsum
# (exactly rounded) in _centroids, hopfield_margin and
# rollback's replay margin_veto, the paths live promote and
# rollback both rely on. Under naive summation (pre-3.12 sum()
# semantics; CI runs 3.11 and 3.12) the centroid of a
# cancellation-heavy vector set depends on insertion order and
# the two margins can straddle a threshold; here the margin is
# computed in live insertion order and in re-sorted order over
# such a set and must be exactly equal, and honest snapshots
# from both orders roll back exact.
import random as _rnd_mod
_rng = _rnd_mod.Random(20261221)


def _cancel_vec():
    return tuple(_rng.choice([1.0, -1.0, 1e-8, -1e-8, 1e-16,
                              -1e-16, 0.5, -0.25])
                 for _ in range(4))


_obs_cancel = [(f"o{i:02d}", "work" if i % 2 == 0 else "rival",
                _cancel_vec()) for i in range(24)]


def _build_cancel(order):
    _n = Nursery()
    for _oid, _claim, _v in order:
        _n.observe(_oid, _claim, "x", "src", parents=(), vector=_v)
    return _n


_live_c = _build_cancel(_obs_cancel)
_sorted_c = _build_cancel(sorted(_obs_cancel, key=lambda t: t[0]))
check("margin fsum: centroids identical in live and "
      "re-sorted order",
      _live_c._centroids()[0] == _sorted_c._centroids()[0])
check("margin fsum: margin exactly equal in live and "
      "re-sorted order",
      _live_c.hopfield_margin("work")["margin"]
      == _sorted_c.hopfield_margin("work")["margin"])
_snap_live_c = _live_c.snapshot()
_snap_sorted_c = _sorted_c.snapshot()
check("margin fsum: honest snapshots roll back exact "
      "in both orders",
      Nursery().rollback(_copy.deepcopy(_snap_live_c))
      == _snap_live_c["sha256"]
      and Nursery().rollback(_copy.deepcopy(_snap_sorted_c))
      == _snap_sorted_c["sha256"])
# Seamfix arm 1: the cancellation set above passes on the pre-fsum
# code too, so it is a fidelity line, not a regression test. These
# are cases that failed: three observations, not inserted in id
# order, threshold equal to the naive margin. Rollback reloads them
# in id order, and under naive summation the honest working
# snapshot was refused. The first is Claude's original case; exact
# summation puts its margin just under the threshold, so the claim
# is demoted live and rollback agrees. In the second the claim
# stays working. sum() is naive before Python 3.12 and compensated
# after, so each case also runs with a naive sum() shadowed into
# the module: these tests can fail on every Python.
import nursery as _nmod


def _naive_sum(values, start=0):
    for _v in values:
        start = start + _v
    return start


def _tuned_round_trip(threshold, rows, rival):
    _n = Nursery(margin_threshold=threshold)
    for _oid, _v in rows:
        _n.observe(_oid, "work", "x", "src-" + _oid, parents=(), vector=_v)
    _n.promote("work", actor="src-" + rows[0][0])
    _n.observe("b1", "rival", "y", "src-b", parents=(), vector=rival)
    _s = _n.snapshot()
    try:
        _ok = Nursery(margin_threshold=threshold).rollback(
            _copy.deepcopy(_s)) == _s["sha256"]
    except ValueError:
        _ok = False
    return _n.status("work"), _ok


for _name, _want, _case in (
        ("original case", "quarantine",
         (0.009202080707983229,
          (("a0", (0.5420600787413863, 0.35015682548393656)),
           ("a2", (0.5898162087837199, 0.30259733867585303)),
           ("a1", (0.6134688135464221, 0.20450315705214972))),
          (0.7704071930775712, 0.5183524548838261))),
        ("claim stays working", "working",
         (0.7596463641466474,
          (("a2", (0.51, -0.08)), ("a0", (0.95, -0.39)),
           ("a1", (0.8, -0.38))),
          (0.58, 0.9)))):
    check(f"margin regression, {_name}: rolls back",
          _tuned_round_trip(*_case)[1])
    _nmod.sum = _naive_sum
    try:
        _got = _tuned_round_trip(*_case)
    finally:
        del _nmod.sum
    check(f"margin regression, {_name}: rolls back under naive sum()",
          _got == (_want, True))
# Seamfix arm 2: no malformed snapshot may leak a raw exception from
# migration. Every shape here is hash-consistent JSON; each raised
# TypeError at 3cb5692c.
_mw = Nursery()
_mw.observe("a1", "alpha", "x", "src-a", parents=())
_mw.observe("a2", "alpha", "x", "src-b", parents=())
_mw.observe("b1", "beta", "y", "src-c", parents=())
_mw.promote("alpha", actor="src-a")
_mw.consolidate("alpha", "beta", source_id="src-a")
_snap_mw = _mw.snapshot()
_MALFORMED = {
    "duplicate edge with string weight":
        lambda s: s["edges"].append(["alpha", "beta", "x"]),
    "duplicate edge with null weight":
        lambda s: s["edges"].append(["alpha", "beta", None]),
    "config without min_roots":
        lambda s: s["config"].pop("min_roots"),
    "list inside roots":
        lambda s: s["observations"]["a1"].update(roots=[["q"]]),
    "list inside parents":
        lambda s: s["observations"]["a1"].update(parents=[["q"]]),
    "list as claim_key":
        lambda s: s["observations"]["a1"].update(claim_key=["q"]),
    "integer supersedes":
        lambda s: s["associations"]["alpha"].update(supersedes=3),
    "list as edge_source endpoint":
        lambda s: s["edge_sources"].insert(
            0, [["alpha"], "beta", [["src-a", 1]]]),
}
for _name, _break in _MALFORMED.items():
    _bad = _copy.deepcopy(_snap_mw)
    _break(_bad["state"])
    _bad = _rehashed(_bad)
    _before = _copy.deepcopy(_bad)
    try:
        _migrate(_bad)
        _exc = None
    except Exception as _e:  # noqa: BLE001 - the type IS the check
        _exc = _e
    check(f"migration refuses as ValueError: {_name}",
          type(_exc) is ValueError
          and str(_exc).startswith("migration refused: ")
          and _bad == _before)

# Fold unification (Dec 21, 2026): one house fold in every module.
# Nursery labels are the full key (NoHardDrive's naming): ħ/ŧ and
# the iota-subscript spellings of one source are one label, one
# root. Snapshots written before the fold changed store labels
# that are no longer fixed points: rollback refuses them
# exact-or-refused, migration repair (vi) refolds them logged.
from nursery import _label as _flabel  # noqa: E402
import dot_ranking as _fdot  # noqa: E402
import provenance_gate as _fprov  # noqa: E402
import swarm_math as _fswarm  # noqa: E402
import no_hard_drive as _fnhd  # noqa: E402

_FOLD_PAIRS = [("Ħal", "Hal"), ("Ŧest", "Test"), ("ᾳ", "ΑΙ"),
               ("ῃ", "ΗΙ"), ("ῳ", "ΩΙ"), ("Søren", "Soren"),
               ("Straße", "Strasse"), ("Root-A", "root-a")]
for _a, _b in _FOLD_PAIRS:
    _want = _fnhd._norm_identity(_a)
    check(f"fold unified {_a!r}/{_b!r} across modules",
          _flabel(_a, "x") == _want == _flabel(_b, "x")
          and _fdot._identity(_a) == _want == _fdot._identity(_b)
          and _fprov._identity(_a) == _want == _fprov._identity(_b)
          and _fprov._norm_quote(_a) == _fprov._norm_quote(_b)
          and _fswarm._root_id(_a) == _want == _fswarm._root_id(_b))
check("fold controls stay split",
      _flabel("Ħal", "x") != _flabel("Ŧest", "x")
      and _flabel("Hal", "x") != _flabel("Hals", "x")
      and _flabel("ᾳ", "x") != _flabel("α", "x"))
# The α case above was the labelled residual at v6: NHD grouped
# ᾳ with a dropped-mark α at witness-count time via its bare key,
# but a stored label was a single string -- the full key -- so a
# plain-α source beside a ᾳ source counted two roots in Nursery
# where NHD counted one witness group. Snapshot v7 stores BOTH
# keys with every label, and counting groups by either key in
# every module: the residual is closed (dual-key joint, Dec 21
# 2026). The pins below now assert the grouped behaviour.
_fn = Nursery()
_fn.observe("o1", "sky", "sky is blue", "Ħal", parents=(),
            observed_at=0.0)
_fn.observe("o2", "sky", "sky is blue", "Hal", parents=(),
            observed_at=1.0)
check("ħ/h spellings are one root",
      _fn.roots_for("sky") == frozenset({"hal"}))
check("one root under two spellings cannot promote",
      _fn.promotion_check("sky")["eligible"] is False
      and _fn.promotion_check("sky")["roots"] == ["hal"])
_fn.observe("o3", "sky", "sky is blue", "Ŧest", parents=(),
            observed_at=2.0)
check("a genuine second root (ŧ spelling) promotes",
      _fn.promotion_check("sky")["eligible"] is True
      and _fn.promotion_check("sky")["roots"] == ["hal", "test"])
_fn2 = Nursery()
_fn2.observe("o1", "sky", "sky is blue", "ᾳ", parents=(),
             observed_at=0.0)
_fn2.observe("o2", "sky", "sky is blue", "ΑΙ", parents=(),
             observed_at=1.0)
check("iota-subscript spellings are one root",
      _fn2.roots_for("sky") == frozenset({"αι"}))


def _oldfold(snap, mapping):
    # Rewrite exact label strings to their pre-unification stored
    # spellings and rehash: the snapshot the old fold would have
    # written for the same history. Contents/reasons in the states
    # below never equal a mapped label string exactly.
    def walk(v):
        if isinstance(v, str):
            return mapping.get(v, v)
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {mapping.get(k, k): walk(x) for k, x in v.items()}
        return v
    state = walk(_copy.deepcopy(snap["state"]))
    return {"sha256": _hashlib.sha256(_json.dumps(
        state, sort_keys=True, allow_nan=False).encode()).hexdigest(),
        "state": state}


def _refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


# Pin 1: a pre-fold ħ snapshot -- rollback refuses, migration
# refolds it into exactly the new-fold twin's state.
_twin = Nursery()
_twin.observe("o1", "sky", "sky is blue", "Ħal", parents=(),
              observed_at=0.0)
_old = _oldfold(_twin.snapshot(), {"hal": "ħal"})
check("pre-fold ħ snapshot refused by rollback",
      _refused(lambda: Nursery().rollback(_copy.deepcopy(_old))))
_mig, _acts = _migrate(_old)
check("refold migration logs the ħ relabel and nothing else",
      _acts == [("refold_label", "ħal", "hal")])
check("refolded snapshot is the new-fold twin exactly",
      _mig["state"] == _twin.snapshot()["state"]
      and Nursery().rollback(_copy.deepcopy(_mig)) == _mig["sha256"])
# Pin 2: the iota frozen spelling. Pre-fold code stored an
# observation spelled ᾳ under the label "α" -- already a fixed
# point -- so that snapshot rolls back unchanged, migration logs
# no refold (it does not guess origins). At v6 the frozen α then
# stayed a separate root from a newly written αι; at v7 the fresh
# ᾳ carries both keys and groups with the frozen α (bare α), so
# the two are one root -- the dual-key pin below.
_frozen = Nursery()
_frozen.observe("o1", "sky", "sky is blue", "α", parents=(),
                observed_at=0.0)
_frozen_snap = _frozen.snapshot()
check("pre-fold iota spelling (stored α) rolls back unchanged",
      Nursery().rollback(_copy.deepcopy(_frozen_snap))
      == _frozen_snap["sha256"])
_mig, _acts = _migrate(_frozen_snap)
check("migration does not guess a frozen α back to αι",
      _acts == [] and _mig["sha256"] == _frozen_snap["sha256"])
_frozen.observe("o2", "sky", "sky is blue", "ᾳ", parents=(),
                observed_at=1.0)
check("frozen α and fresh ᾳ group as one root (v7 dual-key)",
      _frozen.roots_for("sky") == frozenset({"αι"})
      and _frozen.promotion_check("sky")["eligible"] is False)
# Pin 3: refolding two distinct claim keys onto one is refused.
_col = Nursery()
_col.observe("o1", "Hal", "first claim text", "src-a", parents=(),
             observed_at=0.0)
_col.observe("o2", "Xal", "second claim text", "src-b", parents=(),
             observed_at=0.0)
_col_old = _oldfold(_col.snapshot(), {"xal": "ħal"})
try:
    _migrate(_col_old)
    _exc = None
except ValueError as _e:
    _exc = _e
check("refold merging two claim keys refused",
      _exc is not None and str(_exc).startswith("migration refused: ")
      and "merges claim key" in str(_exc))
# Pin 4: a rich pre-fold state -- edges, edge sources, a
# contradiction, and every event kind carrying labels -- refolds
# into exactly the new-fold twin's state.
_rich = Nursery()
_rich.observe("o1", "c-one", "first claim", "Ħal", parents=(),
              observed_at=0.0)
_rich.observe("o2", "c-two", "second claim", "Ŧest", parents=(),
              observed_at=0.0)
_rich.consolidate("c-one", "c-two", source_id="Ħal", strength=0.5)
_rich.contradict("c-one", "bad-1", "a reason", source_id="Ħal")
_rich_old = _oldfold(_rich.snapshot(), {"hal": "ħal",
                                        "test": "ŧest"})
check("rich pre-fold snapshot refused by rollback",
      _refused(lambda: Nursery().rollback(_copy.deepcopy(_rich_old))))
_mig, _acts = _migrate(_rich_old)
check("rich refold logs both relabels",
      ("refold_label", "ħal", "hal") in _acts
      and ("refold_label", "ŧest", "test") in _acts)
check("rich refolded state equals new-fold twin exactly",
      _mig["state"] == _rich.snapshot()["state"]
      and Nursery().rollback(_copy.deepcopy(_mig)) == _mig["sha256"])
# Silent-repair fix (Claude grade of the fold head, break 1): the
# refold sorted and de-duplicated every list it visited, so defects
# no relabel caused were repaired with an empty action list. Plain
# ASCII throughout: nothing here needs a refold, so every shape must
# refuse, and must still refuse when an unrelated label does refold.
def _silent_base(source):
    _n = Nursery()
    for _k in "abc":
        _n.observe(_k + "1", _k, "x", "r" + _k, parents=(),
                   cues=("p", "q"))
        _n.observe(_k + "2", _k, "x", "s" + _k, parents=(_k + "1",),
                   independent=True)
    _n.observe("a3", "a", "x", "t", parents=("a1", "a2"))
    _n.observe("z1", "zz", "x", source, parents=())
    _n.promote("a", actor="ra")
    _n.consolidate("a", "b", source_id="s")
    _n.consolidate("b", "c", source_id="s")
    _n.consolidate("b", "c", source_id="t")
    return _n.snapshot()


_SILENT = {
    "reversed roots":
        lambda s: s["observations"]["a2"]["roots"].reverse(),
    "duplicated root":
        lambda s: s["observations"]["a1"]["roots"].append("ra"),
    "reversed cues":
        lambda s: s["observations"]["a1"]["cues"].reverse(),
    "reversed parents":
        lambda s: s["observations"]["a3"]["parents"].reverse(),
    "reversed observation_ids":
        lambda s: s["associations"]["a"]["observation_ids"].reverse(),
    "reversed consumed_roots":
        lambda s: s["associations"]["a"]["consumed_roots"].reverse(),
    "swapped edge endpoints":
        lambda s: s["edges"][0].__setitem__(slice(0, 2), ["b", "a"]),
    "reversed edge_sources":
        lambda s: s["edge_sources"].reverse(),
    "duplicated edge_sources entry":
        lambda s: s["edge_sources"].insert(
            0, _copy.deepcopy(s["edge_sources"][0])),
    "duplicated source pair":
        lambda s: s["edge_sources"][0][2].append(["s", "s", 1]),
}
_quiet = _silent_base("plain")
_loud = _oldfold(_silent_base("Ħz"), {"hz": "ħz"})
check("silent-repair controls: clean migrates unlogged, ħ logged",
      _migrate(_quiet) == (_quiet, [])
      and _migrate(_loud)[1] == [("refold_label", "ħz", "hz")])
for _name, _break in _SILENT.items():
    for _kind, _good in (("no refold", _quiet),
                         ("unrelated refold", _loud)):
        _bad = _copy.deepcopy(_good)
        _break(_bad["state"])
        _bad = _rehashed(_bad)
        check(f"migration does not repair silently: {_name}, {_kind}",
              _refused(lambda: _migrate(_bad)))
# Order the relabel itself disturbs is still put right: "ħ" sorts
# after "z" and "h" before it, in every kind of list.
_ord = Nursery()
_ord.observe("ħ1", "Ħ", "x", "Ħs", parents=(), cues=("Ħc", "z"))
_ord.observe("i1", "Ħ", "x", "is", parents=("ħ1",), independent=True)
_ord.observe("i2", "Ħ", "x", "z", parents=("ħ1", "i1"))
_ord.observe("i3", "i", "x", "z", parents=())
_ord.observe("z1", "z", "x", "z", parents=())
_ord.promote("Ħ", actor="Ħs")
_ord.consolidate("Ħ", "i", source_id="Ħs")
_ord.consolidate("Ħ", "i", source_id="is")
_ord.consolidate("i", "z", source_id="is")
_ord_map = {"h": "ħ", "h1": "ħ1", "hs": "ħs", "hc": "ħc"}
_ord_old = _oldfold(_ord.snapshot(), _ord_map)
for _o in _ord_old["state"]["observations"].values():
    for _f in ("roots", "cues", "parents"):
        _o[_f].sort()
for _a in _ord_old["state"]["associations"].values():
    _a["observation_ids"].sort()
    _a["consumed_roots"].sort()
for _f in ("edges", "edge_sources"):
    for _e in _ord_old["state"][_f]:
        _e[:2] = sorted(_e[:2])
    _ord_old["state"][_f].sort()
for _e in _ord_old["state"]["edge_sources"]:
    _e[2].sort()
_mig, _acts = _migrate(_rehashed(_ord_old))
check("refold restores the order it disturbs, twin exact",
      _mig["state"] == _ord.snapshot()["state"]
      and {a[0] for a in _acts} == {"refold_label", "resort_edges"})
# Break 3: an iota mark with no letter under it is no label.
for _mark in ("\u0345", "\u037a", " \u0345\u200b"):
    check(f"iota-mark-only label refused {_mark!a}",
          _refused(lambda: _flabel(_mark, "x")))

# ---- Dual-key joint (snapshot v7, Dec 21 2026) --------------------
# Pins: ᾳ=(α, αι) groups with α and with ΑΙ; α and ΑΙ alone apart;
# a stored frozen α and a fresh ᾳ group together (pin above, in
# the fold section). Every typing order gives the same count.
for _order in (("ᾳ", "α"), ("α", "ᾳ"), ("ᾳ", "ΑΙ"), ("ΑΙ", "ᾳ")):
    _n = Nursery()
    for _i, _s in enumerate(_order):
        _n.observe(f"o{_i}", "sky", "x", _s, parents=(),
                   observed_at=float(_i))
    check(f"dual-key pin one root {_order}",
          _n.roots_for("sky") == frozenset({"αι"})
          and _n.root_keys_for("sky") == frozenset(
              {_n.observations["o0"].source_keys,
               _n.observations["o1"].source_keys})
          and not _n.promotion_check("sky")["eligible"])
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "ΑΙ", parents=(), observed_at=1.0)
check("dual-key pin α/ΑΙ apart, two roots, eligible",
      _n.roots_for("sky") == frozenset({"α", "αι"})
      and _n.promotion_check("sky")["eligible"])
for _order in (("α", "ΑΙ", "ᾳ"), ("ᾳ", "α", "ΑΙ"), ("ΑΙ", "ᾳ", "α")):
    _n = Nursery()
    for _i, _s in enumerate(_order):
        _n.observe(f"o{_i}", "sky", "x", _s, parents=(),
                   observed_at=float(_i))
    check(f"dual-key bridge one root any order {_order}",
          _n.roots_for("sky") == frozenset({"αι"})
          and not _n.promotion_check("sky")["eligible"])
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "ΑΙ", parents=(), observed_at=1.0)
_n.observe("o3", "sky", "x", "ᾳ", parents=(), observed_at=2.0)
check("dual-key merge is logged when it joins two groups",
      ("bridge_merge", "sky", "αι") in _n.events)
_n = Nursery()
_n.observe("o1", "sky", "x", "ᾳ", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "α", parents=(), observed_at=1.0)
check("dual-key no merge event when there were never two groups",
      not any(e[0] == "bridge_merge" for e in _n.events))
# v7 round-trip: both keys survive snapshot/rollback exactly.
_n = Nursery()
_n.observe("o1", "sky", "x", "ᾳ", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "β", parents=(), observed_at=1.0)
_n.promote("sky", actor="ᾳ")
_snap7 = _n.snapshot()
check("snapshot carries both keys",
      _snap7["state"]["version"] == SNAPSHOT_VERSION
      and _snap7["state"]["observations"]["o1"]["source_keys"]
      == ["α", "αι"]
      and _snap7["state"]["observations"]["o1"]["roots"]
      == [["α", "αι"]])
_n7 = Nursery()
check("v7 snapshot rollback exact, grouping survives",
      _n7.rollback(_copy.deepcopy(_snap7)) == _snap7["sha256"]
      and _n7.roots_for("sky") == frozenset({"αι", "β"})
      and _n7.status("sky") == "working")


def _v6ify(snap):
    # The v6 shape of the same state: full-key strings only, no
    # source_keys, old event shapes, version 6, rehashed.
    st = _copy.deepcopy(snap["state"])
    for o in st["observations"].values():
        o["roots"] = [p[1] for p in o["roots"]]
        del o["source_keys"]
    for a in st["associations"].values():
        a["consumed_roots"] = [p[1] for p in a["consumed_roots"]]
        for v in a["contradictions"].values():
            del v["source_keys"]
    events = []
    for e in st["events"]:
        if e[0] in ("contradict",):
            e = e[:4]
        elif e[0] in ("resolve", "supersede", "consolidate",
                      "consolidate_echo"):
            e = e[:4] + e[5:]
        elif e[0] in ("observe",):
            e = e[:4]
        elif e[0] in ("promote",):
            e = e[:2]
        elif e[0] in ("decay_edges",):
            e = e[:3]
        events.append(e)
    st["events"] = events
    st.pop("mark", None)
    # Joint 3 keys are v10-only: a true v6 shape never wrote
    # them (migration refuses a legacy snapshot carrying any).
    st.pop("candidacies", None)
    st.pop("presentations", None)
    st.pop("verdicts", None)
    for a in st["associations"].values():
        a.pop("stage", None)
    for entry in st["edge_sources"]:
        entry[2] = [x[1:] for x in entry[2]]
    st["version"] = 6
    return {"sha256": _hashlib.sha256(_json.dumps(
        st, sort_keys=True, allow_nan=False).encode()).hexdigest(),
        "state": st}


# A v6 snapshot is recognised as old: rollback refuses it by
# version, migration converts it.
_n = Nursery()
_n.observe("o1", "sky", "x", "alpha", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "beta", parents=(), observed_at=1.0)
_n.promote("sky", actor="alpha")
_snap6 = _v6ify(_n.snapshot())
check("v6 snapshot refused by rollback as old version",
      _refused(lambda: Nursery().rollback(_copy.deepcopy(_snap6))))
_mig, _acts = _migrate(_snap6)
check("v6 migration logs version conversion only",
      _acts == [("migrate_version", 6, SNAPSHOT_VERSION)])
_nm = Nursery()
check("v6 migrated snapshot rolls back exact, same behaviour",
      _nm.rollback(_copy.deepcopy(_mig)) == _mig["sha256"]
      and _nm.roots_for("sky") == frozenset({"alpha", "beta"})
      and _nm.status("sky") == "working")
# A v6 stored αι is untraceable: flagged, keeps only its full key.
_n = Nursery()
_n.observe("o1", "sky", "x", "ΑΙ", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "beta", parents=(), observed_at=1.0)
_n.promote("sky", actor="ΑΙ")
_snap6 = _v6ify(_n.snapshot())
_mig, _acts = _migrate(_snap6)
check("v6 untraceable αι flagged, never guessed",
      ("untraceable_label", "αι") in _acts
      and _acts[0] == ("migrate_version", 6, SNAPSHOT_VERSION)
      and _mig["state"]["observations"]["o1"]["source_keys"]
      == ["αι", "αι"])
_nm = Nursery()
_nm.rollback(_copy.deepcopy(_mig))
_nm.observe("o3", "sky", "x", "α", parents=(), observed_at=2.0)
check("migrated αι gains no bare-key grouping (flag cost)",
      _nm.roots_for("sky") == frozenset({"αι", "α", "beta"}))
_nm.observe("o4", "sky", "x", "ᾳ", parents=(), observed_at=3.0)
check("fresh ᾳ still bridges migrated αι with α by full key",
      _nm.roots_for("sky") == frozenset({"αι", "beta"}))
# Bridging re-derives a standing status: a working claim whose
# roots merge below the gate demotes at observe, on the record.
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "ΑΙ", parents=(), observed_at=1.0)
_n.promote("sky", actor="α")
check("pre-bridge claim working", _n.status("sky") == "working")
_n.observe("o3", "sky", "x", "ᾳ", parents=(), observed_at=2.0)
check("bridge demotes working claim, merge + demotion logged",
      _n.status("sky") == "quarantine"
      and ("bridge_merge", "sky", "αι") in _n.events
      and ("bridge_demote", "sky") in _n.events)
_snapb = _n.snapshot()
check("bridged state snapshot rollback exact (replay agrees)",
      Nursery().rollback(_copy.deepcopy(_snapb)) == _snapb["sha256"])
_forge = _copy.deepcopy(_snapb)
_forge["state"]["events"] = [
    e for e in _forge["state"]["events"] if e[0] != "bridge_demote"]
check("erased bridge_demote refused in replay",
      _refused(lambda: Nursery().rollback(_rehashed(_forge))))
_forge = _copy.deepcopy(_snapb)
_forge["state"]["events"] = [
    e for e in _forge["state"]["events"] if e[0] != "bridge_merge"]
check("erased bridge_merge refused in replay",
      _refused(lambda: Nursery().rollback(_rehashed(_forge))))
# A bridge that leaves the gate satisfied changes nothing standing.
_n = Nursery()
for _i, _s in enumerate(("α", "ΑΙ", "β")):
    _n.observe(f"o{_i}", "sky", "x", _s, parents=(),
               observed_at=float(_i))
_n.promote("sky", actor="α")
_n.observe("o4", "sky", "x", "ᾳ", parents=(), observed_at=3.0)
check("bridge above the gate: still working, merge logged only",
      _n.status("sky") == "working"
      and ("bridge_merge", "sky", "αι") in _n.events
      and not any(e[0] == "bridge_demote" for e in _n.events))
# A bridge never raises: one group bridged is still one group.
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "ᾳ", parents=(), observed_at=1.0)
check("bridge never raises a claim",
      _n.status("sky") == "quarantine"
      and not _n.promotion_check("sky")["eligible"])
# Restore re-derives (C1): a dispute withdrawn after a bridge
# landed during it does not restore the pre-bridge status.
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "ΑΙ", parents=(), observed_at=1.0)
_n.promote("sky", actor="α")
_n.contradict("sky", "c1", "doubt", source_id="keeper")
_n.observe("o3", "sky", "x", "ᾳ", parents=(), observed_at=2.0)
check("bridge during dispute is logged",
      ("bridge_merge", "sky", "αι") in _n.events
      and _n.status("sky") == "disputed")
check("restore after bridge re-derives: quarantine, not working",
      _n.resolve("sky", "c1", source_id="keeper") == "quarantine")
# Spent stays spent (C2): either half of a merged root spent
# spends the whole group; no spelling of it is fresh again.
_n = Nursery()
_n.observe("o1", "sky", "x", "α", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "β", parents=(), observed_at=1.0)
_n.promote("sky", actor="α")
_n.contradict("sky", "c1", "doubt", source_id="keeper")
_n.resolve("sky", "c1", source_id="keeper", disposition="sustained")
_n.observe("o3", "sky", "x", "ᾳ", parents=(), observed_at=2.0)
check("spent group: ᾳ spelling of spent α is not fresh",
      _n.promotion_check("sky")["fresh_roots"] == []
      and not _n.promotion_check("sky")["eligible"])
_n.observe("o4", "sky", "x", "ΑΙ", parents=(), observed_at=3.0)
check("spent group: ΑΙ spelling is not fresh either",
      _n.promotion_check("sky")["fresh_roots"] == []
      and not _n.promotion_check("sky")["eligible"])
_n.observe("o5", "sky", "x", "γ", parents=(), observed_at=4.0)
check("a genuinely new root is fresh and re-graduates",
      _n.promotion_check("sky")["fresh_roots"] == ["γ"]
      and _n.promote("sky", actor="α")["eligible"])
# Authority is the fence (B): bridging is for counting, never
# for power. Amended for the supersede fence (Dec 25, 2026):
# under the old direct-key rule the bridge spelling ᾳ executed
# alone; now neither spelling executes -- the road is a direct
# root's request and the keeper's act.
_n = Nursery()
_n.observe("o1", "old", "x", "ΑΙ", parents=(), observed_at=0.0)
_n.observe("o2", "old", "x", "β", parents=(), observed_at=1.0)
# Amended for fix round 3 (the house call on Grok's break #4):
# standing on an unpromoted claim reads its birth roots alone,
# so an attacher's request no longer files. The claim is
# promoted here, so both roots stand at promotion time -- the
# bridge refusals below still test exactly what they tested
# (a spelling of a fence root, and a bridge-only spelling,
# hold no power), and the direct-key road is unchanged.
_n.promote("old", actor="ΑΙ")
_n.observe("n1", "new", "x", "β", parents=(), observed_at=2.0)
check("supersede by unshared spelling refused",
      _refused(lambda: _n.supersede("old", "new", source_id="α",
                                    reason="takeover")))
check("supersede by bridge-only spelling refused",
      _refused(lambda: _n.supersede("old", "new", source_id="ᾳ",
                                    reason="author")))
check("the direct-key road: a root's request, the keeper's act",
      _n.request_supersession("old", "new", source_id="β",
                              reason="author")["requested_by"] == "β"
      and _n.supersede("old", "new", source_id="keeper",
                       reason="author") == "new")
_n = Nursery()
_n.observe("o1", "sky", "x", "ᾳ", parents=(), observed_at=0.0)
_n.observe("o2", "sky", "x", "β", parents=(), observed_at=1.0)
_n.promote("sky", actor="ᾳ")
_n.contradict("sky", "c1", "doubt", source_id="ΑΙ")
check("withdrawal by transitive-only spelling refused",
      _refused(lambda: _n.resolve("sky", "c1", source_id="α")))
check("withdrawal by directly-sharing spelling allowed",
      _n.resolve("sky", "c1", source_id="ᾳ") == "working")

# ---- Bridge-terms joint (snapshot v8, Dec 22 2026) ----------------
# Five breaks and the smaller findings of Claude's grade of b579108,
# with the keeper's rulings on supersession and quotes.
def _claims(*steps):
    _n = Nursery()
    _birth = next(_s for _s in steps if _s != "PROMOTE")
    for _i, _s in enumerate(steps):
        if _s == "PROMOTE":
            _n.promote("sky", actor=_birth)
        else:
            _n.observe(f"o{_i}", "sky", "x", _s, parents=())
    return _n


def _rolls(n):
    try:
        return Nursery().rollback(_copy.deepcopy(n.snapshot())) \
            == n.snapshot()["sha256"] and _migrate(n.snapshot())[1] == []
    except ValueError:
        return False


# Break 1: two root groups left but one spent group. The claim stayed
# working live and its own snapshot was refused.
_n = _claims("α", "ΑΙ", "PROMOTE", "z", "ᾳ")
check("bridge leaving one spent group demotes, snapshot rolls back",
      _n.status("sky") == "quarantine"
      and ("bridge_demote", "sky") in _n.events and _rolls(_n))
_n.promote("sky", actor="α")
check("and re-promotes on the root that was never spent",
      _n.status("sky") == "working" and _rolls(_n))
_n = _claims("α", "ΑΙ", "z", "PROMOTE", "ᾳ")
check("control: two spent groups left, still working",
      _n.status("sky") == "working" and _rolls(_n)
      and ("bridge_merge", "sky", "αι") in _n.events)


# Supersession ruling: a merge inherited is a merge like any other.
def _successor(new, old, late=()):
    _n = Nursery()
    for _k, _ss in (("new", new), ("old", old)):
        for _i, _s in enumerate(_ss):
            _n.observe(f"{_k}{_i}", _k, "x", _s, parents=())
        _n.promote(_k, actor=_ss[0])
    for _i, _s in enumerate(late):
        _n.observe(f"late{_i}", "old", "x", _s, parents=())
    _n.request_supersession("old", "new", source_id=old[0],
                            reason="r")
    _n.supersede("old", "new", source_id="keeper", reason="r")
    return _n


_n = _successor(("α", "ΑΙ"), ("ᾳ", "w"))
check("successor inheriting a spent ᾳ: merge logged, demoted",
      _n.status("new") == "quarantine"
      and _n.events[-2:] == [("bridge_merge", "new", "αι"),
                             ("bridge_demote", "new")]
      and _n.roots_for("new") == frozenset({"αι"}) and _rolls(_n))
_erased = _n.snapshot()
_erased["state"]["events"] = [
    e for e in _erased["state"]["events"] if e[0] != "bridge_merge"]
check("erased supersession merge refused in replay",
      _refused(lambda: Nursery().rollback(_rehashed(_erased))))
_n.observe("n9", "new", "x", "w", parents=())
check("an inherited spent root is not fresh",
      not _n.promotion_check("new")["eligible"])
_n.observe("n10", "new", "x", "y", parents=())
_n.promote("new", actor="α")
check("a genuinely fresh root re-promotes the successor",
      _n.status("new") == "working" and _rolls(_n))
_n = _successor(("a", "b"), ("c", "d"))
check("control: unrelated inherited roots demote nothing",
      _n.status("new") == "working" and _rolls(_n)
      and not any(e[0].startswith("bridge") for e in _n.events))
_n = _successor(("α", "ΑΙ"), ("α", "w"), late=("ᾳ",))
check("a spent root is inherited as its whole group",
      ("α", "αι") in _n.associations["new"].consumed_roots
      and _n.status("new") == "quarantine" and _rolls(_n))

# Break 2: conversion must not tidy a list out of order.
_n = _claims("a", "b", "PROMOTE")
_n.observe("k", "sky", "x", "c", parents=("o0", "o1"),
           independent=True)
_clean6 = _v6ify(_n.snapshot())
check("control: clean v6 converts", _migrate(_clean6)[1]
      == [("migrate_version", 6, SNAPSHOT_VERSION)])
for _name, _pick in (
        ("roots", lambda s: s["observations"]["k"]["roots"]),
        ("consumed_roots",
         lambda s: s["associations"]["sky"]["consumed_roots"])):
    _bad = _copy.deepcopy(_clean6)
    _pick(_bad["state"]).reverse()
    check(f"v6 conversion does not sort silently: {_name}",
          _refused(lambda: _migrate(_rehashed(_bad))))

# Break 4: one source pushes an edge once, however spelled.
for _order, _want in ((("ᾳ", "α"), 0.1), (("α", "ᾳ"), 0.1),
                      (("α", "ᾳ", "ΑΙ"), 0.1), (("α", "ΑΙ"), 0.19)):
    _n = Nursery()
    _n.observe("a", "a", "x", "r", parents=())
    _n.observe("b", "b", "x", "r", parents=())
    for _s in _order:
        _n.consolidate("a", "b", source_id=_s)
    check(f"edge pushes by {_order} weigh {_want}",
          abs(_n.edges[("a", "b")] - _want) < 1e-12 and _rolls(_n))
_n = Nursery()
_n.observe("a", "a", "x", "r", parents=())
_n.observe("b", "b", "x", "r", parents=())
_n.consolidate("a", "b", source_id="ᾳ")
_m = Nursery()
_m.rollback(_n.snapshot())
_m.consolidate("a", "b", source_id="α")
check("edge echo survives rollback under another spelling",
      abs(_m.edges[("a", "b")] - 0.1) < 1e-12)
_snap7 = _n.snapshot()
_snap7["state"]["version"] = 7
_snap7["state"].pop("mark", None)
_snap7["state"].pop("candidacies", None)
_snap7["state"].pop("presentations", None)
_snap7["state"].pop("verdicts", None)
for _a7 in _snap7["state"]["associations"].values():
    _a7.pop("stage", None)
_snap7["state"]["edge_sources"][0][2] = [["αι", 1]]
_snap7["state"]["events"] = [
    e[:4] if e[0] == "observe" else e
    for e in _snap7["state"]["events"]]
_snap7["state"]["events"][-1].pop(4)
_snap7 = _rehashed(_snap7)
check("v7 refused by rollback, converted and flagged by migration",
      _refused(lambda: Nursery().rollback(_copy.deepcopy(_snap7)))
      and _migrate(_snap7)[1] == [("migrate_version", 7,
                                   SNAPSHOT_VERSION),
                                  ("untraceable_label", "αι")])
_bad = _copy.deepcopy(_snap7)
_bad["state"]["edge_sources"][0][2] = [["α", "αι", 1]]
check("old version number on the new shape refused",
      _refused(lambda: _migrate(_rehashed(_bad))))

# Frozen α: before the fold it may have been ᾳ. Logged, not guessed.
_acts = _migrate(_v6ify(_claims("α", "σοφια", "beta").snapshot()))[1]
check("v6 α logged as ambiguous, iota labels as untraceable",
      _acts == [("migrate_version", 6, SNAPSHOT_VERSION),
                ("untraceable_label", "σοφια"),
                ("ambiguous_label", "α")])

# A stored bare key is its full key less iotas, nothing else.
for _src, _pair in (("a", ["zzz", "a"]), ("ΑΙ", ["a", "αι"]),
                    ("α", ["αι", "α"])):
    _bad = _claims(_src).snapshot()
    _bad["state"]["observations"]["o0"].update(
        source_keys=_pair, roots=[_pair])
    check(f"mismatched key pair refused {_pair}",
          _refused(lambda: Nursery().rollback(_rehashed(_bad))))
check("control: honest odd spellings roll back",
      all(_rolls(_claims(_s)) for _s in
          ("ᾳ", "a \u037a", "\u037a a", "ᾳΙ", "ΐ", "ιι \u0345ι")))

# Rollback type guard (house joint, Claude's test): a malformed
# snapshot gets a ValueError, never a raw TypeError leaked out of a
# set()/sorted()/membership inside the deep validation -- and a
# refused rollback leaves the Nursery exactly as it was. Migration
# wrapped these shapes; rollback did not. Each shape below is a
# rehashed snapshot, so the hash gate passes and the deep validation
# is what must refuse. On the parent head 14 of these 17 pins fail
# (the rollback raised TypeError, not ValueError). The exceptions,
# per GUARD-DIFF.md's accounting: the observation-roots pin passes
# there -- that shape was already refused cleanly, so it is kept as
# a regression pin -- the honest-snapshot control passes on both
# heads, as a control should, and the state-unchanged pin passes
# there too in isolation; its discriminating half is the
# ValueError sibling beside it, exactly as Claude weighted it.
def _tg_rich():
    n = Nursery()
    n.observe("a1", "alpha", "alpha", "root-a", observed_at=0.0,
              vector=(1.0, 0.0), cues=("shared", "alpha-cue"),
              parents=())
    n.observe("b1", "beta", "beta", "root-b", observed_at=0.0,
              vector=(0.0, 1.0), cues=("shared",), parents=())
    n.observe("a12", "alpha", "alpha", "root-z", observed_at=12.0,
              vector=(0.99, 0.01), cues=("alpha-cue",), parents=())
    n.promote("alpha")
    n.consolidate("alpha", "beta", source_id="keeper")
    n.contradict("beta", "c9", "doubt", source_id="keeper")
    n.observe("g1", "gamma", "gamma", "root-g", observed_at=1.0,
              vector=(0.5, 0.5), cues=("g",), parents=())
    n.observe("d1", "delta", "delta", "root-d", observed_at=2.0,
              vector=(0.5, 0.5), cues=("g",), parents=())
    supersede_as_keeper(n, "gamma", "delta", "root-g")
    return n


_tg_base = _tg_rich().snapshot()
_tg_shapes = [
    ("list inside roots pair",
     lambda st: st["observations"]["a1"].update(
         roots=[[["root-a"], "root-a"]])),
    ("list inside consumed_roots pair",
     lambda st: st["associations"]["alpha"].update(
         consumed_roots=[[["root-a"], "root-a"]])),
    ("dict inside consumed_roots pair",
     lambda st: st["associations"]["alpha"].update(
         consumed_roots=[[{"x": 1}, "root-a"]])),
    ("list inside parents",
     lambda st: st["observations"]["a12"].update(parents=[["a1"]])),
    ("dict inside parents",
     lambda st: st["observations"]["a12"].update(
         parents=[{"a1": 1}])),
    ("list as claim_key",
     lambda st: st["observations"]["a1"].update(claim_key=["alpha"])),
    ("int as supersedes",
     lambda st: st["associations"]["delta"].update(supersedes=5)),
    ("list inside supersedes",
     lambda st: st["associations"]["delta"].update(
         supersedes=[["gamma"]])),
    ("list inside observation_ids",
     lambda st: st["associations"]["alpha"].update(
         observation_ids=[["a1"]])),
    ("dict inside observation_ids",
     lambda st: st["associations"]["alpha"].update(
         observation_ids=[{"a1": 1}])),
    ("list inside cues",
     lambda st: st["observations"]["a1"].update(cues=[["x"]])),
    ("list as edge endpoint",
     lambda st: st.update(edges=[[["alpha"], "beta", 0.5]])),
    ("list inside edge_sources pair",
     lambda st: st.update(edge_sources=[["alpha", "beta",
                                         [[["root-a"], "root-a", 1]]]])),
    ("list as edge_sources sign",
     lambda st: st.update(edge_sources=[["alpha", "beta",
                                         [["root-a", "root-a", [1]]]]])),
]
for _tg_name, _tg_fn in _tg_shapes:
    _tg_snap = _copy.deepcopy(_tg_base)
    _tg_fn(_tg_snap["state"])
    _tg_snap = _rehashed(_tg_snap)
    check(f"rollback type guard: {_tg_name} refused with ValueError",
          _refused(lambda: Nursery().rollback(_tg_snap)))
# Nesting depth is malformed too (keeper's ruling, Dec 22: the
# promise was ANY malformed snapshot gets a ValueError). A value
# nested ~1,000 deep meets the hash gate's json.dumps and the
# _negative_zero walk before the type pass, and both recurse --
# on the parent head a raw RecursionError escapes rollback
# instead of a ValueError. The snapshot's hash is computed under
# a temporarily raised recursion limit so the test can build the
# snapshot at all; rollback itself runs under the normal limit.
def _tg_nest(depth):
    out = []
    cur = out
    for _ in range(depth):
        nxt = []
        cur.append(nxt)
        cur = nxt
    return out


_tg_snap = _copy.deepcopy(_tg_base)
_tg_snap["state"]["observations"]["a1"].update(content=_tg_nest(1000))
_tg_limit = sys.getrecursionlimit()
sys.setrecursionlimit(100000)
try:
    _tg_snap = _rehashed(_tg_snap)
finally:
    sys.setrecursionlimit(_tg_limit)
check("rollback type guard: deeply nested value refused with "
      "ValueError",
      _refused(lambda: Nursery().rollback(_tg_snap)))
# Second nesting pin, at ~600 (Claude's re-grade note on 7223640):
# which catch fires depends on the interpreter -- at depth 1,000
# Python 3.11 stops in the hash gate's json.dumps, while 3.12/3.13
# stop in the _negative_zero walk, so with only the deep pin each
# catch is untested on one of the CI interpreters. At ~600 the
# _negative_zero walk is the path that trips (measured on 3.12:
# depths >= ~500 refuse as "state nested too deeply", shallower
# nests pass both recursions and refuse at the content type check),
# so this pin makes the _negative_zero catch load-bearing on 3.11
# too, and the pair covers both catches on both CI interpreters.
_tg_snap600 = _copy.deepcopy(_tg_base)
_tg_snap600["state"]["observations"]["a1"].update(
    content=_tg_nest(600))
sys.setrecursionlimit(100000)
try:
    _tg_snap600 = _rehashed(_tg_snap600)
finally:
    sys.setrecursionlimit(_tg_limit)
check("rollback type guard: value nested 600 deep refused with "
      "ValueError",
      _refused(lambda: Nursery().rollback(_tg_snap600)))
# The second half of Claude's test, pinned separately because it
# matters more: a refused rollback -- here the worst shape, tried
# against a Nursery holding real state -- leaves the Nursery
# exactly as it was, byte for byte.
_tg_live = _tg_rich()
_tg_before = _tg_live.snapshot()
_tg_bad = _copy.deepcopy(_tg_base)
_tg_bad["state"]["observations"]["a1"].update(claim_key=["alpha"])
_tg_bad = _rehashed(_tg_bad)
check("rollback type guard: refused rollback raises ValueError "
      "on a live Nursery",
      _refused(lambda: _tg_live.rollback(_tg_bad)))
check("rollback type guard: refused rollback leaves the Nursery "
      "exactly as it was",
      _tg_live.snapshot() == _tg_before)
check("rollback type guard: honest snapshot still exact",
      _tg_live.rollback(_copy.deepcopy(_tg_base))
      == _tg_base["sha256"])

print(f"nursery suite ALL PASS ({PASS} checks)")
