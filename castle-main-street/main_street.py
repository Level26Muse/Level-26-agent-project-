"""The Castle's main street, v1 — one question, carried the whole way.

    question -> gather (Dot over the house record; the archive.org
    gatherer over the open record) -> packet -> Council debate ->
    answer -> run record filed.

The street reuses standing pieces and builds none of its own machinery:
Dot (~/workspace/librarian/librarian2.py), gather_archive.py beside this
file, and the Council (~/workspace/castle-council/). The minds debate
ONLY over the packet; the packet is the pavement.

v1 runs the Council on stub minds — plumbing proof, not a sitting. The
real sitting waits on the box (Claude's sequencing). Nursery filing of
the run is slice 2; v1 files the run record in runs/ and says so.

v2, first change (after Claude's grade of the Dec 31 frozen test): the
bar at the packet door — an item the Determine Bird scored zero never
enters the packet. See build_packet(). Nothing else changed.

Usage:
    python3 main_street.py "your question" [--no-archive] [--no-dot]
"""

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path.home() / "workspace" / "castle-council"))

import gather_archive  # noqa: E402
from stub_minds import stub_council  # noqa: E402

sys.path.insert(0, str(Path.home() / "workspace" / "castle-birds"))
from sort_bird import sort_question  # noqa: E402
from determine_bird import rank_hits  # noqa: E402
from reply_bird import compose as compose_reply  # noqa: E402

DOT = Path.home() / "workspace" / "librarian" / "librarian2.py"
PACKET_TEXT_CAP = 6000  # chars of gathered full text carried in the packet

def gather_dot(dot_terms):
    """Dot over the house record; her output is quoted, never rewritten."""
    out = subprocess.run(
        [sys.executable, str(DOT), dot_terms, "--max", "5"],
        capture_output=True, text=True, timeout=180,
    )
    return out.stdout.strip()


def gather_open(sorted_q, custody):
    """Search the open record; fetch the first hit's original whole.

    A ladder of queries, widest last resort: the archive's search reads
    metadata, not full text, so verb terms ("discover") starve it. Try
    the bird's full terms, then names/phrases + years, then the first
    name alone. Returns (hits, fetched, query_used).
    """
    ladder = [sorted_q["archive_terms"]]
    whole = sorted_q["phrases"] + sorted_q["names"] + sorted_q["years"]
    if whole:
        ladder.append(" ".join(whole))
    if sorted_q["names"]:
        ladder.append(sorted_q["names"][0])
    # Last rungs: taught phrases, then the strongest single term alone.
    # "Strongest" is the most distinctive term the sort carries — a
    # taught phrase ("mary shelley") or the longest content word
    # ("frankenstein"), never the question's first verb ("wrote" was
    # the first cut's pick, and it starved the search — recorded here).
    taught_phrases = [t for t in sorted_q["terms"] if " " in t]
    ladder.extend(taught_phrases)
    singles = [t for t in sorted_q["terms"] if " " not in t]
    if singles:
        ladder.append(f"title:({max(singles, key=len)})")

    hits, ranked, used = [], [], ""
    fetched, fetch_failures = None, []
    seen = set()
    for q in ladder:
        if not q or q in seen:
            continue
        seen.add(q)
        hits = gather_archive.search(q, rows=5)
        if not hits:
            continue
        used = q
        # The Determine Bird judges the catch; the street fetches down
        # her ranking. A failed fetch (a lending wall, a dead file) is
        # recorded and the street walks to the next hit.
        ranked = rank_hits(sorted_q, hits)
        for entry in ranked:
            hit = entry["hit"]
            try:
                receipt = gather_archive.fetch(hit["identifier"], custody)
            except Exception as e:  # noqa: BLE001 — recorded, walk on
                fetch_failures.append(
                    {"identifier": hit["identifier"],
                     "error": str(e)[:120]})
                continue
            if receipt["files"]:
                fetched = (hit, receipt)
                break
            fetch_failures.append(
                {"identifier": hit["identifier"],
                 "error": "no open text file"})
        if fetched:
            break
    return hits, ranked, fetched, used, fetch_failures


def build_packet(question, dot_text, hits, ranked, fetched, custody):
    """Assemble the packet — and hold the bar at its door.

    Street v2, first change (Claude's main-cause finding on the frozen
    test, Dec 31, 2026): an item the Determine Bird scored zero never
    enters the packet — it is not listed, and if it is the fetched
    item its text is not carried. The bar stands here, at packet
    assembly, so neither the Council nor the Reply Bird ever sees
    zero-scored material. (The bar is score <= 0: zero is the named
    case; a negative score, reachable only through a demotion lesson,
    carries even less standing.) Barred items are returned, not
    dropped silently — the run record names each one and its score;
    the packet itself never names them.

    Returns (packet, admitted_fetched, barred).
    """
    determinations = {e["hit"]["identifier"]: e for e in ranked}
    barred, admitted = [], []
    for h in hits:
        e = determinations.get(h["identifier"])
        score = e["score"] if e else 0
        if score <= 0:
            barred.append({"identifier": h["identifier"],
                           "score": score,
                           "reasons": e["reasons"] if e else
                           ["no determination recorded"]})
        else:
            admitted.append(h)
    admitted_fetched = fetched
    if fetched:
        e = determinations.get(fetched[0]["identifier"])
        if not e or e["score"] <= 0:
            admitted_fetched = None

    lines = [f"# Packet — {question}", ""]
    lines.append("## From the house record (Dot, originals only)")
    lines.append(dot_text if dot_text else "_(Dot returned nothing.)_")
    lines.append("")
    lines.append("## From the open record (archive.org, Ferry discipline)")
    if admitted:
        for h in admitted:
            lines.append(
                f"- {h['identifier']} — {h['title']} — {h['creator']} — {h['date']}")
    else:
        lines.append("_(No hits.)_")
    if admitted_fetched:
        hit, receipt = admitted_fetched
        text = (Path(custody) / hit["identifier"] / "full_text.txt").read_text(
            errors="replace")
        lines.append("")
        lines.append(f"### Full text carried: {hit['identifier']} "
                     f"(sha256 {receipt['files'][0]['sha256'][:12]}…, "
                     f"{receipt['files'][0]['bytes']} bytes filed whole in custody)")
        lines.append(text[:PACKET_TEXT_CAP])
        if len(text) > PACKET_TEXT_CAP:
            lines.append(f"…[packet carries the first {PACKET_TEXT_CAP} of "
                         f"{len(text)} chars; the whole original is in custody]")
    lines.append("")
    return "\n".join(lines), admitted_fetched, barred


def ask(question, use_dot=True, use_archive=True):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = HERE / "runs" / stamp
    run_dir.mkdir(parents=True, exist_ok=True)
    custody = HERE / "custody"

    sorted_q = sort_question(question)
    dot_text = gather_dot(sorted_q["dot_terms"]) if use_dot else ""
    hits, ranked, fetched, archive_query, fetch_failures = \
        ([], [], None, "", [])
    if use_archive:
        hits, ranked, fetched, archive_query, fetch_failures = \
            gather_open(sorted_q, custody)

    packet, admitted_fetched, barred = build_packet(
        question, dot_text, hits, ranked, fetched, custody)
    (run_dir / "packet.md").write_text(packet)

    brief = (
        "Answer the question below using ONLY the packet that follows it. "
        "Quote the packet where you rely on it. If the packet does not "
        "carry the answer, say so plainly.\n\n"
        f"QUESTION: {question}\n\nPACKET:\n{packet}"
    )
    result = stub_council().ask(brief)
    result.record.save_json(str(run_dir / "council_record.json"))

    # The Reply Bird composes what leaves the street: evidence quoted
    # from the packet, source named, the debate's draft checked against
    # the packet quote by quote.
    fetched_text, source_label = "", ""
    if admitted_fetched:
        hit, receipt = admitted_fetched
        fetched_text = (custody / hit["identifier"] / "full_text.txt").read_text(
            errors="replace")
        source_label = (f"archive.org — {hit['identifier']} — {hit['title']} "
                        f"(receipt sha256 {receipt['files'][0]['sha256'][:12]}…)")
    answer = compose_reply(question, sorted_q, packet,
                           fetched_text=fetched_text,
                           source_label=source_label,
                           council_reply=result.reply)
    (run_dir / "answer.md").write_text(answer)

    record = {
        "question": question,
        "run_dir": str(run_dir),
        "when": stamp,
        "minds": "stub (v1 plumbing proof — not a real sitting)",
        "sort": {k: sorted_q[k] for k in
                 ("kind", "years", "phrases", "names", "terms")},
        "dot_used": use_dot,
        "archive_query": archive_query,
        "archive_hits": [h["identifier"] for h in hits],
        "determination": [{"identifier": e["hit"]["identifier"],
                           "score": e["score"], "reasons": e["reasons"]}
                          for e in ranked],
        "barred": barred,
        "archive_fetched": fetched[1] if fetched else None,
        "fetch_failures": fetch_failures,
        "packet_sha256": hashlib.sha256(packet.encode()).hexdigest(),
        "nursery_filed": False,
        "nursery_note": "v1 files the run record only; Nursery observation is slice 2.",
    }
    (run_dir / "run.json").write_text(json.dumps(record, indent=2))
    return record, answer


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--no-archive", action="store_true")
    ap.add_argument("--no-dot", action="store_true")
    a = ap.parse_args(argv)
    record, reply = ask(a.question, use_dot=not a.no_dot,
                        use_archive=not a.no_archive)
    print(reply)
    print(f"\n[run filed: {record['run_dir']}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
