#!/usr/bin/env python3
# Provenance — House: Grok · Written: 2026-12-24
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
"""Castle Nursery (Memory Quarantine) — minimal skeleton
Experience → local association → quarantine → promotion only after survival,
corroboration, and no contradiction.
Stored as JSONL. Standard library only.
"""

import hashlib
import json
import math
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_STORE = Path("data/nursery.jsonl")
TTL_HOURS = 24 * 7
DECAY_HALF_LIFE_HOURS = 12.0

def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _norm(text: str) -> str:
    return " ".join(text.lower().split())

def nursery_id(claim: str, context: str, source: str, created_at: str) -> str:
    material = "\n".join([_norm(claim), _norm(context), _norm(source), created_at])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]

@dataclass
class NurseryItem:
    nursery_id: str
    claim: str
    claim_norm: str
    context: str
    source_hint: str
    created_at: str
    last_touched: str
    touch_count: int = 0
    strength: float = 1.0
    status: str = "nursery"  # nursery | promoted | withdrawn

    def current_strength(self, now: float | None = None) -> float:
        now = now if now is not None else time.time()
        age_h = (now - time.mktime(time.strptime(self.last_touched, "%Y-%m-%dT%H:%M:%SZ"))) / 3600.0
        return self.strength * math.pow(0.5, max(age_h, 0.0) / DECAY_HALF_LIFE_HOURS)

    def to_json(self) -> str:
        return json.dumps(self.__dict__, sort_keys=True)

    @staticmethod
    def from_json(line: str) -> "NurseryItem":
        obj = json.loads(line)
        return NurseryItem(**obj)

def load_nursery(store: Path = DEFAULT_STORE) -> list[NurseryItem]:
    if not store.exists():
        return []
    items = []
    with store.open() as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(NurseryItem.from_json(line))
    return items

def save_nursery(items: list[NurseryItem], store: Path = DEFAULT_STORE) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    tmp = store.with_suffix(".tmp")
    with tmp.open("w") as f:
        for item in items:
            f.write(item.to_json() + "\n")
    os.replace(tmp, store)

def admit_candidate(
    claim: str,
    context: str = "",
    source_hint: str = "",
    *,
    ttl_hours: float = TTL_HOURS,
    initial_strength: float = 1.0,
    store: Path = DEFAULT_STORE,
) -> NurseryItem:
    now = _now_iso()
    item = NurseryItem(
        nursery_id=nursery_id(claim, context, source_hint, now),
        claim=claim,
        claim_norm=_norm(claim),
        context=context,
        source_hint=source_hint,
        created_at=now,
        last_touched=now,
        strength=initial_strength,
    )
    items = load_nursery(store)
    items.append(item)
    save_nursery(items, store)
    return item

def touch(nursery_id_value: str, delta: float = 0.1, store: Path = DEFAULT_STORE) -> NurseryItem | None:
    items = load_nursery(store)
    for item in items:
        if item.nursery_id == nursery_id_value:
            item.touch_count += 1
            item.last_touched = _now_iso()
            item.strength = min(1.0, item.strength + delta)
            save_nursery(items, store)
            return item
    return None

def list_alive(store: Path = DEFAULT_STORE, now: float | None = None) -> list[NurseryItem]:
    now = now if now is not None else time.time()
    items = load_nursery(store)
    alive = []
    seen: set[str] = set()
    for item in items:
        if item.nursery_id in seen:
            continue
        seen.add(item.nursery_id)
        created = time.mktime(time.strptime(item.created_at, "%Y-%m-%dT%H:%M:%SZ"))
        if item.status != "nursery":
            continue
        if (now - created) / 3600.0 > TTL_HOURS:
            continue
        if item.current_strength(now) <= 0.01:
            continue
        alive.append(item)
    return alive

def promote_candidate(nursery_id_value: str, store: Path = DEFAULT_STORE) -> dict:
    items = load_nursery(store)
    for item in items:
        if item.nursery_id == nursery_id_value and item.status == "nursery":
            promoted = {
                "nursery_id": nursery_id(claim=item.claim, context=item.context, source=item.source_hint, created_at=item.created_at),
                "claim": item.claim,
                "context": item.context,
                "source_hint": item.source_hint,
                "strength": item.strength,
                "touch_count": item.touch_count,
                "status": "promoted",
            }
            items.append(NurseryItem(**{**item.__dict__, **promoted}))
            save_nursery(items, store)
            return promoted
    return {"status": "not_found"}

def self_test() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / "nursery.jsonl"
        a = admit_candidate("The river is wide.", "saw it at dawn", "field-note", store=store)
        assert a.status == "nursery"
        b = touch(a.nursery_id, store=store)
        assert b is not None and b.touch_count == 1
        alive = list_alive(store)
        assert len(alive) == 1 and alive[0].nursery_id == a.nursery_id
        promoted = promote_candidate(a.nursery_id, store=store)
        assert promoted["status"] == "promoted"

    print("nursery self-test ok")

if __name__ == "__main__":
    self_test()
