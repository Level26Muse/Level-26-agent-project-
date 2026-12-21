#!/usr/bin/env python3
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
