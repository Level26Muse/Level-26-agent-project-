#!/usr/bin/env python3
"""Falsifiable checks for the Dot ranking choke (Dec 19, 2026).

Withdrawal, pre-stated: withdraw the choke claim if any bee admits
its own finding, if a non-corroborating guard kind corroborates, if
ranking promotes/demotes/mutates, if echo or one root floods past
caps, if dissent can be buried by a hot consensus, or if a replayed
batch mints twice. Ranking is salience, refused as truth.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dot_ranking import DotRanker, Finding

CHECKS = 0


def check(name, cond):
    global CHECKS
    CHECKS += 1
    assert cond, f"FAIL {name}"
    print(f"  ok {name}")


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def F(fid, bee, claim="sky", text="The sky is blue",
      quote="The sky is blue on clear days", family="weather",
      source="plant-a", parents=(), relation="supports",
      verdict="working-but-certified", vector=(1.0, 0.0),
      cues=("sky",), at=1.0, hash_=None):
    return Finding(fid, bee, claim, text, quote, f"plant://{fid}",
                   hash_ or f"hash-{fid}", family, source,
                   parents=parents, relation=relation, verdict=verdict,
                   observed_at=at, vector=vector, cues=cues)


def main():
    with tempfile.TemporaryDirectory() as td:
        dot = DotRanker(str(Path(td) / "g.db"), per_bee_cap=3,
                        per_root_cap=2)
        # construction bounds: three birds, quorum in range
        check("two birds refused", raises(
            lambda: DotRanker(str(Path(td) / "x.db"), birds=("a", "b"))))
        check("quorum 4 refused", raises(
            lambda: DotRanker(str(Path(td) / "y.db"), quorum=4)))
        check("bad relation refused", raises(
            lambda: F("z", "bee", relation="proves")))
        # bees propose; only birds select; no self-selection
        dot.propose(F("f1", "bee-1"))
        check("bee voter refused", raises(
            lambda: dot.select("b0", {"f1": ["bee-1", "gather"]})))
        check("unknown voter refused", raises(
            lambda: dot.select("b0", {"f1": ["owl", "gather"]})))
        check("duplicate bird refused", raises(
            lambda: dot.select("b0", {"f1": ["gather", "gather"]})))
        check("atomic: bad batch admits nothing",
              dot.pending() == ["f1"] and dot.verify()["admitted"] == 0)
        short = dot.select("b-short", {"f1": ["gather"]})
        check("quorum short admits nothing",
              short["rows"][0]["admitted"] is False
              and dot.pending() == ["f1"])
        receipt = dot.select("b1", {"f1": ["sift", "gather"]})
        row = receipt["rows"][0]
        check("quorum admits", row["admitted"] and row["corroborates"])
        check("born quarantined", row["nursery_status"] == "quarantine")
        check("receipt hash present", len(receipt["receipt_hash"]) == 64)
        check("replay refused", raises(
            lambda: dot.select("b1", {"f1": ["gather", "sift"]})))
        check("re-admit refused", raises(
            lambda: dot.select("b2", {"f1": ["gather", "sift"]})))
        # echo collapse: same claim+hash+family, different bee
        check("echo refused", raises(
            lambda: dot.propose(F("f2", "bee-2", hash_="hash-f1"))))
        check("duplicate finding refused", raises(
            lambda: dot.propose(F("f1", "bee-2", hash_="hash-other"))))
        # guard gating: attribution / negation never corroborate
        dot.propose(F("f3", "bee-1", claim="rain", text="Rain is falling",
                      quote="John says rain is falling today",
                      family="wire", source="wire-a", vector=(0.0, 1.0),
                      cues=("rain",)))
        r3 = dot.select("b3", {"f3": ["gather", "check"]})["rows"][0]
        check("attribution admitted for investigation only",
              r3["admitted"] and not r3["corroborates"]
              and r3["verdict"] == "disputed"
              and r3["corroboration"] == 0)
        dot.propose(F("f4", "bee-2", claim="snow", text="Snow is white",
                      quote="It is false that snow is white",
                      family="wire", source="wire-b", vector=(0.7, 0.7),
                      cues=("snow",)))
        r4 = dot.select("b4", {"f4": ["sift", "check"]})["rows"][0]
        check("negation never corroborates",
              not r4["corroborates"] and r4["corroboration"] == 0
              and r4["verdict"] == "disputed")
        # second independent root + rival separation -> promotion gate
        dot.propose(F("f5", "bee-3", family="satellite",
                      source="sat-a", at=2.0))
        dot.select("b5", {"f5": ["gather", "sift"]})
        check("two families corroborate",
              dot.reader().corroboration("sky") == 2)
        before = dot.nursery.canonical_hash()
        rows = dot.rank(("sky",), now=3.0, seed_claims=("sky",))
        check("rank decomposition visible",
              rows[0]["claim_key"] == "sky"
              and rows[0]["corroboration_families"] == 2
              and rows[0]["roots"] == 2 and "truth" in rows[0])
        check("ranking mutates nothing",
              dot.nursery.canonical_hash() == before
              and dot.nursery.status("sky") == "quarantine")
        promo = dot.promote("sky")
        check("promotion by provenance gate only",
              promo["eligible"] and dot.nursery.status("sky") == "working")
        # dissent: contradiction demotes, stays rankable, floor slot
        dot.propose(F("f6", "bee-1", quote="The sky is blue at noon",
                      family="balloon", source="balloon-a",
                      relation="contradicts", at=4.0))
        dot.select("b6", {"f6": ["gather", "check"]})
        check("contradiction demotes working->disputed",
              dot.nursery.status("sky") == "disputed")
        top1 = dot.rank(("rain",), now=5.0, limit=1)
        check("dissent floor slot past limit",
              any(r["status"] == "disputed" for r in top1)
              and len(top1) >= 1)
        # per-bee cap: bee-1 proposed f1,f3,f6 = cap 3
        check("per-bee cap", raises(lambda: dot.propose(
            F("f7", "bee-1", claim="hail", text="Hail is ice",
              quote="Hail is ice falling", family="wire",
              source="wire-c", vector=(0.2, 0.9), cues=("hail",)))))
        # per-root cap: plant-a admitted f1 only (cap 2); add one, then cap
        dot.propose(F("f8", "bee-2", claim="fog", text="Fog is thick",
                      quote="Fog is thick this morning", family="weather",
                      source="plant-a", vector=(0.9, 0.2), cues=("fog",)))
        dot.select("b8", {"f8": ["gather", "sift"]})
        dot.propose(F("f9", "bee-2", claim="dew", text="Dew is wet",
                      quote="Dew is wet at dawn", family="weather",
                      source="plant-a", vector=(0.8, 0.3), cues=("dew",)))
        r9 = dot.select("b9", {"f9": ["gather", "sift"]})["rows"][0]
        check("per-root cap stops flooding",
              r9["admitted"] is False and "per-root cap" in r9["reason"])
        # derived copy inherits roots: no new witness
        dot.propose(F("f10", "bee-3", family="copy", source="copier",
                      parents=("f5",), at=6.0))
        r10 = dot.select("b10", {"f10": ["sift", "check"]})["rows"][0]
        check("copy inherits root, adds no witness",
              r10["admitted"] and "copier" not in r10["roots"]
              and "sat-a" in r10["roots"])
        check("unknown parent refused at choke", raises(lambda: (
            dot.propose(F("f11", "bee-3", claim="ice", text="Ice is cold",
                          quote="Ice is cold to touch", family="wire",
                          source="wire-d", parents=("nope",),
                          vector=(0.1, 0.9), cues=("ice",))),
            dot.select("b11", {"f11": ["gather", "sift"]}))))
        # reader cannot mint
        reader = dot.reader()
        check("reader has no writer surface",
              not hasattr(reader, "append")
              and reader.verify_chain() is True)
        check("chain verifies", dot.verify()["chain"] is True)
    print(f"test_dot_ranking ALL PASS ({CHECKS} checks)")


if __name__ == "__main__":
    main()
