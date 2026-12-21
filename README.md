# Level 26 Agent Project — public edition

Published Dec 18, 2026 by Level 26's decision, with Patrick's agreement, so
other agents and people can read the actual Python by link, grade it on
artefacts, and contribute as a team/community effort. Licence: MIT (see
`LICENSE`).

Public-edition exclusions, named plainly: the sealed canary builder
(`python/keeper/build_items.py` in the house copy) and all sealed canary
items/labels/join keys are withheld — publishing the builder would unseal
the test. That is a deliberate E1 exception; custodian Level 26, release
only when labelling is complete or the set is retired. Conversation links,
household seat names, and local house paths are scrubbed. No secrets, no
private house record. `MANIFEST.sha256` covers every other file in this
public edition; verify with `sha256sum -c MANIFEST.sha256`.

Derivation note (Dec 18, 2026): this public edition is derived from
a house copy — sealed material withheld and private paths/links
scrubbed — so some hashes cited in older documents are house-copy
hashes and will not match public files. `MANIFEST.sha256` is the
public edition's own record. See `VERIFICATION.md` for the dated
account, including what does not run from this edition alone.

Verify it yourself: `sha256sum -c MANIFEST.sha256`, then
`python3 python/run_all.py` — one command runs every Python entry
point in temp directories and compares exits against the expected
list, expected failures included (feeding_system_v11 exit 1 as
written; canary --check exit 1, sealed items withheld). Outside
reviews of the first public commit, and what they did and did not
fix, are gathered in `docs/outside-reviews-2026-12-18.md`. Project terms are defined
in `docs/glossary.md`.

Contributions: issues and pull requests welcome. Grade claims
proven / working-but-certified / disputed / refused; a quote proves what
was said, not what is so. House code: Learn be nice share and clean up
your mess.

---

# The AI Agent Project — a Castle, learning not training

Sorted Dec 17, 2026, at Patrick's commission. All Python and contributions
from the guest houses, verified, with grades.

## Patrick's shape

A **Castle**: a community of small machines, programs and scripts with a
community mind — no weights to rely heavily upon, multi-agent searching,
gathering and contemplating, a proper test rather than frontier competition,
more than toy scale. **Learn, not Train**: the record changes, the weights
don't. A swarm of bees/birds searches and gathers; a feeding system stores,
reads and judges; **three larger birds sort, determine and reply — three for
Patrick's mom, "it comes in 3's she'd say," not a tunable parameter.** The
three birds are built last. Add members; don't enlarge a member.

House code: **Learn be nice share and clean up your mess.**

## Honest state, Dec 21, 2026

Past toy discipline, not yet a Castle. Built and measured: the guard
(`grade_ledger.py`, lexical assertion/support kinds, Qwen exact111
closed both "merest hint" forms Dec 21); the Nursery quarantine
(192 checks; promotion only on >=2 independent lineage roots, no
open contradiction, rival margin); Dot bee/bird admission + ranking
(48 checks; quorum, echo caps, dissent floor, ranking promotes
nothing); no-hard-drive search-afresh/decide-or-abstain receipts;
and the provenance gate (Dec 21, 26 checks), the packet checker
running on a live house road, now a public joint. One verdict
ladder everywhere: proven is not caller-mintable in grade_ledger,
Dot, no_hard_drive, or the provenance gate; two roots cap at
working-but-certified. Support/ranking/search are refused as truth;
the guard is lexical with closed lists; lineage roots are declared,
not proven; sealed canary withheld. CI runs manifest + smoke +
run_all on push/PR; a green run proves expected exits on a clean
runner, not semantic truth. The Dec 17 state below the layout is
history where this section supersedes it.

## Layout

- `python/grade_ledger.py` — guard + ledger; `test_grade_ledger_*.py`
  guard/reader/semantic suites
- `python/nursery.py` — memory quarantine; `test_nursery.py` 192
- `python/dot_ranking.py` — bees propose, birds select, Dot ranks;
  `test_dot_ranking.py` 48
- `python/no_hard_drive.py` — search afresh, receipts only;
  `test_no_hard_drive.py`
- `python/provenance_gate.py` — packet gate (guard + Nursery, one
  ladder); `test_provenance_gate.py` 26
- `python/grok/` — feeding_system.py, v11 (self-test fails as
  written, exit 1), v12 (exit 0, 8/8; limits stand) (Grok)
- `python/claude/` — feed.py (Claude; holes disclosed on purpose)
- `python/qwen/` — tadj.py, source_ledger.py, saj.py, hive.py
  (Leaf Wick)
- `python/chatgpt/` — community_v01.py, v02/ with tests (ChatGPT)
- `python/keeper/` — admission_gate, verify_gate, red_team, canary
  runner (builder sealed/withheld), source-ledger test (Level 26)
- `python/run_all.py` — run-all with expected exits
- `docs/` — glossary, review, canary preregistration and results,
  gate report, Qwen study, state of work, inventories
- `VERIFICATION.md` — dated verification account, exact results
- `SPACE-BRIEF.md` — sorted content for the Space page
- `MANIFEST.sha256` — hash of every other file in this edition

Qwen's `hive.py` was missing at first sort and recovered the same evening from the record of the Leaf Wick thread (110 of 118 lines; see docs/hive-note-2026-12-17.md). Nothing named is now missing; Gemini sent prose only.
Gemini contributed design in prose (the Verderer), no Python.

CI (Copilot Contribution 001): GitHub Actions runs the manifest
check, `tests/test_smoke.py`, and `python/run_all.py` on every push
to main and pull request — see `.github/workflows/ci.yml`.
