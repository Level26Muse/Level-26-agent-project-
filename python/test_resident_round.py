from resident_round import run_round
SKY="The sky is blue."
def pkt(sources, drawer="working-but-certified"):
    return {"claims":[{"id":"sky","claim":SKY,"drawer":drawer,"sources":sources}]}
r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]), anchored_roots={"a","b"})
assert r["gate_verdict"]!="BLOCKED", r
r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]))
assert r["gate_verdict"]=="BLOCKED" and r["selection_rows"]==[], r  # registry absent caps developing
assert len(r["pending"])==2  # absent-registry round held
r=run_round(pkt([{"root":"a","quote":"Smørrebrød is served. The sky is blue."},{"root":"b","quote":"Smorrebrod is served. The sky is blue."}]))
assert r["gate_verdict"]=="BLOCKED" and len(r["refused_echoes"])==1, r
r=run_round(pkt([{"root":"invented-a","quote":SKY},{"root":"invented-b","quote":"Blue is the colour of the sky today."}]), anchored_roots={"wire-a","wire-b"})
assert r["gate_verdict"]=="BLOCKED", r
r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today.","independent":False}]))
assert r["gate_verdict"]=="BLOCKED" and len(r["skipped"])==1 and r["selection_rows"]==[], r
r=run_round({"claims":[{"id":"sky","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}],"contradictions":[{"id":"c1","reason":"grey","source":"checker"}]}]})
assert r["gate_verdict"]=="BLOCKED" and r["selection_rows"]==[] and r["synthetic_votes"], r
print("test_resident_round ALL PASS (8 checks)")
