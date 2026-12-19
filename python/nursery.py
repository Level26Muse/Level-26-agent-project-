#!/usr/bin/env python3
"""The Nursery: memory quarantine with associative ranking.

ChatGPT Audit005 contribution (Dec 19, 2026), rebuilt as a falsifiable
joint beside the grade ledger: an association is born quarantined and
graduates only on provenance, never on activation.

Design, in one paragraph. Every observation carries provenance: a
source and, optionally, parent observations it was derived from. Its
*lineage roots* are the origin sources reached by walking parents to
the leaves, so ten copies of one report are one root, not ten
witnesses. Promotion from ``quarantine`` to ``working`` requires at
least two independent lineage roots, no unresolved contradiction, and
a modern-Hopfield separation margin at or above a stated threshold.
ACT-R activation (base level + fan-penalised cue association) and
restart diffusion rank candidates for inspection; they cannot promote,
because activation is a ranking device, not evidence. A contradiction
demotes ``working`` to ``disputed``; disputed associations stay usable
for investigation and can graduate again when the contradiction is
resolved and the promotion rule re-passes. Retrieval never strengthens
anything by itself (no Hebbian feedback loop): edge weights change
only through an explicit, provenance-bearing consolidation event, with
Oja-style decay and a hard cap. Every state can be snapshotted to a
canonical hash and rolled back exactly.

Grok eight invariants (Dec 19, 2026), applied as falsifiable rules:
(1) canonical -- an order-independent canonical projection hashes the
same however observations arrived; (2) supersession -- a superseded
claim is a retained tombstone, never deleted, never promotable, and
only the canonical head accepts new observations; (3) consuming --
promotion consumes the root set it used, so re-promotion after a
demotion needs a fresh root, and a mere check consumes nothing;
(4) promotion gate -- every term (roots, fresh root, contradiction,
margin, not superseded) is shown and all must pass; ranking,
retrieval and consolidation cannot bypass it; (5) bounds -- every
parameter and input is finite and range-checked, probabilities stay
in (0, 1), diffusion mass is conserved; (6) echo -- copies, parent
chains and repeated retrieval add no roots and strengthen nothing;
(7) hash -- snapshots carry version + config and roll back exact or
refused, structurally inconsistent states refused even with a
recomputed hash; (8) decay -- activation decays with age and edges
decay only by explicit provenance-bearing event, and decay never
promotes or demotes by itself.

Boundaries, labelled: vectors and cues are supplied by the caller --
this module does not embed, parse, or understand content. Lineage is
as declared; a liar who declares two roots for one origin defeats the
independence count, so roots are custody claims, not proof of
independence. Hopfield margin measures separation in the supplied
geometry, not truth. ACT-R parameters are modelling choices, not
constants of nature. Support/activation scores are refused as truth
measures throughout.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field

STATUSES = ("quarantine", "working", "disputed", "superseded")
SNAPSHOT_VERSION = 2


def _bounded(value, lo, hi, name, *, lo_open=False, hi_open=False):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < lo or (lo_open and value == lo):
        raise ValueError(f"{name} out of bounds")
    if value > hi or (hi_open and value == hi):
        raise ValueError(f"{name} out of bounds")
    return value


def _label(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError(f"{name} must be a non-empty label <= 128 chars")
    return value


def _finite_vector(vector, name="vector"):
    values = tuple(float(v) for v in vector)
    if not values or len(values) > 1024:
        raise ValueError(f"{name} must be non-empty and <= 1024 dims")
    if not all(math.isfinite(v) for v in values):
        raise ValueError(f"{name} must be finite")
    norm = math.sqrt(sum(v * v for v in values))
    if norm == 0.0:
        raise ValueError(f"{name} must be non-zero")
    return tuple((v / norm) + 0.0 for v in values)  # -0.0 -> 0.0 canonical


@dataclass
class Observation:
    obs_id: str
    claim_key: str
    content: str
    source_id: str
    parents: tuple = ()
    observed_at: float = 0.0
    vector: tuple = ()
    cues: tuple = ()
    roots: frozenset = frozenset()


@dataclass
class Association:
    claim_key: str
    status: str = "quarantine"
    observation_ids: list = field(default_factory=list)
    contradictions: dict = field(default_factory=dict)  # id -> reason
    promotions: int = 0
    demotions: int = 0
    superseded_by: str = ""
    supersedes: list = field(default_factory=list)
    consumed_roots: frozenset = frozenset()


class Nursery:
    """Quarantine store: provenance gates promotion, math only ranks."""

    def __init__(self, *, min_roots=2, margin_threshold=0.05, beta=8.0,
                 decay=0.5, fan_strength=2.0, alpha=0.5, tau=0.0,
                 noise=0.4, edge_cap=1.0, oja_eta=0.1):
        if int(min_roots) != min_roots or not 1 <= min_roots <= 16:
            raise ValueError("min_roots must be an int in [1, 16]")
        self.min_roots = int(min_roots)
        self.margin_threshold = _bounded(margin_threshold, 0.0, 2.0,
                                         "margin_threshold")
        self.beta = _bounded(beta, 0.0, 100.0, "beta", lo_open=True)
        self.decay = _bounded(decay, 0.0, 2.0, "decay")
        self.fan_strength = _bounded(fan_strength, 0.0, 10.0,
                                     "fan_strength")
        self.alpha = _bounded(alpha, 0.0, 1.0, "alpha",
                              lo_open=True, hi_open=True)
        self.tau = _bounded(tau, -20.0, 20.0, "tau")
        self.noise = _bounded(noise, 0.0, 5.0, "noise", lo_open=True)
        self.edge_cap = _bounded(edge_cap, 0.0, 10.0, "edge_cap",
                                 lo_open=True)
        self.oja_eta = _bounded(oja_eta, 0.0, 1.0, "oja_eta",
                                lo_open=True)
        self.observations = {}       # obs_id -> Observation
        self.associations = {}       # claim_key -> Association
        self.edges = {}              # (a, b) sorted -> weight
        self.events = []             # provenance-bearing event log
        self.retrievals = 0

    # -- provenance ----------------------------------------------------
    def observe(self, obs_id, claim_key, content, source_id, *,
                parents=(), observed_at=0.0, vector=(), cues=()):
        """Record one observation. Born quarantined, always."""
        _label(obs_id, "obs_id"); _label(claim_key, "claim_key")
        _label(source_id, "source_id")
        if not isinstance(content, str) or len(content) > 10000:
            raise ValueError("content must be a string <= 10000 chars")
        observed_at = _bounded(observed_at, 0.0, 1e12, "observed_at")
        if obs_id in self.observations:
            raise ValueError(f"duplicate observation {obs_id!r}")
        existing = self.associations.get(claim_key)
        if existing is not None and existing.status == "superseded":
            raise ValueError(
                f"{claim_key!r} is superseded by "
                f"{existing.superseded_by!r}: observe the canonical head")
        if len(set(parents)) != len(parents):
            raise ValueError("duplicate parents")
        parents = tuple(sorted(parents))
        roots = set()
        for parent in parents:
            if parent not in self.observations:
                raise ValueError(f"unknown parent observation {parent!r}")
            roots |= self.observations[parent].roots
        if not parents:
            roots = {source_id}
        obs = Observation(
            obs_id=obs_id, claim_key=claim_key, content=content,
            source_id=source_id, parents=parents,
            observed_at=float(observed_at),
            vector=_finite_vector(vector) if vector else (),
            cues=tuple(sorted({_label(c, "cue") for c in cues})),
            roots=frozenset(roots))
        self.observations[obs_id] = obs
        assoc = self.associations.setdefault(claim_key, Association(claim_key))
        assoc.observation_ids.append(obs_id)
        self.events.append(("observe", obs_id, claim_key, source_id))
        return obs

    def roots_for(self, claim_key):
        roots = set()
        for obs_id in self.associations[claim_key].observation_ids:
            roots |= self.observations[obs_id].roots
        return frozenset(roots)

    def status(self, claim_key):
        return self.associations[claim_key].status

    def canonical_head(self, claim_key):
        """Follow supersession to the live head; cycles are refused."""
        seen = set()
        key = claim_key
        while self.associations[key].superseded_by:
            if key in seen:
                raise ValueError("supersession cycle")
            seen.add(key)
            key = self.associations[key].superseded_by
        return key

    def _active(self):
        return [k for k, a in self.associations.items()
                if a.status != "superseded"]

    def supersede(self, old_key, new_key, *, source_id, reason=""):
        """Retire old_key as a tombstone pointing at its replacement.

        Nothing is deleted: observations, contradictions and history
        stay readable. The old claim can never promote again and
        accepts no new observations; the new claim must itself be a
        live head, so chains are canonical and acyclic.
        """
        _label(source_id, "source_id")
        if old_key == new_key:
            raise ValueError("a claim cannot supersede itself")
        old = self.associations[old_key]
        new = self.associations[new_key]
        if old.status == "superseded":
            raise ValueError(f"{old_key!r} already superseded by "
                             f"{old.superseded_by!r}")
        if new.status == "superseded":
            raise ValueError(f"{new_key!r} is superseded; supersede "
                             "into the canonical head "
                             f"{self.canonical_head(new_key)!r}")
        if old_key in new.supersedes or new_key in old.supersedes:
            raise ValueError("supersession cycle")
        old.status = "superseded"
        old.superseded_by = new_key
        new.supersedes.append(old_key)
        self.events.append(("supersede", old_key, new_key, source_id))
        return new_key

    # -- Hopfield margin -------------------------------------------------
    def hopfield_margin(self, claim_key):
        """Separation of this claim's centroid from its nearest rival.

        Modern-Hopfield reading: score the claim centroid against every
        claim centroid, sharpen with softmax(beta * score). The margin
        is top1 - top2 of the *scores* for this claim versus the best
        other claim; the softmax mass on itself is reported too. A
        claim with no vector, or no rival, has margin None -- absence
        of a rival is not separation evidence.
        """
        centroids = {}
        for key in self._active():
            assoc = self.associations[key]
            vectors = [self.observations[i].vector
                       for i in assoc.observation_ids
                       if self.observations[i].vector]
            if vectors:
                dim = len(vectors[0])
                if any(len(v) != dim for v in vectors):
                    raise ValueError("vector dimensions must agree")
                centroids[key] = _finite_vector(
                    [sum(v[d] for v in vectors) / len(vectors)
                     for d in range(dim)])
        if claim_key not in centroids or len(centroids) < 2:
            return {"margin": None, "self_mass": None, "rival": None}
        cue = centroids[claim_key]
        scores = {k: sum(a * b for a, b in zip(cue, c))
                  for k, c in centroids.items()}
        rival = max((k for k in scores if k != claim_key),
                    key=lambda k: scores[k])
        margin = scores[claim_key] - scores[rival]
        peak = max(self.beta * s for s in scores.values())
        weights = {k: math.exp(self.beta * s - peak)
                   for k, s in scores.items()}
        self_mass = weights[claim_key] / sum(weights.values())
        return {"margin": margin, "self_mass": self_mass, "rival": rival}

    def retrieve(self, cue_vector, *, margin_threshold=None):
        """Soft Hopfield lookup over claim centroids; abstains on blends.

        Returns the ranked claims with softmax mass, or an abstention
        when the top-two score margin is below threshold -- a blend of
        two memories is a new, unattributable memory, so the Nursery
        refuses to name it. Retrieval changes no weights and no status.
        """
        self.retrievals += 1
        cue = _finite_vector(cue_vector, "cue_vector")
        threshold = (self.margin_threshold if margin_threshold is None
                     else margin_threshold)
        ranked = []
        for key in self._active():
            info = self.hopfield_margin(key)
            # score cue against this claim via its margin machinery's
            # centroid: recompute directly for clarity
            vectors = [self.observations[i].vector
                       for i in self.associations[key].observation_ids
                       if self.observations[i].vector]
            if not vectors:
                continue
            dim = len(vectors[0])
            centroid = _finite_vector(
                [sum(v[d] for v in vectors) / len(vectors)
                 for d in range(dim)])
            if len(centroid) != len(cue):
                raise ValueError("cue dimension must match stored vectors")
            ranked.append((key, sum(a * b for a, b in zip(cue, centroid)),
                           info["margin"]))
        if not ranked:
            return {"abstain": True, "reason": "no vectored claims",
                    "ranked": []}
        ranked.sort(key=lambda item: item[1], reverse=True)
        peak = max(self.beta * score for _, score, _ in ranked)
        masses = [math.exp(self.beta * score - peak)
                  for _, score, _ in ranked]
        total = sum(masses)
        out = [{"claim_key": key, "score": score, "mass": mass / total,
                "status": self.status(key)}
               for (key, score, _), mass in zip(ranked, masses)]
        margin = ranked[0][1] - ranked[1][1] if len(ranked) > 1 else None
        if margin is None or margin < threshold:
            return {"abstain": True,
                    "reason": "margin below threshold: blend, not a memory",
                    "margin": margin, "ranked": out}
        return {"abstain": False, "margin": margin, "ranked": out}

    # -- ACT-R activation + diffusion (ranking only) ---------------------
    def actr_activation(self, claim_key, cue_elements, *, now):
        """A_i = B_i + sum_j W_j * (S - ln fan_j). Ranks; never promotes."""
        now = _bounded(now, 0.0, 1e12, "now")
        assoc = self.associations[claim_key]
        ages = [max(now - self.observations[i].observed_at, 1e-9)
                for i in assoc.observation_ids]
        base = math.log(sum(age ** -self.decay for age in ages))
        cues = list(cue_elements)
        assoc_term = 0.0
        if cues:
            weight = 1.0 / len(cues)
            for cue in cues:
                fan = sum(1 for a in self.associations.values()
                          if any(cue in self.observations[i].cues
                                 for i in a.observation_ids))
                linked = any(cue in self.observations[i].cues
                             for i in assoc.observation_ids)
                if linked and fan:
                    assoc_term += weight * (self.fan_strength
                                            - math.log(fan))
        activation = base + assoc_term
        z = (activation - self.tau) / self.noise
        probability = (1.0 / (1.0 + math.exp(-z)) if z >= 0
                       else math.exp(z) / (1.0 + math.exp(z)))
        return {"base_level": base, "association": assoc_term,
                "activation": activation, "probability": probability}

    def diffusion(self, seed_claims, *, steps=200, tol=1e-12):
        """Restart diffusion a' = alpha * W~ a + (1-alpha) s.

        Nodes are claims; links are explicit consolidation edges plus
        shared-cue links. Column-normalised, so a hub splits its mass
        (fan dilution). Returns the fixed-point ranking.
        """
        nodes = sorted(self._active())
        if not nodes:
            return {}
        index = {node: i for i, node in enumerate(nodes)}
        adjacency = {node: {} for node in nodes}
        for (a, b), weight in self.edges.items():
            if a in index and b in index:
                adjacency[a][b] = adjacency[a].get(b, 0.0) + weight
                adjacency[b][a] = adjacency[b].get(a, 0.0) + weight
        cue_claims = {}
        for key in nodes:
            assoc = self.associations[key]
            for obs_id in assoc.observation_ids:
                for cue in self.observations[obs_id].cues:
                    cue_claims.setdefault(cue, set()).add(key)
        for claims in cue_claims.values():
            for a in claims:
                for b in claims:
                    if a != b:
                        adjacency[a][b] = adjacency[a].get(b, 0.0) + 1.0
        seed = [0.0] * len(nodes)
        seeds = [s for s in seed_claims if s in index]
        if not seeds:
            raise ValueError("at least one known seed claim is required")
        for s in seeds:
            seed[index[s]] += 1.0 / len(seeds)
        activation = list(seed)
        for _ in range(steps):
            nxt = [(1.0 - self.alpha) * s for s in seed]
            for node in nodes:
                out = adjacency[node]
                total = sum(out.values())
                if not total:
                    nxt[index[node]] += self.alpha * activation[index[node]]
                    continue
                share = self.alpha * activation[index[node]] / total
                for neighbour, weight in out.items():
                    nxt[index[neighbour]] += share * weight
            delta = max(abs(a - b) for a, b in zip(nxt, activation))
            activation = nxt
            if delta < tol:
                break
        return {node: activation[index[node]] for node in nodes}

    def rank(self, cue_elements, *, now, seed_claims=()):
        """Combined ranking with the decomposition kept visible."""
        diffusion = self.diffusion(seed_claims) if seed_claims else {}
        rows = []
        for key in self._active():
            actr = self.actr_activation(key, cue_elements, now=now)
            rows.append({
                "claim_key": key, "status": self.status(key),
                "actr": actr["activation"],
                "diffusion": diffusion.get(key, 0.0),
                "score": actr["activation"] + diffusion.get(key, 0.0),
            })
        rows.sort(key=lambda row: row["score"], reverse=True)
        return rows

    # -- promotion / contradiction / rollback ---------------------------
    def promotion_check(self, claim_key):
        """The graduation rule, with every term shown. No hidden score."""
        assoc = self.associations[claim_key]
        roots = self.roots_for(claim_key)
        hopfield = self.hopfield_margin(claim_key)
        reasons = []
        if assoc.status == "superseded":
            reasons.append(f"superseded by {assoc.superseded_by!r}: "
                           "tombstones never graduate")
        fresh = roots - assoc.consumed_roots
        if assoc.consumed_roots and not fresh:
            reasons.append("promotion gate is consuming: the root set "
                           "was already spent; a fresh root is required "
                           "to re-graduate")
        if len(roots) < self.min_roots:
            reasons.append(
                f"lineage roots {len(roots)} < {self.min_roots}: "
                "copies of one origin are one witness")
        if assoc.contradictions:
            reasons.append(
                f"{len(assoc.contradictions)} unresolved contradiction(s)")
        if hopfield["margin"] is None:
            reasons.append("no Hopfield separation evidence "
                           "(missing vector or rival)")
        elif hopfield["margin"] < self.margin_threshold:
            reasons.append(
                f"Hopfield margin {hopfield['margin']:.4f} < "
                f"{self.margin_threshold}: too close to rival "
                f"{hopfield['rival']!r} to graduate")
        return {"claim_key": claim_key, "eligible": not reasons,
                "roots": sorted(roots), "fresh_roots": sorted(fresh),
                "consumed_roots": sorted(assoc.consumed_roots),
                "hopfield": hopfield,
                "contradictions": dict(assoc.contradictions),
                "reasons": reasons}

    def promote(self, claim_key):
        check = self.promotion_check(claim_key)
        assoc = self.associations[claim_key]
        if check["eligible"] and assoc.status != "working":
            assoc.status = "working"
            assoc.promotions += 1
            assoc.consumed_roots = frozenset(check["roots"])
            self.events.append(("promote", claim_key))
        return check

    def contradict(self, claim_key, contradiction_id, reason):
        _label(contradiction_id, "contradiction_id")
        assoc = self.associations[claim_key]
        if assoc.status == "superseded":
            raise ValueError("superseded tombstone: contradict the head "
                             f"{self.canonical_head(claim_key)!r}")
        assoc.contradictions[contradiction_id] = reason
        if assoc.status == "working":
            assoc.status = "disputed"
            assoc.demotions += 1
        elif assoc.status == "quarantine":
            assoc.status = "disputed"
        self.events.append(("contradict", claim_key, contradiction_id))
        return assoc.status

    def resolve(self, claim_key, contradiction_id):
        assoc = self.associations[claim_key]
        assoc.contradictions.pop(contradiction_id, None)
        if not assoc.contradictions and assoc.status == "disputed":
            assoc.status = "quarantine"  # must re-earn promotion
        self.events.append(("resolve", claim_key, contradiction_id))
        return assoc.status

    def consolidate(self, claim_a, claim_b, *, source_id, strength=1.0):
        """Explicit Hebbian edge event: Oja decay, hard cap, provenance.

        The only way edge weights change. Retrieval alone never calls
        this, so the store cannot confirm its own rankings.
        """
        if claim_a == claim_b:
            raise ValueError("no self-edges")
        _label(source_id, "source_id")
        strength = _bounded(strength, -1.0, 1.0, "strength")
        for key in (claim_a, claim_b):
            if self.associations[key].status == "superseded":
                raise ValueError("no edges to a superseded tombstone")
        key = tuple(sorted((claim_a, claim_b)))
        old = self.edges.get(key, 0.0)
        updated = old + self.oja_eta * strength * (1.0 - old)
        self.edges[key] = max(-self.edge_cap,
                              min(self.edge_cap, updated))
        self.events.append(("consolidate", claim_a, claim_b, source_id))
        return self.edges[key]

    def decay_edges(self, rate, *, source_id):
        """Explicit edge decay: provenance-bearing, status-neutral.

        Decay shrinks ranking glue only; it never promotes, demotes,
        or deletes a claim. Rate is bounded in [0, 1]; edges that
        decay below 1e-12 are pruned and the event is logged.
        """
        _label(source_id, "source_id")
        rate = _bounded(rate, 0.0, 1.0, "rate")
        kept = {}
        for key, weight in self.edges.items():
            shrunk = weight * (1.0 - rate)
            if abs(shrunk) >= 1e-12:
                kept[key] = shrunk
        self.edges = kept
        self.events.append(("decay_edges", str(rate), source_id))
        return dict(self.edges)

    # -- snapshot / rollback ---------------------------------------------
    def _config(self):
        return {"min_roots": self.min_roots,
                "margin_threshold": self.margin_threshold,
                "beta": self.beta, "decay": self.decay,
                "fan_strength": self.fan_strength, "alpha": self.alpha,
                "tau": self.tau, "noise": self.noise,
                "edge_cap": self.edge_cap, "oja_eta": self.oja_eta}

    def _canonical_state(self):
        return {
            "version": SNAPSHOT_VERSION,
            "config": self._config(),
            "observations": {
                obs_id: {
                    "claim_key": o.claim_key, "content": o.content,
                    "source_id": o.source_id, "parents": list(o.parents),
                    "observed_at": o.observed_at,
                    "vector": list(o.vector), "cues": list(o.cues),
                    "roots": sorted(o.roots),
                } for obs_id, o in sorted(self.observations.items())},
            "associations": {
                key: {"status": a.status,
                      "observation_ids": sorted(a.observation_ids),
                      "contradictions": dict(sorted(
                          a.contradictions.items())),
                      "promotions": a.promotions,
                      "demotions": a.demotions,
                      "superseded_by": a.superseded_by,
                      "supersedes": sorted(a.supersedes),
                      "consumed_roots": sorted(a.consumed_roots)}
                for key, a in sorted(self.associations.items())},
            "edges": [[a, b, w] for (a, b), w in sorted(self.edges.items())],
            "events": [list(e) for e in self.events],
        }

    def canonical_hash(self):
        """Order-independent hash of the memory, not of its arrival.

        Events and retrieval counts are history, not state, so they
        are excluded: the same observations, statuses, edges and
        config hash identically however they arrived. The snapshot
        hash (below) covers history too and is the rollback guard.
        """
        state = self._canonical_state()
        state.pop("events")
        blob = json.dumps(state, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()

    def snapshot(self):
        state = self._canonical_state()
        blob = json.dumps(state, sort_keys=True).encode()
        return {"sha256": hashlib.sha256(blob).hexdigest(), "state": state}

    def rollback(self, snapshot):
        blob = json.dumps(snapshot["state"], sort_keys=True).encode()
        if hashlib.sha256(blob).hexdigest() != snapshot["sha256"]:
            raise ValueError("snapshot hash mismatch: refusing rollback")
        state = snapshot["state"]
        if state.get("version") != SNAPSHOT_VERSION:
            raise ValueError("snapshot version mismatch: refusing")
        if state.get("config") != self._config():
            raise ValueError("snapshot config mismatch: refusing rollback "
                             "into different gate parameters")
        obs_ids = set(state["observations"])
        for key, a in state["associations"].items():
            if a["status"] not in STATUSES:
                raise ValueError(f"unknown status {a['status']!r}")
            if not set(a["observation_ids"]) <= obs_ids:
                raise ValueError("association references unknown "
                                 "observation: structurally inconsistent")
            if a["status"] == "superseded" and not a["superseded_by"]:
                raise ValueError("superseded without a head: inconsistent")
            if a["superseded_by"] and a["superseded_by"] not in \
                    state["associations"]:
                raise ValueError("superseded_by unknown claim")
            roots = set()
            for oid in a["observation_ids"]:
                roots |= set(state["observations"][oid]["roots"])
            if not set(a["consumed_roots"]) <= roots:
                raise ValueError("consumed roots not among lineage roots")
        for o in state["observations"].values():
            if not set(o["parents"]) <= obs_ids:
                raise ValueError("observation parent unknown: inconsistent")
        self.observations = {
            obs_id: Observation(
                obs_id=obs_id, claim_key=o["claim_key"],
                content=o["content"], source_id=o["source_id"],
                parents=tuple(o["parents"]),
                observed_at=o["observed_at"],
                vector=tuple(o["vector"]), cues=tuple(o["cues"]),
                roots=frozenset(o["roots"]))
            for obs_id, o in state["observations"].items()}
        self.associations = {
            key: Association(
                claim_key=key, status=a["status"],
                observation_ids=list(a["observation_ids"]),
                contradictions=dict(a["contradictions"]),
                promotions=a["promotions"], demotions=a["demotions"],
                superseded_by=a["superseded_by"],
                supersedes=list(a["supersedes"]),
                consumed_roots=frozenset(a["consumed_roots"]))
            for key, a in state["associations"].items()}
        self.edges = {(a, b): w for a, b, w in state["edges"]}
        self.events = [tuple(e) for e in state["events"]]
        return self.snapshot()["sha256"]


def _self_test():
    nursery = Nursery()
    nursery.observe("o1", "sky-blue", "sky is blue", "bird-a",
                    observed_at=0.0, vector=(1.0, 0.0), cues=("sky",))
    nursery.observe("o2", "sky-blue", "sky is blue (copy)", "bird-b",
                    parents=("o1",), observed_at=1.0,
                    vector=(1.0, 0.0), cues=("sky",))
    nursery.observe("o3", "grass-green", "grass is green", "bird-c",
                    observed_at=1.0, vector=(0.0, 1.0), cues=("grass",))
    check = nursery.promote("sky-blue")
    assert not check["eligible"], "one root must not graduate"
    nursery.observe("o4", "sky-blue", "sky is blue", "bird-d",
                    observed_at=2.0, vector=(0.99, 0.01), cues=("sky",))
    check = nursery.promote("sky-blue")
    assert check["eligible"] and nursery.status("sky-blue") == "working"
    snap = nursery.snapshot()
    nursery.contradict("sky-blue", "c1", "dusk report")
    assert nursery.status("sky-blue") == "disputed"
    assert nursery.rollback(snap) == snap["sha256"]
    assert nursery.status("sky-blue") == "working"
    print("nursery self-test ALL PASS")


if __name__ == "__main__":
    _self_test()
