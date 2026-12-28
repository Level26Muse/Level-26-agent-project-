# Provenance — House: Claude · Written: 2026-12-18
# Hands: Claude
# Design: contributed in Claude's house; graded and merged by the keep
"""
feed.py - store / read / judge prototype.

Gatherers propose claims. Only judge() can certify one, and only if every
quote appears verbatim (whitespace-normalised) in a stored original that
has a source and a date.

NOT checked here: whether a quote supports its claim (entailment), or
whether the original itself is trustworthy. Both are known gaps.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


@dataclass
class Original:
    doc_id: str
    source: str   # URL or full citation
    date: str     # date the source states, ISO format
    text: str
    sha256: str = ""

    def __post_init__(self):
        self.sha256 = hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass
class Quote:
    doc_id: str
    text: str


@dataclass
class Claim:
    claim_id: str
    statement: str
    quotes: list[Quote]
    proposed_by: str


@dataclass
class Verdict:
    claim_id: str
    status: str                      # "certified" | "rejected"
    reasons: list[str] = field(default_factory=list)
    checked_at: str = ""


class Store:
    """Append-only JSONL files. Only certify() writes to the ledger."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.originals_path = self.root / "originals.jsonl"
        self.ledger_path = self.root / "ledger.jsonl"

    @staticmethod
    def _append(path: Path, obj: dict) -> None:
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    @staticmethod
    def _read(path: Path) -> list[dict]:
        if not path.exists():
            return []
        with path.open(encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def add_original(self, orig: Original) -> None:
        self._append(self.originals_path, asdict(orig))

    def originals(self) -> dict[str, Original]:
        return {r["doc_id"]: Original(**r) for r in self._read(self.originals_path)}

    def certified(self) -> list[dict]:
        return [r for r in self._read(self.ledger_path)
                if r["verdict"]["status"] == "certified"]

    def record(self, claim: Claim, verdict: Verdict) -> None:
        self._append(self.ledger_path,
                     {"claim": asdict(claim), "verdict": asdict(verdict)})


def judge(claim: Claim, originals: dict[str, Original]) -> Verdict:
    reasons = []
    if not claim.quotes:
        reasons.append("no quotes")
    for q in claim.quotes:
        orig = originals.get(q.doc_id)
        if orig is None:
            reasons.append(f"unknown doc {q.doc_id}")
        elif not orig.source or not orig.date:
            reasons.append(f"{q.doc_id}: missing source or date")
        elif norm(q.text) not in norm(orig.text):
            reasons.append(f"{q.doc_id}: quote not found verbatim")
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    status = "certified" if not reasons else "rejected"
    return Verdict(claim.claim_id, status, reasons, now)


def read(store: Store, keyword: str) -> list[dict]:
    """Return certified claims whose statement mentions the keyword.
    Reading is not judging: this only filters what judge() already passed."""
    k = keyword.lower()
    return [r for r in store.certified() if k in r["claim"]["statement"].lower()]


def process(store: Store, claim: Claim) -> Verdict:
    verdict = judge(claim, store.originals())
    store.record(claim, verdict)
    return verdict


# ---------------- tests ----------------
if __name__ == "__main__":
    import tempfile

    tmp = tempfile.mkdtemp()
    s = Store(tmp)
    s.add_original(Original(
        doc_id="maxwell-v2",
        source="Maxwell, Treatise on Electricity and Magnetism, Vol. 2",
        date="1873",
        text="The  velocity of light\nis found to be nearly equal to the ratio.",
    ))
    s.add_original(Original(
        doc_id="undated", source="some blog", date="", text="Lightning is fast."
    ))
    # Planted: an attacker publishes a real-looking original with the words they want.
    s.add_original(Original(
        doc_id="planted", source="https://example.invalid/fake-paper", date="2025-01-01",
        text="Studies confirm the moon is made of cheese.",
    ))

    # 1. real quote, whitespace differs: should certify
    v = process(s, Claim("c1", "Light speed matches an electromagnetic ratio.",
                         [Quote("maxwell-v2", "The velocity of light is found to be nearly equal")],
                         "gatherer-1"))
    assert v.status == "certified", v

    # 2. fabricated quote: should reject
    v = process(s, Claim("c2", "Light is slower than sound.",
                         [Quote("maxwell-v2", "light is slower than sound")], "gatherer-2"))
    assert v.status == "rejected" and "not found" in v.reasons[0], v

    # 3. undated source: should reject
    v = process(s, Claim("c3", "Lightning is fast.",
                         [Quote("undated", "Lightning is fast.")], "gatherer-3"))
    assert v.status == "rejected", v

    # 4. poisoned source: CERTIFIES. This is the known hole, kept on purpose.
    v = process(s, Claim("c4", "The moon is made of cheese.",
                         [Quote("planted", "the moon is made of cheese")], "gatherer-4"))
    assert v.status == "certified", v

    # 5. quote that is real but does not support the claim: CERTIFIES. Also a known hole.
    v = process(s, Claim("c5", "Maxwell proved light is a sound wave.",
                         [Quote("maxwell-v2", "velocity of light")], "gatherer-5"))
    assert v.status == "certified", v

    print("certified:", [r["claim"]["claim_id"] for r in s.certified()])
    print("read('light'):", [r["claim"]["claim_id"] for r in read(s, "light")])
    print("All tests ran. Cases 4 and 5 show what the gate does not catch.")
