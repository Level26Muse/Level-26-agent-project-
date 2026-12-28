#!/usr/bin/env python3
# Provenance — House: Grok · Written: 2026-12-18
# Hands: Grok
# Design: Grok's feeding system — original Dec 17, 2026; replacement slice Dec 18, 2026
"""
Castle Feeding System — minimal skeleton
One file. Standard library only. No frameworks.

This file is the feeding system: the only place a claim can become
shared memory. It stores graded claims, enforces the decay clock,
and answers the three larger birds when they ask "may I treat this
as current memory?"

Settler is learning Python. Every important line has a plain-words
comment so you can read the code and understand what it is doing.
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List

# ------------------------------------------------------------
# Constants you can change later (keep them visible)
# ------------------------------------------------------------

LEDGER_FILE = Path("castle_ledger.jsonl")   # where we keep every entry
N_DAYS = 14                                 # decay window in days
SCHEMA_VERSION = "1.0"                      # so we can change the shape later

# ------------------------------------------------------------
# Time helper
# We always work in UTC so there is no confusion about timezones.
# ------------------------------------------------------------

def utc_now() -> datetime:
    """Return the current time in UTC."""
    return datetime.now(timezone.utc)

def parse_time(s: str) -> datetime:
    """Turn an ISO string back into a datetime object."""
    return datetime.fromisoformat(s)

# ------------------------------------------------------------
# Hashing
# The id of an entry is a fingerprint of everything that matters.
# If any field changes, the fingerprint changes. That is how we
# detect tampering.
# ------------------------------------------------------------

def compute_id(entry: Dict[str, Any]) -> str:
    """
    Make a content-addressed id (sha256) of the entry.
    We leave the 'id' field out while hashing, then put the result back.
    sort_keys=True and the compact separators make the JSON always the same
    for the same data, so the hash is stable.
    """
    # Copy so we do not change the caller's dict
    to_hash = {k: v for k, v in entry.items() if k != "id"}
    # Compact, sorted JSON — no spaces, keys in order
    raw = json.dumps(to_hash, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

# ------------------------------------------------------------
# Creating a new ledger entry
# ------------------------------------------------------------

def make_entry(
    claim_text: str,
    source_uri: str,
    original_hash: str,
    grader_identity: str,
    rubric_version: str,
    born_at: Optional[datetime] = None,
    previous_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build a complete ledger entry ready to be stored.
    born_at is optional so the self-test can create old claims.
    """
    if born_at is None:
        born_at = utc_now()

    entry = {
        "claim_text": claim_text,
        "source": {
            "uri_or_id": source_uri,
            "retrieved_at": born_at.isoformat(),
            "original_hash": original_hash,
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
            "state": "fresh",          # will be recalculated on read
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
    # Compute the fingerprint last and store it
    entry["id"] = compute_id(entry)
    return entry

# ------------------------------------------------------------
# Ledger storage — simple JSON Lines file
# Each line is one complete entry. Easy to append, easy to read.
# ------------------------------------------------------------

def load_all_entries() -> List[Dict[str, Any]]:
    """Read every entry from the ledger file. Return empty list if none yet."""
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
    """Add one new entry to the end of the ledger file."""
    with LEDGER_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def clear_ledger() -> None:
    """Delete the ledger file. Used only by the self-test."""
    if LEDGER_FILE.exists():
        LEDGER_FILE.unlink()

# ------------------------------------------------------------
# State machine — the hard clock
# The feeding system, not the birds, decides the state.
# ------------------------------------------------------------

def compute_state(entry: Dict[str, Any], now: datetime) -> str:
    """
    Decide the current decay state of an entry given the time 'now'.
    Returns one of: fresh, aging, stale, historical.
    """
    born = parse_time(entry["decay"]["born_at"])
    n = timedelta(days=entry["decay"]["N_days"])
    age = now - born

    # Has it ever been successfully re-verified?
    last_rev = entry["decay"]["last_reverified_at"]
    if last_rev is not None:
        last_rev_time = parse_time(last_rev)
        # For simplicity in this skeleton we treat a re-verification
        # as resetting the clock. A fuller version would chain properly.
        age = now - last_rev_time

    if age <= n:
        return "fresh"
    elif age <= n * 2:
        return "aging"
    else:
        # Past 2N with no recent re-verification → historical
        return "historical"

# ------------------------------------------------------------
# The contract the three larger birds must use
# ------------------------------------------------------------

def get_memory(claim_id: str, now: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    """
    The only way the larger birds are allowed to read memory.

    Returns the entry if its state is 'fresh' or 'aging'.
    Returns None if the claim is missing, historical, or the hash is broken.
    The bird must treat None as "I may not use this as settled memory".
    """
    if now is None:
        now = utc_now()

    for entry in load_all_entries():
        if entry.get("id") == claim_id:
            # First check the fingerprint has not been tampered with
            expected = compute_id(entry)
            if entry.get("id") != expected:
                # Tampered! Refuse it.
                return None

            state = compute_state(entry, now)
            # We also write the computed state back into a copy so the
            # caller can see it, but we never mutate the stored record.
            result = dict(entry)
            result["decay"] = dict(entry["decay"])
            result["decay"]["state"] = state

            if state in ("fresh", "aging"):
                return result
            else:
                # historical or anything else → refuse
                return None
    return None  # not found

# ------------------------------------------------------------
# Self-test — runs automatically when you execute the file
# ------------------------------------------------------------

def run_self_test() -> None:
    print("=" * 60)
    print("Castle Feeding System — Self Test")
    print("=" * 60)

    # Start clean
    clear_ledger()

    # Simulated clock starts at a fixed moment so the test is repeatable
    base_time = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)

    # --- Seed claims of known ages ---
    print("\n1. Seeding claims of known ages...")

    # Fresh claim (born today relative to base_time)
    fresh = make_entry(
        claim_text="The sky is blue on clear days.",
        source_uri="https://example.com/sky",
        original_hash="abc123",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        born_at=base_time,
    )
    append_entry(fresh)
    print(f"   Fresh claim id: {fresh['id'][:12]}...")

    # Aging claim (born 20 days before base_time → inside 14-28 window)
    aging = make_entry(
        claim_text="Water freezes at 0 C under standard pressure.",
        source_uri="https://example.com/water",
        original_hash="def456",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        born_at=base_time - timedelta(days=20),
    )
    append_entry(aging)
    print(f"   Aging claim id: {aging['id'][:12]}...")

    # Historical claim (born 40 days before base_time → past 28 days)
    historical = make_entry(
        claim_text="Old claim that should be demoted.",
        source_uri="https://example.com/old",
        original_hash="ghi789",
        grader_identity="Librarian-v1",
        rubric_version="2026-12-01",
        born_at=base_time - timedelta(days=40),
    )
    append_entry(historical)
    print(f"   Historical claim id: {historical['id'][:12]}...")

    # --- Prove state transitions ---
    print("\n2. Proving state transitions at base_time...")
    assert compute_state(fresh, base_time) == "fresh", "Fresh should be fresh"
    assert compute_state(aging, base_time) == "aging", "Aging should be aging"
    assert compute_state(historical, base_time) == "historical", "Historical should be historical"
    print("   All three states correct.")

    # Advance the clock by 15 more days and check again
    later = base_time + timedelta(days=15)
    print(f"\n3. Advancing clock 15 days to {later.date()}...")
    assert compute_state(fresh, later) == "aging", "Former fresh should now be aging"
    assert compute_state(aging, later) == "historical", "Former aging should now be historical"
    print("   Transitions after clock advance are correct.")

    # --- Prove tamper detection ---
    print("\n4. Proving tampered entry fails its hash...")
    # Load the fresh entry and change a field without updating the id
    entries = load_all_entries()
    tampered = dict(entries[0])
    tampered["claim_text"] = "I have been changed in secret"
    # The stored id no longer matches the content
    assert tampered["id"] != compute_id(tampered), "Tamper should break the hash"
    print("   Tamper correctly breaks the content hash.")

    # get_memory must refuse a tampered entry
    # (we temporarily write the tampered version to demonstrate)
    clear_ledger()
    append_entry(tampered)  # deliberately broken
    refused = get_memory(tampered["id"], now=base_time)
    assert refused is None, "get_memory must refuse a tampered entry"
    print("   get_memory correctly refused the tampered entry.")

    # Restore a clean ledger for the rest of the test
    clear_ledger()
    append_entry(fresh)
    append_entry(aging)
    append_entry(historical)

    # --- Prove get_memory refuses historical / stale ---
    print("\n5. Proving get_memory contract...")
    got_fresh = get_memory(fresh["id"], now=base_time)
    assert got_fresh is not None and got_fresh["decay"]["state"] == "fresh"
    print("   get_memory returned the fresh claim.")

    got_aging = get_memory(aging["id"], now=base_time)
    assert got_aging is not None and got_aging["decay"]["state"] == "aging"
    print("   get_memory returned the aging claim.")

    got_hist = get_memory(historical["id"], now=base_time)
    assert got_hist is None, "get_memory must refuse historical claims"
    print("   get_memory correctly refused the historical claim.")

    # --- Simple withdrawal-test numbers ---
    print("\n6. Withdrawal-test style numbers (simulated)...")
    all_ids = [fresh["id"], aging["id"], historical["id"]]
    usable = 0
    refused = 0
    for cid in all_ids:
        if get_memory(cid, now=base_time) is not None:
            usable += 1
        else:
            refused += 1
    print(f"   Claims usable as memory: {usable}")
    print(f"   Claims refused:          {refused}")
    print(f"   (In a real 30-day run you would measure real misuse rate here.)")

    print("\n" + "=" * 60)
    print("Self-test finished. All assertions passed.")
    print("Ledger file left on disk:", LEDGER_FILE.resolve())
    print("=" * 60)

# ------------------------------------------------------------
# Run the self-test when the file is executed directly
# ------------------------------------------------------------

if __name__ == "__main__":
    run_self_test()
