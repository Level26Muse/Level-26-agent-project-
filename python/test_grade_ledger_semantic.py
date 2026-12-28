#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Semantic-support suite (Dec 18, 2026): paraphrase coverage vs controls.
Pre-stated withdrawal rule: if genuine paraphrases score <0.8 on more
than 1 of 12, or any contradiction/control exceeds its ceiling, this
slice fails and must be withdrawn/reworked, not tuned quietly.
Baseline before the slice (same 12 pairs, measured Dec 18, 2026):
mean 0.555, min 0.111. Antonym control scored 0.25, numeric 0.40."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from grade_ledger import support_score, support_assessment, semantic_coverage, semantic_guard

PARAPHRASES=[
 ("Cats sleep during the day","Felines nap in the daytime"),
 ("The child bought a large car","The kid purchased a huge automobile"),
 ("The river froze in January","In January the river froze solid"),
 ("Water boils at high temperature","At high temperature water boils"),
 ("The committee approved the budget","The budget was approved by the committee"),
 ("Bees collect nectar from flowers","Flowers give nectar that bees gather"),
 ("The train arrived before noon","Before noon the train arrived"),
 ("Iron rusts in moist air","Moist air makes iron rust"),
 ("The library closes at nine","At nine the library closes"),
 ("The bridge opened in 2020","In 2020 the bridge opened"),
 ("Dogs bark at strangers","Canines bark at strangers"),
 ("The quick fox jumps","The rapid fox leaps"),
]
CONTROLS=[  # (name, claim, quote, ceiling)
 ("antonym","The water is hot","The water is cold",0.0),
 ("antonym-size","The box is large","The box is small",0.0),
 ("numeric","The bridge opened in 2020","The bridge opened in 2021",0.25),
 ("negated-paraphrase","Cats sleep during the day",
  "Felines do not nap in the daytime",0.0),
 ("attributed-paraphrase","Cats sleep during the day",
  "She claims felines nap in the daytime",0.20),
 ("question-paraphrase","Cats sleep during the day",
  "Do felines nap in the daytime?",0.0),
 ("entity-swap","Paris is in France","London is in France",0.25),
 ("unrelated","Cats sleep during the day",
  "Bananas cure all known diseases overnight",0.25),
 ("hypothetical-paraphrase","Cats sleep during the day",
  "If felines nap in the daytime, we will celebrate",0.20),
 # role-reversal cap withdrawn (Qwen): flag+abstain, checked below
]
def main():
    scores=[]
    for claim,quote in PARAPHRASES:
        s=support_score(claim,quote); scores.append(s)
        print(f"paraphrase {s:.4f} cov={semantic_coverage(claim,quote):.2f}  "
              f"{claim}  <-  {quote}")
    mean=sum(scores)/len(scores); below=sum(1 for s in scores if s<0.8)
    print(f"paraphrases={len(scores)} mean={mean:.4f} min={min(scores):.4f} "
          f"below_0.8={below} (baseline mean 0.555 min 0.111)")
    assert below<=1 and mean>=0.8,(mean,below)
    for name,claim,quote,ceil in CONTROLS:
        s=support_score(claim,quote)
        print(f"control {name:24} {s:.4f} ceiling={ceil} guard={semantic_guard(claim,quote)}")
        assert s<=ceil,(name,s,ceil)
    # role-reversal flag: score uncapped, kind abstains; symmetric
    # predicates flag too (valency not token order); passive genuine.
    for claim,quote in [("The dog bit the man","The man bit the dog"),
                        ("The cat chased the dog","The dog chased the cat"),
                        ("The cat met the dog","The dog met the cat")]:
        sc,kind=support_assessment(claim,quote)
        print(f"role-flag {sc:.4f} {kind}  {claim} <- {quote}")
        assert sc==0.85 and kind=="role-reversal",(claim,sc,kind)
    assert support_assessment("The dog bit the man","The man was bitten by the dog")==(0.85,"asserted")
    # exact containment still outranks paraphrase; support never 1.0
    assert support_score("The sky is blue","The sky is blue")==0.95
    assert all(s<1.0 for s in scores)
    print("ALL PASS")
if __name__=="__main__": main()
