import json
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from resident_round import run_round, validate_receipt

C=0
def check(name,cond):
    global C; assert cond,name; C+=1; print(f"  ok {name}")
SKY="The sky is blue."
def pkt(sources,drawer="working-but-certified"):
    # Fixtures declare origin (parents=[]) unless set; absent case raw.
    sources=[{**s,"parents":s.get("parents",[])} if "parents" not in s else s for s in sources]
    return {"claims":[{"id":"sky","claim":SKY,"drawer":drawer,"sources":sources}]}

with tempfile.TemporaryDirectory() as td:
    work=Path(td)/"round"
    r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]),anchored_roots={"a","b"},workdir=work)
    check("anchored clear",r["gate_verdict"]!="BLOCKED")
    check("process split seven residents",r["process_split"] and len(r["process_receipts"])==7)
    check("distinct pids",r["distinct_pids"] and all(x["pid"]!=os.getpid() for x in r["process_receipts"]))
    check("separate files retained",r["files_retained"] and len(list(work.glob("*.json")))==14)
    check("no synthetic votes",r["synthetic_votes"] is False and all(len(v)==3 for v in r["votes"].values()))
    check("bird votes from files",json.loads((work/"bird-gather.output.json").read_text())["votes"]==["f0-0","f0-1"])
    try:
        run_round(pkt([{"root":"a","quote":SKY}]),workdir=work); _reuse=False
    except ValueError:
        _reuse=True
    check("workdir reuse refused",_reuse)
    # forged receipt: coordinator pid / wrong input hash refused
    for bad in ({"role":"bird","name":"gather","pid":os.getpid(),"input_sha256":"0"*64},
                {"role":"bird","name":"gather","pid":999999,"input_sha256":"0"*64}):
        try:
            validate_receipt(bad,role="bird",name="gather",input_raw=b"{}",coordinator_pid=os.getpid()); _ok=False
        except ValueError:
            _ok=True
        check("forged receipt refused",_ok)

r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}]))
check("registry absent blocked no selection",r["gate_verdict"]=="BLOCKED" and r["selection_rows"]==[] and r["votes"]=={})
check("absent registry pending held",len(r["pending"])==2)
r=run_round(pkt([{"root":"a","quote":"Smørrebrød is served. The sky is blue."},{"root":"b","quote":"Smorrebrod is served. The sky is blue."}]))
check("echo refused",r["gate_verdict"]=="BLOCKED" and len(r["refused_echoes"])==1)
r=run_round(pkt([{"root":"invented-a","quote":SKY},{"root":"invented-b","quote":"Blue is the colour of the sky today."}]),anchored_roots={"wire-a","wire-b"})
check("invented roots blocked",r["gate_verdict"]=="BLOCKED")
r=run_round(pkt([{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today.","independent":False}]))
check("independent false skipped",r["gate_verdict"]=="BLOCKED" and len(r["skipped"])==1 and r["selection_rows"]==[])
r=run_round({"claims":[{"id":"sky","claim":SKY,"drawer":"working-but-certified","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today."}],"contradictions":[{"id":"c1","reason":"grey","source":"checker"}]}]})
check("contradiction blocked",r["gate_verdict"]=="BLOCKED" and r["selection_rows"]==[])
# parents null: bee proposes, birds abstain, no root/selection for it
r=run_round(pkt([{"root":"a","quote":SKY,"parents":None},{"root":"b","quote":"The sky is blue today."},{"root":"c","quote":"Blue sky over the field today."}]),anchored_roots={"a","b","c"})
check("parents null held pending",r["gate_verdict"]!="BLOCKED" and "f0-0" in r["pending"] and "f0-0" not in r["votes"])
# measured fidelity through bee/bird files into rank
hist=[[10,20]]*20; good=[[0,0.1]]*20
r=run_round(pkt([
 {"root":"a","quote":SKY,"estimate":100,"fidelity_history":hist},
 {"root":"b","quote":"The sky is blue today.","estimate":0,"fidelity_history":good},
 {"root":"c","quote":"Blue sky over the field today.","estimate":0,"fidelity_history":good}]),
 anchored_roots={"a","b","c"})
row=r["rank"][0]
check("resident fidelity measured",row["many_wrongs"]["fidelity_basis"]=="measured-history" and row["many_wrongs"]["fidelity_basis_detail"]==["measured-history"] and row["many_wrongs"]["fidelity_n"]==60 and row["many_wrongs"]["estimate"]<50)
# absent parents key: held pending through gate+bee+bird, no origin minted
raw={"claims":[{"id":"sky","claim":SKY,"drawer":"developing","sources":[{"root":"a","quote":SKY},{"root":"b","quote":"The sky is blue today.","parents":[]},{"root":"c","quote":"Blue sky over the field today.","parents":[]}]}]}
r=run_round(raw,anchored_roots={"a","b","c"})
check("parents absent held pending", "f0-0" in r["pending"] and "f0-0" not in r["votes"] and r["gate"]["claims"][0]["root_count"]==2)
# mixed fidelity: one measured route + declared routes labelled mixed
r=run_round(pkt([
 {"root":"a","quote":SKY,"estimate":100,"fidelity_history":hist},
 {"root":"b","quote":"The sky is blue today.","estimate":0},
 {"root":"c","quote":"Blue sky over the field today.","estimate":0}]),
 anchored_roots={"a","b","c"})
row=r["rank"][0]
check("resident fidelity mixed labelled",row["many_wrongs"]["fidelity_basis"]=="mixed:declared+measured-history" and row["many_wrongs"]["fidelity_basis_detail"]==["declared","measured-history"])
# F5: bare-string parents reach Dot by name, never split into
# characters ("ab" -> a, b) and never as an origin ("" -> ()).
for bad in ("ab",""):
    r=run_round(pkt([{"root":"a","quote":SKY,"parents":bad}]))
    check(f"F5 bare-string parents {bad!r} refused by name, not pending",
          r["gate_verdict"]=="BLOCKED" and r["pending"]==[] and r["proposed"]==[]
          and [e["finding"] for e in r["refused_echoes"]]==["f0-0"]
          and f"got the bare string {bad!r}" in r["refused_echoes"][0]["reason"]
          and "one-character" in r["refused_echoes"][0]["reason"])
r=run_round(pkt([{"root":"a","quote":SKY,"parents":["ab"]}]))
check("F5 list parents unchanged: pending, not refused",r["pending"]==["f0-0"] and r["refused_echoes"]==[])
print(f"test_resident_round ALL PASS ({C} checks)")
