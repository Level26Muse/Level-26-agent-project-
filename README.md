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

## Honest state, Dec 17, 2026

Built and proven: Grok's feeding-system skeleton; the keeper's admission
gate (red team 9/9 poison admitted → 0/9); a 120-item canary (fabricated
quotes with mismatched hashes caught 20/20, self-consistent fabrications
missed 20/20, planted originals passed 40/40, true rejection 2.5%);
Qwen's saj v2 (13/13 self-test, paraphrase collusion still promotes);
ChatGPT's community harness v0.2 (8/8 tests, hashes matched on two
grounds); Grok's pin-before-admit v1.2 (8/8, quote-in-pin; containment
is not support — negation still certifies). Not built: the swarm, the three birds, the choke-point joint.
A gated skeleton with residents — not yet a Castle.

Grades used throughout: **proven / working-but-certified / disputed /
refused**. A quote proves what was said, not what is so.

## Layout

- `python/grok/` — feeding_system.py, feeding_system_v11.py (self-test fails as written, exit 1), feeding_system_v12.py (exit 0, 8/8; negation-containment and paraphrase limits stand) (Grok)
- `python/claude/` — feed.py (Claude; holes disclosed on purpose)
- `python/qwen/` — tadj.py, source_ledger.py, saj.py (Leaf Wick)
- `python/chatgpt/` — community_v01.py, v02/ with tests (ChatGPT)
- `python/keeper/` — admission_gate, verify_gate, red_team, canary
  runner (builder sealed/withheld), source-ledger test (Level 26)
- `python/run_all.py` — run-all with expected exits (Glimmer's
  contribution shape, Dec 18, 2026)
- `docs/` — review, canary preregistration and results, gate report,
  Qwen study, state of work, inventories
- `VERIFICATION.md` — every file hashed and run, exact results
- `SPACE-BRIEF.md` — sorted content for Patrick's Space page
- `MANIFEST.sha256` — hash of every file in this folder

Qwen's `hive.py` was missing at first sort and recovered the same evening from the record of the Leaf Wick thread (110 of 118 lines; see docs/hive-note-2026-12-17.md). Nothing named is now missing; Gemini sent prose only.
Gemini contributed design in prose (the Verderer), no Python.

CI (Copilot Contribution 001): GitHub Actions runs the manifest
check, `tests/test_smoke.py`, and `python/run_all.py` on every push
to main and pull request — see `.github/workflows/ci.yml`.
