# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
import importlib.util, json, math, os, shutil, sys, tempfile, time, traceback
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent / "qwen" / "source_ledger.py")
# Temp default, env-overridable (Glimmer run-all contribution, Dec 18 2026)
ROOT = Path(os.environ.get("SOURCE_LEDGER_TEST_ROOT") or tempfile.mkdtemp(prefix="source-ledger-test-"))
ROOT.mkdir(parents=True, exist_ok=True)

def fresh(name):
    d = ROOT / name; d.mkdir()
    os.chdir(d)
    spec = importlib.util.spec_from_file_location(f"sl_{name}", SRC)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m, d

def show(label, value):
    print(f"{label}: {value!r}")
    return value

print("=== WITHDRAWAL (a): mirrors / shared origin promoted to SO? ===")
m,d = fresh("a")
ha = m.admit("wire-a", b"The reservoir level rose two metres.", "wire.example")
hb = m.admit("wire-b", b"The reservoir level rose two metres.", "other.example")  # byte mirror, diff claimed origin
hc = m.admit("wire-c", b"Reservoir rose, officials said Tuesday.", "wire.example")  # shared origin, diff bytes
for _ in range(30): m.record_event("wire-a","corroborated")
show("reliability wire-a after 30 corroborated", round(m.reliability("wire-a"),4))
show("independent(a,b) byte-mirror", m.independent("wire-a","wire-b"))
show("independent(a,c) shared-origin", m.independent("wire-a","wire-c"))
show("may_contribute(a,[b]) mirror", m.may_contribute_to_so("wire-a",["wire-b"]))
show("may_contribute(a,[c]) shared-origin", m.may_contribute_to_so("wire-a",["wire-c"]))
show("may_contribute(a,[a]) self", m.may_contribute_to_so("wire-a",["wire-a"]))
# near-mirror: one word changed + different claimed origin
m.admit("wire-d", b"The reservoir level rose two meters.", "unrelated.example")
show("independent(a,d) near-mirror 1-word diff", m.independent("wire-a","wire-d"))
show("may_contribute(a,[d]) near-mirror", m.may_contribute_to_so("wire-a",["wire-d"]))
# corroborator need not support any claim: function has no claim argument
m.admit("sports", b"The home team won on Saturday.", "sports.example")
show("may_contribute(a,[sports]) unrelated corroborator", m.may_contribute_to_so("wire-a",["sports"]))

print("\n=== WITHDRAWAL (b): quarantine of a re-verifying source? ===")
m,d = fresh("b")
h = m.admit("good", b"Quotes here re-verify exactly.", "good.example")
show("certifies_said exact quote", m.certifies_said("Quotes here re-verify exactly.", h))
show("code sets quarantined=True anywhere", "quarantined\": True" in Path(SRC).read_text() or "['quarantined'] = True" in Path(SRC).read_text() or '["quarantined"]=True' in Path(SRC).read_text())
show("quarantined flag after admit", json.loads((d/"sources.jsonl").read_text())["quarantined"])
# manual quarantine in ledger file: does anything honour it besides reliability?
rec = json.loads((d/"sources.jsonl").read_text()); rec["quarantined"]=True
(d/"sources.jsonl").write_text(json.dumps(rec))
show("reliability manually-quarantined", m.reliability("good"))
show("certifies_said manually-quarantined", m.certifies_said("Quotes here re-verify exactly.", h))
m.admit("backer", b"Backer text.", "backer.example")
for _ in range(30): m.record_event("backer","corroborated")
show("may_contribute(quarantined,[trusted backer])", m.may_contribute_to_so("good",["backer"]))
show("admit() again while quarantined returns hash", m.admit("good", b"New text.", "good.example")[:12])

print("\n=== WITHDRAWAL (c): never-correcting anonymous vs corrigible labelled ===")
m,d = fresh("c")
m.admit("anon", b"Anonymous text.", "anon.example")
m.admit("labelled", b"Labelled text.", "labelled.example")
show("reliability fresh anon (no events)", round(m.reliability("anon"),4))
for _ in range(2): m.record_event("labelled","corroborated")
for _ in range(3): m.record_event("labelled","corrected")
m.record_event("labelled","contradicted")
show("reliability labelled 2 corr / 3 corrected / 1 contradicted", round(m.reliability("labelled"),4))
m.admit("labelled2", b"Text2.", "l2.example")
for _ in range(2): m.record_event("labelled2","corrected")
for _ in range(10): m.record_event("labelled2","contradicted")
show("reliability labelled2 2 corrected / 10 contradicted", round(m.reliability("labelled2"),4))
show("anon ranks above labelled2", m.reliability("anon") > m.reliability("labelled2"))
show("label/anonymous field exists in record", sorted(json.loads((d/'sources.jsonl').read_text().splitlines()[0]).keys()))

print("\n=== ADVERSARIAL: reliability gaming ===")
m,d = fresh("spam")
m.admit("spammer", b"Spam text.", "spam.example")
for _ in range(1000): m.record_event("spammer","corroborated")
show("reliability after 1000 instant corroborated events", round(m.reliability("spammer"),4))
m.admit("corrector", b"Text.", "corr.example")
for _ in range(100): m.record_event("corrector","corrected")
show("reliability after 100 instant corrected events (no corroboration)", round(m.reliability("corrector"),4))
# future-dated event written straight into ledger
lines=[json.loads(l) for l in (d/"sources.jsonl").read_text().splitlines()]
for r in lines:
    if r["source_id"]=="spammer": r["events"]=[{"ts": time.time()+10*365*86400, "kind":"corroborated"}]
(d/"sources.jsonl").write_text("\n".join(json.dumps(r) for r in lines))
show("reliability 1 event dated +10 years", round(m.reliability("spammer"),6))
# old contradictions decay away: rehabilitation by waiting
m2,d2 = fresh("decay")
m2.admit("bad", b"Bad text.", "bad.example")
lines=[json.loads((d2/"sources.jsonl").read_text())]
lines[0]["events"]=[{"ts": time.time()-5*365*86400, "kind":"contradicted"}]*10
(d2/"sources.jsonl").write_text(json.dumps(lines[0]))
show("reliability 10 contradictions 5 years ago", round(m2.reliability("bad"),4))
show("reliability fresh source (silence, any age)", round(m2.reliability("bad"),4), )
m2.admit("fresh", b"F.", "f.example")
show("reliability fresh", round(m2.reliability("fresh"),4))

print("\n=== ADVERSARIAL: snapshot mutation / path traversal / empty quote ===")
m,d = fresh("snap")
h = m.admit("src", b"The bridge is safe.", "src.example")
show("certifies before mutation", m.certifies_said("The bridge is safe.", h))
(d/"snapshots"/h).write_bytes(b"The bridge is unsafe and closed.")
show("certifies original quote after snapshot file mutated", m.certifies_said("The bridge is safe.", h))
show("certifies mutated quote (hash no longer matches content)", m.certifies_said("bridge is unsafe", h))
show("certifies_said empty quote", m.certifies_said("", h))
show("certifies_said whitespace-only quote", m.certifies_said("   ", h))
show("certifies_said single char 'e'", m.certifies_said("e", h))
show("certifies_said path traversal ../sources.jsonl, quote='src.example'", m.certifies_said("src.example", "../sources.jsonl"))
show("certifies_said unknown hash", m.certifies_said("anything", "0"*64))

print("\n=== ADVERSARIAL: norm() tricks ===")
m,d = fresh("norm")
h = m.admit("n", "It is FALSE that the moon is made of cheese.\nCafé  OPEN   late.".encode(), "n.example")
show("substring inside negation certifies", m.certifies_said("the moon is made of cheese", h))
show("case/whitespace folded", m.certifies_said("café open late", h))
show("decomposed accent (e+combining) vs composed in snapshot", m.certifies_said("cafe\u0301 open late", h))
show("punctuation must match ('cheese' no period)", m.certifies_said("made of cheese", h))
h2 = m.admit("n2", "Die Straße ist offen.".encode(), "n2.example")
show("casefold ß->ss", m.certifies_said("die strasse ist offen", h2))

print("\n=== ADVERSARIAL: probationary backer logic ===")
m,d = fresh("prob")
m.admit("new-a", b"A text.", "a.example"); m.admit("new-b", b"B text.", "b.example")
show("two probationary, may_contribute(a,[b])", m.may_contribute_to_so("new-a",["new-b"]))
m.admit("trusted", b"T text.", "t.example")
for _ in range(30): m.record_event("trusted","corroborated")
show("probationary a + trusted backer (backer need not support claim)", m.may_contribute_to_so("new-a",["trusted"]))
show("trusted + probationary corroborator", m.may_contribute_to_so("trusted",["new-b"]))
show("trusted + no corroborators", m.may_contribute_to_so("trusted",[]))
show("probationary + duplicate trusted listed twice", m.may_contribute_to_so("new-a",["trusted","trusted"]))

print("\n=== ADVERSARIAL: origin laundering / identity ===")
m,d = fresh("origin")
m.admit("src", b"V1 text.", "original.example")
m.admit("src", b"V2 text.", "totally-different.example")
rec=json.loads((d/"sources.jsonl").read_text())
show("origin_root after re-admit with new origin", rec["origin_root"])
show("snapshots accumulated", len(rec["snapshots"]))
# certifies_said has no source binding
h_other = m.admit("other", b"Other source words.", "other.example")
show("quote certified against another source's snapshot", m.certifies_said("Other source words", h_other))

print("\n=== ADVERSARIAL: crash / robustness probes ===")
m,d = fresh("crash")
m.admit("x", b"X.", "x.example")
for label, fn in [
    ("reliability unknown source", lambda: m.reliability("nope")),
    ("record_event unknown source", lambda: m.record_event("nope","corroborated")),
    ("independent unknown", lambda: m.independent("x","nope")),
    ("admit str not bytes", lambda: m.admit("y","text","y.example")),
    ("record_event unknown kind (silent?)", lambda: (m.record_event("x","praised"), round(m.reliability("x"),4))[1]),
]:
    try: show(label, fn())
    except Exception as e: show(label, f"RAISES {type(e).__name__}: {e}")
(d/"sources.jsonl").write_text((d/"sources.jsonl").read_text()+"\n")
try: show("_load with trailing blank line", list(m._load().keys()))
except Exception as e: show("_load with trailing blank line", f"RAISES {type(e).__name__}: {e}")
print("\nDONE")
