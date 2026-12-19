#!/usr/bin/env python3
"""Assertion-guard suite: Qwen six + 60 varied + support-0 drawer exclusion.
Withdrawal rule (pre-stated): if genuine supports are falsely rejected
(score<0.5) at >5%, or any non-assertion exceeds its ceiling, this guard
fails and must be withdrawn/reworked, not tuned quietly."""
import sqlite3, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from grade_ledger import GradeLedger, support_score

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
def main():
    genuine=[]; cases=0
    for claim,neg in CLAIMS:
        low=claim[0].lower()+claim[1:]
        checks=[("genuine",claim+" today.",0.9,None),
                ("negated",neg,None,0.35),
                ("semantic",f"It is false that {low}",None,0.0),
                ("attribution",f"She claims {low}",None,0.30),
                ("question",f"Is it true that {low}?",None,0.0),
                ("hypothetical",f"If {low}, we will celebrate",None,0.30)]
        for name,quote,floor,ceil in checks:
            s=support_score(claim,quote); cases+=1
            print(f"{name:12} {s:.4f}  {claim}  <-  {quote}")
            if floor is not None:
                genuine.append(s); assert s>=floor,(name,claim,s)
            if ceil is not None: assert s<=ceil,(name,claim,s,ceil)
    false_rej=sum(1 for s in genuine if s<0.5)/len(genuine)
    print(f"varied cases={cases} genuine={len(genuine)} false_rejection={false_rej:.1%}")
    assert false_rej<=0.05
    # content floor / thin claim
    assert support_score("blue","The sky is blue")<=0.35
    assert support_score("The sky is blue","The sky is")<=0.25
    assert support_score("The sky is blue","The sky is blue and...")<=0.30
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
    print("ALL PASS")
if __name__=="__main__": main()
