#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""
Bench judge — the semantic second stage behind the anchor.

Provenance: house work, built Dec 24, 2026 for the anchor-bench
gate (branch house/anchor-bench-gate, at the Settler's word). The
reference implementation below invokes the house loop-bench tools
(~/workspace/models/loop-bench/tools/{nli,hhem_score}.py; DeBERTa-
v3-large NLI + HHEM-2.1-Open) whose Dec 24, 2026 demo on the first
real packet pair is filed at
~/workspace/first-real-packet-2026-12-24/LOCAL-BENCH-DEMO.md:
genuine entailment 0.9985 / forged contradiction 0.9995; HHEM
0.9748 vs 0.0175; stripped-context premise -> neutral (abstain).

The interface is the contract; the loop-bench is one staffing of
it. A bench judge is a callable:

    judge(premise: str, hypothesis: str) -> {
        "nli": {"entailment": float, "neutral": float,
                "contradiction": float} | None,
        "hhem": float | None,
    }

It returns RAW SCORES ONLY. It never issues a verdict: the gate
applies its own deterministic thresholds to the scores, so a
model's say-so is a gate input, never the decision (the proposal's
stage-4 limit, stated in docs/grok-4-stage-gate-proposal-2026-12-24.md).

Absence is a first-class outcome. If the models or tools are not
on this machine, loop_bench_available() says so and LoopBenchJudge
raises BenchUnavailable; the gate records the bench stage as
"absent" in its receipt rather than failing silently or pretending
a score exists. Nothing in this module downloads anything.
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_LOOP_BENCH_DIR = Path(
    os.environ.get("CASTLE_LOOP_BENCH_DIR",
                   Path.home() / "workspace" / "models" / "loop-bench")
)


class BenchUnavailable(RuntimeError):
    """The bench cannot run here. The gate records this as absent."""


def loop_bench_available(loop_bench_dir: Optional[Path] = None) -> (bool, str):
    """Can the reference bench run on this machine? (bool, reason)."""
    base = Path(loop_bench_dir) if loop_bench_dir else DEFAULT_LOOP_BENCH_DIR
    python = base / "venv" / "bin" / "python"
    if not python.exists():
        return False, f"loop-bench venv python not found at {python}"
    for tool in ("tools/nli.py", "tools/hhem_score.py"):
        if not (base / tool).exists():
            return False, f"loop-bench tool missing: {base / tool}"
    for model in ("models/deberta-v3-large-nli", "models/hhem-2.1-open"):
        if not (base / model).is_dir():
            return False, f"loop-bench model missing: {base / model}"
    return True, f"loop-bench present at {base}"


class LoopBenchJudge:
    """
    Reference bench judge: shells out to the loop-bench tools,
    one model load per call (that is the tools' own shape; a call
    takes tens of seconds on CPU). Offline: HF_HUB_OFFLINE=1 is
    passed to the tools so a missing model fails instead of
    downloading.
    """

    def __init__(self, loop_bench_dir: Optional[Path] = None,
                 timeout: int = 300) -> None:
        self.base = Path(loop_bench_dir) if loop_bench_dir else DEFAULT_LOOP_BENCH_DIR
        self.python = self.base / "venv" / "bin" / "python"
        self.timeout = timeout

    def _run_tool(self, tool: str, premise: str, hypothesis: str) -> str:
        env = dict(os.environ, HF_HUB_OFFLINE="1", HF_HUB_DISABLE_XET="1")
        try:
            proc = subprocess.run(
                [str(self.python), str(self.base / "tools" / tool),
                 premise, hypothesis],
                capture_output=True, text=True, timeout=self.timeout, env=env)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise BenchUnavailable(f"{tool} could not run: {exc}") from exc
        if proc.returncode != 0:
            tail = (proc.stderr or "").strip().splitlines()
            raise BenchUnavailable(
                f"{tool} exited {proc.returncode}: {tail[-1] if tail else ''}")
        return proc.stdout

    def __call__(self, premise: str, hypothesis: str) -> Dict[str, Any]:
        ok, reason = loop_bench_available(self.base)
        if not ok:
            raise BenchUnavailable(reason)
        nli: Optional[Dict[str, float]] = None
        out = self._run_tool("nli.py", premise, hypothesis)
        scores: Dict[str, float] = {}
        for line in out.splitlines():
            name, _, value = line.partition(":")
            name = name.strip().casefold()
            if name in ("entailment", "neutral", "contradiction"):
                try:
                    scores[name] = float(value.strip())
                except ValueError:
                    pass
        if len(scores) == 3:
            nli = scores
        hhem: Optional[float] = None
        try:
            out = self._run_tool("hhem_score.py", premise, hypothesis)
            for token in out.replace("=", " ").split():
                try:
                    hhem = float(token)
                except ValueError:
                    continue
        except BenchUnavailable:
            hhem = None  # NLI alone still speaks; HHEM is corroboration.
        if nli is None and hhem is None:
            raise BenchUnavailable("bench tools ran but produced no scores")
        return {"nli": nli, "hhem": hhem}


def make_loop_bench_judge(loop_bench_dir: Optional[Path] = None,
                          timeout: int = 300) -> Optional[LoopBenchJudge]:
    """
    Return a LoopBenchJudge if the bench is present on this
    machine, else None — the caller wires None as "no bench
    configured" or constructs the judge anyway and lets the gate
    record its absence per call. Never fakes a judge.
    """
    ok, _reason = loop_bench_available(loop_bench_dir)
    if not ok:
        return None
    return LoopBenchJudge(loop_bench_dir, timeout=timeout)


if __name__ == "__main__":
    ok, reason = loop_bench_available()
    print(f"loop-bench: {'available' if ok else 'ABSENT'} — {reason}")
    sys.exit(0 if ok else 1)
