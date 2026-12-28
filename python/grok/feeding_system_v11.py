#!/usr/bin/env python3
# Provenance — House: Grok · Written: 2026-12-18
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
"""
Castle Feeding System — skeleton + pin-before-admit + claim-bound promotion
One file. Standard library only. No frameworks.

Settler is learning Python. Comments are written in plain words.
"""

import hashlib
import json
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List, Callable, Tuple

# ------------------------------------------------------------
# Constants
# ------------------------------------------------------------

LEDGER_FILE = Path("castle_ledger.jsonl")
PIN_STORE   = Path("castle_pins")          # content-addressed originals live here
N_DAYS      = 14
SCHEMA_VERSION = "1.1"                     # bumped because we added pin + promotion fields

# ------------------------------------------------------------
# Time helpers
# ------------------------------------------------------------

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

def parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s)

# ------------------------------------------------------------
# Hashing (unchanged spirit)
# ------------------------------------------------------------

def compute_id(entry: Dict[str, Any]) -> str:
    to_hash = {k: v for k, v in entry.items() if k != "id"}
    raw = json.dumps(to_hash, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

# ------------------------------------------------------------
# Pin store — durable copies of originals
# Filename = content hash. That way the same original is stored once.
# ------------------------------------------------------------

def ensure_pin_store() -> None:
    PIN_STORE.mkdir(exist_ok=True)

def pin_path(content_hash: str) -> Path:
    return PIN_STORE / content_hash

def store_pin(content: str) -> str:
    """Write the content under its own hash. Return the hash."""
    ensure_pin_store()
    h = sha256_text(content)
    path = pin_path(h)
    if not path.exists():
        path.write_text(content, encoding="utf-8")
    return h

def load_pin(content_hash: str) -> Optional[str]:
    path = pin_path(content_hash)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None

# ------------------------------------------------------------
# pin_original — the new admission gate
# Tries to fetch (or use a test double), stores a durable pin,
# returns (text, hash, pinned_at) or None on any failure.
# ------------------------------------------------------------

def pin_original(
    uri: str,
    fetch_func: Optional[Callable[[str], str]] = None,
) -> Optional[Tuple[str, str, datetime]]:
    """
    Fetch the original, pin it, return (text, content_hash, pinned_at).
    If anything goes wrong (network, empty, exception), return None.
    fetch_func is only for the self-test so we can plant data without
    touching the real network.
    """
    try:
        if fetch_func is not None:
            text = fetch_func(uri)
        else:
            # Real fetch using only the standard library
            with urllib.request.urlopen(uri, timeout=15) as resp:
                raw = resp.read()
                # Try utf-8, fall back to latin-1 so we do not crash on odd pages
                try:
                    text = raw.decode("utf-8")
                except UnicodeDecodeError:
                    text = raw.decode("latin-1")

        if not text or not text.strip():
            return None

        content_hash = store_pin(text)
        return text, content_hash, utc_now()

    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, Exception):
        # Any failure → no pin → no admission
        return None

# ------------------------------------------------------------
# Ledger helpers (same spirit as before)
# ------------------------------------------------------------

def load_all_entries() -> List[Dict[str, Any]]:
    if not LEDGER_FILE.exists():
        return []
    entries = []
    with LEDGER_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries

def append_entry(entry: Dict[str, Any]) -> None:
    with LEDGER_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def clear_ledger_and_pins() -> None:
    if LEDGER_FILE.exists():
        LEDGER_FILE.unlink()
    if PIN_STORE.exists():
        for p in PIN_STORE.iterdir():
            p.unlink()
        PIN_STORE.rmdir()

def find_entry(claim_id: str) -> Optional[Dict[str, Any]]:
    for e in load_all_entries():
        if e.get("id") == claim_id:
            return e
    return None

# ------------------------------------------------------------
# make_entry — now requires a successful pin
# ------------------------------------------------------------

def make_entry(
    claim_text: str,
    source_uri: str,
    pinned_hash: str,
    grader_identity: str,
    rubric_version: str,
    born_at: Optional[datetime] = None,
    previous_id: Optional[str] = None,
) -> Dict[str, Any]:
    if born_at is None:
        born_at = utc_now()

    entry = {
        "claim_text": claim_text,
        "source": {
            "uri_or_id": source_uri,
            "retrieved_at": born_at.isoformat(),
            "original_hash": pinned_hash,      # now always from a real pin
        },
        "grader": {
            "identity": grader_identity,
            "rubric_version": rubric_version,
            "graded_at": born_at.isoformat(),
            "verdict": "certified",
        },
        "decay": {
            "born_at": born_at.isoformat(),
            "N_days": N_DAYS,
            "state": "fresh",
            "last_reverified_at": None,
            "reverification_count": 0,
        },
        "links": {
            "previous_id": previous_id,
            "supersedes": None,
        },
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "created_by": "feeding-system",
        },
    }
    entry["id"] = compute_id(entry)
    return entry

# ------------------------------------------------------------
# Admission helper that enforces pin-before-admit
# ------------------------------------------------------------

def admit_claim(
    claim_text: str,
    source_uri: str,
    grader_identity: str,
    rubric_version: str,
    fetch_func: Optional[Callable[[str], str]] = None,
    born_at: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    """
    The only public way to bring a new claim into the ledger.
    1. Pin the original.
    2. If pin fails → refuse.
    3. Otherwise create and append the entry.
    """
    pin_result = pin_original(source_uri, fetch_func=fetch_func)
    if pin_result is None:
        return None

    _text, pinned_hash, _pinned_at = pin_result
    entry = make_entry(
        claim_text=claim_text,
        source_uri=source_uri,
        pinned_hash=pinned_hash,
        grader_identity=grader_identity,
        rubric_version=rubric_version,
        born_at=born_at,
    )
    append_entry(entry)
    return entry

# ------------------------------------------------------------
# Claim-bound promotion / corroboration guard
# ------------------------------------------------------------

def promote_or_corroborate(
    previous_id: str,
    new_claim_text: str,
    source_uri: str,
    grader_identity: str,
    rubric_version: str,
    fetch_func: Optional[Callable[[str], str]] = None,
    max_edit_distance_ratio: float = 0.15,
) -> Optional[Dict[str, Any]]:
    """
    Create a new entry that is explicitly bound to a prior claim.
    - The prior claim must exist.
    - The new text must be close enough to the prior claim_text
      (simple character-level ratio; good enough for the skeleton).
    - The new original must still be pinned successfully.
    If any check fails, return None and write nothing.
    """
    prior = find_entry(previous_id)
    if prior is None:
        return None

    # Very small, dependency-free similarity check
    old = prior["claim_text"]
    if not _texts_are_bound(old, new_claim_text, max_edit_distance_ratio):
        return None

    pin_result = pin_original(source_uri, fetch_func=fetch_func)
    if pin_result is None:
        return None

    _text, pinned_hash, _pinned_at = pin_result
    entry = make_entry(
        claim_text=new_claim_text,
        source_uri=source_uri,
        pinned_hash=pinned_hash,
        grader_identity=grader_identity,
        rubric_version=rubric_version,
        previous_id=previous_id,
    )
    append_entry(entry)
    return entry

def _texts_are_bound(a: str, b: str, max_ratio: float) -> bool:
    """
    Return True if the two strings are similar enough to be
    considered the same claim. Pure Python, no libraries.
    """
    if a == b:
        return True
    # Normalise whitespace for a slightly kinder comparison
    a_norm = " ".join(a.split())
    b_norm = " ".join(b.split())
    if a_norm == b_norm:
        return True

    # Simple Levenshtein-style ratio (enough for the skeleton)
    longer = max(len(a_norm), len(b_norm))
    if longer == 0:
        return True
    distance = _levenshtein(a_norm, b_norm)
    return (distance / longer) <= max_ratio

def _levenshtein(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

# ------------------------------------------------------------
# State machine + get_memory (unchanged contract)
# ------------------------------------------------------------

def compute_state(entry: Dict[str, Any], now: datetime) -> str:
    born = parse_time(entry["decay"]["born_at"])
    n = timedelta(days=entry["decay"]["N_days"])
    age = now - born
    last_rev = entry["decay"]["last_reverified_at"]
    if last_rev is not None:
        age = now - parse_time(last_rev)
    if age <= n:
        return "fresh"
    elif age <= n * 2:
        return "aging"
    else:
        return "historical"

def get_memory(claim_id: str, now: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    if now is None:
        now = utc_now()
    for entry in load_all_entries():
        if entry.get("id") == claim_id:
            if entry.get("id") != compute_id(entry):
                return None  # tampered
            state = compute_state(entry, now)
            result = dict(entry)
            result["decay"] = dict(entry["decay"])
            result["decay"]["state"] = state
            if state in ("fresh", "aging"):
                return result
            return None
    return None

# ------------------------------------------------------------
# Self-test — exercises the probes the house named
# ------------------------------------------------------------

def run_self_test() -> None:
    print("=" * 60)
    print("Castle Feeding System — pin + promotion self-test")
    print("=" * 60)

    clear_ledger_and_pins()

    # ----- Probe 1: planted original must pin and admit -----
    print("\n1. Planted original...")
    planted_text = "The sky is blue on clear days."
    def plant_fetch(uri: str) -> str:
        if uri == "plant://sky":
            return planted_text
        raise ValueError("unknown test uri")

    entry = admit_claim(
        claim_text=planted_text,
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=plant_fetch,
    )
    assert entry is not None, "planted original should admit"
    assert load_pin(entry["source"]["original_hash"]) == planted_text
    print("   PASS — planted original pinned and admitted")
    good_id = entry["id"]

    # ----- Probe 2: self-consistent fabrication must die at pin -----
    print("\n2. Self-consistent fabrication...")
    def fab_fetch(uri: str) -> str:
        # Pretend the network has nothing, or return empty
        raise urllib.error.URLError("simulated missing source")

    fab = admit_claim(
        claim_text="I am a perfect self-consistent lie.",
        source_uri="https://nowhere.example/fake",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=fab_fetch,
    )
    assert fab is None, "fabrication must be refused at pin"
    print("   PASS — fabrication refused (no pin)")

    # ----- Probe 3: near-mirror paraphrase without binding must be refused -----
    print("\n3. Near-mirror paraphrase (unbound)...")
    # First show that an unbound admit of a paraphrase is possible only if pinned,
    # but the promotion path is the one that enforces binding.
    paraphrase = "On clear days the sky appears blue."
    # Try to promote it bound to the good claim — should succeed if close enough
    bound = promote_or_corroborate(
        previous_id=good_id,
        new_claim_text=paraphrase,
        source_uri="plant://sky2",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=lambda u: planted_text,   # same original content
    )
    assert bound is not None, "close paraphrase bound to prior should be accepted"
    print("   PASS — bound close paraphrase accepted")

    # Now a drift that is too far
    drifted = "Bananas are a good source of potassium and the sky is sometimes green."
    unbound = promote_or_corroborate(
        previous_id=good_id,
        new_claim_text=drifted,
        source_uri="plant://sky3",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=lambda u: planted_text,
    )
    assert unbound is None, "drifted text must be refused by binding check"
    print("   PASS — drifted text refused by claim-bound guard")

    # ----- Probe 4: pin failure on a live-style source -----
    print("\n4. Simulated live pin failure...")
    def fail_fetch(uri: str) -> str:
        raise TimeoutError("simulated network timeout")

    failed = admit_claim(
        claim_text="This should never enter.",
        source_uri="https://example.com/timeout",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=fail_fetch,
    )
    assert failed is None, "pin failure must block admission"
    print("   PASS — pin failure blocked admission")

    # ----- Quick sanity on get_memory still works -----
    print("\n5. get_memory still respects the contract...")
    got = get_memory(good_id)
    assert got is not None and got["decay"]["state"] == "fresh"
    print("   PASS — get_memory returns the good claim")

    print("\n" + "=" * 60)
    print("All probes passed.")
    print("Ledger:", LEDGER_FILE.resolve())
    print("Pins:  ", PIN_STORE.resolve())
    print("=" * 60)

if __name__ == "__main__":
    run_self_test()
