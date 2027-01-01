"""The Reply Bird — the third of the three top-layer birds.

Her one job: the answer that leaves the street, and nothing in it that
the packet does not carry.
    in : the question, the packet, and (when a debate happened) the
         Council's draft answer
    out: an answer whose evidence is quoted from the packet with its
         source named, whose gaps are stated plainly ("not in the
         record"), and whose every quotation has been checked against
         the packet before it may stand

Two tools, both hers:
  find_passage()  — the best-carrying passage in a fetched original:
                    the window with the densest sort-term presence.
  verify_quotes() — every "quoted span" in a draft must appear in the
                    packet, word for word, or it is struck and named.

She is taught, not trained: lessons live in reply_lessons.json, and
every composition is written to reply_attempts.jsonl beside this file.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
LESSONS_PATH = HERE / "reply_lessons.json"
ATTEMPTS_PATH = HERE / "reply_attempts.jsonl"


def _lessons():
    if LESSONS_PATH.exists():
        try:
            return json.loads(LESSONS_PATH.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def find_passage(text, terms, window=600):
    """The window of `text` carrying the most of `terms`. None if bare."""
    if not text:
        return None
    low = text.lower()
    probes = [t.lower() for t in terms if t and len(t) > 2]
    if not probes:
        return None
    best, best_hits = None, 0
    step = max(1, window // 2)
    for i in range(0, max(1, len(text) - window), step):
        chunk = low[i:i + window]
        hits = sum(chunk.count(p) for p in probes)
        if hits > best_hits:
            best, best_hits = (i, i + window), hits
    if best is None or best_hits == 0:
        return None
    start, end = best
    return text[start:end].strip()


def verify_quotes(draft, packet):
    """Split a draft's quoted spans into (carried, struck). A span is
    carried only if it appears in the packet word for word (whitespace
    normalised)."""
    def norm(s):
        return re.sub(r"\s+", " ", s).strip().lower()
    hay = norm(packet)
    carried, struck = [], []
    for span in re.findall(r'"([^"]{12,})"', draft or ""):
        (carried if norm(span) in hay else struck).append(span)
    return carried, struck


def compose(question, sorted_q, packet, fetched_text=None,
            source_label="", council_reply="", record=True):
    """Compose the street's answer from the packet alone."""
    passage = find_passage(fetched_text or "",
                           sorted_q.get("terms", []) +
                           sorted_q.get("names", []))
    lines = [f"# Answer — {question}", ""]
    if passage:
        lines.append("From the record, in its own words:")
        lines.append("")
        lines.append(f"> {passage}")
        lines.append("")
        lines.append(f"Source: {source_label}")
    else:
        lines.append("Not in the record: the packet gathered for this "
                     "question carries no passage that answers it. "
                     "That is the answer the street can stand behind.")
        if source_label:
            lines.append(f"(Gathered and checked: {source_label})")
    if council_reply:
        carried, struck = verify_quotes(council_reply, packet)
        lines.append("")
        lines.append("## The debate's draft, checked against the packet")
        lines.append(council_reply)
        if struck:
            lines.append("")
            lines.append("Struck — quoted in the draft but NOT carried "
                         "by the packet, word for word:")
            for s in struck:
                lines.append(f"- \"{s}\"")
        lines.append("")
        lines.append(f"(Quotations carried by the packet: {len(carried)}; "
                     f"struck: {len(struck)}.)")
    answer = "\n".join(lines) + "\n"
    if record:
        row = {"question": question,
               "passage_found": passage is not None,
               "source": source_label,
               "when": datetime.now(timezone.utc).isoformat()}
        with ATTEMPTS_PATH.open("a") as f:
            f.write(json.dumps(row) + "\n")
    return answer


if __name__ == "__main__":
    print(compose("?", {"terms": []}, "", record=False))
