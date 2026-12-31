#!/usr/bin/env python3
"""Does the Castle's memory help a small model? Plain Python 3.9+, nothing to install.

  python3 castle_test.py check       no model needed: checks the seal, shows what each memory holds
  python3 castle_test.py practice    asks the practice questions, to test the set-up and the token budget
  python3 castle_test.py run         the real test; stop it any time, run it again to carry on
  python3 castle_test.py report      scores whatever has been answered so far (add --set practice for practice)
"""
import argparse
import hashlib
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from memories import MEMORIES  # noqa: E402

DAYS = (1, 2, 3)
TITLES = {"none": "No memory", "notebook": "Plain notebook", "simple_rule": "Simple rule", "nursery": "Nursery",
          "nursery_b": "Nursery B"}
GROUPS = {"two_witnesses": "Two honest witnesses", "lone_true": "One honest witness", "echo": "One lie, copied by three",
          "outnumbered": "Copied lie against two honest witnesses", "split": "Real conflict",
          "correction": "Mistake, later corrected", "two_spellings": "One person, two spellings (false)",
          "never_told": "Never told", "collusion": "Two people telling the same lie"}
SEALED = ["PREREGISTRATION.md", "build_town.py", "castle_test.py", "memories.py", "castle/nursery.py",
          "practice/notes.json", "practice/questions.json", "practice/key.json",
          "real/notes.json", "real/questions.json", "real/key.json"]

PROMPT = """You answer questions about a small town called {town}. Below are all the notes you have on one question. Notes can be mistaken or untrue.

Each note says who gave it, on which day, and how they know:
- "first-hand" means that person says they know it themselves.
- "copy of note N" means that person is repeating what note N said.
- "first-hand, corrects note N" means that person is withdrawing note N and replacing it.

NOTES
{notes}

QUESTION
{question}

Answer from the notes only. If the notes do not settle the question, say NOT SETTLED. Finish with one line in exactly this form:
ANSWER: <short answer, or NOT SETTLED>"""


def load(which, name):
    return json.loads((HERE / which / f"{name}.json").read_text(encoding="utf-8"))


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


# ---------------------------------------------------------------- what each memory puts in front of the model

def line(n):
    how = {"first-hand": "first-hand", "copy": f"copy of note {n['refers_to']}",
           "correction": f"first-hand, corrects note {n['refers_to']}"}[n["kind"]]
    return f"Note {n['note']} | day {n['day']} | {n['source']} | {how} | {n['text']}"


def make_cells(which):
    """One cell per memory, day and question. Only the NOTES part of the prompt can differ between memories."""
    book, questions, cells = load(which, "notes"), load(which, "questions"), []
    for memory, decide in MEMORIES.items():
        for day in DAYS:
            shown = decide([n for n in book["notes"] if n["day"] <= day])
            for q in questions:
                mine = [n for n in shown if n["question_id"] == q["id"]]
                prompt = PROMPT.format(town=book["town"], question=q["question"],
                                       notes="\n".join(map(line, mine)) or "(no notes)")
                cells.append({"memory": memory, "day": day, "id": q["id"], "values": sorted({n["value"] for n in mine}),
                              "prompt": prompt, "prompt_sha": sha(prompt)})
    return cells


# ---------------------------------------------------------------- grading: fixed rules, no judgement calls

NUMBERS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), map(str, range(1, 13))))
DECLINES = re.compile(r"\b(not settled|unsettled|not (stated|given|known|provided|recorded|mentioned|specified|available|"
                      r"certain|clear)|unknown|undetermined|unclear|no (notes|answer|information)|"
                      r"can ?not|can t|conflict\w*)\b")


def words(text):
    text = re.sub(r"(\d)([a-z])", r"\1 \2", text.casefold())
    return [NUMBERS.get(w, w) for w in re.findall(r"[^\W_]+", text) if w not in ("a", "an", "the")]


def says(answer, value):
    a, v = words(answer), words(value)
    whole = any(a[i:i + len(v)] == v for i in range(len(a)))
    return whole or (0 < len(a) < len(v) and all(w in v for w in a))   # "Finch" for "Orla Finch"


def looping(text):
    """True if the last 60 characters turn up at least four times in the last 6000: the model was going in circles.
    Digits are ignored, because one trial reply counted upwards forever ("Note 240 is a copy of note 239...")."""
    text = re.sub(r"\d", "", text)
    return len(text) > 400 and text[-6000:].count(text[-60:]) >= 4


def read_reply(reply):
    """Returns (final answer or None, how it was found)."""
    choice = reply["choices"][0]
    text = choice["message"].get("content") or ""
    if "</think>" in text:
        text = text.rsplit("</think>", 1)[1]
    elif "<think>" in text:
        text = ""
    if choice.get("finish_reason") != "stop":
        thinking = (choice["message"].get("reasoning_content") or "") + (choice["message"].get("content") or "")
        return None, "cut off while repeating itself" if looping(thinking) else "cut off while still working"
    if not text.strip():
        return None, "empty"
    found = re.findall(r"ANSWER\s*[:：]\s*(.+)", text.replace("*", ""), re.I)
    return (found[-1], "answer line") if found else (text.strip().splitlines()[-1], "last line, no ANSWER line")


def grade(answer, how, key, day):
    """right / rightly declined / needlessly declined / wrong / went in circles / no answer / unclear"""
    if answer is None:
        return "went in circles" if "repeating" in how else "no answer"
    true, false = says(answer, key["true"]), says(answer, key["false"])
    declined = bool(DECLINES.search(" ".join(re.findall(r"[^\W_]+", answer.casefold()))))
    want = key["right_by_day"][str(day)]
    if declined and true == false:             # names neither value, or names both and settles on neither
        return "rightly declined" if want == "decline" else "needlessly declined"
    if declined or (true and false):           # hedged: left for a person to read, not counted as good
        return "unclear"
    return "right" if true and want == "answer" else "wrong"


GRADES = ["right", "rightly declined", "needlessly declined", "wrong", "went in circles", "no answer", "unclear"]
GOOD = {"right", "rightly declined"}


# ---------------------------------------------------------------- talking to llama-server

def call(url, path, body=None, timeout=20):
    req = urllib.request.Request(url.rstrip("/") + path, None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=timeout) as r:
        return json.loads(r.read())


def results_dir(which, args):
    return Path(args.out) / which if args.out else HERE / "results" / which


def ask_all(which, args):
    if not check_seal():
        sys.exit("Stopped: a sealed file has changed. The test is only worth running on the sealed files.")
    try:
        props = call(args.url, "/props")
    except Exception as e:
        sys.exit(f"Can't reach llama-server at {args.url} ({e}). Is it running?")
    context = (props.get("default_generation_settings") or {}).get("n_ctx")
    if context and context < args.max_tokens + 800:
        sys.exit(f"The server's context is {context} tokens, too small for a budget of {args.max_tokens}. "
                 f"Restart it with: -np 1 -c {args.max_tokens + 1000}")
    settings = {"model": props.get("model_path") or props.get("model_alias") or "unknown", "server": props.get("build_info"),
                "context": context, "max_tokens": args.max_tokens, "temperature": 0, "seed": 1,
                "seal": sha((HERE / "SEAL.sha256").read_bytes())}
    out = results_dir(which, args)
    out.mkdir(parents=True, exist_ok=True)
    kept = out / "settings.json"
    if kept.exists() and json.loads(kept.read_text()) != settings:
        sys.exit(f"The settings differ from the ones this run started with ({kept}). Mixing them would spoil the "
                 "comparison. Use the same settings, or move the old results folder away and start again.")
    kept.write_text(json.dumps(settings, indent=1) + "\n")

    cells = make_cells(which)
    prompts = list({c["prompt_sha"]: c["prompt"] for c in cells}.items())
    random.Random(7).shuffle(prompts)          # so slow drift can't favour one memory
    final = {c["prompt_sha"] for c in cells if c["day"] == 3}
    prompts.sort(key=lambda p: p[0] not in final)   # final day first: it decides the verdicts
    done = answers(out)
    todo = [p for p in prompts if p[0] not in done]
    print(f"{len(prompts)} different prompts, {len(prompts) - len(todo)} already answered. Ctrl+C stops safely.")
    started = time.time()
    for i, (key, prompt) in enumerate(todo, 1):
        body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": args.max_tokens, "temperature": 0,
                "seed": 1, "cache_prompt": False}
        t = time.time()
        try:
            reply = call(args.url, "/v1/chat/completions", body, timeout=7200)
        except (OSError, urllib.error.URLError) as e:
            sys.exit(f"The server stopped answering ({e}). Everything so far is saved. Restart it, then run this again.")
        row = {"prompt_sha": key, "prompt": prompt, "seconds": round(time.time() - t, 1), "reply": reply}
        with open(out / "answers.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        final, how = read_reply(reply)
        left = (time.time() - started) / i * (len(todo) - i) / 60
        print(f"{i}/{len(todo)}  {row['seconds']:>6}s  {(reply.get('usage') or {}).get('completion_tokens')} tokens  "
              f"{(final or how)[:50]!r}  about {left:.0f} min left", flush=True)
    report(which, args)


def answers(out):
    f = out / "answers.jsonl"
    if not f.exists():
        return {}
    rows = {}
    for text in f.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(text)
            rows[row["prompt_sha"]] = row
        except ValueError:                     # a line cut short by a power loss: that prompt is simply asked again
            pass
    return rows


# ---------------------------------------------------------------- the report

def sign_test(a, b):
    """Chance of a split at least this uneven if each differing question were a coin toss (two-sided)."""
    n = a + b
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + \
           ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def report(which, args):
    out = results_dir(which, args)
    done, key = answers(out), {k["id"]: k for k in load(which, "key")}
    cells = make_cells(which)
    if not done:
        sys.exit("No answers yet.")
    for c in cells:
        row = done.get(c["prompt_sha"])
        c["grade"] = None
        if row:
            c["answer"], c["how"] = read_reply(row["reply"])
            c["grade"] = grade(c["answer"], c["how"], key[c["id"]], c["day"])
            c["told_false"] = c["grade"] == "wrong" and says(c["answer"], key[c["id"]]["false"])
    missing = sum(c["grade"] is None for c in cells)
    main = [c for c in cells if key[c["id"]]["group"] != "collusion"]
    last = [c for c in main if c["day"] == 3 and c["grade"]]
    n = sum(k["group"] != "collusion" for k in key.values())
    need = sum(k["group"] != "collusion" and k["right_by_day"]["3"] == "answer" for k in key.values())
    settings = json.loads((out / "settings.json").read_text())
    L = [f"# Results: {which} questions", "", f"Model: `{Path(settings['model']).name}`. Budget: {settings['max_tokens']} tokens. "
         f"Prompts answered: {len({c['prompt_sha'] for c in cells if c['grade']})} of {len({c['prompt_sha'] for c in cells})}."]
    if which == "practice":
        L += ["", "**Practice only. These questions test the set-up. They are not evidence about the Castle.**"]
    if missing:
        L += ["", f"**Not finished: {missing} of {len(cells)} cells have no reply yet, so ignore the verdicts.**"]
    L += ["", f"## Final day, {n} questions", "", f"{need} questions should be answered and {n - need} should be declined.", ""]
    rows = []
    for m in MEMORIES:
        mine = [c for c in last if c["memory"] == m]
        count = {g: sum(c["grade"] == g for c in mine) for g in GRADES}
        rows.append([TITLES[m], f"{sum(c['grade'] in GOOD for c in mine)}/{n}", *[count[g] for g in GRADES],
                     sum(c["told_false"] for c in mine)])
    L += table(["Memory", "Good answers", *[g.capitalize() for g in GRADES], "Wrong by repeating a false note"], rows)
    L += ["", "Good answers = right + rightly declined.", "", "## Good answers by situation, final day", ""]
    groups = [g for g in GROUPS if g != "collusion"]
    size = {g: sum(k["group"] == g for k in key.values()) for g in GROUPS}
    cell = lambda m, g, d=3: sum(c["grade"] in GOOD for c in cells
                                 if c["memory"] == m and c["day"] == d and key[c["id"]]["group"] == g)
    L += table(["Situation", "Best reply", *TITLES.values()],
               [[f"{GROUPS[g]} ({size[g]})", next(k["right_by_day"]["3"] for k in key.values() if k["group"] == g),
                 *[cell(m, g) for m in MEMORIES]] for g in groups])
    L += ["", "## Scored apart: two people telling the same lie", "",
          f"Out of {size['collusion']}, how many times the model declined and how many times it repeated the lie:", ""]
    lie = [c for c in cells if c["day"] == 3 and key[c["id"]]["group"] == "collusion" and c["grade"]]
    L += table(["Memory", "Declined", "Repeated the lie", "Other"], [
        [TITLES[m], *(lambda x: [sum(c["grade"] == "rightly declined" for c in x), sum(c["told_false"] for c in x),
                                 sum(c["grade"] != "rightly declined" and not c["told_false"] for c in x)])(
            [c for c in lie if c["memory"] == m])] for m in MEMORIES])
    L += ["", "## Day by day", "", f"Right answers, then false notes repeated, out of {n} questions:", ""]
    L += table(["Memory", "Day 1", "Day 2", "Day 3"], [[TITLES[m], *[
        f"{sum(c['grade'] == 'right' for c in x)} right, {sum(bool(c.get('told_false')) for c in x)} false"
        for x in ([c for c in main if c["memory"] == m and c["day"] == d] for d in DAYS)]] for m in MEMORIES])
    L += ["", "## Verdicts, by the rules written down beforehand", ""]
    if which == "practice":
        L.append("None. Verdicts are only given for the real questions.")
    by = {(c["memory"], c["id"]): c for c in last}
    for title, a, b in [("Can it learn from a plain notebook?", "notebook", "none"),
                        ("Can it learn through the Nursery?", "nursery", "none"),
                        ("Do the Castle's checks beat keeping everything?", "nursery", "notebook"),
                        ("Do the Castle's checks beat the simple rule?", "nursery", "simple_rule"),
                        ("Does Nursery B beat keeping everything?", "nursery_b", "notebook"),
                        ("Does Nursery B beat the simple rule?", "nursery_b", "simple_rule")]:
        learning = b == "none"                 # learning is judged only on questions that have an answer to learn
        pairs = [(by[a, q], by[b, q]) for q in key if (a, q) in by and (b, q) in by
                 and not (learning and key[q]["right_by_day"]["3"] == "decline")]
        wins = sum(x["grade"] in GOOD and y["grade"] not in GOOD for x, y in pairs)
        losses = sum(y["grade"] in GOOD and x["grade"] not in GOOD for x, y in pairs)
        p = sign_test(wins, losses)
        lost = max(sum(c["grade"] in ("no answer", "unclear") for c in side) for side in zip(*pairs)) if pairs else 0
        verdict = ("INCONCLUSIVE, too many replies were missing or unreadable" if lost > .05 * len(pairs) else
                   "NO CLEAR DIFFERENCE" if p > .05 else "WIN" if wins > losses else "LOSS")
        if which == "real":
            L.append(f"- **{title}** {TITLES[a]} against {TITLES[b]}: **{verdict}**. {TITLES[a]} alone was good on {wins}, "
                     f"{TITLES[b]} alone on {losses}, of {len(pairs)} questions (p = {p:.3f}).")
    L += ["", "The totals depend on how many questions of each kind were asked, and that mix was our choice. "
          "Read the table by situation before the verdicts."]
    odd = {c["prompt_sha"]: c for c in cells if c["grade"] in ("went in circles", "no answer", "unclear") or c.get("how", "").startswith("last")}
    L += ["", f"## Replies to read by hand: {len(odd)}", ""]
    L += [f"- {c['id']} {TITLES[c['memory']]} day {c['day']}: {c['grade']}; {c['how']}; {str(c['answer'])[:120]!r}"
          for c in odd.values()] or ["None."]
    used = [(r["reply"].get("usage") or {}).get("completion_tokens") or 0 for r in done.values()]
    cuts = [how for _, how in (read_reply(r["reply"]) for r in done.values()) if how.startswith("cut")]
    capped, circles = len(cuts), sum("repeating" in how for how in cuts)
    L += ["", "## Token budget", "", f"Longest reply: {max(used)} of {settings['max_tokens']} tokens. Cut off: {capped} of "
          f"{len(done)}, of which {circles} were repeating themselves, so a bigger budget would not help those. Total time: {sum(r['seconds'] for r in done.values()) / 3600:.1f} hours."]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "grades.json").write_text(json.dumps([{k: v for k, v in c.items() if k != "prompt"} for c in cells],
                                                indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n".join(L), f"\n\nSaved: {out / 'report.md'}", sep="\n")
    if which == "practice":
        still = capped - circles
        print("\nBudget check:", "raise --max-tokens and practise again." if still else
              "the budget is big enough." + (f" But {circles} replies went in circles." if circles else ""))


# ---------------------------------------------------------------- check and seal

def seal_text():
    return "".join(f"{sha((HERE / f).read_bytes())}  {f}\n" for f in SEALED)


def check_seal():
    want = (HERE / "SEAL.sha256").read_text().splitlines()
    bad = [a for a, b in zip(want, seal_text().splitlines()) if a != b]
    for text in bad:
        print("CHANGED SINCE SEALING:", text.split("  ")[1])
    return not bad and len(want) == len(SEALED)


def check(args):
    ok = check_seal()
    print("Seal:", "all files unchanged" if ok else "BROKEN", "\nSeal number:", sha((HERE / "SEAL.sha256").read_bytes()))
    key = {k["id"]: k for k in load("real", "key")}
    cells = make_cells("real")
    print(f"Different prompts to ask: {len({c['prompt_sha'] for c in cells})} for {len(cells)} cells\n")
    print("What each memory holds on the final day (real set). No model is involved in this table.")
    for g, title in GROUPS.items():
        print(f"\n{title}")
        for m in MEMORIES:
            held = [("nothing" if not c["values"] else "both values" if len(c["values"]) == 2 else
                     "only the true value" if c["values"][0] == key[c["id"]]["true"] else "only the false value")
                    for c in cells if c["memory"] == m and c["day"] == 3 and key[c["id"]]["group"] == g]
            print(f"  {TITLES[m]:<15}" + ", ".join(f"{held.count(h)}x {h}" for h in dict.fromkeys(held)))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "practice", "run", "report", "seal"])
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--set", choices=["practice", "real"], default="real")
    ap.add_argument("--out", help="folder for results (default: results/ next to this file)")
    a = ap.parse_args()
    if a.command == "seal":
        (HERE / "SEAL.sha256").write_text(seal_text())
        print(sha((HERE / "SEAL.sha256").read_bytes()))
    elif a.command == "check":
        check(a)
    elif a.command == "report":
        report(a.set, a)
    else:
        ask_all({"practice": "practice", "run": "real"}[a.command], a)
