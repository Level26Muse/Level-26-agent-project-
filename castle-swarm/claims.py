#!/usr/bin/env python3
"""Claim sink for Castle Swarm v0.

The seam to the Nursery: swarm output lands as CANDIDATE claims, never
straight to standing. The standing Nursery (~/workspace/castle-nursery-v7/)
earns standing by its own rules; v0 does not import it (620 KB, sealed
standing copy) and instead defines this thin interface:

    sink.file_candidate(claim: dict) -> dict   (the stored record)

A future adapter can implement the same interface against the real
Nursery without bees or birds changing. FileClaimSink is the v0
implementation: append-only JSONL, one record per line, on local disk.

The sink enforces the one rule that matters here: any record filed
through it is status "candidate". A caller asking for any other status
is refused, loudly.

v1 fix pass (2026-12-31, Grok break-check — see RESULT-V2.md, Break 11):
- sink_seq is derived from the file itself, under an exclusive flock,
  at write time: two sink instances on one file can no longer hand
  out the same sequence number.
- The record is serialised before anything is written, and the write
  is flushed and fsync'd: a claim that fails to serialise consumes no
  sequence number and leaves no gap.
- The returned record is parsed back from the exact line written, so
  what the caller holds is what is on disk.
- read_all() refuses a record whose status is not "candidate": a
  line appended by another hand (e.g. a forged "standing") is tamper
  evidence, reported loudly, never quietly returned.
"""
from __future__ import annotations

import fcntl
import json
import os
import time


class FileClaimSink:
    """Append-only file-backed claim sink. Candidate claims only."""

    def __init__(self, path):
        self.path = os.fspath(path)

    def file_candidate(self, claim):
        if not isinstance(claim, dict):
            raise ValueError("claim must be a dict")
        if claim.get("status", "candidate") != "candidate":
            raise ValueError(
                "swarm sink files candidate claims only; standing is "
                "the Nursery's to earn, never the swarm's to declare")
        record = dict(claim)
        record["status"] = "candidate"
        record["filed_at"] = time.time()
        with open(self.path, "a+", encoding="utf-8") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.seek(0)
            seq = sum(1 for line in fh if line.strip())
            record["sink_seq"] = seq + 1
            # Serialise before writing: a claim that cannot be
            # serialised raises here, having consumed no seq and
            # written nothing.
            line = json.dumps(record, sort_keys=True)
            fh.seek(0, os.SEEK_END)
            fh.write(line + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return json.loads(line)

    def read_all(self):
        if not os.path.exists(self.path):
            return []
        records = []
        with open(self.path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                record = json.loads(line)
                if not isinstance(record, dict) \
                        or record.get("status") != "candidate":
                    raise ValueError(
                        f"sink line {lineno} is not a candidate claim "
                        f"filed through this sink (status "
                        f"{record.get('status')!r}): refusing to read "
                        f"a tampered record back")
                records.append(record)
        return records
