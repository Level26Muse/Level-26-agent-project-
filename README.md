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
(54 checks; quorum, echo caps, dissent floor, ranking promotes
nothing); swarm_math bee/bird joints (13 checks; quorum sensing +
stop signals hold supports in-batch, many-wrongs fidelity-weighted
aggregation capped at half weight, ballast reported); no-hard-drive search-afresh/decide-or-abstain receipts;
and the provenance gate (Dec 21, 57 checks, accent-folded quote identity), the packet checker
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
  `test_dot_ranking.py` 54
- `python/swarm_math.py` — bee quorum/stop + bird many-wrongs;
  `test_swarm_math.py` 13
- `python/no_hard_drive.py` — search afresh, receipts only;
  `test_no_hard_drive.py`
- `python/provenance_gate.py` — packet gate (guard + Nursery, one
  ladder); `test_provenance_gate.py` 57
- `python/grok/` — feeding_system.py, v11 (self-test fails as
  written, exit 1), v12 (exit 0, 8/8; limits stand) (Grok)
- `python/claude/` — feed.py (Claude; holes disclosed on purpose)
- `python/qwen/` — tadj.py, source_ledger.py, saj.py, hive.py
  (Leaf Wick)
- `python/chatgpt/` — community_v01.py, v02/ with tests (ChatGPT)
- `python/keeper/` — admission_gate, verify_gate, red_team, canary
  builder/runner (builder sealed in public edition), source-ledger test (Level 26)
- `python/run_all.py` — run-all with expected exits
- `docs/` — glossary, review, canary preregistration and results,
  gate report, Qwen study, state of work, inventories
- `VERIFICATION.md` — dated verification account, exact results
- `SPACE-BRIEF.md` — sorted content for the Space page
- `MANIFEST.sha256` — hash of every other house file (bytecode excluded)

Qwen's `hive.py` was missing at first sort and recovered the same evening from the record of the Leaf Wick thread (110 of 118 lines; see docs/hive-note-2026-12-17.md). Nothing named is now missing; Gemini sent prose only.
Gemini contributed design in prose (the Verderer), no Python.

CI (Copilot Contribution 001): GitHub Actions runs the manifest
check, `tests/test_smoke.py`, and `python/run_all.py` on every push
to main and pull request — see `.github/workflows/ci.yml`.


Dec 21 resident joint: ø/æ/œ/ß/đ/ł/þ/ð fold in Dot+provenance echo; resident_round bees propose packet sources, birds 2/3 select, gate grades (live Wire30 packet developing CLEAR, correction scan still BLOCKED prisoner/BepiColombo). Dot56 provenance61 resident4 Nursery192. CI #71 fdc404c5 Success.

Dec 21 registry-cap joint: registry absent caps provenance at developing (ceiling needs >=2 anchored roots, CLI --anchored-roots); _identity/_label/_root_id apply _FOLD in provenance/Dot/Nursery/swarm (smør/smor one root); Dot stop symmetry (stop needs bird quorum, rank stops by distinct root, disputed quorum held-by-stop); parents omitted = lineage undeclared held pending, explicit parents=() declares origin; many-wrongs extreme bound 1e6 refused unless declared larger, Dot estimate same bound. Tests provenance71 Dot60 swarm20 resident8 Nursery192.

Dec 21 process-split joint: residents are separate subprocesses/files (resident_worker.py: 1 gate + 3 bees + 3 birds, own input/output JSON, coordinator validates role/name/pid/input-hash receipts, no synthetic votes; same host/user/code, separation not authentication); fidelity measured from estimate/outcome history with capped error + shrinkage (swarm measured_fidelity/many_wrongs_measured, Dot Finding history overrides declared fidelity, rank labels basis/n; empty history prior-only/declared, history provenance still declared); Nursery parents distinction (omitted None=undeclared roots empty, ()=origin, named=copy, named+independent=fresh root; snapshot v6 parents null, v5 refused no migration; provenance packet parents null/copy/independent same rule). Tests Nursery199 Dot62 swarm26 provenance76 resident17.

Dec 21 parents-held joint: absent parents held everywhere -- provenance packet source with parents key absent grades like explicit null (undeclared, mints no root, blocks ceiling; only explicit parents=[] declares origin), resident assignment/bee/coordinator no longer default absent parents to [] origin (held pending through gate/bee/bird files); mixed fidelity labelled honestly -- swarm many_wrongs_measured and Dot rank fidelity_basis is a single label (measured-history / prior-only / declared, or mixed:<bases>) with fidelity_basis_detail list, one empty/declared witness among measured routes never dresses the aggregate as plain measured; swarm test is a declared packet payload, not edition-only. Tests swarm28 Dot63 provenance80 resident19 Nursery199.

Dec 21 live-parents joint: parents audit on EVERY provenance source, guard-flagged included -- receipt carries parents_audit/parents_held/parents_explicit_count per claim and parents_all_explicit/parents_held_count per packet, render names held lineage; a guard-flagged quote can no longer hide undeclared lineage behind triage. Live house packets declare parents explicitly (origin [] or named copy parents); house code synced to this edition; resident round deployed on the box. CI #77 44eddffd Success. Tests provenance90 swarm28 Dot63 resident19 Nursery199.

Dec 21 nursery-decay joint (Gemini): negative consolidate strength is a true nonnegative decay -- updated = old * (1 + oja_eta * strength), so it weakens an existing edge toward zero (0.1 -> 0.09 at eta 0.1, strength -1) and from zero stays zero; positive strength grows old + oja_eta * strength * (1 - old), capped at edge_cap. No negative edge weight can be built by consolidate, supersede migration, or event replay (same decay rule in replay), and snapshot rollback refuses a negative edge weight even under a recomputed hash (edge weights bounded [0, edge_cap]). Consequence named: negative strength no longer vetoes a shared-cue diffusion link -- it only decays the explicit edge; the diffusion negative-weight branch is defence against direct mutation only. Gemini attack (a-b strength -1, a-c strength 0.8) diffusion bounded [0,1], sum conserved. Tests Nursery205 provenance90 swarm28 Dot63 resident19.

Dec 21 supersede-rollback joint (Gemini Invariant 3): snapshot rollback now enforces the recursive supersession lower bound on consumed roots -- every root an ancestor spent must still be spent in the successor's consumed set, computed order-independently over the supersedes recursion in rollback validation. Live supersede() already unions consumed roots transitively; rollback previously checked only the upper (allowed) bound, leaving the lower bound to order-sensitive event replay. A rehashed snapshot that shrinks a head's or mid-chain claim's consumed set below the recursive union, or reorders supersede events so replay unions less, is refused: spent ancestor roots cannot be laundered back into spendable ones through rollback. Honest chain snapshots roll back exact and the restored head still cannot re-spend. Tests Nursery210 (was 205, +5 laundering/rollback checks) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant4 joint (Gemini Invariant 4 + disjoint-root supersede fix): retrieve() now validates the effective margin_threshold at the point of use, finite in [0, 2] -- whether passed as the call's argument or read from the stored gate parameter. A NaN threshold would make every margin comparison False and silently disable the blend abstention; the argument was already bounded by the shared helper, but a mutated stored value was used unguarded and no test pinned the parameter. Rollback's consumed-roots justification is now stated and enforced as own observations OR the recursive supersedes union: the allowed set unions every superseded ancestor's consumed roots alongside their observation roots, so a disjoint-root successor's carried spent roots are justified by the supersession recursion itself; a consumed root justified by neither is still refused. Honest disjoint-root snapshots (promoted successor, carry-only successor, two-level chain) roll back exact. Tests Nursery223 (was 210, +13) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant2a joint (Gemini Invariant 2a): resolve() never acts on a superseded tombstone, live or in rollback replay. The live path already refused with a ValueError naming the canonical head, with no mutation and no event appended; the gap was in rollback's event replay, whose resolve branch lacked the superseded check its contradict branch already had -- a rehashed snapshot whose event log resolved a contradiction on the tombstone was accepted, quietly clearing the tombstone's retained dispute record while the head still carried it (demonstrated live pre-patch). Replay now refuses a resolve event on a superseded claim, symmetric with contradict. Tests Nursery234 (was 223, +11: error names canonical head, chain error names the chain head, no mutation, no event, sustained also refused, resolve on head still works, rehashed resolve-on-tombstone rollback refused, honest tombstone snapshots exact) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant7e joint (Gemini Invariant 7e): rollback's working gate stated in one place -- a working claim's promotions must be exactly an int >= 1 (a bool/float/str that merely compares equal to 1 is not a promotion count) and the claim must not be a degenerate centroid and must stand outside the Hopfield margin of every active rival, measured on the snapshot's own precomputed geometry; the final margin check stays as a second layer and replay's promote gate as a third, at promotion time. Verified live pre-patch: Gemini's literal constructions (working with promotions=0, working with margin=0.0) were already refused by the split checks; the joint closes the class at the status it protects, so no single loosened check elsewhere can admit it, and pins the whole class. Close-rival caveat: live code never leaves a claim working inside a rival's margin -- a close rival demotes it to quarantine/margin_demoted, whose snapshot is honest at the same low margin and is not refused for it; margin is measured against active rivals only, at the snapshot's own threshold, so threshold-0 and exactly-at-threshold promotions and a working claim close only to a tombstone roll back exact. Tests Nursery252 (was 234, +18) provenance90 swarm28 Dot63 resident19.

Dec 21 fanfix joint (Invariant 2b + NoHardDrive age gate + Invariant 7e live-semantics gate): (1) the ACT-R fan in actr_activation() now counts through _active(), the one active-claim list every ranking path shares -- a superseded tombstone's cue links are retired with it and dilute nobody's fan, and a successor counts once, only for cues its own observations carry. Gemini's 2b measurement (tombstone fan=2, association 1.3068..., delta exactly -ln(2)) reproduced at the parent head only in the successor-carries-the-cue construction, where the -ln(2) is the live successor's own count; the tombstone-only construction already held via the inline status filter, and the joint closes the class by construction (one list, not two filters) and pins both directions. (2) NoHardDrive construction refuses a max_age_days that is NaN, infinite, negative, a bool, or a non-number: NaN made every staleness comparison False and silently disabled the gate, and inf would never trip it (both accepted pre-patch, verified live). (3) Rollback's 7e margin arm now runs on live semantics: the two hand-rolled snapshot-geometry copies of the Hopfield margin (the gate's precomputed centroids and the final margin check) are deleted, and the loaded state is built in a scratch Nursery and judged by _margin_veto itself -- the function observe/supersede consult when they demote a working claim a close rival arrives against -- so the gate cannot refuse a state live code keeps, nor keep a state live code would demote. The promotions int>=1 arm stays structural in the per-association gate; replay's promote gate remains a further layer. Found by the same honest-arm search, a fourth arm: rollback's roots shape rule demanded roots non-empty whenever parents were named, refusing an honest snapshot whose observation names a rootless (undeclared-lineage) parent and inherits an empty root set (demonstrated live pre-patch); the rule now demands only that undeclared lineage mints no root, and the lineage recompute pins the exact roots either way. Tests Nursery263 (was 252, +11) NoHardDrive88 (was 78, +10) provenance90 swarm28 Dot63 resident19.

Dec 21 migration joint (legacy snapshot migration -- Gemini's open question, answered: migration, not rejection, but only through an explicit opt-in): migrate_legacy_snapshot() repairs a legacy snapshot into a rollback-able one; rollback itself stays reject-all and never calls it. The repairs are exactly four, each logged in the returned action list: (i) a negative edge weight clamps to 0.0, the current decay rule's replay value for that history; (ii) a working status its own terms do not support demotes -- to disputed (from working) when contradictions are carried, else to quarantine -- and no status is ever upgraded; (iii) edges and edge_sources touching a superseded tombstone drop; (iv) duplicate edge entries dedup keeping the minimum weight. Integrity failures refuse rather than repair: a hash that does not match its own state, a version with no repair path (v5 still refused -- the repairs are state repairs at v6, not a version migration), non-finite JSON, and anything the four repairs cannot make exact -- the helper proves its output by rolling it back into a scratch Nursery built from the snapshot's own config, and a rollback refusal there refuses the migration whole. Two verification arms needed no code change: rollback at the parent head already refuses a snapshot carrying a tombstone edge or duplicate edge entries (the shapes are pinned in this joint's tests), and Gemini's 7e close-rival false-reject (margin 0.000051, measured on her patched copy) does not reproduce at the actual head -- the fanfix live-semantics gate demotes that claim live and the demoted snapshot rolls back exact, pinned at her literal geometry. Tests Nursery286 (was 263, +23) provenance90 swarm28 Dot63 resident19 NoHardDrive88.
Dec 21 nhd-hardening joint (NoHardDrive identity + frozen-deletion -- Gemini's secondary breaks, verified repo-live with the real grade_ledger): (1) source ids are canonicalised with the house fold (NFKD, Cf/Mn removed, ø/æ/œ/ß/đ/ł/þ/ð fold, casefold, whitespace collapsed -- the Nursery's _label shape) before the one-witness dedup: "a", "a " and "A" decided as three sources pre-patch and are one now, as are søren/soren and ZWSP variants. (2) Family labels take the same fold, and an empty or whitespace-only family is no family at all: it counted as a supporting family pre-patch (families ('', 'real') decided) and now never counts, and it does not consume its quote or id either, so a real family's later use of the same quote still counts on its own. (3) The frozen instance is closed against deletion as well as assignment: del mind._min_families succeeded pre-patch and left the instance standing but broken (every later decide() raised AttributeError); __delattr__ now raises like __setattr__. The named boundary stands: object.__delattr__ and other in-process introspection can still reach private state, as everywhere in this repo. (4) Gemini's _bounded() bool/str item does NOT reproduce at the parent head and no Nursery code changed: _bounded already refuses bool and non-number values ("must be a number"), -0.0 canonicalises to the legitimate number 0.0, and retrieve()'s threshold arm is already pinned against string and bool in the Nursery tests. Tests NoHardDrive111 (was 88, +23) Nursery286 provenance90 swarm28 Dot63 resident19.
Dec 21 foldfix joint (Claude's blind grade of the migration and nhd-hardening heads, every break house-verified against the repo before fixing): (1) migrate_legacy_snapshot silently re-sorted edges -- the rebuild writes edges in canonical sorted order, so a reversed-edge snapshot migrated with an empty action list on a changed snapshot (claim 2 break, reproduced). The re-sort is now logged as a "resort_edges" action whenever it changes the stored order; it is a bookkeeping line, not a fifth repair, and an empty action list again means the migration changed nothing. (2) A malformed edge endpoint (None beside a normal edge) escaped migrate as a raw TypeError from sorted() (claim 3 caveat, reproduced); malformed endpoints now refuse in the helper's ValueError shape naming "edge endpoints", as rollback does. (3) NoHardDrive's identity fold was not case-symmetric for the Greek iota subscript: "ᾳ" folded to "α" while its uppercase spelling "ΑΙ" folded to "αι", so one source counted as two witnesses (claim 7 break, reproduced; ħ/h and ŧ/t likewise). U+0345 is now rewritten to a full iota before the combining-mark strip, and ħ→h / ŧ→t join the fold map; receipts still keep the original spellings. (4) Margin float-order class (Claude, outside the packet claims): the Nursery's centroid/margin sums now use math.fsum -- exactly rounded, order-independent -- in _centroids, hopfield_margin and rollback's replay margin_veto, the paths live promote and rollback both rely on. Not reproduced on Python 3.12 (its sum() is Neumaier-compensated); the mechanism is real under naive summation and CI runs 3.11 alongside 3.12, so the class is closed by construction and pinned: margin computed in live insertion order and in re-sorted order over a cancellation-heavy vector set is exactly equal, and honest snapshots from both orders roll back exact. Tests Nursery293 (was 286, +7) NoHardDrive118 (was 111, +7) provenance90 swarm28 Dot63 resident19.
