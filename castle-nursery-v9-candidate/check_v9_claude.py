"""Three findings on castle-nursery-v9-candidate, by execution.
Usage: python3 check_v9.py REPO_FOLDER (branch house/work-products-2026-12-31)
Reads only. Add a second path to test another nursery.py as well."""
import copy, hashlib, importlib.util, json, sys
from pathlib import Path
R = Path(sys.argv[1])
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s)
    sys.modules[n] = m; s.loader.exec_module(m); return m
MS = {"sealed": load("sealed", R/"python/nursery.py"), "v8": load("v8", R/"castle-nursery-v8/nursery.py"),
      "v9": load("v9", R/"castle-nursery-v9-candidate/nursery.py")}
if len(sys.argv) > 2: MS["extra"] = load("extra", sys.argv[2])
V9 = MS["v9"]
def rehash(s):
    s["sha256"] = hashlib.sha256(json.dumps(s["state"], sort_keys=True, allow_nan=False).encode()).hexdigest(); return s
def show(title, s):
    print("\n" + title)
    for l, M in MS.items():
        n = M.Nursery(); before = n.snapshot()["sha256"]
        try: n.rollback(copy.deepcopy(s)); r = "ACCEPTED"
        except ValueError as e:
            r = "refused: " + str(e)[-95:]
        assert n.snapshot()["sha256"] == before, "refusal was not atomic"
        print(f"{l:7s}{r}")
# 1. materiality rewritten to "reopened"; nobody signed a reopened verdict
def refiling(M):
    n = M.Nursery()
    n.observe("s1", "first", "fire is hot", "wrong-src", parents=(), observed_at=1.)
    n.present("first", actor="stranger", sources=[("wrong-src", "fire is hot")])
    n.record_mechanics("first", check="containment", result="fail", actor="checker", code="m1", canon="f1")
    n.verdict("first", value="refuse", actor="grader-a", ground="inadmissibility", reason="does not stand")
    ref = n.refuse("first", actor="keeper")["refusal"]
    n.observe("h1", "second", "fire is hot", "real-1", parents=(), observed_at=2.)
    n.observe("h2", "second", "fire is hot", "real-2", parents=(), observed_at=2.1)
    n.present("second", actor="filer", sources=[("real-1", "fire is hot")],
              prior_refusal=M._packet_version(ref), line="same words, better source")
    return n
def road(n):
    try: n.verdict("second", value="promote", actor="grader-z", reason="ok")
    except ValueError as e: print(" promote verdict refused:", str(e)[:75])
    n.promote("second", actor="keeper"); return n.status("second")
s = refiling(V9).snapshot(); s.pop("transition_log", None)
show("1a. honest pending re-filing (control)", s)
n = V9.Nursery(); n.rollback(copy.deepcopy(s)); print(" v9, then try to promote:", road(n))
f = copy.deepcopy(s); f["state"]["candidacies"]["second"][-1]["materiality"] = "reopened"
show('1b. FORGED: the one word "pending" becomes "reopened"', rehash(f))
n = V9.Nursery(); n.rollback(copy.deepcopy(f)); print(" v9, then try to promote:", road(n))
# 2. corrects= naming a claim that was never retired
n = V9.Nursery()
n.observe("p1", "p", "the hill is high", "a", parents=(), observed_at=1.)
n.observe("n1", "new", "the hill is low", "c", parents=(), observed_at=3.)
for cited in ("p", "new"):
    f = n.snapshot(); f["state"]["observations"]["n1"]["corrects"] = cited
    show(f"2. FORGED: corrects={cited!r}, a claim never retired", rehash(f))
# 3. honest snapshots written by the sealed original
M = MS["sealed"]; X = "the survey says the river is wide"
n = M.Nursery()
n.observe("r1", "r", X, "a", parents=(), observed_at=1.); n.observe("r2", "r", X, "b", parents=(), observed_at=2.)
n.promote("r", actor="a"); n.request_retirement("r", source_id="a", reason="complete")
n.retire("r", source_id="keeper", reason="complete"); n.observe("a1", "a", X, "c", parents=(), observed_at=3.)
show("3a. HONEST sealed-version history with an inheritance", n.snapshot())
n = M.Nursery(); n.observe("o1", "a", "t", "src", parents=(), observed_at=1.)
n.contradict("a", "x", "w", source_id="ada"); n.resolve("a", "x", source_id="keeper"); n.contradict("a", "x", "w", source_id="ada")
show("3b. HONEST sealed-version history, same hand doubts again", n.snapshot())
