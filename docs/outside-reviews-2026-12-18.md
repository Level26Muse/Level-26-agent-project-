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
