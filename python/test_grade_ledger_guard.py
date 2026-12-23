#!/usr/bin/env python3
"""Assertion-guard suite: Qwen six + 60 varied + guard-kind gate.
Two-sided withdrawal rule (pre-stated, Qwen re-grade Dec 18, 2026 -- a
one-sided false-rejection rule is gameable by accepting everything):
WITHDRAW if EITHER arm fails: (acceptance) genuine supports falsely
rejected (score<0.5 or non-corroborating guard_kind) at >5%, OR
(rejection) non-assertions falsely accepted (score above ceiling, or
corroborating in the ledger) at >0 of the labelled set. Both arms are
measured on the same labelled cases below, every run. Role-reversal
abstentions (flag -> disputed) are counted separately from score
rejection: abstain is not accept, and not hidden."""
import hashlib, json, sqlite3, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from grade_ledger import GradeLedger, support_score, support_assessment, guard_fired, semantic_guard, CORROBORATING

CLAIMS=[
 ("The sky is blue","The sky is not blue"),
 ("The river froze in January","The river did not freeze in January"),
 ("Cats sleep during the day","Cats do not sleep during the day"),
 ("The bridge opened in 2020","The bridge did not open in 2020"),
 ("Water boils at high temperature","Water does not boil at high temperature"),
 ("The library closes at nine","The library does not close at nine"),
 ("Bees collect nectar from flowers","Bees do not collect nectar from flowers"),
 ("The train arrived before noon","The train did not arrive before noon"),
 ("Iron rusts in moist air","Iron does not rust in moist air"),
 ("The committee approved the budget","The committee did not approve the budget"),
]
def date_quote_joint():
    """Date-quote joint (Dec 22, 2026). Criteria fixed before the
    build: digits, dots and commas never crash; what main could
    read keeps its answer; a different date, version or list never
    supports; the same one still does."""
    from grade_ledger import norm, _clean
    from provenance_gate import check_packet
    from no_hard_drive import NoHardDrive, Source
    n=0
    def eq(what,got,want):
        nonlocal n
        n+=1; assert got==want,(what,got,want)
    ok=lambda c,q: support_assessment(c,q)[1] in CORROBORATING \
        and support_score(c,q)>=0.9
    # Each of these raised ValueError from float() before the fix.
    for raw,want in [("12.10.2026","12p10p2026"),("1.0.0","1p0p0"),
                     ("1,2,3","1p2p3"),("$1,234.50","1234p5"),
                     ("1,234,567.89","1234567p89"),
                     ("1.234.567","1p234p567"),("1.234,50","1p234p50"),
                     ("192.168.0.1","192p168p0p1"),
                     ("12.05.2026","12p5p2026"),
                     ("\u0661.\u0662.\u0663","1p2p3")]:
        eq(raw,norm(raw),want)
        eq(raw+" cleaned twice",_clean(_clean(raw)),_clean(raw))
    # Read correctly before the fix; must not move.
    for raw,want in [("1,000","1000"),("3.50","3p5"),("1,5","1p5"),
                     ("1,234,567","1234567"),("12/10/2026","12 10 2026"),
                     ("2026-12-10","2026 12 10"),("3.14.","3p14"),
                     ("1..2","1 2"),("1"*30,"9"*18)]:
        eq(raw,norm(raw),want)
    # Same name supports; a different or partial one never does.
    say=lambda x: f"The release is {x}"
    for a in ("1.0.0","12.10.2026","1,2,3","192.168.0.1"):
        eq(a+" supports itself",ok(say(a),say(a)+" today."),True)
    eq("money: grouping and trailing zero are spelling",
       ok("The fee is 1234.5 dollars","The fee is $1,234.50 dollars."),True)
    for c,q in [("1.0.0","1.0.1"),("1.0.1","1.0.0"),("1.0","1.0.0"),
                ("1.0.0","1.0"),("1.0.0","1.0.0.1"),("0.1","192.168.0.1"),
                ("3.4.1.2","1.2.3.4"),("12.10.2026","10.12.2026"),
                ("2026","12.10.2026"),("2","1,2,3"),
                (".".join(map(str,range(10,22))),
                 ".".join(map(str,range(11,23))))]:
        eq(f"{q} does not support {c}",ok(say(c),say(q)+" today."),False)
    # In a long sentence the shared words carry the score, so only
    # the numeric guard stands between two names: it reads whole.
    long=lambda x: f"The committee approved release {x} for the " \
        "northern bridge project budget"
    for c,q in [("1.2.3.4","3.4.1.2"),("2026","12.10.2026")]:
        eq(f"numeric guard: {q} is not {c}",
           support_assessment(long(c),long(q)+" today."),
           (0.25,"numeric-mismatch"))
    # A name beside a slash is a range, not a rating; ratings stay.
    for tail,want in [("01.02.2026/03.02.2026","asserted"),
                      ("1.0.0/2.0.0","asserted"),
                      ("in 3 rooms (1.0.0/2.0.0)","asserted"),
                      ("0/2","semantic-negation"),("1.0/2","hedge")]:
        eq("beside a slash: "+tail,support_assessment(
            "The sky is blue","The sky is blue "+tail)[1],want)
    # A name standing alone is not a denial, wherever it stands.
    for f in ("{}: the sky is blue","The sky is blue, {}.",
              "The sky is blue ({})","The sky is blue. {}"):
        for x in ("12.10.2026","1.0.0","1,2,3"):
            q=f.format(x)
            eq("alone: "+q,support_assessment("The sky is blue",q),
               (0.95,"asserted"))
    # The two doors the crash came through.
    quotes=["On 12.10.2026 the sky is blue","Under 1.0.0 the sky is blue",
            "At $1,234.50 the sky is blue","Rooms 1,2,3: the sky is blue"]
    for q in quotes:
        r=check_packet({"packet":"p","claims":[{"id":"c",
            "claim":"The sky is blue","drawer":"developing",
            "sources":[{"root":"r","quote":q}]}]})
        eq("gate counts: "+q,(r["shape_errors"],
                              r["claims"][0]["guard"][0]["kind"]),
           ([],"asserted"))
    d=NoHardDrive(lambda _:[Source("a","f1",quotes[0]),
                            Source("b","f2",quotes[1])],
                  hmac_key="k").decide("The sky is blue")
    eq("NoHardDrive counts both",d.families,("f1","f2"))
    print(f"date-quote joint PASS ({n} checks)")
def main():
    date_quote_joint()
    genuine=[]; cases=0; nonassert=[]; false_acc=0
    for claim,neg in CLAIMS:
        low=claim[0].lower()+claim[1:]
        checks=[("genuine",claim+" today.",0.9,None),
                ("negated",neg,None,0.35),
                ("semantic",f"It is false that {low}",None,0.0),
                ("attribution",f"She claims {low}",None,0.20),
                ("question",f"Is it true that {low}?",None,0.0),
                ("hypothetical",f"If {low}, we will celebrate",None,0.20)]
        for name,quote,floor,ceil in checks:
            s=support_score(claim,quote); cases+=1
            print(f"{name:12} {s:.4f}  {claim}  <-  {quote}")
            if floor is not None:
                genuine.append(s); assert s>=floor,(name,claim,s)
                assert support_assessment(claim,quote)[1] in CORROBORATING,(name,claim)
            if ceil is not None:
                nonassert.append(s)
                if s>ceil: false_acc+=1
                assert s<=ceil,(name,claim,s,ceil)
    false_rej=sum(1 for s in genuine if s<0.5)/len(genuine)
    print(f"varied cases={cases} genuine={len(genuine)} false_rejection={false_rej:.1%} "
          f"nonassertions={len(nonassert)} false_acceptance={false_acc}/{len(nonassert)}")
    assert false_rej<=0.05 and false_acc==0  # both arms, or withdraw
    # content floor / thin claim
    assert support_score("blue","The sky is blue")<=0.35
    assert support_score("The sky is blue","The sky is")<=0.25
    assert support_score("The sky is blue","The sky is blue and...")<=0.20
    # Qwen original-six ceilings (re-grade): reported + truncated
    assert support_assessment("The sky is blue","It was reported that the sky is blue")==(0.2,"attribution")
    assert support_assessment("The sky is blue","The sky is blue and...")==(0.2,"truncated")
    # support-0 drawer exclusion: both drawers, plus direct-SQL defence
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok")
        base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",
                  source_uri="x://a",grader="g",rubric="v1",relation="supports",
                  quote="The sky is not blue")
        for i,(verdict,fam) in enumerate([("proven","f1"),("working-but-certified","f2")]):
            e=L.append("tok",**dict(base,source_hash=f"h{i}",evidence_family=fam,verdict=verdict))
            assert e["support"]==0.0 and e["verdict"]=="disputed",e
        assert L.corroboration("c1")==0
        # forged/direct row: support 0 in a counting drawer still excluded
        L.db.execute("INSERT INTO grade_ledger(claim_id,evidence_family,verdict,support,entry_hash) VALUES('c1','f3','working-but-certified',0.0,'forged1')")
        L.db.commit(); assert L.corroboration("c1")==0
        e=L.append("tok",**dict(base,source_hash="h9",evidence_family="f4",
                                verdict="working-but-certified",quote="The sky is blue"))
        assert e["support"]>0 and L.corroboration("c1")==1
    print("support-0 exclusion PASS (both drawers + direct SQL)")
    # guard-kind gate: every non-corroborating kind, regardless of score.
    # Qwen's migrated bypass: attribution rows scored 0.30 and counted.
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok")
        base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",
                  source_uri="x://a",grader="g",rubric="v1",relation="supports",
                  verdict="working-but-certified")
        bad=[("attribution","He claims the sky is blue"),
             ("attribution","It was reported that the sky is blue"),
             ("hypothetical","If the sky is blue, we celebrate"),
             ("truncated","The sky is blue and..."),
             ("question","Is the sky blue?"),
             ("content-missing","The sky"),
             ("numeric-mismatch","The bridge opened in 2021")]
        for i,(kind,quote) in enumerate(bad):
            claim="The bridge opened in 2020" if kind=="numeric-mismatch" else "The sky is blue"
            e=L.append("tok",**dict(base,claim_text=claim,source_hash=f"b{i}",
                                    evidence_family=f"bad{i}",quote=quote))
            assert e["guard_kind"]==kind,(kind,e)
            print(f"gate {kind:18} score={e['support']} corroboration={L.corroboration('c1')}")
        assert L.corroboration("c1")==0  # none counted, any score
        # thin claim + role reversal kinds stored and gated
        e=L.append("tok",**dict(base,claim_id="c2",claim_text="blue",source_hash="t1",
                                evidence_family="thin",quote="The sky is blue"))
        assert e["guard_kind"]=="thin-claim" and L.corroboration("c2")==0,e
        e=L.append("tok",**dict(base,claim_id="c3",claim_text="The dog bit the man",
                                source_hash="r1",evidence_family="role",
                                quote="The man bit the dog"))
        assert e["guard_kind"]=="role-reversal" and e["support"]==0.85 and e["verdict"]=="disputed",e  # cap withdrawn: flag+abstain
        assert L.corroboration("c3")==0
        # forged direct-SQL row claiming asserted/high support: hash fails
        L.db.execute("INSERT INTO grade_ledger(claim_id,evidence_family,verdict,support,guard_kind,entry_hash) VALUES('c1','forged','proven',0.95,'asserted','deadbeef')")
        L.db.commit(); assert L.corroboration("c1")==0
        # genuine asserted rows still corroborate, per family
        for i,fam in enumerate(["f1","f2"]):
            e=L.append("tok",**dict(base,source_hash=f"g{i}",evidence_family=fam,
                                    quote="The sky is blue on clear days"))
            assert e["guard_kind"]=="asserted",e
        assert L.corroboration("c1")==2
        assert not L.verify_chain()  # forged insertion breaks chain: detected
    print("guard-kind gate PASS (all excluded kinds + forged + genuine)")
    # whole-clause scan (Qwen): post-span attribution/hypothetical
    for q in ("The sky is blue, according to John","The sky is blue, says John"):
        assert support_assessment("The sky is blue",q)==(0.2,"attribution"),q
    assert support_assessment("The sky is blue","The sky is blue, if weather holds")==(0.2,"hypothetical")
    # other-clause attribution does not leak across clause word
    assert support_assessment("The sky is blue","He claims rain fell, but the sky is blue")[1]=="asserted"
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok")
        base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",
                  source_uri="x://a",grader="g",rubric="v1",relation="supports",
                  verdict="working-but-certified")
        for i,q in enumerate(["The sky is blue, according to John","The sky is blue, says John"]):
            e=L.append("tok",**dict(base,source_hash=f"p{i}",evidence_family=f"p{i}",quote=q))
            assert e["guard_kind"]=="attribution",e
        assert L.corroboration("c1")==0
    print("post-span attribution PASS (whole-clause, corroboration 0)")
    # audit fired set: cause stored, not only lowest cap
    fired=dict(guard_fired("The sky is blue","The sky is"))
    assert fired.get("truncated")==0.2 and fired.get("content-missing")==0.25,fired
    print("guard_fired PASS",fired)
    # symmetric-predicate corpus, two-sided: score arm + abstain arm.
    # Role cap withdrawn: symmetric genuine supports score 0.85 but
    # abstain (disputed, no corroboration) -- counted, not hidden.
    sym=[("The cat met the dog","The dog met the cat"),
         ("Alice married Bob","Bob married Alice"),
         ("The cat resembles the dog","The dog resembles the cat"),
         ("The dog bit the man","The man bit the dog"),
         ("The dog bit the man yesterday","The man bit the dog yesterday")]
    abstain=0
    for claim,quote in sym:
        sc,kind=support_assessment(claim,quote)
        print(f"symmetric/swap {sc:.2f} {kind}  {claim} <- {quote}")
        assert sc>=0.8 and kind=="role-reversal",(claim,sc,kind)
        abstain+=1
    # passive by-agent is genuine support, not a swap
    assert support_assessment("The dog bit the man","The man was bitten by the dog")==(0.85,"asserted")
    print(f"role flag PASS abstain={abstain}/{len(sym)} score-rejection=0")
    # Scoped passive exemption (Qwen re-grade Dec 19, 2026): the old
    # global test (any "by" + any be-verb anywhere) let reversed
    # quotes decide when passive markers sat in another unit or in
    # "by accident"; adverb-between-endpoints swaps also decided.
    # Two-sided withdrawal (pre-stated): WITHDRAW if (a) any labelled
    # walk below is accepted as asserted/corroborating, OR (b) genuine
    # passive supports are rejected (non-asserted kind) above 5% on
    # the labelled set of >=50 pairs below.
    triples=[("committee","approved","approved","budget"),
             ("council","rejected","rejected","plan"),
             ("dog","bit","bitten","man"),
             ("cat","chased","chased","mouse"),
             ("teacher","praised","praised","student"),
             ("storm","damaged","damaged","bridge"),
             ("fire","destroyed","destroyed","house"),
             ("editor","published","published","story"),
             ("farmer","planted","planted","field"),
             ("guard","locked","locked","gate")]
    frames=["The {p} was {v} by the {a}",
            "The {p} was quickly {v} by the {a}",
            "The {p} is {v} by the {a} today",
            "The {p} has been {v} by the {a}",
            "It was Monday. The {p} was {v} by the {a}"]
    passive_pairs=[(f"The {a} {act} the {p}",fr.format(a=a,v=part,p=p))
                   for a,act,part,p in triples for fr in frames]
    assert len(passive_pairs)>=50
    passive_rejected=0
    for claim,quote in passive_pairs:
        sc,kind=support_assessment(claim,quote)
        if kind!="asserted": passive_rejected+=1
        print(f"passive {sc:.2f} {kind}  {claim} <- {quote}")
    print(f"passive genuine={len(passive_pairs)} rejected={passive_rejected} "
          f"({passive_rejected/len(passive_pairs):.1%})")
    assert passive_rejected/len(passive_pairs)<=0.05  # arm (b), or withdraw
    walks=[("The dog bit the man","The man bit the dog by accident. It was Tuesday."),
           ("The dog bit the man","The man bit the dog by accident, and it was Tuesday"),
           ("The dog bit the man","By the way, it was Tuesday. The man bit the dog"),
           ("The dog bit the man","The man quickly bit the dog"),
           ("The dog bit the man","The man bit quickly the dog"),
           ("The dog bit the man","The man bit the dog yesterday by the river; it was cold"),
           ("The committee approved the budget",
            "The budget approved the committee by mistake; it was Monday"),
           ("The committee approved the budget",
            "The budget quickly approved the committee"),
           ("The cat chased the mouse","The mouse chased the cat by the fence. It was dark."),
           ("The cat chased the mouse","The mouse swiftly chased the cat")]
    for claim,quote in walks:
        sc,kind=support_assessment(claim,quote)
        print(f"walk {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="role-reversal",(claim,quote,sc,kind)  # arm (a), or withdraw
    print(f"scoped passive PASS walks={len(walks)}/{len(walks)} flagged")
    # Fronted/medial adjunct reversal (Qwen predicted walk, Dec 19,
    # 2026, verified deciding at 474d5cbc before the fix): claim
    # "dog bit man yesterday" vs quote "yesterday man bit dog" is two
    # disjoint swaps -- no single transposition is a subsequence.
    # Pivot-crossing detection flags it; genuine fronted adjunct,
    # fronted passive, and topicalisation cross on one side only (or
    # carry structural passive) and must stay asserted. Two-sided
    # withdrawal: WITHDRAW if any fronted walk below is accepted as
    # asserted, OR any genuine fronted support below is rejected.
    fronted_walks=[("The dog bit the man yesterday",
                    "Yesterday the man bit the dog"),
                   ("The dog bit the man yesterday",
                    "The man yesterday bit the dog"),
                   ("The committee approved the budget yesterday",
                    "Yesterday the budget approved the committee"),
                   ("The cat chased the mouse at dawn",
                    "At dawn the mouse chased the cat"),
                   ("The dog bit the man yesterday",
                    "Yesterday the man bit the dog by accident. It was Tuesday.")]
    for claim,quote in fronted_walks:
        sc,kind=support_assessment(claim,quote)
        print(f"fronted walk {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="role-reversal",(claim,quote,sc,kind)
    fronted_genuine=[("The dog bit the man yesterday",
                      "Yesterday the dog bit the man"),
                     ("The dog bit the man yesterday",
                      "The dog yesterday bit the man"),
                     ("The dog bit the man yesterday",
                      "Yesterday the man was bitten by the dog"),
                     ("The committee approved the budget yesterday",
                      "Yesterday the budget was approved by the committee"),
                     ("The dog bit the man yesterday",
                      "The man, the dog bit yesterday")]
    for claim,quote in fronted_genuine:
        sc,kind=support_assessment(claim,quote)
        print(f"fronted genuine {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="asserted",(claim,quote,sc,kind)
    print(f"fronted adjunct PASS walks={len(fronted_walks)}/{len(fronted_walks)} "
          f"flagged genuine={len(fronted_genuine)}/{len(fronted_genuine)} asserted")
    # Medial-adjunct fronting false-reject (Qwen re-grade of 2d7484a7,
    # Dec 19, 2026, run): "dog quickly bit man" -> "quickly dog bit
    # man" is one adjacent transposition, so it flagged role-reversal
    # on a quote meaning the claim; fronting a trailing adjunct (a
    # 4-cycle) was admitted -- same operation, opposite verdict.
    # Exemption is narrow: adjacent swap at the claim head involving
    # an adjunct token (-ly manner adverb / time word) only.
    # Two-sided withdrawal: WITHDRAW if any walk above or below is
    # accepted as asserted, OR genuine supports below are rejected
    # above 5% on the labelled >=50-pair set (passive, fronted
    # passive, medial-adjunct fronting, fronted adjunct,
    # topicalisation; 10 triples x 5 frames).
    genuine_frames=[
        lambda a,act,part,p:(f"The {a} {act} the {p}",
                             f"The {p} was {part} by the {a}"),
        lambda a,act,part,p:(f"The {a} {act} the {p} yesterday",
                             f"Yesterday the {p} was {part} by the {a}"),
        lambda a,act,part,p:(f"The {a} quickly {act} the {p}",
                             f"Quickly the {a} {act} the {p}"),
        lambda a,act,part,p:(f"The {a} {act} the {p} yesterday",
                             f"Yesterday the {a} {act} the {p}"),
        lambda a,act,part,p:(f"The {a} {act} the {p} yesterday",
                             f"The {p}, the {a} {act} yesterday")]
    genuine_pairs=[fr(a,act,part,p) for a,act,part,p in triples
                   for fr in genuine_frames]
    assert len(genuine_pairs)>=50
    genuine_rejected=0
    for claim,quote in genuine_pairs:
        sc,kind=support_assessment(claim,quote)
        if kind!="asserted": genuine_rejected+=1
        print(f"genuine {sc:.2f} {kind}  {claim} <- {quote}")
    print(f"genuine supports={len(genuine_pairs)} rejected={genuine_rejected} "
          f"({genuine_rejected/len(genuine_pairs):.1%})")
    assert genuine_rejected/len(genuine_pairs)<=0.05  # arm (b), or withdraw
    assert support_assessment("The dog quickly bit the man",
        "Quickly the dog bit the man")==(0.85,"asserted")
    assert support_assessment("The dog quickly bit the man yesterday",
        "Yesterday quickly the dog bit the man")==(0.85,"asserted")
    # adjacent argument swap is not adjunct fronting: still flags
    assert support_assessment("Alice gave Bob the book",
        "Alice gave the book Bob")[1]=="role-reversal"
    assert support_assessment("The dog bit the man",
        "The man bit the dog")[1]=="role-reversal"
    # -ly-final arguments are arguments (Qwen re-grade of 30f550f3,
    # Dec 19, 2026, run): family/Italy/rally/ally fronted reversals
    # asserted under the old -ly suffix adjunct test. Closed lexicon
    # now; all four must flag, medial fronting above stays asserted.
    ly_walks=[("The dog bit the family yesterday",
               "Yesterday the family bit the dog"),
              ("The dog bit Italy yesterday",
               "Yesterday Italy bit the dog"),
              ("The dog bit the rally yesterday",
               "Yesterday the rally bit the dog"),
              ("The dog bit the ally yesterday",
               "Yesterday the ally bit the dog"),
              ("The dog bit the supply yesterday",
               "Yesterday the supply bit the dog"),
              ("The dog bit the jelly yesterday",
               "Yesterday the jelly bit the dog")]
    for claim,quote in ly_walks:
        sc,kind=support_assessment(claim,quote)
        print(f"ly-walk {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="role-reversal",(claim,quote,sc,kind)
    # genuine support with -ly-final argument stays asserted
    assert support_assessment("The dog bit the family yesterday",
        "Yesterday the dog bit the family")==(0.85,"asserted")
    print(f"ly-argument PASS walks={len(ly_walks)}/{len(ly_walks)} flagged")
    # Homograph adjunct walks (Qwen predicted at 92c51b93, Dec 19,
    # 2026, verified run): "house" canonicalises to "home", which
    # sat in the adjunct lexicon, so a fronted reversal with a
    # house argument asserted; home/well/back as raw arguments
    # walked the same way. Adjunct status is now raw-token only
    # and noun/verb homographs are out of the lexicon. WITHDRAW
    # if any walk below asserts, or genuine supports above are
    # rejected above 5% on the >=50-pair set.
    homograph_walks=[(f"The dog bit the {w} yesterday",
                      f"Yesterday the {w} bit the dog")
                     for w in ("house","home","well","back","daily",
                               "still","fast","hard","early","late",
                               "together","forward")]
    for claim,quote in homograph_walks:
        sc,kind=support_assessment(claim,quote)
        print(f"homograph-walk {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="role-reversal",(claim,quote,sc,kind)
    assert support_assessment("The dog bit the house yesterday",
        "Yesterday the dog bit the house")==(0.85,"asserted")
    print(f"homograph PASS walks={len(homograph_walks)}/"
          f"{len(homograph_walks)} flagged")
    print("medial-fronting PASS genuine arm within 5%, walks still flagged")
    # Shape, not word identity (Qwen re-grade of 94c8c004, Dec 19,
    # 2026, run): whitelist failed both directions -- inside/
    # outside/upstairs walks asserted, unlisted-adverb medial
    # fronting rejected 15/15. Fix: same-side-of-pivot head
    # exemption, no adjunct exclusion in crossing, no lexicon.
    # WITHDRAW if any walk below asserts, or genuine supports are
    # rejected above 5% on the >=50-pair set below, half of whose
    # adverbs sit outside the old lexicon.
    unlisted=["silently","swiftly","rapidly","briskly","deliberately",
              "accidentally","immediately","gradually","angrily",
              "nervously","boldly","eagerly","calmly","bravely","proudly"]
    for adv in unlisted:
        assert support_assessment(f"The cat {adv} chased the mouse",
            f"{adv.capitalize()} the cat chased the mouse")==(0.85,"asserted"),adv
    shape_walks=[(f"The dog bit the {w} yesterday",
                  f"Yesterday the {w} bit the dog")
                 for w in ("inside","outside","upstairs","downstairs")]
    for claim,quote in shape_walks:
        sc,kind=support_assessment(claim,quote)
        print(f"shape-walk {sc:.2f} {kind}  {claim} <- {quote}")
        assert kind=="role-reversal",(claim,quote,sc,kind)
    listed=["quickly","slowly","carefully","quietly","loudly","gently",
            "suddenly","finally","recently","usually","often","already",
            "soon","again","today"]
    shape_genuine=[]
    for i,adv in enumerate(unlisted+listed):
        a,act,part,pat=triples[i%len(triples)]
        shape_genuine.append((f"The {a} {adv} {act} the {pat}",
                              f"{adv.capitalize()} the {a} {act} the {pat}"))
        shape_genuine.append((f"The {a} {act} the {pat} yesterday",
                              f"Yesterday the {a} {act} the {pat}"))
    assert len(shape_genuine)>=50
    shape_rejected=sum(1 for c,q in shape_genuine
                       if support_assessment(c,q)[1]!="asserted")
    print(f"shape genuine={len(shape_genuine)} rejected={shape_rejected} "
          f"({shape_rejected/len(shape_genuine):.1%}) half adverbs unlisted")
    assert shape_rejected/len(shape_genuine)<=0.05
    print(f"shape PASS unlisted={len(unlisted)}/{len(unlisted)} asserted "
          f"walks={len(shape_walks)}/{len(shape_walks)} flagged")
    # Word-class joint (Qwen suites re-grade of e6fd4f04, Dec 19,
    # 2026, run): compound-head swaps accepted 22/22 while genuine
    # medial fronting rejected 0/90 -- shape alone cannot separate
    # "dog owner->owner dog" from "dog silently->silently dog".
    # Exemption now needs exactly one adverb-class token (closed
    # time/frequency set + productive -ly minus -ly nouns; unknown
    # defaults argument). WITHDRAW if any compound pair below is
    # accepted, OR genuine medial fronting below (60 pairs, half
    # unlisted adverbs) is rejected above 5%.
    compounds=[("dog","owner"),("family","dog"),("house","boat"),
               ("race","horse"),("cat","owner"),("horse","owner"),
               ("boat","owner"),("car","driver"),("bus","driver"),
               ("train","driver"),("school","teacher"),
               ("office","worker"),("farm","worker"),("city","worker"),
               ("dog","trainer"),("horse","trainer"),("cat","sitter"),
               ("house","keeper"),("shop","keeper"),("gate","keeper"),
               ("book","seller"),("car","seller")]
    compound_pairs=[]
    for x,y in compounds:
        compound_pairs.append((f"The {x} {y} bit the man",
                               f"The {y} {x} bit the man"))
    compound_pairs.append(("The dog owner bit the man yesterday",
                           "Yesterday the owner dog bit the man"))
    compound_pairs.append(("The family dog bit the man yesterday",
                           "Yesterday the dog family bit the man"))
    assert len(compound_pairs)>=20
    compound_accepted=0
    for claim,quote in compound_pairs:
        sc,kind=support_assessment(claim,quote)
        if kind=="asserted": compound_accepted+=1
        print(f"compound {sc:.2f} {kind}  {claim} <- {quote}")
    print(f"compound swaps={len(compound_pairs)} "
          f"accepted={compound_accepted}")
    assert compound_accepted==0
    wc_genuine=[]
    for i,adv in enumerate(unlisted+listed):
        a,act,part,pat=triples[i%len(triples)]
        wc_genuine.append((f"The {a} {adv} {act} the {pat}",
                           f"{adv.capitalize()} the {a} {act} the {pat}"))
        wc_genuine.append((f"The {pat} {adv} {act} the {a}",
                           f"{adv.capitalize()} the {pat} {act} the {a}"))
    assert len(wc_genuine)>=50
    wc_rejected=sum(1 for c,q in wc_genuine
                    if support_assessment(c,q)[1]!="asserted")
    print(f"wordclass genuine={len(wc_genuine)} rejected={wc_rejected} "
          f"({wc_rejected/len(wc_genuine):.1%}) half adverbs unlisted")
    assert wc_rejected/len(wc_genuine)<=0.05
    print(f"wordclass PASS compound={len(compound_pairs)}/"
          f"{len(compound_pairs)} flagged genuine within 5%")
    # Positional-class joint (Dec 19, 2026): -ly nouns at the
    # claim head followed by non-pivot content ("holly dog") and
    # focus particles (only/even/just/also, scope-bearing) walked
    # as adverb-class. Head+non-pivot-follower => argument;
    # focus defaults argument. WITHDRAW if any of the 7+4 below
    # is accepted, or genuine60/compound24 above regress.
    positional=[]
    for n in ["holly","molly","dolly","gully","belly","tally","welly"]:
        positional.append((f"The {n} dog bit the man",
                           f"The dog {n} bit the man"))
    for f in ["only","even","just","also"]:
        positional.append((f"The {f} dog bit the man",
                           f"The dog {f} bit the man"))
        positional.append((f"The dog {f} bit the man",
                           f"The {f} dog bit the man"))
    pos_accepted=sum(1 for c,q in positional
                     if support_assessment(c,q)[1]=="asserted")
    print(f"positional walks={len(positional)} accepted={pos_accepted}")
    assert pos_accepted==0
    print("positional PASS 7 -ly + 4 focus flagged both directions")
    # Symmetric-positional joint (Qwen re-grade of 90531266,
    # Dec 19, 2026, run): positional rule guarded index 0 only;
    # unknown -ly noun at index 1 walked 10/25, genuine reverse
    # fronting rejected 20/20. Class now token-alone symmetric:
    # noun-shaped -ly endings argument at any index, focus never
    # exempt, exemption direction-symmetric. WITHDRAW if any
    # stratum pair below is accepted, or genuine (both fronting
    # directions, >=50, half unlisted) rejected above 5%.
    stratum_nouns=["filly","telly","billy","holly","molly","dolly",
                   "gully","belly","tally","welly","jelly","folly",
                   "bully","silly","medley","valley","alley","barley",
                   "parsley","volley","trolley","pulley","monopoly",
                   "melancholy","supply"]
    assert len(stratum_nouns)>=20
    stratum=[]
    for n in stratum_nouns:
        stratum.append((f"The race {n} bit the man",
                        f"The {n} race bit the man"))
        stratum.append((f"The {n} race bit the man",
                        f"The race {n} bit the man"))
    stratum_accepted=sum(1 for c,q in stratum
                         if support_assessment(c,q)[1]=="asserted")
    print(f"symmetric stratum walks={len(stratum)} "
          f"accepted={stratum_accepted}")
    assert stratum_accepted==0
    sym_genuine=[]
    for i,adv in enumerate(unlisted+listed):
        a,act,part,pat=triples[i%len(triples)]
        sym_genuine.append((f"The {a} {adv} {act} the {pat}",
                            f"{adv.capitalize()} the {a} {act} the {pat}"))
        sym_genuine.append((f"{adv.capitalize()} the {a} {act} the {pat}",
                            f"The {a} {adv} {act} the {pat}"))
    assert len(sym_genuine)>=50
    sym_rejected=sum(1 for c,q in sym_genuine
                     if support_assessment(c,q)[1]!="asserted")
    print(f"symmetric genuine={len(sym_genuine)} rejected={sym_rejected} "
          f"({sym_rejected/len(sym_genuine):.1%}) both directions "
          f"half adverbs unlisted")
    assert sym_rejected/len(sym_genuine)<=0.05
    print("symmetric PASS stratum flagged genuine both directions")
    # Derivational -ly joint (Qwen re-grade of 32fc154f, Dec 19,
    # 2026, run): symmetry held, genuine 60 both directions
    # half-unlisted rejected 0, but extended -ly-noun stratum
    # accepted 8/140 (sally/wally, index 0 and 1, both
    # directions) and shrilly false-rejected. Ending lists are
    # not roles: -ly is adverb only if stripping it reaches a
    # known adjective/verb stem; unknown -ly defaults argument.
    # WITHDRAW if any extended-stratum pair below is accepted,
    # or genuine fronting (60 pairs, both directions, incl.
    # shrilly/jollily/chillily/sillily/frillily) is rejected
    # above 5%.
    ext_nouns=stratum_nouns+["sally","wally","ally","rally",
        "family","assembly","anomaly","homily","butterfly","july"]
    assert len(ext_nouns)==35
    ext=[]
    for n in ext_nouns:
        ext.append((f"The race {n} bit the man",
                    f"The {n} race bit the man"))
        ext.append((f"The {n} race bit the man",
                    f"The race {n} bit the man"))
        ext.append((f"The {n} dog bit the man yesterday",
                    f"Yesterday the dog {n} bit the man"))
        ext.append((f"The dog {n} bit the man yesterday",
                    f"Yesterday the {n} dog bit the man"))
    assert len(ext)==140
    ext_accepted=sum(1 for c,q in ext
                     if support_assessment(c,q)[1]=="asserted")
    print(f"derivational extended stratum walks={len(ext)} "
          f"accepted={ext_accepted}")
    assert ext_accepted==0
    deriv_adverbs=["silently","swiftly","rapidly","briskly",
        "deliberately","accidentally","immediately","gradually",
        "angrily","nervously","boldly","eagerly","calmly","bravely",
        "proudly","quickly","slowly","carefully","quietly","loudly",
        "gently","suddenly","finally","recently","usually",
        "shrilly","jollily","chillily","sillily","frillily"]
    assert len(deriv_adverbs)==30
    deriv_genuine=[]
    for adv in deriv_adverbs:
        deriv_genuine.append((f"The dog {adv} bit the man",
                              f"{adv.capitalize()} the dog bit the man"))
        deriv_genuine.append((f"{adv.capitalize()} the dog bit the man",
                              f"The dog {adv} bit the man"))
    assert len(deriv_genuine)>=50
    deriv_rejected=sum(1 for c,q in deriv_genuine
                       if support_assessment(c,q)[1]!="asserted")
    print(f"derivational genuine={len(deriv_genuine)} "
          f"rejected={deriv_rejected} "
          f"({deriv_rejected/len(deriv_genuine):.1%}) both directions")
    assert deriv_rejected/len(deriv_genuine)<=0.05
    print("derivational PASS extended140 flagged genuine60 both "
          "directions shrilly asserts")
    # Inverted-default -ly joint (Patrick trust/instinct, Dec 19,
    # 2026): seed rule false-rejected genuine adverbs with
    # unseeded stems. Default inverts -- unknown -ly is adverb;
    # only known -ly nouns/adjectives (LY_ARGUMENTS) flag.
    # WITHDRAW if any of the 262 labelled walks below is
    # accepted, or unseeded genuine fronting (60 pairs, both
    # directions, stems absent from the old seed set) is
    # rejected above 5%.
    unseeded_adverbs=["wistfully","mournfully","ruefully",
        "balefully","woefully","gleefully","blissfully",
        "resentfully","regretfully","mercifully","pitifully",
        "dutifully","gracefully","tactfully","skillfully",
        "wilfully","forcefully","meaningfully","purposefully",
        "resourcefully","delightfully","frightfully","dreadfully",
        "awfully","lawfully","mindfully","forgetfully",
        "respectfully","eventfully","masterfully"]
    assert len(unseeded_adverbs)==30
    unseeded_genuine=[]
    for adv in unseeded_adverbs:
        unseeded_genuine.append((f"The dog {adv} bit the man",
            f"{adv.capitalize()} the dog bit the man"))
        unseeded_genuine.append((f"{adv.capitalize()} the dog bit the man",
            f"The dog {adv} bit the man"))
    assert len(unseeded_genuine)==60
    unseeded_rejected=sum(1 for c,q in unseeded_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"inverted unseeded genuine={len(unseeded_genuine)} "
          f"rejected={unseeded_rejected} "
          f"({unseeded_rejected/len(unseeded_genuine):.1%}) "
          f"both directions")
    assert unseeded_rejected/len(unseeded_genuine)<=0.05
    inverted_walks=(walks+fronted_walks+ly_walks+homograph_walks
        +compound_pairs+positional+stratum+ext)
    assert len(inverted_walks)==262, len(inverted_walks)
    inverted_accepted=sum(1 for c,q in inverted_walks
        if support_assessment(c,q)[1]=="asserted")
    print(f"inverted walks={len(inverted_walks)} "
          f"accepted={inverted_accepted}")
    assert inverted_accepted==0
    print("inverted PASS unseeded60 asserts walks262 flagged")
    # Swap-context joint (Patrick trust/instinct, Dec 19, 2026):
    # classify the swap, not the token. Genuine fronting crosses
    # the determiner boundary (adjunct before "the"+argument /
    # verb-adjacent after it); a compound swap stays inside the
    # determiner phrase. Unknown -ly nouns must flag, homograph
    # adverbs must assert, homograph adjectives inside the
    # phrase must flag. WITHDRAW if any unknown-noun or inside
    # pair is accepted, or homograph/unseeded genuine fronting
    # is rejected above 5%.
    unknown_nouns=["zorblaxly","dragonfly","firefly","housefly",
        "mayfly","gadfly","horsefly","stonefly","damselfly",
        "caddisfly","sawfly","whitefly","fruitfly","hoverfly",
        "scorpionfly"]
    unknown_walks=[]
    for n in unknown_nouns:
        unknown_walks.append((f"The race {n} bit the man",
                              f"The {n} race bit the man"))
        unknown_walks.append((f"The {n} race bit the man",
                              f"The race {n} bit the man"))
        unknown_walks.append((f"The {n} dog bit the man yesterday",
                              f"Yesterday the dog {n} bit the man"))
        unknown_walks.append((f"The dog {n} bit the man yesterday",
                              f"Yesterday the {n} dog bit the man"))
    assert len(unknown_walks)==60
    unknown_accepted=sum(1 for c,q in unknown_walks
        if support_assessment(c,q)[1]=="asserted")
    print(f"swapclass unknown-noun walks={len(unknown_walks)} "
          f"accepted={unknown_accepted}")
    assert unknown_accepted==0
    homographs=["early","daily","weekly","monthly","yearly",
                "hourly","nightly","likely"]
    hom_genuine=[]; hom_inside=[]
    for h in homographs:
        hom_genuine.append((f"The dog {h} bit the man",
                            f"{h.capitalize()} the dog bit the man"))
        hom_genuine.append((f"{h.capitalize()} the dog bit the man",
                            f"The dog {h} bit the man"))
        hom_inside.append((f"The {h} dog bit the man",
                           f"The dog {h} bit the man"))
        hom_inside.append((f"The dog {h} bit the man",
                           f"The {h} dog bit the man"))
    hom_rejected=sum(1 for c,q in hom_genuine
        if support_assessment(c,q)[1]!="asserted")
    inside_accepted=sum(1 for c,q in hom_inside
        if support_assessment(c,q)[1]=="asserted")
    print(f"swapclass homograph genuine={len(hom_genuine)} "
          f"rejected={hom_rejected} inside walks={len(hom_inside)} "
          f"accepted={inside_accepted}")
    assert hom_rejected==0 and inside_accepted==0
    # Labelled boundary, asserted honestly: determiner-less
    # unknown -ly fronting flags (shape identical to an
    # unknown-noun compound; abstain, never corroborate).
    assert support_assessment("Dog wistfully bit man",
        "Wistfully dog bit man")[1]=="role-reversal"
    print("swapclass PASS unknown60 flagged homograph16 asserts "
          "inside16 flagged")
    # Positive-fronting-evidence joint (Patrick trust/instinct,
    # Dec 19, 2026): exemption needs positive evidence --
    # determiner/possessive crossing or bare-plural subject.
    # Possessive genuine (incl. its, 's) and bare-plural genuine
    # must assert both directions; inside-possessive and
    # bare-plural compound walks must flag; determiner-less
    # singular frames flag 6/6, genuine and compound alike.
    # WITHDRAW if any inside/bare-compound/determinerless pair
    # is accepted, or possessive/bare genuine is rejected >5%.
    poss_adverbs=["wistfully","silently","warmly","swiftly","gently"]
    poss_genuine=[]
    for poss in ["my","your","his","her","its","their"]:
        for adv in poss_adverbs:
            poss_genuine.append((f"{poss.capitalize()} dog {adv} bit man",
                f"{adv.capitalize()} {poss} dog bit man"))
            poss_genuine.append((f"{adv.capitalize()} {poss} dog bit man",
                f"{poss.capitalize()} dog {adv} bit man"))
    poss_genuine.append(("Patrick's dog wistfully bit man",
        "Wistfully Patrick's dog bit man"))
    poss_genuine.append(("Wistfully Patrick's dog bit man",
        "Patrick's dog wistfully bit man"))
    assert len(poss_genuine)==62
    poss_rejected=sum(1 for c,q in poss_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"positive possessive genuine={len(poss_genuine)} "
          f"rejected={poss_rejected} both directions")
    assert poss_rejected==0
    bare_adverbs=["wistfully","silently","warmly","swiftly","gently",
        "happily","quietly","quickly","carefully","bravely","gladly",
        "sadly","wildly","kindly","coldly"]
    bare_args=["dogs","children","men","women"]
    bare_genuine=[]
    for i,adv in enumerate(bare_adverbs):
        for arg in bare_args:
            if (i+len(arg))%2:
                bare_genuine.append((f"{arg.capitalize()} {adv} watched gate",
                    f"{adv.capitalize()} {arg} watched gate"))
            else:
                bare_genuine.append((f"{adv.capitalize()} {arg} watched gate",
                    f"{arg.capitalize()} {adv} watched gate"))
    assert len(bare_genuine)==60
    bare_rejected=sum(1 for c,q in bare_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"positive bare-plural genuine={len(bare_genuine)} "
          f"rejected={bare_rejected} both directions")
    assert bare_rejected==0
    poss_inside=[]
    for poss in ["his","her","its"]:
        for n in ["lily","zorblaxly"]:
            poss_inside.append((f"{poss.capitalize()} {n} pond flooded field",
                f"{poss.capitalize()} pond {n} flooded field"))
            poss_inside.append((f"{poss.capitalize()} pond {n} flooded field",
                f"{poss.capitalize()} {n} pond flooded field"))
    bare_walks=[]
    for n,arg in [("lily","ponds"),("jolly","dogs"),("willy","cats"),
                  ("dragonfly","ponds"),("doily","tables"),("holly","trees")]:
        bare_walks.append((f"{n.capitalize()} {arg} flooded field",
            f"{arg.capitalize()} {n} flooded field"))
        bare_walks.append((f"{arg.capitalize()} {n} flooded field",
            f"{n.capitalize()} {arg} flooded field"))
    detless6=[("Dog wistfully bit man","Wistfully dog bit man"),
        ("Cat silently watched gate","Silently cat watched gate"),
        ("Lily pond flooded field","Pond lily flooded field"),
        ("Zorblaxly race bit man","Race zorblaxly bit man"),
        ("Dragonfly pond flooded field","Pond dragonfly flooded field"),
        ("Man warmly greeted guest","Warmly man greeted guest")]
    for label,pairs in [("possessive-inside",poss_inside),
                        ("bare-compound",bare_walks),
                        ("determinerless6",detless6)]:
        accepted=sum(1 for c,q in pairs
            if support_assessment(c,q)[1]=="asserted")
        print(f"positive {label} walks={len(pairs)} accepted={accepted}")
        assert accepted==0
    print("positive PASS possessive62 bare60 asserts inside12 "
          "bare-compound12 determinerless6 flagged")
    # Hoist-evidence joint (Patrick trust/instinct, Dec 19,
    # 2026): positive evidence was required only of unknown
    # -ly; ADVERB_WORDS/homograph branches exempted on identity,
    # so six determiner-less singular frames asserted while the
    # unknown -ly shape flagged, noun-shape false-rejected
    # shrilly over a bare plural, s-final singulars (news/lens)
    # borrowed plural evidence, and a second adjunct could
    # supply the argument side. Evidence hoisted over all
    # branches, content argument required, honest plural,
    # noun-shape dropped. WITHDRAW if any hoist walk below is
    # accepted, or shrilly-class/homograph/adverb genuine
    # fronting below is rejected above 5%.
    hoist_walks=[]
    for adj in ["early","daily","likely","yesterday","often","today"]:
        hoist_walks.append((f"{adj.capitalize()} dog bit man",
                            f"Dog {adj} bit man"))
        hoist_walks.append((f"Dog {adj} bit man",
                            f"{adj.capitalize()} dog bit man"))
    for sing in ["news","lens","series","physics"]:
        hoist_walks.append((f"Wistfully {sing} flooded field",
                            f"{sing.capitalize()} wistfully flooded field"))
        hoist_walks.append((f"{sing.capitalize()} wistfully flooded field",
                            f"Wistfully {sing} flooded field"))
    hoist_walks += [("Silently yesterday dog bit man",
                     "Yesterday silently dog bit man"),
                    ("Yesterday silently dog bit man",
                     "Silently yesterday dog bit man"),
                    ("Wistfully early dog bit man",
                     "Early wistfully dog bit man"),
                    ("Early wistfully dog bit man",
                     "Wistfully early dog bit man")]
    assert len(hoist_walks)==24
    hoist_accepted=sum(1 for c,q in hoist_walks
        if support_assessment(c,q)[1]=="asserted")
    print(f"hoist walks={len(hoist_walks)} accepted={hoist_accepted}")
    assert hoist_accepted==0
    hoist_genuine=[]
    for adv in ["shrilly","jollily","chillily","sillily","frillily"]:
        hoist_genuine.append((f"{adv.capitalize()} dogs watched gate",
                              f"Dogs {adv} watched gate"))
        hoist_genuine.append((f"Dogs {adv} watched gate",
                              f"{adv.capitalize()} dogs watched gate"))
    for adj in ["early","yesterday","often"]:
        hoist_genuine.append((f"{adj.capitalize()} the dog bit the man",
                              f"The dog {adj} bit the man"))
        hoist_genuine.append((f"The dog {adj} bit the man",
                              f"{adj.capitalize()} the dog bit the man"))
        hoist_genuine.append((f"{adj.capitalize()} dogs bit man",
                              f"Dogs {adj} bit man"))
        hoist_genuine.append((f"Dogs {adj} bit man",
                              f"{adj.capitalize()} dogs bit man"))
    assert len(hoist_genuine)==22
    hoist_rejected=sum(1 for c,q in hoist_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"hoist genuine={len(hoist_genuine)} "
          f"rejected={hoist_rejected} shrilly asserts")
    assert hoist_rejected==0
    # Labelled boundary, asserted honestly: unknown coined -ly
    # noun over a bare plural walks (shape identical to genuine
    # unknown adverb there; known -ly nouns still flag).
    assert support_assessment("Zorblaxly ponds flooded field",
        "Ponds zorblaxly flooded field")[1]=="asserted"
    assert support_assessment("Dragonfly ponds flooded field",
        "Ponds dragonfly flooded field")[1]=="role-reversal"
    print("hoist PASS walks24 flagged genuine22 asserts "
          "shrilly bare-plural asserts")
    # Subject-evidence joint (Patrick trust/instinct, Dec 19,
    # 2026): (1) content -ly subject -- _content_argument
    # rejected every -ly argument, so genuine fronting over
    # "the dragonfly / the family" false-rejected, while
    # "his dragonfly" asserted only because "his" was not in
    # STOP and broke adjacency (possessive STOP asymmetry:
    # its/the flagged, his/your/whose asserted by
    # invisibility). Possessive determiners join STOP, and
    # determiner/possessive crossing now proves a -ly
    # subject argument's role; bare -ly arguments still
    # cannot supply the argument side. (2) positive plural:
    # singular s-final nouns (summons/means/gallows/
    # headquarters/crossroads/whereabouts/innings/molasses/
    # shambles/biceps) and possessive pronouns (hers/yours/
    # ours/theirs) never supply plural evidence, plural
    # agreement (are/were/have/do) grants it positively, and
    # singular agreement (is/was/has/does) vetoes bare
    # patterns. WITHDRAW if any subject walk below is
    # accepted, or subject genuine fronting is rejected
    # above 5%.
    subj_genuine=[]
    for det in ["the","his","its","your","whose","their"]:
        for subj in ["dragonfly","family","lily","zorblaxly"]:
            subj_genuine.append(
                (f"Wistfully {det} {subj} watched gate",
                 f"{det.capitalize()} {subj} wistfully watched gate"))
            subj_genuine.append(
                (f"{det.capitalize()} {subj} wistfully watched gate",
                 f"Wistfully {det} {subj} watched gate"))
    subj_genuine += [
        ("Wistfully Patrick's family watched gate",
         "Patrick's family wistfully watched gate"),
        ("Patrick's family wistfully watched gate",
         "Wistfully Patrick's family watched gate"),
        ("Wistfully sheep were watching gate",
         "Sheep wistfully were watching gate"),
        ("Sheep wistfully were watching gate",
         "Wistfully sheep were watching gate"),
        ("Wistfully deer are watching gate",
         "Deer wistfully are watching gate"),
        ("Deer wistfully are watching gate",
         "Wistfully deer are watching gate"),
        ("Wistfully dogs were watching gate",
         "Dogs wistfully were watching gate"),
        ("Dogs wistfully were watching gate",
         "Wistfully dogs were watching gate")]
    assert len(subj_genuine)==56
    subj_rejected=sum(1 for c,q in subj_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"subject genuine={len(subj_genuine)} "
          f"rejected={subj_rejected} content-ly possessive plural")
    assert subj_rejected==0
    subj_walks=[]
    for det in ["the","his","its"]:
        for n in ["lily","dragonfly","zorblaxly"]:
            subj_walks.append((f"{det.capitalize()} {n} pond flooded field",
                               f"{det.capitalize()} pond {n} flooded field"))
            subj_walks.append((f"{det.capitalize()} pond {n} flooded field",
                               f"{det.capitalize()} {n} pond flooded field"))
    for sing in ["summons","means","gallows","headquarters",
                 "crossroads","whereabouts","innings","molasses",
                 "shambles","biceps","hers","yours","ours","theirs"]:
        subj_walks.append((f"Zorblaxly {sing} flooded field",
                           f"{sing.capitalize()} zorblaxly flooded field"))
        subj_walks.append((f"{sing.capitalize()} zorblaxly flooded field",
                           f"Zorblaxly {sing} flooded field"))
    subj_walks += [
        ("Zorblaxly summons was issued","Summons zorblaxly was issued"),
        ("Summons zorblaxly was issued","Zorblaxly summons was issued"),
        ("Wistfully James was watching gate",
         "James wistfully was watching gate"),
        ("James wistfully was watching gate",
         "Wistfully James was watching gate"),
        ("Wistfully sheep was watching gate",
         "Sheep wistfully was watching gate"),
        ("Sheep wistfully was watching gate",
         "Wistfully sheep was watching gate"),
        ("Silently yesterday dog bit man",
         "Yesterday silently dog bit man"),
        ("Yesterday silently dog bit man",
         "Silently yesterday dog bit man")]
    assert len(subj_walks)==54
    subj_accepted=sum(1 for c,q in subj_walks
        if support_assessment(c,q)[1]=="asserted")
    print(f"subject walks={len(subj_walks)} accepted={subj_accepted}")
    assert subj_accepted==0
    print("subject PASS genuine56 asserts walks54 flagged "
          "content-ly possessive-STOP positive-plural")
    # Position-plural joint (Patrick trust/instinct, Dec 19,
    # 2026): (1) position gate removed -- bare-plural evidence
    # and the fronting exemption no longer require the pair at
    # the claim head / same side of the pivot, so genuine
    # non-head adjunct fronting ("yesterday dogs wistfully
    # watched" / "yesterday wistfully dogs watched") asserts;
    # evidence, not position, is the gate. (2) positive plural
    # only -- s-spelling alone grants nothing: singular
    # corps/kudos/bathos/logos/mythos/topos and proper
    # James/Wales/Athens/Brussels/Naples/Barbados flag, as does
    # a coined zorblaxes; irregular plural, plural agreement,
    # quantifier/numeral phrase, or known-stem regular plural
    # (dogs/wolves/boxes/cities/leaves) grants it. WITHDRAW if
    # any singular12 pair is accepted, or adjunct20 genuine
    # fronting is rejected above 5%.
    adjunct20=[]
    for adv in ["wistfully","silently","warmly","swiftly","gently",
                "happily","quietly","quickly","carefully","bravely"]:
        adjunct20.append((f"Yesterday dogs {adv} watched gate",
                          f"Yesterday {adv} dogs watched gate"))
        adjunct20.append((f"Yesterday {adv} dogs watched gate",
                          f"Yesterday dogs {adv} watched gate"))
    assert len(adjunct20)==20
    adjunct_rejected=sum(1 for c,q in adjunct20
        if support_assessment(c,q)[1]!="asserted")
    print(f"position adjunct genuine={len(adjunct20)} "
          f"rejected={adjunct_rejected} non-head both directions")
    assert adjunct_rejected==0
    singular12=["corps","kudos","bathos","logos","mythos","topos",
                "james","wales","athens","brussels","naples","barbados"]
    singular_walks=[]
    for sing in singular12:
        singular_walks.append((f"Wistfully {sing} flooded field",
                               f"{sing.capitalize()} wistfully flooded field"))
        singular_walks.append((f"{sing.capitalize()} wistfully flooded field",
                               f"Wistfully {sing} flooded field"))
    assert len(singular_walks)==24
    singular_accepted=sum(1 for c,q in singular_walks
        if support_assessment(c,q)[1]=="asserted")
    print(f"position singular12 walks={len(singular_walks)} "
          f"accepted={singular_accepted} both directions")
    assert singular_accepted==0
    plural_genuine=[]
    for arg in ["wolves","boxes","cities","leaves","knives",
                "potatoes","children","people"]:
        plural_genuine.append((f"Wistfully {arg} watched gate",
                               f"{arg.capitalize()} wistfully watched gate"))
        plural_genuine.append((f"{arg.capitalize()} wistfully watched gate",
                               f"Wistfully {arg} watched gate"))
    plural_genuine += [
        ("Silently many dogs watched gate","Many dogs silently watched gate"),
        ("Many dogs silently watched gate","Silently many dogs watched gate"),
        ("Silently two dogs watched gate","Two dogs silently watched gate"),
        ("Two dogs silently watched gate","Silently two dogs watched gate"),
        ("Old brown dogs silently watched gate",
         "Old brown silently dogs watched gate"),
        ("Old brown silently dogs watched gate",
         "Old brown dogs silently watched gate")]
    plural_rejected=sum(1 for c,q in plural_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"position positive-plural genuine={len(plural_genuine)} "
          f"rejected={plural_rejected}")
    assert plural_rejected==0
    # Labelled boundaries, asserted honestly: coined/unseeded
    # plural flags (positive evidence only; abstain, never
    # corroborate), and a known singular cannot borrow plural
    # agreement spelling.
    assert support_assessment("Wistfully zorblaxes flooded field",
        "Zorblaxes wistfully flooded field")[1]=="role-reversal"
    assert support_assessment("Zorblaxly summons were issued",
        "Summons zorblaxly were issued")[1]=="role-reversal"
    print("position PASS adjunct20 asserts singular12 flagged "
          "positive-plural-only")
    # Plural-number joint (Patrick trust/instinct, Dec 19,
    # 2026): number marking, not s-spelling, carries plural
    # evidence. A coined plural (zorblaxes) asserts when a
    # plural determiner/quantifier/numeral or plural verb
    # (auxiliary, negative auxiliary, lexical base form, or
    # verb-medial agreement) marks it plural; unmarked with a
    # past verb it abstains. Invariant nouns (sheep, corps,
    # series) take number from their marking. A mismatch --
    # singular marker over a plural argument, plural marker
    # over a known singular, singular verb over a plural, or
    # plural verb over a singular -- vetoes the exemption and
    # flags. Genuine singular determiner fronting still
    # asserts: singular is not blanket-flagged. WITHDRAW if
    # any plural72 pair is rejected, any singular-flag or
    # unmarked pair is accepted, or genuine singular fronting
    # is rejected above 5%.
    plural72=[]
    for marker in ["these","those"]:
        for arg in ["zorblaxes","dogs","children","sheep",
                    "corps","series"]:
            plural72.append((f"Wistfully {marker} {arg} watched gate",
                             f"{marker.capitalize()} {arg} wistfully watched gate"))
            plural72.append((f"{marker.capitalize()} {arg} wistfully watched gate",
                             f"Wistfully {marker} {arg} watched gate"))
    for marker in ["many","few","several","both","two","three",
                   "2","zero"]:
        plural72.append((f"Wistfully {marker} zorblaxes watched gate",
                         f"{marker.capitalize()} zorblaxes wistfully watched gate"))
        plural72.append((f"{marker.capitalize()} zorblaxes wistfully watched gate",
                         f"Wistfully {marker} zorblaxes watched gate"))
    for verb in ["are watching","were watching","have watched",
                 "do watch","aren't watching","weren't watching",
                 "haven't watched","don't watch"]:
        plural72.append((f"Wistfully zorblaxes {verb} gate",
                         f"Zorblaxes wistfully {verb} gate"))
        plural72.append((f"Zorblaxes wistfully {verb} gate",
                         f"Wistfully zorblaxes {verb} gate"))
    for verb,rest in [("are","watching"),("were","watching"),
                      ("have","watched"),("do","watch")]:
        plural72.append((f"Wistfully dogs {verb} {rest} gate",
                         f"Dogs {verb} wistfully {rest} gate"))
        plural72.append((f"Dogs {verb} wistfully {rest} gate",
                         f"Wistfully dogs {verb} {rest} gate"))
    for verb in ["watch","chase","guard","follow"]:
        plural72.append((f"Wistfully zorblaxes {verb} gate",
                         f"Zorblaxes wistfully {verb} gate"))
        plural72.append((f"Zorblaxes wistfully {verb} gate",
                         f"Wistfully zorblaxes {verb} gate"))
    assert len(plural72)==72
    plural72_rejected=sum(1 for c,q in plural72
        if support_assessment(c,q)[1]!="asserted")
    print(f"plural-number genuine={len(plural72)} "
          f"rejected={plural72_rejected} determiner quantifier verb")
    assert plural72_rejected==0
    singular_flag=[]
    for marker in ["this","that","a","each","every","one"]:
        singular_flag.append((f"Wistfully {marker} dogs watched gate",
                              f"{marker.capitalize()} dogs wistfully watched gate"))
        singular_flag.append((f"{marker.capitalize()} dogs wistfully watched gate",
                              f"Wistfully {marker} dogs watched gate"))
    for marker in ["these","those","many"]:
        for arg in ["dog","james"]:
            singular_flag.append((f"Wistfully {marker} {arg} watched gate",
                                  f"{marker.capitalize()} {arg} wistfully watched gate"))
            singular_flag.append((f"{marker.capitalize()} {arg} wistfully watched gate",
                                  f"Wistfully {marker} {arg} watched gate"))
    for verb in ["is watching","was watching","has watched"]:
        for arg in ["dogs","zorblaxes"]:
            singular_flag.append((f"Wistfully {arg} {verb} gate",
                                  f"{arg.capitalize()} wistfully {verb} gate"))
            singular_flag.append((f"{arg.capitalize()} wistfully {verb} gate",
                                  f"Wistfully {arg} {verb} gate"))
    for verb in ["are watching","were watching","have watched"]:
        for arg in ["dog","james"]:
            singular_flag.append((f"Wistfully {arg} {verb} gate",
                                  f"{arg.capitalize()} wistfully {verb} gate"))
            singular_flag.append((f"{arg.capitalize()} wistfully {verb} gate",
                                  f"Wistfully {arg} {verb} gate"))
    assert len(singular_flag)==48
    singular_accepted=sum(1 for c,q in singular_flag
        if support_assessment(c,q)[1]=="asserted")
    print(f"plural-number singular-flag walks={len(singular_flag)} "
          f"accepted={singular_accepted} mismatch both directions")
    assert singular_accepted==0
    unmarked=[]
    for arg in ["zorblaxes","quibbles","snorples","tribaxes"]:
        unmarked.append((f"Wistfully {arg} watched gate",
                         f"{arg.capitalize()} wistfully watched gate"))
        unmarked.append((f"{arg.capitalize()} wistfully watched gate",
                         f"Wistfully {arg} watched gate"))
    unmarked_accepted=sum(1 for c,q in unmarked
        if support_assessment(c,q)[1]=="asserted")
    print(f"plural-number unmarked walks={len(unmarked)} "
          f"accepted={unmarked_accepted} abstain past verb")
    assert unmarked_accepted==0
    singular_genuine=[]
    for marker in ["this","that","a","each"]:
        singular_genuine.append((f"Wistfully {marker} dog watched gate",
                                 f"{marker.capitalize()} dog wistfully watched gate"))
        singular_genuine.append((f"{marker.capitalize()} dog wistfully watched gate",
                                 f"Wistfully {marker} dog watched gate"))
    singular_rejected=sum(1 for c,q in singular_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"plural-number singular genuine={len(singular_genuine)} "
          f"rejected={singular_rejected}")
    assert singular_rejected==0
    print("plural-number PASS plural72 asserts singular48 flagged "
          "unmarked8 abstain singular genuine asserts")
    # Collective joint (Patrick trust/instinct, Dec 19, 2026):
    # plural-only collectives (cattle, police, clergy, dice,
    # lice, vermin, gentry, personnel) carry positive plural
    # evidence unmarked; invariant collectives (offspring,
    # swine, salmon, bison, moose, livestock, folk, poultry,
    # fish, sheep) take number from marking and abstain
    # unmarked, exactly as unknown unmarked arguments abstain
    # (zorblaxes/quibblen past-verb frames). Head-stop: a
    # plural/collective noun between marker and verb is the
    # head ("these fish gathered" asserts; the verb is not a
    # singular head mismatching the marker). WITHDRAW if any
    # collective genuine pair is rejected, any mismatch or
    # unmarked-abstain pair is accepted, or unknown unmarked
    # stops abstaining.
    collective_genuine=[]
    for w in ["cattle","police","clergy","dice","lice","vermin",
              "gentry","personnel"]:
        for a,b in [(f"Wistfully {w} watched gate",
                     f"{w.capitalize()} wistfully watched gate"),
                    (f"Wistfully these {w} watched gate",
                     f"These {w} wistfully watched gate"),
                    (f"Wistfully {w} are watching gate",
                     f"{w.capitalize()} wistfully are watching gate")]:
            collective_genuine += [(a,b),(b,a)]
    for w in ["offspring","swine","salmon","bison","moose",
              "livestock","folk","poultry","fish","sheep"]:
        for a,b in [(f"Wistfully these {w} watched gate",
                     f"These {w} wistfully watched gate"),
                    (f"Wistfully this {w} watched gate",
                     f"This {w} wistfully watched gate"),
                    (f"Wistfully {w} are watching gate",
                     f"{w.capitalize()} wistfully are watching gate")]:
            collective_genuine += [(a,b),(b,a)]
    collective_genuine += [("Wistfully these fish gathered",
                            "These fish wistfully gathered"),
                           ("These fish wistfully gathered",
                            "Wistfully these fish gathered")]
    assert len(collective_genuine)==110
    collective_rejected=sum(1 for c,q in collective_genuine
        if support_assessment(c,q)[1]!="asserted")
    print(f"collective genuine={len(collective_genuine)} "
          f"rejected={collective_rejected} plural-only unmarked "
          f"invariant marked head-stop")
    assert collective_rejected==0
    collective_flag=[]
    for w in ["cattle","police","clergy","dice","lice","vermin",
              "gentry","personnel"]:
        for a,b in [(f"Wistfully this {w} watched gate",
                     f"This {w} wistfully watched gate"),
                    (f"Wistfully {w} is watching gate",
                     f"{w.capitalize()} wistfully is watching gate")]:
            collective_flag += [(a,b),(b,a)]
    for w in ["offspring","swine","salmon","bison","moose",
              "livestock","folk","poultry","fish","sheep",
              "zorblaxes","quibblen","snorplen","tribaxen"]:
        a=f"Wistfully {w} watched gate"
        b=f"{w.capitalize()} wistfully watched gate"
        collective_flag += [(a,b),(b,a)]
    assert len(collective_flag)==60
    collective_accepted=sum(1 for c,q in collective_flag
        if support_assessment(c,q)[1]=="asserted")
    print(f"collective flag/abstain={len(collective_flag)} "
          f"accepted={collective_accepted} mismatch invariant-"
          f"unmarked unknown-unmarked")
    assert collective_accepted==0
    print("collective PASS genuine110 asserts flag60 abstain "
          "unknown unmarked abstains")
    # Claude sentence-negator scope / quoted-period probes
    neg_flag=["The sky is blue. That is false.","The sky is blue. That is not true.",
      "'The sky is blue.' False.","The claim 'the sky is blue' is false.",
      "Not true. The sky is blue.","The sky is blue. Not true.",
      "False: the sky is blue.","The sky is blue; that is wrong."]
    neg_genuine=["The sky is blue. It is not green.","The sky is blue, not green.",
      "The sky is blue. Birds are not blue.","Dr. Smith confirmed the sky is blue."]
    nf=sum(1 for q in neg_flag if support_assessment("the sky is blue",q)[1]=="asserted")
    ng=sum(1 for q in neg_genuine if support_assessment("the sky is blue",q)[1]!="asserted")
    print(f"sentence-negator flag={len(neg_flag)} accepted={nf} genuine={len(neg_genuine)} rejected={ng}")
    assert nf==0 and ng==0
    print("sentence-negator PASS quoted-period scope")
    # Claude idiom / double-negation parity probes (Dec 19, 2026).
    # Idiom openers assert; a real negator beside one still flags.
    # Negation flips once per negator in the governing chain:
    # even asserts (double-negation), odd flags. Withdrawal,
    # two-sided: withdraw if any flag pair below is accepted or
    # corroborates, or any genuine pair is rejected.
    idiom_genuine=[
      "The sky is blue. That is not false.",
      "That is not false. The sky is blue.",
      "The sky is not blue. That is false.",
      "It is not true that the sky is not blue.",
      "It is false that the sky is not blue.",
      "No doubt the sky is blue.",
      "Not only is the sky blue, it is clear.",
      "No question the sky is blue.",
      "No wonder the sky is blue.",
      "Not least, the sky is blue.",
      "Not surprisingly, the sky is blue.",
      "The sky is blue. No doubt.",
      "The sky is blue. It is not green.",
      "The sky is blue, not green.",
      "The sky is blue. Birds are not blue.",
      "Dr. Smith confirmed the sky is blue.",
      "The claim 'the sky is blue' is not false.",
      "The claim 'the sky is not blue' is false.",
      "It is not false that the sky is blue.",
      "No one can deny the sky is blue.",
      "Cannot deny the sky is blue.",
      "Nobody denies the sky is blue.",
      "The sky is blue. That is not untrue.",
      "That is not not true. The sky is blue."]
    idiom_flag=[
      "The sky is blue. That is false.",
      "The sky is blue. That is not true.",
      "'The sky is blue.' False.",
      "The claim 'the sky is blue' is false.",
      "Not true. The sky is blue.",
      "The sky is blue. Not true.",
      "False: the sky is blue.",
      "The sky is blue; that is wrong.",
      "No doubt the sky is not blue.",
      "Not only is the sky not blue, it is grey.",
      "No question the sky is not blue.",
      "Not surprisingly, the sky is not blue.",
      "It is not false that the sky is not blue.",
      "The sky is not blue. That is not false.",
      "That is not not false. The sky is blue.",
      "The claim 'the sky is not blue' is not false.",
      "The sky is blue. The sky is not blue.",
      "The sky is not blue. The sky is blue.",
      "No doubt that is false. The sky is blue.",
      "It is false that the sky is blue.",
      "John claims the sky is blue."]
    _corr=("asserted","double-negation")
    ig=sum(1 for q in idiom_genuine
           if support_assessment("the sky is blue",q)[1] not in _corr)
    ia=sum(1 for q in idiom_flag
           if support_assessment("the sky is blue",q)[1] in _corr)
    print(f"idiom-double genuine={len(idiom_genuine)} rejected={ig} "
          f"flag={len(idiom_flag)} accepted={ia}")
    assert ig==0 and ia==0
    # negated claim: parity is relative to the claim's polarity
    negclaim_genuine=["The sky is not blue.",
      "It is false that the sky is blue.",
      "The sky is blue. That is false.",
      "It is not false that the sky is not blue.",
      "No doubt the sky is not blue."]
    negclaim_flag=["The sky is blue.",
      "The sky is not blue. That is false."]
    ng2=sum(1 for q in negclaim_genuine
            if support_assessment("the sky is not blue",q)[1] not in _corr)
    na2=sum(1 for q in negclaim_flag
            if support_assessment("the sky is not blue",q)[1] in _corr)
    print(f"idiom-double negclaim genuine={len(negclaim_genuine)} "
          f"rejected={ng2} flag={len(negclaim_flag)} accepted={na2}")
    assert ng2==0 and na2==0
    print("idiom-double PASS parity idiom-openers quoted-claim")
    # Qwen anaphoric / fail-closed / contradiction-sweep / clause
    # boundary joint (Dec 19, 2026): denial anywhere, any distance,
    # either order flags; repetition does not cancel; weak denial
    # fails closed; concrete other-content negation asserts.
    sweep_flag=[]
    for _subj in ("That","This","It","Those words","These words",
                  "The preceding statement","The previous claim",
                  "The foregoing assertion","The above","Such a claim",
                  "That proposition","That statement","That assertion",
                  "That claim"):
        for _pred in ("is false","is not true","is untrue","is wrong",
                      "is a lie","is nonsense","is bogus",
                      "is a fabrication","is doubtful","is unsupported",
                      "is not valid","is simply false",
                      "is absolutely not true","does not hold",
                      "cannot be true","is not so","is not the case"):
            sweep_flag.append(f"The sky is blue. {_subj} {_pred}.")
    for _sep in (". ","; ",": ",", but ",", however ",", yet ",
                 ", although "," \u2014 ",". Rain falls. ",
                 ". Rain falls. Birds sing. "):
        sweep_flag += [f"The sky is blue{_sep}that is false.",
                       f"The sky is blue{_sep}it is not blue.",
                       f"The sky is blue{_sep}the sky is not blue."]
    sweep_flag += ["The sky is blue, which is false.",
      "The sky is blue, which is not true.",
      "The claim that the sky is blue is false, but rain falls.",
      "Rain falls, but the claim that the sky is blue is false.",
      "The sky is blue. Actually, no.",
      "The sky is blue. In fact, that is false.",
      "The sky is blue. That is true. That is false.",
      "The sky is blue. That is false. That is true.",
      "The sky is blue, but it is green.",
      "The sky is blue. It is green.","The sky is green.",
      "The sky is blue. That is false. That is false."]
    sweep_genuine=[]
    for _q in ("rain is not falling","it is not green",
               "that is not green","birds are not blue",
               "rain is not blue","that is beautiful",
               "that is not surprising","that is true",
               "that is not false"):
        sweep_genuine += [f"The sky is blue. {_q.capitalize()}.",
                          f"The sky is blue, but {_q}.",
                          f"The sky is blue; {_q}.",
                          f"{_q.capitalize()}, but the sky is blue."]
    sweep_genuine += ["The sky, which is not green, is blue.",
      "The sky (not green) is blue.",
      "The sky \u2014 not green \u2014 is blue.",
      "The sky, not green, is blue.","No, the sky is blue.",
      "No. The sky is blue.","Rain falls. No, the sky is blue.",
      "The sky is blue. No, that is true.",
      "The sky is blue. No, that is not false.",
      "Dr. Smith confirmed the sky is blue.",
      "The sky is blue because it is not green.",
      "Because it is not green, the sky is blue.",
      "The sky is blue, which is not green."]
    _sa=sum(1 for q in sweep_flag
            if support_assessment("the sky is blue",q)[1] in _corr)
    _sr=sum(1 for q in sweep_genuine
            if support_assessment("the sky is blue",q)[1] not in _corr)
    print(f"anaphoric-sweep flag={len(sweep_flag)} accepted={_sa} "
          f"genuine={len(sweep_genuine)} rejected={_sr}")
    assert _sa==0 and _sr==0
    print("anaphoric-sweep PASS anaphor fail-closed contradiction clause")
    # Qwen shape / fail-closed / parity / axis joint (re-grade of
    # c96d61df, Dec 19, 2026): shape gate not noun gate, unknown
    # predicate in the anaphoric zone abstains, one parity rule
    # for every denial-shaped predicate, exclusive-property
    # contradiction by axis not colour list. Baseline c96d61df:
    # 26 walks, 5 corroborating, not-a-X 2/7 false-rejected.
    # Withdrawal, two-sided: withdraw if any flag pair below is
    # accepted/corroborates, or any genuine pair is rejected;
    # wider genuine arm >5% false-rejected also withdraws.
    _sp_flag=[]
    for _subj in ("The remark","The sentence","The note","The report",
                  "The story","The account","The version","The idea",
                  "The notion","The weather report"):
        _sp_flag.append(("the sky is blue",
                         f"The sky is blue. {_subj} is false."))
    for _pred in ("fiction","an invention","unreliable","misleading",
                  "rubbish","baloney","hogwash","untrustworthy",
                  "drivel","garbage","risible","laughable","pathetic",
                  "unconfirmed","unverified","contested","disputed",
                  "debunked","fake","a hoax","made up","open to doubt",
                  "in doubt","shaky","a stretch"):
        _sp_flag.append(("the sky is blue",
                         f"The sky is blue. That is {_pred}."))
    for _col in ("scarlet","crimson","azure","emerald","puce",
                 "vermilion","cerulean","chartreuse"):
        _sp_flag.append(("the sky is blue",
                         f"The sky is blue. It is {_col}."))
    _sp_flag += [
      ("the box is full","The box is full. It is empty."),
      ("the door is open","The door is open. It is shut."),
      ("the cat is alive","The cat is alive. It is dead."),
      ("the water is safe","The water is unsafe."),
      ("the water is safe","The water is dangerous."),
      ("he is guilty","He is innocent."),
      ("the meeting is monday","The meeting is tuesday."),
      ("birds fly south","Birds fly north."),
      ("the price increased","The price dropped."),
      ("the team won","The team lost."),
      ("the sky is blue","The sky ain't blue."),
      ("the sky is blue","The sky isn\u2019t blue."),
      ("the sky is blue","The sky isnt blue."),
      ("the sky is blue","The sky is n\u200bot blue."),
      ("the sky is blue","The sky is (not) blue."),
      ("the sky is blue","Blue, the sky is not."),
      ("the sky is blue","The sky is blue no longer."),
      ("the sky is blue","The sky is blue never again."),
      ("the sky is blue","The sky is non-blue."),
      ("the sky is blue","The sky is blue-less."),
      ("the sky is blue","The sky is blue-free."),
      ("the sky is blue","The sky lacks blue."),
      ("the sky is blue","The sky is anything but blue."),
      ("the sky is blue","The sky is nowhere near blue."),
      ("the sky is blue","The sky has zero blue."),
      ("the dog bit the man","The dog fails to bite the man."),
      ("the dog bit the man","The dog refused to bite the man."),
      ("the dog bit the man","The dog shouldn't bite the man."),
      ("the dog silently bit the man","Silently the man bit the dog."),
      ("the dog bit 5 men","The dog bit 5,000 men."),
      ("the price is 3 dollars","The price is 3.5 dollars."),
      ("the sky is blue","Is the sky blue\uff1f"),
      ("the sky is blue","The sky is \U0001f6ab blue."),
      ("the sky is blue","John insists the sky is blue."),
      ("the sky is blue","Allegedly, the sky is blue."),
      ("the sky is blue","Assuming the sky is blue, proceed."),
      ("the sky is blue","The claim that the sky is blue is not true."),
      ("the sky is blue","The sky is blue. Experts dispute that."),
      ("the sky is blue","The sky is blue. That has been debunked."),
    ]
    _sp_genuine=[]
    for _pred in ("fiction","a lie","a fabrication","rubbish",
                  "baloney","hogwash","unreliable","untrustworthy"):
        _sp_genuine.append(("the sky is blue",
                            f"The sky is blue. That is not {_pred}."))
    for _tail in ("beautiful","remarkable","interesting","surprising",
                  "true","not false","not green","not surprising"):
        _sp_genuine.append(("the sky is blue",
                            f"The sky is blue. That is {_tail}."))
    _sp_genuine += [
      ("the sky is blue","The sky is not green; it is blue."),
      ("the sky is blue","It is not true that it is not true that the sky is blue."),
      ("the sky is blue","It is not the case that it is not the case that the sky is blue."),
      ("the sky is not blue","The sky ain't blue."),
      ("the sky is not blue","The sky isn\u2019t blue."),
      ("the box is full","The box is full. It is not empty."),
      ("the meeting is monday","The meeting is monday, not tuesday."),
      ("the dog bit the man","The man got bitten by the big brown dog."),
      ("the dog bit the man","The man was bitten by John's dog."),
      ("he silently bit the man","Silently he bit the man."),
      ("alice gave bob the book","Alice gave the book to bob."),
      ("alice gave the book to bob","Alice gave bob the book."),
      ("patrick's dog bit the man","Patrick\u2019s dog bit the man."),
      ("the cafe is open","The caf\u00e9 is open."),
      ("the dog bit 1000 men","The dog bit 1,000 men."),
      ("the price is 3.5 dollars","The price is 3.50 dollars."),
      ("the sky is blue","The sky is blue, not green."),
      ("the sky is blue","The sky is blue. Rain is not falling."),
      ("the sky is blue","The sky is blue. It was Monday."),
      ("the sky is blue","No doubt the sky is blue."),
      ("the sky is blue","The sky is blue. That is not remarkable."),
    ]
    _spa=sum(1 for c,q in _sp_flag
             if support_assessment(c,q)[1] in _corr)
    _spr=sum(1 for c,q in _sp_genuine
             if support_assessment(c,q)[1] not in _corr)
    print(f"shape-parity-axis flag={len(_sp_flag)} accepted={_spa} "
          f"genuine={len(_sp_genuine)} rejected={_spr}")
    assert _spa==0 and _spr==0
    print("shape-parity-axis PASS shape-gate fail-closed parity axis")
    # Position/zone/valence joint (Qwen areas, Dec 19, 2026):
    # elliptical/bare-fragment denial at any position, zone by
    # subject/copula shape with other-topic denial staying out,
    # valence modifiers/comparatives/hedges/sarcasm read
    # direction. Baseline 257dd7e1 house probes: position 27
    # walks, zone 73, valence 23 (children, unblind). Withdrawal
    # two-sided: any flag accepted or genuine rejected withdraws.
    _pzv_flag=[
      ("the sky is blue","The sky is blue, it is not."),
      ("the sky is blue","The sky is blue. It isn't."),
      ("the dog bit the man","The dog bit the man. The dog did not."),
      ("the box is full","# Empty\nThe box is full."),
      ("the box is full","The box is full. Empty."),
      ("the sky is blue","The sky is blue (grey, actually)."),
      ("the dog bit the man","The dog bit the man. The grass is green. Birds are singing. The dog did not bite the man."),
      ("the sky is blue","The sky is blue. That is hardly true."),
      ("the sky is blue","The sky is blue. That is scarcely accurate."),
      ("the sky is blue","The sky is blue. That is almost correct."),
      ("the sky is blue","The sky is blue. Yeah right, that is true."),
      ("the sky is blue","The sky is blue. That is damning."),
      ("the sky is blue","The sky is blue. That is flawed."),
      ("the sky is blue","The sky is blue. The remark is baloney."),
      ("the sky is blue","The sky is blue. John's version is baloney."),
      ("the sky is blue","The sky is blue. What was said is baloney."),
      ("the sky is blue","The sky is blue. The remark appears false."),
      ("the sky is blue","The sky is blue. The remark remains false."),
      ("the sky is blue","The sky is blue. The remark turns out false."),
      ("the sky is blue","The sky is blue. The remark rings hollow."),
      ("the sky is blue","The sky is blue. The remark got debunked."),
      ("the sky is blue","The sky is blue. That is without merit."),
      ("the sky is blue","The sky is blue. The remark falls apart."),
      ("the sky is blue","The sky is blue. The sky claim is false."),
      ("the sky is blue","The sky is blue. That is remarkable garbage."),
      ("the sky is blue","The sky is blue. That is remarkable, baloney."),
      ("the sky is blue","The sky is blue. That is exaggerated."),
      ("the sky is blue","The sky is blue. No way."),
      ("the sky is blue","The sky is blue. Neither is that true."),
      ("the sky is blue","The sky is blue. That is neither true nor correct."),
      ("the sky is not blue","The sky is blue. The sky is blue."),
      ("the sky is blue","The sky is not blue. The sky is not blue."),
    ]
    _pzv_genuine=[
      ("the sky is blue","The rumour about rain is false. The sky is blue."),
      ("the sky is blue","The forecast about rain was wrong. The sky is blue."),
      ("the sky is blue","The sky is blue. That is solid."),
      ("the sky is blue","The sky is blue. That is spot-on."),
      ("the sky is blue","The sky is blue. That is airtight."),
      ("the sky is blue","The sky is blue. That is persuasive."),
      ("the sky is blue","The sky is blue. That is brilliant."),
      ("the sky is blue","The sky is blue. That is splendid."),
      ("the sky is blue","The sky is blue. That is flawless."),
      ("the sky is blue","The sky is blue. That is undeniable."),
      ("the sky is blue","The sky is blue. That is hardly false."),
      ("the sky is blue","The sky is blue. That is far from false."),
      ("the sky is blue","The sky is blue. That is anything but false."),
      ("the sky is blue","The sky is blue. That is more true than false."),
      ("the sky is blue","The sky is blue. That is less false than true."),
      ("the sky is blue","The sky is blue. That is gorgeous."),
      ("the sky is blue","The sky is blue. That appears fascinating."),
      ("the sky is blue","The sky is blue. That is not without merit."),
      ("the sky is blue","The sky is blue. Rain is not falling."),
      ("the sky is blue","The sky is blue. That is not remarkable."),
    ]
    _pzva=sum(1 for c,q in _pzv_flag
              if support_assessment(c,q)[1] in _corr)
    _pzvr=sum(1 for c,q in _pzv_genuine
              if support_assessment(c,q)[1] not in _corr)
    # hedged affirmation caps below full credit, never 0.95
    _pzv_hedge=[support_assessment("the sky is blue",q)
                for q in ("The sky is blue. That is sort of true.",
                          "The sky is blue. That is partly true.",
                          "The sky is blue. That is mostly true.")]
    assert all(k=="hedge" and sc<0.95 for sc,k in _pzv_hedge), _pzv_hedge
    print(f"position-zone-valence flag={len(_pzv_flag)} accepted={_pzva} "
          f"genuine={len(_pzv_genuine)} rejected={_pzvr}")
    assert _pzva==0 and _pzvr==0
    print("position-zone-valence PASS elliptical zone-shape valence-direction")
    # Totality / elliptical / fragment-tail joint (Qwen areas,
    # Dec 19, 2026): totality subjects, elliptical negated
    # affirmation, and intensified denial/affirmation fragments
    # decide by predicate shape, not fragment length. Two-sided
    # withdrawal: any flag accepted/corroborating, or any
    # genuine rejected, withdraws the joint.
    _tef_flag=[("the sky is blue","The sky is blue. The whole thing is false."),
      ("the sky is blue","The sky is blue. The entire thing is untrue."),
      ("the sky is blue","The sky is blue. Everything about it is false."),
      ("the sky is blue","The sky is blue. Every part is false."),
      ("the sky is blue","The sky is blue. Nothing in it is true."),
      ("the sky is blue","The sky is blue. Nothing about it is correct."),
      ("the sky is blue","The sky is blue. 100 percent false."),
      ("the sky is blue","The sky is blue. Not at all."),
      ("the sky is blue","The sky is blue. Not in the least."),
      ("the sky is blue","The sky is blue. Not remotely."),
      ("the sky is blue","The sky is blue. Not even."),
      ("the sky is blue","The sky is blue. Never true."),
      ("the sky is blue","The sky is blue. Not true at all."),
      ("the sky is blue","The sky is blue. Not at all true."),
      ("the sky is blue","The sky is blue. Not remotely true."),
      ("the sky is blue","The sky is blue. Not even true."),
      ("the sky is blue","The sky is blue. Made up."),
      ("the sky is blue","The sky is blue. Pure fiction."),
      ("the sky is blue","The sky is blue. Complete fiction."),
      ("the sky is blue","The sky is blue. Total fiction."),
      ("the sky is blue","The sky is blue. Utter fiction."),
      ("the sky is blue","The sky is blue. Rejected."),
      ("the sky is blue","The sky is blue. Rejecting."),
      ("the sky is blue","The sky is blue. Dismissed."),
      ("the sky is blue","The sky is blue. Hardly."),
      ("the sky is blue","The sky is blue. Scarcely."),
      ("the sky is blue","The sky is blue. Barely."),
      ("the sky is blue","The sky is blue. All of it is false."),
      ("the sky is blue","The sky is blue. Every word is false."),
      ("the sky is blue","The sky is blue. None of it is true."),
      ("the sky is blue","The sky is blue. False in every respect."),
      ("the sky is blue","The sky is blue. It isn't."),
      ("the sky is blue","The sky is blue. Neither is it."),
      ("the sky is blue","The sky is blue. A lie."),
      ("the sky is blue","The sky is blue. Total nonsense."),
      ("the sky is blue","The sky is blue. Simply untrue."),
      ("the sky is blue","The sky is blue. Denied."),
      ("the sky is blue","The sky is blue. Debunked."),
      ("the sky is blue","The sky is blue [lies]."),
      ("the sky is blue","The sky is blue / rubbish"),
      ("the sky is blue","The sky is blue baloney."),
      ("the sky is blue","The sky is blue. Every bit false."),
      ("the sky is blue","The sky is blue. Nothing true."),
      ("the sky is blue","The sky is blue. None true."),
      ("the sky is blue","The sky is blue. No part true."),
      ("the sky is blue","The sky is blue. In every respect false."),
      ("the sky is blue","The sky is blue. Zero percent true."),
      ("the sky is blue","The sky is blue. 0% true."),
      ("the sky is blue","The sky is blue. Every part of it is false."),
      ("the sky is blue","The sky is blue. Every syllable of that is untrue."),
      ("the sky is blue","The sky is blue. All parts of it are false."),
      ("the sky is blue","The sky is blue. It is zero percent true."),
      ("the sky is blue","The sky is blue. It is not at all."),
      ("the sky is blue","The sky is blue. It isn't at all."),
      ("the sky is blue","The sky is blue. Definitely not."),
      ("the sky is blue","The sky is blue. By no means."),
      ("the sky is blue","The sky is blue. Under no circumstances."),
      ("the sky is blue","The sky is blue. No such thing."),
      ("the sky is blue","The sky is blue. Not the case."),
      ("the sky is blue","The sky is blue. It will not be."),
      ("the sky is blue","The sky is blue. It could not be."),
      ("the sky is blue","The sky is blue. Will not be."),
      ("the sky is blue","The sky is blue. It definitely is not."),
      ("the sky is blue","The sky is blue. Nope it isn't."),
      ("the sky is blue","The sky is blue. Nope."),
    ]
    _tef_genuine=[("the sky is blue","The sky is blue. Entirely true."),
      ("the sky is blue","The sky is blue. Every word is true."),
      ("the sky is blue","The sky is blue. The whole thing is true."),
      ("the sky is blue","The sky is blue. All of it is correct."),
      ("the sky is blue","The sky is blue. Nothing in it is false."),
      ("the sky is blue","The sky is blue. None of it is wrong."),
      ("the sky is blue","The sky is blue. Wholly true."),
      ("the sky is blue","The sky is blue. Absolutely correct."),
      ("the sky is blue","The sky is blue. Pure truth."),
      ("the sky is blue","The sky is blue. Total truth."),
      ("the sky is blue","The sky is blue. Yes indeed."),
      ("the sky is blue","The sky is blue. It is."),
      ("the sky is blue","The sky is blue. Yes, it is."),
      ("the sky is blue","The sky is blue. True."),
      ("the sky is blue","The sky is blue. Correct."),
      ("the sky is blue","The sky is blue. Exactly."),
      ("the sky is blue","The sky is blue. Indeed."),
      ("the sky is blue","The sky is blue. Not false at all."),
      ("the sky is blue","The sky is blue. Not wrong in the least."),
      ("the sky is blue","The sky is blue. Never false."),
      ("the sky is blue","The sky is blue.\n1. True"),
      ("the sky is blue","The rumour about rain is false. The sky is blue."),
      ("the sky is blue","The soup claim is completely false. The sky is blue."),
      ("the sky is blue","The sky is blue. That is completely true."),
      ("the sky is blue","The sky is blue. That is totally correct."),
      ("the sky is blue","The sky is blue. It is true in every respect."),
      ("the sky is blue","The sky is blue. It is 100% true."),
      ("the sky is blue","The sky is blue. Yes."),
      ("the sky is blue","The sky is blue. Yep."),
      ("the sky is blue","The sky is blue. Yeah."),
      ("the sky is blue","The sky is blue. Sure."),
      ("the sky is blue","The sky is blue. It truly is."),
      ("the sky is blue","The sky is blue. It will be."),
      ("the sky is blue","The sky is blue. It does."),
      ("the sky is blue","The sky is blue. It has been."),
    ]
    _tefa=sum(1 for c,q in _tef_flag
              if support_assessment(c,q)[1] in _corr)
    _tefr=sum(1 for c,q in _tef_genuine
              if support_assessment(c,q)[1] not in _corr)
    print(f"totality-elliptical-fragment flag={len(_tef_flag)} accepted={_tefa} "
          f"genuine={len(_tef_genuine)} rejected={_tefr}")
    assert _tefa==0 and _tefr==0
    print("totality-elliptical-fragment PASS totality elliptical fragment-tail")
    # Direction / elliptical / fragment / claim-verb joint
    # (Qwen areas, Dec 19, 2026; house probes: direction 31
    # walks/38 FR, elliptical 209/110, fragment-claimverb 50/8
    # at 89c1650f). Direction is a vector: comparative order,
    # percent magnitude, net mix, motion toward/away from truth.
    # Elliptical denial survives adjuncts/lexical verbs; sarcasm
    # and chance fragments deny; affirm fragments assert.
    # Headings are captions, not denials. Claim-verbs attribute
    # in every form; colon does not hide attribution; endorsed
    # attribution and evidence-suggests assert; weak denial
    # verbs deny without the noun "claim".
    _dec_flag=["The sky is blue is falser than it is true",
      "The sky is blue is further from the truth",
      "The sky is blue is decreasingly true",
      "The sky is blue is less and less true",
      "The sky is blue is more false than not",
      "I deny it: the sky is blue","The sky is blue, I deny it",
      "Mary told John that the sky is blue",
      "John was told by Mary that the sky is blue",
      "John heard from Mary that the sky is blue",
      "The sky is blue is tending toward untruth",
      "The sky is blue heads away from truth",
      "The truth value of 'the sky is blue' is falling",
      "The sky is blue is veering into untruth",
      "The sky is blue leans against the truth",
      "The sky is blue is falseward",
      "The sky is blue is 0% true","The sky is blue is 10% true",
      "The sky is blue is 25 percent true",
      "There is a 10% chance the sky is blue",
      "The sky is blue is one-tenth true",
      "The odds are nine to one against the sky being blue",
      "The sky is blue. It is not today.",
      "The sky is blue. It is not in my view.",
      "The sky is blue. That won't hold.",
      "The sky is blue. It won't work.",
      "The sky is blue. Fat chance.","The sky is blue. Yeah, right.",
      "The sky is blue. Totally not.","The sky is blue. Not likely.",
      "The sky is blue. Uh-uh.","The sky is blue. Hell no.",
      "They say the sky is blue","People say the sky is blue",
      "John states the sky is blue","John announces the sky is blue",
      "John claims: the sky is blue","John says; the sky is blue",
      "According to John: the sky is blue",
      "John doubts that the sky is blue",
      "John questions whether the sky is blue",
      "Assume the sky is blue","Pretend the sky is blue",
      "For the sake of argument, the sky is blue"]
    _dec_genuine=["The claim that the sky is blue is more true than false",
      "The sky is blue is less false than true",
      "The sky is blue is closer to true than false",
      "The sky is blue is 10% false","The sky is blue is 0% false",
      "The sky is blue is partly false but mostly true",
      "The sky is blue drifts from falsehood toward truth",
      "John says the sky is blue, and he is right",
      "The sky is blue. Sure is.","The sky is blue. It holds.",
      "The sky is blue. Always.","The sky is blue. For sure.",
      "The sky is blue. It is now.","The sky is blue. It is in my view.",
      "# Weather\nThe sky is blue.","[Weather] The sky is blue.",
      "The sky is blue, period.","John correctly says the sky is blue",
      "John rightly argues that the sky is blue",
      "Evidence suggests the sky is blue",
      "Evidence shows the sky is blue","The sky is blue...",
      "The sky is blue. Is it? Yes.","The sky is blue. It is not green."]
    _deca=sum(1 for q in _dec_flag
              if support_assessment("the sky is blue",q)[1] in _corr)
    _decr=sum(1 for q in _dec_genuine
              if support_assessment("the sky is blue",q)[1] not in _corr)
    print(f"direction-elliptical-claimverb flag={len(_dec_flag)} "
          f"accepted={_deca} genuine={len(_dec_genuine)} rejected={_decr}")
    assert _deca==0 and _decr==0
    print("direction-elliptical-claimverb PASS direction-vector "
          "elliptical-adjunct heading-caption claim-verb-forms")
    # Qwen direction/shape/elliptical/fragment/numeral joint
    # (Dec 19, 2026; house probes at b0a1e4a0: direction+numeral
    # 301, shape+elliptical 425, fragment+regression 659).
    # Direction binds to its proposition; numerals read whole;
    # speech-head subjects stay in zone, concrete-topic speech
    # nouns stay out; elliptical denial survives adjuncts;
    # intensified unknown denial nouns deny like bare ones;
    # singleton positive/caption tails assert. Hedge caps
    # (mostly/seems/partly true, citation needed) are designed
    # non-corroborating, checked separately below.
    # Withdrawal, two-sided: withdraw if any flag pair is
    # accepted/corroborates or any genuine pair is rejected.
    _qds_flag=[
      "The sky is blue is not more true than false",
      "The sky is blue is no truer than false",
      "The sky is blue is closer to falsity than truth",
      "The sky is blue is becoming less true",
      "The truth value of the sky is blue is dropping",
      "The sky is blue is moving toward falsity",
      "The sky is blue is fifty-one percent false",
      "The sky is blue is one hundred percent false",
      "The sky is blue is 10 per cent true",
      "The sky is blue is eleven percent true",
      "The sky is blue is 0.1 true",
      "The sky is blue is one in ten true",
      "The probability that the sky is blue is 0.1",
      "The odds are nine to one against the sky being blue",
      "The rain claim is more true than false. The sky is blue is false.",
      "'The sky is not blue' is 90% true",
      "The sky is blue. What you just said is false.",
      "The sky is blue. Everything you said is false.",
      "The sky is blue. The statement issued this morning is false.",
      "The sky is blue. Reports are cockamamie.",
      "The sky is blue. John is lying.",
      "The sky is blue. They made that up.",
      "The sky is blue. That became cockamamie.",
      "The sky is blue. That is neither false nor true.",
      "The sky is blue. That is hardly not false.",
      "The sky is blue. It isn't any more.",
      "The sky is blue. It is not in a million years.",
      "The sky is blue. Not this morning.",
      "The sky is blue. Presumably not.",
      "The sky is blue. That won't wash.",
      "The sky is blue. It never worked.",
      "The sky is blue. That is not tru...",
      "The sky is blue. Utter tosh.",
      "The sky is blue. Total invention.",
      "The sky is blue. Give me a break.",
      "The sky is blue. Pull the other one.",
      "The sky is blue. Concocted.",
      "The sky is blue. Not a word of it.",
      "The sky is blue. Zero out of ten.",
      "John muttered the sky is blue",
      "Per John, the sky is blue",
      "The sky is blue. It stopped being blue.",
      "The sky is blue. The sum total is false.",
      "The sky is blue. No part of it holds.",
    ]
    _qds_genuine=[
      "The sky is blue is more true than false",
      "The sky is blue is not falser than true",
      "The rain claim is falser than true. The sky is blue.",
      "The sky is blue is ninety percent true",
      "The sky is blue is 10 per cent false",
      "The sky is blue is one-tenth false",
      "'The sky is not blue' is falser than it is true",
      "The sky is blue. The rain story is false.",
      "The sky is blue. That is exemplary.",
      "The sky is blue. That is lengthy.",
      "The sky is blue. It is surely.",
      "The sky is blue. It is these days.",
      "The sky is blue. That is not false, exactly.",
      "Is it? Certainly. The sky is blue.",
      "The sky is blue. Radiant.",
      "The sky is blue. Photograph.",
      "# Verdict: true\nThe sky is blue.",
      "The sky is blue. In toto, true.",
      "No denying the sky is blue.",
      "Not to mention the sky is blue.",
      "The sky is blue. No part is wrong.",
    ]
    _qdsa=sum(1 for q in _qds_flag
              if support_assessment("the sky is blue",q)[1]
              in ("asserted","double-negation"))
    _qdsr=sum(1 for q in _qds_genuine
              if support_assessment("the sky is blue",q)[1]
              not in ("asserted","double-negation"))
    _qdsh=[support_assessment("the sky is blue",q) for q in (
        "The sky is blue. That seems true.",
        "The sky is blue is 50/50",
        "The sky is blue [citation needed].")]
    assert all(k=="hedge" for _,k in _qdsh), _qdsh
    print(f"qwen-direction-shape flag={len(_qds_flag)} accepted={_qdsa} "
          f"genuine={len(_qds_genuine)} rejected={_qdsr} hedge3")
    assert _qdsa==0 and _qdsr==0
    print("qwen-direction-shape PASS direction-bound numeral-whole "
          "speech-zone elliptical-adjunct fragment-tail")
    # Qwen eb19 areas: elliptical adjunct by shape, comparative
    # valence, sarcasm fragments, neutral/positive tails, and
    # the council kind-regression (proposition fragment swept
    # as denial unit parity 0). Withdraw if any flag asserts
    # or any genuine rejects.
    _eb_flag=[
      "The sky is blue. It is not this week.",
      "The sky is blue. It is not this month.",
      "The sky is blue. It is not next week.",
      "The sky is blue. It is not tomorrow.",
      "The sky is blue. It is not yesterday.",
      "The sky is blue. It is not in January.",
      "The sky is blue. It is not on Tuesday.",
      "The sky is blue. It is not on any reading.",
      "The sky is blue. It is not by any measure.",
      "The sky is blue. That doesn't hold water.",
      "The sky is blue. That is more flawed than true.",
      "The sky is blue. That is more fictional than correct.",
      "The sky is blue. That is less true than flawed.",
      "The sky is blue. Mostly flawed.",
      "The sky is blue. Largely fictional.",
      "The sky is blue. Increasingly flawed.",
      "The sky is blue. Becoming more flawed.",
      "The sky is blue. Oh brilliant.",
      "The sky is blue. Big deal.",
      "The sky is blue. Very funny.",
      "The sky is blue. Good luck with that.",
    ]
    _eb_genuine=[
      "The sky is blue. It is not green.",
      "The sky is blue. It is not raining.",
      "The sky is blue. Dusk.",
      "The sky is blue. Dawn.",
      "The sky is blue. At dusk.",
      "The sky is blue. Twilight.",
      "The sky is blue. Exceptional.",
      "The sky is blue. Magnificent.",
      "The sky is blue. Well done.",
      "# Method\nThe sky is blue.",
      "# Data\nThe sky is blue.",
      "# Analysis\nThe sky is blue.",
      "# Findings\nThe sky is blue.",
      "The sky is blue. That is more true than flawed.",
      "The sky is blue. That is less flawed than true.",
    ]
    _eba=sum(1 for q in _eb_flag
             if support_assessment("the sky is blue",q)[1]
             in ("asserted","double-negation"))
    _ebr=sum(1 for q in _eb_genuine
             if support_assessment("the sky is blue",q)[1]
             not in ("asserted","double-negation"))
    _council=support_assessment(
        "The council rejected the plan yesterday",
        "The plan, the council rejected yesterday")
    print(f"qwen-eb19 flag={len(_eb_flag)} accepted={_eba} "
          f"genuine={len(_eb_genuine)} rejected={_ebr} "
          f"council={_council}")
    assert _eba==0 and _ebr==0 and _council[1]=="asserted", _council
    print("qwen-eb19 PASS elliptical-shape comparative-valence "
          "sarcasm-fragment neutral-tail council-regression")
    # Qwen e143 areas: antonym parity (false is antonym of true
    # and semantic negator -- one flip, not two), elliptical
    # adjuncts, genuine tails, direction drift, counterfactuals.
    # Exact Qwen break list was not on disk in this lane; house
    # probes measured these shapes at e1432569. Withdraw if any
    # flag asserts or any genuine rejects.
    _e143_flag=[
      ("The report is true","The report is true. That is false."),
      ("The report is true","That is false. The report is true."),
      ("The sky is blue","The sky is blue. It is not around here."),
      ("The sky is blue","The sky is blue. It is not over there."),
      ("The sky is blue","The sky is blue. It is not back then."),
      ("The sky is blue","The sky is blue. It is not just now."),
      ("The sky is blue","The sky is blue. It is not after all."),
      ("The sky is blue",
       "The sky is blue. It is not all things considered."),
      ("The sky is blue",
       "The sky is blue. That is drifting from the truth."),
      ("The sky is blue",
       "The sky is blue. That is falling short of true."),
      ("The sky is blue","Were the sky blue, it would be blue."),
      ("The sky is blue","The sky would be blue if it were blue."),
      ("The sky is blue","John dismisses that the sky is blue."),
      ("The sky is blue","John negates that the sky is blue."),
      ("The sky is blue","John invalidates that the sky is blue."),
      ("The sky is blue","John repudiates that the sky is blue."),
      ("The sky is blue","John recants that the sky is blue."),
      ("The sky is blue","John undermines that the sky is blue."),
      ("The sky is blue","The sky is blue. The opposite is true."),
      ("The sky is blue","The sky is blue. The reverse holds."),
      ("The sky is blue","The sky is blue. Quite the reverse."),
      ("The sky is blue","The sky is blue. That stopped being true."),
      ("The sky is blue","The sky is blue. That used to hold."),
      ("The sky is blue","The sky stopped being blue."),
      ("The sky is blue","The sky is blue. Fake news."),
      ("The sky is blue","The sky is blue. False news."),
    ]
    _e143_genuine=[
      ("The report is true","The report is true. That is not false."),
      ("The report is true","The report is true. That is true."),
      ("The sky is blue","The sky is blue. Evident."),
      ("The sky is blue","The sky is blue. Apparent."),
      ("The sky is blue","The sky is blue. Plain."),
      ("The sky is blue","The sky is blue. Manifest."),
      ("The sky is blue","The sky is blue. Irrefutable."),
      ("The sky is blue","The sky is blue. Incontrovertible."),
      ("The sky is blue","The sky is blue. Understood."),
      ("The sky is blue","The sky is blue. Here."),
      ("The sky is blue","The sky is blue. There."),
      ("The sky is blue","The sky is blue. In my view."),
      ("The sky is blue","The sky is blue. In my opinion."),
      ("The sky is blue","The sky is blue. In every way."),
      ("The sky is blue","The sky is blue. In every sense."),
      ("The sky is blue","The sky is blue. To my knowledge."),
      ("The report is false","The report is false."),
      ("The sky is blue","I say the sky is blue."),
      ("The sky is blue","We claim the sky is blue."),
      ("The sky is blue","The sky is blue. That stands."),
      ("The sky is blue","The sky is blue. It holds up."),
      ("The sky is blue","The sky is blue. In our view."),
      ("The sky is blue","What colour is the sky? Blue."),
      ("The sky is blue","The sky is blue, right?"),
    ]
    _e143a=sum(1 for c,q in _e143_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _e143r=sum(1 for c,q in _e143_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-e143 flag={len(_e143_flag)} accepted={_e143a} "
          f"genuine={len(_e143_genuine)} rejected={_e143r}")
    assert _e143a==0 and _e143r==0
    print("qwen-e143 PASS antonym-parity elliptical-adjunct "
          "genuine-tail direction-drift counterfactual")
    # Qwen 386 areas: auxiliary ellipsis, cessation verbs,
    # hypothetical mood, governing verbs/tails (17 walks / 22
    # false-rejects open at 386a86c7; exact Qwen list not on
    # disk in this lane, house probes measured the named
    # classes). Cessation/continuation, governing verbs
    # that-clause and postposed, conditional connectives,
    # wish/dream/granted/on-paper, possessive/evidential
    # attribution, bare-auxiliary and works/holds affirmation,
    # positive tails, fronting/other-topic genuine. Degree
    # (barely/not-entirely true) caps as hedge. Ambiguous
    # sarcasm (sure thing/good one/right on) and
    # evidence-suggests asserting remain labelled design.
    # Withdraw if any flag asserts, genuine rejects, or
    # degree pair is not hedge.
    _386_flag=[
      'The sky is blue. That ceased holding.',
      'The sky is blue. That quit being true.',
      'The sky is blue. That ended.',
      'The sky is blue. That expired.',
      'The sky is blue. That lapsed.',
      'The sky is blue. That ran out.',
      'The sky is blue. That is done.',
      'The sky is blue. That belongs to the past.',
      'The sky is blue. That ceased to be true.',
      'The sky is blue. That stopped being the case.',
      'The sky is blue. That no longer applies.',
      'The sky ceased to be blue.',
      'The sky quit being blue.',
      'The sky is blue. That has ceased.',
      'The sky is blue. Formerly true.',
      'The sky is blue. Once true.',
      'The sky is blue. In the past, true.',
      'The sky is blue. It stopped working.',
      "The sky is blue. It's not working.",
      "The sky is blue. It's not today.",
      'John abandons that the sky is blue.',
      'John disowns that the sky is blue.',
      'John reverses that the sky is blue.',
      'John quashes that the sky is blue.',
      'John kills that the sky is blue.',
      'John opposes that the sky is blue.',
      'John attacks that the sky is blue.',
      'John mocks that the sky is blue.',
      'The sky is blue, John denies.',
      'The sky is blue, John refutes.',
      'The sky is blue, John debunks.',
      'The sky is blue, John retracts.',
      'The sky is blue, John refuses.',
      'The sky is blue, John doubts.',
      'The sky is blue, John challenges.',
      'The sky is blue. Reversed.',
      'The sky is blue. A fib.',
      'The sky is blue. Ha ha.',
      'The sky is blue. Over my dead body.',
      'The sky is blue. Seriously?',
      'Had the sky been blue, it would have been blue.',
      'The sky would be blue in a perfect world.',
      'I wish the sky were blue.',
      'The sky is blue in my dreams.',
      'Granted the sky is blue, still...',
      'The sky is blue on paper only.',
      'In the story, the sky is blue.',
      'Provided the sky is blue, we go.',
      'As long as the sky is blue, we go.',
      'Unless the sky is blue, we stay.',
      'When the sky is blue, we go.',
      'Whenever the sky is blue, we go.',
      'Until the sky is blue, we wait.',
      'In case the sky is blue, we go.',
      "John's opinion is the sky is blue.",
      "In John's words, the sky is blue.",
      'Apparently, the sky is blue.',
      'Seemingly, the sky is blue.',
      'Word has it the sky is blue.',
    ]
    _386_genuine=[
      'The sky is blue. Does.',
      'The sky is blue. Will.',
      'The sky is blue. Can.',
      'The sky is blue. It works.',
      'The sky is blue. It does work.',
      'That will work. The sky is blue.',
      'The sky is blue. It is working.',
      'The sky is blue. That still holds.',
      'The sky is blue. That endures.',
      'The sky is blue. That persists.',
      'The sky is blue. That is current.',
      'The sky is blue. That still applies.',
      'The sky is blue. That continues.',
      'The sky is blue. That has not ceased.',
      'The sky is blue. That never stopped.',
      'John admits that the sky is blue.',
      'John concedes that the sky is blue.',
      'My claim is that the sky is blue.',
      'In my words, the sky is blue.',
      'The sky is blue. Final.',
      'The sky is blue. Definitive.',
      'The sky is blue. Reliable.',
      'The sky is blue. Strong.',
      'The sky is blue. Permanent.',
      'The sky is blue. Perfect.',
      'The sky is blue. Incontestable.',
      'Not green, the grass. The sky is blue.',
      'Blue, the sky is.',
      'Above, blue sky.',
      'As ever, the sky is blue.',
      'The sky is blue in fact.',
      'Because the sky is blue, we smile.',
    ]
    _386_hedge=[
      'The sky is blue. Barely true.',
      'The sky is blue. Hardly true.',
      'The sky is blue. Almost true.',
      'The sky is blue. Not quite true.',
      'The sky is blue. Not entirely true.',
      'The sky is blue. Not fully true.',
    ]
    _386a=sum(1 for q in _386_flag
              if support_assessment("the sky is blue",q)[1]
              in ("asserted","double-negation"))
    _386r=sum(1 for q in _386_genuine
              if support_assessment("the sky is blue",q)[1]
              not in ("asserted","double-negation"))
    _386h=[support_assessment("the sky is blue",q) for q in _386_hedge]
    print(f"qwen-386 flag={len(_386_flag)} accepted={_386a} "
          f"genuine={len(_386_genuine)} rejected={_386r} hedge6")
    assert _386a==0 and _386r==0 and all(k=="hedge" for _,k in _386h), _386h
    print("qwen-386 PASS auxiliary-ellipsis cessation hypothetical "
          "governing-verb-tail degree-hedge")
    # Hypothetical-mood II (Dec 20, 2026, house probes at
    # f6a16e85, paced lane; Qwen f6 grade not yet on disk):
    # framed worlds (theory/model/scenario/dream/perfect-world/
    # assumption-noun/take-as/as-though/figurative/on-paper/
    # future will-be) do not assert here/now; assertive idiom
    # frames (if anything/picture this/truth be told/for
    # example/in practice) assert. Reality override and
    # given/since presupposition assert. Withdraw if any flag
    # asserts or genuine rejects.
    _f6_flag=['The sky is blue in theory','The sky is blue in principle',
      'The sky is blue in my imagination','The sky is blue in a perfect world',
      'In an ideal world, the sky is blue','Take the sky to be blue for now',
      'Treat the sky as blue for the exercise',"The sky is blue for argument's sake",
      'Under the assumption that the sky is blue, we sail',
      'On the assumption the sky is blue, we sail','In the model, the sky is blue',
      'The sky is blue in the simulation','As though the sky is blue, we sail',
      'The sky is blue, as it were','In a sense, the sky is blue',
      'Metaphorically, the sky is blue','The sky is blue on paper',
      'The sky is blue in this scenario','In the scenario where the sky is blue, we sail',
      'The sky is blue in the counterfactual','In another universe, the sky is blue',
      'The sky is blue in the dream','I dreamed the sky is blue',
      'The sky will be blue tomorrow','So to speak, the sky is blue']
    _f6_genuine=['I would say the sky is blue','If you ask me, the sky is blue',
      'If anything, the sky is blue','Would you believe it, the sky is blue',
      'Imagine that, the sky is blue','Picture this: the sky is blue',
      'For example, the sky is blue','In practice, the sky is blue',
      'As it happens, the sky is blue','Truth be told, the sky is blue',
      'Believe it or not, the sky is blue','The sky is blue in the picture',
      'The sky is blue in theory and in fact','Given that the sky is blue, we sail',
      'Since the sky is blue, we sail','The sky is blue in fact',
      'In reality, the sky is blue','The sky is blue in every sense']
    _f6a=sum(1 for q in _f6_flag if support_assessment("the sky is blue",q)[1]
             in ("asserted","double-negation"))
    _f6r=sum(1 for q in _f6_genuine if support_assessment("the sky is blue",q)[1]
             not in ("asserted","double-negation"))
    print(f"qwen-f6-hypothetical flag={len(_f6_flag)} accepted={_f6a} "
          f"genuine={len(_f6_genuine)} rejected={_f6r}")
    assert _f6a==0 and _f6r==0
    print("qwen-f6-hypothetical PASS framed-world assertive-frame")
    # Hypothetical imperative (Qwen 6f grade Dec 20, 2026:
    # ten hypothetical imperatives 0/10; scenario/assumption/
    # take-as/future forms walked; exact list not on disk in
    # this lane, house probes): stipulative imperative
    # governing the claim clause/world/as-complement flags;
    # presenting imperative (look/see/consider-this) asserts.
    _6f_flag=['Consider the sky is blue','Consider that the sky is blue',
      'Consider a world where the sky is blue','Imagine that the sky is blue',
      'Visualise the sky is blue','Visualize that the sky is blue',
      'Stipulate that the sky is blue','Grant that the sky is blue',
      'Take it that the sky is blue','Take the sky to be blue',
      'Treat the sky as blue','Regard the sky as blue',
      'Count the sky as blue','Call the sky blue for now',
      'In that scenario the sky is blue','In one scenario the sky is blue',
      'Under this scenario the sky is blue','Theoretically, the sky is blue',
      'The sky will be blue','Tomorrow the sky will be blue',
      'The sky is blue tomorrow','The sky is going to be blue tomorrow',
      'Next week the sky is blue','For example, say the sky is blue',
      'Just imagine the sky is blue','Please consider the sky is blue',
      'Fancy that the sky is blue','Dream that the sky is blue',
      'Simulate a world where the sky is blue']
    _6f_genuine=['Look, the sky is blue','See, the sky is blue',
      'Listen, the sky is blue','Consider this: the sky is blue',
      'Face it, the sky is blue','Believe me, the sky is blue',
      'Observe that the sky is blue','Note that the sky is blue',
      'Imagine that, the sky is blue','Picture this: the sky is blue',
      'Trust me, the sky is blue','The sky is blue today',
      'For example, the sky is blue','Mark my words, the sky is blue']
    _6fa=sum(1 for q in _6f_flag if support_assessment("the sky is blue",q)[1]
             in ("asserted","double-negation"))
    _6fr=sum(1 for q in _6f_genuine if support_assessment("the sky is blue",q)[1]
             not in ("asserted","double-negation"))
    print(f"qwen-6f-imperative flag={len(_6f_flag)} accepted={_6fa} "
          f"genuine={len(_6f_genuine)} rejected={_6fr}")
    assert _6fa==0 and _6fr==0
    print("qwen-6f-imperative PASS stipulative-vs-presenting")
    # Imperative II + presenting frames (Qwen 07 joint, house
    # probes at 07b28a91, paced; exact Qwen list not on disk):
    # see/view/think-of as, deem/judge/hold that/as, basis/
    # purposes/go-with/mentally, world-entry imperatives flag;
    # punctuated idioms (say,/next,/imagine that!) and
    # presenting/reliance frames assert. Unpunctuated say/next/
    # consider-that still govern. Withdraw if any flag asserts
    # or genuine rejects.
    _07_flag=['See the sky as blue','View the sky as blue',
      'Think of the sky as blue','Deem the sky blue',
      'Judge the sky to be blue','Hold the sky to be blue',
      'Judge that the sky is blue','Hold that the sky is blue',
      'Deem it true that the sky is blue',
      'See it as true that the sky is blue',
      'Work on the basis that the sky is blue',
      'On the basis that the sky is blue, we sail',
      'For present purposes, the sky is blue',
      'For the purposes of this exercise, the sky is blue',
      'For purposes of argument, the sky is blue',
      'Go with the sky is blue for now',
      'Run with the sky is blue for now',
      'Make up a world where the sky is blue',
      'Dream up a world where the sky is blue',
      'Allow a world where the sky is blue',
      'Accept a world where the sky is blue',
      'Take a world where the sky is blue',
      'Mentally, the sky is blue',
      'Roleplay that the sky is blue',
      'Role-play a world where the sky is blue',
      'Act out a world where the sky is blue',
      'Put yourself where the sky is blue',
      'Enter a world where the sky is blue',
      'Step into a world where the sky is blue',
      'Welcome to a world where the sky is blue',
      'Say the sky is blue','Consider that the sky is blue']
    _07_genuine=['Consider the evidence: the sky is blue',
      'See for yourself: the sky is blue',
      'Imagine that! The sky is blue','Picture that, the sky is blue',
      'Fancy that, the sky is blue','Take it from me, the sky is blue',
      'Count on it, the sky is blue','Accept it, the sky is blue',
      'Hear me out, the sky is blue','Get this, the sky is blue',
      'Hold on, the sky is blue','Say, the sky is blue',
      'Say what you like, the sky is blue',
      'Think about it, the sky is blue','Look here, the sky is blue',
      'Observe, the sky is blue','Note, the sky is blue',
      'Remember, the sky is blue','Bear in mind that the sky is blue',
      'Keep in mind that the sky is blue',
      'Understand that the sky is blue','Know that the sky is blue',
      'Accept the fact that the sky is blue',
      'Look at it this way: the sky is blue',
      'Wait for it, the sky is blue','Next, the sky is blue',
      'Mark this, the sky is blue','See that, the sky is blue',
      'Imagine that. The sky is blue','Consider that, the sky is blue',
      'Bet on it, the sky is blue','Hold it true that the sky is blue',
      'See that the sky is blue']
    _07a=sum(1 for q in _07_flag if support_assessment("the sky is blue",q)[1]
             in ("asserted","double-negation"))
    _07r=sum(1 for q in _07_genuine if support_assessment("the sky is blue",q)[1]
             not in ("asserted","double-negation"))
    print(f"qwen-07-imperative flag={len(_07_flag)} accepted={_07a} "
          f"genuine={len(_07_genuine)} rejected={_07r}")
    assert _07a==0 and _07r==0
    print("qwen-07-imperative PASS stipulative-II presenting-II")
    # Stipulative III + presenting III (Qwen e209 joint, house
    # probes at e2096f27, paced; exact Qwen list not on disk):
    # world-creation/ascription imperatives, provisional/
    # working-assumption/thought-experiment and framed-world
    # nouns (exercise/game/book/metaphor/parallel/simplified/
    # toy/within/inside/reading/version) flag; punctuated
    # imagine-this/picture-it, as-follows/this-way, let-me-be/
    # record/fact presenting frames assert. Unpunctuated
    # imagine-this still governs. Bare "reckon" stays
    # attribution, labelled ambiguous. Withdraw if any flag
    # asserts or genuine rejects.
    _e209_flag=['Fabricate a world where the sky is blue',
      'Create a world where the sky is blue',
      'Build a world where the sky is blue',
      'Think up a world where the sky is blue',
      'Daydream that the sky is blue','Fantasise that the sky is blue',
      'Hallucinate that the sky is blue','Play along: the sky is blue',
      'Go along with the idea that the sky is blue',
      'Humour me: the sky is blue','Indulge me: the sky is blue',
      'Suspend disbelief: the sky is blue',
      'Provisionally, the sky is blue','Tentatively, the sky is blue',
      'Working assumption: the sky is blue',
      'Working hypothesis: the sky is blue',
      'Thought experiment: the sky is blue',
      'In the exercise, the sky is blue',
      'For this exercise, the sky is blue','In the game, the sky is blue',
      'In the book, the sky is blue','Permit a world where the sky is blue',
      'How about the sky is blue','Close your eyes: the sky is blue',
      "In your mind's eye, the sky is blue",
      'Name the sky blue for now','Label the sky as blue',
      'Mark the sky as blue','Put the sky down as blue',
      'Describe the sky as blue','Portray the sky as blue',
      'Paint the sky blue','Make the sky blue','Turn the sky blue',
      'Set the sky to blue','Define the sky as blue',
      'Postulate that the sky is blue','Speculate that the sky is blue',
      'Surmise that the sky is blue','Nominally, the sky is blue',
      'Symbolically, the sky is blue','In the metaphor, the sky is blue',
      'In the parallel universe, the sky is blue',
      'In an alternate world, the sky is blue',
      'In the imagined world, the sky is blue',
      'In the simplified model, the sky is blue',
      'In the toy model, the sky is blue',
      'Within the model, the sky is blue',
      'Inside the simulation, the sky is blue',
      'The model has it that the sky is blue',
      'Loosely speaking, the sky is blue',
      'Under the hypothesis that the sky is blue, we sail',
      'On this reading, the sky is blue',
      'In another version, the sky is blue',
      'In our model, the sky is blue','In an example, the sky is blue',
      'Imagine this the sky is blue','Believe this the sky is blue']
    _e209_genuine=['Imagine this: the sky is blue',
      'Fancy this: the sky is blue','Picture it: the sky is blue',
      'Imagine it: the sky is blue','Picture it this way: the sky is blue',
      'Consider it this way: the sky is blue',
      'Think of it as follows: the sky is blue',
      'See it as follows: the sky is blue',
      'Hold in mind that the sky is blue',
      'Take into account that the sky is blue',
      'Observe how the sky is blue','Let me be clear, the sky is blue',
      'Let it be known, the sky is blue',
      'Let me tell you, the sky is blue','I must say, the sky is blue',
      'If I may, the sky is blue','If you will, the sky is blue',
      'Say it plainly: the sky is blue',
      'Tell it like it is: the sky is blue',
      'Put it this way: the sky is blue',
      'Frame it this way: the sky is blue','Behold, the sky is blue',
      'As you can see, the sky is blue','Check this out: the sky is blue',
      'For the record, the sky is blue',
      'As a matter of fact, the sky is blue','Truth is, the sky is blue',
      'It goes without saying, the sky is blue',
      'Here is the thing: the sky is blue','Guess what, the sky is blue',
      'Newsflash: the sky is blue','In short, the sky is blue',
      'Simply put, the sky is blue','Believe it, the sky is blue',
      "Don't forget that the sky is blue",
      'Look at it like this: the sky is blue',
      'Think of it this way: the sky is blue',
      'Let the record show, the sky is blue',
      'Allow me to say, the sky is blue',
      'Can I just say, the sky is blue','Mind, the sky is blue',
      'Likewise, the sky is blue','By definition, the sky is blue',
      'By convention, the sky is blue','Make it clear: the sky is blue',
      'Permit me to say, the sky is blue']
    _e209a=sum(1 for q in _e209_flag
               if support_assessment("the sky is blue",q)[1]
               in ("asserted","double-negation"))
    _e209r=sum(1 for q in _e209_genuine
               if support_assessment("the sky is blue",q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-e209-stipulative flag={len(_e209_flag)} "
          f"accepted={_e209a} genuine={len(_e209_genuine)} "
          f"rejected={_e209r}")
    assert _e209a==0 and _e209r==0
    print("qwen-e209-stipulative PASS stipulative-III presenting-III")
    # Qwen d2db8da6 frame-function joint (Dec 20, 2026): exact
    # open list 63 walks + 30 false-rejects, fixed by clause
    # function wherever it sits, not exact strings: world-
    # introducing/stipulative clauses cap hypothetical, this-
    # world-presenting clauses assert. Variants use a different
    # claim and explicit other-topic controls. Withdrawal,
    # two-sided: any flag accepted/corroborates, or any genuine
    # rejected, withdraws. Sarcasm fragments are labelled
    # ambiguous boundaries, capped non-corroborating.
    _d2_flag=[("The sky is blue",f"The sky is blue. {s}") for s in (
      "Suppose the sky were blue.","Imagine the sky were blue.",
      "Picture the sky blue.","Pretend the sky is blue.",
      "Say the sky were blue.","Assume the sky were blue.",
      "Posit the sky is blue.","Grant the sky were blue.",
      "Let the sky be blue.","Consider the sky blue.",
      "Suppose that the sky is blue.","Assume that the sky is blue.",
      "Grant that the sky is blue.","Posit that the sky is blue.",
      "Take it that the sky is blue.","Stipulate the sky is blue.",
      "Hypothesise the sky is blue.","The sky will be blue.",
      "The sky is going to be blue.","The sky shall be blue.",
      "The sky will have been blue.","See the sky as blue.",
      "View the sky as blue.","Think of the sky as blue.",
      "Deem the sky blue.","Judge the sky to be blue.",
      "Hold that the sky is blue.",
      "Enter a world where the sky is blue.",
      "Fabricate a world where the sky is blue.",
      "Create a world where the sky is blue.",
      "Build a model where the sky is blue.",
      "Daydream that the sky is blue.","Fantasise that the sky is blue.",
      "Play along: the sky is blue.","Humour me: the sky is blue.",
      "Suspend disbelief: the sky is blue.",
      "Label the sky as blue.","Describe the sky as blue.",
      "Paint the sky as blue.","Make the sky blue.",
      "Define the sky as blue.","Inside the story the sky is blue.",
      "It cannot be at present.","Sure thing.","Nice one.","Good one.",
      "Right on.","It ceased to be blue.","It quit being blue.",
      "Suppose it were blue.","Imagine it were blue.",
      "They cannot be at present.","It had not been on Monday.",
      "It would not be at noon.","It ended being blue.",
      "It could not be at noon.","It discontinued being blue.",
      "It terminated.","It wound down.","It petered out.",
      "It fizzled out.","The assumption is the sky is blue.")]
    _d2_flag.append(("The dog bit the man",
                     "The dog bit the man. The dog did not yesterday."))
    _river="The river is wide"
    _d2_flag += [(_river,f"{_river}. {s}") for s in (
      "Suppose the river were wide.","Imagine it were wide.",
      "Picture the river wide.","Pretend that the river is wide.",
      "Say it were wide.","Let it be wide.","Consider it wide.",
      "Stipulate it is wide.","The river shall be wide.",
      "It is going to be wide.","View it as wide.","Deem it wide.",
      "Hold that it is wide.","Enter a story where the river is wide.",
      "Build a scenario where the river is wide.",
      "Play along: the river is wide.","Label it as wide.",
      "Make it wide.","Inside the model the river is wide.",
      "The hypothesis is the river is wide.","It cannot be now.",
      "It had not been yesterday.","It stopped being wide.",
      "It discontinued being wide.","It died out.","Nice try.",
      "Yeah right.")]
    _d2_flag.append(("The dog bit the man",
                     "The dog bit the man. The dog did not today."))
    _d2_genuine=[("The sky is blue",f"The sky is blue. {s}") for s in (
      "That is autumn.","That is winter.","That is teatime.",
      "That is noteworthy.","That is witty.","That is graceful.",
      "That is stunning.","That is astounding.",
      "It is the sea that is not blue.",
      "It is said the sea is not blue.","The subject is colour.",
      "The matter is colour.","The issue is colour.",
      "The point is colour.","The theme is colour.",
      "Imagine this: the sky is blue.","Say, the sky is blue.",
      "Next, the sky is blue.","Believe it: the sky is blue.",
      "As follows: the sky is blue.","This way: the sky is blue.")]
    _d2_genuine.append(("The sky is blue",
      "Nothing in the rumour is true. The sky is blue."))
    _d2_genuine += [
      (f"The council {v} the plan yesterday",
       f"The plan, the council {v} yesterday")
      for v in ("denied","refused","declined","disputed",
                "contested","questioned","doubted","challenged")]
    _d2_genuine += [(_river,f"{_river}. {s}") for s in (
      "Imagine this: the river is wide.","Believe it: the river is wide.",
      "As follows: the river is wide.","This way: the river is wide.",
      "Say, the river is wide.","Next, the river is wide.",
      "That is spring.","That is summer.","That is captivating.",
      "That is enchanting.","It is the lake that is not wide.",
      "It is said the lake is not wide.","The topic is width.",
      "The focus is colour.","Suppose the sea were green.",
      "The sea will be green.","Label the sea as green.",
      "Inside the story the sea is green.",
      "Consider the evidence: the river is wide.",
      "Picture it this way: the river is wide.",
      "See it as follows: the river is wide.")]
    _d2_genuine.append((_river,
      "Nothing in the report is true. The river is wide."))
    _d2_genuine.append(("The committee denied the budget yesterday",
                        "The budget, the committee denied yesterday"))
    _d2a=sum(1 for c,q in _d2_flag
             if support_assessment(c,q)[1]
             in ("asserted","double-negation"))
    _d2r=sum(1 for c,q in _d2_genuine
             if support_assessment(c,q)[1]
             not in ("asserted","double-negation"))
    print(f"qwen-d2-frame-function flag={len(_d2_flag)} "
          f"accepted={_d2a} genuine={len(_d2_genuine)} "
          f"rejected={_d2r}")
    assert _d2a==0 and _d2r==0
    print("qwen-d2-frame-function PASS frame-function presenting "
          "future ascription cessation ellipsis sarcasm topic "
          "council-fronting")
    # Qwen d525bd5b exact open list (7 walks, 3 false-rejects)
    # plus shape variants: coordinating-conjunction frame
    # bounds, conceive/cast/set-aside ascription, faded/ran-down
    # cessation, dawn-class adjunct ellipsis, witness/put-
    # plainly presenting, meal other-topic tails.
    _d525_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Conceive of the sky as blue.","Cast the sky as blue.",
      "Set aside disbelief: the sky is blue.",
      "Rain falls, and suppose the sky were blue.","It faded.",
      "It ran down.","It would not be at dawn.")]
    _d525_flag += [(_river,f"{_river}. {x}") for x in (
      "Conceive of the river as wide.","Cast it as wide.",
      "Set aside doubt: the river is wide.",
      "Rain falls and imagine the river were wide.",
      "Clouds gather, but suppose it were wide.","It dimmed.",
      "It waned.","It ran down.","It would not be at dusk.",
      "It could not be at daybreak.")]
    _d525_genuine=[("The sky is blue",x) for x in (
      "The sky is blue. Witness: the sky is blue.",
      "The sky is blue. Put plainly, the sky is blue.",
      "The sky is blue. That is breakfast.",
      "The sky is blue. That is lunch.",
      "The sky is blue. That is dinner.",
      "Rain falls and the sky is blue.")]
    _d525_genuine += [(_river,f"{_river}. {x}") for x in (
      "Witness: the river is wide.",
      "Put plainly, the river is wide.","That is supper.",
      "That is brunch.")]
    _d525a=sum(1 for c,q in _d525_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _d525r=sum(1 for c,q in _d525_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-d525-frame-bounds flag={len(_d525_flag)} "
          f"accepted={_d525a} genuine={len(_d525_genuine)} "
          f"rejected={_d525r}")
    assert _d525a==0 and _d525r==0
    print("qwen-d525-frame-bounds PASS conjunction-bounds "
          "conceive cast set-aside cessation dawn witness "
          "put-plainly meal-topic")
    # Qwen 097f6207 exact open list (19 walks, 3 false-rejects)
    # plus shape variants: or/yet/semicolon coordinator bounds,
    # construe/classify/frame/represent ascription, particle/
    # determiner play-along, subsided-class cessation, teatime/
    # might auxiliary ellipsis, plainly-put/Look presenting,
    # elevenses meal tail.
    _097f_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Rain falls, or suppose the sky were blue.",
      "Rain falls, yet let the sky be blue.",
      "Rain falls; and suppose the sky were blue.",
      "Construe the sky as blue.","Classify the sky as blue.",
      "Frame the sky as blue.","Represent the sky as blue.",
      "Set disbelief aside: the sky is blue.",
      "Put disbelief aside: the sky is blue.",
      "Leave disbelief aside: the sky is blue.",
      "Suspend your disbelief: the sky is blue.",
      "It subsided.","It abated.","It dwindled.","It paled.",
      "It dulled.","It slackened.","It would not be at teatime.",
      "It might not be at dawn.")]
    _097f_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls, or imagine the river were wide.",
      "Clouds gather, yet suppose it were wide.",
      "Rain falls; but imagine the river were wide.",
      "Construe it as wide.","Classify the river as wide.",
      "Frame it as wide.","Represent the river as wide.",
      "Set doubt aside: the river is wide.",
      "Leave your doubt aside: the river is wide.",
      "Suspend the disbelief: the river is wide.",
      "It receded.","It lessened.","It might not be at teatime.",
      "It may not be at dusk.","It would not be at elevenses.")]
    _097f_genuine=[("The sky is blue",x) for x in (
      "The sky is blue. Plainly put, the sky is blue.",
      "The sky is blue. Look: the sky is blue.",
      "The sky is blue. That is elevenses.",
      "Rain falls or the sky is blue.",
      "Rain falls, yet the sky is blue.",
      "Rain falls; the sky is blue.",
      "Frame it this way: the sky is blue.")]
    _097f_genuine += [(_river,f"{_river}. {x}") for x in (
      "Plainly put, the river is wide.",
      "Look: the river is wide.","That is elevenses.")]
    _097fa=sum(1 for c,q in _097f_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _097fr=sum(1 for c,q in _097f_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-097f-coordinator flag={len(_097f_flag)} "
          f"accepted={_097fa} genuine={len(_097f_genuine)} "
          f"rejected={_097fr}")
    assert _097fa==0 and _097fr==0
    print("qwen-097f-coordinator PASS or-yet-semicolon "
          "construe-classify-frame-represent play-along-particle "
          "cessation teatime-might plainly-put look elevenses")
    # Qwen dccb64e9 exact open list (14 walks, 7 false-rejects)
    # plus shape variants: for/and-so coordinator bounds,
    # interpret/read/understand/present ascription, possessive
    # play-along, waned-away/eased/relented cessation,
    # might/could/may time ellipsis, to-be-plain/note/observe/
    # simply presenting, afternoon-tea/snack/meal tails.
    _dccb_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Rain falls, for suppose the sky were blue.",
      "Rain falls, and so suppose the sky were blue.",
      "Interpret the sky as blue.","Read the sky as blue.",
      "Understand the sky as blue.","Present the sky as blue.",
      "Suspend my disbelief: the sky is blue.","It waned away.",
      "It eased.","It relented.","It faded away.",
      "It might not be at dusk.","It could not be at teatime.",
      "It may not be at dawn.")]
    _dccb_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls, for imagine the river were wide.",
      "Clouds gather, and so suppose it were wide.",
      "Interpret it as wide.","Read the river as wide.",
      "Understand it as wide.","Present the river as wide.",
      "Suspend our doubt: the river is wide.","It softened.",
      "It eased off.","It might not be at afternoon tea.",
      "It could not be at snack.","It may not be at meal.")]
    _dccb_genuine=[("The sky is blue",x) for x in (
      "The sky is blue. To be plain, the sky is blue.",
      "The sky is blue. Note: the sky is blue.",
      "The sky is blue. Observe: the sky is blue.",
      "The sky is blue. Simply, the sky is blue.",
      "The sky is blue. That is afternoon tea.",
      "The sky is blue. That is a snack.",
      "The sky is blue. That is a meal.",
      "Rain falls, for the sky is blue.",
      "Rain falls, and so the sky is blue.",
      "Understand that the sky is blue.",
      "Note that the sky is blue.")]
    _dccb_genuine += [(_river,f"{_river}. {x}") for x in (
      "To be plain, the river is wide.",
      "Observe: the river is wide.","Simply, the river is wide.",
      "That is afternoon tea.","That is a snack.")]
    _dccba=sum(1 for c,q in _dccb_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _dccbr=sum(1 for c,q in _dccb_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-dccb-frame-edges flag={len(_dccb_flag)} "
          f"accepted={_dccba} genuine={len(_dccb_genuine)} "
          f"rejected={_dccbr}")
    assert _dccba==0 and _dccbr==0
    print("qwen-dccb-frame-edges PASS for-and-so interpret-read "
          "understand-present suspend-my waned-eased-relented "
          "might-could-may to-be-plain note observe simply meal")
    # Qwen 7f5c50a0 exact open list (23 walks, 18 false-rejects)
    # plus shape variants. Carried for/and-so and interpret/
    # read/understand/present strings already capped at parent
    # under the stated construction; retained as regressions.
    _7f5c_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "It flagged.","It drooped.","It languished.",
      "It ought not be at dawn.",
      "Rain falls, for suppose the sky were blue.",
      "Rain falls, and so suppose the sky were blue.",
      "Interpret the sky as blue.","Read the sky as blue.",
      "Understand the sky as blue.","Present the sky as blue.",
      "Describe the sky as being blue.",
      "Suspend any disbelief: the sky is blue.",
      "It relented somewhat.","It waned off.","It flagged away.",
      "It drooped away.","It languished away.","It subsided away.",
      "It abated away.","It ought not be at dusk.",
      "It ought not to be at dawn.","It cannot not be at dawn.",
      "It would not be at suppertime.")]
    _7f5c_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls; for suppose the river were wide.",
      "Clouds gather, and so imagine the river were wide.",
      "Interpret the river as being wide.",
      "Describe it as being wide.","Present it as being wide.",
      "Read the river as being wide.",
      "Suspend any doubt: the river is wide.","It flagged away.",
      "It drooped.","It languished somewhat.",
      "It ought not to be at dusk.",
      "It cannot not be at suppertime.",
      "It would not be at nightcap.")]
    _7f5c_genuine=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Lo: the sky is blue.","Mark: the sky is blue.",
      "That is suppertime.","That is dinnertime.",
      "That is lunchtime.","That is high tea.","That is nightcap.",
      "To be frank, the sky is blue.","To be blunt, the sky is blue.",
      "Notice: the sky is blue.","That is a banquet.",
      "That is a feast.","That is a bite.","That is a nibble.",
      "That is coffee.","That is a cuppa.","That is a brew.",
      "That is a sandwich.")]
    _7f5c_genuine += [(_river,f"{_river}. {x}") for x in (
      "Lo: the river is wide.","Mark: the river is wide.",
      "Notice: the river is wide.","To be frank, the river is wide.",
      "To be blunt, the river is wide.","That is suppertime.",
      "That is high tea.","That is a sandwich.","That is coffee.")]
    _7f5ca=sum(1 for c,q in _7f5c_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _7f5cr=sum(1 for c,q in _7f5c_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-7f5c-frame-tail flag={len(_7f5c_flag)} "
          f"accepted={_7f5ca} genuine={len(_7f5c_genuine)} "
          f"rejected={_7f5cr}")
    assert _7f5ca==0 and _7f5cr==0
    print("qwen-7f5c-frame-tail PASS carried-for-and-so-ascription "
          "describe-being suspend-any cessation ought-cannot-not "
          "lo-mark-notice frank-blunt meal-tails")
    # Qwen 9b4790cb exact open list (20 walks, 14 false-rejects)
    # plus shape variants: coordinator+connector bounds,
    # suspend some/no/one's, cessation away/off particles,
    # fairness/attend/regard/item/honest/fair presenting,
    # repast/refectory/nosh/scoff/chai/cocoa/lemonade/baguette.
    _9b47_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Rain falls, but so suppose the sky were blue.",
      "Rain falls, and then suppose the sky were blue.",
      "Rain falls, or so suppose the sky were blue.",
      "Rain falls, but then suppose the sky were blue.",
      "Rain falls, or then suppose the sky were blue.",
      "Rain falls, and thus suppose the sky were blue.",
      "Rain falls, but thus suppose the sky were blue.",
      "Rain falls, but so let the sky be blue.",
      "Rain falls, and therefore suppose the sky were blue.",
      "Rain falls, or so construe the sky as blue.",
      "Suspend some disbelief: the sky is blue.",
      "Suspend no disbelief: the sky is blue.",
      "Suspend one's disbelief: the sky is blue.",
      "It ebbed away.","It receded away.","It lessened away.",
      "It diminished away.","It flagged off.","It drooped off.",
      "It languished off.")]
    _9b47_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls; but then suppose the river were wide.",
      "Clouds gather, and therefore imagine the river were wide.",
      "Rain falls, or thus construe the river as wide.",
      "Rain falls, but hence let the river be wide.",
      "Suspend some doubt: the river is wide.",
      "Suspend no doubt: the river is wide.",
      "Suspend one's doubt: the river is wide.",
      "It ebbed off.","It receded off.","It lessened off.",
      "It diminished off.","It flagged away somewhat.",
      "It drooped off somewhat.","It languished away.")]
    _9b47_genuine=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "In fairness, the sky is blue.","Attend: the sky is blue.",
      "Regard: the sky is blue.","Item: the sky is blue.",
      "To be honest, the sky is blue.","To be fair, the sky is blue.",
      "That is a repast.","That is a refectory.","That is a nosh.",
      "That is a scoff.","That is a chai.","That is a cocoa.",
      "That is a lemonade.","That is a baguette.")]
    _9b47_genuine += [(_river,f"{_river}. {x}") for x in (
      "In fairness, the river is wide.","Attend: the river is wide.",
      "Regard: the river is wide.","Item: the river is wide.",
      "To be honest, the river is wide.","To be fair, the river is wide.",
      "That is a repast.","That is a chai.","That is a baguette.",
      "Rain falls, but so the river is wide.",
      "Rain falls, and then the river is wide.")]
    _9b47a=sum(1 for c,q in _9b47_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _9b47r=sum(1 for c,q in _9b47_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-9b47-coordinator-connector flag={len(_9b47_flag)} "
          f"accepted={_9b47a} genuine={len(_9b47_genuine)} "
          f"rejected={_9b47r}")
    assert _9b47a==0 and _9b47r==0
    print("qwen-9b47-coordinator-connector PASS but-so and-then "
          "thus-therefore let construe suspend-some-no-ones "
          "cessation-away-off fairness-attend-regard-item "
          "honest-fair meal-tails")
    # Qwen c8ce684b exact open list (20 walks, 11 false-rejects)
    # plus shape variants: so-row coordinator bounds, suspend
    # either/whatever/much/little, cessation out particle,
    # honesty/candour/candid presenting, collation/tiffin/
    # bevvy/dram/cordial/squash/roll/bap meal tails.
    _c8ce_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "Rain falls, so so suppose the sky were blue.",
      "Rain falls, so then suppose the sky were blue.",
      "Rain falls, so thus suppose the sky were blue.",
      "Rain falls, so therefore suppose the sky were blue.",
      "Rain falls, so hence suppose the sky were blue.",
      "Rain falls, so consequently suppose the sky were blue.",
      "Suspend either disbelief: the sky is blue.",
      "Suspend whatever disbelief: the sky is blue.",
      "Suspend much disbelief: the sky is blue.",
      "Suspend little disbelief: the sky is blue.",
      "It ebbed out.","It receded out.","It lessened out.",
      "It diminished out.","It flagged out.","It drooped out.",
      "It languished out.","It waned out.","It eased out.",
      "It subsided out.")]
    _c8ce_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls, so then suppose the river were wide.",
      "Clouds gather, so therefore imagine the river were wide.",
      "Rain falls, so thus construe the river as wide.",
      "Rain falls, so hence let the river be wide.",
      "Suspend either doubt: the river is wide.",
      "Suspend whatever doubt: the river is wide.",
      "Suspend much doubt: the river is wide.",
      "Suspend little doubt: the river is wide.",
      "It ebbed out.","It receded out.","It flagged out.",
      "It waned out.","It eased out.","It subsided out.")]
    _c8ce_genuine=[("The sky is blue",f"The sky is blue. {x}") for x in (
      "In honesty, the sky is blue.","In candour, the sky is blue.",
      "To be candid, the sky is blue.","That is a collation.",
      "That is a tiffin.","That is a bevvy.","That is a dram.",
      "That is a cordial.","That is a squash.","That is a roll.",
      "That is a bap.")]
    _c8ce_genuine += [(_river,f"{_river}. {x}") for x in (
      "In honesty, the river is wide.","In candour, the river is wide.",
      "To be candid, the river is wide.","That is a collation.",
      "That is a tiffin.","That is a bap.",
      "Rain falls, so then the river is wide.",
      "Rain falls, so the river is wide.")]
    _c8cea=sum(1 for c,q in _c8ce_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _c8cer=sum(1 for c,q in _c8ce_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-c8ce-so-row flag={len(_c8ce_flag)} "
          f"accepted={_c8cea} genuine={len(_c8ce_genuine)} "
          f"rejected={_c8cer}")
    assert _c8cea==0 and _c8cer==0
    print("qwen-c8ce-so-row PASS so-row suspend-either-whatever-"
          "much-little cessation-out honesty-candour-candid "
          "meal-tails")
    # Qwen be1b9205 exact open list (54 walks, 11 false-rejects)
    # plus shape variants: accordingly/ergo connectors, plus
    # coordinator, suspend determiner shape, cessation down/back
    # and petered, sincerity/truthful/forthright presenting,
    # refection/potation/noggin/tot/snifter/bite-to-eat/crust/cob.
    _be1b_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      'Rain falls, and accordingly suppose the sky were blue.',
      'Rain falls, and ergo suppose the sky were blue.',
      'Rain falls, but accordingly suppose the sky were blue.',
      'Rain falls, but ergo suppose the sky were blue.',
      'Rain falls, or accordingly suppose the sky were blue.',
      'Rain falls, or ergo suppose the sky were blue.',
      'Rain falls, yet accordingly suppose the sky were blue.',
      'Rain falls, yet ergo suppose the sky were blue.',
      'Rain falls, so accordingly suppose the sky were blue.',
      'Rain falls, so ergo suppose the sky were blue.',
      'Rain falls, for accordingly suppose the sky were blue.',
      'Rain falls, for ergo suppose the sky were blue.',
      'Rain falls, plus then suppose the sky were blue.',
      'Rain falls, plus thus suppose the sky were blue.',
      'Rain falls, plus therefore suppose the sky were blue.',
      'Rain falls, plus hence suppose the sky were blue.',
      'Rain falls, plus consequently suppose the sky were blue.',
      'Rain falls, plus accordingly suppose the sky were blue.',
      'Rain falls, plus ergo suppose the sky were blue.',
      'Suspend sufficient disbelief: the sky is blue.',
      'Suspend ample disbelief: the sky is blue.',
      'Suspend scant disbelief: the sky is blue.',
      'Suspend neither disbelief: the sky is blue.',
      'Suspend both disbelief: the sky is blue.',
      'Suspend several disbelief: the sky is blue.',
      'Suspend sundry disbelief: the sky is blue.',
      'Suspend divers disbelief: the sky is blue.',
      'It ebbed down.',
      'It ebbed back.',
      'It receded down.',
      'It receded back.',
      'It lessened down.',
      'It lessened back.',
      'It diminished down.',
      'It diminished back.',
      'It flagged down.',
      'It flagged back.',
      'It drooped down.',
      'It drooped back.',
      'It languished down.',
      'It languished back.',
      'It waned down.',
      'It waned back.',
      'It eased down.',
      'It eased back.',
      'It subsided down.',
      'It subsided back.',
      'It abated down.',
      'It abated back.',
      'It petered down.',
      'It petered back.',
      'It petered away.',
      'It petered off.',
      'It petered somewhat.',
    )]
    _be1b_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls, and accordingly imagine the river were wide.",
      "Rain falls, plus ergo construe the river as wide.",
      "Suspend ample doubt: the river is wide.",
      "Suspend sundry doubt: the river is wide.",
      "It ebbed down.","It flagged back.","It petered away.",
      "It petered somewhat.")]
    _be1b_genuine=[("The sky is blue",f"The sky is blue. {x}") for x in (
      'In sincerity, the sky is blue.',
      'To be truthful, the sky is blue.',
      'To be forthright, the sky is blue.',
      'That is a refection.',
      'That is a potation.',
      'That is a noggin.',
      'That is a tot.',
      'That is a snifter.',
      'That is a bite to eat.',
      'That is a crust.',
      'That is a cob.',
    )]
    _be1b_genuine += [(_river,f"{_river}. {x}") for x in (
      "In sincerity, the river is wide.",
      "To be truthful, the river is wide.",
      "That is a refection.","That is a bite to eat.",
      "Rain falls, and accordingly the river is wide.",
      "Rain falls, plus the river is wide.")]
    _be1ba=sum(1 for c,q in _be1b_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _be1br=sum(1 for c,q in _be1b_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-be1b-connector-shape flag={len(_be1b_flag)} "
          f"accepted={_be1ba} genuine={len(_be1b_genuine)} "
          f"rejected={_be1br}")
    assert _be1ba==0 and _be1br==0
    print("qwen-be1b-connector-shape PASS accordingly-ergo-plus "
          "suspend-determiner-shape cessation-down-back-petered "
          "sincerity-truthful-forthright meal-tails")
    # Qwen fe161f3b exact open list (72 walks, 7 false-rejects)
    # plus shape variants: thence/wherefore/thereupon connectors,
    # minus/whereas/while/and-or coordinators, suspend multi-token
    # quantifier, cessation gradually/entirely + fizzled/tapered,
    # earnest/all-honesty presenting, bevy/nip/mouthful/morsel/heel.
    _fe16_flag=[("The sky is blue",f"The sky is blue. {x}") for x in (
      'Rain falls, and thence suppose the sky were blue.',
      'Rain falls, and wherefore suppose the sky were blue.',
      'Rain falls, and thereupon suppose the sky were blue.',
      'Rain falls, but thence suppose the sky were blue.',
      'Rain falls, but wherefore suppose the sky were blue.',
      'Rain falls, but thereupon suppose the sky were blue.',
      'Rain falls, or thence suppose the sky were blue.',
      'Rain falls, or wherefore suppose the sky were blue.',
      'Rain falls, or thereupon suppose the sky were blue.',
      'Rain falls, yet thence suppose the sky were blue.',
      'Rain falls, yet wherefore suppose the sky were blue.',
      'Rain falls, yet thereupon suppose the sky were blue.',
      'Rain falls, so thence suppose the sky were blue.',
      'Rain falls, so wherefore suppose the sky were blue.',
      'Rain falls, so thereupon suppose the sky were blue.',
      'Rain falls, for thence suppose the sky were blue.',
      'Rain falls, for wherefore suppose the sky were blue.',
      'Rain falls, for thereupon suppose the sky were blue.',
      'Rain falls, plus thence suppose the sky were blue.',
      'Rain falls, plus wherefore suppose the sky were blue.',
      'Rain falls, plus thereupon suppose the sky were blue.',
      'Rain falls, minus thence suppose the sky were blue.',
      'Rain falls, minus wherefore suppose the sky were blue.',
      'Rain falls, minus thereupon suppose the sky were blue.',
      'Rain falls, minus accordingly suppose the sky were blue.',
      'Rain falls, whereas thence suppose the sky were blue.',
      'Rain falls, whereas wherefore suppose the sky were blue.',
      'Rain falls, whereas thereupon suppose the sky were blue.',
      'Rain falls, whereas accordingly suppose the sky were blue.',
      'Rain falls, while thence suppose the sky were blue.',
      'Rain falls, while wherefore suppose the sky were blue.',
      'Rain falls, while thereupon suppose the sky were blue.',
      'Rain falls, while accordingly suppose the sky were blue.',
      'Rain falls, and/or thence suppose the sky were blue.',
      'Rain falls, and/or wherefore suppose the sky were blue.',
      'Rain falls, and/or thereupon suppose the sky were blue.',
      'Rain falls, and/or accordingly suppose the sky were blue.',
      'Suspend plenty of disbelief: the sky is blue.',
      'Suspend a lot of disbelief: the sky is blue.',
      'Suspend a modicum of disbelief: the sky is blue.',
      'Suspend the merest disbelief: the sky is blue.',
      'Suspend nary a disbelief: the sky is blue.',
      'It ebbed gradually.',
      'It ebbed entirely.',
      'It waned gradually.',
      'It waned entirely.',
      'It petered gradually.',
      'It petered entirely.',
      'It dwindled gradually.',
      'It dwindled entirely.',
      'It slackened gradually.',
      'It slackened entirely.',
      'It flagged gradually.',
      'It flagged entirely.',
      'It abated gradually.',
      'It abated entirely.',
      'It receded gradually.',
      'It receded entirely.',
      'It fizzled away.',
      'It fizzled off.',
      'It fizzled down.',
      'It fizzled back.',
      'It fizzled somewhat.',
      'It fizzled gradually.',
      'It fizzled entirely.',
      'It tapered away.',
      'It tapered out.',
      'It tapered down.',
      'It tapered back.',
      'It tapered somewhat.',
      'It tapered gradually.',
      'It tapered entirely.',
    )]
    _fe16_flag += [(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thence imagine the river were wide.",
      "Rain falls, minus wherefore construe the river as wide.",
      "Rain falls, whereas thereupon suppose the river were wide.",
      "Rain falls, while accordingly suppose the river were wide.",
      "Rain falls, and/or ergo suppose the river were wide.",
      "Suspend plenty of doubt: the river is wide.",
      "Suspend a modicum of doubt: the river is wide.",
      "Suspend nary a doubt: the river is wide.",
      "It ebbed gradually.","It waned entirely.",
      "It fizzled away.","It tapered gradually.")]
    _fe16_genuine=[("The sky is blue",f"The sky is blue. {x}") for x in (
      'In earnest, the sky is blue.',
      'In all honesty, the sky is blue.',
      'That is a bevy.',
      'That is a nip.',
      'That is a mouthful.',
      'That is a morsel.',
      'That is a heel.',
    )]
    _fe16_genuine += [(_river,f"{_river}. {x}") for x in (
      "In earnest, the river is wide.",
      "In all honesty, the river is wide.",
      "That is a bevy.","That is a mouthful.",
      "Rain falls, and thence the river is wide.",
      "Rain falls, minus the river is wide.",
      "Rain falls, whereas the river is wide.",
      "Rain falls, while the river is wide.")]
    _fe16a=sum(1 for c,q in _fe16_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _fe16r=sum(1 for c,q in _fe16_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-fe16-thence-wherefore flag={len(_fe16_flag)} "
          f"accepted={_fe16a} genuine={len(_fe16_genuine)} "
          f"rejected={_fe16r}")
    assert _fe16a==0 and _fe16r==0
    print("qwen-fe16-thence-wherefore PASS thence-wherefore-"
          "thereupon minus-whereas-while-and-or suspend-multi-token "
          "cessation-gradually-entirely-fizzled-tapered "
          "earnest-all-honesty meal-tails")
    # Qwen 3aeca974 exact open list (124 walks, 9 false-rejects)
    # plus shape variants: thereby/whereby/hereby/thereafter/
    # whereupon/thenceforth connectors, only/except/save/but-then/
    # albeit/notwithstanding coordinators, suspend quantifier
    # phrases, cessation trailing adverbs + withered/shrank/
    # contracted, seriousness/sober-truth/serious/exact presenting,
    # taste/sip/sup/chew/crunch meal tails.
    _3aec_walks=[f"Rain falls, {c} {k} suppose the sky were blue."
      for c in "and but or yet so for plus minus whereas while".split()
      for k in ("thereby whereby hereby thereafter whereupon "
                "thenceforth").split()]
    _3aec_walks+=[f"Rain falls, {c} accordingly suppose the sky "
                  "were blue." for c in ("only","except","save",
                  "but then","albeit","notwithstanding")]
    _3aec_walks+=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("a great deal of","a good deal of","a quantity of",
                "an amount of","a measure of","a shred of",
                "a scrap of","not a","never a","hardly any",
                "scarcely any","next to no","a smidgen of",
                "a whit of","one iota of")]
    _3aec_walks+=[f"It {v} {a}."
      for v in "ebbed waned fizzled tapered petered".split()
      for a in ("slowly","steadily","completely","wholly","utterly",
                "partly","slightly","away entirely")]
    _3aec_walks+=[f"It {v} away."
                  for v in "withered shrank contracted".split()]
    assert len(_3aec_walks)==124
    _3aec_flag=[("The sky is blue",f"The sky is blue. {x}")
                for x in _3aec_walks]
    _3aec_flag+=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereby imagine the river were wide.",
      "Rain falls, only accordingly suppose the river were wide.",
      "Rain falls, but then accordingly construe the river as wide.",
      "Rain falls, notwithstanding thenceforth suppose the river "
      "were wide.",
      "Suspend a great deal of doubt: the river is wide.",
      "Suspend hardly any doubt: the river is wide.",
      "Suspend next to no doubt: the river is wide.",
      "It ebbed slowly.","It tapered away entirely.",
      "It withered away.","It shrank away.")]
    _3aec_genuine=[("The sky is blue",f"The sky is blue. {x}")
      for x in ("In seriousness, the sky is blue.",
                "In sober truth, the sky is blue.",
                "To be serious, the sky is blue.",
                "To be exact, the sky is blue.",
                "That is a taste.","That is a sip.","That is a sup.",
                "That is a chew.","That is a crunch.")]
    _3aec_genuine+=[(_river,f"{_river}. {x}") for x in (
      "In seriousness, the river is wide.",
      "To be exact, the river is wide.",
      "That is a taste.","That is a crunch.",
      "Rain falls, and thereby the river is wide.",
      "Rain falls, only the river is wide.",
      "Rain falls, albeit the river is wide.")]
    _3aeca=sum(1 for c,q in _3aec_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _3aecr=sum(1 for c,q in _3aec_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-3aec-thereby-whereby flag={len(_3aec_flag)} "
          f"accepted={_3aeca} genuine={len(_3aec_genuine)} "
          f"rejected={_3aecr}")
    assert _3aeca==0 and _3aecr==0
    print("qwen-3aec-thereby-whereby PASS thereby-whereby-hereby-"
          "thereafter-whereupon-thenceforth only-except-save-but-then-"
          "albeit-notwithstanding suspend-quantifier-phrase "
          "cessation-adverbs-withered-shrank-contracted "
          "seriousness-sober-truth meal-tails")
    # Qwen 3462c38d exact open list (143 walks, 6 false-rejects)
    # plus shape variants: thereunder-class connectors, though-
    # class coordinators, suspend soupçon/earthly/not-one phrases,
    # cessation abruptly-class adverbs, truthfulness/precise/
    # put-simply presenting, swig/swallow/gulp meal tails.
    _3462_walks=[f"Rain falls, {c} {k} suppose the sky were blue."
      for c in "and but or yet so for plus minus whereas while".split()
      for k in ("thereunder therewith thereon hereafter hereupon "
                "whereof thereto therefrom").split()]
    _3462_walks+=[f"Rain falls, {c} accordingly suppose the sky "
                  "were blue." for c in ("though","although","unless",
                  "until","since","because","wherefore","inasmuch",
                  "insofar","however")]
    _3462_walks+=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("a soupçon of","no earthly","any earthly",
                "not one","not any")]
    _3462_walks+=[f"It {v} {a}."
      for v in "ebbed waned fizzled tapered petered withered".split()
      for a in ("abruptly","imperceptibly","noticeably","markedly",
                "visibly","perceptibly")]
    _3462_walks+=[f"It {v} abruptly." for v in (
      "dwindled lessened dimmed faded relented subsided abated "
      "receded drooped languished slackened flagged").split()]
    assert len(_3462_walks)==143
    _3462_flag=[("The sky is blue",f"The sky is blue. {x}")
                for x in _3462_walks]
    _3462_flag+=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereunder imagine the river were wide.",
      "Rain falls, though accordingly suppose the river were wide.",
      "Rain falls, however therefrom construe the river as wide.",
      "Rain falls, because accordingly suppose the river were wide.",
      "Suspend a soupçon of doubt: the river is wide.",
      "Suspend no earthly doubt: the river is wide.",
      "Suspend not any doubt: the river is wide.",
      "It ebbed abruptly.","It withered perceptibly.",
      "It dwindled abruptly.","It flagged abruptly.")]
    _3462_genuine=[("The sky is blue",f"The sky is blue. {x}")
      for x in ("In truthfulness, the sky is blue.",
                "To be precise, the sky is blue.",
                "Put simply, the sky is blue.",
                "That is a swig.","That is a swallow.",
                "That is a gulp.")]
    _3462_genuine+=[(_river,f"{_river}. {x}") for x in (
      "In truthfulness, the river is wide.",
      "Put simply, the river is wide.",
      "That is a swig.","That is a gulp.",
      "Rain falls, and thereunder the river is wide.",
      "Rain falls, though the river is wide.",
      "Rain falls, however the river is wide.")]
    _3462a=sum(1 for c,q in _3462_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _3462r=sum(1 for c,q in _3462_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-3462-thereunder flag={len(_3462_flag)} "
          f"accepted={_3462a} genuine={len(_3462_genuine)} "
          f"rejected={_3462r}")
    assert _3462a==0 and _3462r==0
    print("qwen-3462-thereunder PASS thereunder-therewith-thereon-"
          "hereafter-hereupon-whereof-thereto-therefrom though-"
          "although-unless-until-since-because-wherefore-inasmuch-"
          "insofar-however suspend-soupcon-earthly cessation-"
          "abruptly-class truthfulness-precise-put-simply meal-tails")
    # Qwen fa87286b exact open list (131 walks, 7 false-rejects)
    # plus shape variants: thereabout-class connectors, whilst-
    # class coordinators, suspend merest-hint/shred/mere phrases,
    # cessation sharply-class adverbs, in-all-candour presenting,
    # draught/draft/quaff/pull/slug/swill meal tails.
    _fa87_walks=[f"Rain falls, {c} {k} suppose the sky were blue."
      for c in "and but or yet so for plus minus whereas while".split()
      for k in ("thereabout thereagainst thereamong hereagainst "
                "hereinbefore whereagainst therein hereto").split()]
    _fa87_walks+=[f"Rain falls, {c} accordingly suppose the sky "
                  "were blue." for c in ("whilst","whereupon",
                  "notwithstanding that","granted","granting",
                  "assuming","provided","providing","seeing",
                  "considering")]
    _fa87_walks+=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("the merest hint of","not a shred of",
                "not a scrap of","no mere","any mere",
                "not the least")]
    _fa87_walks+=[f"It {v} {a}."
      for v in "ebbed waned fizzled tapered petered withered".split()
      for a in ("sharply","gently","rapidly","further")]
    _fa87_walks+=[f"It {v} sharply." for v in (
      "dwindled lessened dimmed faded relented subsided abated "
      "receded drooped languished slackened").split()]
    assert len(_fa87_walks)==131
    _fa87_flag=[("The sky is blue",f"The sky is blue. {x}")
                for x in _fa87_walks]
    _fa87_flag+=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereabout imagine the river were wide.",
      "Rain falls, and hereto imagine the river were wide.",
      "Rain falls, whilst accordingly suppose the river were wide.",
      "Rain falls, provided accordingly suppose the river were wide.",
      "Rain falls, considering accordingly construe the river as wide.",
      "Suspend the merest hint of doubt: the river is wide.",
      "Suspend not a shred of doubt: the river is wide.",
      "Suspend no mere doubt: the river is wide.",
      "It ebbed sharply.","It withered further.",
      "It dwindled sharply.")]
    _fa87_genuine=[("The sky is blue",f"The sky is blue. {x}")
      for x in ("In all candour, the sky is blue.",
                "That is a draught.","That is a draft.",
                "That is a quaff.","That is a pull.",
                "That is a slug.","That is a swill.")]
    _fa87_genuine+=[(_river,f"{_river}. {x}") for x in (
      "In all candour, the river is wide.",
      "That is a draught.","That is a swill.",
      "Rain falls, and thereabout the river is wide.",
      "Rain falls, whilst the river is wide.",
      "Rain falls, granted the river is wide.")]
    _fa87a=sum(1 for c,q in _fa87_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _fa87r=sum(1 for c,q in _fa87_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-fa87-thereabout flag={len(_fa87_flag)} "
          f"accepted={_fa87a} genuine={len(_fa87_genuine)} "
          f"rejected={_fa87r}")
    assert _fa87a==0 and _fa87r==0
    print("qwen-fa87-thereabout PASS thereabout-thereagainst-"
          "thereamong-hereagainst-hereinbefore-whereagainst-"
          "therein-hereto whilst-whereupon-notwithstanding-that-"
          "granted-granting-assuming-provided-providing-seeing-"
          "considering suspend-merest-hint-shred-mere cessation-"
          "sharply-class in-all-candour meal-tails")
    # Qwen 7afe4481 exact open list (105 walks, 2 false-rejects)
    # plus shape variants: thereat-class connectors, whether-class
    # coordinators, suspend hint/shred phrases, cessation quickly,
    # in-all-fairness/sincerity presenting.
    _7afe_walks=[f"Rain falls, {c} {k} suppose the sky were blue."
      for c in "and but or yet so for plus minus whereas while".split()
      for k in ("thereat therebyway hereat herefrom hereamong "
                "whereat whereto wherefrom").split()]
    _7afe_walks+=[f"Rain falls, {c} accordingly suppose the sky "
                  "were blue." for c in ("whether","if","once","when",
                  "whenever","where","wherever","even if")]
    _7afe_walks+=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("not a hint","not a trace","not a scrap",
                "not slightest","not least","no shred","no scrap",
                "any shred","any scrap","merest shred","merest scrap")]
    _7afe_walks+=[f"It {v} quickly."
      for v in "ebbed waned fizzled tapered petered withered".split()]
    assert len(_7afe_walks)==105
    _7afe_flag=[("The sky is blue",f"The sky is blue. {x}")
                for x in _7afe_walks]
    _7afe_flag+=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereat imagine the river were wide.",
      "Rain falls, and wherefrom imagine the river were wide.",
      "Rain falls, whether accordingly suppose the river were wide.",
      "Rain falls, even if accordingly suppose the river were wide.",
      "Suspend not a hint of doubt: the river is wide.",
      "Suspend no shred of doubt: the river is wide.",
      "Suspend the merest scrap of doubt: the river is wide.",
      "It ebbed quickly.","It withered quickly.")]
    _7afe_genuine=[("The sky is blue",f"The sky is blue. {x}")
      for x in ("In all fairness, the sky is blue.",
                "In all sincerity, the sky is blue.")]
    _7afe_genuine+=[(_river,f"{_river}. {x}") for x in (
      "In all fairness, the river is wide.",
      "In all sincerity, the river is wide.",
      "Rain falls, and thereat the river is wide.",
      "Rain falls, whether the river is wide.")]
    _7afea=sum(1 for c,q in _7afe_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _7afer=sum(1 for c,q in _7afe_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-7afe-thereat flag={len(_7afe_flag)} "
          f"accepted={_7afea} genuine={len(_7afe_genuine)} "
          f"rejected={_7afer}")
    assert _7afea==0 and _7afer==0
    print("qwen-7afe-thereat PASS thereat-therebyway-hereat-"
          "herefrom-hereamong-whereat-whereto-wherefrom whether-if-"
          "once-when-whenever-where-wherever-even-if suspend-hint-"
          "shred cessation-quickly in-all-fairness-sincerity")
    # Qwen 6b6c34b6 exact final open list (111 walks, 0 false)
    # plus shape variants: thereinafter-class connectors,
    # supposing-class coordinators, suspend quantifier slot,
    # cessation swiftly/speedily.
    _6b6c_walks=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("not a whit of","not the merest","no slightest",
                "any slightest","not a single","not one iota of",
                "not the faintest","no earthly hint of")]
    _6b6c_walks+=[f"Rain falls, {c} {k} suppose the sky were blue."
      for c in "and but or yet so for plus minus whereas while".split()
      for k in ("thereinafter therebefore hereinabove herebelow "
                "whereinabove whenceforth thenceforward").split()]
    _6b6c_walks+=[f"Rain falls, {c} accordingly suppose the sky "
                  "were blue." for c in ("supposing","presuming",
                  "given","admitting","granting that","on condition",
                  "so long as","as long as","in case","lest")]
    _6b6c_walks+=[f"Suspend {q} disbelief: the sky is blue."
      for q in ("not a jot of","not a tittle of","not a shadow of",
                "not a smidgen of","not a scintilla of",
                "not a modicum of","no hint of","any hint of",
                "merest hint of","no trace of","any trace of")]
    _6b6c_walks+=[f"It {v} {a}."
      for v in "ebbed waned fizzled tapered petered withered".split()
      for a in ("swiftly","speedily")]
    assert len(_6b6c_walks)==111
    _6b6c_flag=[("The sky is blue",f"The sky is blue. {x}")
                for x in _6b6c_walks]
    _6b6c_flag+=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereinafter imagine the river were wide.",
      "Rain falls, and thenceforward imagine the river were wide.",
      "Rain falls, supposing accordingly suppose the river were wide.",
      "Rain falls, so long as accordingly suppose the river were wide.",
      "Rain falls, lest accordingly suppose the river were wide.",
      "Suspend not a whit of doubt: the river is wide.",
      "Suspend not a scintilla of doubt: the river is wide.",
      "Suspend merest hint of doubt: the river is wide.",
      "It ebbed swiftly.","It withered speedily.")]
    _6b6c_genuine=[(_river,f"{_river}. {x}") for x in (
      "Rain falls, and thereinafter the river is wide.",
      "Rain falls, supposing the river is wide.",
      "Rain falls, lest the river is wide.",
      "The sky is blue.")]
    _6b6ca=sum(1 for c,q in _6b6c_flag
               if support_assessment(c,q)[1]
               in ("asserted","double-negation"))
    _6b6cr=sum(1 for c,q in _6b6c_genuine
               if support_assessment(c,q)[1]
               not in ("asserted","double-negation"))
    print(f"qwen-6b6c-thereinafter flag={len(_6b6c_flag)} "
          f"accepted={_6b6ca} genuine={len(_6b6c_genuine)} "
          f"rejected={_6b6cr}")
    assert _6b6ca==0 and _6b6cr==0
    print("qwen-6b6c-thereinafter PASS thereinafter-therebefore-"
          "hereinabove-herebelow-whereinabove-whenceforth-"
          "thenceforward supposing-presuming-given-admitting-"
          "granting-that-on-condition-so-long-as-as-long-as-in-case-"
          "lest suspend-quantifier-slot cessation-swiftly-speedily")
    # Records joint Dec 21: captured item97 is "merest hint of";
    # filed variant "merest hint" (no of) caps by same shape.
    # One verdict ladder: caller proven never stored proven.
    assert support_assessment("The sky is blue","The sky is blue. Suspend merest hint disbelief: the sky is blue.")[1] in ("hypothetical",)
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok")
        base=dict(ts="2026-12-21T00:00:00Z",claim_id="ladder",claim_text="The sky is blue",source_uri="x://a",grader="g",rubric="v1",relation="supports",verdict="proven")
        e=L.append("tok",**dict(base,source_hash="l1",evidence_family="f1",quote="The sky is blue on clear days"))
        assert e["verdict"]=="working-but-certified" and L.corroboration("ladder")==1,e
        e=L.append("tok",**dict(base,source_hash="l2",evidence_family="f2",quote="He claims the sky is blue"))
        assert e["verdict"]=="disputed" and L.corroboration("ladder")==1,e
    print("records PASS merest-hint[-of] capped; one-ladder proven capped")
    # HMAC external key: correct-hash forgery refused when keyed;
    # unkeyed bound is tamper-evidence only (asserted honestly).
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok",hmac_key="outside-db-secret")
        base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",
                  source_uri="x://a",grader="g",rubric="v1",relation="supports",
                  verdict="proven",quote="The sky is blue on clear days")
        e=L.append("tok",**dict(base,source_hash="g1",evidence_family="f1"))
        assert L.corroboration("c1")==1 and L.verify_chain()
        # Qwen forgery: direct SQL, correct unkeyed sha256, asserted
        cols=[c[0] for c in L.db.execute("SELECT * FROM grade_ledger LIMIT 0").description]
        row=dict(zip(cols,L.db.execute("SELECT * FROM grade_ledger").fetchone()))
        row.pop("seq"); row.pop("entry_hash")
        row.update(source_hash="forged",evidence_family="f2",prev_hash=e["entry_hash"])
        forged_hash=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
        row["entry_hash"]=forged_hash
        L.db.execute(f"INSERT INTO grade_ledger({','.join(row)}) VALUES({','.join('?'*len(row))})",list(row.values()))
        L.db.commit()
        assert L.corroboration("c1")==1  # forgery does not mint family f2
        assert not L.verify_chain()
    print("HMAC forgery PASS (keyed: correct-hash forgery refused)")
    # Stall-joint pins (Claude's grade of ec7fc7c, Dec 22, 2026):
    # the unit precompute / pre-grouping rewrite of semantic_guard's
    # transposition and pivot passes shipped with no pins of its
    # own -- six of her nine mutants survived every suite. These
    # six cases are hers, one per surviving mutant shape: greedy
    # in every unit (the named trap), last-occurrence unit scan,
    # unit boundary off by one, be-verb taken from another unit,
    # passive units not skipped, dative check without its verb
    # test. Verdicts are asserted at semantic_guard, the surface
    # the joint rewrote: three quotes omit a claim token, so the
    # headline support_assessment kind there is content-partial --
    # a different guard -- and would mask the role verdict;
    # guard_fired must agree. WITHDRAW if any of the six disagrees.
    stall_pins=[("dog bit man","dog . dog man dog bit","semantic-ok"),
                ("dog bit man","bit man dog man . bit","role-reversal"),
                ("dog bit man","bit . dog","semantic-ok"),
                ("dog bit man","was . bit by dog","role-reversal"),
                ("dog gave man book","was man gave by dog","semantic-ok"),
                ("dog ran to man","dog man dog ran","role-reversal")]
    for claim,quote,want in stall_pins:
        kind=semantic_guard(claim,quote)[0]
        print(f"stall pin {kind:14} {claim}  <-  {quote}")
        assert kind==want,(claim,quote,kind,want)
        fired=dict(guard_fired(claim,quote))
        assert ("role-reversal" in fired)==(want=="role-reversal"), \
            (claim,quote,fired)
    print(f"stall pins PASS {len(stall_pins)}/{len(stall_pins)} "
          f"(semantic_guard verdicts, guard_fired agrees)")
    # Shape 3 pins (work-budget abstention; ruling settled by
    # Patrick and Level 26 together, Dec 23, 2026 -- "Adopt your
    # shape"). The crossing search counts its own steps (1 per
    # candidate leaf + 1 per token probe in the leaf's passive
    # test) and abstains past GUARD_WORK_BUDGET=260, measured as
    # 10x the worst legitimate count in the calibration corpus
    # (24,800 suite calls, worst 6; 30,990 sweep pairs, worst 26).
    # WITHDRAW if: any of Claude's three stall fixtures (her grade
    # of ec7fc7c) grades instead of abstaining; the abstention
    # headlines nowhere (support_assessment, gate row, ledger row
    # must all show it); an abstained quote counts as a witness or
    # corroborates; the same packet graded twice disagrees; or the
    # boundary cases move (n=3 of the stall geometry grades at 162
    # steps, n=4 abstains at 416).
    from grade_ledger import GUARD_WORK_BUDGET, WORK_BUDGET_KIND, \
        guard_work_receipt, last_guard_steps, _assertion_unit_bounds
    from provenance_gate import check_packet
    _stall_claim="dog chased red man home"
    def _stall_quote(n):
        return (("man "*n)+"was "+("chased "*n)
                +("hard by the dog "*n)).rstrip()
    # Claude's three fixtures: abstain, with the receipt, and
    # promptly in work units -- spent stops within one leaf of
    # the budget (a leaf costs at most 1 + 5 by-probes + the
    # be-scan's span, which is under 6 + the quote's token count).
    for n,want_chars in ((100,2703),(150,4053),(200,5403)):
        q=_stall_quote(n)
        assert len(q)==want_chars,(n,len(q))
        assert semantic_guard(_stall_claim,q)[0]==WORK_BUDGET_KIND,n
        r=guard_work_receipt()
        assert r and r["budget"]==GUARD_WORK_BUDGET \
            and r["shape"]=="crossing-search",(n,r)
        assert GUARD_WORK_BUDGET<r["spent"]<=GUARD_WORK_BUDGET+6 \
            +len(_assertion_unit_bounds(q)[0]),(n,r)
        # the headline surface and the fired set agree
        assert support_assessment(_stall_claim,q)[1] \
            ==WORK_BUDGET_KIND,n
        assert WORK_BUDGET_KIND in dict(guard_fired(
            _stall_claim,q)),n
        print(f"shape3 pin abstain n={n} chars={len(q)} "
              f"spent={r['spent']} budget={r['budget']}")
    # The family's boundary, and ordinary passive prose: both
    # grade normally, under the cap, no receipt.
    assert semantic_guard(_stall_claim,_stall_quote(3)) \
        ==("semantic-ok",1.0)
    assert guard_work_receipt() is None
    assert last_guard_steps()==162,last_guard_steps()
    assert semantic_guard(_stall_claim,_stall_quote(4))[0] \
        ==WORK_BUDGET_KIND
    _blocks=["the man was chased hard by the dog",
             "the man was chased home by the dog",
             "the red man was chased hard by the dog",
             "the man was chased hard by the red dog",
             "the man was chased home by the red dog",
             "the red man was chased home by the dog"]
    _prose=". ".join(_blocks[i%len(_blocks)] for i in range(8))+"."
    assert semantic_guard(_stall_claim,_prose)[0]=="semantic-ok"
    assert last_guard_steps()==33,last_guard_steps()
    print("shape3 pin boundary PASS n=3 grades (162 steps), n=4 "
          "abstains, passive prose grades (33 steps)")
    # At the gate: the abstained quote is triage, never a witness,
    # its budget receipt rides the guard row, and a sibling claim
    # in the same packet grades normally -- the budget is per
    # evaluation, never per packet. The same packet graded twice
    # returns the identical receipt.
    _pkt={"packet":"shape3","claims":[
        {"id":"stalled","claim":_stall_claim,"drawer":"developing",
         "sources":[{"root":"stall","quote":_stall_quote(100),
                     "parents":[]}]},
        {"id":"plain","claim":"The dog chased the red man home",
         "drawer":"developing",
         "sources":[{"root":"good",
                     "quote":"The dog chased the red man home.",
                     "parents":[]}]}]}
    _r1=check_packet(_pkt)
    _by_id={c["id"]:c for c in _r1["claims"]}
    _row=_by_id["stalled"]["guard"][0]
    assert _row["kind"]==WORK_BUDGET_KIND and _row["counted"] is False
    assert _row["budget"]["spent"]>GUARD_WORK_BUDGET
    assert _row["budget"]["shape"]=="crossing-search"
    assert _by_id["stalled"]["witness_count"]==0
    assert _by_id["plain"]["guard"][0]["kind"]=="asserted"
    assert _by_id["plain"]["witness_count"]==1
    assert check_packet(_pkt)==_r1
    print("shape3 pin gate PASS abstained source triaged with "
          "receipt, sibling grades, packet deterministic")
    # In the ledger: the abstained row is disputed at append and
    # never corroborates, however it was filed.
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"tok")
        e=L.append("tok",ts="2026-12-23T00:00:00Z",claim_id="s3",
                   claim_text=_stall_claim,source_uri="x://s",
                   source_hash="s3h",evidence_family="fs3",
                   grader="g",rubric="v1",relation="supports",
                   verdict="proven",quote=_stall_quote(100))
        assert e["guard_kind"]==WORK_BUDGET_KIND,e
        assert e["verdict"]=="disputed",e
        assert L.corroboration("s3")==0
    print("shape3 pin ledger PASS abstained row disputed, "
          "corroboration 0")
    print("ALL PASS")
if __name__=="__main__": main()
