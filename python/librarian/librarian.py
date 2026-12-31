#!/usr/bin/env python3
"""The Librarian — the house's finder tool.

Given a question, she searches the one source Patrick settled on — his
own download of the main-chat conversation — and returns the passage,
its source, and its date — or says "not found."

Design history: built multi-source on Dec 10, 2026, to the design in
~/workspace/goals/redundancy-witness-circuit-and-librarian/files/
redundancy-design-2026-12-05.md (§2, plus the Dec 7, 2026 settlement:
a "not found" routes to Patrick). Re-scoped by Patrick the same day:
"Make sure the librarian only reads from the conversation I sent,
1 source." One source, the conversation itself, no derivatives
competing — so the multi-source shelf, the source classes, and the
ranking are gone.

No LLM calls, no fine-tuning, no network. Deterministic search and
quotation only, Python standard library only.

Usage:
  python3 librarian.py "the question" [--max 5]

Exit codes: 0 = passages returned, 3 = not found, 2 = usage error.
"""

import argparse
import datetime
import math
import re
import sys
from pathlib import Path

HOME = Path.home()

WINDOW = 600          # chars per quoted passage, match centred
MAX_DEFAULT = 5

# --------------------------------------------------------------------------
# The one source — originals only, and only this one: Patrick's own
# download of the main-chat conversation (Sept 19, 2026 – Dec 10, 2026,
# ~15:12 CST). A verbatim export — a witness copy of the conversations;
# the database remains the original.
# --------------------------------------------------------------------------

SOURCE = (HOME / "memory" / "transcripts" /
          "conversation-2026-09-19-first-luci.txt")
SOURCE_DESC = ("Patrick's own download of the main-chat conversation "
               "(verbatim export — a witness copy; the database remains "
               "the original)")


def split_passages(text):
    """Passages are blank-line blocks — except that a long block is
    split at item starts, so a passage is the size of the thing that
    was actually written down."""
    out = []
    for b in re.split(r"\n\s*\n", text):
        if not b.strip():
            continue
        if len(b) > 1200:
            out.extend(p for p in
                       re.split(r"\n(?=- |\d+\. |#{1,3} )", b) if p.strip())
        else:
            out.append(b)
    return out


TIMESTAMP_RE = re.compile(r"\[(\d{4}-\d{2}-\d{2}) \d{2}:\d{2}:\d{2}\] ")


def split_transcript(text):
    """Passages of the conversation export: one per timestamped
    message — the export's own grain (15,209 messages). A long message
    is split further, like any long block. Returns [(passage, date)] —
    the date is the message's own, so a passage from September quotes
    as September, not as the export's file date."""
    out = []
    for part in re.split(r"\n(?=\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] )",
                         text):
        m = TIMESTAMP_RE.match(part)
        date = m.group(1) if m else None
        out.extend((piece, date) for piece in split_passages(part)
                   if piece.strip())
    return out


def load_passages():
    text = SOURCE.read_text(encoding="utf-8", errors="replace")
    return split_transcript(text)


# --------------------------------------------------------------------------
# Question handling — deterministic tokenising.
# --------------------------------------------------------------------------

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "for",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "did",
    "do", "does", "what", "when", "where", "who", "whom", "whose", "which",
    "why", "how", "it", "its", "his", "her", "hers", "their", "he", "she",
    "they", "we", "i", "you", "that", "this", "there", "here", "about",
    "into", "over", "under", "after", "before", "as", "so", "if", "than",
    "then", "our", "your", "my", "me", "him", "them", "us", "any", "some",
}

WORD_RE = re.compile(r"[a-z0-9][a-z0-9'\-]*")


def parse_question(question):
    """Return (phrases, keywords). Phrases are quoted spans in the question;
    keywords are the content words outside them."""
    phrases = [p.strip().lower() for p in
               re.findall(r'"([^"]+)"|“([^”]+)”', question)
               for p in [p[0] or p[1]] if (p[0] or p[1]).strip()]
    bare = re.sub(r'"[^"]*"|“[^”]*”', " ", question)
    keywords = []
    for tok in WORD_RE.findall(bare.lower()):
        tok = tok.strip("'-")
        if len(tok) >= 3 and tok not in STOPWORDS and tok not in keywords:
            keywords.append(tok)
    return phrases, keywords


def norm(text):
    return re.sub(r"\s+", " ", text.lower())


def kw_pattern(kw):
    """Word-boundary match for the keyword; if it has a spelling variant,
    the variant matches too — and may match as a prefix, so 'color' finds
    'colorpoint' (the asked form itself stays boundary-strict)."""
    pat = r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])"
    if kw in VARIANTS:
        pat = (r"(?<![a-z0-9])(?:" + re.escape(kw) + r"(?![a-z0-9])|"
               + re.escape(VARIANTS[kw]) + r")")
    return re.compile(pat)


def best_centre(nb, present_pats):
    """Centre for the quoted window: the occurrence cluster holding the
    most distinct keywords — the densest spot is where the answer sits."""
    occ = {}
    for kw, pat in present_pats.items():
        occ[kw] = [m.start() for m in pat.finditer(nb)]
    centres = sorted({p for ps in occ.values() for p in ps})
    best, best_score = centres[0], -1
    for c in centres:
        score = sum(1 for ps in occ.values()
                    if any(abs(p - c) <= WINDOW // 2 for p in ps))
        if score > best_score:
            best, best_score = c, score
    return best


def window(text, centre, size=WINDOW):
    if len(text) <= size:
        return text.strip()
    start = max(0, centre - size // 2)
    end = min(len(text), start + size)
    start = max(0, end - size)
    # snap to word boundaries
    if start > 0:
        sp = text.find(" ", start, centre)
        if sp != -1:
            start = sp + 1
    if end < len(text):
        sp = text.rfind(" ", centre, end)
        if sp != -1:
            end = sp
    out = text[start:end].strip()
    if start > 0:
        out = "…" + out
    if end < len(text):
        out = out + "…"
    return out


# Spelling variants — the house writes in both en-CA and en-US. If the
# question's word is absent from the record but its variant is present,
# search the variant; the word is a spelling, not a missing thing.
VARIANTS = {
    "colour": "color", "colours": "colors", "behaviour": "behavior",
    "centre": "center", "organise": "organize", "organised": "organized",
    "grey": "gray", "labelled": "labeled", "travelled": "traveled",
    "favourite": "favorite", "honour": "honor", "defence": "defense",
}
VARIANTS.update({v: k for k, v in list(VARIANTS.items())})


# --------------------------------------------------------------------------
# Passage search over the one source.
# --------------------------------------------------------------------------

def search(passages, phrases, keywords):
    """Search the conversation export. Returns (hits, stats). A hit is a
    dict: tier (3 phrase / 2 all keywords / 1 partial), date, quoted
    passage. stats carries 'blockers': content words the conversation
    never mentions at all (and no spelling variant of them either)."""
    docs = [(raw, norm(raw), date) for raw, date in passages]
    total_blocks = len(docs) or 1

    _df_cache = {}

    def docfreq(kw):
        if kw not in _df_cache:
            pat = kw_pattern(kw)
            _df_cache[kw] = sum(1 for _, nb, _d in docs if pat.search(nb))
        return _df_cache[kw]

    # Resolve each keyword against the source: present as asked, present
    # under a spelling variant, or absent altogether. A word the
    # conversation never mentions is a blocker — no passage can answer a
    # question about a thing the conversation does not contain. She
    # would rather say "not found" and name the missing word than hand
    # back a passage that does not answer; a false passage is the worse
    # failure in this house.
    resolved, blockers = [], []
    for kw in keywords:
        if docfreq(kw):
            resolved.append(kw)
        elif kw in VARIANTS and docfreq(VARIANTS[kw]):
            resolved.append(VARIANTS[kw])
        else:
            blockers.append(kw)

    # Document frequency per keyword — a word that is everywhere in the
    # conversation (patrick, level, house) carries no finding power.
    # Distinctive keywords are the ones that can actually settle a
    # question.
    distinctive = []
    for kw in resolved:
        df = docfreq(kw)
        if df and df <= 0.4 * total_blocks:
            distinctive.append(kw)
    if not distinctive:
        distinctive = list(resolved)
    pats = {kw: kw_pattern(kw) for kw in distinctive}

    partial_need = max(2, math.ceil(0.6 * len(distinctive))) if distinctive else 0

    hits = []
    for raw, nb, date in docs:
        tier = 0
        centre = None
        for ph in phrases:
            idx = nb.find(ph)
            if idx != -1:
                tier, centre = 3, idx
                break
        if tier == 0 and distinctive:
            present = [kw for kw in distinctive if pats[kw].search(nb)]
            if len(present) == len(distinctive):
                tier = 2
            elif len(present) >= partial_need:
                tier = 1
            if tier:
                centre = best_centre(nb, {kw: pats[kw] for kw in present})
        if tier:
            hits.append({
                "tier": tier, "date": date, "quote": window(raw, centre),
                "_sortdate": date or "0000-00-00",
            })
    # Ordering: match tier first; recency is the tiebreak inside a tier.
    # (The source classes and their ranking are gone — with one source
    # there is nothing to rank.)
    hits.sort(key=lambda h: (-h["tier"], -_date_key(h["_sortdate"])))
    # Drop duplicate quotations of the same passage.
    seen, out = set(), []
    for h in hits:
        key = h["quote"][:120]
        if key not in seen:
            seen.add(key)
            out.append(h)
    return out, {"blocks": total_blocks, "distinctive": distinctive,
                 "blockers": blockers}


def _date_key(d):
    try:
        return datetime.date.fromisoformat(d).toordinal()
    except ValueError:
        return 0


# --------------------------------------------------------------------------

TIER_NAMES = {3: "exact phrase", 2: "all keywords", 1: "partial"}


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The Librarian — find a passage in the conversation "
                    "Patrick sent.")
    ap.add_argument("question")
    ap.add_argument("--max", type=int, default=MAX_DEFAULT,
                    help="maximum passages to return (default 5)")
    args = ap.parse_args(argv)

    if not SOURCE.exists():
        print(f"error: the one source is not on its shelf: {SOURCE}",
              file=sys.stderr)
        return 2

    phrases, keywords = parse_question(args.question)
    passages = load_passages()
    hits, stats = search(passages, phrases, keywords)
    # Blocker rule: if the conversation never mentions a content word in
    # the question (nor any spelling variant of it), no keyword passage
    # can answer — only an exact-phrase hit still stands.
    if stats["blockers"] and not any(h["tier"] == 3 for h in hits):
        hits = []
    hits = hits[: args.max]

    dates = [d for _raw, d in passages if d]
    span = f"{min(dates)} – {max(dates)}" if dates else "undated"
    searched = (f"{SOURCE} — {SOURCE_DESC}, {span} "
                f"({stats['blocks']} passages)")

    if hits:
        print(f"Q: {args.question}\n")
        for i, h in enumerate(hits, 1):
            when = f" — {h['date']}" if h["date"] else ""
            print(f"{i}. [{TIER_NAMES[h['tier']]}] {SOURCE}{when}")
            print(f"   {h['quote']}\n")
        print(f"Searched: {searched}.")
        return 0

    print("not found")
    if stats["blockers"]:
        words = ", ".join(f'"{w}"' for w in stats["blockers"])
        print(f"The conversation never mentions: {words}.")
    print("Searched:")
    print(f"  - {searched}")
    print('Per the Dec 7, 2026 settlement: a "not found" routes to '
          "Patrick — ask him.")
    return 3


if __name__ == "__main__":
    sys.exit(main())
