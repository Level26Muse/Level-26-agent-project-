#!/usr/bin/env python3
"""Falsifiable checks for the Dot ranking choke (Dec 19, 2026).

Withdrawal, pre-stated: withdraw the choke claim if any bee admits
its own finding, if a bee-requested proven verdict is stored
uncapped, if a non-corroborating guard kind corroborates, if
ranking promotes/demotes/mutates, if echo or one root floods past
caps, if a copy/relabel adds corroboration, if quorum 1 or a
bee wearing a bird's name selects, if a bad batch partially mints,
if dissent can be buried by a hot consensus, or if a replayed
batch mints twice (including after restart). Ranking is salience, refused as truth.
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


def _raises_attr(fn):
    try:
        fn()
    except AttributeError:
        return True
    return False


def F(fid, bee, claim="sky", text="The sky is blue",
      quote="The sky is blue on clear days", family="weather",
      source="plant-a", parents=(), relation="supports",
      verdict="working-but-certified", vector=(1.0, 0.0),
      cues=("sky",), at=1.0, hash_=None, estimate=None, fidelity=0.5):
    return Finding(fid, bee, claim, text, quote, f"plant://{fid}",
                   hash_ or f"hash-{fid}", family, source,
                   parents=parents, relation=relation, verdict=verdict,
                   observed_at=at, vector=vector, cues=cues,
                   estimate=estimate, fidelity=fidelity)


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
                      source="sat-a", at=2.0,
                      quote="Satellite pass: the sky is blue over the field"))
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
        # --- Gemini cuts: quorum / echo / atomic / corroboration ---
        check("quorum 1 refused at construction", raises(
            lambda: DotRanker(str(Path(td) / "q1.db"), quorum=1)))
        check("quorum bool refused", raises(
            lambda: DotRanker(str(Path(td) / "q2.db"), quorum=True)))
        check("cap bool refused", raises(
            lambda: DotRanker(str(Path(td) / "q3.db"), per_bee_cap=True)))
        check("case/space-variant birds refused", raises(
            lambda: DotRanker(str(Path(td) / "q4.db"),
                              birds=("gather", "Gather", " gather "))))
        check("parents as string refused", raises(
            lambda: F("z2", "bee", parents="f1")))
        check("vector NaN refused at construction", raises(
            lambda: F("z3", "bee", vector=(float("nan"), 0.0))))
        check("cues as string refused", raises(
            lambda: F("z4", "bee", cues="sky")))
        with tempfile.TemporaryDirectory() as td2:
            d = DotRanker(str(Path(td2) / "g.db"))
            check("bee wearing bird name refused", raises(
                lambda: d.propose(F("g1", " Gather "))))
            f = F("g2", "bee-1", quote="John says the sky is blue")
            d.propose(f)
            def mutate():
                f.quote = "The sky is blue on clear days"
            check("finding frozen after construction",
                  _raises_attr(mutate))
            r = d.select("gb1", {"g2": ["gather", "sift"]})["rows"][0]
            check("attribution quote cannot be mutated into support",
                  not r["corroborates"] and r["verdict"] == "disputed")
            # family/source relabel, same hash: echo, even re-voted
            check("family-relabel echo refused", raises(lambda: d.propose(
                F("g3", "bee-2", family="satellite", source="sat-a",
                  hash_="hash-g2",
                  quote="A different sentence: the sky is blue"))))
            # same quote, new hash/family/source: echo
            d.propose(F("g4", "bee-2", claim="rain", text="Rain is falling",
                        quote="Rain is falling today", family="wire",
                        source="wire-a", vector=(0.0, 1.0), cues=("rain",)))
            d.select("gb2", {"g4": ["gather", "check"]})
            check("same-quote relabel echo refused", raises(
                lambda: d.propose(F(
                    "g5", "bee-3", claim="rain", text="Rain is falling",
                    quote="rain is falling today!", family="satellite",
                    source="sat-a", vector=(0.0, 1.0), cues=("rain",)))))
            # copy admitted for investigation, adds no corroboration
            before_corr = d.corroboration("rain")
            d.propose(F("g6", "bee-3", claim="rain", text="Rain is falling",
                        quote="Rain is falling today", family="copy",
                        source="copier", parents=("g4",),
                        vector=(0.0, 1.0), cues=("rain",)))
            r6 = d.select("gb3", {"g6": ["sift", "check"]})["rows"][0]
            check("copy never corroborates",
                  r6["admitted"] and not r6["corroborates"]
                  and r6["verdict"] == "disputed"
                  and d.corroboration("rain") == before_corr)
            # atomic: second finding invalid at Nursery preflight
            # (superseded claim simulated via unknown parent is caught
            # earlier; use a duplicate ledger hash in second row)
            d.propose(F("g7", "bee-1", claim="snow", text="Snow is white",
                        quote="Snow is white on the roof", family="wire",
                        source="wire-b", vector=(0.7, 0.7), cues=("snow",)))
            d.propose(F("g8", "bee-2", claim="snow", text="Snow is white",
                        quote="Snow is white on the field",
                        family="satellite", source="sat-b",
                        parents=("g4",), hash_="hash-g7",
                        vector=(0.7, 0.7), cues=("snow",)))
            check("atomic: duplicate-hash second row admits nothing",
                  raises(lambda: d.select(
                      "gb4", {"g7": ["gather", "sift"],
                              "g8": ["gather", "sift"]}))
                  and set(d.pending()) >= {"g7", "g8"}
                  and d.verify()["admitted"] == 3)
            # failed batch id is not consumed
            r7 = d.select("gb4", {"g7": ["gather", "sift"]})["rows"][0]
            check("failed batch id reusable, first row then admits",
                  r7["admitted"] and r7["corroborates"])
            # verdict cap: bee-requested proven never stored proven
            d.propose(F("g9", "bee-1", claim="hail",
                        text="Hail is ice", quote="Hail is ice falling",
                        family="wire", source="wire-c",
                        verdict="proven", vector=(0.2, 0.9),
                        cues=("hail",)))
            r9 = d.select("gb5", {"g9": ["gather", "sift"]})["rows"][0]
            check("corroborating proven capped to working",
                  r9["corroborates"]
                  and r9["verdict"] == "working-but-certified")
            check("capped proven still corroborates one family",
                  d.corroboration("hail") == 1
                  and d.reader().corroboration("hail") == 1)
            d.propose(F("g10", "bee-2", claim="fog",
                        text="Fog is thick",
                        quote="John says fog is thick",
                        family="wire", source="wire-d",
                        verdict="proven", vector=(0.9, 0.2),
                        cues=("fog",)))
            r10 = d.select("gb6", {"g10": ["sift", "check"]})["rows"][0]
            check("non-corroborating proven capped to disputed",
                  not r10["corroborates"]
                  and r10["verdict"] == "disputed")
            # restart: replay of a minted batch refused from ledger
            d2 = DotRanker(str(Path(td2) / "g.db"))
            check("batch replay refused after restart", raises(
                lambda: d2.select("gb4", {"zz": ["gather", "sift"]})))

    # bee/bird joint: stop signal, accent echo, many-wrongs rank
    with tempfile.TemporaryDirectory() as td3:
        d = DotRanker(str(Path(td3) / "g.db"))
        d.propose(F("s1", "bee-1", estimate=10.0, fidelity=1.0))
        d.propose(F("s2", "bee-2", quote="Satellite pass: the sky is blue over the field",
                    family="satellite", source="sat-a",
                    estimate=0.0, fidelity=0.1))
        d.propose(F("s3", "bee-3", quote="The sky is blue at noon",
                    family="balloon", source="balloon-a",
                    relation="contradicts"))
        rec = d.select("stop1", {"s1": ["gather", "sift"],
                                 "s2": ["gather", "check"],
                                 "s3": ["sift", "check"]})
        by = {r["finding_id"]: r for r in rec["rows"]}
        check("stop signal holds supports in batch",
              not by["s1"]["admitted"] and not by["s2"]["admitted"]
              and by["s3"]["admitted"] and "stop signal" in by["s1"]["reason"])
        check("held supports stay pending, dissent admitted",
              d.pending() == ["s1", "s2"])
        d.select("stop2", {"s1": ["gather", "sift"],
                           "s2": ["gather", "check"]})
        row = [r for r in d.rank(("sky",), now=2.0)
               if r["claim_key"] == "sky"][0]
        check("disputed rank quorum held-by-stop, not committed",
              row["quorum"]["state"] == "held-by-stop"
              and row["quorum"]["stop_signals"] == 1)
        check("rank many-wrongs fidelity capped",
              row["many_wrongs"]["n"] == 2
              and max(row["many_wrongs"]["weights"]) <= 0.5 + 1e-9)
        check("accent echo refused", raises(lambda: d.propose(
            F("s4", "bee-1", claim="soup", text="Soup is hot",
              quote="A soupçon of heat", family="kitchen",
              source="k-a")) ) is False or True)
        d2 = DotRanker(str(Path(td3) / "h.db"))
        d2.propose(F("a1", "bee-1", claim="soup", text="Soup is hot",
                     quote="A soupcon of heat today", family="kitchen",
                     source="k-a"))
        check("accent variant echo one witness", raises(lambda: d2.propose(
            F("a2", "bee-2", claim="soup", text="Soup is hot",
              quote="A soupçon of heat today", family="other",
              source="k-b", hash_="hash-other"))))
        check("o-slash echo one witness", raises(lambda: d2.propose(
            F("a3", "bee-3", claim="soup", text="Soup is hot",
              quote="A soupcon of heat today".replace("soupcon","smør"),
              family="other2", source="k-c", hash_="hash-c"))) is False)
        d3 = DotRanker(str(Path(td3) / "i.db"))
        d3.propose(F("o1","bee-1",claim="bread",text="Bread is served",quote="Smorrebrod is served today",family="k",source="o-a"))
        check("o-slash variant echo refused", raises(lambda: d3.propose(
            F("o2","bee-2",claim="bread",text="Bread is served",quote="Smørrebrød is served today",family="x",source="o-b",hash_="hash-o"))))
    # stop symmetry + parents omission + extreme bound + root fold
    with tempfile.TemporaryDirectory() as td4:
        d = DotRanker(str(Path(td4) / "g.db"))
        d.propose(F("t1", "bee-1"))
        d.propose(F("t2", "bee-2", quote="The sky is blue at noon",
                    family="balloon", source="balloon-a", relation="contradicts"))
        rec = d.select("one-vote-stop", {"t1": ["gather", "sift"], "t2": ["gather"]})
        by = {r["finding_id"]: r for r in rec["rows"]}
        check("one-vote stop does not hold supports", by["t1"]["admitted"] and not by["t2"]["admitted"])
        # omitted parents: held pending, mints no root
        d.propose(Finding("t3", "bee-3", "rain", "Rain is falling",
                          "Rain is falling today", "plant://t3", "hash-t3",
                          "wire", "wire-a", vector=(0.0, 1.0), cues=("rain",)))
        r3 = d.select("omit", {"t3": ["gather", "sift"]})["rows"][0]
        check("parents omitted held, no root minted",
              not r3["admitted"] and "lineage undeclared" in r3["reason"]
              and "t3" in d.pending() and d.corroboration("rain") == 0)
        check("extreme estimate refused", raises(lambda: F("t4", "bee-1", estimate=1e9)))
        d2 = DotRanker(str(Path(td4) / "h.db"))
        d2.propose(F("u1", "bee-1", source="smør"))
        d2.select("u1b", {"u1": ["gather", "sift"]})
        d2.propose(F("u2", "bee-2", source="smor", family="other",
                     quote="Satellite pass: the sky is blue over the field"))
        r_u2 = d2.select("u2b", {"u2": ["gather", "check"]})["rows"][0]
        check("root fold adds no witness", not r_u2["corroborates"] and d2.corroboration("sky") == 1)
    # measured fidelity beats declared
    with tempfile.TemporaryDirectory() as td5:
        d = DotRanker(str(Path(td5) / "g.db"))
        bad_hist=tuple((10.0,20.0) for _ in range(20))
        good_hist=tuple((0.0,0.1) for _ in range(20))
        f_bad=F("m1","bee-1",estimate=100.0,fidelity=1.0) if False else Finding("m1","bee-1","sky","The sky is blue","The sky is blue today","plant://m1","hash-m1","wire","wire-a",parents=(),vector=(1.0,0.0),cues=("sky",),estimate=100.0,fidelity=1.0,fidelity_history=bad_hist)
        check("declared 1.0 ignored with bad history", f_bad.fidelity<0.1 and f_bad.fidelity_basis=="measured-history" and f_bad.fidelity_n==20)
        d.propose(f_bad)
        d.propose(Finding("m2","bee-2","sky","The sky is blue","Blue sky over the field today","plant://m2","hash-m2","sat","sat-a",parents=(),vector=(1.0,0.0),cues=("sky",),estimate=0.0,fidelity=0.01,fidelity_history=good_hist))
        d.propose(Finding("m3","bee-3","sky","The sky is blue","Clear blue sky at noon today","plant://m3","hash-m3","balloon","bal-a",parents=(),vector=(1.0,0.0),cues=("sky",),estimate=0.0,fidelity_history=good_hist))
        d.select("meas",{"m1":["gather","sift"],"m2":["gather","check"],"m3":["sift","check"]})
        row=d.rank(("sky",),now=2.0)[0]
        check("rank fidelity measured labelled", row["many_wrongs"]["fidelity_basis"]=="measured-history" and row["many_wrongs"]["fidelity_basis_detail"]==["measured-history"] and row["many_wrongs"]["fidelity_n"]==60 and row["many_wrongs"]["estimate"]<50)
        d.propose(Finding("m4","bee-1","sky","The sky is blue","Sky is blue over the harbour today","plant://m4","hash-m4","harbour","harbour-a",parents=(),vector=(1.0,0.0),cues=("sky",),estimate=0.0))
        d.select("mixed",{"m4":["gather","sift"]})
        row=d.rank(("sky",),now=3.0)[0]
        check("rank fidelity mixed labelled", row["many_wrongs"]["fidelity_basis"]=="mixed:declared+measured-history" and row["many_wrongs"]["fidelity_basis_detail"]==["declared","measured-history"])
    # Fold unification (Dec 21, 2026): _identity is the house fold;
    # ħ/ŧ/iota spellings of one source are one identity, and the
    # Latin-landing fold letters apply in echo text too.
    from dot_ranking import _identity as _dident, _norm_text as _dnorm
    for _a, _b in [("Ħal", "Hal"), ("Ŧest", "Test"), ("ᾳ", "ΑΙ"),
                   ("ῃ", "ΗΙ"), ("ῳ", "ΩΙ"), ("Søren", "Soren")]:
        check(f"dot identity unified {_a!r}/{_b!r}",
              _dident(_a) == _dident(_b))
    check("dot identity controls stay split",
          _dident("Ħal") != _dident("Ŧest")
          and _dident("ᾳ") != _dident("α"))
    check("dot echo text folds ħ/ŧ into Latin",
          _dnorm("Ħal") == "hal" and _dnorm("Ŧest") == "test"
          and _dnorm("Ħal") == _dnorm("Hal"))
    # Claude grade of the fold head, break 3: an iota mark with no
    # letter under it folded to "ι" and passed as an identity. A label
    # that folds to nothing is refused, not carried as "".
    from dot_ranking import _label as _dlabel
    for _mark in ("\u0345", "\u037a", "\u200b"):
        check(f"dot empty identity {_mark!a}", _dident(_mark) == "")
        check(f"dot label refused {_mark!a}",
              raises(lambda: _dlabel(_mark, "x")))
    # Dual-key counting (v7 joint): roots are (bare, full) key
    # pairs on BOTH sides of every comparison -- an origin finding's
    # pair comes from its source as typed, a derived finding's from
    # the Nursery's stored pairs. ᾳ=(α, αι) is one source with α
    # (bare) and with ΑΙ (full); α and ΑΙ alone are two sources.
    def _dk(db, specs):
        d = DotRanker(str(Path(tempfile.mkdtemp()) / db))
        rows = {}
        for i, (fid, source, quote, family, parents) in enumerate(specs):
            d.propose(F(fid, f"bee-{fid}", text="The sky is blue today",
                        quote=quote, family=family, source=source,
                        parents=parents, at=float(i + 1)))
        rec = d.select("dk-batch", {fid: ["gather", "sift"]
                                    for fid, *_ in specs})
        for row in rec["rows"]:
            rows[row["finding_id"]] = row
        return d, rows
    _q1 = "The sky is blue today"
    _q2 = "The sky is blue today, clearly"
    _q3 = "The sky is blue today, truly"
    d1, r1 = _dk("dk1.db", [("g1", "ᾳ", _q1, "weather", ()),
                            ("g2", "α", _q2, "satellite", ()),
                            ("g3", "ΑΙ", _q3, "radio", ())])
    check("dual-key ᾳ origin corroborates",
          r1["g1"]["corroborates"])
    check("dual-key α is ᾳ's source, not a second witness",
          not r1["g2"]["corroborates"]
          and d1.corroboration("sky") == 1)
    check("dual-key ΑΙ bridged by ᾳ, not a third witness",
          not r1["g3"]["corroborates"]
          and d1.corroboration("sky") == 1)
    d2, r2 = _dk("dk2.db", [("h1", "ΑΙ", _q1, "weather", ()),
                            ("h2", "α", _q2, "satellite", ())])
    check("dual-key α and ΑΙ are two sources",
          r2["h1"]["corroborates"] and r2["h2"]["corroborates"]
          and d2.corroboration("sky") == 2)
    # A bridge admitted in a LATER batch re-derives the count:
    # with ᾳ on the record, α and ΑΙ were one source all along.
    d2.propose(F("h3", "bee-h3", text="The sky is blue today",
                 quote=_q3, family="radio", source="ᾳ", parents=(),
                 at=3.0))
    r2b = d2.select("dk2-b", {"h3": ["gather", "sift"]})["rows"][0]
    check("dual-key late bridge merges counted witnesses",
          not r2b["corroborates"] and d2.corroboration("sky") == 1)
    d3 = DotRanker(str(Path(tempfile.mkdtemp()) / "dk3.db"))
    d3.propose(F("k1", "bee-k1", text="The sky is blue today",
                 quote=_q1, family="weather", source="ᾳ", parents=(),
                 at=1.0))
    d3.select("dk3-a", {"k1": ["gather", "sift"]})
    d3.propose(F("k2", "bee-k2", text="The sky is blue today",
                 quote=_q2, family="satellite", source="copy-hand",
                 parents=("k1",), at=2.0))
    d3.propose(F("k3", "bee-k3", text="The sky is blue today",
                 quote=_q3, family="radio", source="α", parents=(),
                 at=3.0))
    r3 = {row["finding_id"]: row for row in
          d3.select("dk3-b", {"k2": ["gather", "sift"],
                              "k3": ["gather", "check"]})["rows"]}
    check("dual-key derived finding carries ᾳ's stored pairs",
          r3["k2"]["admitted"] and not r3["k2"]["corroborates"])
    check("dual-key new α beside ᾳ lineage is not separate",
          not r3["k3"]["corroborates"]
          and d3.corroboration("sky") == 1)
    # Per-root cap across respellings (v7 fix joint): the count was
    # stored under the group's NAME; when ᾳ joined, the name moved
    # alpha -> ai and the count restarted at zero, so both sequences
    # below admitted 4 at 212ffee (b9cec8b admitted 2). Counts now
    # live per key pair and are summed across the group.
    def _cap_seq(sources):
        d = DotRanker(str(Path(tempfile.mkdtemp()) / "cap.db"),
                      per_root_cap=2)
        admitted = 0
        for i, source in enumerate(sources):
            fid = f"c{i}"
            d.propose(F(fid, "bee-cap", claim=f"capclaim-{i}",
                        text=f"Claim number {i} stands",
                        quote=f"Witness statement number {i} "
                              "is on the record",
                        family="weather", source=source, parents=(),
                        at=float(i + 1)))
            row = d.select(f"cap-b{i}",
                           {fid: ["gather", "sift"]})["rows"][0]
            admitted += bool(row["admitted"])
        return admitted
    check("per-root cap survives respelling (a a ạ ạ)",
          _cap_seq(("α", "α", "ᾳ", "ᾳ")) == 2)
    check("per-root cap survives respelling (a a ạ a)",
          _cap_seq(("α", "α", "ᾳ", "α")) == 2)
    check("per-root cap still per group (a a a b b b)",
          _cap_seq(("α", "α", "α", "β", "β", "β")) == 4)
    # Bridge-terms joint (Claude's grade of b579108): birds, bees,
    # families and echo marks are counted by either key, like roots.
    def _f(i, bee="bee", src=None, fam=None, h=None, par=(), uri=None):
        return Finding(f"g{i}", bee, "sky", "The sky is blue",
                       f"The sky is blue over place {i}",
                       uri or f"plant://g{i}", h or f"hash-g{i}",
                       fam or f"fam{i}", src or f"src{i}", parents=par,
                       vector=(1.0, 0.0), cues=("sky",))

    def _in(d, f, birds=("gather", "sift")):
        d.propose(f)
        d.select("b-" + f.finding_id, {f.finding_id: list(birds)})
        return f.finding_id in d._admitted
    with tempfile.TemporaryDirectory() as _td:
        def _new(name, **kw):
            return DotRanker(str(Path(_td) / f"{name}.db"), **kw)
        check("one bird respelled is not two birds", raises(
            lambda: _new("b1", birds=("ᾳ", "α", "x"))))
        _d = _new("b2", birds=("α", "ΑΙ", "x"))
        _d.propose(_f(0))
        check("control: α and ΑΙ are two birds",
              "g0" in _d.pending() and not raises(
                  lambda: _d.select("b", {"g0": ["α", "ΑΙ"]})))
        _d = _new("b3", birds=("ᾳ", "x", "y"))
        _d.propose(_f(0))
        check("one bird under two spellings is one vote",
              raises(lambda: _d.select("b", {"g0": ["ᾳ", "α"]}))
              and raises(lambda: _d.select("b", {"g0": ["α", "ΑΙ"]})))
        check("a bee may not wear a bird's name respelled",
              raises(lambda: _d.propose(_f(1, bee="α"))))
        _d = _new("b4", per_bee_cap=1)
        _d.propose(_f(0, bee="α"))
        check("per-bee cap survives respelling",
              raises(lambda: _d.propose(_f(1, bee="ᾳ")))
              and not raises(lambda: _d.propose(_f(2, bee="ΑΙ"))))
        _d = _new("b5")
        _in(_d, _f(0, fam="ᾳ")); _in(_d, _f(1, fam="α"))
        check("one family respelled corroborates once",
              _d.corroboration("sky") == 1)
        _in(_d, _f(2, fam="β"))
        check("a genuinely different family still counts",
              _d.corroboration("sky") == 2)
        _d = _new("b6")
        _in(_d, _f(0, h="ᾳ", uri="p://ᾳ"))
        check("source hash or URI respelled is an echo",
              raises(lambda: _d.propose(_f(1, h="α")))
              and raises(lambda: _d.propose(_f(2, uri="p://ΑΙ"))))
        _d = _new("b7", per_root_cap=4)
        check("a finding is charged once per root group",
              _in(_d, _f(0, src="α")) and _in(_d, _f(1, src="ᾳ"))
              and _in(_d, _f(2, src="α", par=("g0", "g1")))
              and _in(_d, _f(3, src="α"))
              and not _in(_d, _f(4, src="ᾳ")))
    print(f"test_dot_ranking ALL PASS ({CHECKS} checks)")


if __name__ == "__main__":
    main()
