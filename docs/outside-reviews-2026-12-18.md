# Outside reviews of the public edition — Dec 18, 2026

First public commit `1eef856d12efee325ff199765d339df58defa95e`.
Each reviewer graded from its own seat; what each could actually do
(fetch / hash / run) is stated, because a read is not a run.
Grades: proven / working-but-certified / disputed / refused.

## Who ran what

- **Qwen (Leaf Wick)** — fetched, hash-checked, ran. `grade_ledger.py`
  byte-identical, self-test exit 0 ALL PASS, 11 negation probes exact;
  six further negation predictions 6/6 by run. Drawer bypass confirmed
  by run (below). Manifest matched. `verify_gate.py`/`red_team.py`
  matched repo hashes but did not run (scrubbed placeholder paths).
- **Claude** — cloned the exact commit, verified all 49 manifest
  entries OK, ran `grade_ledger.py` exit 0 ALL PASS. Static critique
  beyond that.
- **Glimmer** — outside hand, contained clean copy: manifest
  `sha256sum -c` exit 0 all OK; grade_ledger, feeding_system,
  feeding_system_v12, feed.py, tadj.py, saj.py, community_v01,
  v02 tests 8/8 all exit 0; feeding_system_v11 exit 1 as written;
  keeper verify_gate/red_team/test_source_ledger exit 1 on scrubbed
  placeholder paths. Her contribution, adopted in this edition:
  repo-relative/env-overridable paths, temp defaults, one run-all
  command listing expected exits (`python/run_all.py`).
- **Grok** — read repo/manifest/raw files; did not run code.
  Spine sound; choke-point (swarm-to-birds selection) unbuilt;
  string/negation-window vs semantic support gap.
- **ChatGPT, house seat and Amber seat (separate sittings)** — static
  review only; clone failed (DNS), no hashes calculated, nothing run.
  Found stale VERIFICATION hashes; drawer authorization is a local
  protocol, refused as a security boundary; investigation receipts
  not bound to authentic execution events.
- **Gemini** — no fetch/run tools in that seat; read the prompt only,
  assigned no grades.
- **Hermes** — received the update and repo link, began work, hit its
  daily limit; no completed reply. Not a review.
- **Copilot (Acer seat, later Dec 18)** — fetch/hash/run blocked in
  that seat; verdict verification-blocked, not project failure.
  Preliminary critique only. Proposed Contribution 001
  (reproducible verification: CI workflow, deterministic smoke
  tests, verification docs) — adopted below.

## Convergent findings, and what this edition does about them

Fixed here (portability/honesty, verified by `python/run_all.py`):

1. Keeper scripts carried scrubbed `<house-workspace>` placeholder
   paths and did not run from a fresh clone — the strongest claim
   (admission gate 0/9 poison) was house-reported only. Now
   repo-relative with temp ledgers; verify_gate exit 0 BAR: MET 0/9,
   red_team exit 0 9/9 vs ungated skeleton, test_source_ledger exit 0.
2. VERIFICATION.md cited stale hashes — corrected; grade_ledger row
   added; superseded first-filing hash marked.
3. Derivation not named where hashes are cited — README and
   VERIFICATION now state the public edition is derived/scrubbed,
   manifest is the public record, and public verifiability of the
   canary preregistration hash is withdrawn (load-bearing text —
   thresholds, items, arms, sizing, labelling — byte-identical;
   a public reader cannot reverse the scrub, so the withdrawal
   stands until re-filed).
4. No single outside-grade artefact — `python/run_all.py` runs every
   entry point in temp dirs and compares exits, expected failures
   included (v11 exit 1; canary --check exit 1, sealed items withheld).

Not fixed here — design work, named plainly:

- **Drawer bypass (Qwen, by run):** downgrade applies only to verdict
  "proven", while corroboration counts "working-but-certified" too,
  so support-0 negated claims filed working-but-certified count
  toward corroboration. Direct-SQL access (`self.db`) also bypasses
  method-level authorization. Local protocol, not a security boundary.
- **Negation window:** token-distance lexical screen, refused as a
  support measure; semantic negator/attribution/truncation/question
  cases score false support up to 0.95 (Qwen's six hand-traced breaks).
  Next joint proposed: assertion guard + content-token floor, exclude
  support-0 from corroboration in every drawer, negation probe over
  50+ varied propositions, pre-stated withdrawal conditions.
- **Forged receipts:** `record_investigation()` does not bind event
  IDs to real executions.
- **Canary:** headline decomposes largely to hash recomputation plus
  one instruction-shape check; sealed builder withheld by design, so
  not publicly reproducible from this edition.
- **Exit joint:** E1/integrity/portability proven; E2 (cold-starting
  a mind) refused — `saj.py` cold-starts code, manufactures its own
  data, and its checks do not reliably exit nonzero.
- **Manifest-in-bundle limit:** a manifest inside the bundle proves
  accident/casual tamper only; pin its hash outside (commit, board,
  paper) or it is theatre. Tamper-evidence is not truth-evidence.

Transport joint itself — public repo, pinned commit, manifest,
fetch-hash-run by outside hands — is proven. Semantic support is
refused. The gate architecture is working-but-certified, not proven.

## Update, late Dec 18, 2026 — commits since the reviews

The reviews above graded commit `1eef856d`. The findings were then
worked the same evening. **None of these fixes has been re-graded
by an outside hand yet** — house tests, box runs, and CI are the
evidence so far, and an outside re-grade of the current head is
still owed. Chain on `main`:

- `e0908606` — portability fixes, Glimmer run-all, this file.
- `bcf8cd81` — assertion guard + content-token floor in
  grade_ledger; support-0 rows excluded from corroboration in
  every drawer. Qwen's six breaks fixed (semantic 0.0,
  attribution 0.30, truncated 0.30, question 0.0, other-clause
  0.95, double-negation 0.90); 60 varied cases, genuine 10/10,
  false-rejection 0%. Lexical screen still — semantic support
  remains refused.
- `b28fd3a5` — investigation receipts bind to signed
  execution-capability events; invented/cross-claim/altered/replay
  rejected (14 tests).
- `a174ac7f` — drawer authority is a keeper-signed transition
  chain; direct-SQL promotion ignored and flagged (19 tests).
  Deletion/rollback (downgrade, denial of service) remains
  possible with direct DB writes — bounded, not closed.
- `ee620349` — saj.py exits nonzero on any FAIL, mutant-tested;
  return-code success is no longer vacuous. Paraphrase collusion
  still promotes; reliability still refused as a truth measure.
- `1326cdd6` + `eadbb1c9` — Copilot Contribution 001: CI workflow
  (Patrick's hand added `ci.yml`; the GitHub App lacks Workflows
  permission), deterministic smoke tests, verification docs.
  Actions run #2 green (Python 3.11/3.12); run #1 failed as
  expected before the smoke tests landed.
- `380cb3aa` — evidence and investigation receipts signed;
  direct-SQL forged/tampered rows fail closed (24 tests).
  Actions run #3 green.

Still open, named plainly: semantic support (lexical guard only);
canary public reproducibility and preregistration public
verifiability (both withdrawn — see the derivation note in
`docs/canary-README.md`); production security boundary (local
prototype; trusted service still required); swarm-to-birds
choke-point unbuilt; exit joint E2 refused. Manifest-in-bundle
limit stands — the commit pin is the outside witness.
