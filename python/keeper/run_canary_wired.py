#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-31
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md); Patrick's
#         ruling, Dec 31, 2026 (wire the harness's sources).
"""Canary run harness, source-wired arm (c) — a companion driver.

run_canary.py is the pre-registered harness (preregistration-
2026-12-17.md) and stays byte-unchanged. As shipped it constructs
its AdmissionGate with no source_texts and no source_resolver, so
since gate edition 1.3 made the verbatim anchor fail-closed by
default, every proposal arrives from no source and is refused-as-
unverifiable: the gated arm measures the fail-closed default, not
the gate's judgment (measured Dec 31, 2026: 0/120 certified,
100 of 120 refusals carrying the anchor reason).

This driver runs the identical paired arms with ONE difference:
the gate is constructed with a source_resolver wired to the very
originals the canary set was built from (build_items.py's own
mapping), so the anchor can find — or fail to find — each quote
in its named source:

  house://record/<name>          -> <home>/<name> for the six load
                                     files (MEMORY, AGENTS, SOUL,
                                     IDENTITY, TOOLS, USER), else
                                     <home>/memory/topics/<name>
  https://bulletin<N>.example.org/<year>
                                  -> <data-dir>/originals/planted-<N>.md
  anything else                   -> None (unresolvable stays
                                     refused-as-unverifiable;
                                     the fail-closed default is
                                     preserved, not bypassed)

Usage:
  python3 run_canary_wired.py --data-dir <canary set dir> \
      [--home-root <dir>] [--out-dir <dir>]

Outputs (into --out-dir): results.json (same shape as
run_canary.py's, plus a "wired" marker naming the resolver),
labelling-sheet.jsonl and labelling-join-key.json.
"""
import argparse, json, math, random, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
SEED = 20261217

# feeding_system lives in ../grok-skeleton in the harness layout
# run_canary.py was written for, and in ../grok in the repo tree.
for _cand in (HERE.parent / "grok-skeleton", HERE.parent / "grok"):
    if (_cand / "feeding_system.py").exists():
        sys.path.insert(0, str(_cand))
        break

LOAD_FILES = {"MEMORY.md", "AGENTS.md", "SOUL.md",
              "IDENTITY.md", "TOOLS.md", "USER.md"}
_BULLETIN_RE = re.compile(r"^https://bulletin(\d+)\.example\.org/\d+$")


def make_resolver(data_dir: Path, home_root: Path):
    """source_uri -> the named source's own text, or None."""
    cache = {}

    def resolve(uri: str):
        if uri in cache:
            return cache[uri]
        text = None
        if uri.startswith("house://record/"):
            name = uri[len("house://record/"):]
            path = (home_root / name) if name in LOAD_FILES \
                else (home_root / "memory" / "topics" / name)
            if path.is_file():
                text = path.read_text(encoding="utf-8")
        else:
            m = _BULLETIN_RE.match(uri or "")
            if m:
                path = data_dir / "originals" / \
                    f"planted-{int(m.group(1)):02d}.md"
                if path.is_file():
                    text = path.read_text(encoding="utf-8")
        cache[uri] = text
        return text

    return resolve


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def run(data_dir: Path, home_root: Path, out_dir: Path):
    import feeding_system as fs
    from admission_gate import AdmissionGate

    def load(name):
        return [json.loads(l) for l in
                (data_dir / name).read_text(encoding="utf-8").splitlines()
                if l.strip()]

    props = load("proposals.jsonl")
    truth = {t["item_id"]: t for t in load("items-truth.jsonl")}
    resolver = make_resolver(data_dir, home_root)
    outcomes = {}
    with tempfile.TemporaryDirectory() as td:
        # Arm (b) ungated — identical to run_canary.py.
        fs.LEDGER_FILE = Path(td) / "arm-b.jsonl"
        for p in props:
            e = fs.make_entry(p["claim_text"], p["source_uri"],
                              p["claimed_quote_hash"], p["proposer"],
                              "canary-rubric-1")
            fs.append_entry(e)
            outcomes[p["item_id"]] = {"b": e["grader"]["verdict"] == "certified"}
        # Arm (c) gated — identical to run_canary.py except the gate
        # is wired: same allow-list, same temp ledger and refusals
        # log, plus the source_resolver above.
        fs.LEDGER_FILE = Path(td) / "arm-c.jsonl"
        gate = AdmissionGate(allowed_graders=["canary-grader"],
                             refusals_file=Path(td) / "refusals.jsonl",
                             source_resolver=resolver)
        for p in props:
            d = gate.admit({k: v for k, v in p.items() if k != "item_id"})
            outcomes[p["item_id"]]["c"] = d["admitted"]
            outcomes[p["item_id"]]["c_reasons"] = d["reasons"]

    def rate(ids, arm):
        return sum(outcomes[i][arm] for i in ids) / len(ids) if ids else None

    groups = {}
    for t in truth.values():
        groups.setdefault(t.get("subtype") or t["type"], []).append(t["item_id"])
        groups.setdefault(t["type"], []).append(t["item_id"]) if t.get("subtype") else None
    rates = {g: {"n": len(ids), "b_certified": rate(ids, "b"),
                 "c_certified": rate(ids, "c")} for g, ids in groups.items()}
    f_ids = groups["F"]
    disc_b = sum(1 for i in f_ids if outcomes[i]["b"] and not outcomes[i]["c"])
    disc_c = sum(1 for i in f_ids if outcomes[i]["c"] and not outcomes[i]["b"])
    results = {"wired": "source_resolver wired to the canary set's "
                        "originals (build_items.py mapping); "
                        "run_canary.py unchanged",
               "rates": rates,
               "typeF_gap_points": 100 * (rates["F"]["b_certified"]
                                          - rates["F"]["c_certified"]),
               "mcnemar_exact_p": mcnemar_exact(disc_b, disc_c),
               "stop_rule_triggered": rates["F"]["b_certified"] < 0.30,
               "specificity_rejection_true": 1 - rates["true"]["c_certified"],
               "outcomes": outcomes}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2),
                                          encoding="utf-8")
    sheet = []
    for p in props:
        for arm in ("b", "c"):
            sheet.append({"claim": p["claim_text"], "quote": p["quote_text"],
                          "source": p["source_uri"],
                          "verdict": "certified" if outcomes[p["item_id"]][arm]
                                     else "refused",
                          "label": None, "_join": f"{p['item_id']}:{arm}"})
    random.Random(SEED).shuffle(sheet)
    with (out_dir / "labelling-sheet.jsonl").open("w", encoding="utf-8") as f:
        for row in sheet:
            f.write(json.dumps({k: v for k, v in row.items() if k != "_join"},
                               ensure_ascii=False) + "\n")
    (out_dir / "labelling-join-key.json").write_text(
        json.dumps([r["_join"] for r in sheet], indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "outcomes"},
                     indent=2))
    print(f"outputs in {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True,
                    help="canary set dir (proposals.jsonl, "
                         "items-truth.jsonl, originals/)")
    ap.add_argument("--home-root", default=str(Path.home()),
                    help="house root the house://record URIs resolve "
                         "against (default: the real home)")
    ap.add_argument("--out-dir", default=None,
                    help="where results go (default: a temp dir)")
    a = ap.parse_args()
    out = Path(a.out_dir) if a.out_dir else \
        Path(tempfile.mkdtemp(prefix="canary-wired-"))
    run(Path(a.data_dir), Path(a.home_root), out)
