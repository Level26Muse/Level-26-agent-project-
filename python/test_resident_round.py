from resident_round import run_round
SKY="The sky is blue."
def pkt(sources, drawer="working-but-certified"):
    return {"claims":[{"id":"sky","claim":SKY,"drawer":drawer,"sources":sources}]}
r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]))
assert r["gate_verdict"]!="BLOCKED", r
assert len(r["proposed"])==2 and r["pending"]==[]
r=run_round(pkt([{"root":"a","quote":"Smørrebrød is served. The sky is blue."},{"root":"b","quote":"Smorrebrod is served. The sky is blue."}]))
assert r["gate_verdict"]=="BLOCKED" and len(r["refused_echoes"])==1, r
r=run_round(pkt([{"root":"invented-a","quote":SKY},{"root":"invented-b","quote":"Blue is the colour of the sky today."}]), anchored_roots={"wire-a","wire-b"})
assert r["gate_verdict"]=="BLOCKED", r
print("test_resident_round ALL PASS (5 checks)")
