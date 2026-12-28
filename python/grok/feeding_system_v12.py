#!/usr/bin/env python3
# Provenance — House: Grok · Written: 2026-12-18
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
"""
Castle Feeding System — skeleton + pin-before-admit + quote-in-pin
                                 + empty refusal + duplicate guard
                                 + claim-bound promotion (revised)

One file. Standard library only.
Comments in plain words for Settler.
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
PIN_STORE   = Path("castle_pins")
N_DAYS      = 14
SCHEMA_VERSION = "1.2"

# ------------------------------------------------------------
# Time and hashing
# ------------------------------------------------------------

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

def parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s)

def compute_id(entry: Dict[str, Any]) -> str:
    to_hash = {k: v for k, v in entry.items() if k != "id"}
    raw = json.dumps(to_hash, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def normalise(text: str) -> str:
    """Collapse whitespace so simple containment checks are less brittle."""
    return " ".join(text.split()).strip()

# ------------------------------------------------------------
# Pin store
# ------------------------------------------------------------

def ensure_pin_store() -> None:
    PIN_STORE.mkdir(exist_ok=True)

def pin_path(content_hash: str) -> Path:
    return PIN_STORE / content_hash

def store_pin(content: str) -> str:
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
# pin_original
# ------------------------------------------------------------

def pin_original(
    uri: str,
    fetch_func: Optional[Callable[[str], str]] = None,
) -> Optional[Tuple[str, str, datetime]]:
    try:
        if fetch_func is not None:
            text = fetch_func(uri)
        else:
            with urllib.request.urlopen(uri, timeout=15) as resp:
                raw = resp.read()
                try:
                    text = raw.decode("utf-8")
                except UnicodeDecodeError:
                    text = raw.decode("latin-1")

        if not text or not text.strip():
            return None

        content_hash = store_pin(text)
        return text, content_hash, utc_now()

    except Exception:
        return None

# ------------------------------------------------------------
# Ledger helpers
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
        try:
            PIN_STORE.rmdir()
        except OSError:
            pass

def find_entry(claim_id: str) -> Optional[Dict[str, Any]]:
    for e in load_all_entries():
        if e.get("id") == claim_id:
            return e
    return None

def already_exists(claim_text: str, original_hash: str) -> bool:
    """Simple duplicate guard: same text + same pinned original."""
    norm = normalise(claim_text)
    for e in load_all_entries():
        if normalise(e.get("claim_text", "")) == norm and e.get("source", {}).get("original_hash") == original_hash:
            return True
    return False

# ------------------------------------------------------------
# Quote-in-pin check — the key new lock
# ------------------------------------------------------------

def claim_supported_by_pin(claim_text: str, pinned_text: str) -> bool:
    """
    Return True only if the claim (normalised) appears inside the pinned original.
    This is the check that kills 'unrelated claim + real pin'.
    """
    if not claim_text or not claim_text.strip():
        return False
    return normalise(claim_text) in normalise(pinned_text)

# ------------------------------------------------------------
# make_entry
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
            "original_hash": pinned_hash,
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
# Admission — now with empty check, pin, quote-in-pin, dedup
# ------------------------------------------------------------

def admit_claim(
    claim_text: str,
    source_uri: str,
    grader_identity: str,
    rubric_version: str,
    fetch_func: Optional[Callable[[str], str]] = None,
    born_at: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    # 1. Empty claim refusal
    if not claim_text or not claim_text.strip():
        return None

    # 2. Pin the original
    pin_result = pin_original(source_uri, fetch_func=fetch_func)
    if pin_result is None:
        return None
    pinned_text, pinned_hash, _ = pin_result

    # 3. Quote-in-pin: the claim must actually appear in the original
    if not claim_supported_by_pin(claim_text, pinned_text):
        return None

    # 4. Duplicate guard
    if already_exists(claim_text, pinned_hash):
        return None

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
# Promotion — bound by previous_id + its own pin + quote-in-pin
# ------------------------------------------------------------

def promote_or_corroborate(
    previous_id: str,
    new_claim_text: str,
    source_uri: str,
    grader_identity: str,
    rubric_version: str,
    fetch_func: Optional[Callable[[str], str]] = None,
) -> Optional[Dict[str, Any]]:
    if not new_claim_text or not new_claim_text.strip():
        return None

    prior = find_entry(previous_id)
    if prior is None:
        return None

    pin_result = pin_original(source_uri, fetch_func=fetch_func)
    if pin_result is None:
        return None
    pinned_text, pinned_hash, _ = pin_result

    # New material must itself be supported by the newly pinned text
    if not claim_supported_by_pin(new_claim_text, pinned_text):
        return None

    # Optional: prevent exact duplicate promotions
    if already_exists(new_claim_text, pinned_hash):
        return None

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

# ------------------------------------------------------------
# State machine + get_memory (contract unchanged)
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
    return "historical"

def get_memory(claim_id: str, now: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    if now is None:
        now = utc_now()
    for entry in load_all_entries():
        if entry.get("id") == claim_id:
            if entry.get("id") != compute_id(entry):
                return None
            state = compute_state(entry, now)
            result = dict(entry)
            result["decay"] = dict(entry["decay"])
            result["decay"]["state"] = state
            if state in ("fresh", "aging"):
                return result
            return None
    return None

# ------------------------------------------------------------
# Self-test — includes the probes that previously failed
# ------------------------------------------------------------

def run_self_test() -> None:
    print("=" * 60)
    print("Castle Feeding System — tightened locks self-test")
    print("=" * 60)

    clear_ledger_and_pins()

    sky_text = (
        "Weather report: The sky is blue on clear days. "
        "Visibility is excellent when humidity is low."
    )

    def sky_fetch(uri: str) -> str:
        if "sky" in uri:
            return sky_text
        raise urllib.error.URLError("not found")

    # 1. Planted original that actually contains the claim
    print("\n1. Supported claim (quote-in-pin)...")
    entry = admit_claim(
        claim_text="The sky is blue on clear days.",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert entry is not None, "supported claim must admit"
    good_id = entry["id"]
    print("   PASS")

    # 2. Unrelated claim against a real pin must die
    print("\n2. Unrelated claim + real pin...")
    bad = admit_claim(
        claim_text="The moon is made of cheese and taxes are abolished.",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert bad is None, "unrelated claim must be refused by quote-in-pin"
    print("   PASS")

    # 3. Empty claim refusal
    print("\n3. Empty claim...")
    empty = admit_claim(
        claim_text="   ",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert empty is None, "empty claim must be refused"
    print("   PASS")

    # 4. Duplicate guard
    print("\n4. Duplicate claim...")
    dup = admit_claim(
        claim_text="The sky is blue on clear days.",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert dup is None, "exact duplicate must be refused"
    print("   PASS")

    # 5. Self-consistent fabrication (no pin) still dies
    print("\n5. Fabrication (pin failure)...")
    def fail_fetch(uri: str) -> str:
        raise TimeoutError("simulated failure")
    fab = admit_claim(
        claim_text="I am a perfect self-consistent lie.",
        source_uri="https://nowhere.example/fake",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=fail_fetch,
    )
    assert fab is None
    print("   PASS")

    # 6. Bound promotion with its own supporting pin
    print("\n6. Bound promotion with supporting pin...")
    # New text that does appear in the same original
    promo = promote_or_corroborate(
        previous_id=good_id,
        new_claim_text="Visibility is excellent when humidity is low.",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert promo is not None, "supported bound promotion must succeed"
    assert promo["links"]["previous_id"] == good_id
    print("   PASS")

    # 7. Promotion of unsupported text (even with previous_id) dies
    print("\n7. Bound promotion of unsupported text...")
    bad_promo = promote_or_corroborate(
        previous_id=good_id,
        new_claim_text="Bananas cure all known diseases.",
        source_uri="plant://sky",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        fetch_func=sky_fetch,
    )
    assert bad_promo is None, "unsupported promotion must die"
    print("   PASS")

    # 8. get_memory still works
    print("\n8. get_memory contract...")
    got = get_memory(good_id)
    assert got is not None and got["decay"]["state"] == "fresh"
    print("   PASS")

    print("\n" + "=" * 60)
    print("All probes passed.")
    print("Ledger:", LEDGER_FILE.resolve())
    print("Pins:  ", PIN_STORE.resolve())
    print("=" * 60)

if __name__ == "__main__":
    run_self_test()
