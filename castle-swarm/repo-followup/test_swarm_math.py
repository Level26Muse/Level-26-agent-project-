#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-21
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Falsifiable checks: bee quorum/stop, bird many-wrongs/ballast."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from swarm_math import quorum_sensing, many_wrongs
C=0
def check(n,c):
    global C; C+=1; assert c, f"FAIL {n}"; print(f"  ok {n}")
def raises(f):
    try: f()
    except ValueError: return True
    return False
check("one bee no quorum", quorum_sensing(1)["state"]=="gathering")
check("threshold commits", quorum_sensing(2)["state"]=="committed")
check("stop holds at parity", quorum_sensing(2,2)["state"]=="held-by-stop")
check("stop outnumbered commits, dissent kept",
      quorum_sensing(3,2)["state"]=="committed" and quorum_sensing(3,2)["dissent_preserved"])
check("threshold 1 refused", raises(lambda: quorum_sensing(5,threshold=1)))
check("bool count refused", raises(lambda: quorum_sensing(True)))
r=many_wrongs([(10.0,1.0),(0.0,0.1),(0.0,0.1)],ballast=5)
check("fidelity beats plain average", r["estimate"]>r["plain_average"])
check("informed minority capped half", max(r["weights"])<=0.5+1e-9)
check("ballast reported", r["ballast"]==5)
check("empty abstains", many_wrongs([])["estimate"] is None)
check("bad fidelity refused", raises(lambda: many_wrongs([(1.0,0.0)])))
check("nan refused", raises(lambda: many_wrongs([(float('nan'),1.0)])))
# many wrongs cancel: scattered errors around 0, equal fidelity
r2=many_wrongs([(float(x),0.5) for x in (8,-6,4,-9,7,-3,5,-5)])
check("scattered errors cancel", abs(r2["estimate"])<1.0 and r2["dispersion"]>5)
print(f"test_swarm_math ALL PASS ({C} checks)")
from swarm_math import quorum_by_root, many_wrongs_rooted
check("copies one bee", quorum_by_root(["a","a","A "],["b"])["state"]=="held-by-stop")
check("conflicted root dissent", quorum_by_root(["a","b"],["b"])["supporters"]==1)
r3=many_wrongs_rooted([(100,.5,"copy")]*10+[(0,1,"x"),(0,1,"y")])
check("correlated copies collapse", r3["root_count"]==3 and r3["copies_collapsed"]==9 and r3["estimate"]==20.0)
check("extreme estimate refused", raises(lambda: many_wrongs([(1e9,1.0),(0,1.0)])))
check("declared bound allows extreme capped", many_wrongs([(1e9,1.0),(0,1.0)],bound=2e9)["estimate"]==5e8)
check("root fold copies one bee", quorum_by_root(["smør","smor"],["b"])["supporters"]==1)
check("root fold many-wrongs collapse", many_wrongs_rooted([(100,.5,"smør"),(100,.5,"smor"),(0,1,"x")])["root_count"]==2)
print(f"rooted swarm checks PASS ({C} total)")

from swarm_math import measured_fidelity, many_wrongs_measured
_good=[(10,10.1)]*20; _bad=[(10,20)]*20
check("measured fidelity good route high", measured_fidelity(_good)["fidelity"]>0.85)
check("measured fidelity bad route low", measured_fidelity(_bad)["fidelity"]<0.1)
check("one lucky hit shrunk", measured_fidelity([(1,1)])["fidelity"]<0.7)
check("empty history prior-only labelled", measured_fidelity([])["basis"]=="prior-only")
check("bad history refused", raises(lambda: measured_fidelity([(1,float('nan'))])))
_rm=many_wrongs_measured([(100,_bad,"copy"),(100,_bad,"copy"),(0,_good,"x"),(0,_good,"y")])
check("measured many-wrongs copies collapse", _rm["root_count"]==3 and _rm["estimate"]<5 and _rm["fidelity_basis"]=="measured-history")
_rx=many_wrongs_measured([(0,_good,"x"),(0,[],"y")])
check("mixed fidelity labelled mixed", _rx["fidelity_basis"]=="mixed:measured-history+prior-only" and _rx["fidelity_basis_detail"]==["measured-history","prior-only"] and _rx["fidelity_n"]==20)
_rp=many_wrongs_measured([(0,[],"x"),(1,[],"y")])
check("all empty history prior-only not measured", _rp["fidelity_basis"]=="prior-only" and _rp["fidelity_n"]==0)
# Fold unification (Dec 21, 2026): _root_id is the house fold --
# ħ/ŧ/iota spellings of one root are one root at quorum time.
from swarm_math import _root_id as _sroot
for _a,_b in [("Ħal","Hal"),("Ŧest","Test"),("ᾳ","ΑΙ"),("ῃ","ΗΙ"),("ῳ","ΩΙ"),("Søren","Soren")]:
    check(f"swarm root unified {_a!r}/{_b!r}", _sroot(_a)==_sroot(_b))
check("swarm root controls stay split", _sroot("Ħal")!=_sroot("Ŧest") and _sroot("ᾳ")!=_sroot("α"))
_qr=quorum_by_root(["Ħal","Hal"])
check("quorum counts ħ/h spellings as one root", _qr["supporter_roots"]==["hal"] and _qr["copies_collapsed"]==1 and _qr["state"]=="gathering")
_qr2=quorum_by_root(["Ħal","Ŧest"])
check("quorum still commits on two genuine roots", _qr2["state"]=="committed" and _qr2["supporters"]==2)
_rmr=many_wrongs_rooted([(10.0,1.0,"Ħal"),(0.0,1.0,"Hal"),(0.0,1.0,"Ŧest")])
check("rooted many-wrongs collapses ħ/h copies", _rmr["root_count"]==2 and _rmr["copies_collapsed"]==1)
# Claude grade of the fold head, break 3: a root that folds to nothing
# is refused. An iota mark counted as "ι", a zero-width space as "".
for _mark in ("\u0345","\u037a","\u200b"):
    check(f"swarm empty root refused {_mark!a}", raises(lambda: _sroot(_mark)) and raises(lambda: quorum_by_root([_mark,"a"])))
# Dual-key counting (v7 joint): two spellings are one root iff they
# share the bare key OR the full key, transitively closed. ᾳ=(α, αι)
# groups with α and with ΑΙ; α and ΑΙ alone share neither key.
check("dual-key ᾳ+α one supporter",
      quorum_by_root(["ᾳ", "α"])["supporters"] == 1
      and quorum_by_root(["ᾳ", "α"])["state"] == "gathering")
check("dual-key ᾳ+ΑΙ one supporter",
      quorum_by_root(["ᾳ", "ΑΙ"])["supporters"] == 1)
check("dual-key α+ΑΙ two supporters, commits",
      quorum_by_root(["α", "ΑΙ"])["supporters"] == 2
      and quorum_by_root(["α", "ΑΙ"])["state"] == "committed")
check("dual-key bridge merges all three, any order",
      all(quorum_by_root(list(order))["supporters"] == 1
          for order in (("α", "ΑΙ", "ᾳ"), ("ᾳ", "α", "ΑΙ"),
                        ("ΑΙ", "ᾳ", "α"))))
check("dual-key group name is max full key",
      quorum_by_root(["ᾳ", "α"])["supporter_roots"] == ["αι"])
check("dual-key stop on either spelling holds the group",
      quorum_by_root(["ᾳ", "β"], ["α"])["conflicted_roots"] == ["αι"]
      and quorum_by_root(["ᾳ", "β"], ["α"])["supporters"] == 1)
check("dual-key many-wrongs collapses ᾳ/α copies",
      many_wrongs_rooted([(100, .5, "ᾳ"), (100, .5, "α"),
                            (0, 1, "x")])["root_count"] == 2)
check("dual-key many-wrongs keeps α/ΑΙ apart",
      many_wrongs_rooted([(100, .5, "α"), (100, .5, "ΑΙ"),
                            (0, 1, "x")])["root_count"] == 3)
check("dual-key measured detail groups by merged root",
      set(many_wrongs_measured(
          [(1.0, [(1.0, 1.0)], "ᾳ"), (2.0, [(2.0, 2.0)], "α")]
          )["fidelity_detail"]) == {"αι"})
print(f"measured fidelity checks PASS ({C} total)")

# Break 10 pins (Grok break-check, Dec 31 2026; Castle deposit
# 9f22cbbe): extreme magnitudes must not crash the aggregation,
# and an empty measured basis is "none", not "mixed:".
check("break10 tiny fidelities no crash", many_wrongs([(1.0,1e-200),(2.0,1e-200)])["estimate"]==1.5)
check("break10 huge values declared bound no crash", many_wrongs([(1e200,1.0),(-1e200,1.0)],bound=1e201)["estimate"]==0.0)
check("break10 near-max pair dispersion finite", many_wrongs([(1.7e308,1.0),(-1.7e308,1.0)],bound=1.79e308)["dispersion"]==1.7e308)
check("break10 empty measured basis none", many_wrongs_measured([])["fidelity_basis"]=="none")
print(f"break-10 checks PASS ({C} total)")

# Weight-cap pins (Claude's catch, Dec 31 2026): the 50% cap must
# hold at extreme fidelity ratios, where total - max used to lose
# the small weights to float rounding and zero the honest route.
check("weightcap extreme ratio honest route keeps half", many_wrongs([(10.0,1.0),(20.0,1e-16)])["weights"]==[0.5,0.5])
check("weightcap extreme ratio estimate is midpoint", many_wrongs([(10.0,1.0),(20.0,1e-16)])["estimate"]==15.0)
check("weightcap sub-float ratio still capped", max(many_wrongs([(10.0,1.0),(20.0,1e-300)])["weights"])<=0.5+1e-9)
print(f"weight-cap checks PASS ({C} total)")

# Regression pins (Grok's re-grade, Dec 31 2026): the Break 10
# rewrite overflowed on near-max SAME-SIGN values, which the
# opposite-sign pin did not cover.
check("regression same-sign near-max finite", many_wrongs([(1.7e308,1.0),(1.7e308,0.5)],bound=1.79e308)["estimate"]==1.7e308)
check("regression same-sign near-max dispersion zero", many_wrongs([(1.7e308,1.0),(1.7e308,0.5)],bound=1.79e308)["dispersion"]==0.0)
check("regression negative same-sign near-max finite", many_wrongs([(-1.7e308,1.0),(-1.7e308,0.5)],bound=1.79e308)["estimate"]==-1.7e308)
print(f"regression checks PASS ({C} total)")

# Grok audit pins (Dec 31 2026): the straight input-shape defects
# N1, N5, N8a, N8b, N8d. Refusals in the module's own shape and
# honest counts; no design questions touched.
check("n1 bare string supporters refused", raises(lambda: quorum_by_root("north-path")))
check("n1 bare string stop roots refused", raises(lambda: quorum_by_root(["a","b"], "north-path")))
check("n1 dict roots refused", raises(lambda: quorum_by_root({"a":1,"b":2})))
def _refusal(f):
    try: f()
    except ValueError as e: return str(e)
    return ""
check("n1 bytes roots refused at the container", _refusal(lambda: quorum_by_root(b"ab"))=="supporter roots must be a list of root labels")
check("n5 huge int value refused as ValueError", raises(lambda: many_wrongs([(10**400,1.0)])))
check("n5 huge int fidelity refused as ValueError", raises(lambda: many_wrongs([(1.0,10**400)])))
check("n5 huge int bound refused as ValueError", raises(lambda: many_wrongs([(1.0,1.0)],bound=10**400)))
check("n5 huge int history refused as ValueError", raises(lambda: measured_fidelity([(10**400,1.0)])))
check("n5 huge int scale refused as ValueError", raises(lambda: measured_fidelity([],scale=10**400)))
check("n8a many_wrongs None refused", raises(lambda: many_wrongs(None)))
check("n8a quorum_by_root None refused", raises(lambda: quorum_by_root(None)))
check("n8a rooted None refused", raises(lambda: many_wrongs_rooted(None)))
check("n8a measured None refused", raises(lambda: many_wrongs_measured(None)))
_qb=quorum_by_root(["a","b"],["c","c"])
check("n8b duplicate stop copies counted collapsed", _qb["copies_collapsed"]==1 and _qb["stop_signals"]==1)
_drawn=[0]
def _hist20000():
    for _i in range(20000):
        _drawn[0]+=1; yield (1.0,1.0)
check("n8d history cap refuses", raises(lambda: measured_fidelity(_hist20000())))
check("n8d history cap enforced while iterating", _drawn[0]<=10001)
def _inf_pairs():
    while True: yield (1.0,1.0)
def _inf_roots():
    while True: yield "root"
def _inf_hist():
    while True: yield (1.0,1.0)
check("n8d infinite estimates refused in bounded time", raises(lambda: many_wrongs(_inf_pairs())))
check("n8d infinite roots refused in bounded time", raises(lambda: quorum_by_root(_inf_roots())))
check("n8d infinite history refused in bounded time", raises(lambda: measured_fidelity(_inf_hist())))
print(f"grok audit defect checks PASS ({C} total)")

# Design-pass pins (Patrick's rulings, Dec 31 2026, on Grok audit
# E4, E6, E5/N6): a root is priced by its worst copy; a fidelity
# class may not outvote the strongest route by headcount; the
# spellings of one root count once. E7 stands ruled
# closed-as-disclosed -- no pin, no change.
_e4good=[(10,10.1)]*20; _e4bad=[(10,20)]*20
_e4base=[(0,_e4good,"honest-a"),(0,_e4good,"honest-b"),(42,_e4bad,"liar")]
check("e4 unlaundered three-root estimate", abs(many_wrongs_measured(_e4base)["estimate"]-42/39)<1e-9)
check("e4 empty-history copy no longer launders", abs(many_wrongs_measured(_e4base+[(42,[],"liar")])["estimate"]-42/39)<1e-9)
check("e4 worst-copy pricing rooted", abs(many_wrongs_rooted([(42,1/22,"liar"),(42,0.5,"liar"),(0,19/22,"a"),(0,19/22,"b")])["estimate"]-42/39)<1e-9)
check("e4 honest single-copy root unchanged", many_wrongs_rooted([(10.0,0.3,"solo"),(0.0,1.0,"x")])["estimate"]==many_wrongs([(10.0,0.3),(0.0,1.0)])["estimate"])
check("e4 agreeing copies unchanged", many_wrongs_rooted([(30,.4,"r"),(10,.4,"r"),(0,1,"x")])["estimate"]==many_wrongs([(20,.4),(0,1)])["estimate"])
_e6=many_wrongs([(42.0,0.99)]+[(0.0,1/12)]*15)
check("e6 fifteen weak roots capped at the strong route", _e6["estimate"]==21.0 and _e6["weights"][0]==0.5)
check("e6 weak band capped in the mid case", many_wrongs([(10.0,0.5)]+[(0.0,0.24)]*10)["estimate"]==5.0)
check("e6 two strong roots split evenly", many_wrongs([(42.0,0.99),(0.0,0.99)])["estimate"]==21.0 and many_wrongs([(42.0,0.99),(0.0,0.99)])["weights"]==[0.5,0.5])
check("e6 single root untouched", many_wrongs([(42.0,0.99)])["estimate"]==42.0 and many_wrongs([(42.0,0.99)])["weights"]==[1.0])
_e5=["north-path","north_path","north path","north-path.","north-p\u0430th","north-path\u0000","north-path\u2800"]
_q5=quorum_by_root(_e5)
check("e5 six spellings one root, trailing dot is identity", _q5["supporters"]==2 and _q5["supporter_roots"]==["north-path","north-path."] and _q5["copies_collapsed"]==5)
check("e5 genuinely different roots stay split", quorum_by_root(_e5+["south-path"])["supporters"]==3 and quorum_by_root(_e5+["south-path"])["state"]=="committed")
check("fold rule: edge symbols are identity, c# is not c", quorum_by_root(["c#","c"], threshold=2)["supporters"]==2 and quorum_by_root(["c#","c"], threshold=2)["supporter_roots"]==["c","c#"])
check("fold rule: interior punctuation still joins", quorum_by_root(["north-path","north_path"], threshold=2)["supporters"]==1 and quorum_by_root(["north path","north-path"], threshold=2)["supporters"]==1)
check("e5 dash slash and middle-dot spellings fold", quorum_by_root(["north\u2013path","north/path","north\u00b7path"])["supporters"]==1)
check("e5 homoglyph copies collapse in rooted", many_wrongs_rooted([(100,.5,"north-path"),(100,.5,"north-p\u0430th"),(0,1,"x")])["root_count"]==2)
for _blank in ("\u3164","\u115f","\u2800","\x00","---","..."):
    check(f"e5 label folding to empty refused {_blank!a}", raises(lambda: quorum_by_root([_blank,"a"])))
print(f"design-pass checks PASS ({C} total)")
