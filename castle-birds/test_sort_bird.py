"""Pins for the Sort Bird. Run: python3 test_sort_bird.py"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sort_bird

checks = 0
fails = []


def check(name, cond):
    global checks
    checks += 1
    if not cond:
        fails.append(name)
        print(f"FAIL {name}")


# 1. The Frankenstein question (the street's first smoke question)
s = sort_bird.sort_question(
    "Who wrote Frankenstein, and in what year was it first published?",
    record=False)
check("frankenstein term kept", "frankenstein" in s["terms"])
check("stopwords dropped", "who" not in s["terms"] and "the" not in s["terms"])
check("kind is person-fact", s["kind"] == "person-fact")
check("dot terms carry frankenstein", "frankenstein" in s["dot_terms"])

# 2. Names and years are kept whole
s = sort_bird.sort_question("What did Karl Jansky discover in 1931?",
                            record=False)
check("name found", "Karl Jansky" in s["names"])
check("year found", s["years"] == ["1931"])
check("kind is dated-fact", s["kind"] == "dated-fact")
check("archive terms lead with the name",
      s["archive_terms"].startswith("Karl Jansky"))

# 3. Quoted phrases are kept whole and out of the term soup
s = sort_bird.sort_question(
    'What does "clean up your mess" mean in the house code?', record=False)
check("phrase found", "clean up your mess" in s["phrases"])
check("phrase leads archive terms",
      s["archive_terms"].startswith("clean up your mess"))

# 4. Teaching: a lesson expands the terms next time (taught, not trained)
with tempfile.TemporaryDirectory() as td:
    lp = Path(td) / "lessons.json"
    lp.write_text(json.dumps({"frankenstein": ["mary shelley", "1818"]}))
    old = sort_bird.LESSONS_PATH
    sort_bird.LESSONS_PATH = lp
    try:
        s = sort_bird.sort_question("Who wrote Frankenstein?", record=False)
    finally:
        sort_bird.LESSONS_PATH = old
check("lesson expands terms", "1818" in s["terms"]
      and "mary shelley" in s["terms"])

# 5. The attempt record is the schoolbook: a sort lands in it whole
with tempfile.TemporaryDirectory() as td:
    ap = Path(td) / "attempts.jsonl"
    old = sort_bird.ATTEMPTS_PATH
    sort_bird.ATTEMPTS_PATH = ap
    try:
        sort_bird.sort_question("What did Karl Jansky discover in 1931?")
    finally:
        sort_bird.ATTEMPTS_PATH = old
    rows = [json.loads(x) for x in ap.read_text().splitlines() if x]
check("attempt recorded", len(rows) == 1
      and rows[0]["question"].startswith("What did Karl Jansky")
      and "when" in rows[0])

print(f"test_sort_bird: {checks} checks, "
      f"{'ALL PASS' if not fails else f'{len(fails)} FAILED: {fails}'}")
sys.exit(1 if fails else 0)
