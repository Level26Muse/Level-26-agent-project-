#!/usr/bin/env python3
"""Dot ranking wiring: swarm proposes, three birds select, Dot ranks.

The Castle joint Patrick picked by lean (Dec 19, 2026): efficiency and
progress come from wiring the pieces that already have teeth -- the
grade ledger, the Nursery, and the assertion guard -- into one
selection choke-point, instead of adding another mathematical
component. Hundreds of small workers (bees) search and gather; three
larger birds contemplate and select; Dot, the Librarian, ranks what
survives for inspection. Nobody in that chain certifies truth.

The choke, in one paragraph. Bees can only *propose* findings; a bee
holds no writer token, no Nursery handle, and no selection power, so a
bee cannot admit its own finding however hot it ranks. Selection
requires a quorum of distinct birds (default 2 of 3, three named
roles), and a bird that proposed a finding cannot vote on it. Every
selected finding passes the guard first: a non-corroborating guard
kind (attribution, hypothetical, negation, role-reversal, ...) can be
selected for *investigation* but can never enter the ledger as
corroboration, and support 0 never mints a proven drawer. Admitted
findings are born quarantined in the Nursery and appended to the
ledger through the one writer this module holds; promotion out of
quarantine is the Nursery's provenance gate alone -- Dot's ranking,
however hot, promotes nothing and demotes nothing. Echo is collapsed
before it can count: duplicate (claim, source hash, family) findings
are one witness, per-bee and per-lineage-root caps stop flooding, and
copies inherit their parent's roots. Dissent is preserved, not
outvoted: a contradicting finding demotes through the Nursery and
stays rankable, and ranking always surfaces at least one disputed
claim when one exists, so a hot consensus cannot bury it. Every
selection batch mints a canonical receipt hash; replaying a batch id
is refused.

Dot ranking itself is a read-only reorder with the decomposition
visible: corroboration families (ledger, guard-gated), lineage roots
(Nursery), status, ACT-R activation and diffusion (Nursery math).
Ranking is salience for inspection. It is refused as a truth measure,
exactly as support and activation are refused in the modules it
wires. Boundaries, labelled: lineage and evidence family are as
declared -- a liar declaring two roots for one origin defeats the
count, so roots/families are custody claims, not proof of
independence; bird identity is a caller-supplied label, not
authentication (a process/service split is the real boundary, as with
the ledger reader); vectors/cues are caller-supplied; the guard is
structural/lexical, not understanding; sealed canary withheld.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from grade_ledger import (CORROBORATING, GradeLedgerWriter,
                          support_assessment)
from nursery import Nursery

BIRD_ROLES = ("gather", "sift", "check")  # three larger birds
RELATIONS = ("supports", "contradicts", "investigates")
VERDICTS = ("proven", "working-but-certified", "disputed", "refused")


def _label(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError(f"{name} must be a non-empty label <= 128 chars")
    return value


def _text(value, name, limit=10000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{name} must be non-empty text <= {limit} chars")
    return value


class Finding:
    """One bee proposal. Carries provenance; carries no authority."""

    __slots__ = ("finding_id", "bee_id", "claim_key", "claim_text",
                 "quote", "source_uri", "source_hash", "evidence_family",
                 "source_id", "parents", "relation", "verdict",
                 "observed_at", "vector", "cues")

    def __init__(self, finding_id, bee_id, claim_key, claim_text, quote,
                 source_uri, source_hash, evidence_family, source_id, *,
                 parents=(), relation="supports",
                 verdict="working-but-certified", observed_at=0.0,
                 vector=(), cues=()):
        self.finding_id = _label(finding_id, "finding_id")
        self.bee_id = _label(bee_id, "bee_id")
        self.claim_key = _label(claim_key, "claim_key")
        self.claim_text = _text(claim_text, "claim_text", 2000)
        self.quote = _text(quote, "quote")
        self.source_uri = _text(source_uri, "source_uri", 2000)
        self.source_hash = _label(source_hash, "source_hash")
        self.evidence_family = _label(evidence_family, "evidence_family")
        self.source_id = _label(source_id, "source_id")
        if relation not in RELATIONS:
            raise ValueError(f"relation must be one of {RELATIONS}")
        if verdict not in VERDICTS:
            raise ValueError(f"verdict must be one of {VERDICTS}")
        self.relation = relation
        self.verdict = verdict
        self.parents = tuple(sorted({_label(p, "parent") for p in parents}))
        if len(self.parents) != len(tuple(parents)):
            raise ValueError("duplicate parents")
        observed_at = float(observed_at)
        if not math.isfinite(observed_at) or not 0.0 <= observed_at <= 1e12:
            raise ValueError("observed_at out of bounds")
        self.observed_at = observed_at
        self.vector = tuple(vector)
        self.cues = tuple(cues)

    def echo_key(self):
        return (self.claim_key, self.source_hash, self.evidence_family)


class DotRanker:
    """The selection choke: bees propose, birds quorum-select, Dot ranks.

    Holds the only ledger writer and the Nursery. Swarm-facing surface
    is propose() + rank() + reader(); selection is bird-quorum only.
    """

    def __init__(self, ledger_path, *, birds=BIRD_ROLES, quorum=2,
                 per_bee_cap=20, per_root_cap=5, batch_cap=200,
                 nursery=None, hmac_key=None):
        birds = tuple(_label(b, "bird") for b in birds)
        if len(birds) != 3 or len(set(birds)) != 3:
            raise ValueError("exactly three distinct birds (it comes in 3's)")
        if int(quorum) != quorum or not 1 <= quorum <= 3:
            raise ValueError("quorum must be an int in [1, 3]")
        for name, cap in (("per_bee_cap", per_bee_cap),
                          ("per_root_cap", per_root_cap),
                          ("batch_cap", batch_cap)):
            if int(cap) != cap or not 1 <= cap <= 100000:
                raise ValueError(f"{name} must be an int in [1, 100000]")
        self.birds = birds
        self.quorum = int(quorum)
        self.per_bee_cap = int(per_bee_cap)
        self.per_root_cap = int(per_root_cap)
        self.batch_cap = int(batch_cap)
        self.nursery = nursery if nursery is not None else Nursery()
        self._token = hashlib.sha256(os.urandom(32)).hexdigest()
        self._writer = GradeLedgerWriter(ledger_path, self._token,
                                         hmac_key=hmac_key)
        self._pending = {}       # finding_id -> Finding
        self._admitted = {}      # finding_id -> receipt row
        self._echo_seen = set()  # echo keys already admitted/pending
        self._batches = {}       # batch_id -> receipt hash
        self._bee_counts = {}
        self._root_counts = {}

    # -- swarm surface: propose and read, never admit --------------------
    def propose(self, finding):
        """A bee proposal. Born pending; ranking cannot admit it."""
        if not isinstance(finding, Finding):
            raise ValueError("propose() takes a Finding")
        if finding.finding_id in self._pending or \
                finding.finding_id in self._admitted:
            raise ValueError(f"duplicate finding {finding.finding_id!r}")
        if finding.echo_key() in self._echo_seen:
            raise ValueError("echo refused: same claim, source hash and "
                             "family is one witness, however many bees "
                             "repeat it")
        if self._bee_counts.get(finding.bee_id, 0) >= self.per_bee_cap:
            raise ValueError(f"per-bee cap {self.per_bee_cap} reached for "
                             f"{finding.bee_id!r}: flooding is not search")
        if len(self._pending) >= self.batch_cap:
            raise ValueError("pending batch full: birds must select "
                             "before more gathering is admitted")
        self._pending[finding.finding_id] = finding
        self._echo_seen.add(finding.echo_key())
        self._bee_counts[finding.bee_id] = \
            self._bee_counts.get(finding.bee_id, 0) + 1
        return finding.finding_id

    def reader(self):
        """Keyless ledger reader for Dot/birds: counts, never minting."""
        return self._writer.reader()

    def pending(self):
        return sorted(self._pending)

    # -- the choke: bird quorum selection --------------------------------
    def select(self, batch_id, votes, *, now=0.0):
        """Birds select pending findings into Nursery + ledger.

        votes: {finding_id: [bird, ...]}. A finding is admitted only
        with >= quorum distinct birds, none of them its proposing bee.
        Guard decides what admission means: corroborating support may
        corroborate; anything else is investigation/disputed only.
        Returns a canonical receipt; replaying batch_id is refused.
        """
        _label(batch_id, "batch_id")
        if batch_id in self._batches:
            raise ValueError(f"batch {batch_id!r} already selected: "
                             "replay refused")
        if not isinstance(votes, dict) or not votes:
            raise ValueError("votes must be a non-empty dict")
        if len(votes) > self.batch_cap:
            raise ValueError("batch exceeds batch_cap")
        # Validate the whole batch before admitting any row: a bad
        # batch admits nothing (atomic choke, no partial minting).
        plan = []
        for finding_id in sorted(votes):
            finding = self._pending.get(finding_id)
            if finding is None:
                raise ValueError(f"unknown or already-admitted finding "
                                 f"{finding_id!r}")
            voters = votes[finding_id]
            if not isinstance(voters, (list, tuple)):
                raise ValueError("voters must be a list of birds")
            voters = [_label(v, "bird") for v in voters]
            if len(set(voters)) != len(voters):
                raise ValueError("duplicate bird vote: one bird, one vote")
            unknown = [v for v in voters if v not in self.birds]
            if unknown:
                raise ValueError(f"not birds: {unknown!r} -- bees propose, "
                                 "only the three birds select")
            if finding.bee_id in voters:
                raise ValueError("a proposer cannot vote on its own "
                                 "finding: no self-selection through "
                                 "the choke")
            for parent in finding.parents:
                if parent not in self.nursery.observations:
                    raise ValueError(
                        f"parent {parent!r} not admitted yet: derived "
                        "findings wait for their lineage to enter")
            assoc = self.nursery.associations.get(finding.claim_key)
            if assoc is not None and assoc.status == "superseded":
                raise ValueError(
                    f"{finding.claim_key!r} superseded by "
                    f"{assoc.superseded_by!r}: select the canonical head")
            plan.append((finding, sorted(voters)))
        rows = []
        for finding, voters in plan:
            if len(voters) < self.quorum:
                rows.append({"finding_id": finding.finding_id,
                             "admitted": False,
                             "reason": f"quorum {len(voters)} < "
                                       f"{self.quorum}"})
                continue
            rows.append(self._admit(finding, voters, now=now))
        receipt = {"batch_id": batch_id, "rows": rows}
        receipt["receipt_hash"] = hashlib.sha256(json.dumps(
            receipt, sort_keys=True).encode()).hexdigest()
        self._batches[batch_id] = receipt["receipt_hash"]
        return receipt

    def _admit(self, finding, voters, *, now):
        support, guard_kind = support_assessment(finding.claim_text,
                                                 finding.quote)
        corroborates = (guard_kind in CORROBORATING and support > 0
                        and finding.relation == "supports")
        # Per-root cap: one lineage cannot flood the choke. Roots are
        # declared source ids (parents inherit, resolved by Nursery);
        # the cap key is the declared source for rootless findings.
        roots = set()
        for parent in finding.parents:
            roots |= self.nursery.observations[parent].roots
        if not finding.parents:
            roots = {finding.source_id}
        capped = [r for r in sorted(roots)
                  if self._root_counts.get(r, 0) >= self.per_root_cap]
        if capped:
            return {"finding_id": finding.finding_id, "admitted": False,
                    "reason": f"per-root cap {self.per_root_cap} reached "
                              f"for {capped[0]!r}"}
        # Nursery first: born quarantined, always. A superseded claim
        # refuses here and nothing reaches the ledger.
        self.nursery.observe(
            finding.finding_id, finding.claim_key, finding.quote,
            finding.source_id, parents=finding.parents,
            observed_at=finding.observed_at, vector=finding.vector,
            cues=finding.cues)
        if finding.relation == "contradicts":
            self.nursery.contradict(
                finding.claim_key, f"contra-{finding.finding_id}",
                f"bee {finding.bee_id} via {finding.source_uri}")
        verdict = finding.verdict
        if not corroborates and verdict in ("proven",
                                            "working-but-certified"):
            verdict = "disputed"  # guard-gated: investigation, not proof
        entry = self._writer.append(
            self._token, ts=f"t{now}", claim_id=finding.claim_key,
            claim_text=finding.claim_text, source_uri=finding.source_uri,
            source_hash=finding.source_hash,
            evidence_family=finding.evidence_family,
            grader=",".join(voters), rubric="dot-choke-v1",
            verdict=verdict, quote=finding.quote,
            relation=finding.relation)
        for root in roots:
            self._root_counts[root] = self._root_counts.get(root, 0) + 1
        del self._pending[finding.finding_id]
        row = {"finding_id": finding.finding_id, "admitted": True,
               "claim_key": finding.claim_key, "voters": voters,
               "support": entry["support"],
               "guard_kind": entry["guard_kind"],
               "verdict": entry["verdict"],
               "corroborates": corroborates,
               "nursery_status": self.nursery.status(finding.claim_key),
               "roots": sorted(self.nursery.roots_for(finding.claim_key)),
               "corroboration": self._writer.corroboration(
                   finding.claim_key)}
        self._admitted[finding.finding_id] = row
        return row

    def promote(self, claim_key):
        """Nursery provenance gate alone. Ranking never calls this."""
        return self.nursery.promote(claim_key)

    # -- Dot ranking: read-only salience, decomposition visible ----------
    def rank(self, cue_elements=(), *, now=0.0, seed_claims=(), limit=None):
        """Rank admitted claims for inspection. Mutates nothing.

        Score = corroboration families + lineage roots + ACT-R/diffusion
        salience, each term shown. Disputed claims keep a floor slot:
        if any disputed claim exists it appears in the returned list
        even past the limit, because dissent buried by heat is the
        funnel this joint refuses.
        """
        if limit is not None and (int(limit) != limit or limit < 1):
            raise ValueError("limit must be a positive int")
        nursery_rows = {r["claim_key"]: r for r in self.nursery.rank(
            cue_elements, now=now, seed_claims=seed_claims)} \
            if self.nursery.associations else {}
        rows = []
        for key, nrow in nursery_rows.items():
            families = self._writer.corroboration(key)
            roots = len(self.nursery.roots_for(key))
            salience = nrow["score"]
            rows.append({
                "claim_key": key, "status": nrow["status"],
                "corroboration_families": families, "roots": roots,
                "actr": nrow["actr"], "diffusion": nrow["diffusion"],
                "score": families + roots + salience,
                "truth": "refused: ranking is salience, not truth",
            })
        rows.sort(key=lambda r: (-r["score"], r["claim_key"]))
        if limit is None or len(rows) <= limit:
            return rows
        head, tail = rows[:limit], rows[limit:]
        if not any(r["status"] == "disputed" for r in head):
            dissent = next((r for r in tail if r["status"] == "disputed"),
                           None)
            if dissent is not None:
                head = head + [dissent]  # dissent floor slot
        return head

    def verify(self):
        return {"chain": self._writer.verify_chain(),
                "batches": dict(self._batches),
                "admitted": len(self._admitted),
                "pending": len(self._pending)}


def _finding(fid, bee, claim="sky", text="The sky is blue",
             quote="The sky is blue on clear days", family="weather",
             source="plant-a", parents=(), relation="supports",
             verdict="working-but-certified", vector=(1.0, 0.0),
             cues=("sky",), at=1.0):
    return Finding(fid, bee, claim, text, quote, f"plant://{fid}",
                   f"hash-{fid}", family, source, parents=parents,
                   relation=relation, verdict=verdict, observed_at=at,
                   vector=vector, cues=cues)


def self_test():
    with tempfile.TemporaryDirectory() as td:
        dot = DotRanker(str(Path(td) / "g.db"))
        dot.propose(_finding("f1", "bee-1"))
        # bee cannot select; quorum of birds required
        for i, bad in enumerate(({"f1": ["bee-1", "gather"]},
                                 {"f1": ["gather", "gather"]})):
            try:
                dot.select(f"bad{i}", bad); assert False, bad
            except ValueError:
                pass
        short = dot.select("short", {"f1": ["gather"]})
        assert short["rows"][0]["admitted"] is False  # quorum not met
        receipt = dot.select("b1", {"f1": ["gather", "sift"]})
        row = receipt["rows"][0]
        assert row["admitted"] and row["corroborates"]
        assert row["nursery_status"] == "quarantine"  # born quarantined
        try:
            dot.select("b1", {"f1": ["gather", "sift"]}); assert False
        except ValueError:
            pass  # replay refused
        print("choke quorum/quarantine/replay PASS")
        # echo collapse + hot ranking promotes nothing
        echo = _finding("f2", "bee-2")
        echo.source_hash = "hash-f1"  # same claim+hash+family: one witness
        try:
            dot.propose(echo); assert False
        except ValueError:
            pass
        rows = dot.rank(("sky",), now=2.0)
        assert rows and rows[0]["status"] == "quarantine"
        assert dot.nursery.status("sky") == "quarantine"
        print("echo collapse, ranking promotes nothing PASS")
    print("dot_ranking self-test ALL PASS")


if __name__ == "__main__":
    self_test()
