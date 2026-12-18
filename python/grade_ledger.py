#!/usr/bin/env python3
"""Grade ledger skeleton — reconstructed Dec 18, 2026 from Grok design.

Provenance: Grok's minimal skeleton was reported in browser handoff;
verbatim code was not in inherited context. This is a faithful
reconstruction from filed design, not claimed byte-verbatim Grok code:
one append-only table, hash-chained, feeding system sole writer,
Dot/birds read-only reorder, corroboration by evidence family,
support score <1.0, measured relatedness, negation/paraphrase/
duplicate/tamper probes.
"""
import hashlib, json, re, sqlite3, tempfile
from pathlib import Path

VERDICTS={"proven","working-but-certified","disputed","refused"}
# Negation hardening (Dec 18, 2026, Patrick's lean: negation before Dot
# wiring). Grok's skeleton score was containment-only: probed exact —
# positive 0.6, strong-neg 0.0, weak-neg 0.0, absent 0.0, hedging 0.6,
# paraphrase 0.0, but short claim "blue" vs "not blue" scored 0.6
# (false positive: containment inside a negated span). The keeper
# reconstruction's first cut was global negation_flip: any negator
# anywhere zeroed support ("Not sure, but the sky is blue" -> 0.0,
# a false zero). Replacement: deterministic window assessment.
# Span = contiguous claim occurrence in quote, else min/max positions
# of claim tokens present. Strong negator inside span or <=2 tokens
# before it, unmatched in claim (or claim negated, quote window not)
# -> factor 0. Weak negator (hardly/barely/...) in window -> 0.4.
# Distant strong negator 3-4 tokens before span -> 0.35 (hedging
# distance, not a flip). Hedge words -> 0.85 (unlikely -> 0.5).
# Idioms "no doubt / not only / no question" are not negations.
STRONG_NEG={"not","no","never","none","cannot","can't","won't","isn't",
 "aren't","doesn't","don't","didn't","wasn't","weren't","without"}
WEAK_NEG={"hardly","barely","scarcely","rarely","seldom"}
HEDGE={"maybe","perhaps","possibly","might","may","could","probably","likely"}
NEG=STRONG_NEG
def norm(s): return " ".join(re.findall(r"[a-z0-9']+",s.lower()))
def token_list(s): return norm(s).split()
def tokens(s): return set(token_list(s))
def relatedness(a,b):
    A,B=tokens(a),tokens(b)
    return round(len(A&B)/len(A|B),4) if A|B else 0.0
def _span(claim_t,quote_t):
    n=len(claim_t)
    for i in range(len(quote_t)-n+1):
        if quote_t[i:i+n]==claim_t: return i,i+n-1
    pos=[i for i,t in enumerate(quote_t) if t in set(claim_t)]
    return (min(pos),max(pos)) if pos else None
def negation_assessment(claim,quote):
    """Return (kind, factor): none/strong/weak/distant/hedge."""
    ct,qt=token_list(claim),token_list(quote)
    span=_span(ct,qt)
    if span is None: return ("absent",1.0)  # base score already ~0
    lo,hi=span
    # strip idiom negators in quote
    qt2=list(qt)
    for i in range(len(qt2)-1):
        if (qt2[i],qt2[i+1]) in {("no","doubt"),("not","only"),("no","question")}:
            qt2[i]="_idiom_"
    claim_strong=bool(set(ct)&STRONG_NEG)
    window=range(max(0,lo-4),hi+1)
    strong_at=[i for i in window if qt2[i] in STRONG_NEG]
    if claim_strong and not strong_at:
        # claim negated, quote window asserts it plainly: flip,
        # but only when overlap is real (span from shared tokens)
        if relatedness(claim,quote)>=0.3: return ("strong",0.0)
    if not claim_strong and strong_at:
        if any(lo-2<=i<=hi for i in strong_at): return ("strong",0.0)
        return ("distant",0.35)
    if not (set(ct)&WEAK_NEG) and any(qt2[i] in WEAK_NEG for i in window):
        return ("weak",0.4)
    if "unlikely" in qt2[max(0,lo-4):hi+1] and "unlikely" not in ct:
        return ("hedge",0.5)
    if not (set(ct)&HEDGE) and any(qt2[i] in HEDGE for i in window):
        return ("hedge",0.85)
    return ("none",1.0)
def negation_flip(claim,quote):  # back-compat: strong flip only
    return negation_assessment(claim,quote)[0]=="strong"
def support_score(claim,quote):
    if norm(claim) and norm(claim) in norm(quote): base=0.95
    else: base=min(0.85, relatedness(claim,quote))  # never 1.0
    kind,factor=negation_assessment(claim,quote)
    return round(base*factor,4)

class GradeLedger:
    def __init__(self,path,writer_token):
        self.db=sqlite3.connect(path); self.writer_token=writer_token
        self.db.execute("""CREATE TABLE IF NOT EXISTS grade_ledger(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, claim_id TEXT,
        claim_text TEXT, source_uri TEXT, source_hash TEXT,
        evidence_family TEXT, grader TEXT, rubric TEXT, verdict TEXT,
        support REAL, relatedness REAL, relation TEXT,
        prev_hash TEXT, entry_hash TEXT UNIQUE)""")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
    def append(self,token,**e):
        if token!=self.writer_token: raise PermissionError("feeding system is sole writer")
        if e["verdict"] not in VERDICTS: raise ValueError(e["verdict"])
        e["support"]=support_score(e["claim_text"],e.pop("quote"))
        e["relatedness"]=relatedness(e["claim_text"],e.get("related_to",""))
        if e["support"]==0.0 and e["verdict"]=="proven": e["verdict"]="disputed"
        dup=self.db.execute("SELECT 1 FROM grade_ledger WHERE claim_id=? AND source_hash=? AND grader=?",(e["claim_id"],e["source_hash"],e["grader"])).fetchone()
        if dup: raise ValueError("duplicate: echo is not corroboration")
        prev=self.db.execute("SELECT entry_hash FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        e["prev_hash"]=prev[0] if prev else "GENESIS"
        e.pop("related_to",None)
        e["entry_hash"]=hashlib.sha256(json.dumps(e,sort_keys=True).encode()).hexdigest()
        cols=list(e); self.db.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[e[c] for c in cols]); self.db.commit()
        return e
    def corroboration(self,claim_id):
        return self.db.execute("SELECT COUNT(DISTINCT evidence_family) FROM grade_ledger WHERE claim_id=? AND verdict IN ('proven','working-but-certified')",(claim_id,)).fetchone()[0]
    def reorder(self,claim_ids):  # Dot/birds: read-only salience reorder
        return sorted(claim_ids,key=lambda c:-self.corroboration(c))
    def verify_chain(self):
        prev="GENESIS"
        for row in self.db.execute("SELECT * FROM grade_ledger ORDER BY seq"):
            d=dict(zip([c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description],row))
            if d["prev_hash"]!=prev: return False
            h=d.pop("entry_hash"); d.pop("seq")
            if hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()!=h: return False
            prev=h
        return True

def self_test():
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"feeding-only"); base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",source_uri="plant://sky",source_hash="h1",evidence_family="weather",grader="grok",rubric="v1",verdict="proven",quote="The sky is blue on clear days",relation="supports")
        e=L.append("feeding-only",**base); assert e["support"]==0.95 and e["support"]<1.0; print("support<1 PASS",e["support"])
        try: L.append("feeding-only",**base); assert False
        except ValueError: print("duplicate refused PASS")
        neg=dict(base,claim_id="c2",claim_text="The sky is not blue",source_hash="h2",quote="The sky is blue")
        e2=L.append("feeding-only",**neg); assert e2["support"]==0.0 and e2["verdict"]=="disputed"; print("negation downgraded PASS")
        para=dict(base,claim_id="c3",claim_text="Blue sky overhead",source_hash="h3",quote="The sky is blue",related_to="The sky is blue")
        e3=L.append("feeding-only",**para); assert 0<e3["relatedness"]<1 and e3["support"]<0.95; print("paraphrase measured, not containment PASS",e3["relatedness"],e3["support"])
        assert L.corroboration("c1")==1; print("corroboration families PASS")
        assert L.verify_chain(); print("hash chain PASS")
        # tamper: bypass triggers in a copy is hard; simulate by direct prev mismatch check
        try: L.db.execute("UPDATE grade_ledger SET verdict='proven' WHERE claim_id='c2'"); assert False
        except sqlite3.DatabaseError: print("tamper update blocked PASS")
        try: L.append("bird",**dict(base,claim_id="c9",source_hash="h9")); assert False
        except PermissionError: print("sole writer PASS")
    # negation-hardening probes: (name, claim, quote, kind, score)
    probes=[
     ("positive","The sky is blue","The sky is blue on clear days","none",0.95),
     ("strong-neg","The sky is blue","The sky is not blue","strong",0.0),
     ("strong-short","blue","The sky is not blue","strong",0.0),
     ("neg-vs-positive","The sky is not blue","The sky is blue","strong",0.0),
     ("matched-neg","The sky is not blue","The sky is not blue today","none",0.95),
     ("weak-neg","The sky is blue","The sky is hardly blue","weak",0.32),
     ("absent","The sky is blue","Bananas cure all known diseases overnight","absent",0.0),
     ("hedging","The sky is blue","Maybe the sky is blue","hedge",0.8075),
     ("hedge-not-sure","The sky is blue","Not sure, but the sky is blue","distant",0.3325),
     ("idiom-no-doubt","The sky is blue","No doubt the sky is blue","none",0.95),
     ("unlikely","The sky is blue","It is unlikely the sky is blue","hedge",0.475),
    ]
    for name,c,q,kind,score in probes:
        k,f=negation_assessment(c,q); s=support_score(c,q)
        print(f"probe {name}: kind={k} factor={f} score={s}")
        assert k==kind and s==score,(name,k,s)
    print("negation probes PASS (no false zero on hedging)")
    print("ALL PASS")
if __name__=="__main__": self_test()
