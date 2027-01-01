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
caller-supplied custody, not proven here — self-reported history
custody ruled closed-as-disclosed by Patrick, Dec 31, 2026: the
maths prices the history it is handed; whose history may be handed
in is the caller's contract;
aggregation is salience/heading, refused as truth; sigma/sqrt(N)
cancellation assumes scattered independent errors -- shared-source
error fakes it, which is why echo/root separation runs first.
Withdrawal: stop signal ignored, one estimate holding >50% weight
among many, plain-average beating fidelity weighting on the stated
case, or ballast vanishing from the report withdraws this joint.
"""
from __future__ import annotations
import math
from itertools import islice

def _count(v, name):
    if type(v) is not int or v < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return v

def _float(v):
    """float() in the module's refusal shape: an int too large to
    convert (10**400) is refused with ValueError, never an
    OverflowError crash (Grok audit N5, Dec 31 2026)."""
    try:
        return float(v)
    except OverflowError:
        raise ValueError("number too large to represent as a float") from None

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
    if isinstance(bound, bool) or not isinstance(bound, (int, float)) or not math.isfinite(_float(bound)) or _float(bound) <= 0:
        raise ValueError("bound must be a positive finite number")
    bound = _float(bound)
    # None / text / mapping containers are refused in the module's
    # shape, not a TypeError from the loop (Grok audit N8a).
    if estimates is None or isinstance(estimates, (str, bytes, dict)):
        raise ValueError("estimates must be (value, fidelity) pairs")
    rows = []
    # The 10000-row cap is enforced while iterating: an unbounded
    # iterable is refused in bounded time, never read in full
    # (Grok audit N8d).
    for item in islice(estimates, 10001):
        try:
            value, fidelity = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity) pairs")
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or not math.isfinite(_float(value)):
            raise ValueError("estimate value must be finite")
        if abs(_float(value)) > bound:
            raise ValueError(f"estimate {value} exceeds extreme bound {bound}: declare a larger bound explicitly, no silent clipping")
        if isinstance(fidelity, bool) or not isinstance(fidelity, (int, float)) \
                or not 0 < _float(fidelity) <= 1:
            raise ValueError("fidelity must be in (0, 1]")
        rows.append([_float(value), _float(fidelity)])
    if len(rows) > 10000:
        raise ValueError("estimates <= 10000 rows")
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
    if len(rows) > 1:
        # Fidelity-class cap (Grok audit E6; Patrick's ruling,
        # Dec 31 2026): a crowd of weak routes must not outvote a
        # strong route by headcount alone. Fidelity classes are
        # halving bands -- (1/2, 1], (1/4, 1/2], (1/8, 1/4], ... --
        # each band half as trusted as the one above, the grain of
        # the 0.5 prior. No class below the strongest route's own
        # class may hold more total normalised weight than the
        # strongest route alone (at most 1/2, by the cap above);
        # the excess is scaled off the class and redistributed
        # nowhere -- the mean renormalises over what remains, as
        # with the per-route cap. The strongest route's own class
        # is not class-capped: capping it would hand its weight to
        # weaker classes, the opposite of the ruling.
        pre_total = sum(weights)
        shares = [w / pre_total for w in weights]
        s_star = max(shares)
        bands = [math.floor(-math.log2(f)) for _, f in rows]
        top_band = min(bands)
        by_band = {}
        for j, band in enumerate(bands):
            by_band.setdefault(band, []).append(j)
        for band, js in by_band.items():
            if band == top_band:
                continue
            agg = sum(shares[j] for j in js)
            if agg > s_star:
                cut = s_star / agg
                for j in js:
                    weights[j] *= cut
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
    # The cap is enforced while iterating: at most 10001 items are
    # ever drawn, so an unbounded history is refused in bounded
    # time instead of being read in full first (Grok audit N8d).
    try: items=list(islice(history,10001))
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
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(_float(v)):
                raise ValueError("history estimate/observed must be finite numbers")
        rows.append((_float(est),_float(obs)))
    return rows

def measured_fidelity(history, *, scale=1.0, prior_strength=2.0, prior_fidelity=0.5):
    """Measure route fidelity from past estimate/outcome pairs.

    Error is capped at scale (one catastrophe cannot make fidelity
    negative or dominate forever), score is 1-mean(capped error/scale),
    then shrunk toward a prior by sample count: one lucky hit is not
    a proven route. Empty history is prior-only and says so; it is
    never dressed as measured. History provenance remains declared.
    """
    if isinstance(scale,bool) or not isinstance(scale,(int,float)) or not math.isfinite(_float(scale)) or _float(scale)<=0:
        raise ValueError("scale must be a positive finite number")
    if isinstance(prior_strength,bool) or not isinstance(prior_strength,(int,float)) or not math.isfinite(_float(prior_strength)) or _float(prior_strength)<0:
        raise ValueError("prior_strength must be finite and >= 0")
    if isinstance(prior_fidelity,bool) or not isinstance(prior_fidelity,(int,float)) or not 0<_float(prior_fidelity)<=1:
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
    if rows is None or isinstance(rows, (str, bytes, dict)):
        raise ValueError("measured rows must be (value, history, root) triples")
    prepared=[]; detail={}
    staged=[]
    for item in islice(rows, 10001):
        try: value,history,root=item
        except Exception: raise ValueError("measured rows must be (value, history, root) triples") from None
        m=measured_fidelity(history,scale=scale)
        _root_keys(root)  # validate before grouping (ValueError shape)
        staged.append((value,m,root))
        prepared.append((value,m["fidelity"],root))
    if len(staged) > 10000:
        raise ValueError("measured rows <= 10000 rows")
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
    its full key with "ΑΙ", which share neither with each other.
    Extended by Patrick's ruling (Dec 31 2026, Grok audit E5/N6):
    blank fillers and control characters are stripped, look-alike
    letters fold to the letters they impersonate, and punctuation
    or space runs between two letters or digits fold to a single
    separator, so the spellings of one root count once. Edge
    symbols are identity, never decoration (Patrick's fold rule,
    Dec 31 2026, "Groks rule"): "c#" and "c" are two roots."""
    if not isinstance(root, str) or not root.strip():
        raise ValueError("root must be non-empty text")
    import unicodedata
    decomposed = unicodedata.normalize("NFKD", root)
    # Blank fillers render as nothing but are letters/symbols, not
    # format characters: the braille blank and the Hangul fillers.
    # Control characters (NUL and kin) are stripped too, except
    # whitespace controls, which fold as separators below. A label
    # of only blanks, marks and controls is no root at all (Grok
    # audit E5/N6; Patrick's ruling, Dec 31 2026).
    fillers = {"\u2800", "\u3164", "\u115f", "\uffa0", "\u1160"}
    def clean(text):
        kept = []
        for ch in text:
            cat = unicodedata.category(ch)
            if cat in ("Cf", "Mn") or ch in fillers:
                continue
            if cat == "Cc" and not ch.isspace():
                continue
            kept.append(ch)
        return "".join(kept)
    # Only marks or format characters: no root, never a supporter.
    if not clean(decomposed).strip():
        raise ValueError("root must be non-empty text")
    fold = {"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "đ": "d",
            "ł": "l", "þ": "th", "ð": "d", "ı": "i",
            "ħ": "h", "ŧ": "t",
            # Look-alike letters fold to the letter they impersonate
            # (Cyrillic а е о р с х у і ј ѕ һ, Greek omicron): a
            # spelling in costume is the same root, never a second
            # supporter. Greek alpha is NOT folded -- it is a letter
            # of the dual-key machinery above, not a costume.
            "\u0430": "a", "\u0435": "e", "\u043e": "o",
            "\u0440": "p", "\u0441": "c", "\u0445": "x",
            "\u0443": "y", "\u0456": "i", "\u0458": "j",
            "\u0455": "s", "\u04bb": "h", "\u03bf": "o"}
    def folded(text):
        letters = "".join(fold.get(ch, ch)
                          for ch in clean(text).casefold())
        # Patrick's fold rule (Dec 31 2026, "Groks rule"): ONE rule
        # everywhere. A run of punctuation or space folds to the
        # single separator "-" only where it sits between two
        # letters or digits: "north-path", "north_path" and
        # "north path" are one root under its commonest spelling
        # (Grok audit E5). A symbol at the edge of a name is part
        # of the name's identity and is kept: "c#" is not "c", and
        # a trailing mark ("north-path.") names a different root
        # -- this amends the E5 edge behaviour, which stripped edge
        # marks as decoration. Whitespace at an edge is trimmed, as
        # before; a label with no letter or digit at all folds to
        # nothing and is refused by the caller, as before.
        out = []
        i, n = 0, len(letters)
        while i < n:
            if unicodedata.category(letters[i])[0] in ("P", "Z"):
                j = i
                while j < n and unicodedata.category(letters[j])[0] in ("P", "Z"):
                    j += 1
                before = letters[i - 1] if i > 0 else ""
                after = letters[j] if j < n else ""
                if before.isalnum() and after.isalnum():
                    out.append("-")
                else:
                    out.append("".join(
                        ch for ch in letters[i:j]
                        if unicodedata.category(ch)[0] == "P"))
                i = j
            else:
                out.append(letters[i])
                i += 1
        result = "".join(out)
        return result if any(ch.isalnum() for ch in result) else ""
    bare = folded(decomposed)
    full = folded(decomposed.replace("\u0345", "\u03b9"))
    # A label that folds to nothing (bare punctuation, blanks) is
    # refused, never counted as a supporter.
    if not bare and not full:
        raise ValueError("root must be non-empty text")
    return bare, full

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
    # The roots arguments are lists of labels, never bare text: a
    # string would otherwise be iterated character by character
    # and forge a quorum out of its own letters, and a dict would
    # be counted by its keys (Grok audit N1). None is refused in
    # the same shape (N8a). Other iterables are read under the
    # 10000-label cap, enforced while iterating (N8d).
    if supporter_roots is None or isinstance(supporter_roots, (str, bytes, dict)):
        raise ValueError("supporter roots must be a list of root labels")
    if stop_roots is None or isinstance(stop_roots, (str, bytes, dict)):
        raise ValueError("stop roots must be a list of root labels")
    supporter_roots = list(islice(supporter_roots, 10001))
    stop_roots = list(islice(stop_roots, 10001))
    if len(supporter_roots) > 10000 or len(stop_roots) > 10000:
        raise ValueError("roots <= 10000 labels per side")
    names = _root_groups(supporter_roots + stop_roots)
    sup = {names[r] for r in supporter_roots}
    stop = {names[r] for r in stop_roots}
    both = sup & stop
    sup -= both
    out = quorum_sensing(len(sup), len(stop), threshold=threshold)
    out.update({"supporter_roots": sorted(sup), "stop_roots": sorted(stop),
                "conflicted_roots": sorted(both),
                # Collapsed copies are counted on both sides:
                # duplicate stop copies collapse too, and the
                # collapse is reported, never silently absorbed
                # (Grok audit N8b).
                "copies_collapsed": (len(supporter_roots) - len(sup) - len(both))
                                    + (len(stop_roots) - len(stop))})
    return out

def many_wrongs_rooted(estimates, *, ballast=0, bound=MAX_ESTIMATE):
    """many_wrongs over (value, fidelity, root): same-root copies
    collapse to one witness (fidelity-weighted value, worst-copy
    fidelity) before aggregation, so correlated copies cannot
    outvote roots.
    Roots are declared, not proven: invented roots still game it,
    which is why provenance anchoring sits upstream."""
    if estimates is None or isinstance(estimates, (str, bytes, dict)):
        raise ValueError("estimates must be (value, fidelity, root) triples")
    staged = []
    for item in islice(estimates, 10001):
        try:
            value, fidelity, root = item
        except Exception:
            raise ValueError("estimates must be (value, fidelity, root) triples")
        # validate via many_wrongs rules
        many_wrongs([(value, fidelity)], bound=bound)
        _root_keys(root)  # validate before grouping (ValueError shape)
        staged.append((value, fidelity, root))
    if len(staged) > 10000:
        raise ValueError("estimates <= 10000 rows")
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
        # A root is priced by its WORST copy, never its best
        # (Grok audit E4; Patrick's ruling, Dec 31 2026): under
        # max, one empty-history copy (fidelity 0.5, the prior)
        # laundered a bad root -- the reproduction's three-root
        # redo moved the estimate 1.08 -> 9.43 on that copy alone.
        collapsed.append((sum(v*f for v, f in rows)/w, min(f for _, f in rows)))
    out = many_wrongs(collapsed, ballast=ballast, bound=bound)
    out.update({"roots": sorted(by_root), "root_count": len(by_root),
                "copies_collapsed": n_in - len(by_root)})
    return out
