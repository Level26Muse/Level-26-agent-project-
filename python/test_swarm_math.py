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
