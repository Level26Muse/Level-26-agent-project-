"""Open-record gatherer for the Castle's main street — archive.org door.

Ferry discipline, API vehicle: whole originals, verbatim, with provenance
and a receipt (source URL, identifier, fetch time, sha256). Nothing is
summarised here; gathering is carrying, not reading.

Usage:
    python3 gather_archive.py "search terms" [--rows 5] [--custody DIR]
    python3 gather_archive.py --fetch <identifier> [--custody DIR]
"""

import argparse
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

UA = {"User-Agent": "Level26-Castle-MainStreet/1.0 (house gatherer)"}
API = "https://archive.org"


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def search(query, rows=5, mediatype="texts"):
    """Return a list of {identifier, title, creator, date} dicts.

    The street gathers texts, so the search is fenced to texts: an
    unfenced search for a famous title surfaces audio chapters, TV
    captures, and fresh uploads ahead of the books (measured Dec 31,
    2026, on "frankenstein"). Fielded queries (title:(...)) pass
    through untouched.
    """
    fenced = f"({query}) AND mediatype:{mediatype}" if mediatype else query
    q = urllib.parse.urlencode({
        "q": fenced,
        "fl[]": ["identifier", "title", "creator", "date"],
        "rows": rows,
        "output": "json",
    }, doseq=True)
    data = json.loads(_get(f"{API}/advancedsearch.php?{q}"))
    out = []
    for doc in data["response"]["docs"]:
        creator = doc.get("creator", "")
        if isinstance(creator, list):  # the archive lists multi-creator
            creator = ", ".join(str(c) for c in creator)
        out.append({
            "identifier": doc.get("identifier", ""),
            "title": doc.get("title", ""),
            "creator": creator,
            "date": doc.get("date", ""),
        })
    return out


def _pick_text_file(files):
    """Prefer the full-text file an open item carries, in Ferry order."""
    names = [f["name"] for f in files]
    for suffix in ("_djvu.txt", ".txt", "_text.txt"):
        for n in names:
            if n.endswith(suffix) and not n.endswith("_meta.txt"):
                return n
    return None


def fetch(identifier, custody):
    """Fetch one item's metadata and (if openly carried) its full text.

    Files the original plus a receipt.json beside it. Returns the receipt.
    """
    meta = json.loads(_get(f"{API}/metadata/{identifier}"))
    title = (meta.get("metadata") or {}).get("title", "")
    dest = Path(custody) / identifier
    dest.mkdir(parents=True, exist_ok=True)
    receipt = {
        "identifier": identifier,
        "title": title,
        "source": f"{API}/details/{identifier}",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "files": [],
    }
    text_name = _pick_text_file(meta.get("files") or [])
    if text_name:
        url = f"{API}/download/{identifier}/{urllib.parse.quote(text_name)}"
        blob = _get(url, timeout=120)
        (dest / "full_text.txt").write_bytes(blob)
        receipt["files"].append({
            "name": text_name,
            "saved_as": "full_text.txt",
            "url": url,
            "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
        })
    (dest / "receipt.json").write_text(json.dumps(receipt, indent=2))
    return receipt


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--rows", type=int, default=5)
    ap.add_argument("--fetch", metavar="IDENTIFIER")
    ap.add_argument("--custody", default=str(Path(__file__).parent / "custody"))
    a = ap.parse_args(argv)
    if a.fetch:
        print(json.dumps(fetch(a.fetch, a.custody), indent=2))
        return 0
    if not a.query:
        ap.error("give search terms or --fetch")
    for hit in search(a.query, a.rows):
        print(f"{hit['identifier']}\t{hit['title']}\t{hit['creator']}\t{hit['date']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
