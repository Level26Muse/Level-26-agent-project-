"""The Sort Bird — the first of the three top-layer birds (sort /
determine / reply, Patrick's design, Dec 17, 2026).

A bird is a mind in the Castle's sense: not trained weights, but a
worker whose rules live on paper, whose every attempt is recorded, and
who is *taught* — corrections land as lessons in lessons.json and change
what she does next time. Learning on paper, per the doctrine.

The Sort Bird's one job: take a question and sort it for the gatherers.
    in : a question, as a person asks it
    out: search terms for Dot, search terms for the open record,
         the question's kind, and the phrases/names kept whole

She does not answer. She does not judge hits (that is Determine's
perch, unbuilt). She sorts, records the attempt, and can be corrected.

Attempt record: every sort is appended to attempts.jsonl beside this
file — question, output, when. The record is the bird's schoolbook:
outcomes and corrections are how she is taught.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
LESSONS_PATH = HERE / "lessons.json"
ATTEMPTS_PATH = HERE / "attempts.jsonl"

_STOP = set("who what when where which why how was were are is is the a an "
            "of in on and or to did does do it its by for with as at from "
            "me you we i".split())
_YEAR = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")
_QUOTED = re.compile(r'"([^"]+)"|“([^”]+)”')
_NAME = re.compile(r"(?<![.!?]\s)(?<!^)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)")


def _lessons():
    if LESSONS_PATH.exists():
        try:
            return json.loads(LESSONS_PATH.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def _kind(question, years):
    q = question.lower()
    if years:
        return "dated-fact"
    if q.startswith(("who ", "whom ", "whose ")):
        return "person-fact"
    if "house" in q or "castle" in q or "we " in q[:12]:
        return "house"
    return "open-fact"


def sort_question(question, record=True):
    """Sort a question for the gatherers. Returns a dict; see module doc."""
    phrases = [a or b for a, b in _QUOTED.findall(question)]
    names = _NAME.findall(question)
    years = _YEAR.findall(question)

    body = _QUOTED.sub(" ", question)
    words = [w.strip("?,.!;:\"'()").lower() for w in body.split()]
    terms = [w for w in words if w and w not in _STOP]

    # Taught expansions: lessons keyed by a term add terms beside it.
    lessons = _lessons()
    expanded = list(terms)
    for t in terms:
        for extra in lessons.get(t, []):
            if extra not in expanded:
                expanded.append(extra)

    # Phrases and names ride whole at the head of the archive terms:
    # a name searched as a phrase finds its bearer; as loose words it
    # finds everyone. (First pin failure taught this — see test 2.)
    keep_whole = phrases + names
    dot_terms = " ".join(expanded)
    archive_terms = " ".join(keep_whole + expanded)

    out = {
        "question": question,
        "kind": _kind(question, years),
        "years": years,
        "phrases": phrases,
        "names": names,
        "terms": expanded,
        "dot_terms": dot_terms,
        "archive_terms": archive_terms.strip(),
    }
    if record:
        row = dict(out)
        row["when"] = datetime.now(timezone.utc).isoformat()
        with ATTEMPTS_PATH.open("a") as f:
            f.write(json.dumps(row) + "\n")
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(sort_question(" ".join(sys.argv[1:])), indent=2))
