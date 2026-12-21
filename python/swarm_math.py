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

MAX_ESTIMATE = 1_000_000.0  # extreme bound: refuse, never clip silently

def many_wrongs(estimates, *, ballast=0, bound=MAX_ESTIMATE):
    """Fidelity-weighted aggregation. estimates: iterable of
    (value, fidelity) with fidelity in (0,1]. Weight is fidelity,
    capped so no single estimate exceeds half the total weight when
    others exist (informed minority steers, never owns). Ballast =
    uninformed members present; reported, adds no heading."""
    ballast = _count(ballast, "ballast")
    if isinstance(bound, bool) or not isinstance(bound, (int, float)) or not math.isfinite(float(bound)) or float(bound) <= 0:
        raise ValueError("bound must be a positive finite number")
    bound = float(bound)
    rows = []
    for item in estimates:
        try:
            value, fidelity = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity) pairs")
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or not math.isfinite(float(value)):
            raise ValueError("estimate value must be finite")
        if abs(float(value)) > bound:
            raise ValueError(f"estimate {value} exceeds extreme bound {bound}: declare a larger bound explicitly, no silent clipping")
        if isinstance(fidelity, bool) or not isinstance(fidelity, (int, float)) \
                or not 0 < float(fidelity) <= 1:
            raise ValueError("fidelity must be in (0, 1]")
        rows.append([float(value), float(fidelity)])
    if not rows:
        return {"estimate": None, "n": 0, "ballast": ballast,
                "effective_n": 0.0, "dispersion": None, "weights": [],
                "bound": bound, "truth": "refused: aggregation is heading, not truth"}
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
            "bound": bound, "truth": "refused: aggregation is heading, not truth"}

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

def _root_id(root):
    if not isinstance(root, str) or not root.strip():
        raise ValueError("root must be non-empty text")
    import unicodedata
    cleaned = "".join(ch for ch in unicodedata.normalize("NFKD", root)
                      if unicodedata.category(ch) not in ("Cf", "Mn"))
    fold = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
            "ł": "l", "þ": "th", "ð": "d", "ı": "i"}
    return " ".join("".join(fold.get(ch, ch) for ch in cleaned.casefold()).split())

def quorum_by_root(supporter_roots, stop_roots=(), *, threshold=2):
    """Quorum over distinct roots: copies under one root are one bee.
    A root on both sides is dissent, never support."""
    supporter_roots = list(supporter_roots); stop_roots = list(stop_roots)
    sup = {_root_id(r) for r in supporter_roots}
    stop = {_root_id(r) for r in stop_roots}
    both = sup & stop
    sup -= both
    out = quorum_sensing(len(sup), len(stop), threshold=threshold)
    out.update({"supporter_roots": sorted(sup), "stop_roots": sorted(stop),
                "conflicted_roots": sorted(both),
                "copies_collapsed": len(supporter_roots) - len(sup) - len(both)})
    return out

def many_wrongs_rooted(estimates, *, ballast=0, bound=MAX_ESTIMATE):
    """many_wrongs over (value, fidelity, root): same-root copies
    collapse to one witness (fidelity-weighted value, max fidelity)
    before aggregation, so correlated copies cannot outvote roots.
    Roots are declared, not proven: invented roots still game it,
    which is why provenance anchoring sits upstream."""
    by_root = {}
    n_in = 0
    for item in estimates:
        try:
            value, fidelity, root = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity, root) triples")
        # validate via many_wrongs rules
        many_wrongs([(value, fidelity)], bound=bound)
        rid = _root_id(root); n_in += 1
        by_root.setdefault(rid, []).append((float(value), float(fidelity)))
    collapsed = []
    for rid in sorted(by_root):
        rows = by_root[rid]
        w = sum(f for _, f in rows)
        collapsed.append((sum(v*f for v, f in rows)/w, max(f for _, f in rows)))
    out = many_wrongs(collapsed, ballast=ballast, bound=bound)
    out.update({"roots": sorted(by_root), "root_count": len(by_root),
                "copies_collapsed": n_in - len(by_root)})
    return out
