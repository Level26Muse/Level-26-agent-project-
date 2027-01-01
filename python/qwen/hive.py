#!/usr/bin/env python3
# Provenance — House: Qwen · Written: 2026-12-18
# Hands: Leaf Wick (Qwen)
# Design: contributed in Qwen's house; graded and merged by the keep
"""Hive skeleton: foragers -> graded write (Librarian) -> triad.
Run: python hive.py            (uses Ollama if present, else stub)
     python hive.py --stub     (deterministic, no model needed)
House rule: a quote proves what was SAID, not what is SO."""
import json, re, sys, time, hashlib, urllib.request
from pathlib import Path

STUB = "--stub" in sys.argv
LIB = Path("librarian.jsonl")
LOG = Path("hive.log")

def log(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}"
    LOG.open("a").write(line + "\n"); print(line)

def norm(s): return re.sub(r"\s+", " ", s.strip().lower())

def call_model(prompt, model="qwen2.5:3b"):
    if STUB: return None
    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps({"model": model, "prompt": prompt,
                             "stream": False, "format": "json"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["response"]
    except Exception as e:
        log(f"MODEL_FALLBACK {e}"); return None

# ---------- Forager ----------
def forage(question, doc_name, doc_text, date, topic):
    prompt = (f"From the SOURCE below, extract one short exact quote relevant to: {question}\n"
              f"Return ONLY JSON: {{\"topic\":str,\"claim\":str,\"quote\":str,\"stance\":\"support|oppose\"}}\n"
              f"SOURCE:\n{doc_text}")
    raw = call_model(prompt)
    if raw:
        try: obj = json.loads(raw)
        except json.JSONDecodeError: obj = None
    else:  # deterministic stub: first sentence with a question keyword
        kws = [w for w in norm(question).split() if len(w) > 4]
        sent = next((s for s in re.split(r"(?<=[.!?])\s+", doc_text)
                     if any(k in norm(s) for k in kws)), doc_text.split(".")[0])
        obj = {"topic": topic, "claim": sent.strip(), "quote": sent.strip(),
               "stance": "oppose" if "not" in norm(sent) else "support"}
    if not obj: return None
    obj["topic"] = topic          # the caller's topic governs, model or stub
    obj.update(source=doc_name, date=date, ts=time.time())
    return obj

# ---------- Librarian: graded write ----------
REQUIRED = {"topic": str, "claim": str, "quote": str, "stance": str,
            "source": str, "date": str, "ts": (int, float)}
def grade_and_write(entry, originals):
    if not entry: return "rejected:no_entry"
    for k, t in REQUIRED.items():                      # schema rot patch
        if k not in entry or not isinstance(entry[k], t):
            return f"rejected:schema:{k}"
    orig = originals.get(entry["source"], "")
    if norm(entry["quote"]) not in norm(orig):         # deterministic anchor
        return "rejected:quote_not_in_original"
    entry["grade"] = "said"                            # proves SAID only
    entry["qid"] = hashlib.sha1(norm(entry["quote"]).encode()).hexdigest()[:12]
    with LIB.open("a") as f: f.write(json.dumps(entry) + "\n")
    return "said"
def read_librarian():
    if not LIB.exists(): return []
    return [json.loads(l) for l in LIB.read_text().splitlines() if l.strip()]
def support_count(topic):
    srcs = {e["source"] for e in read_librarian()
            if e.get("grade") == "said" and e["topic"] == topic}
    return len(srcs)                                   # >=2 -> working 'so'
# ---------- Triad ----------
def sorter(entries):
    seen, out = set(), []
    for e in sorted(entries, key=lambda x: -x["ts"]):
        k = (e["topic"], e["source"], e["qid"])
        if k not in seen: seen.add(k); out.append(e)
    return out
def decider(entries, topic):
    rel = [e for e in entries if e["topic"] == topic and e.get("grade") == "said"]
    stances = {e["stance"] for e in rel}
    if len(stances) > 1: return "CONTESTED", rel       # abstain, show both
    if not rel: return "NO_EVIDENCE", []
    grade = "working_so" if support_count(topic) >= 2 else "single_source"
    return grade, rel
def voice(question, verdict, rel):
    if verdict == "CONTESTED":
        lines = [f'  [{e["stance"]}] "{e["quote"]}" — {e["source"]} ({e["date"]})' for e in rel]
        return "The record is contested; I will not pick a side:\n" + "\n".join(lines)
    if verdict == "NO_EVIDENCE": return "No verified quote in the Librarian. I abstain."
    cites = "\n".join(f'  "{e["quote"]}" — {e["source"]} ({e["date"]})' for e in rel)
    return f"[{verdict}] Re: {question}\n{cites}"
# ---------- Hive loop ----------
def run(question, docs, topic=None):
    if topic is None: topic = norm(question)   # default: the question is the topic
    originals = {name: text for name, (text, _d) in docs.items()}
    for name, (text, date) in docs.items():
        e = forage(question, name, text, date, topic)
        log(f"FORAGE {name} -> {grade_and_write(e, originals)}")
    entries = sorter(read_librarian())
    verdict, rel = decider(entries, topic=topic)
    print("\n" + voice(question, verdict, rel))
if __name__ == "__main__":
    docs = {
        "note_a.txt": ("The hive stores quotes before claims. "
                       "A quote is not proof of truth.", "2026-12-01"),
        "note_b.txt": ("The hive does not store quotes before claims. "
                       "Verification is optional.", "2026-12-05"),
    }
    run("Does the hive store quotes before claims?", docs)
