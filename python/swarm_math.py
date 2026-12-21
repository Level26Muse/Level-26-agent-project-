#!/usr/bin/env python3
"""Bee/bird math as live Castle joints (Dec 21, 2026).

From Bee Math / Bird Math Spaces (proposal, not ruling; toy models on
cited findings). Three joints, each falsifiable:

- Quorum sensing + stop signals (bees): commitment needs a threshold
  of distinct supporters; stop signals inhibit recruitment. A stop
  signal is dissent with teeth: it holds commitment, it is never
  deleted, and supporters must outnumber it -- not outshout it.
- Many-wrongs (birds): independent estimates weighted by demonstrated
  route fidelity, not plain vote/average. Correlated copies are the
  caller's separation problem: this module counts only the estimates
  it is handed, so Dot hands it disjoint-root witnesses only.
- Informed minority + ballast (birds): a scout may steer, but no
  single estimate may hold majority weight when others exist, and
  uninformed ballast is counted and reported, never silently dropped.

Boundaries: fidelity is declared/caller-measured, not proven here;
aggregation is salience/heading, refused as truth; sigma/sqrt(N)
cancellation assumes scattered independent errors -- shared-source
error fakes it, which is why echo/root separation runs first.
Withdrawal: stop signal ignored, one estimate holding >50% weight
among many, plain-average beating fidelity weighting on the stated
case, or ballast vanishing from the report withdraws this joint.
"""
from __future__ import annotations
import math

def _count(v, name):
    if type(v) is not int or v < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return v

def quorum_sensing(supporters, stop_signals=0, *, threshold=2):
    """Bee quorum: commit iff distinct supporters reach threshold AND
    strictly outnumber stop signals. Returns state, never deletes
    dissent: 'committed' / 'held-by-stop' / 'gathering'."""
    supporters = _count(supporters, "supporters")
    stop_signals = _count(stop_signals, "stop_signals")
    if type(threshold) is not int or threshold < 2:
        raise ValueError("threshold must be an int >= 2: one bee is not a quorum")
    if supporters >= threshold and supporters > stop_signals:
        state = "committed"
    elif stop_signals and supporters <= stop_signals:
        state = "held-by-stop"
    else:
        state = "gathering"
    return {"state": state, "supporters": supporters,
            "stop_signals": stop_signals, "threshold": threshold,
            "dissent_preserved": stop_signals > 0}

def many_wrongs(estimates, *, ballast=0):
    """Fidelity-weighted aggregation. estimates: iterable of
    (value, fidelity) with fidelity in (0,1]. Weight is fidelity,
    capped so no single estimate exceeds half the total weight when
    others exist (informed minority steers, never owns). Ballast =
    uninformed members present; reported, adds no heading."""
    ballast = _count(ballast, "ballast")
    rows = []
    for item in estimates:
        try:
            value, fidelity = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity) pairs")
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or not math.isfinite(float(value)):
            raise ValueError("estimate value must be finite")
        if isinstance(fidelity, bool) or not isinstance(fidelity, (int, float)) \
                or not 0 < float(fidelity) <= 1:
            raise ValueError("fidelity must be in (0, 1]")
        rows.append([float(value), float(fidelity)])
    if not rows:
        return {"estimate": None, "n": 0, "ballast": ballast,
                "effective_n": 0.0, "dispersion": None, "weights": [],
                "truth": "refused: aggregation is heading, not truth"}
    weights = [f for _, f in rows]
    if len(rows) > 1:
        # cap max share at 50%: scale the largest down to sum of rest
        total = sum(weights); i = weights.index(max(weights))
        rest = total - weights[i]
        if weights[i] > rest:
            weights[i] = rest
    total = sum(weights)
    mean = sum(v * w for (v, _), w in zip(rows, weights)) / total
    var = sum(w * (v - mean) ** 2 for (v, _), w in zip(rows, weights)) / total
    eff = total * total / sum(w * w for w in weights)
    return {"estimate": mean, "n": len(rows), "ballast": ballast,
            "effective_n": eff, "dispersion": math.sqrt(var),
            "weights": [w / total for w in weights],
            "plain_average": sum(v for v, _ in rows) / len(rows),
            "truth": "refused: aggregation is heading, not truth"}

def self_test():
    assert quorum_sensing(1)["state"] == "gathering"
    assert quorum_sensing(2)["state"] == "committed"
    assert quorum_sensing(2, 2)["state"] == "held-by-stop"
    assert quorum_sensing(3, 2)["state"] == "committed"
    r = many_wrongs([(10.0, 1.0), (0.0, 0.1), (0.0, 0.1)], ballast=5)
    assert r["estimate"] > r["plain_average"]  # fidelity pulls
    assert max(r["weights"]) <= 0.5 + 1e-9     # minority capped
    assert r["ballast"] == 5 and r["n"] == 3
    print("swarm_math self-test ALL PASS")

if __name__ == "__main__":
    self_test()
