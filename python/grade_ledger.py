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
# Assertion guard (Dec 18, 2026, Qwen's six hand-traced breaks): containment
# is not assertion. Semantic negators ("false that..."), attribution
# ("he claims..."), questions, hypotheticals and truncation cap support
# regardless of token overlap; clause boundaries stop a negator in another
# clause penalising this one; double negation restores assertion.
SEMANTIC_NEG={"false","untrue","incorrect","wrong","denies","denied","deny",
 "refutes","refuted","contradicts","contradicted","myth","mistaken","unfounded"}
ATTRIBUTION={"claims","claimed","claim","says","said","believes","believed",
 "thinks","thought","argues","argued","alleges","alleged","reported","reports",
 "according","suggests","suggested","speculates","rumoured","rumored"}
HYPOTHETICAL={"if","suppose","supposing","imagine","imagining","hypothetically","would"}
STOP={"the","a","an","is","are","was","were","be","been","being","of","to","in",
 "on","at","for","and","or","but","it","its","this","that","these","those","as","by","with","from","during"}
CLAUSE_WORDS={"but","however","yet","although","though","whereas","while"}
NEG=STRONG_NEG
# Semantic slice (Dec 18, 2026): lexical-semantic paraphrase support.
# Canonicalisation = irregular forms + light stemming + a small curated
# synonym table. A quote whose canonical content tokens cover the claim's
# earns a paraphrase base (0.85, below exact containment 0.95); antonym
# contradiction and numeric mismatch cap support regardless of overlap.
# This is still lexical, not understanding: finite tables, no word-sense
# disambiguation, no entailment. Support remains refused as a truth
# measure; the slice only stops genuine paraphrases scoring near zero
# and contradictions scoring as partial support.
IRREGULAR={"froze":"freeze","frozen":"freeze","slept":"sleep","bought":"buy",
 "children":"child","men":"man","women":"woman","feet":"foot","teeth":"tooth",
 "mice":"mouse","geese":"goose","went":"go","gone":"go","better":"good",
 "took":"take","gave":"give","made":"make","saw":"see","ran":"run"}
SYN_GROUPS=[{"cat","feline"},{"dog","canine"},{"sleep","nap","slumber","asleep"},
 {"day","daytime"},{"night","nighttime"},{"child","kid"},{"buy","purchase"},
 {"large","huge","big"},{"small","tiny"},{"car","automobile"},
 {"quick","rapid","fast"},{"jump","leap"},{"collect","gather"},
 {"begin","start","commence"},{"end","finish","conclude"},
 {"close","shut"},{"open","opened"},{"happy","glad"},{"sad","unhappy"},
 {"show","demonstrate"},{"ask","inquire"},{"answer","reply","respond"},
 {"house","home"},{"road","street"},{"ill","sick"},{"tired","exhausted"}]
def _stem(t):
    if t in IRREGULAR: t=IRREGULAR[t]
    if len(t)>4 and t.endswith("ies"): t=t[:-3]+"y"
    elif len(t)>5 and t.endswith("ing"):
        t=t[:-3]
        if len(t)>2 and t[-1]==t[-2]: t=t[:-1]
    elif len(t)>4 and t.endswith("ed"):
        t=t[:-2]
        if len(t)>2 and t[-1]==t[-2]: t=t[:-1]
    elif len(t)>3 and t.endswith("es"): t=t[:-2]
    elif len(t)>3 and t.endswith("s") and not t.endswith("ss"): t=t[:-1]
    if len(t)>4 and t.endswith("e"): t=t[:-1]
    return t
_SYN={}
for _g in SYN_GROUPS:
    _canon=_stem(sorted(_g)[0])
    for _w in _g: _SYN[_stem(_w)]=_canon
def canon(t):
    s=_stem(t); return _SYN.get(s,s)
ANTONYMS=[("hot","cold"),("warm","cool"),("large","small"),("fast","slow"),
 ("up","down"),("alive","dead"),("increase","decrease"),("rise","fall"),
 ("before","after"),("more","less"),("first","last"),("day","night"),
 ("awake","sleep"),("open","shut"),("happy","sad"),("true","false"),
 ("always","never"),("all","none"),("win","lose"),("love","hate")]
_ANT={canon(a):canon(b) for a,b in ANTONYMS}
_ANT.update({canon(b):canon(a) for a,b in ANTONYMS})
def norm(s): return " ".join(re.findall(r"[a-z0-9']+",s.lower()))
def token_list(s): return norm(s).split()
def tokens(s): return set(token_list(s))
def _clause_bounds(s):
    """Token indices that start a new clause (after . ; : ! ? , or clause word)."""
    toks=[]; bounds={0}
    for raw in re.findall(r"[a-z0-9']+|[.;:!? ,]".replace(" ",""),s.lower()):
        if raw in ".;:!?,":
            bounds.add(len(toks)); continue
        if raw in CLAUSE_WORDS: bounds.add(len(toks))
        toks.append(raw)
    return toks,bounds
def _same_clause(bounds,i,j):
    return not any(i<b<=j for b in bounds)
def relatedness(a,b):
    A,B=tokens(a),tokens(b)
    return round(len(A&B)/len(A|B),4) if A|B else 0.0
def _span(claim_t,quote_t):
    # canonical comparison: a negated/attributed paraphrase must still
    # locate its span, or the guards above it never fire
    ct=[canon(t) for t in claim_t]; qt=[canon(t) for t in quote_t]
    n=len(ct)
    for i in range(len(qt)-n+1):
        if qt[i:i+n]==ct: return i,i+n-1
    pos=[i for i,t in enumerate(qt) if t in set(ct)]
    return (min(pos),max(pos)) if pos else None
def semantic_coverage(claim,quote):
    ct={canon(t) for t in token_list(claim) if t not in STOP}
    if not ct: return 0.0
    qt={canon(t) for t in token_list(quote)}
    return len(ct&qt)/len(ct)
def semantic_guard(claim,quote):
    """(kind, cap): contradiction caps support however much overlaps."""
    ct={canon(t) for t in token_list(claim) if t not in STOP}
    qt={canon(t) for t in token_list(quote)}
    claim_nums={t for t in token_list(claim) if t.isdigit()}
    quote_nums={t for t in token_list(quote) if t.isdigit()}
    if claim_nums and quote_nums and not claim_nums<=quote_nums:
        return ("numeric-mismatch",0.25)
    for t in ct:
        if t not in qt and _ANT.get(t) in qt:
            return ("antonym-contradiction",0.0)
    # Role reversal (Qwen re-grade Dec 18, 2026): same canonical content
    # multiset, endpoints swapped around a shared middle ("dog bit man"
    # vs "man bit dog") is contradiction wearing paraphrase coverage.
    # Passive ("approved by the committee") and fronting are exempt:
    # they reorder without swapping subject/object endpoints.
    cseq=[canon(t) for t in token_list(claim) if t not in STOP]
    qseq=[canon(t) for t in token_list(quote) if t not in STOP]
    if (len(cseq)>=3 and sorted(cseq)==sorted(qseq) and cseq!=qseq
        and cseq[0]==qseq[-1] and cseq[-1]==qseq[0]
        and set(cseq[1:-1])&set(qseq[1:-1])
        and "by" not in token_list(quote)):
        return ("role-reversal",0.25)
    return ("semantic-ok",1.0)
def negation_assessment(claim,quote):
    """Return (kind, factor): none/strong/weak/distant/hedge."""
    ct=token_list(claim); qt,bounds=_clause_bounds(quote)
    span=_span(ct,qt)
    if span is None: return ("absent",1.0)  # base score already ~0
    lo,hi=span
    # strip idiom negators in quote
    qt2=list(qt)
    for i in range(len(qt2)-1):
        if (qt2[i],qt2[i+1]) in {("no","doubt"),("not","only"),("no","question")}:
            qt2[i]="_idiom_"
    claim_strong=bool(set(ct)&STRONG_NEG)
    window=[i for i in range(max(0,lo-6),hi+1) if _same_clause(bounds,i,lo) or lo<=i<=hi]
    strong_at=[i for i in window if qt2[i] in STRONG_NEG]
    semantic_at=[i for i in window if qt2[i] in SEMANTIC_NEG and qt2[i] not in ct]
    # double negation: strong+strong or strong+semantic in same clause
    if not claim_strong and len(strong_at)+len(semantic_at)>=2 and (strong_at and semantic_at or len(strong_at)>=2):
        return ("double-negation",1.0)
    if not claim_strong and semantic_at and any(lo-6<=i<lo for i in semantic_at):
        return ("semantic-negation",0.0)
    if claim_strong and not strong_at:
        # claim negated, quote window asserts it plainly: flip,
        # but only when overlap is real (span from shared tokens)
        if relatedness(claim,quote)>=0.3: return ("strong",0.0)
    if not claim_strong and strong_at:
        if any(lo-2<=i<=hi for i in strong_at): return ("strong",0.0)
        return ("distant",0.35)
    if not (set(ct)&WEAK_NEG) and any(qt2[i] in WEAK_NEG for i in window if i>=lo-4):
        return ("weak",0.4)
    if "unlikely" in [qt2[i] for i in window if i>=lo-4] and "unlikely" not in ct:
        return ("hedge",0.5)
    if not (set(ct)&HEDGE) and any(qt2[i] in HEDGE for i in window if i>=lo-4):
        return ("hedge",0.85)
    return ("none",1.0)
def negation_flip(claim,quote):  # back-compat: strong flip only
    return negation_assessment(claim,quote)[0]=="strong"
def assertion_guard(claim,quote):
    """Return (kind, cap): quote must assert, not merely contain, the claim."""
    ct=token_list(claim); qt,bounds=_clause_bounds(quote)
    span=_span(ct,qt)
    if span is None: return ("absent",0.0)
    lo,hi=span
    before=[qt[i] for i in range(max(0,lo-8),lo) if _same_clause(bounds,i,lo)]
    if "?" in quote:
        # question sentence containing claim tokens is not an assertion
        for sent in re.split(r"(?<=[.!])\s+",quote):
            if "?" in sent and {canon(t) for t in token_list(sent)}&{canon(t) for t in ct}:
                return ("question",0.0)
    if set(before)&ATTRIBUTION and not (set(before)&{"confirmed","proved","proven","verified"}):
        return ("attribution",0.20)
    if set(before)&HYPOTHETICAL and not (set(ct)&HYPOTHETICAL):
        return ("hypothetical",0.20)
    if "..." in quote or "\u2026" in quote or (qt and qt[-1] in {"and","or","but","the","a","of","to","is","are","was","with"}):
        return ("truncated",0.20)
    return ("asserted",1.0)
def content_floor(claim,quote):
    """(kind, cap): a proposition needs >=2 content tokens, mostly present."""
    ct=[t for t in token_list(claim) if t not in STOP]
    if len(ct)<2: return ("thin-claim",0.35)
    coverage=semantic_coverage(claim,quote)
    if coverage<0.6: return ("content-missing",0.25)
    if coverage<1.0: return ("content-partial",round(0.6*coverage,4))
    return ("content-ok",1.0)
# Guard-kind gate (Qwen re-grade Dec 18, 2026): the score alone migrated
# the bypass -- attribution rows at 0.30 still corroborated because only
# support>0 was checked and the guard kind was never stored. Now the
# most restrictive guard kind is stored on the row, and corroboration
# gates on it regardless of score.
NON_CORROBORATING={"attribution","hypothetical","truncated","question",
 "content-missing","content-partial","thin-claim","numeric-mismatch",
 "semantic-negation","strong","weak","distant","antonym-contradiction",
 "role-reversal","absent"}
CORROBORATING={"asserted","hedge","double-negation"}
def support_assessment(claim,quote):
    """(score, guard_kind): most restrictive guard wins; ties favour
    the non-corroborating kind so the stored kind never flatters."""
    score=support_score(claim,quote)
    cands=[]
    k,f=negation_assessment(claim,quote); cands.append((f,k))
    for k,cap in (assertion_guard(claim,quote),content_floor(claim,quote),
                  semantic_guard(claim,quote)):
        cands.append((cap,k))
    cands=[c for c in cands if c[1] not in ("none","asserted","content-ok","semantic-ok")]
    if not cands: return (score,"asserted")
    cands.sort(key=lambda c:(c[0],c[1] in CORROBORATING))
    return (score,cands[0][1])
def support_score(claim,quote):
    ct,qt=token_list(claim),token_list(quote); it=iter(qt)
    subseq=all(any(t==q for q in it) for t in ct) if ct else False
    if norm(claim) and norm(claim) in norm(quote): base=0.95
    elif subseq: base=0.90  # claim in order, intervening words (e.g. double neg)
    else: base=min(0.85, relatedness(claim,quote))  # never 1.0
    if semantic_coverage(claim,quote)>=1.0 and \
       len([t for t in ct if t not in STOP])>=2:
        base=max(base,0.85)  # full canonical paraphrase, below exact 0.95
    kind,factor=negation_assessment(claim,quote)
    score=base*factor
    for _k,cap in (assertion_guard(claim,quote),content_floor(claim,quote),
                   semantic_guard(claim,quote)):
        score=min(score,cap)
    return round(score,4)

class GradeLedger:
    def __init__(self,path,writer_token):
        self.db=sqlite3.connect(path); self.writer_token=writer_token
        self.db.execute("""CREATE TABLE IF NOT EXISTS grade_ledger(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, claim_id TEXT,
        claim_text TEXT, source_uri TEXT, source_hash TEXT,
        evidence_family TEXT, grader TEXT, rubric TEXT, verdict TEXT,
        support REAL, guard_kind TEXT, relatedness REAL, relation TEXT,
        prev_hash TEXT, entry_hash TEXT UNIQUE)""")
        cols=[r[1] for r in self.db.execute("PRAGMA table_info(grade_ledger)")]
        if "guard_kind" not in cols:  # legacy ledger: fail-closed NULLs
            self.db.execute("ALTER TABLE grade_ledger ADD COLUMN guard_kind TEXT")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
    def append(self,token,**e):
        if token!=self.writer_token: raise PermissionError("feeding system is sole writer")
        if e["verdict"] not in VERDICTS: raise ValueError(e["verdict"])
        e["support"],e["guard_kind"]=support_assessment(e["claim_text"],e.pop("quote"))
        e["relatedness"]=relatedness(e["claim_text"],e.get("related_to",""))
        if e["support"]==0.0 and e["verdict"] in ("proven","working-but-certified"): e["verdict"]="disputed"
        dup=self.db.execute("SELECT 1 FROM grade_ledger WHERE claim_id=? AND source_hash=? AND grader=?",(e["claim_id"],e["source_hash"],e["grader"])).fetchone()
        if dup: raise ValueError("duplicate: echo is not corroboration")
        prev=self.db.execute("SELECT entry_hash FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        e["prev_hash"]=prev[0] if prev else "GENESIS"
        e.pop("related_to",None)
        e["entry_hash"]=hashlib.sha256(json.dumps(e,sort_keys=True).encode()).hexdigest()
        cols=list(e); self.db.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[e[c] for c in cols]); self.db.commit()
        return e
    def corroboration(self,claim_id):
        # Gate on stored guard_kind regardless of score (attribution at
        # 0.20 must not corroborate), and only count hash-verifying rows
        # so a direct-SQL forged row cannot mint corroboration.
        cols=[c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description]
        fams=set()
        for row in self.db.execute("SELECT * FROM grade_ledger WHERE claim_id=? AND verdict IN ('proven','working-but-certified') AND support>0",(claim_id,)):
            d=dict(zip(cols,row))
            if d.get("guard_kind") not in CORROBORATING: continue
            h=d.pop("entry_hash"); d.pop("seq")
            if hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()!=h: continue
            fams.add(d["evidence_family"])
        return len(fams)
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
     ("weak-neg","The sky is blue","The sky is hardly blue","weak",0.36),
     ("absent","The sky is blue","Bananas cure all known diseases overnight","absent",0.0),
     ("hedging","The sky is blue","Maybe the sky is blue","hedge",0.8075),
     ("hedge-not-sure","The sky is blue","Not sure, but the sky is blue","none",0.95),
     ("idiom-no-doubt","The sky is blue","No doubt the sky is blue","none",0.95),
     ("unlikely","The sky is blue","It is unlikely the sky is blue","hedge",0.475),
    ]
    for name,c,q,kind,score in probes:
        k,f=negation_assessment(c,q); s=support_score(c,q)
        print(f"probe {name}: kind={k} factor={f} score={s}")
        assert k==kind and s==score,(name,k,s)
    print("negation probes PASS (no false zero on hedging)")
    # Qwen six breaks (claim "The sky is blue"): ceilings, not exact scores
    qwen=[("semantic-negator","It is false that the sky is blue",0.0),
          ("attribution","He claims the sky is blue",0.20),
          ("reported","It was reported that the sky is blue",0.20),
          ("truncated","The sky is blue and...",0.20),
          ("question","Is the sky blue?",0.0),
          ("other-clause","Rain is not falling, but the sky is blue",None)]
    for name,q,ceil in qwen:
        s=support_score("The sky is blue",q); print(f"qwen {name}: score={s}")
        assert (s<=ceil if ceil is not None else s>=0.9),(name,s)
    s=support_score("The sky is blue","It is not true that the sky is not blue")
    print(f"qwen double-negation: score={s}"); assert s>=0.9,s
    print("qwen six PASS")
    print("ALL PASS")
if __name__=="__main__": self_test()
