#!/usr/bin/env python3
"""The Librarian, v2 — the multi-shelf finder.

v1 (librarian.py, untouched) reads one source: the conversation
Patrick sent. On Dec 11, 2026 Patrick widened her remit: she is to
read the Spaces, the files, the media index, and everywhere the
guest-chat information lives (Claude, Qwen, and the other houses).
That ruling supersedes his Dec 10, 2026 one-source re-scope.

Same matching contract as v1, word for word: exact phrase > all
keywords > partial (>= max(2, 60%) of the distinctive keywords);
keywords in over 40% of passages carry no finding power; en-CA/en-US
spelling variants; the blocker rule (a content word absent from the
whole index = "not found" naming the word, unless an exact-phrase
hit stands); ~600-char verbatim quotes centred on the densest
keyword cluster. What changed is only the shelves, and the ranking:
tier first, then shelf class (conversation > guests > record >
piles > forge > projects > spaces > media), then recency.

Dec 11, 2026, Patrick's word: the conversation shelf no longer
stops where his downloaded export ends (2026-12-10 21:12:37 UTC).
A second file, live-conversation.txt beside this script, continues
the same conversation in the export's own format, appended by
merge_live.py from the main chat's record past a watermark.

Dec 12, 2026, Patrick's word (actively improve the Librarian):
the Forge's own working files joined the shelves as their own
class, "forge", ranked between piles and projects; and a
--speaker filter can restrict the conversation shelf to one side
of the conversation — "you" (Patrick's messages, the "You:"
prefix) or "keeper" (the keeper's, the "Muse AI:" prefix). The
speaker is tagged at build time from each message's prefix, so
every passage of a message carries its speaker.

Later Dec 12, 2026, same instruction: a --shelf filter searches
only the named shelf (repeatable), so a much-discussed claim's
own entry can be asked for directly — e.g. --shelf forge returns
the ledger's F-0003 at rank 1 in its class — without bending the
settled ranking, which still governs every unfiltered search.

Dec 16, 2026, Patrick's word (rework the Librarian — he had asked
Dec 12 for her to be actively improved, and the matching weakness
sat on the slate since): keyword matching now folds inflected forms
to a stem (Porter-lite) with a suffix tail, so a question's word
form no longer has to equal the record's — 'propose' finds
'proposed' and 'proposal'; 'name' finds 'names' and 'naming'. The
rest of the contract is untouched: tiers, the 60% partial bar, the
40% distinctiveness cap, the blocker rule, verbatim quotes. Known
limit, stated plainly: derivational kinship is not folded —
'dreamer' does not find 'dream'; a question's rarer word for a
common thing can still miss, and a not-found still routes to
Patrick.

Dec 26, 2026 (Slice 1 of the Dot improvements — three-chair build:
Level 26 builds, Glimmer tests, Vesper design-checks; specs
DOT-SLICE1-DESIGN-CHECK-VESPER.md and DOT-SLICE1-TESTS-GLIMMER.md):
an identifier channel beside the keyword road. Identifier-shaped
tokens (hashes, structured ids, dates, paths, filenames, ellipsis
forms) are classified deterministically, matched by exact / prefix /
substring / both-ends-ellipsis, NEVER stemmed, and reported in their
own [identifier] tier with counts never blended into the keyword
tiers. Fix round 1 (Dec 26, 2026, the seats' settlements): date
matches report in a separate [date] tier (kinds date-field /
date-text) — a date is not an identity; the collision line
distinguishes a unique exact hit from no exact hit; and the
receipt counts truncated identifiers among the returned hits. The receipt now gives every parsed token a disposition —
stopwords, over-cap words (named with their document frequency),
too-short tokens, duplicates, routed identifiers, expansions tried
— and names, per hit, which terms matched, in what form, and which
are missing. A stem hit reads as stem-matched in the hit itself.

No LLM calls, no network. Deterministic search and quotation only,
Python standard library only.

Usage:
  python3 librarian2.py --build
  python3 librarian2.py "the question" [--max 5] [--speaker you|keeper]
  python3 librarian2.py "the question" --shelf forge [--shelf piles]

Exit codes: 0 = passages returned, 3 = not found, 2 = usage error.
"""

import argparse
import datetime
import html as html_mod
import json
import math
import os
import re
import sys
import time
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
INDEX_PATH = HERE / "index-v2.jsonl"
MANIFEST_PATH = HERE / "index-manifest.json"

WINDOW = 600          # chars per quoted passage, match centred
MAX_DEFAULT = 5
MAX_TEXT_BYTES = 5 * 1024 * 1024   # per-file text bound, noted in manifest

TEXT_EXTS = {".md", ".txt", ".json", ".html", ".csv"}

CLASS_ORDER = ["conversation", "guests", "record", "dreams", "piles",
               "forge", "projects", "spaces", "museum", "media"]
CLASS_RANK = {c: i for i, c in enumerate(CLASS_ORDER)}

# Directories never walked: machinery, credentials, build output.
SKIP_DIR_NAMES = {"node_modules", "venv", ".venv", "__pycache__",
                  "keys", ".git"}
# Path fragments that mark a credential/secret file — never indexed.
# Matched against EVERY component of the path, not just the file
# name (Grok audit fix, Dec 31, 2026): a config.json inside a
# secrets/ folder, or an oauth_tokens.json anywhere, is a credential
# file wherever it sits. Substring matching is the house style and
# fails closed — "auth" also catches "authors", which costs a file
# its index place and never costs a secret its cover.
SENSITIVE_FRAGMENTS = ("credential", "secret", "password", "apikey",
                       "api-key", "id_rsa", "id_ed25519", ".env",
                       "token", "oauth", "auth", "cookie", "private",
                       ".ssh", ".aws")

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def valid_date(s):
    try:
        datetime.date.fromisoformat(s)
        return s
    except (ValueError, TypeError):
        return None


def file_date(path, text):
    """A YYYY-MM-DD in the filename, else the first one in the text,
    else the file's mtime date."""
    for m in DATE_RE.finditer(path.name):
        d = valid_date(m.group(0))
        if d:
            return d
    for m in DATE_RE.finditer(text[:100000]):
        d = valid_date(m.group(0))
        if d:
            return d
    try:
        ts = path.stat().st_mtime
        return datetime.date.fromtimestamp(ts).isoformat()
    except OSError:
        return None


def is_sensitive(path):
    parts = [p.lower() for p in path.parts]
    name = parts[-1] if parts else ""
    return (any(f in part for part in parts
                for f in SENSITIVE_FRAGMENTS)
            or name.endswith((".pem", ".key")))


def skip_dir(name):
    # Hidden directories (.ssh, .aws, .git, .space-build*, ...) are
    # machinery or credentials by house convention — never walked.
    return name in SKIP_DIR_NAMES or name.startswith(".")


def read_text(path):
    """Read a text file under the size bound; None if skipped."""
    try:
        if path.stat().st_size > MAX_TEXT_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def strip_html(text):
    text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return html_mod.unescape(text)


# --------------------------------------------------------------------------
# Passage splitting — v1's, unchanged.
# --------------------------------------------------------------------------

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

# The speaker prefix that follows the timestamp in both conversation
# files: "You:" is Patrick, "Muse AI:" is the keeper. A part with no
# recognisable prefix (the export's header line) gets speaker None.
SPEAKER_RE = re.compile(
    r"\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] (You|Muse AI):")
SPEAKERS = {"You": "you", "Muse AI": "keeper"}


def split_transcript(text):
    """Passages of the conversation export: one per timestamped
    message — the export's own grain. Returns [(passage, date,
    speaker)]; every piece of a message carries the message's
    speaker ("you" / "keeper" / None)."""
    out = []
    for part in re.split(r"\n(?=\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] )",
                         text):
        m = TIMESTAMP_RE.match(part)
        date = m.group(1) if m else None
        sm = SPEAKER_RE.match(part)
        speaker = SPEAKERS[sm.group(1)] if sm else None
        out.extend((piece, date, speaker) for piece in split_passages(part)
                   if piece.strip())
    return out


# --------------------------------------------------------------------------
# Shelf gathering. Each gatherer yields (shelf_class, source_path, date,
# passage_text) and counts its files into stats.
# --------------------------------------------------------------------------

def walk_text_files(root, stats, exts=None):
    """Yield text-format files under root, honouring the skip rules.
    exts defaults to TEXT_EXTS; a shelf whose manifest entry names
    its own extensions passes them through (Grok audit fix,
    Dec 31, 2026 — the projects shelf's (.md, .py) filter for
    ai-agent-project never matched while the walk only ever
    yielded TEXT_EXTS, which has no .py)."""
    if exts is None:
        exts = TEXT_EXTS
    if not root.exists():
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not skip_dir(d)]
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if p.suffix.lower() not in exts:
                continue
            if is_sensitive(p):
                stats["skipped_sensitive"] += 1
                continue
            yield p


def add_file(records, stats, shelf, path):
    text = read_text(path)
    if text is None:
        stats["skipped_unreadable"] += 1
        return
    if path.suffix.lower() == ".html":
        text = strip_html(text)
    date = file_date(path, text)
    pieces = split_passages(text)
    if pieces:
        stats["files"][shelf] = stats["files"].get(shelf, 0) + 1
    for piece in pieces:
        records.append({"text": piece, "source": str(path),
                        "date": date, "shelf": shelf})


def gather_conversation(records, stats):
    src = (HOME / "memory" / "transcripts" /
           "conversation-2026-09-19-first-luci.txt")
    if not src.exists():
        return
    # Through the size-checked reader (Grok audit fix,
    # Dec 31, 2026): this road and gather_live used to read
    # directly, so the per-file bound the manifest states
    # bound every shelf except the conversation itself.
    text = read_text(src)
    if text is None:
        stats["skipped_unreadable"] += 1
        return
    stats["files"]["conversation"] = 1
    for piece, date, speaker in split_transcript(text):
        records.append({"text": piece, "source": str(src),
                        "date": date, "shelf": "conversation",
                        "speaker": speaker})


def gather_live(records, stats):
    """The conversation's continuation: live-conversation.txt, in
    the export's own format, holding the main chat's user/assistant
    messages from the moment the export ends (2026-12-10 21:12:37
    UTC, its last line) onward. Kept current by merge_live.py,
    which appends new messages past the watermark in
    live-watermark.json. Same shelf as the export — it is the same
    conversation, continued."""
    src = HERE / "live-conversation.txt"
    if not src.exists():
        return
    text = read_text(src)
    if text is None:
        stats["skipped_unreadable"] += 1
        return
    stats["files"]["conversation"] = \
        stats["files"].get("conversation", 0) + 1
    for piece, date, speaker in split_transcript(text):
        records.append({"text": piece, "source": str(src),
                        "date": date, "shelf": "conversation",
                        "speaker": speaker})


def gather_guests(records, stats):
    ws = HOME / "workspace"
    roots, seen = [], set()

    def add_root(p):
        rp = p.resolve() if p.exists() else p
        if rp not in seen:
            seen.add(rp)
            roots.append(p)

    add_root(ws / "guest-visits")
    for pat in ("*claude*", "*qwen*", "*guest*", "*communication-sitting*"):
        for p in sorted(ws.glob(pat)):
            add_root(p)
    for root in roots:
        if root.is_dir():
            for f in walk_text_files(root, stats):
                add_file(records, stats, "guests", f)
        elif root.is_file() and root.suffix.lower() in TEXT_EXTS \
                and not is_sensitive(root):
            add_file(records, stats, "guests", root)


def gather_record(records, stats):
    # Daily logs, people, groups — NOT memory/bank or memory/index
    # (platform derivatives), and not the other platform-kept
    # derivative dirs (products, shopping) or the transcript (.txt,
    # which is the conversation shelf's source in any case).
    mem = HOME / "memory"
    excluded = {"bank", "index", "products", "shopping", "transcripts"}
    for f in walk_text_files(mem, stats):
        rel = f.relative_to(mem)
        if rel.parts and rel.parts[0] in excluded:
            continue
        if f.suffix.lower() != ".md":
            continue
        add_file(records, stats, "record", f)


def gather_piles(records, stats):
    for name in ("MEMORY.md", "USER.md", "SOUL.md", "IDENTITY.md",
                 "AGENTS.md", "HEARTBEAT.md", "TOOLS.md"):
        p = HOME / name
        if p.exists():
            add_file(records, stats, "piles", p)
    for p in sorted((HOME / "workspace" / "goals").glob("*/GOAL.md")):
        add_file(records, stats, "piles", p)


def gather_dreams(records, stats):
    """Dreams shelf: ~/dreams — the dreamer's dated pages and
    Patrick's NOTE-TO-THE-DREAMER.md. Added Dec 16, 2026 at
    Patrick's word ("the librarian should be able to inform you
    about the systems dreams"). Top level only: the alignment/
    subfolder is the platform's derivative synthesis, not a dream,
    and stays off the shelf — derivatives are pointers, never
    evidence. Ranked with the originals, just below record."""
    dreams = HOME / "dreams"
    if not dreams.exists():
        return
    for p in sorted(dreams.glob("*.md")):
        if p.is_file() and not is_sensitive(p):
            add_file(records, stats, "dreams", p)


def gather_forge(records, stats):
    """The Forge's own working files — README, ledger, dissent.
    Added Dec 12, 2026 at Patrick's word: before that the Forge sat
    on no shelf, reachable only through its design papers (projects)
    and its Space (spaces), never through the ledger itself."""
    forge = HOME / "workspace" / "forge"
    for name in ("README.md", "ledger.md", "dissent.md"):
        p = forge / name
        if p.exists() and not is_sensitive(p):
            add_file(records, stats, "forge", p)


def gather_projects(records, stats):
    rn = HOME / "workspace" / "research_notes"
    for f in walk_text_files(rn, stats):
        if f.suffix.lower() == ".md":
            add_file(records, stats, "projects", f)
    goals = HOME / "workspace" / "goals"
    for f in walk_text_files(goals, stats):
        rel = f.relative_to(goals)
        if len(rel.parts) >= 2 and rel.parts[1] == "files":
            add_file(records, stats, "projects", f)
    # Dec 19, 2026 coverage pass (Dot audit): the living project code,
    # teaching notes, flow queue and master/your_files papers sat on no
    # shelf — Dot could quote the log about the Nursery but not the
    # Nursery. Originals only; proactivity contributes its diff/audit
    # records, never base64 transport packets.
    # Dec 26, 2026 coverage pass (Patrick's word: "the more she can
    # read the more she can find"): the Trim Shelf and the workspace
    # docs folder sat on no shelf — Dot could quote the record about
    # the trims but not read the trims' own home, nor the house's
    # playbook folder (house-accounts, memory-completed, runbooks).
    # Both are living record; they join projects here.
    for root, exts in ((HOME/"workspace"/"ai-agent-project", (".md", ".py")),
                       (HOME/"workspace"/"teaching", (".md",)),
                       (HOME/"workspace"/"flow", (".md",)),
                       (HOME/"workspace"/"trim-shelf", (".md",)),
                       (HOME/"workspace"/"castle-index", (".md",)),
                       (HOME/"workspace"/"docs", (".md",)),
                       (HOME/"workspace"/"your_files", (".md",))):
        for f in walk_text_files(root, stats, exts):
            if f.suffix.lower() in exts:
                add_file(records, stats, "projects", f)
    pro = HOME / "workspace" / "proactivity"
    if pro.exists():
        for f in sorted(pro.glob("*/*DIFF*.md")) + sorted(pro.glob("audit-*.md")):
            if not is_sensitive(f):
                add_file(records, stats, "projects", f)


def gather_spaces(records, stats):
    ts = HOME / "workspace" / "ts-spaces"
    if not ts.exists():
        return
    for space in sorted(ts.iterdir()):
        if not space.is_dir():
            continue
        for name in ("space.json", "index.html", "AGENTS.md"):
            p = space / name
            if p.exists() and not is_sensitive(p):
                add_file(records, stats, "spaces", p)


def gather_museum(records, stats):
    """Museum shelf: ~/workspace/museum — the archive of record.
    EXCLUDED by design until Patrick's ruling of Dec 13, 2026
    ("Put the museum on her shelves too"). Ranked below the living
    shelves, above media: archived originals answer when nothing
    living holds the text, and never outrank the current record."""
    museum = HOME / "workspace" / "museum"
    for f in walk_text_files(museum, stats):
        if f.suffix.lower() in (".md", ".txt"):
            add_file(records, stats, "museum", f)


SIDECAR_EXTS = {".json", ".md", ".txt"}


def gather_media(records, stats):
    """Media shelf: the passage for a file is its path/name, plus any
    sidecar text (.json/.md/.txt with the same stem, beside it). A
    bare media file's passage is its path/name only — this shelf
    finds that a file exists and what it is named, never what is
    inside an image."""
    roots = [HOME / "workspace" / "user" / "media_library",
             HOME / "workspace" / "user" / "files"]
    for root in roots:
        if not root.exists():
            continue
        all_files = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if not skip_dir(d)]
            for fn in sorted(filenames):
                p = Path(dirpath) / fn
                if not is_sensitive(p):
                    all_files.append(p)
                else:
                    stats["skipped_sensitive"] += 1
        by_stem = {}
        for p in all_files:
            by_stem.setdefault((str(p.parent), p.stem), []).append(p)
        consumed = set()
        for p in all_files:
            if p in consumed:
                continue
            siblings = by_stem.get((str(p.parent), p.stem), [])
            sidecars = [s for s in siblings if s != p
                        and s.suffix.lower() in SIDECAR_EXTS]
            text = str(p)
            if sidecars:
                consumed.update(sidecars)
                for s in sidecars:
                    st = read_text(s)
                    if st:
                        text += "\n\n" + st
            elif p.suffix.lower() in TEXT_EXTS:
                own = read_text(p)
                if own:
                    text += "\n\n" + own
            date = file_date(p, text)
            pieces = split_passages(text)
            if pieces:
                stats["files"]["media"] = \
                    stats["files"].get("media", 0) + 1
            for piece in pieces:
                # Keep the path on every passage from this file, so a
                # name search and a sidecar-content search both land
                # on the file itself.
                if piece.strip() != str(p):
                    piece = f"{p}\n{piece}"
                records.append({"text": piece, "source": str(p),
                                "date": date, "shelf": "media"})


GATHERERS = [gather_conversation, gather_live, gather_guests,
             gather_record, gather_dreams, gather_piles, gather_forge,
             gather_projects, gather_spaces, gather_museum,
             gather_media]


def build():
    t0 = time.time()
    records = []
    stats = {"files": {}, "skipped_sensitive": 0, "skipped_unreadable": 0}
    for g in GATHERERS:
        g(records, stats)
    # Write to a temp file and swap (Grok audit fix,
    # Dec 31, 2026): the index used to be overwritten in
    # place, so a crash mid-build corrupted the only index.
    # The temp file sits beside the index so os.replace is
    # a same-filesystem rename — the standing index is the
    # old one whole or the new one whole, never a torn mix.
    tmp_path = INDEX_PATH.with_name(INDEX_PATH.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        for r in records:
            r = dict(r, nb=norm(r["text"]))
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, INDEX_PATH)
    per_class = {}
    for c in CLASS_ORDER:
        per_class[c] = {
            "files": stats["files"].get(c, 0),
            "passages": sum(1 for r in records if r["shelf"] == c),
        }
    manifest = {
        "tool": "librarian2.py",
        "built_at": datetime.datetime.now(datetime.timezone.utc)
                    .isoformat(),
        "index": str(INDEX_PATH),
        "total_passages": len(records),
        "total_files": sum(per_class[c]["files"] for c in CLASS_ORDER),
        "build_seconds": round(time.time() - t0, 1),
        "per_class": per_class,
        "skipped_sensitive_files": stats["skipped_sensitive"],
        "skipped_unreadable_or_oversize": stats["skipped_unreadable"],
        "bounds_and_exclusions": [
            f"Per-file text bound: files over {MAX_TEXT_BYTES} bytes "
            "are skipped (counted above).",
            "Skipped everywhere: binaries, venvs, node_modules, "
            "hidden dirs, and any keys/ directory.",
            "Credential files are never indexed: any path whose "
            "components carry credential/secret/password/apikey/"
            "token/oauth/auth/cookie/private/.env/.ssh/.aws/"
            "id_rsa/id_ed25519, or a name ending .pem/.key; no "
            "credential values are read or printed.",
            "~/workspace/models and ~/workspace/own-weights are not "
            "shelves and are not walked.",
            "~/workspace/museum (the archive of record) is its own "
            "shelf since Patrick's ruling of Dec 13, 2026, ranked "
            "below the living shelves and above media — archived "
            "originals, quoted like any other shelf.",
            "record shelf excludes memory/bank, memory/index, "
            "memory/products, memory/shopping (platform derivatives) "
            "and memory/transcripts (the conversation shelf's source).",
            "media shelf: a passage is a file's path/name plus any "
            "sidecar text — it finds that a file exists and what it "
            "is named, never what is inside an image.",
            "conversation shelf is two files: Patrick's downloaded "
            "export (Sept 19 to Dec 10, 2026, 21:12:37 UTC) and "
            "live-conversation.txt, the same conversation continued "
            "from that moment by merge_live.py (user/assistant "
            "messages only, export format, UTC stamps).",
            "projects shelf also walks ai-agent-project (.md/.py), teaching, flow, your_files (.md) and proactivity diff/audit records since Dec 19, 2026 coverage pass; base64 transport packets excluded. Since the Dec 26, 2026 coverage pass (Patrick's word) it also walks trim-shelf (.md) and workspace/docs (.md).",
            "forge shelf: ~/workspace/forge/ (README.md, ledger.md, "
            "dissent.md) — added Dec 12, 2026; ranked between piles "
            "and projects.",
            "dreams shelf: ~/dreams/*.md — the dreamer's dated "
            "pages and NOTE-TO-THE-DREAMER.md, added Dec 16, 2026 "
            "at Patrick's word; ranked just below record. The "
            "alignment/ subfolder (derivative synthesis) is "
            "excluded.",
            "conversation passages carry a speaker tag from their "
            "message prefix ('you' = Patrick, 'keeper' = Muse AI); "
            "--speaker restricts the conversation shelf to one side.",
        ],
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n",
                             encoding="utf-8")
    print(f"built {INDEX_PATH}")
    for c in CLASS_ORDER:
        print(f"  {c}: {per_class[c]['files']} files, "
              f"{per_class[c]['passages']} passages")
    print(f"  total: {manifest['total_files']} files, "
          f"{len(records)} passages, {manifest['build_seconds']}s")
    print(f"manifest: {MANIFEST_PATH}")
    return 0


# --------------------------------------------------------------------------
# Question handling — v1's, unchanged.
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


# --------------------------------------------------------------------------
# Slice 1: identifier classification and matching (Vesper's edges).
# --------------------------------------------------------------------------

ELLIPSIS = "…"
KNOWN_EXTS = (".md", ".py", ".json", ".jsonl", ".txt")
_HEX = set("0123456789abcdef")
_ID_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9._/…:\-]*")
_KIND_RANK = {"id-exact": 0, "id-ellipsis": 1, "id-prefix": 2,
              "id-substring": 3}


def _classify_identifier(t):
    """Identifier-shaped? Return the classification reason, or None.
    Deterministic edges: the digit is the tell for structured ids; a
    bare year or bare number is NOT identifier-shaped; 'cafe' is
    never an identifier; a hyphenated word with no digit (well-known,
    follow-up) stays a keyword."""
    if ELLIPSIS in t:
        a, _, b = t.partition(ELLIPSIS)
        if len(a) >= 3 and len(b) >= 3:
            return "ellipsis form"
        return None
    if valid_date(t):
        return "date"
    if re.match(r"\d{4}-\d{2}-\d{2}[t ]", t) and valid_date(t[:10]):
        return "date"
    if "/" in t:
        return "path"
    if any(t.endswith(e) and len(t) > len(e) + 1 for e in KNOWN_EXTS):
        return "filename"
    if t and all(c in _HEX for c in t):
        if (len(t) >= 7 and any(c.isdigit() for c in t)) or len(t) >= 12:
            # A short hash is a short-form identifier (Glimmer's
            # acceptance wording): the label says so, so a 7-char
            # commit is never read as a full hash.
            return "hash (short-form)" if len(t) <= 10 else "hash"
        return None
    if ("-" in t or "_" in t) and any(c.isdigit() for c in t) \
            and any(c.isalpha() for c in t) \
            and re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)+", t):
        return "structured id"
    return None


def _record_tokens(value):
    """Identifier-candidate tokens in one field value (lowercased),
    trailing sentence punctuation trimmed."""
    out = set()
    for tok in _ID_TOKEN_RE.findall(value.lower()):
        tok = tok.rstrip(".,;:)")
        if len(tok) >= 3:
            out.add(tok)
    return out


def _id_match(q, r, path_ok):
    """Match kind of record token r against query identifier q, or
    None. Strongest first; never stemmed; prefix minimum 6;
    substring for paths/filenames only. A record token written in
    ellipsis form (the record's abbreviation habit) matches by its
    head — and the hit is flagged truncated-in-source by the caller,
    never silently completed."""
    if ELLIPSIS in q:
        a, _, b = q.partition(ELLIPSIS)
        if len(r) >= len(a) + len(b) and r.startswith(a) \
                and r.endswith(b):
            return "id-ellipsis"
        return None
    if path_ok:
        # Paths/filenames match whole or by substring only. The
        # prefix branches below are for hash-like tokens: a long
        # filename query "starting with" a short ordinary token
        # ('design') is noise, not identity.
        if q == r:
            return "id-exact"
        if len(q) >= 4 and q in r:
            return "id-substring"
        return None
    if ELLIPSIS in r:
        head, _, tail = r.partition(ELLIPSIS)
        if len(head) >= 6 and q == head:
            return "id-prefix"
        if len(head) >= 6 and q.startswith(head) \
                and (not tail or q.endswith(tail)):
            return "id-prefix"
        return None
    if q == r:
        return "id-exact"
    if len(q) >= 6 and len(r) >= 6:
        if q.startswith(r) or r.startswith(q):
            return "id-prefix"
    if path_ok and len(q) >= 4 and q in r:
        return "id-substring"
    return None


def parse_question(question):
    """Return (phrases, keywords, id_tokens, dispositions). Phrases
    are quoted spans in the question; keywords are the content words
    outside them (v1's contract); id_tokens are identifier-shaped
    tokens routed to the identifier channel ({token, reason});
    dispositions record every parsed token's fate for the receipt —
    keyword, identifier channel, stopword, too short, duplicate, or
    no searchable form. Silence about a token is the failure."""
    phrases = [p.strip().lower() for p in
               re.findall(r'"([^"]+)"|“([^”]+)”', question)
               for p in [p[0] or p[1]] if (p[0] or p[1]).strip()]
    bare = re.sub(r'"[^"]*"|“[^”]*”', " ", question)
    keywords, id_tokens, dispositions = [], [], []
    seen = set()
    for raw in bare.split():
        forced = raw.lower().startswith("id:")
        t = raw[3:] if forced else raw
        t = t.strip("`'\".,;:!?()[]{}<>*").lower() \
            .replace("...", ELLIPSIS)
        if not t:
            continue
        reason = "override (id:)" if forced else _classify_identifier(t)
        if reason:
            if t in seen:
                dispositions.append((t, "duplicate — folded"))
                continue
            seen.add(t)
            id_tokens.append({"token": t, "reason": reason})
            # Fix round 1 (Vesper's settlement, Dec 26, 2026): a date
            # is not an identity — date-classified tokens report in
            # their own [date] tier/channel, never [identifier].
            channel = "date" if reason == "date" else "identifier"
            dispositions.append((t, f"{channel} channel ({reason})"))
            continue
        subs = WORD_RE.findall(t)
        if not subs:
            dispositions.append((t, "no searchable form"))
            continue
        for tok in subs:
            tok = tok.strip("'-")
            if not tok:
                continue
            if len(tok) < 3:
                dispositions.append((tok, "too short — dropped"))
            elif tok in STOPWORDS:
                dispositions.append((tok, "stopword — dropped"))
            elif tok in seen:
                dispositions.append((tok, "duplicate — folded"))
            else:
                seen.add(tok)
                keywords.append(tok)
                dispositions.append((tok, "keyword"))
    return phrases, keywords, id_tokens, dispositions


def norm(text):
    return re.sub(r"\s+", " ", text.lower())


# Suffix tail a stem may grow back when matching (Dec 16, 2026 rework):
# propose ~ proposed, proposal, proposing; name ~ names, named, naming.
_SUFFIX_TAIL = (r"(?:e|es|s|d|ed|ing|ings|tion|tions|sion|sions|ion|ions|"
                r"ment|ments|ness|ly|er|ers|est|al|als|ity|ities|ies|"
                r"ise|ize|ised|ized|ising|izing|ous|ive|ives)?")


def _stem(w):
    """Porter-lite stem: fold a word's inflected forms to one stem so
    'propose', 'proposed' and 'proposal' are one keyword. Conservative —
    a short list of well-known English suffix rules, each applied once."""
    if w.endswith("sses"):
        w = w[:-2]                       # caresses -> caress
    elif w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "i"                 # ponies -> poni
    elif w.endswith("ss"):
        pass
    elif w.endswith("s") and len(w) > 3:
        w = w[:-1]                       # names -> name
    for suf in ("ing", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 2:
            base = w[: -len(suf)]
            if base.endswith(("at", "bl", "iz")):
                base += "e"
            elif (len(base) >= 2 and base[-1] == base[-2]
                    and base[-1] not in "aeioulsz"):
                base = base[:-1]         # hopping -> hop
            elif (len(base) == 3 and base[0] not in "aeiou"
                    and base[1] in "aeiou" and base[2] not in "aeiouwxy"):
                base += "e"              # naming -> nam -> name
            w = base
            break
    if w.endswith("y") and len(w) > 3 and w[-2] not in "aeiou":
        w = w[:-1] + "i"                 # happy -> happi
    for suf, rep in (("ational", "ate"), ("tional", "tion"),
                     ("fulness", "ful"), ("ousness", "ous"),
                     ("iveness", "ive")):
        if w.endswith(suf) and len(w) - len(suf) >= 2:
            w = w[: -len(suf)] + rep
            break
    for suf in ("tion", "sion"):
        if w.endswith(suf) and len(w) > len(suf) + 1 \
                and w[-len(suf) - 1] in "st":
            w = w[: -len(suf)]           # suggestion -> suggest
            break
    for suf in ("ement", "ment", "ance", "ence", "able", "ible",
                "ism", "ist", "ity", "ive", "ous", "ful", "less"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            break
    if w.endswith("al") and len(w) > 4:
        w = w[:-2]                       # proposal -> propos
    if w.endswith("e") and len(w) > 3:
        w = w[:-1]                       # propose -> propos, name -> nam
    return w


def kw_pattern(kw):
    """Match the keyword in any of its inflected forms: the word folds
    to a stem and the stem may grow a suffix tail, so 'propose' finds
    'proposed' and 'proposal', 'name' finds 'names' and 'naming'.
    (Before Dec 16, 2026 this was boundary-strict exact form, and a
    question phrased in one form missed a record written in another —
    the miss Patrick caught that evening.) A spelling variant matches
    under its own stem too, and may still match as a prefix, so 'color'
    finds 'colorpoint'. Words under 4 letters stay exact — too little
    to fold safely."""
    forms = [kw]
    if kw in VARIANTS:
        forms.append(VARIANTS[kw])
    alts = []
    for i, form in enumerate(forms):
        if len(form) < 4:
            alts.append(re.escape(form)
                        + (r"(?![a-z0-9])" if i == 0 else ""))
            continue
        stem = "-".join(_stem(p) for p in form.split("-"))
        if i == 0:
            # The exact form always matches itself (Dec 17, 2026 fix):
            # _stem strips suffixes the tail cannot grow back
            # (diligence -> dilig, evidence -> evid, movement -> mov),
            # so without this Dot reported "no shelf mentions
            # diligence" while the passage sat in her own index.
            alts.append("(?:" + re.escape(stem) + _SUFFIX_TAIL + "|"
                        + re.escape(form) + r"(?:s|es)?)(?![a-z0-9])")
        else:
            alts.append("(?:" + re.escape(stem) + _SUFFIX_TAIL
                        + r"(?![a-z0-9])|" + re.escape(form) + ")")
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(alts) + ")")

def _kw_needles(kw):
    """Substrings any kw_pattern match must contain (stem or exact form,
    plus spelling variant). Prefilter only: regex still decides."""
    forms=[kw]+([VARIANTS[kw]] if kw in VARIANTS else [])
    out=[]
    for f in forms:
        out.append(f)
        if len(f)>=4: out.append("-".join(_stem(x) for x in f.split("-")))
    return tuple(dict.fromkeys(n for n in out if n))

def _kw_present(kw, pat, nb):
    return any(n in nb for n in _kw_needles(kw)) and bool(pat.search(nb))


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
# Passage search over every shelf — v1's contract, multi-shelf ranking.
# --------------------------------------------------------------------------

def _word_kind(form, word):
    """How a record word matched a keyword form: exact, prefix, or
    stem. A stem match must read as stem-matched in the hit itself
    (Vesper's dentist pin), never be discoverable only by reading
    the passage."""
    if word == form:
        return "exact"
    if word.startswith(form):
        return "prefix"
    stem = lambda w: "-".join(_stem(p) for p in w.split("-"))
    if stem(word) == stem(form):
        return "stem"
    return "stem"


def _lev(a, b, cap=2):
    """Levenshtein distance, early-exiting above cap."""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        best = i
        for j, cb in enumerate(b, 1):
            v = min(prev[j] + 1, cur[j - 1] + 1,
                    prev[j - 1] + (ca != cb))
            cur.append(v)
            best = min(best, v)
        if best > cap:
            return cap + 1
        prev = cur
    return prev[-1]


def _nearest_terms(docs, w, n=3):
    """Close neighbours of a blocker word in the index vocabulary —
    so a not-found teaches how to ask again (Slice 1, item 9's
    first step). Only computed on the blocker path."""
    vocab = set()
    for d in docs:
        vocab.update(t for t in WORD_RE.findall(d["nb"]) if len(t) >= 3)
    sw = _stem(w)
    out = []
    for v in vocab:
        if v == w:
            continue
        if _stem(v) == sw or v[:4] == w[:4] or _lev(w, v) <= 2:
            out.append(v)
    out.sort(key=lambda v: (_lev(w, v), v))
    return out[:n]


def search_identifiers(docs, id_tokens, limit=None):
    """The identifier channel. Returns (hits, per-token stats).
    Fields searched: text, source, date. Counts live here, never
    blended into the keyword tiers. A hit carries the query token,
    the record token matched, the kind, the field, and any
    truncated-in-source (ellipsis) forms of the identifier the
    passage itself writes — flagged, never silently completed."""
    per_token = {}
    hits = []
    for spec in id_tokens:
        q = spec["token"]
        channel = "date" if spec["reason"] == "date" else "identifier"
        path_ok = spec["reason"] in ("path", "filename",
                                     "override (id:)")
        matched = {}
        tok_hits = []
        for d in docs:
            cand_hits = []
            for field in ("text", "source", "date"):
                value = d["text"] if field == "text" else \
                    (d["source"] or "") if field == "source" else \
                    (d["date"] or "")
                if not value:
                    continue
                for r in _record_tokens(value):
                    kind = _id_match(q, r, path_ok)
                    if kind:
                        # Date matches report their own kinds
                        # (fix round 1): date-field when the
                        # passage's date field matched, date-text
                        # otherwise; the rank stays the underlying
                        # identifier rank.
                        dkind = kind
                        if channel == "date":
                            dkind = "date-field" if field == "date" \
                                else "date-text"
                        cand_hits.append((_KIND_RANK[kind], dkind,
                                          r, field))
                        # Every matched token is recorded for the
                        # collision count, even a weaker sibling in
                        # the same passage; hits are emitted only
                        # for the passage's strongest kind.
                        matched.setdefault(r, dkind)
            if not cand_hits:
                continue
            best_rank = min(c[0] for c in cand_hits)
            seen_r = set()
            for rank, kind, r, field in cand_hits:
                if rank != best_rank or r in seen_r:
                    continue
                seen_r.add(r)
                trunc = sorted({t for t in _record_tokens(d["text"])
                                if ELLIPSIS in t
                                and _id_match(q, t, path_ok)})
                centre = d["nb"].find(r) if field == "text" else -1
                if centre == -1:
                    centre = 0
                tok_hits.append({"q": q, "reason": spec["reason"],
                                 "channel": channel,
                                 "record": r, "kind": kind,
                                 "_rank": rank,
                                 "field": field, "shelf": d["shelf"],
                                 "source": d["source"],
                                 "date": d["date"],
                                 "quote": window(d["text"], centre),
                                 "trunc": trunc,
                                 "_kd": _date_key(d["date"]
                                                  or "0000-00-00")})
        tok_hits.sort(key=lambda h: (h["_rank"],
                                     CLASS_RANK[h["shelf"]],
                                     -h["_kd"]))
        seen, uniq = set(), []
        for h in tok_hits:
            key = (h["source"], h["record"], h["kind"])
            if key in seen:
                continue
            seen.add(key)
            uniq.append(h)
        per_token[q] = {"matched_docs": len({h["source"]
                                             for h in tok_hits}),
                        "rows": len(tok_hits),
                        "channel": channel,
                        "matched_tokens": matched,
                        "collision": len(matched) > 1}
        hits.extend(uniq)
    if limit is not None:
        hits = hits[:limit]
    return hits, per_token


def search(docs, phrases, keywords, limit=None):
    """Search the whole index. Returns (hits, stats). A hit is a dict:
    tier (3 phrase / 2 all keywords / 1 partial), shelf, source, date,
    quoted passage. stats carries 'blockers': content words no shelf
    mentions at all (and no spelling variant of them either).
    Dec 19, 2026 efficiency pass: one scan computes keyword presence
    per passage (was: a docfreq scan per keyword plus a second scan),
    and quoted windows are cut only for hits that survive sorting and
    dedup up to `limit` (was: best_centre for every hit). Ranking,
    tiers, blockers and dedup are unchanged.
    Slice 1 (Dec 26, 2026): each hit also carries 'matched' —
    (keyword, record word, kind) per distinctive term present — and
    'missing'; stats gains per-keyword dispositions (document
    frequency, cap status, expansions tried and whether the stem
    form is what matched), dedup accounting, and nearest-term
    suggestions for blockers."""
    total_blocks = len(docs) or 1
    cand = list(keywords)
    for kw in keywords:
        if kw in VARIANTS and VARIANTS[kw] not in cand:
            cand.append(VARIANTS[kw])
    pats = {kw: kw_pattern(kw) for kw in cand}
    needles = {kw: _kw_needles(kw) for kw in cand}
    df = {kw: 0 for kw in cand}
    exact_docs = {kw: 0 for kw in cand}
    stem_docs = {kw: 0 for kw in cand}
    present_by_doc = []
    phrase_at = []
    for d in docs:
        nb = d["nb"]
        present = []
        for kw in cand:
            if any(n in nb for n in needles[kw]) and pats[kw].search(nb):
                present.append(kw); df[kw] += 1
                word = pats[kw].search(nb).group(0)
                if _word_kind(kw, word) == "exact":
                    exact_docs[kw] += 1
                else:
                    stem_docs[kw] += 1
        present_by_doc.append(present)
        idx = -1
        for ph in phrases:
            idx = nb.find(ph)
            if idx != -1:
                break
        phrase_at.append(idx)
    resolved, blockers = [], []
    resolved_from = {}
    for kw in keywords:
        if df[kw]:
            resolved.append(kw); resolved_from[kw] = kw
        elif kw in VARIANTS and df[VARIANTS[kw]]:
            resolved.append(VARIANTS[kw]); resolved_from[VARIANTS[kw]] = kw
        else:
            blockers.append(kw)
    over_cap = [kw for kw in resolved if df[kw] > 0.4 * total_blocks]
    distinctive = [kw for kw in resolved if kw not in over_cap]
    cap_fallback = False
    if not distinctive and resolved:
        distinctive = list(resolved)
        over_cap = []
        cap_fallback = True
    dset = set(distinctive)
    partial_need = max(2, math.ceil(0.6 * len(distinctive))) if distinctive else 0
    raw = []
    for i, d in enumerate(docs):
        tier, centre = 0, None
        if phrase_at[i] != -1:
            tier, centre = 3, phrase_at[i]
        present = [kw for kw in present_by_doc[i] if kw in dset]
        if tier == 0 and distinctive:
            if len(present) == len(distinctive):
                tier = 2
            elif len(present) >= partial_need:
                tier = 1
        if tier:
            raw.append((tier, d, centre, present, i))
    raw.sort(key=lambda r: (-r[0], CLASS_RANK[r[1]["shelf"]],
                            -_date_key(r[1]["date"] or "0000-00-00")))
    seen, out = set(), []
    dedup_removed, examined = 0, 0
    for tier, d, centre, present, i in raw:
        if limit is not None and len(out) >= limit:
            break
        examined += 1
        if centre is None:
            centre = best_centre(d["nb"], {kw: pats[kw] for kw in present})
        quote = window(d["text"], centre)
        key = quote[:120]
        if key in seen:
            dedup_removed += 1
            continue
        seen.add(key)
        matched, missing = [], []
        for kw in distinctive:
            if kw in present:
                word = pats[kw].search(d["nb"]).group(0)
                matched.append((kw, word, _word_kind(kw, word)))
            else:
                missing.append(kw)
        out.append({"tier": tier, "shelf": d["shelf"],
                    "source": d["source"], "date": d["date"],
                    "quote": quote, "matched": matched,
                    "missing": missing,
                    "_sortdate": d["date"] or "0000-00-00"})
    kw_info = {}
    for kw in keywords:
        form = next((r for r in resolved if resolved_from[r] == kw),
                    None)
        if form is None:
            kw_info[kw] = {"status": "blocker", "form": kw, "df": 0,
                           "stem": _stem(kw), "exact_docs": 0,
                           "stem_docs": 0}
        else:
            kw_info[kw] = {
                "status": "over-cap" if form in over_cap else
                          "distinctive",
                "form": form, "df": df[form], "stem": _stem(form),
                "exact_docs": exact_docs[form],
                "stem_docs": stem_docs[form]}
    nearest = {b: _nearest_terms(docs, b) for b in blockers}
    return out, {"blocks": total_blocks, "distinctive": distinctive,
                 "blockers": blockers, "raw_total": len(raw),
                 "dedup_removed": dedup_removed, "examined": examined,
                 "kw_info": kw_info, "cap_fallback": cap_fallback,
                 "nearest": nearest,
                 "any_tier3": any(r[0] == 3 for r in raw)}


def _date_key(d):
    try:
        return datetime.date.fromisoformat(d).toordinal()
    except (ValueError, TypeError):
        return 0


# --------------------------------------------------------------------------

TIER_NAMES = {3: "exact phrase", 2: "all keywords", 1: "partial"}


def _collision_text(q, st):
    """Collision wording (fix round 1, Vesper's settlement): the
    receipt must say which of the two true cases holds — a unique
    exact hit whose prefix ALSO matches other identifiers, or no
    exact hit at all. 'No hit is the unique thing' may print only
    in the second case; beside a unique exact hit it is false."""
    matched = st["matched_tokens"]
    noun = "dates" if st.get("channel") == "date" else "identifiers"
    exact = q in matched and (st.get("channel") == "date"
                              or matched[q] == "id-exact")
    if exact:
        others = [(r, k) for r, k in matched.items() if r != q]
        toks = ", ".join(f'"{r}" ({k})' for r, k in others)
        return (f"; COLLISION — exact hit is unique: \"{q}\" matched "
                f"exactly; prefix also matches {len(others)} other "
                f"distinct {noun}: {toks}")
    toks = ", ".join(f'"{r}" ({k})' for r, k in matched.items())
    return (f"; COLLISION — {len(matched)} distinct {noun} matched: "
            f"{toks}; no exact hit — no hit is the unique thing")


def print_receipt(phrases, keywords, id_tokens, dispositions, stats,
                  id_stats, kw_returned, id_returned, limit,
                  index_total, date_returned=0, trunc_returned=0):
    """P3 receipts (DeepLibrary DESIGN A3, built Dec 26, 2026 at
    Patrick's word): every answer carries its instrument label —
    the query words as parsed, the index's build date and size,
    how many passages matched vs how many are shown, the order
    they are shown in, and whether the list was truncated.
    Slice 1 (Dec 26, 2026): every parsed token gets a disposition
    (silence about a token is the failure); identifier tokens are
    parsed and counted separately from keywords, in their own
    channel; over-cap words are named with their document
    frequency; expansions tried are declared per keyword."""
    print("Receipt:")
    ph = ", ".join(f'"{p}"' for p in phrases) or "none"
    kw = ", ".join(f'"{k}"' for k in keywords) or "none"
    print(f"  query — phrases: {ph}; keywords: {kw}")
    if id_tokens:
        ids = ", ".join(f'"{s["token"]}" ({s["reason"]})'
                        for s in id_tokens if s["reason"] != "date")
        if ids:
            print(f"  query — identifiers: {ids}")
        dates = ", ".join(f'"{s["token"]}" ({s["reason"]})'
                          for s in id_tokens if s["reason"] == "date")
        if dates:
            print(f"  query — dates: {dates}")
    print("  tokens — every token's disposition:")
    kw_info = stats.get("kw_info", {})
    total = stats["blocks"] or 1
    for tok, disp in dispositions:
        extra = ""
        if disp == "keyword" and tok in kw_info:
            info = kw_info[tok]
            pct = round(100 * info["df"] / total)
            if info["status"] == "blocker":
                extra = " — blocker: no shelf mentions it"
                near = stats.get("nearest", {}).get(tok)
                if near:
                    extra += ("; nearest terms in the index: "
                              + ", ".join(f'"{n}"' for n in near))
            elif info["status"] == "over-cap":
                extra = (f" — dropped by the distinctiveness cap "
                         f"(in {info['df']} of {total} passages, "
                         f"{pct}%, over the 40% cap)")
            else:
                extra = (f" — distinctive (in {info['df']} of "
                         f"{total} passages, {pct}%)")
                if info["form"] != tok:
                    extra += (f"; matched via spelling variant "
                              f'"{info["form"]}"')
            extra += (f"; expansions tried: stem \"{info['stem']}\""
                      f" (stem form matched in {info['stem_docs']} "
                      f"passages, exact form in {info['exact_docs']})")
        elif disp.startswith(("identifier channel", "date channel")) \
                and tok in id_stats:
            st = id_stats[tok]
            kinds = ", ".join(f"{k} ×{sum(1 for v in st['matched_tokens'].values() if v == k)}"
                              for k in ("id-exact", "id-ellipsis",
                                        "id-prefix", "id-substring",
                                        "date-field", "date-text")
                              if k in st["matched_tokens"].values())
            extra = (f" — {st['matched_docs']} passages matched"
                     + (f" (distinct record tokens: {kinds})"
                        if kinds else ""))
            if st["collision"]:
                extra += _collision_text(tok, st)
        print(f"    \"{tok}\" — {disp}{extra}")
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        print(f"  index — built {manifest.get('built_at', '?')}, "
              f"{manifest.get('total_passages', '?')} passages in all; "
              f"{stats['blocks']} passages searched")
    except Exception:
        print(f"  index — manifest unreadable; {index_total} passages "
              f"loaded, {stats['blocks']} searched")
    if id_tokens:
        id_matched = sum(st["rows"] for st in id_stats.values()
                         if st.get("channel") != "date")
        if any(s["reason"] != "date" for s in id_tokens):
            line = (f"  hits [identifier] — {id_matched} matched; "
                    f"{id_returned} returned")
            if id_returned < id_matched:
                line += (f" — truncated (dedup and --max {limit} "
                         "applied); raise --max for the rest")
            print(line)
        date_matched = sum(st["rows"] for st in id_stats.values()
                           if st.get("channel") == "date")
        if any(s["reason"] == "date" for s in id_tokens):
            line = (f"  hits [date] — {date_matched} matched; "
                    f"{date_returned} returned")
            if date_returned < date_matched:
                line += (f" — truncated (dedup and --max {limit} "
                         "applied); raise --max for the rest")
            print(line)
    raw = stats.get("raw_total", kw_returned)
    line = (f"  hits [keywords] — {raw} matched before dedup/limit; "
            f"{stats.get('dedup_removed', 0)} duplicates removed "
            f"while collecting; {kw_returned} returned")
    unexamined = raw - stats.get("examined", raw)
    if kw_returned < raw - stats.get("dedup_removed", 0) \
            or unexamined > 0:
        line += (f" — truncated (--max {limit} applied"
                 + (f"; {unexamined} matches not examined" if unexamined
                    else "")
                 + "); raise --max or narrow the query for the rest")
    print(line)
    # Fix round 1 (Glimmer's settlement): the truncated-identifier
    # flag must travel in the Receipt block itself, counted among
    # the hits actually returned — a grading packet or trimmed
    # output carrying the receipt alone still carries the flag.
    # The line prints even at 0: omitting it would be silence
    # about a token class.
    print(f"  identifiers — {trunc_returned} truncated in source "
          "among returned")
    if stats.get("cap_fallback"):
        print("  note — every resolved keyword was over the "
              "distinctiveness cap; all were used anyway (the cap "
              "fallback), so no term was dropped by it this time")
    if stats["blockers"]:
        words = ", ".join(f'"{w}"' for w in stats["blockers"])
        print(f"  blockers — no shelf mentions: {words}")
    print("  order — [identifier] hits first (id-exact > id-ellipsis "
          "> id-prefix > id-substring), then [date] hits "
          "(date-field > date-text), then keyword tiers (exact "
          "phrase > all keywords > partial), then shelf rank, then "
          "newest date first; the channels' counts are never "
          "blended")


def load_index():
    docs = []
    per_class = {c: 0 for c in CLASS_ORDER}
    with INDEX_PATH.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            docs.append({"text": r["text"], "nb": r.get("nb") or norm(r["text"]),
                         "source": r["source"], "date": r["date"],
                         "shelf": r["shelf"],
                         "speaker": r.get("speaker")})
            per_class[r["shelf"]] = per_class.get(r["shelf"], 0) + 1
    return docs, per_class


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The Librarian v2 — find a passage across the "
                    "house's shelves.")
    ap.add_argument("question", nargs="?")
    ap.add_argument("--build", action="store_true",
                    help="walk the shelves and rebuild the index")
    ap.add_argument("--max", type=int, default=MAX_DEFAULT,
                    help="maximum passages to return (default 5)")
    ap.add_argument("--speaker", choices=["you", "keeper"], default=None,
                    help="restrict conversation-shelf passages to one "
                         "side: 'you' = Patrick's messages (the \"You:\" "
                         "prefix), 'keeper' = the keeper's (\"Muse "
                         "AI:\"); other shelves are searched as usual")
    ap.add_argument("--shelf", choices=CLASS_ORDER, action="append",
                    default=None, metavar="SHELF",
                    help="search only this shelf (repeatable): "
                         + ", ".join(CLASS_ORDER)
                         + "; the settled ranking is unchanged "
                         "within the shelves searched")
    args = ap.parse_args(argv)

    if args.build:
        return build()
    if not args.question:
        ap.print_usage(sys.stderr)
        print("error: give a question, or --build", file=sys.stderr)
        return 2
    if not INDEX_PATH.exists():
        print(f"error: no index yet — run: python3 {Path(__file__).name} "
              "--build", file=sys.stderr)
        return 2

    phrases, keywords, id_tokens, dispositions = \
        parse_question(args.question)
    docs, per_class = load_index()
    index_total = len(docs)

    # Speaker tagging is judged on the UNFILTERED index
    # (Grok audit fix, Dec 31, 2026): the shelf filter below
    # can legitimately empty the conversation shelf, and
    # asking the filtered set whether tagging exists made
    # every shelf-filtered --speaker search exit 2 with a
    # false "predates speaker tagging" error.
    conversation_present = any(d["shelf"] == "conversation"
                               for d in docs)
    conversation_tagged = any(d["speaker"] for d in docs
                              if d["shelf"] == "conversation")

    # Shelf filter (Dec 12, 2026): search only the named shelves.
    # This answers the burial the Forge spot-test measured — a
    # much-discussed claim's own entry (F-0003, rank 61 unfiltered)
    # is rank 1 in its class, and --shelf forge asks that class
    # directly. The settled ranking is not bent; the searched set
    # is narrowed, and the output says so.
    shelf_note = None
    if args.shelf:
        wanted = [c for c in CLASS_ORDER if c in set(args.shelf)]
        docs = [d for d in docs if d["shelf"] in wanted]
        per_class = {c: 0 for c in CLASS_ORDER}
        for d in docs:
            per_class[d["shelf"]] = per_class.get(d["shelf"], 0) + 1
        shelf_note = ("Shelf filter: searching only "
                      + ", ".join(wanted) + ".")

    # Speaker filter (Dec 12, 2026): within the conversation shelf,
    # keep only the asked side's passages. The speaker was tagged at
    # build time from each message's "You:" / "Muse AI:" prefix.
    # Other shelves carry no speaker and are searched as usual. The
    # Searched block below then reports the filtered counts — what
    # was actually searched.
    speaker_note = None
    if args.speaker:
        if conversation_present and not conversation_tagged:
            print("error: this index predates speaker tagging — run: "
                  f"python3 {Path(__file__).name} --build",
                  file=sys.stderr)
            return 2
        docs = [d for d in docs if d["shelf"] != "conversation"
                or d["speaker"] == args.speaker]
        per_class = {c: 0 for c in CLASS_ORDER}
        for d in docs:
            per_class[d["shelf"]] = per_class.get(d["shelf"], 0) + 1
        who = ('Patrick ("You:")' if args.speaker == "you"
               else 'the keeper ("Muse AI:")')
        speaker_note = ("Speaker filter: conversation passages by "
                        f"{who} only.")

    hits, stats = search(docs, phrases, keywords, limit=args.max)
    # Blocker rule: if no shelf mentions a content word in the question
    # (nor any spelling variant of it), no keyword passage can answer —
    # only an exact-phrase hit still stands. The rule binds the keyword
    # channel only; identifier hits are a different kind of evidence
    # and stand on their own.
    if stats["blockers"] and not stats.get("any_tier3"):
        hits = []
    hits = hits[: args.max]
    id_hits, id_stats = search_identifiers(docs, id_tokens,
                                           limit=args.max)
    # Identifier-tier hits print before date-tier hits (stable:
    # within a channel the search order stands).
    id_hits.sort(key=lambda h: 0 if h["channel"] == "identifier"
                 else 1)
    id_returned = sum(1 for h in id_hits
                      if h["channel"] == "identifier")
    date_returned = sum(1 for h in id_hits if h["channel"] == "date")
    # Returned hits whose passage writes the identifier in an
    # abbreviated/ellipsis form — the same condition that prints
    # the per-hit "truncated in source" line (Glimmer's settlement:
    # the count travels in the receipt).
    trunc_returned = sum(1 for h in id_hits if h["trunc"])

    if hits or id_hits:
        print(f"Q: {args.question}\n")
        if shelf_note:
            print(shelf_note + "\n")
        if speaker_note:
            print(speaker_note + "\n")
        for i, h in enumerate(id_hits, 1):
            when = f" — {h['date']}" if h["date"] else ""
            print(f"{i}. [{h['channel']}] {h['shelf']} "
                  f"{h['source']}{when}")
            print(f"   matched: {h['q']} → {h['record']} "
                  f"({h['kind']}, {h['field']})")
            for t in h["trunc"]:
                print(f"   truncated in source: the passage writes "
                      f"this identifier as \"{t}\" — the full form "
                      f"is not in this passage; chase the original: "
                      f"{h['source']}")
            print(f"   {h['quote']}\n")
        for i, h in enumerate(hits, 1):
            when = f" — {h['date']}" if h["date"] else ""
            print(f"{i}. [{TIER_NAMES[h['tier']]}] {h['shelf']} "
                  f"{h['source']}{when}")
            print(f"   {h['quote']}")
            if h["matched"]:
                parts = ", ".join(
                    f"{kw} ({kind}, \"{word}\")"
                    for kw, word, kind in h["matched"])
                line = f"   matched terms: {parts}"
                if h["missing"]:
                    line += ("; missing: "
                             + ", ".join(h["missing"]))
                print(line)
            print()
        print("Searched:")
        for c in CLASS_ORDER:
            print(f"  - {c}: {per_class.get(c, 0)} passages")
        print(f"  ({stats['blocks']} passages in all)")
        print_receipt(phrases, keywords, id_tokens, dispositions,
                      stats, id_stats, len(hits), id_returned,
                      args.max, index_total,
                      date_returned=date_returned,
                      trunc_returned=trunc_returned)
        return 0

    print("not found")
    if shelf_note:
        print(shelf_note)
    if speaker_note:
        print(speaker_note)
    if stats["blockers"]:
        words = ", ".join(f'"{w}"' for w in stats["blockers"])
        print(f"No shelf mentions: {words}.")
    print("Searched:")
    for c in CLASS_ORDER:
        print(f"  - {c}: {per_class.get(c, 0)} passages")
    print(f"  ({stats['blocks']} passages in all)")
    print_receipt(phrases, keywords, id_tokens, dispositions,
                  stats, id_stats, len(hits), id_returned,
                  args.max, index_total,
                  date_returned=date_returned,
                  trunc_returned=trunc_returned)
    print('Per the Dec 7, 2026 settlement: a "not found" routes to '
          "Patrick — ask him.")
    return 3


if __name__ == "__main__":
    sys.exit(main())
