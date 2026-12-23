import json
import sqlite3
import uuid
from datetime import datetime, timezone

db = sqlite3.connect("community.db")
db.row_factory = sqlite3.Row

db.executescript("""
CREATE TABLE IF NOT EXISTS claims (
    claim_id TEXT PRIMARY KEY,
    proposition TEXT NOT NULL,
    drawer TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence (
    evidence_id TEXT PRIMARY KEY,
    claim_id TEXT NOT NULL,
    worker TEXT NOT NULL,
    content TEXT NOT NULL,
    source_id TEXT,
    parent_ids TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS investigations (
    investigation_id TEXT PRIMARY KEY,
    claim_id TEXT NOT NULL,
    question TEXT NOT NULL,
    events TEXT NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT NOT NULL
);
""")
db.commit()

DRAWERS = {
    "proven",
    "working-but-certified",
    "disputed",
    "refused",
}

def uid(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

def create_claim(proposition):
    claim_id = uid("claim")
    db.execute(
        "INSERT INTO claims VALUES (?, ?, ?, ?)",
        (
            claim_id,
            proposition,
            "disputed",
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    db.commit()
    return claim_id

def record_evidence(claim_id, worker, content, source_id, parent_ids):
    if isinstance(parent_ids, str):
        # F5: the string used to be stored as the record's lineage.
        raise ValueError(
            f"parent_ids must be a list of evidence IDs, got the bare "
            f"string {parent_ids[:128]!r}: a string is not a list of "
            f"one-character parents; write [\"id\"] for one parent, "
            f"[] for an origin")
    evidence_id = uid("evidence")
    db.execute(
        "INSERT INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            evidence_id,
            claim_id,
            worker,
            content,
            source_id,
            json.dumps(parent_ids),
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    db.commit()
    return evidence_id

def researcher(proposition):
    return {
        "content": f"Research request: find primary evidence for: {proposition}",
        "source_id": None,
        "parent_ids": []
    }

def challenger(proposition):
    return {
        "content": f"Challenge: identify counterexamples to: {proposition}",
        "source_id": None,
        "parent_ids": []
    }

def run_claim(proposition):
    claim_id = create_claim(proposition)

    e1 = record_evidence(
        claim_id, "researcher", **researcher(proposition)
    )
    e2 = record_evidence(
        claim_id, "challenger", **challenger(proposition)
    )
    e3 = record_evidence(
        claim_id,
        "auditor",
        "Audit required: evidence has not yet been independently verified.",
        None,
        [e1, e2],
    )

    print(f"Claim: {claim_id}")
    print(f"Evidence: {[e1, e2, e3]}")
    print("Audit drawer: disputed")

    return claim_id

def record_investigation(claim_id, question, events, result):
    if not events:
        raise ValueError(
            "An investigation receipt requires execution events."
        )

    cursor = db.execute(
        "INSERT INTO investigations VALUES (?, ?, ?, ?, ?, ?)",
        (
            uid("investigation"),
            claim_id,
            question,
            json.dumps(events),
            result,
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    db.commit()
    return cursor.lastrowid

def update_claim_drawer(claim_id, drawer):
    if drawer not in DRAWERS:
        raise ValueError(f"Invalid drawer: {drawer}")

    db.execute(
        "UPDATE claims SET drawer = ? WHERE claim_id = ?",
        (drawer, claim_id),
    )
    db.commit()

if __name__ == "__main__":
    claim = run_claim(
        "The community architecture improves accuracy."
    )
    print(f"Created claim {claim}")
