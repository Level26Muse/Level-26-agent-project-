# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
"""Writer/reader split + asymmetric role flag (Qwen c0e0cd07 breaks)."""
import sqlite3, tempfile
from pathlib import Path
from grade_ledger import GradeLedgerWriter, GradeLedgerReader, support_assessment
base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",source_uri="plant://sky",source_hash="h1",evidence_family="weather",grader="g",rubric="v1",verdict="proven",quote="The sky is blue today",relation="supports")
with tempfile.TemporaryDirectory() as td:
    db=str(Path(td)/"g.db")
    W=GradeLedgerWriter(db,"tok",hmac_key="secret-outside-db")
    W.append("tok",**base)
    W.append("tok",**dict(base,source_hash="h2",evidence_family="satellite"))
    R=W.reader()
    assert isinstance(R,GradeLedgerReader)
    assert R.corroboration("c1")==2==W.corroboration("c1")
    assert R.verify_chain() is True
    assert R.reorder(["zz","c1"])[0]=="c1"
    for attr in ("db","writer_token","hmac_key","append"):
        assert not hasattr(R,attr),attr
    try:
        R.hmac_key=b"x"; assert False
    except AttributeError: pass
    # direct-SQL forgery without key counts 0 through Reader too
    con=sqlite3.connect(db); con.execute("DROP TRIGGER no_update")
    row=con.execute("SELECT * FROM grade_ledger LIMIT 1").fetchone()
    cols=[c[0] for c in con.execute("SELECT * FROM grade_ledger LIMIT 0").description]
    d=dict(zip(cols,row)); d.update(seq=None,claim_id="FORGED",source_hash="hx",evidence_family="forged",entry_hash="0"*64)
    con.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[d[c] for c in cols]); con.commit(); con.close()
    assert R.corroboration("FORGED")==0
    assert R.verify_chain() is False
# asymmetric extra-word role reversal now flags/abstains
for q in ("The man bit the dog by accident","The man bit the dog in anger","The man bit the dog at dawn"):
    score,kind=support_assessment("The dog bit the man",q)
    assert kind=="role-reversal",(q,score,kind)
print("reader split + asymmetric role flag ALL PASS")
