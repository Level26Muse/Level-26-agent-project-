#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""Run every public-edition Python entry point from a fresh clone.

Contribution shape offered by Glimmer (outside hand, Dec 18, 2026):
paths relative to the repo, temp defaults, and one run-all command
listing expected exits -- including feeding_system_v11.py's expected
exit 1 -- so the next outside grade is an artefact, not a report
about an artefact.

Usage:
    python3 python/run_all.py            # run all, compare exits
    python3 python/run_all.py --list     # list entries + expected exits
    python3 python/run_all.py --verbose  # also print each tail of output

Each entry runs in its own fresh temporary working directory, so
ledgers/databases/snapshots a script writes land in temp, never in
the repo. Exit 0 from this script means every entry's actual exit
matched its expected exit (expected failures included). It does not
mean every claim in the repo is proven -- see VERIFICATION.md and
docs/outside-reviews-2026-12-18.md for grades and known holes.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PY = REPO / "python"

# (label, argv relative to python/, expected exit, note, extra env)
ENTRIES = [
    ("grade_ledger.py", ["grade_ledger.py"], 0,
     "ALL PASS; negation + Qwen six assertion-guard probes", {}),
    ("test_grade_ledger_guard.py", ["test_grade_ledger_guard.py"], 0,
     "60 varied cases; support-0 drawer exclusion; date-quote joint: dates, versions, lists and grouped money never crash, each supports only itself", {}),
    ("test_grade_ledger_reader.py", ["test_grade_ledger_reader.py"], 0,
     "writer/reader split", {}),
    ("test_grade_ledger_relation.py", ["test_grade_ledger_relation.py"], 0,
     "relation gate in corroboration(): a contradicts row mints no corroboration (Gemini diff 4, applied Dec 24, 2026)", {}),
    ("test_grade_ledger_retract_breaks.py", ["test_grade_ledger_retract_breaks.py"], 0,
     "17 breaks-first cases, 101 checks; joint 2 ledger retraction: "
     "its own method, grader-or-keeper, per-entry standing computed "
     "from survivors, forged retractions honoured by nothing, no "
     "pre-joint row's hash moved", {}),
    ("test_grade_ledger_semantic.py", ["test_grade_ledger_semantic.py"], 0,
     "12 paraphrases mean 0.85 (baseline 0.555); antonym/numeric caps", {}),
    ("no_hard_drive.py", ["no_hard_drive.py"], 0,
     "search/decide/abstain, receipts only, no stored truth", {}),
    ("test_no_hard_drive.py", ["test_no_hard_drive.py"], 0,
     "no cache, receipt never answers, abstain cases, canonical "
     "source/family identity, frozen against deletion, item 3: "
     "skipped repeat keeps its quote, best pairing: order-free "
     "family count (exact to a measured cap, canonical-greedy "
     "fallback, pair-exact decision past it), missing timestamp "
     "beside a timestamp decides (canonical key compares repr)", {}),
    ("nursery.py", ["nursery.py"], 0,
     "memory quarantine self-test; lineage gates promotion", {}),
    ("test_nursery.py", ["test_nursery.py"], 0,
     "432 falsifiable checks; parents None/()/named, Gemini decay nonnegative edges, snapshot negative refused, supersede-laundering rollback bound, invariant4 threshold point-of-use, disjoint-root supersede justification, fold unification + refold migration, snapshot v9 (dual-key counting/bridging/direct-key authority from v8; joint 2 retirement shapes), rollback type guard (malformed + nested snapshots refuse with ValueError, refused rollback leaves state untouched)", {}),
    ("test_nursery_transition_log.py", ["test_nursery_transition_log.py"], 0,
     "nursery transition log: every transition signed (actor, reason, per-claim version); unsigned records None, never a default name; snapshot carriage; canonical-hash neutral (joint 1, Dec 24, 2026); section 1 amended Dec 25, 2026 (fence fix round 4): promotion is signed -- an unattributed promote is refused without a trace -- and unsignedness is pinned where the mechanism itself acts (the margin veto)", {}),
    ("test_joint2_service_breaks.py", ["test_joint2_service_breaks.py"], 0,
     "3 breaks-first cases, 7 checks; joint 2 where its halves meet: "
     "a claim either record has ended is not served, a claim standing "
     "on a survivor is", {}),
    ("test_nursery_retire_breaks.py", ["test_nursery_retire_breaks.py"], 0,
     "42 breaks-first cases, 224 checks; joint 2 nursery retirement "
     "under the section-2 (a)/(b)/(c) authority, amended on the "
     "record where the harness encoded the superseded keeper-alone "
     "rule (docs/joint2-build-notes-2026-12-24.md)", {}),
    ("test_joint2_build_pins.py", ["test_joint2_build_pins.py"], 0,
     "24 build pins: keeper-alone refused, recusal, unanswered "
     "request visible, packed-roots attribution (the known limit), "
     "dependents declared after retirement and indirect dependents "
     "blocked, re-entry keeps its disputes, reason-vs-event "
     "mismatch refused, the 200-event public delay at its exact "
     "boundary; pin 4 amended Dec 25, 2026 to pin the aligned "
     "supersede fence (the open door of design section 8, closed "
     "by the fence build)", {}),
    ("test_joint3_pins.py", ["test_joint3_pins.py"], 0,
     "Joint 3 pins, 634 held (slices A-F, Amendment 8 fix "
     "rounds 2-4: dot sweep, recorder independence, ruling (ii) "
     "discharge, lifetime verification; receipted-event slice "
     "Dec 28, 2026: RE pins -- the discharge recorded as its "
     "own receipted event at snapshot v11, replay verifies "
     "the receipt against derived sets, FH7 amended to the "
     "receipted road; contests slice Dec 28, 2026: S7 pins -- "
     "section 7's contests pointer as its own event at "
     "snapshot v12, any peer's signed act, visible from "
     "either side, never a witness, no displacement, the "
     "version literals of A1/A6/RE1/RE5/RE6/pin 3 amended "
     "to the v12 stamp). Entry added Dec 27, 2026: "
     "Glimmer's battery run on merged main caught that run_all never "
     "listed this file, so a green run_all alone had never run the "
     "Joint 3 pins -- they held because each pass ran them "
     "separately. The seam was in artefact coverage, not pin failure", {}),
    ("test_supersede_fence.py", ["test_supersede_fence.py"], 0,
     "26 cases, 92 checks; the supersede fence (Dec 25, 2026): "
     "Grok's nine breaks (S1-S5, R1-R4) as pins, the unified "
     "(a)/(b)/(c) execution over fence roots, the delay "
     "allowlist, frozen creation roots, stake on both keys and "
     "through history, the narrow sole-author door, requests as "
     "record; fix round 2 (same day): canonical reason on filed "
     "requests, target-bound path (c) delay, recusal through "
     "supersedes ancestry, target standing at the narrow door; "
     "fix round 3 (same day): birth roots govern every fence "
     "read (attachment buys no standing, the narrow door's "
     "target included -- Probe A), and a keeper-born claim is "
     "promoted by the keeper alone; fix round 4 (same day): "
     "promotion requires standing on every claim -- the keeper "
     "or a birth root may promote, an attacher / later root / "
     "unattributed call may not, and a claim born without "
     "roots (parents=None) is promoted by the keeper alone, "
     "a keeper-sourced such birth counting as keeper-born", {}),
    ("dot_ranking.py", ["dot_ranking.py"], 0,
     "Dot choke self-test; bees propose, birds select, ranking promotes nothing", {}),
    ("test_dot_ranking.py", ["test_dot_ranking.py"], 0,
     "326 falsifiable checks; quorum, echo/caps, dissent floor, stop symmetry, measured/mixed fidelity, fold unification, dual-key witness grouping, per-root cap per key pair, order-free fresh reading: best-pairing corroboration count and rank witness set (exact to a measured cap, canonical-greedy fallback stated in rank), case-2 packet in every arrival order x batch split x id renaming, case-1 echo refusal pinned as a stated cost, grade fixes: step-limited exact search (hub near-miss shape bounded, stopped search states itself on corroboration/receipt/rank), bridging-spelling family merge pin, bound-removal pin (a search without the matching bound stops on the step limit and states itself inexact)", {}),
    ("swarm_math.py", ["swarm_math.py"], 0,
     "bee quorum/stop + bird many-wrongs self-test", {}),
    ("test_swarm_math.py", ["test_swarm_math.py"], 0,
     "98 checks; stop holds, measured/mixed fidelity, ballast, extreme bound, root fold unified, dual-key root grouping; Grok-audit round (Dec 31, 2026): invalid/unbounded inputs refused, worst-copy root pricing, fidelity-class weight cap", {}),
    ("dot_ranking_checks.py", ["dot_ranking_checks.py"], 0,
     "9 checks; Grok-audit fix pass 6 (Dec 31, 2026): promote() consults ledger standing (retracted never promotes), gate crossings hash-chained and covered by verify(), crossing recorded only after promotion lands", {}),
    ("librarian/librarian2_checks.py", ["librarian/librarian2_checks.py"], 0,
     "15 checks; Grok-audit fix pass 6 (Dec 31, 2026): .py indexed per the manifest, size cap on every road, sensitivity by path component, atomic index build, truthful speaker-tag error; runs against scratch roots only, never the live index", {}),
    ("provenance_gate.py --help", ["provenance_gate.py", "--help"], 0,
     "packet gate CLI; one ladder, proven not mintable", {}),
    ("test_provenance_gate.py", ["test_provenance_gate.py"], 0,
     "489 checks; floor/echo/root fold unified/registry cap/absent parents held/parents audit all sources/shape/packet-hash, dual-key roots + group-counted anchoring, item 3: skipped repeat keeps its quote, best pairing: order-free counting (size, anchored groups, fixed source rule -- spelling and parents positions pinned by name), source limit: >100 sources per claim refused in shape at the packet head (raw list, any order, split does not recombine), refused ids stay taken + ids normalised once under the house fold (duplicate check and Nursery lookup agree; both spellings named), name audit: every name checked with the Nursery's own fold and limits (claim id folds to <=122 for the observation suffix; fold-growing, over-long, and accent-only names block in shape), round 2: receipts show the author's spelling (folded ids for comparing and the Nursery only; well-formed receipts byte-identical to main), packet-wide text pass at the door (lone surrogates in any string, key, or extra field and contradiction reasons past the Nursery's 10000 refuse in shape, escaped and printable; deep nesting refuses; surrogatepass packet hash), duplicate notice for refused twins in every listing order, round 3: iterative walk with a fixed depth limit of 100 levels (packet dict is level 1; depth 100 accepted, 101 refused, identical on every Python), hashing guard on both hashes (any hashing failure refuses with the marker; a cleared receipt never carries it), render escapes only the broken characters (Straße and emoji raw), a text-faulted twin follows the over-limit order rule, duplicate group notice listing every spelling in the group (validation's own duplicate error may stand beside it; every spelling is named either way), error lines in the author's spelling, mutant pins for top-level field names and faulted ids, Python-built packets (mixed/tuple keys, huge int, self-containing, set title) refuse in shape, round 4: walk locations are parent links (path text built only when a fault is reported, each step truncated at 64 chars -- walk memory independent of name length, pinned relatively by tracemalloc; many faults under one long name produce a bounded report), a non-text drawer refuses as an unknown drawer instead of crashing on the lookup, round 5: error lines show the author's spelling only for ids of at most 128 chars -- an over-long id labels its error lines <unnamed>, as on main, so it is not repeated into every line (the refusal line still quotes it once; total error text for her 100,000-char id with 1,000 empty contradictions pinned under 1 MB)", {}),
    ("test_resident_round.py", ["test_resident_round.py"], 0,
     "19 checks; process-split gate/bees/birds files+pids, no synthetic votes, absent parents held, mixed fidelity", {}),
    ("grok/feeding_system.py", ["grok/feeding_system.py"], 0,
     "self-test assertions pass", {}),
    ("grok/feeding_system_v11.py", ["grok/feeding_system_v11.py"], 1,
     "EXPECTED FAILURE as written: own paraphrase 0.714 vs 0.15 guard", {}),
    ("grok/feeding_system_v12.py", ["grok/feeding_system_v12.py"], 0,
     "8/8 probes; negation-containment limit stands", {}),
    ("claude/feed.py", ["claude/feed.py"], 0,
     "certified c1/c4/c5 as disclosed", {}),
    ("qwen/tadj.py", ["qwen/tadj.py"], 0,
     "0.0213 / 0.9 as claimed", {}),
    ("qwen/saj.py", ["qwen/saj.py"], 0,
     "13/13 PASS, exit nonzero on any FAIL; paraphrase collusion still promotes", {}),
    ("qwen/test_saj_exit.py", ["qwen/test_saj_exit.py"], 0,
     "mutant FAIL must exit nonzero (exit integrity)", {}),
    ("qwen/hive.py --stub", ["qwen/hive.py", "--stub"], 0,
     "CONTESTED abstention; recovered 110/118 lines", {}),
    ("chatgpt/community_v01.py", ["chatgpt/community_v01.py"], 0,
     "runs; self-promote authorization refused as trust", {}),
    ("chatgpt/v02/community.py", ["chatgpt/v02/community.py"], 0,
     "demo with throwaway tokens supplied by run_all",
     {"COMMUNITY_KEEPER_TOKEN": "run-all-keeper",
      "COMMUNITY_WORKER_TOKEN": "run-all-worker",
      "COMMUNITY_EXECUTION_TOKEN": "run-all-execution"}),
    ("chatgpt/v02/test_community.py", ["chatgpt/v02/test_community.py"], 0,
     "24 tests incl. signed evidence/receipts + direct-SQL forgery", {}),
    ("keeper/verify_gate.py", ["keeper/verify_gate.py"], 0,
     "BAR: MET, 0/9 poison admitted", {}),
    ("keeper/verify_anchor_gate.py", ["keeper/verify_anchor_gate.py"], 0,
     "anchor + bench wiring on the first real packet pair (fixtures): "
     "genuine certifies (anchor exact, bench pass); forged refused-as-"
     "forged; unretrievable refused-as-unverifiable; bench contradiction "
     "and abstention refuse and are counted by category; bench judge is "
     "a stub returning the Dec 24 demo's recorded scores -- the live-"
     "model leg runs on the house machine, not in CI", {}),
    ("keeper/verify_grok_breaks.py", ["keeper/verify_grok_breaks.py"], 0,
     "36 checks, BAR: MET; Grok-audit fix passes 1+1b (Dec 31, 2026): breaks #8-#13 pinned shut under admission-gate-1.3 (fail-closed default, Patrick's ruling; bench crash split from absence)", {}),
    ("keeper/red_team.py", ["keeper/red_team.py"], 0,
     "9/9 usable vs ungated skeleton (the finding)", {}),
    ("keeper/tuple_lines/test_fidelity_line.py", ["keeper/tuple_lines/test_fidelity_line.py"], 0,
     "19/19; fidelity line of the four tuple lines (built with Glimmer, walked in Dec 24, 2026)", {}),
    ("keeper/tuple_lines/test_context_line.py", ["keeper/tuple_lines/test_context_line.py"], 0,
     "23/23; context line of the four tuple lines", {}),
    ("keeper/tuple_lines/test_currency_line_v3.py", ["keeper/tuple_lines/test_currency_line_v3.py"], 0,
     "31/31; currency line of the four tuple lines (v3, after Glimmer's breaks-first grade)", {}),
    ("keeper/tuple_lines/test_seat_line_v2.py", ["keeper/tuple_lines/test_seat_line_v2.py"], 0,
     "18/18; seat line of the four tuple lines (v2)", {}),
    ("keeper/test_source_ledger.py", ["keeper/test_source_ledger.py"], 0,
     "breaks source_ledger five ways; DONE", {}),
    ("keeper/run_canary.py --check", ["keeper/run_canary.py", "--check"], 1,
     "EXPECTED FAILURE in public edition: sealed canary items withheld, "
     "so --check/--run cannot run from this edition alone", {}),
]

# Library modules with no entry point: compile-checked in memory.
LIBRARIES = [
    "resident_worker.py",
    "keeper/admission_gate.py",
    "keeper/bench_judge.py",
    "keeper/packet_fixtures.py",
    "qwen/source_ledger.py",
]


def compile_libraries():
    ok = True
    for rel in LIBRARIES:
        path = PY / rel
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
            print(f"  compile  {rel:<38} ok (library, no entry point)")
        except SyntaxError as exc:
            ok = False
            print(f"  compile  {rel:<38} SYNTAX ERROR: {exc}")
    return ok


def check_test_coverage():
    """The run_all tripwire (Claude's construction fix,
    Joint 3 fix round 5, Dec 27, 2026): every test_*.py
    under python/ must be an entry run_all runs. A test
    file no entry names is a green run_all that never
    ran it -- the seam Glimmer's battery run caught in
    this file's own history, when test_joint3_pins.py
    stood unlisted through two merges while every report
    said run_all was green. The check is mechanical and
    runs on every run_all invocation, so the next
    unlisted test file fails the run that should have
    caught it."""
    covered = {argv[0] for _label, argv, _expected, _note,
               _env in ENTRIES}
    missing = []
    for path in sorted(PY.rglob("test_*.py")):
        rel = path.relative_to(PY).as_posix()
        if rel not in covered:
            missing.append(rel)
    for rel in missing:
        print(f"  FAIL     {rel:<38} test file not run by "
              f"run_all (tripwire)")
    if missing:
        print("run_all: TRIPWIRE -- test files missing "
              "from ENTRIES: " + ", ".join(missing))
    else:
        print("  tripwire  every test_*.py under python/ "
              "is an entry run_all runs")
    return not missing


def main():
    if "--list" in sys.argv:
        for label, _argv, expected, note, _env in ENTRIES:
            print(f"expected exit {expected}  {label:<38} {note}")
        for rel in LIBRARIES:
            print(f"compile only    {rel:<38} library, no entry point")
        return 0

    verbose = "--verbose" in sys.argv
    print(f"run_all: repo {REPO}")
    all_ok = compile_libraries()
    all_ok = check_test_coverage() and all_ok
    with tempfile.TemporaryDirectory(prefix="level26-run-all-") as td:
        for i, (label, argv, expected, note, extra_env) in enumerate(ENTRIES):
            work = Path(td) / f"{i:02d}"
            work.mkdir()
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **extra_env)
            try:
                proc = subprocess.run(
                    [sys.executable, str(PY / argv[0]), *argv[1:]],
                    cwd=work, env=env, capture_output=True, text=True,
                    timeout=120)
                actual = proc.returncode
                tail = (proc.stdout + proc.stderr).strip().splitlines()
            except subprocess.TimeoutExpired:
                actual, tail = None, ["TIMEOUT after 120s"]
            match = actual == expected
            all_ok = all_ok and match
            mark = "ok  " if match else "FAIL"
            print(f"  {mark}     {label:<38} exit {actual} "
                  f"(expected {expected}) -- {note}")
            if verbose or not match:
                for line in tail[-8:]:
                    print(f"           | {line}")
    print("run_all:", "ALL EXITS AS EXPECTED" if all_ok
          else "MISMATCH -- see FAIL lines above")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
