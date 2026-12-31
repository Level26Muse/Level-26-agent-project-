#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-21
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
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

Boundaries: fidelity may be declared, but measured_fidelity derives it
from estimate/outcome history with shrinkage; history itself is still
caller-supplied custody, not proven here;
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
        # cap max share at 50%: scale the largest down to sum of rest.
        # The rest is summed directly, never as total - max: at extreme
        # fidelity ratios (1.0 beside 1e-16) the subtraction loses the
        # small weights to float rounding, rest computes as 0.0, and
        # the cap zeroes the honest route instead. Claude's catch,
        # Dec 31 2026; fixed at Patrick's word the same day.
        i = weights.index(max(weights))
        rest = sum(w for j, w in enumerate(weights) if j != i)
        if weights[i] > rest:
            weights[i] = rest
    total = sum(weights)
    # Normalised weights and scaled deviations: mean, effective_n and
    # dispersion are scale-invariant, and computing them in normalised
    # units keeps tiny fidelities (1e-200) from underflowing
    # sum(w * w) to 0.0 (ZeroDivisionError) and huge values (1e200)
    # from overflowing (v - mean) ** 2 (OverflowError).
    # Break 10 fix (Grok break-check, Dec 31 2026; RESULT-V2.md in
    # the castle-swarm folder, SWARM-RESULT-V2.md in repo python/):
    # written in the swarm copy, decided by the Castle the same day
    # and deposited to the repo (commit 9f22cbbe). One file, two homes.
    wmax = max(weights)
    nw = [w / wmax for w in weights]
    ntotal = sum(nw)
    # The mean is computed in vmax-scaled units and scaled back:
    # summing near-max same-sign values at full size overflows
    # (1.7e308 + 1.7e308 = inf) although the mean itself is in
    # range. Grok's re-grade catch, Dec 31 2026 — a regression the
    # Break 10 rewrite introduced; the opposite-sign pin missed it.
    vmax = max(abs(v) for v, _ in rows)
    if vmax > 0:
        mean = vmax * (sum((v / vmax) * w for (v, _), w in zip(rows, nw))
                       / ntotal)
    else:
        mean = 0.0
    devs = [v - mean for v, _ in rows]
    dmax = max((abs(d) for d in devs), default=0.0)
    if dmax > 0:
        var_scaled = sum(w * (d / dmax) ** 2
                         for d, w in zip(devs, nw)) / ntotal
        dispersion = dmax * math.sqrt(var_scaled)
    else:
        dispersion = 0.0
    eff = ntotal * ntotal / sum(w * w for w in nw)
    return {"estimate": mean, "n": len(rows), "ballast": ballast,
            "effective_n": eff, "dispersion": dispersion,
            "weights": [w / total for w in weights],
            "plain_average": (vmax * (sum(v / vmax for v, _ in rows)
                                      / len(rows))) if vmax > 0 else 0.0,
            "bound": bound, "truth": "refused: aggregation is heading, not truth"}

def _history_rows(history):
    if isinstance(history, (str, bytes, dict)) or history is None:
        raise ValueError("fidelity history must be estimate/outcome pairs")
    rows=[]
    try: items=list(history)
    except TypeError: raise ValueError("fidelity history must be estimate/outcome pairs") from None
    if len(items)>10000: raise ValueError("fidelity history <= 10000 records")
    for item in items:
        if isinstance(item, dict):
            if set(item) not in ({"estimate","observed"},{"estimate","outcome"}):
                raise ValueError("history dict needs estimate + observed/outcome")
            est=item["estimate"]; obs=item.get("observed",item.get("outcome"))
        else:
            try: est,obs=item
            except Exception: raise ValueError("history records must be (estimate, observed) pairs") from None
        for v in (est,obs):
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(float(v)):
                raise ValueError("history estimate/observed must be finite numbers")
        rows.append((float(est),float(obs)))
    return rows

def measured_fidelity(history, *, scale=1.0, prior_strength=2.0, prior_fidelity=0.5):
    """Measure route fidelity from past estimate/outcome pairs.

    Error is capped at scale (one catastrophe cannot make fidelity
    negative or dominate forever), score is 1-mean(capped error/scale),
    then shrunk toward a prior by sample count: one lucky hit is not
    a proven route. Empty history is prior-only and says so; it is
    never dressed as measured. History provenance remains declared.
    """
    if isinstance(scale,bool) or not isinstance(scale,(int,float)) or not math.isfinite(float(scale)) or float(scale)<=0:
        raise ValueError("scale must be a positive finite number")
    if isinstance(prior_strength,bool) or not isinstance(prior_strength,(int,float)) or not math.isfinite(float(prior_strength)) or float(prior_strength)<0:
        raise ValueError("prior_strength must be finite and >= 0")
    if isinstance(prior_fidelity,bool) or not isinstance(prior_fidelity,(int,float)) or not 0<float(prior_fidelity)<=1:
        raise ValueError("prior_fidelity must be in (0, 1]")
    rows=_history_rows(history); scale=float(scale)
    if not rows:
        return {"fidelity":float(prior_fidelity),"basis":"prior-only","n":0,
                "mae":None,"score":None,"scale":scale,
                "truth":"refused: no history, no measured fidelity"}
    errors=[abs(e-o) for e,o in rows]
    score=1.0-sum(min(err,scale) for err in errors)/(len(rows)*scale)
    fidelity=(len(rows)*score+float(prior_strength)*float(prior_fidelity))/(len(rows)+float(prior_strength))
    fidelity=min(1.0,max(0.01,fidelity))
    return {"fidelity":fidelity,"basis":"measured-history","n":len(rows),
            "mae":sum(errors)/len(errors),"score":score,"scale":scale,
            "truth":"refused: measured route record, not truth"}

def many_wrongs_measured(rows, *, ballast=0, bound=MAX_ESTIMATE, scale=1.0):
    """many_wrongs where each row is (value, history, root): fidelity
    is measured from history, never taken from a declared number.
    Same-root copies collapse first, as many_wrongs_rooted."""
    prepared=[]; detail={}
    staged=[]
    for item in rows:
        try: value,history,root=item
        except Exception: raise ValueError("measured rows must be (value, history, root) triples") from None
        m=measured_fidelity(history,scale=scale)
        _root_keys(root)  # validate before grouping (ValueError shape)
        staged.append((value,m,root))
        prepared.append((value,m["fidelity"],root))
    names=_root_groups([root for _v,_m,root in staged])
    for _value,m,root in staged:
        detail.setdefault(names[root],[]).append(m)
    out=many_wrongs_rooted(prepared,ballast=ballast,bound=bound)
    bases=sorted({m["basis"] for rows_ in detail.values() for m in rows_})
    # A blend is labelled a blend: one empty history among measured
    # routes makes the aggregate mixed, never plain measured.
    # Break 10 fix (as above): no rows at all is basis "none", not
    # the empty blend "mixed:".
    out["fidelity_basis"]=bases[0] if len(bases)==1 else ("mixed:"+"+".join(bases) if bases else "none")
    out["fidelity_basis_detail"]=bases
    out["fidelity_n"]=sum(m["n"] for rows_ in detail.values() for m in rows_)
    out["fidelity_detail"]={r:detail[r] for r in sorted(detail)}
    return out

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

def _root_keys(root):
    """The two canonical keys of a root, (bare, full), as in
    NoHardDrive._identity_keys: the house fold (NFKD, Cf/Mn removed,
    fold letters mapped, casefolded, whitespace collapsed) -- bare
    drops the Greek iota subscript (U+0345), full rewrites it to a
    whole iota. "ᾳ" is (α, αι): it shares its bare key with "α" and
    its full key with "ΑΙ", which share neither with each other."""
    if not isinstance(root, str) or not root.strip():
        raise ValueError("root must be non-empty text")
    import unicodedata
    decomposed = unicodedata.normalize("NFKD", root)
    def clean(text):
        return "".join(ch for ch in text
                       if unicodedata.category(ch) not in ("Cf", "Mn"))
    # Only marks or format characters: no root, never a supporter.
    if not clean(decomposed).strip():
        raise ValueError("root must be non-empty text")
    fold = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
            "ł": "l", "þ": "th", "ð": "d", "ı": "i",
            "ħ": "h", "ŧ": "t"}
    def folded(text):
        return " ".join("".join(fold.get(ch, ch)
                                for ch in clean(text).casefold()).split())
    return folded(decomposed), folded(decomposed.replace("\u0345", "\u03b9"))

def _root_id(root):
    """The full key: the one spelling used to name a root alone."""
    return _root_keys(root)[1]

def _root_groups(roots):
    """Group raw roots by EITHER key, transitively closed (dual-key
    counting, v7 joint): two spellings are one root iff they share
    the bare key or the full key, and a spelling that shares one key
    with each of two others bridges all three into one root. The
    group name is the max full key in the group, as NoHardDrive
    names its witness groups. Returns {raw root: group name}."""
    pairs = {}
    for root in roots:
        pairs.setdefault(root, _root_keys(root))
    parent = {r: r for r in pairs}
    def find(r):
        while parent[r] != r:
            parent[r] = parent[parent[r]]
            r = parent[r]
        return r
    by_key = {}
    for root, keys in pairs.items():
        for key in keys:
            if key in by_key:
                a, b = find(root), find(by_key[key])
                if a != b:
                    parent[a] = b
            else:
                by_key[key] = root
    groups = {}
    for root in pairs:
        groups.setdefault(find(root), []).append(root)
    names = {}
    for members in groups.values():
        name = max(pairs[m][1] for m in members)
        for m in members:
            names[m] = name
    return names

def quorum_by_root(supporter_roots, stop_roots=(), *, threshold=2):
    """Quorum over distinct roots: copies under one root are one bee.
    A root on both sides is dissent, never support. Roots are
    counted by dual-key group (v7 joint): "ᾳ" and "α" are one
    supporter, and a bridging spelling merges groups."""
    supporter_roots = list(supporter_roots); stop_roots = list(stop_roots)
    names = _root_groups(supporter_roots + stop_roots)
    sup = {names[r] for r in supporter_roots}
    stop = {names[r] for r in stop_roots}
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
    staged = []
    for item in estimates:
        try:
            value, fidelity, root = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity, root) triples")
        # validate via many_wrongs rules
        many_wrongs([(value, fidelity)], bound=bound)
        _root_keys(root)  # validate before grouping (ValueError shape)
        staged.append((value, fidelity, root))
    names = _root_groups([root for _v, _f, root in staged])
    by_root = {}
    n_in = 0
    for value, fidelity, root in staged:
        rid = names[root]; n_in += 1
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
