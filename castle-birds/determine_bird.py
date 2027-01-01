"""The Determine Bird — the second of the three top-layer birds.

Her one job: judge the gatherers' catch before anything is fetched.
    in : the Sort Bird's sorting + the hits a gatherer brought back
         (identifier, title, creator, date)
    out: the hits ranked, each with its score and its reasons stated —
         a determination that shows its workings, never a bare order

She fetches nothing and answers nothing. The street fetches down her
ranking until an original actually carries text. Like her sister she
is taught, not trained: lessons (term boosts, demotions) live in
determine_lessons.json, and every determination is written to her
attempt record, determine_attempts.jsonl, beside this file.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
LESSONS_PATH = HERE / "determine_lessons.json"
ATTEMPTS_PATH = HERE / "determine_attempts.jsonl"


def _lessons():
    if LESSONS_PATH.exists():
        try:
            return json.loads(LESSONS_PATH.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def _norm(text):
    if not isinstance(text, str):
        text = ", ".join(str(t) for t in text) if text else ""
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower())


def rank_hits(sorted_q, hits, record=True):
    """Rank hits for fetching. Returns [{hit, score, reasons}, ...]."""
    lessons = _lessons()
    boosts = lessons.get("boost_terms", {})
    demotes = lessons.get("demote_patterns", [])
    terms = [t for t in sorted_q.get("terms", [])]
    names = sorted_q.get("names", [])
    phrases = sorted_q.get("phrases", [])
    years = sorted_q.get("years", [])

    ranked = []
    for hit in hits:
        title = _norm(hit.get("title", ""))
        creator = _norm(hit.get("creator", ""))
        date = str(hit.get("date", ""))
        score, reasons = 0, []

        for name in names + phrases:
            n = _norm(name)
            if n and n in title:
                score += 5
                reasons.append(f"title carries '{name}' whole (+5)")
            elif n and n in creator:
                score += 4
                reasons.append(f"creator is '{name}' (+4)")
        for t in terms:
            if " " in t:  # a taught expansion phrase, e.g. "mary shelley"
                if _norm(t) in title:
                    score += 5
                    reasons.append(f"title carries taught term '{t}' (+5)")
            elif re.search(rf"\b{re.escape(t)}\b", title):
                score += 2
                reasons.append(f"title carries term '{t}' (+2)")
        for y in years:
            if date.startswith(y):
                score += 3
                reasons.append(f"date is the asked year {y} (+3)")
        for t, pts in boosts.items():
            if _norm(t) in title:
                score += pts
                reasons.append(f"lesson boost '{t}' (+{pts})")
        for pat in demotes:
            if re.search(pat, title):
                score -= 4
                reasons.append(f"lesson demotion /{pat}/ (−4)")
        if not reasons:
            reasons.append("no signal in title, creator, or date (0)")
        ranked.append({"hit": hit, "score": score, "reasons": reasons})

    ranked.sort(key=lambda r: -r["score"])
    if record:
        row = {"question": sorted_q.get("question", ""),
               "ranked": [{"identifier": r["hit"].get("identifier", ""),
                           "score": r["score"], "reasons": r["reasons"]}
                          for r in ranked],
               "when": datetime.now(timezone.utc).isoformat()}
        with ATTEMPTS_PATH.open("a") as f:
            f.write(json.dumps(row) + "\n")
    return ranked


if __name__ == "__main__":
    import sys
    print(json.dumps(rank_hits({"question": "", "terms": []},
                               json.loads(sys.argv[1])), indent=2))
