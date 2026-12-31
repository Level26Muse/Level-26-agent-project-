#!/usr/bin/env python3
"""Tiny bird: a sorter/aggregator cell.

One job: take a batch of bee findings on ONE question, apply the
bee/bird math (swarm_math), and file the aggregated result as ONE
candidate claim naming its inputs.

- Commitment: quorum_by_root over supporter roots vs stop roots —
  copies under one root count as one bee; a stop signal that is not
  outnumbered holds the batch ('held-by-stop'). Held is a state, not
  a deletion: the held batch is still filed, with its inputs named,
  so the dissent stays on the record. A held batch is released when
  a later batch on the same question commits; the committing claim
  names the held batches it releases (releases_held).
- Estimates: many_wrongs_measured — fidelity is MEASURED from each
  bee's estimate/outcome history, never declared; same-root copies
  collapse before weighting; no single root may hold majority weight.
- Dissent in both halves: a root on both sides (supporter and stop)
  is dissent — it is removed from support by quorum_by_root AND its
  numbers are excluded from the estimate, with the exclusion named
  in the claim. The same holds for stop roots generally.
- Identity: one bee id under two root groups in one batch is an
  identity conflict. That bee's findings count neither as support
  nor in the estimate; its roots join the stop set and the conflict
  is named in the claim.
- Ballast: members present with no estimate are counted and named
  (ballast / ballast_inputs) and passed to the estimate — counted
  and reported, never silently dropped.
- No lost batches: a batch that cannot aggregate is filed anyway,
  state 'failed' (or with estimate_error set when only the estimate
  failed), with every input named. aggregate() raises only if the
  sink itself refuses the record.

A bird judges aggregation, not truth: swarm_math itself refuses the
aggregate as truth, and the bird passes that refusal through.

v1 fix pass (2026-12-31, Grok break-check — see RESULT-V2.md):
Breaks 1 (adjacent identity hole), 2, 3, 4, 5, 6 and the
TaskCard.stop wiring land here and in bee.py.
"""
from __future__ import annotations

import hashlib
import json
import math

import swarm_math
from bee import validate_root


def _input_record(f):
    """A JSON-safe record of one input finding. Values that are not
    plain scalars are stringified so the record can always be filed:
    naming the inputs is the one thing that must never fail."""
    value = f.value
    if value is not None and not isinstance(value, (int, float, str, bool)):
        value = repr(value)
    return {"bee": f.bee, "root": f.root, "route": f.route,
            "text": f.text if isinstance(f.text, str) else repr(f.text),
            "value": value, "stop": bool(getattr(f, "stop", False))}


class TinyBird:
    def __init__(self, name, sink, *, threshold=2, fidelity_scale=1.0):
        if type(threshold) is not int or threshold < 2:
            raise ValueError("threshold must be an int >= 2: one bird is not a quorum either")
        if isinstance(fidelity_scale, bool) or not isinstance(fidelity_scale, (int, float)) \
                or not math.isfinite(float(fidelity_scale)) or float(fidelity_scale) <= 0:
            raise ValueError("fidelity_scale must be a positive finite number")
        self.name = name
        self._sink = sink
        self.threshold = threshold
        # Units matter: fidelity is measured against this error scale
        # (swarm_math's own default is 1.0). Callers with big-unit
        # estimates should pass the scale their histories live in.
        self.fidelity_scale = float(fidelity_scale)

    # -- public ----------------------------------------------------

    def aggregate(self, question, findings, stop_roots=()):
        """findings: list[bee.Finding] on `question`.
        stop_roots: roots that raised a stop signal on this batch
        (roots of findings gathered under a stop card are added).
        Files exactly one candidate claim and returns the record.
        A batch that cannot aggregate is filed as 'failed' with its
        inputs named — never dropped silently."""
        findings = list(findings)
        try:
            return self._aggregate(question, findings, list(stop_roots))
        except (ValueError, TypeError, ArithmeticError) as exc:
            claim = {
                "kind": "bird-aggregate",
                "question": question,
                "state": "failed",
                "error": f"{type(exc).__name__}: {exc}",
                "quorum": None,
                "estimate": None,
                "inputs": [_input_record(f) for f in findings],
                "stop_roots": [str(r) for r in stop_roots],
                "batch_id": self._batch_id(question, findings, list(stop_roots)),
                "aggregated_by": self.name,
                "truth": "refused: aggregation is heading, not truth",
            }
            return self._sink.file_candidate(claim)

    # -- internals -------------------------------------------------

    @staticmethod
    def _batch_id(question, findings, stop_roots):
        canon = {
            "question": question,
            "inputs": sorted(
                (str(f.bee), str(f.root), str(f.route), str(f.text),
                 repr(f.value), bool(getattr(f, "stop", False)))
                for f in findings),
            "stops": sorted(str(r) for r in stop_roots),
        }
        return hashlib.sha256(
            json.dumps(canon, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    def _aggregate(self, question, findings, stop_roots):
        for f in findings:
            validate_root(f.root)
        for r in stop_roots:
            validate_root(r)

        # Partition: question mismatches and identity-conflicted bees
        # are excluded from support and estimate, and named.
        excluded = []
        remaining = []
        for f in findings:
            if f.question != question:
                excluded.append({"bee": f.bee, "root": f.root,
                                 "reason": "question mismatch"})
            else:
                remaining.append(f)
        names = swarm_math._root_groups(
            [f.root for f in findings] + list(stop_roots))
        roots_by_bee = {}
        for f in remaining:
            roots_by_bee.setdefault(f.bee, set()).add(names[f.root])
        conflicted_bees = sorted(
            bee for bee, groups in roots_by_bee.items() if len(groups) > 1)
        if conflicted_bees:
            kept = []
            for f in remaining:
                if f.bee in conflicted_bees:
                    excluded.append({"bee": f.bee, "root": f.root,
                                     "reason": "identity conflict: one bee "
                                               "id under two root groups"})
                else:
                    kept.append(f)
            remaining = kept

        # Stop set: caller's roots + stop-card roots + conflicted
        # bees' roots (dissent with teeth, on the record).
        effective_stops = list(stop_roots)
        effective_stops += [f.root for f in findings
                            if getattr(f, "stop", False)]
        effective_stops += [f.root for f in findings
                            if f.bee in conflicted_bees]

        quorum = swarm_math.quorum_by_root(
            [f.root for f in remaining], effective_stops,
            threshold=self.threshold)
        stop_groups = set(quorum["stop_roots"]) | set(quorum["conflicted_roots"])

        # Estimate: dissent never steers the heading. Stop and
        # conflicted roots' numbers are excluded, and named.
        rows = []
        excluded_from_estimate = []
        ballast_inputs = []
        for f in remaining:
            group = names[f.root]
            if f.value is None:
                if group not in stop_groups:
                    ballast_inputs.append(
                        {"bee": f.bee, "root": f.root, "route": f.route})
                continue
            if group in stop_groups:
                excluded_from_estimate.append(
                    {"bee": f.bee, "root": f.root,
                     "reason": "root is dissent (stop or conflicted)"})
                continue
            rows.append((f.value, [list(p) for p in f.history], f.root))

        estimate = None
        estimate_error = None
        if rows:
            try:
                estimate = swarm_math.many_wrongs_measured(
                    rows, ballast=len(ballast_inputs),
                    scale=self.fidelity_scale)
            except (ValueError, TypeError, ArithmeticError) as exc:
                estimate_error = f"{type(exc).__name__}: {exc}"

        releases_held, warnings = self._history_notes(
            question, quorum["state"], findings)

        claim = {
            "kind": "bird-aggregate",
            "question": question,
            "state": quorum["state"],
            "quorum": quorum,
            "estimate": estimate,
            "estimate_error": estimate_error,
            "inputs": [_input_record(f) for f in findings],
            "stop_roots": effective_stops,
            "ballast": len(ballast_inputs),
            "ballast_inputs": ballast_inputs,
            "excluded_from_estimate": excluded_from_estimate,
            "excluded_findings": excluded,
            "identity_conflicted_bees": conflicted_bees,
            "batch_id": self._batch_id(question, findings, effective_stops),
            "releases_held": releases_held,
            "warnings": warnings,
            "aggregated_by": self.name,
            "truth": "refused: aggregation is heading, not truth",
        }
        if quorum["state"] == "held-by-stop":
            claim["release_condition"] = (
                "released when a later batch on this question commits; "
                "the committing claim names this batch in releases_held")
        return self._sink.file_candidate(claim)

    def _history_notes(self, question, state, findings):
        """Read the sink back: which held batches on this question a
        commit releases, and whether any bee in this batch has filed
        under a different root before (roots are declared, not
        proven — a change is flagged, never silently absorbed).
        History that cannot be read is noted, never fatal."""
        releases = []
        warnings = []
        try:
            prior = self._sink.read_all()
        except Exception as exc:  # unreadable history: say so, file anyway
            return releases, [f"sink history unreadable: {exc}"]
        if state == "committed":
            releases = [c["sink_seq"] for c in prior
                        if c.get("kind") == "bird-aggregate"
                        and c.get("question") == question
                        and c.get("state") == "held-by-stop"
                        and "sink_seq" in c]
        seen_roots = {}
        for c in prior:
            if c.get("kind") == "bee-finding":
                prov = c.get("provenance", {})
                if "bee" in prov and "root" in prov:
                    seen_roots.setdefault(prov["bee"], set()).add(prov["root"])
            elif c.get("kind") == "bird-aggregate":
                for inp in c.get("inputs", []):
                    if "bee" in inp and "root" in inp:
                        seen_roots.setdefault(inp["bee"], set()).add(inp["root"])
        batch_bees = {}
        for f in findings:
            batch_bees.setdefault(f.bee, set()).add(f.root)
        for bee, roots in sorted(batch_bees.items()):
            all_roots = roots | seen_roots.get(bee, set())
            if len(all_roots) > 1:
                try:
                    groups = swarm_math._root_groups(sorted(all_roots))
                except ValueError:
                    continue  # a forged root in old history: skip the flag
                if len(set(groups.values())) > 1:
                    warnings.append(
                        f"bee {bee} has filed under more than one root "
                        f"({sorted(all_roots)}): roots are declared, "
                        f"not proven")
        return releases, warnings
