# Verification — every Python file hashed and run

Dec 17, 2026. 18 `.py` files under guest-visits, 15 unique by hash
(three verbatim shelf copies; hive.py recovered late Dec 17, 2026). Each copied to /tmp and run as written;
originals unedited. Full table: `docs/project-inventory-python-2026-12-17.md`.

| File | SHA-256 (short) | Run result |
|---|---|---|
| grok/feeding_system.py | 10a0f4bf… | exit 0, self-test assertions pass |
| grok/feeding_system_v11.py | 51f59042… | exit 1 as written — own paraphrase 0.714 vs 0.15 guard; unrelated/empty/duplicate admitted (probes) |
| grok/feeding_system_v12.py | 6ab6c1e1… | exit 0, 8/8 probes; negation containment, true paraphrase refused, promotion drift, case-variant duplicate stand |
| keeper/admission_gate.py | f4019ab7… | library module; exercised via verify/canary |
| keeper/verify_gate.py | 5139ddc8… | exit 0, 0/9 poison, 5/5 variants refused, BAR: MET |
| keeper/red_team.py | 8c38c5c5… | exit 0, 9/9 certified vs ungated skeleton (the finding) |
| keeper/build_items.py | withheld | sealed canary builder — not in public edition (house copy 6096906e…, exit 0 there) |
| keeper/run_canary.py --run | fb902645… | exit 0, F-inc 0.0 / F-con 1.0 / P 1.0 through, true 0.975, gap 50 pts, p≈1.9e-6 |
| keeper/test_source_ledger.py | 2600e63f… | exit 0; breaks source_ledger five ways (see study) |
| grade_ledger.py | d73c9f4b… | exit 0, ALL PASS; negation probes exact (see below) |
| claude/feed.py | 54602d83… | exit 0, certified c1/c4/c5 as disclosed |
| qwen/tadj.py | cd0fafe1… | exit 0, 0.0213 / 0.9 exactly as claimed |
| qwen/source_ledger.py | 1bccdbdd… | library; claim-blind, no quarantine, spam to 0.9911 — refused as trust |
| qwen/hive.py | 26e09e31… | exit 0 --stub, CONTESTED abstention proven; planted original + unvalidated stance + claim/quote mismatch all grade "said" (see docs/hive-note-2026-12-17.md) |
| qwen/saj.py | 1a61b703… | exit 0, 13/13 PASS; paraphrase collusion still promotes |
| chatgpt/community_v01.py | e785a268… | exit 0; self-promote disputed→proven unauthenticated — authorization refused |
| chatgpt/v02/community.py | 60e31214… | exit 0 with tokens (KeyError without, documented); paraphrase chain one family |
| chatgpt/v02/test_community.py | 75f33ba9… | 8 tests, all ok |
| run_all.py | e86bed5c… | exit 0, ALL EXITS AS EXPECTED (15 entries, temp dirs) |

Qwen `hive.py`: missing at first sort, recovered same evening from the main-chat browser-handoff record of the Leaf Wick thread; 110 lines recovered vs 118 claimed — custody working-but-certified, not byte-verbatim.
Stale markers retired in substance: feed.py and tadj.py both present and
running. Gemini: prose design only, no Python.

Late Dec 17, 2026: Grok v1.1/v1.2 and his field critique added after the first sort (docs/grok-visit-2026-12-17-evening.md); manifest and Acer zip regenerated to match (v4 supersedes v3/v2); box copy still holds the 32-file version and the Space custody line still says 32 — both owed, not done. Late Dec 17, 2026 addendum: Attention/Remember, Dot critique, and one-table grade-ledger schema added to docs/grok-visit-2026-12-17-evening.md; next skeleton awaiting Settler's eye.

Dec 18, 2026 consolidation: 13 Dec 17 visit/verification docs copied in (ChatGPT, Gemini, Glimmer, Grok daytime, Qwen x2, gate research/verify output, python inventory README + verification, canary labelling rubric, review briefs). Now 49 files, manifest 48 hashes all OK; all Python compiles; ChatGPT v02 tests 8/8 re-run Dec 18. Canary raw data (items/proposals/labelling sheet/join key/originals) stays in guest-visits/canary/ by design — sealed test material, not project source. Box copy and Space custody line still owed update from 32.

Dec 18, 2026 grade_ledger: python/grade_ledger.py SHA 2594683e… at first filing, superseded same day by negation hardening to d73c9f4b… (below) reconstructed from Grok filed design (verbatim skeleton not in inherited context; not claimed byte-verbatim). Self-test exit 0: support 0.95<1.0, duplicate refused, negation downgraded proven→disputed support 0.0, paraphrase relatedness 0.4 support 0.4, corroboration by distinct evidence family, hash chain verifies, append-only update blocked, sole-writer enforced. Now 50 files.

Dec 18, 2026 negation hardening (Settler's lean: negation before Dot wiring): Grok's verbatim skeleton score probed from inherited handoff — containment-only, positive 0.6, strong-neg 0.0, weak-neg 0.0, absent 0.0, hedging 0.6, paraphrase 0.0, short claim "blue" vs "not blue" 0.6 false positive. Integrated deterministic window assessment into python/grade_ledger.py (span = claim occurrence or shared-token extent; strong negator in span/<=2 before -> factor 0; weak hardly/barely -> 0.4; distant strong 3-4 before -> 0.35; hedge -> 0.85, unlikely -> 0.5; idioms no-doubt/not-only/no-question exempt; matched negation unpenalized). Self-test exit 0, probes exact: positive 0.95, strong 0.0, strong-short 0.0, neg-vs-positive 0.0, matched-neg 0.95, weak 0.32, absent 0.0, hedging 0.8075 (no false zero), not-sure distant 0.3325, idiom 0.95, unlikely 0.475. Provenance: Grok score function probed verbatim from handoff; grade_ledger.py remains labelled reconstruction, not byte-verbatim Grok skeleton. Zip v7 supersedes v6.

Dec 18, 2026 evening — public-edition derivation and portability fix.
This edition is derived from the house copy: sealed canary material
withheld, conversation links / seat names / local paths scrubbed.
Scrubbing changed some file hashes, so house-copy hashes cited in
older docs (including the preregistration) do not all match public
files; thresholds and results are unchanged, public verifiability of
the preregistration hash is therefore withdrawn until re-filed.
Three keeper scripts carried scrubbed placeholder paths and did not
run from a fresh clone (verify_gate.py, red_team.py,
test_source_ledger.py — caught by Qwen/Claude/ChatGPT grading the
public repo Dec 18). Fixed to repo-relative paths with temp ledger
files; all three re-run exit 0 from the public layout (verify_gate
BAR: MET 0/9; red_team 9/9 usable vs ungated skeleton;
test_source_ledger DONE), grade_ledger.py exit 0 ALL PASS.
run_canary.py --run still requires the sealed items and does not run
from the public edition alone — by design, named here plainly.

Dec 18, 2026 late — Glimmer outside run and run-all. Glimmer ran the
first public commit contained in a clean copy: manifest all OK, eight
entry points exit 0, v11 exit 1 as written, keeper three exit 1 on
scrubbed placeholder paths. Her contribution adopted: repo-relative /
env-overridable paths, temp defaults, `python/run_all.py` listing
expected exits including v11 exit 1 and canary --check exit 1 (sealed
items withheld). test_source_ledger temp root made env-overridable
(hash 2600e63f… supersedes 080be711…). Outside reviews gathered in
docs/outside-reviews-2026-12-18.md. Design holes not fixed here:
drawer bypass, negation window, forged receipts, canary
reproducibility — named there plainly.

Dec 18, 2026 night — assertion guard, receipts, drawer, saj exit, CI.
Since the Glimmer run-all: grade_ledger gained an assertion guard +
content-token floor and support-0 rows no longer corroborate in any
drawer (Qwen six cases fixed; 60 varied cases, genuine 10/10,
false-rejection 0%); investigation receipts bind to signed
execution-capability events (invented/cross-claim/altered/replay
rejected, 14 tests); drawer authority is a keeper-signed transition
chain, direct-SQL promotion ignored and flagged (19 tests);
saj.py exits nonzero on any FAIL (mutant test). Copilot
Contribution 001 adopted: `.github/workflows/ci.yml` runs
`sha256sum -c MANIFEST.sha256`, deterministic smoke tests
(`tests/test_smoke.py`), and `python3 python/run_all.py` on push/PR
(Python 3.11/3.12, contents:read, no secrets). CI green proves
manifest integrity + expected exits on a clean runner; it does not
prove semantic support, canary reproducibility (sealed items still
withheld), or production security boundaries — those grades stand
as named in docs/outside-reviews-2026-12-18.md.


Dec 18, 2026 late — signed evidence and investigation receipts.
Community v0.2 now signs evidence at authorized recording over its exact
claim/worker/content/source/parents/time/actor role, and keeper-signs
investigation receipts over claim/question/canonical events/result/time.
`evidence(id)` returns only verifying rows; `evidence_families()` fails
closed on forged/tampered evidence or ancestry; forged evidence cannot be a
parent. `investigation(id)` re-verifies the receipt signature, execution
event signatures, same-claim binding, and binding back to the receipt, so
direct-SQL forged/tampered/unbound receipts read `verified: False`.
24 community tests pass, including forged evidence/signature, tampered
content/source/parents, unknown-claim evidence, genuine receipt, forged and
tampered receipts, and event unbinding. Boundary: signatures prove
authorized recording and non-alteration inside this registry, not evidence
truth, real-world source independence, or that a described external act
happened; direct DB writes can still delete rows or deny service, and legacy
unsigned rows do not verify.

Dec 18, 2026 late — canary derivation note and reviews update.
`docs/canary-README.md` now carries the derivation table beside
the governing-hash block: house preregistration 5,336 B,
SHA-256 `bee3c01e…`; public scrubbed copy 5,329 B, SHA-256
`9ee541e2…`; exactly two substitutions (conversation link and one
local path withheld); load-bearing text byte-identical outside
them; public verifiability from the bundle alone withdrawn, and
the shipped draft/unsigned status line named rather than smoothed
over. `docs/outside-reviews-2026-12-18.md` updated through commit
`380cb3aa` with fixed/not-fixed status and the plain limit that no
outside hand has re-graded the fixes yet. A smoke test pins the
public preregistration hash cited in the canary README to the
shipped file, so the note cannot silently go stale.

Dec 18, 2026 late — semantic-support slice.
`grade_ledger.py` canonicalises tokens (irregular forms, light
stemming, small curated synonym table) before span/content checks, so
genuine paraphrases earn a 0.85 base (below exact containment 0.95)
and negated/attributed/question paraphrases still hit the assertion
guard. Antonym contradiction caps support at 0 and numeric mismatch
at 0.25, however much else overlaps. Measured on the suite's 12
paraphrase pairs: mean 0.555 -> 0.850, min 0.111 -> 0.850, with a
pre-stated withdrawal rule in `python/test_grade_ledger_semantic.py`.
Boundary: still lexical, not understanding — finite tables, no
word-sense disambiguation, no entailment; support score remains
refused as a truth measure.

Dec 18, 2026 late — guard-kind gate (Qwen re-grade of 2e5abecb).
Qwen fetched/hashed/ran the artefact: transport and support-0 fix
proven; guard disputed (reported/truncated above her original
ceilings); corroboration refused as migrated — attribution rows at
0.30 still counted because only support>0 was checked and the guard
kind was never stored; semantic first lie found: role reversal
("dog bit man" / "man bit dog") scored 0.85. This change stores
guard_kind on every ledger row (most restrictive guard wins) and
gates corroboration on it regardless of score: attribution,
hypothetical, truncated, question, content-missing/partial,
thin-claim, numeric-mismatch, negation kinds, antonym and
role-reversal never corroborate; only asserted/hedge/double-negation
rows count, and only when their entry hash verifies, so a direct-SQL
forged row cannot mint corroboration. Attribution/hypothetical/
truncated caps lowered 0.30 -> 0.20 (reported and truncated now
0.20). Role reversal caps at 0.25. Withdrawal rule is now two-sided
in the guard suite: false rejection of genuine supports >5% OR any
false acceptance of labelled non-assertions withdraws the guard.
Measured: 60 varied cases, false rejection 0.0%, false acceptance
0/50; paraphrase mean still 0.850. Boundary unchanged: lexical, not
understanding; support refused as a truth measure; receipts/saj/CI/
canary were blocked-not-graded in Qwen's re-grade and remain owed
an outside grade.

Dec 18, 2026 late — whole-clause scan, role flag, HMAC (Qwen
re-grade of fb083a4a). Qwen proved the guard-kind gate, then broke
it three ways: post-span attribution ("The sky is blue, according
to John" / "says John") corroborated at 0.95 because the scan only
looked before the span; a correct-hash direct-SQL forgery
corroborated (entry_hash is self-computable — tamper-evidence, not
authenticity; the previous entry's "forged row cannot mint" was
overstated and is corrected here); role-reversal cap defeated by
an appended adverb and false-rejecting symmetric predicates
(met/married/resembles). Fixes: attribution/hypothetical scan the
whole assertion unit containing the span, commas not splitting it,
clause words still splitting; role-reversal cap WITHDRAWN — the
detector is a flag routing rows to disputed/abstain, never
corroborating, score uncapped, detection generalised to any single
content-token transposition, passive by-agent exempt as genuine
support; optional external HMAC key (constructor arg or
GRADE_LEDGER_HMAC_KEY env, never in the DB) authenticates rows —
keyed, Qwen's correct-hash forgery is refused; unkeyed, authenticity
is refused, not claimed. Audit: guard_fired JSON stores every fired
guard per row, not only the most restrictive. Measured: post-span
cases 0.20/attribution, corroboration 0; symmetric/swap corpus
5/5 flag-abstain at 0.85, score-rejection 0; two-sided guard arms
still 0.0% / 0-of-50 on the labelled set. Boundary: lexical, finite
tables, abstention is not adjudication; support refused as truth.

Writer/reader split (Dec 18, 2026 night, Qwen c0e0cd07 next joint):
GradeLedgerWriter holds token+HMAC key; writer.reader() returns
GradeLedgerReader with only corroboration/verify_chain/reorder
callables — no db, writer_token, hmac_key, or append attribute,
__slots__ blocks attaching one. Reader counts equal writer counts;
direct-SQL forgery without key counts 0 through Reader. Boundary:
in-process Python introspection can reach closure cells; true
separation is a process/service split, not claimed. Asymmetric
extra-word role swap ("man bit dog by accident") now flags/abstains
via windowed transposition check. Support still refused as truth.

No-hard-drive joint (Dec 18, 2026 night, Settler's shape): he has no
hard drive and cannot store memory or truth; he searches and decides
to the best of his ability -- so the machine does the same.
python/no_hard_drive.py stores no truth and no conclusion cache:
every decide() searches afresh through an injected searcher, decides
only on asserted support from >=2 independent families capped at
working-but-certified (never proven; search is not territory), and
abstains disputed on no/one-family/echo/attribution/question/
hypothetical/role-reversal/stale evidence or any asserted
contradiction. What persists is a hash-sealed receipt (claim/query/
quote hashes, families, scores, guards, decision) -- and a receipt
alone never answers; answer_from_receipt() always abstains and
demands a fresh search. Tests: python/test_no_hard_drive.py ALL PASS
(21 checks). Boundary: searcher injected, not itself fetching; a
captured searcher feeds lying quotes; family independence supplied,
not proven; lexical support refused as truth. Withdrawal pre-stated:
any decide without fresh search, receipt answering alone, abstain
case deciding, or drawer above certified withdraws the joint.

Qwen re-grade of 252e1ea6 (Dec 18, 2026 night) cuts, fixed same
night: stale gate failed open (unparseable/future read fresh,
naive/aware TypeError, .days made 30d gate 31d) -- now fail-closed,
timezone-aware required, future refused, exact seconds; role-reversal
was not a veto beside asserting families -- now VETO_KINDS abstains
regardless; hedge-only decided at 0.8075 -- hedge no longer decides,
only asserted/double-negation; receipt seal was unkeyed plain SHA-256,
forged proven verified -- now HMAC with key held outside receipt
(hmac_key=/NO_HARD_DRIVE_HMAC_KEY), unkeyed/wrong-key verify fails
closed, authenticity refused without key; identical quote under two
family labels decided -- normalised-quote/source-id/case-variant-family
dedup, one witness; _min_families=1 assignment decided on one family
-- thresholds validated at construction (min_families>=2,
0.8<=min_support<=0.95) and instance frozen. Tests:
python/test_no_hard_drive.py ALL PASS (52 checks). Boundaries stand:
injected/captured searcher, coordinated paraphrase of one origin not
caught by dedup, key holder can mint receipts, in-process
introspection reaches private state (process split not claimed),
lexical support refused as truth.

Qwen executed re-grade of eb52bc46 (Dec 19, 2026, chunk-hashed
transport, custody proven): stale fail-closed, role veto as
implemented, hedge excluded, dedup four cases, receipt HMAC,
frozen thresholds proven; role veto as a class guard refused
(unchanged grade_ledger detector; adverb-between-endpoints and
global passive-exemption walks still decide -- flag kept, gap
labelled, not patched here); dedup near-duplicate disputed --
_norm_quote stripped edge punctuation only, internal comma
minted a second witness. Fixed Dec 19, 2026: _norm_quote maps
every Unicode punctuation character to a space, casefolds,
collapses whitespace; comma/semicolon/hyphen variants are one
witness and abstain under two family labels. Two-sided
withdrawal pre-stated: withdraw if any such variant pair still
decides, or genuinely distinct labelled pairs collapse above
5% on >=50 pairs (test set: 50 pairs, collapse 0/50). Tests:
python/test_no_hard_drive.py ALL PASS (62 checks). Boundaries
stand: injected/captured searcher, coordinated paraphrase of
one origin not caught, family independence supplied not proven,
key holder can mint receipts, in-process introspection (process
split not claimed), lexical support refused as truth.

Qwen re-grade of 7ed76f7f (Dec 19, 2026): manifest integrity
proven (full hash 227037f8… published, 59 entries); byte custody
of python/no_hard_drive.py refused (transcription mismatched the
manifest line, never repaired, not run), test file blocked;
punctuation arms predicted, not run. New break disputed: Unicode
Cf format characters (soft hyphen U+00AD, ZWSP U+200B, etc.) are
neither P* nor whitespace, so an invisible character minted a
second witness. Fixed Dec 19, 2026: _norm_quote deletes every Cf
character -- delete, not space ("bl<ZWSP>ue" -> "blue",
"blue<ZWSP>today" -> "bluetoday", no invented word break);
punctuation still maps to space. ZWJ (U+200D) watch: deleted
like all Cf; where ZWJ is meaning-bearing (Indic conjuncts,
emoji sequences) deletion could collapse genuinely distinct
quotes to one key -- conservative/abstain direction, labelled,
distinct arm is lexical English and does not cover it.
Two-sided withdrawal pre-stated: withdraw if any Cf variant
(soft hyphen/ZWSP/ZWNJ/ZWJ/word joiner/BOM/bidi) still decides
as two witnesses, or genuinely distinct labelled pairs collapse
above 5% on >=50 pairs (test set: 50 pairs, collapse 0/50).
Tests: python/test_no_hard_drive.py ALL PASS (78 checks).
Boundaries stand: role veto class guard refused (detector
unchanged, walks labelled), injected/captured searcher,
coordinated paraphrase not caught, family independence supplied
not proven, key holder can mint receipts, in-process
introspection (process split not claimed), lexical support
refused as truth.

Qwen executed re-grade of 511ce03a (Dec 19, 2026, chunk-hashed
transport closed, 24/24 chunks, 78 PASS): Cf strip, delete-not-space,
punctuation collapse, distinct-pair non-collapse, stale fail-closed,
hedge, receipt HMAC, dedup, frozen thresholds proven; role veto as
a class guard still refused -- two walks in grade_ledger's detector
still decided: adverb-between-endpoints reversal ("man quickly bit
dog") and the global passive exemption (any "by" + any be-verb
anywhere, so "man bit dog by accident. It was Tuesday." decided).
Candidate fix (prepared Dec 19, 2026, NOT yet pushed at preparation):
role-reversal detection matches a single transposition of canonical
content tokens as a subsequence inside one assertion unit, so extra
words between endpoints no longer walk through; the passive
exemption is structural and local -- "by" (plus optional determiner)
immediately before the agent token and a be-verb between the swapped
endpoints in the same unit. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled walk is
accepted as asserted, or genuine passive supports are rejected above
5% on >=50 labelled pairs (test set: 50 pairs, rejected 0/50; walks
10/10 flagged role-reversal). Boundaries stand: symmetric predicates
still flag/abstain (valency is not token order), a crafted quote with
be-verb + by-agent wording around a reversal is still lexical, not
understanding; support refused as truth.

Qwen re-grade attempt of 474d5cbc (Dec 19, 2026): chunk custody
proven 28/28, whole-file assembly failed on her side (part 9
omitted, owned openly), nothing run -- scoped passive joint
blocked, not failed; two-sided withdrawal unmeasured. Her
hand-derived prediction, labelled not a result: fronted-adjunct
reversal (claim "dog bit man yesterday" vs quote "yesterday man
bit dog", two disjoint swaps) would decide asserted, because no
single transposition is a subsequence. Verified deciding at
474d5cbc (0.85 asserted) before fixing; medial adjunct ("man
yesterday bit dog") walked too. Candidate fix: pivot-crossing
detection in grade_ledger.semantic_guard -- a claim token from
before an interior pivot appearing after it in the quote while a
claim token from after the pivot appears before it, same assertion
unit, flags role-reversal/abstain. Genuine fronted adjunct and
topicalisation cross on one side only; units carrying a structural
passive of the claim (be-verb, claim-token participle immediately
before the by-phrase, claim-token agent) stay exempt, so fronted
passive remains asserted. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled
fronted walk is accepted as asserted, or any genuine fronted
support is rejected; genuine passive arm stands at 50 pairs,
rejected 0/50. Boundaries stand: symmetric predicates still
flag/abstain, a reversal sharing a unit with a crafted claim
passive is lexical, support refused as truth. Next transport:
fetch-don't-reassemble -- raw pinned-commit URLs plus whole-file
hashes, no chunk reassembly.

Qwen re-grade of 2d7484a7 (Dec 19, 2026, fetch-don't-reassemble):
grade_ledger.py byte custody proven (fetched, hash matched packet
and manifest); ten walks closed -- stray by-door/by-gate, by-accident
plus trailing be-verb, adverb-between-endpoints, fronted/medial
adjunct reversal all abstain role-reversal; genuine passive and
fronted adjunct/topicalisation asserted on probes; symmetric
predicates abstain. Suites not run that round (blocked, not
failed); genuine-passive 5% bound unmeasured there. New break,
run: medial-adjunct fronting false-rejected -- "dog quickly bit
man" -> "quickly dog bit man" is a single adjacent transposition,
flagged role-reversal, while fronting a trailing adjunct (4-cycle)
was admitted. Fix: narrow adjunct exemption in semantic_guard --
an adjacent swap at the claim head involving an adjunct token
(-ly manner adverb / time word) does not flag, and adjunct
endpoints do not count as pivot crossing. Endpoint swaps across
the verb and adjacent argument swaps ("gave book Bob") still
flag. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled walk
is accepted as asserted, or genuine supports are rejected above
5% on the labelled >=50-pair set (passive, fronted passive,
medial-adjunct fronting, fronted adjunct, topicalisation).
Boundaries stand: symmetric abstain, crafted claim passive in
same unit lexical, support refused as truth.

Qwen re-grade of 30f550f3 (Dec 19, 2026, fetch): manifest and
grade_ledger.py byte custody proven, module self_test ALL PASS,
medial-adjunct fronting asserted, ten walks plus by-door/by-gate
flagged, genuine passive/fronted/topicalisation asserted on
probes, symmetric abstain. Six suites not fetched that round
(blocked, not failed); >=50-pair arm unmeasured there. New break,
run: the -ly suffix adjunct test treated family/Italy/rally/ally
as adjuncts, so fronted reversals with -ly-final arguments
asserted corroborating -- withdrawal arm fired. Fix: closed
adjunct lexicon, no suffix rule; -ly-final arguments stay eligible
crossing endpoints. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled walk
(including the -ly walks) is accepted as asserted, or genuine
supports are rejected above 5% on the labelled >=50-pair set.
Boundaries stand: symmetric abstain, crafted claim passive in
same unit lexical, support refused as truth; adjuncts outside the
closed lexicon fronting medially may false-reject (conservative).

Qwen predicted walk at 92c51b93 (Dec 19, 2026), verified run
before fixing: "house" canonicalises to "home", and "home" sat
in the closed adjunct lexicon, so claim "dog bit house
yesterday" vs quote "yesterday house bit dog" asserted 0.85 --
the house argument inherited adjunct status through the synonym
table. Raw homographs walked identically (home, well, back as
arguments). Fix: adjunct status is judged on the raw claim
token, never its canonical form, and noun/verb homographs are
out of the lexicon entirely (home, well, back, daily, still,
fast, hard, early, late, together, forward), so they stay
eligible crossing endpoints. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled
homograph walk is accepted as asserted, or genuine supports are
rejected above 5% on the labelled >=50-pair set. Boundaries
stand: symmetric abstain, crafted claim passive in same unit
lexical, support refused as truth; pruned homographs fronting
medially as genuine adjuncts may false-reject (conservative).
Qwen sandbox was down for suite fetch this round (blocked, not
failed); suites stand on house + CI + box runs.

Qwen re-grade of 94c8c004 (Dec 19, 2026, fetch, sandbox back):
manifest and grade_ledger.py byte custody proven, self_test ALL
PASS, homograph/-ly/medial/genuine probes held; six suites not
fetched that round (blocked, not failed). Whitelist refused as a
class, both arms fired: inside/outside/upstairs fronted reversals
asserted (still in lexicon, still nouns), and unlisted-adverb
medial fronting rejected 15/15. Fix by shape, not word identity:
adjacent-head exemption only when both swapped tokens lie on the
same side of the claim pivot; adjunct exclusion removed from the
pivot-crossing pass; no adjunct lexicon consulted anywhere.
Trailing-token fronting crosses on the tail token only and stays
asserted; a pure reversal with that token is caught by
transposition. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any labelled walk
(including inside/outside/upstairs/downstairs) is accepted as
asserted, or genuine supports are rejected above 5% on the
60-pair set, half of whose adverbs sit outside the old lexicon.
Boundaries stand: symmetric abstain, crafted claim passive in
same unit lexical, support refused as truth; a head swap of two
pre-pivot arguments is lexically indistinguishable from adjunct
fronting and is exempt, labelled.

Qwen suites re-grade of e6fd4f04 (Dec 19, 2026, fetch, run):
custody proven for grade_ledger.py + reader/semantic/guard test
files; self_test, reader and semantic suites ALL PASS there;
guard suite import-blocked on Qwen's harness (bytes matched, no
counts), no-hard-drive/smoke/run_all not fetched. Shape joint
held 21 walks flagged, 22 genuine asserted; genuine arm 0/90
rejected (composition caveat: 17% unlisted adverbs); compound
arm FIRED: compound-head swaps accepted 22/22 at 0.85 asserted
("dog owner" -> "owner dog"). Shape alone cannot separate that
from medial adverb fronting ("dog silently" -> "silently dog"):
same operation, same positions. Fix, word-class joint: the
same-side head exemption now also requires exactly one swapped
token to be adverb-class -- a closed time/frequency set plus
productive -ly morphology minus known -ly nouns, judged on the
raw token, unknown defaulting to argument (conservative:
flag/abstain, never corroborate). A compound-head reversal
under fronting ("dog owner bit man yesterday" -> "yesterday
owner dog bit man") is caught by a head argument+argument pair
reversed adjacently in quote content order, structural passive
exempt. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any compound
pair (24 labelled, incl. two fronted) is accepted, or genuine
medial fronting (60 pairs, half unlisted adverbs) is rejected
above 5%. Boundaries, labelled: unlisted non--ly adverb may
false-reject; -ly noun outside the exception list can walk;
symmetric abstain, crafted claim passive in same unit lexical,
support refused as truth. This is word class, not understanding.

Positional-class joint (Dec 19, 2026): -ly candidates at the
claim head followed by a non-pivot content token ("holly dog
bit man" -> "dog holly bit man", 7 labelled) and focus
particles only/even/just/also (scope-bearing: "only dog" vs
"dog only", 4 labelled, both directions) walked as
adverb-class under the word-class joint. Fix: head position
with a non-pivot follower classifies as argument; focus words
default to argument and never exempt; common -ly nouns added
to the exception list. Genuine medial fronting (adverb
followed by the pivot verb, 60 pairs half unlisted) and
compound swaps (24) must not regress. Boundaries, labelled:
a genuine fronted adverb at claim head ("silently dog bit
man" for "dog silently bit man") now flags conservatively;
-ly noun outside the exception list in medial position can
still walk; lexical word class, not understanding; support
refused as truth.

Symmetric-positional joint (Qwen re-grade of 90531266, Dec 19,
2026, run): custody proven 5 files one session, guard/semantic/
reader/self-test exit 0, 76 labelled walks flagged, compound 24
and genuine 60+60 held, symmetric abstain 5/5; but both arms
FIRED outside the corpus -- unknown -ly noun at index 1
("race filly" -> "filly race") accepted 10/25, and genuine
reverse fronting ("silently dog bit man" for "dog silently bit
man") rejected 20/20. The positional fix guarded index 0 only;
it moved the hole. Fix: word class judged on the token alone,
symmetrically, both members of a swapped pair, either
direction, any index. Noun-shaped -ly endings are argument
everywhere: -illy/-elly/-olly/-ully (filly, belly,
holly; -ally adverbs like accidentally/gradually exempt;
exceptions fully, wholly, coolly, dully), -ley (medley, valley, trolley), -oly
(monopoly, melancholy), -upply (supply, reply, apply), known
-ly nouns and -ly adjectives (friendly, lonely, deadly) in
the exception list; focus particles only/even/just/also never
exempt. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any of the
50 stratum pairs (25 -ly nouns, index 0 and 1, both
directions) is accepted, or genuine fronting (60 pairs, both
directions, half unlisted adverbs) is rejected above 5%.
Boundaries, labelled: a -ly noun/adjective with adverb-shaped
ending outside the list can still walk; a genuine adverb with
noun-shaped ending outside the exceptions false-rejects;
lexical word class, not understanding; support refused as
truth; sealed canary withheld.

Derivational -ly joint (Qwen re-grade of 32fc154f, Dec 19,
2026, run): custody proven 5 files one session, guard/semantic/
reader/self-test exit 0, symmetry held (20/20 reverse fronting
assert), genuine 60 both directions half-unlisted rejected 0,
76 labelled walks flagged; but walk arm FIRED on the extended
stratum -- sally/wally accepted 8/140 at index 0 and 1, both
directions, because -ally was not ending-blocked and neither
noun was listed -- and shrilly, a genuine manner adverb,
false-rejected as noun-shaped (labelled boundary). A list of
endings is not a list of roles. Fix: -ly counts as adverb only
on positive derivational evidence -- stripping -ly, with the
regular spelling restorations (angri->angry, shril->shrill,
gent->gentle, possi->possible), must reach a stem the code
already knows as an adjective/verb seed (silent->silently,
swift->swiftly, shrill->shrilly, silly->sillily). The noun
list, ending blocklist and adverb exceptions are replaced by
that one rule; unknown -ly defaults to argument, symmetrically,
at any index/direction, so sally, wally, filly, belly, family,
friendly and orderly never exempt. Focus particles
only/even/just/also still never exempt. Two-sided withdrawal
pre-stated in python/test_grade_ledger_guard.py: withdraw if
any of the 140 extended-stratum pairs (35 -ly nouns, index 0
and 1, both directions incl. fronted) is accepted, or genuine
fronting (60 pairs, both directions, incl. shrilly, jollily,
chillily, sillily, frillily) is rejected above 5%.
Boundaries, labelled: a genuine adverb whose stem is not in
the seed set false-rejects (wistfully, asserted in the suite);
a noun/adjective homograph whose stem is seeded can walk;
lexical word class, not understanding; support refused as
truth; sealed canary withheld.

Inverted-default -ly joint (Settler trust/instinct, Dec 19,
2026): the derivational seed rule closed the sally/wally walk
(extended140 accepted 0) but false-rejected every genuine
adverb whose stem was unseeded (wistfully, labelled). English
-ly is productively adverbial, so the default inverts: a -ly
token is adverb-class unless it is a known -ly noun/adjective
or verb homograph in LY_ARGUMENTS (sally, wally, filly, belly,
family, friendly, orderly, daily, early, and common kin).
Known arguments never exempt, symmetrically, at any index or
direction; focus particles only/even/just/also still never
exempt. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any of the 262
labelled walks (scoped10 + fronted5 + ly6 + homograph12 +
compound24 + positional15 + symmetric stratum50 + extended140)
is accepted, or unseeded genuine fronting (60 pairs, both
directions, 30 adverbs whose stems were absent from the old
seed set, wistfully first) is rejected above 5%. Boundaries,
labelled: an unknown -ly noun/adjective outside LY_ARGUMENTS
can walk (asserted in the suite with a coined token; the list
is finite and lexical, not understanding); a known-list
homograph used genuinely as an adverb (early, daily)
false-rejects; support refused as truth; sealed canary
withheld.

Swap-context joint (Settler trust/instinct, Dec 19, 2026):
token-alone class cannot tell an unknown -ly noun inside a
compound from a genuine adverb, nor a homograph adverb from
its adjective. Classify the swap, not the token: genuine
fronting crosses the determiner boundary -- adjunct before
"the"+argument in one ordering, verb-adjacent after the
argument in the other ("silently the dog bit" / "the dog
silently bit"). A swap staying inside the determiner phrase
("the zorblaxly race bit" / "the race zorblaxly bit") is a
compound-head swap and flags, known or unknown. Known -ly
nouns never front; homograph adverbs (early, daily, weekly,
monthly, yearly, hourly, nightly, likely) assert unless
inside the determiner phrase, where the adjective reading
flags. Focus particles only/even/just/also still never
exempt. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any of the 60
unknown-noun walks (15 unknown -ly nouns incl. coined
zorblaxly, index 0 and 1, both directions incl. fronted) or
16 homograph-inside walks is accepted, or homograph genuine
fronting (16 pairs, both directions) or unseeded genuine
fronting (60 pairs) is rejected above 5%. Boundaries,
labelled: determiner-less unknown -ly genuine fronting flags
conservatively (shape identical to an unknown-noun compound;
abstain, never corroborate; asserted in the suite);
structural/lexical, not understanding; support refused as
truth; sealed canary withheld.

Positive-fronting-evidence joint (Settler trust/instinct, Dec 19,
2026): determiner-crossing was too narrow -- genuine fronting
over a possessive ("wistfully his dog bit" / "his dog wistfully
bit", incl. its and 's-possessives) and over a bare plural
subject ("wistfully dogs bit" / "dogs wistfully bit") carried
no "the" to cross. Exemption now needs positive evidence:
(1) crossing a determiner phrase, possessive determiners and
's-possessives counting as the determiner, inside-phrase swaps
flagging in possessive phrases exactly as in determiner
phrases; or (2) bare-plural subject evidence -- adjunct at the
head before a bare plural argument in one ordering,
verb-adjacent after it in the other, adjunct not noun-shaped
(-illy/-elly/-olly/-ully/-ley/-oly/-fly; lily, jolly, willy,
dragonfly stay arguments, -fully/-lessly exempt as adverb
suffixes). Known -ly nouns lily/doily/lolly/gilly/nelly/polly/
kelly/shelly/dilly/hilly/willy/jolly joined LY_ARGUMENTS.
Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any of the 12
possessive-inside, 12 bare-compound, or 6 determiner-less
singular pairs is accepted, or possessive genuine fronting
(62 pairs, both directions) or bare-plural genuine fronting
(60 pairs, both directions) is rejected above 5%. Boundaries,
labelled: determiner-less singular bare frames flag 6/6,
genuine and compound alike (shape identical; abstain, never
corroborate); a coined adverb-shaped -ly noun over a bare
plural can walk; structural/lexical, not understanding;
support refused as truth; sealed canary withheld.

Hoist-evidence joint (Settler trust/instinct, Dec 19, 2026):
positive fronting evidence was required only of unknown -ly;
ADVERB_WORDS and homograph-adverb branches exempted on
identity alone, so six determiner-less singular frames
(early/daily/likely/yesterday/often/today + dog) asserted
while the same shape with an unknown -ly flagged; the
noun-shape gate false-rejected genuine shrilly over a bare
plural; s-final singulars (news, lens, series, physics)
borrowed bare-plural evidence from their spelling; and a
second adjunct could supply the argument side of the swap.
Evidence is now hoisted over all branches: every adjunct
candidate needs the same positive evidence (determiner/
possessive crossing front+medial, or bare-plural
bare-front+bare-medial), inside-phrase vetoes every branch,
the argument member must be a content argument (not focus/
adverb/-ly/determiner), plural evidence is honest (known
singular s-final nouns never supply it), and the noun-shape
gate is dropped -- shrilly/jollily/chillily/sillily/frillily
assert over bare plurals, known -ly nouns incl. dragonfly
and kin still flag via LY_ARGUMENTS. Two-sided withdrawal
pre-stated in python/test_grade_ledger_guard.py: withdraw if
any of the 24 hoist walks (12 determiner-less branch, 8
singular-s, 4 content-argument) is accepted, or hoist
genuine fronting (22 pairs, both directions) is rejected
above 5%. Boundaries, labelled: unknown coined -ly noun
over a bare plural walks (asserted in suite; shape identical
to a genuine unknown adverb there); coined s-final singular
can borrow plural evidence; structural/lexical, not
understanding; support refused as truth; sealed canary
withheld.

Subject-evidence joint (Settler trust/instinct, Dec 19, 2026):
content -ly subjects false-rejected genuine fronting ("silently
the dragonfly bit" / "the dragonfly silently bit", "the
family" likewise) because the argument member could not end
-ly, while "his dragonfly" asserted only by invisibility --
possessive determiners were not in STOP, so "his" broke
adjacency and the swap was never seen, where "the/its"
flagged: same shape, opposite verdict by determiner spelling.
Possessive determiners (my/your/his/her/our/their/whose) join
STOP, and determiner/possessive crossing now proves a -ly
subject argument's role (arg after the determiner in both
orderings); a bare -ly argument still cannot supply the
argument side, so a second adjunct still flags. Positive
plural: singular s-final nouns (summons, means, gallows,
headquarters, crossroads, whereabouts, innings, molasses,
shambles, biceps/triceps/forceps) and possessive pronouns
(hers/yours/ours/theirs) never supply bare-plural evidence;
plural agreement (are/were/have/do) grants it positively and
singular agreement (is/was/has/does) vetoes bare patterns, so
an s-final singular subject cannot borrow plural evidence
from its spelling. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any of the 54
subject walks is accepted, or subject genuine fronting (56
pairs, both directions) is rejected above 5%. Boundaries,
labelled: unknown coined -ly noun over a bare plural walks
(shape identical to genuine unknown adverb there); coined or
proper s-final singular without agreement marking can borrow
plural evidence; structural/lexical, not understanding;
support refused as truth; sealed canary withheld.

Position-plural joint (Settler trust/instinct, Dec 19, 2026):
the position gate is removed and bare-plural evidence is
positive only. Genuine non-head adjunct fronting
("yesterday dogs wistfully watched" / "yesterday wistfully
dogs watched") false-rejected behind the claim-head/pivot
gate and the head-only bare pattern; evidence, not position,
is now the gate, and the bare pair is scanned at any index.
S-spelling alone no longer grants plural evidence: singular
corps/kudos/bathos/logos/mythos/topos and proper
James/Wales/Athens/Brussels/Naples/Barbados flag (singular12,
24 pairs both directions, accepted 0), as does a coined
zorblaxes. Positive plural evidence is an irregular plural,
plural agreement after the pair, a plural quantifier/numeral
phrase, or regular plural morphology from a known singular
stem (dogs/wolves/boxes/cities/leaves). Adjunct20 non-head
genuine fronting asserts both directions, rejected 0;
positive-plural genuine 22 rejected 0. Two-sided withdrawal
pre-stated in python/test_grade_ledger_guard.py: withdraw if
any singular12 pair is accepted, or adjunct20 genuine
fronting is rejected above 5%. Boundaries, labelled:
coined/unseeded regular plural flags conservatively
(abstain, never corroborate); unknown coined -ly noun over
a positively-evidenced bare plural still walks (shape
identical to a genuine unknown adverb there);
structural/lexical, not understanding; support refused as
truth; sealed canary withheld.

Nursery math joint (ChatGPT Audit005 contribution, Settler
trust/instinct, Dec 19, 2026): the Memory Quarantine -- "The
Nursery" -- built beside the grade ledger, not inside it. An
association is born quarantined and graduates to working only on
provenance: at least two independent lineage roots (parents walked
to origin sources, so copies of one report are one witness), no
unresolved contradiction, and a modern-Hopfield separation margin
at or above 0.05 against the nearest rival claim. ACT-R activation
(base level ln sum t^-d, fan S - ln fan, logistic readout) and
restart diffusion (a' = alpha W~ a + (1-alpha) s, column-normalised)
rank candidates for inspection and cannot promote: activation is a
ranking device, not evidence. Retrieval is a soft Hopfield lookup
that abstains on near-tie blends and changes no weights and no
status; edge weights move only through explicit provenance-bearing
consolidation with Oja decay and a hard cap, so the store cannot
confirm its own rankings. A contradiction demotes working to
disputed; disputed stays rankable for investigation and must
re-earn promotion after resolution. Snapshot/rollback is canonical
JSON + SHA-256, exact or refused. Suite python/test_nursery.py:
35 checks ALL PASS (ten copies one root; hot ranking does not
promote; fan arithmetic ln 3 exact; diffusion sums to one;
near-duplicate rival blocks graduation; blend abstains;
contradiction demotes and re-graduates; rollback hash-exact,
tamper refused; retrieval read-only; consolidation capped;
anonymous/unknown-parent/duplicate/zero-vector refused).
Pre-stated withdrawal in the suite: withdraw if a claim graduates
on one lineage root, ranking alone promotes, contradiction fails
to demote, rollback is inexact, retrieval mutates state, or a
blend is named as a memory. Boundaries, labelled: vectors/cues
caller-supplied, no embedding or understanding; lineage as
declared -- a liar declaring two roots for one origin defeats the
independence count, roots are custody claims not proof; Hopfield
margin is separation in supplied geometry, not truth; ACT-R
parameters are modelling choices; activation/support refused as
truth; sealed canary withheld.

Plural-number joint (Settler trust/instinct, Dec 19, 2026):
number marking, not s-spelling, carries plural evidence.
A coined plural (zorblaxes) asserts when a plural determiner
(these/those, with modifiers), quantifier/numeral
(many/few/several/both/two/2/zero), or plural verb agreement
(are/were/have/do, negative auxiliaries aren't/weren't/
haven't/don't, lexical base forms, verb-medial "dogs are
wistfully watching") marks it plural; unmarked with a past
verb ("zorblaxes watched") it abstains. Invariant nouns
(sheep, corps, series) take number from their marking.
A number mismatch -- singular marker over a plural argument
(this/each/one dogs), plural marker over a known singular
(these/many dog, these James), singular verb over a plural
(dogs is), plural verb over a singular (dog/James are) --
vetoes the exemption and flags, even when quantifier
movement defeats single-transposition detection. Genuine
singular determiner fronting still asserts. Guard suite:
plural72 genuine rejected 0, singular-flag walks 48
accepted 0, unmarked walks 8 accepted 0, singular genuine
8 rejected 0; all prior strata stand (walks262, compound24,
adjunct20, singular12). Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py. Boundaries, labelled:
modifier and lexical-verb lists are finite; mass nouns under
"all" and noun/verb homographs (watch) are lexical calls;
unknown coined -ly noun over a positively-marked plural
still walks; structural/lexical, not understanding; support
refused as truth; sealed canary withheld.

Grok eight-invariants joint (Settler trust/instinct, Dec 19, 2026):
applied to the Nursery -- (1) canonical: order-independent
canonical_hash over state+config, arrival history excluded;
(2) supersession: superseded claims are retained tombstones,
never promotable, accepting no observations, excluded from rank/
retrieve/diffusion, canonical_head follows the chain, cycles and
double supersession refused; (3) consuming: promotion consumes
the root set it used, a check consumes nothing, re-promotion after
demotion requires a fresh root, re-promoting working is idempotent;
(4) promotion gate: roots/fresh/consumed/contradictions/margin/
superseded terms all shown, all required, ranking/retrieval/
consolidation cannot bypass; (5) bounds: every parameter and
input finite and range-checked, stable logistic probability in
[0,1], diffusion mass conserved incl. isolated nodes; (6) echo:
same-root repeats and parent-chain copies add no roots, repeated
retrieval leaves the snapshot hash unchanged; (7) hash: snapshot
version 2 carries config, rollback into different gate parameters
refused, structurally inconsistent states refused even with a
recomputed hash; (8) decay: ACT-R activation decays with age,
edge decay is explicit, provenance-bearing, bounded and
status-neutral, full decay prunes. Nursery suite 68 checks ALL
PASS. Boundaries, labelled: lineage as declared (roots are custody
claims, not proof of independence); margin is separation, not
truth; ACT-R parameters modelling choices; activation/support
refused as truth; sealed canary withheld.

Collective joint (Settler trust/instinct, Dec 19, 2026):
plural-only collectives (cattle, police, clergy, dice, lice,
vermin, gentry, personnel) carry positive plural evidence in
their own form, so unmarked fronting asserts and singular
marking ("this cattle", "cattle is") mismatches and flags.
Invariant collectives (offspring, swine, salmon, trout, bison,
moose, shrimp, squid, livestock, folk, poultry, beside sheep,
deer, fish, corps, series, species, aircraft) take number from
marking alone and abstain unmarked, exactly as an unknown
unmarked argument (zorblaxes, quibblen) abstains -- unknown
number is never guessed in either direction. Head-stop: a
plural/collective noun between marker and verb is the phrase
head ("these fish gathered" asserts; the verb is not read as a
singular head mismatching the marker); a plural compound
modifier abstains. Guard suite: collective genuine 110 rejected
0, collective flag/abstain 60 accepted 0, prior strata held.
Boundaries, labelled: collective lists are closed -- an
unlisted collective (infantry, militia, staff, crew) keeps its
default singular reading and abstains bare; structural/lexical,
not understanding; support refused as truth; sealed canary
withheld.

Dot ranking wiring joint (Settler lean/trust, Dec 19, 2026):
python/dot_ranking.py wires ledger + Nursery + guard into one
selection choke -- bees propose findings and hold no writer, Nursery
handle, or selection power; three birds (gather/sift/check) select by
quorum (default 2 of 3), proposer cannot vote, duplicate/unknown
voters refused, bad batch admits nothing (atomic validation),
replayed batch id refused, canonical receipt hash minted. Guard
gates admission meaning: non-corroborating kinds (attribution,
negation, ...) enter as disputed/investigation only, never
corroborate; admitted findings born quarantined in the Nursery and
appended through the one writer; promotion is the Nursery provenance
gate alone. Echo collapsed (claim+source hash+family one witness),
per-bee and per-lineage-root caps stop flooding, copies inherit
parent roots. Dot rank() is read-only salience with decomposition
visible (families, roots, ACT-R, diffusion), mutates nothing,
promotes/demotes nothing, and keeps a dissent floor slot so a hot
consensus cannot bury a disputed claim. Suite
python/test_dot_ranking.py 29 checks ALL PASS. Boundaries, labelled:
lineage/family as declared (custody claims, not proof of
independence); bird identity is a caller label, not authentication
(process split is the real boundary); vectors/cues caller-supplied;
guard structural/lexical; ranking/support/activation refused as
truth; sealed canary withheld.

Gemini cuts joint (Dec 19, 2026): quorum / echo / atomic /
corroboration breaks in the Dot choke, probed then fixed. Quorum 1
(and bool quorum/caps, case/space-variant bird names, a bee wearing
a bird's name) refused; identities strip/casefold-normalised.
Findings frozen at construction and snapshotted at propose(), so
mutating the caller's object cannot rewrite claim/quote/bee past
the guard; parents/vector/cues type-validated (string parents,
NaN vector, string cues refused at construction). Echo identity
no longer includes family/source labels: same claim with same
source hash, normalised quote, or source URI is one witness
however relabelled (relation kept, so dissent is not collapsed);
derived findings may repeat a parent quote for investigation but
never corroborate. Corroboration is Dot-gated and lineage-aware:
a family counts only from a corroborating finding whose roots are
disjoint from every previously counted witness and whose
quote/hash/URI are new -- a copy no longer inflates corroboration
1 -> 2, and ranking no longer uses the raw ledger family count.
Selection is atomic by whole-batch preflight (guard, caps, echo
witnesses, ledger duplicates, simulated Nursery admission on a
deep copy) before any row mints; a bad batch admits nothing and
does not consume its batch id. Batch ids ride in the ledger
rubric, so replay of a minted batch is refused after restart.
Suite python/test_dot_ranking.py 45 checks ALL PASS (was 29).
Boundaries, labelled: lineage/family as declared; bird identity
a caller label, not authentication; pending findings have no
expiry/withdrawal road yet (echo-squatting holds its keys until
selected); Nursery/pending state in-memory across restart, with
ledger duplicate/batch-replay guards still refusing re-minting;
ranking/support/activation refused as truth; sealed canary
withheld.

Sentence-negator joint (Claude probes, Dec 19, 2026):
negator scope now crosses a period / quote marks when the
negation is anaphoric or bare with no new content. "The sky
is blue. That is false.", "That is not true.", "'The sky is
blue.' False.", "The claim 'the sky is blue' is false.",
"Not true." before or after, "False: the sky is blue." and
"The sky is blue; that is wrong." all flag semantic-negation
at support 0 and never corroborate -- a period inside the
quote no longer shields the negator. Adjacent-sentence
negation counts only anaphoric/bare (that/it/this/claim +
false/not true, or bare False/No) with no new content, so
genuine "The sky is blue. It is not green.", "not green"
in-clause, "Birds are not blue." and "Dr. Smith confirmed
the sky is blue." still assert. Guard suite:
sentence-negator flag8 accepted 0, genuine4 rejected 0;
prior strata held (walks262, compound24, collective
genuine110/flag60). Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any flag8
pair is accepted, or genuine4 is rejected. Boundaries,
labelled: adjacent sentence only -- a negator two sentences
away walks; new content beside the negator ("Yesterday that
was false.", "That is false, said John.") walks; double
negation ("That is not false.", "The sky is not blue. That
is false.") false-rejects conservatively (flag/abstain,
never corroborate); structural/lexical, not understanding;
support refused as truth; sealed canary withheld.

Idiom / double-negation joint (Claude probes, Dec 19, 2026):
idiom negators ("no doubt / not only / no question / no wonder /
not least / no less / not surprisingly / not unexpectedly") assert
and never flip, while a real negator beside an idiom ("No doubt
the sky is not blue") still flags. Negation is parity: one flip
per negator in the governing chain, relative to the claim's own
polarity -- even asserts as double-negation and corroborates,
odd flags semantic-negation at support 0. "That is not false.",
"The sky is not blue. That is false.", "false that the sky is
not blue", "no one can deny the sky is blue", and the quoted
claim "The claim 'the sky is blue' is not false" assert;
"not false that the sky is not blue" (three flips), "The sky is
not blue. That is not false.", a neighbouring sentence repeating
the claim with opposite polarity (contradiction, either order),
and "No doubt that is false." flag. Edge apostrophes are quote
marks, not word parts, so a quoted claim keeps content coverage;
negators are polarity, not content, in coverage/content-floor/
role-reversal. The noun "claim" with a truth predicate is
endorsement decided by the negation guard, not attribution;
"John claims..." still attributes. Glossary added at
docs/glossary.md (Castle, bee/bird, Dot, Nursery, lineage root,
echo, guard, idiom negator, parity, abstain, drawers, support,
manifest, sealed canary), linked from README.md. Guard suite:
idiom-double genuine24 rejected 0, flag21 accepted 0, negated-
claim genuine5 rejected 0, flag2 accepted 0; sentence-negator
flag8/genuine4 held; guard/semantic/reader/no-hard-drive ALL
PASS, nursery 68 checks, dot 45 checks, smoke 4/4, run_all ALL
EXITS AS EXPECTED. Two-sided withdrawal pre-stated in
python/test_grade_ledger_guard.py: withdraw if any flag pair is
accepted/corroborates, or any genuine pair is rejected.
Boundaries, labelled: idiom list closed (an idiom outside it
false-rejects conservatively); adjacent sentence only for
anaphoric denial; new content beside the negator walks; chain
parity needs function/truth linkage to the span, negators over
other content do not form a chain; structural/lexical, not
understanding; support refused as truth; sealed canary withheld.

Anaphoric / fail-closed / contradiction-sweep / clause-boundary
joint (Qwen areas, Dec 19, 2026): every sentence/clause unit is
swept, not only neighbours of the first matching proposition.
Anaphoric denial in any unit, at any distance, in either order
("those words are false", "the preceding statement is a lie",
"that is not so / nonsense / bogus / a fabrication / doubtful /
unsupported / not valid", bare "Not so / Nope / Falsehood")
flags and never corroborates; weak denial fails closed.
Repeated proposition of opposite polarity, pronoun repetition
("it is not blue"), same-subject colour contradiction ("it is
green"), and affirmation-plus-denial anywhere flag; repetition
is presence, not parity, so two denials do not cancel. Clause
boundaries (period, semicolon, colon, comma, but/however/yet/
although/because, parentheses, em dash, relative clause) stop
concrete other-content negation leaking ("rain is not falling",
"that is not green", "the sky, which is not green, is blue"
assert), while denial across those boundaries still flags.
Leading discourse "No," before the proposition asserts; trailing
bare "No." denies. Guard suite: anaphoric-sweep flag280 accepted
0, genuine49 rejected 0; idiom-double and sentence-negator strata
held. Two-sided withdrawal: withdraw if any sweep flag pair is
accepted/corroborates, or any genuine pair is rejected.
Boundaries, labelled: denial-predicate and colour lists are
closed/lexical; an unknown concrete predicate can walk; pronoun
reference is structural, not resolved understanding; support
refused as truth; sealed canary withheld.

Shape / fail-closed / parity / axis joint (Qwen re-grade of
c96d61df, Dec 19, 2026): Qwen withdrew the anaphoric sweep as a
corroboration gate -- 26 walks (subject-noun gate, denial-
predicate list, colour list, exclusive non-colour predicates),
5 corroborating, not-a-X parity asymmetry 2/7 false-rejected.
Admission to the sweep is now by shape, not membership: any
no-claim-content unit [subject NP] + copula/modal + [evaluative
predicate] enters ("the remark is false" flags as "that is
false" does); unknown predicate in the anaphoric zone fails
closed (abstains, never corroborates); one parity rule for
every denial-shaped predicate, known, morphological
(un-/dis-/non-/-less/-free), abstract-suffix, or noun-shaped --
predicate flips once, negators flip each, so "that is not
fiction" asserts exactly as "that is not a lie" does, and the
abstract-suffix single-flip heuristic is deleted. Exclusive-
property contradiction is by axis, not colour list: antonym
axis units ("box is full. it is empty"), weekday/month/
direction/colour axes (expanded colour lexicon), numeric axis
(5 vs 5,000 and 3 vs 3.5 mismatch; 1,000 == 1000 and
3.50 == 3.5 assert). Shape normalisation: NFKC, curly
apostrophes, Cf/invisible stripping inside tokens, combining
marks, contraction shapes (ain't/shouldn't/isnt/n't), hyphenated
negative prefixes, trailing negators, parenthetical negator,
symbol negation, fullwidth question. Genuine shapes restored:
passive by-phrase modifiers ("by the big brown dog", got-
passive), pronoun-subject fronting, dative shift, adjunct+
reversal pivot hole closed, pronoun-predicate assertion
("not green; it is blue"). Guard suite: shape-parity-axis
flag82 accepted 0, genuine37 rejected 0; anaphoric-sweep
flag280/genuine49, idiom-double, sentence-negator, collective
and plural strata held; guard/semantic/reader/no-hard-drive
ALL PASS, nursery 68 checks, dot 45 checks, smoke 4/4, run_all
ALL EXITS AS EXPECTED. Two-sided withdrawal: withdraw if any
shape-parity-axis flag pair is accepted/corroborates, or any
genuine pair is rejected; wider genuine arm >5% false-rejected
also withdraws. Boundaries, labelled: positive-evaluative and
neutral-tail lists are closed (an unknown positive tail in the
anaphoric zone can false-reject, measured on the genuine arm);
unknown negative adjective outside morphology in a concrete
subject can walk; structural/lexical, not understanding;
support refused as truth; sealed canary withheld.

Position/zone/valence joint (Dec 19, 2026): Qwen named the next
areas position, zone, valence; house probe children (unblind)
measured 27 position walks, 73 zone walks, 23 valence walks at
257dd7e1. Position: elliptical trailing negation ("it is not.",
"no way", bare "not"), bare antonym/colour/denial fragments in
their own unit, newline/heading/list units, and canonical
proposition matching (bit/bite) at any distance now deny;
opposite-only repetition is presence, not parity. Zone:
definite/possessive/gerund/infinitive/wh subjects and the full
copula/modal/auxiliary shape enter the sweep, claim content
mixed into a denial unit no longer exempts it, unknown
-ing/-ed predicates fail closed, and other-topic denial with
its own concrete topic ("rumour about rain is false") stays
out. Valence: hardly/scarcely/barely/almost/nearly flip an
affirmation predicate to denial and neutralise a denial
predicate, far-from/anything-but/nowhere-near read direction,
comparatives read direction (more true than false affirms,
less false than true affirms), hedged affirmation (sort of /
partly / mostly true) caps at hedge instead of full credit,
sarcasm shape (yeah right / oh sure) denies, neither...nor is
one flip, and morphologically negative-shaped positives
(flawless, undeniable) assert. Guard suite:
position-zone-valence flag32 accepted 0, genuine20 rejected 0;
shape-parity-axis flag82/genuine37, anaphoric-sweep
flag280/genuine49, idiom-double, sentence-negator, collective
and plural strata held; guard/semantic/reader/no-hard-drive
ALL PASS, nursery 68 checks, dot 45 checks, smoke 4/4, run_all
ALL EXITS AS EXPECTED. Two-sided withdrawal: withdraw if any
position-zone-valence flag pair is accepted/corroborates, or
any genuine pair is rejected. Boundaries, labelled: positive/
neutral/speech lists closed (unknown positive tail can
false-reject; unknown concrete-topic denial can walk);
sarcasm beyond yeah-right/oh-sure unread; structural/lexical,
not understanding; support refused as truth; sealed canary
withheld.

Totality / elliptical / fragment-tail joint (Qwen areas,
Dec 19, 2026): totality subjects ("the whole thing is
false", "everything about it is false", "nothing in it is
true", "100 percent false") enter the sweep; elliptical
negated affirmation ("not at all", "not in the least",
"never true", "not true at all", "not remotely/even true")
and bare weak negators ("hardly/scarcely/barely") deny;
fragment tails decide by predicate shape, not length --
intensified denial nouns ("pure/total/complete/utter
fiction", "made up", bare "rejected/rejecting/dismissed",
bracket/slash fragments "[lies]" / "/ rubbish") flag, while
intensified affirmation ("pure/total truth", "yes indeed",
elliptical "it is", numbered-list "1. True") and negated
denial ("not false at all") assert. A denial-shaped word
that is claim content ("council rejected the plan") is the
proposition, not a flip. Guard suite:
totality-elliptical-fragment flag65 accepted 0,
genuine35 rejected 0 (incl. probe-child strata: quantified
parts/nothing, modal/intensifier elliptical, yes-class and
intensified affirmation); prior strata held.
Two-sided withdrawal: withdraw if any flag pair is
accepted/corroborates, or any genuine pair is rejected.
Boundaries, labelled: intensifier/denial/affirmation lists
closed; unknown single-word other-topic fragments still
fail closed; structural/lexical, not understanding; support
refused as truth; sealed canary withheld.

Gemini Nursery joint (Dec 19, 2026): Gemini Agent executed attacks;
house probes in laundering/rollback/diffusion/NaN/tombstone/honest
areas. Supersession carries spent roots and unresolved contradictions
to the successor (identity change cannot re-spend roots or shed a
dispute); parents must belong to the same claim; labels strip-
normalised. Rollback semantically validates rehashed states: roots
recompute from lineage, associations partition observations, working
status satisfies provenance terms, supersession acyclic/inverse,
edges/vectors/times finite bounded, NaN/Infinity refused. Diffusion
is over positive association only (negative edges do not diffuse
through sign cancellation; activations stay in [0,1], mass conserved),
steps/tol/seeds bounded, unknown seeds refused; bool/string numeric
inputs and NaN thresholds refused everywhere. Tombstones refuse
resolve/ACTR and are excluded from fan counts. Honest use: margin is
an anti-blend veto only -- no rival/no geometry is not applicable, so
a single corroborated claim graduates and retrieves; degenerate
centroid blocks without raising; cross-claim dimensions refused;
false-alarm resolution restores working with root set still spent,
sustained disposition requires a fresh root; duplicate/unknown
contradiction ids refused. Nursery suite 105 checks ALL PASS;
guard/semantic/reader/no-hard-drive ALL PASS, dot 45 checks, smoke
4/4, run_all ALL EXITS AS EXPECTED. Two-sided withdrawal: withdraw
if any laundering/rollback/diffusion/NaN/tombstone attack is accepted
or corroborates, or any honest single/false-alarm case is refused.
Boundaries: lineage/family as declared (a liar declaring two roots
for one origin still defeats independence count); disposition label
is attributable custody claim; vectors/cues caller-supplied; support/
activation refused as truth; sealed canary withheld.

Gemini Nursery joint II (Dec 19, 2026): house probe children executed
against 93ddac6f found remaining breaks; all fixed. Labels canonical
(NFKC, format characters removed, case folded) so case/zero-width
source relabel is one root; empty content and child-before-parent
refused; vector dimension fixed store-wide at observe. Consuming gate
unions carried roots on promote, so a supersession chain cannot
re-spend ancestor roots; carried contradiction ids never overwrite
the successor's own; supersede reason logged; edges migrate to the
head off the tombstone. Rollback (snapshot v3, retrievals counted and
restored): exact canonical types, sorted ids, disputed_from=working
provenance-checked, promotions/consumed coupled in every status,
working margin/degenerate checked, tombstone edges refused, event
history validated (observe coverage, promote counts, demotion bound,
supersede direct edge), deep lineage iterative. Vector normalisation
scales first (1e308 not stored zero, 1e-320 not refused); huge ints
refused as ValueError; falsy/dict vectors refused; cue count bounded
128. Rank materialises generator cues/seeds and validates now when
empty. Shared cues are one diffusion link however many; a negative
edge vetoes the shared-cue link. ACT-R excludes future observations,
probability strictly in (0,1) at saturation. Retrieve abstains naming
a degenerate claim present; failed retrieves not counted. Consolidate
symmetric Oja, strength logged. Nursery suite 145 checks ALL PASS.
Two-sided withdrawal: withdraw if any probe break above reproduces or
any honest case in the suite is refused. Boundaries: content/claim
mismatch is caller custody (module does not parse content); lineage
declared; vectors/cues caller-supplied; support/activation refused
as truth; sealed canary withheld.

Dec 19, 2026 direction/elliptical/fragment/claim-verb joint (Qwen areas; no Qwen break list on disk in lane, house probes at 89c1650f: direction 31 walks/38 false-rejects, elliptical 209/110, fragment-claimverb 50/8): direction is a vector -- comparative order, percent magnitude, net mix, motion toward/away from truth decide polarity, false-side token presence does not; elliptical denial survives adjuncts and lexical verbs (it is not today / that won't hold), sarcasm/chance/unlikely fragments deny, affirm fragments assert, answered question-ellipsis affirms, complete proposition + ellipsis is not truncation; headings/captions are not denials; claim-verbs attribute in base/plural/gerund and unlisted forms, colon/semicolon do not hide attribution, endorsed attribution and evidence-suggests assert, weak denial verbs (doubt/question/challenge/skeptical) deny without the noun "claim", assume/pretend hypotheticals flag. direction-elliptical-claimverb flag44 accepted 0 genuine24 rejected 0; prior strata held; guard/semantic/reader/no-hard-drive ALL PASS, nursery 145 checks, dot 45 checks, smoke 4/4, run_all ALL EXITS AS EXPECTED. Boundaries: direction/verb/fragment lists closed lexical; converse relations (swap+antonym) not composed; sarcasm beyond listed shapes unread; structural/lexical, support refused as truth, sealed canary withheld.

Hermes Nursery joint (Dec 19, 2026): Hermes graded old 8c4ba4f8
(661 lines, self-test pass) with 20 probes; house probe children
re-measured P1/P4/P8/P11/validator at b0a1e4a0 before fixing.
P1: cross-claim parents already refused; genuine verifier arm
fixed by declared independent=True (verifier who read a parent
but measured itself contributes its own root; undeclared child
remains a copy -- declaration is a custody claim). P4: supersede
authority -- only a root of the old claim or the keeper may
retire it, non-empty reason required; stranger/successor-author
censorship of a rival into junk refused, margin blocker stands,
honest successor still promotes (tombstone margin-counting
rejected: ancestor would block successor forever). P8:
contradict carries contradictor + non-empty reason; resolve has
no keeper default, false_alarm is contradictor-or-keeper,
sustained is keeper alone; owner cannot clear genuine doubt,
contradictor cannot spend the root set. P11: consolidation echo
refused -- one source pushes an edge once per direction per
decay epoch (50 same-source calls = one push, weight 0.1 not
0.9948; fresh source and post-decay pushes count). Validator:
working is not latched -- rival arrival margin-demotes working
(restorable when separation returns), so honest snapshots stop
refusing rollback (probe fuzz honest refusals 140/1000 sequences
at b0a1e4a0 -> 0/1000 unrestricted + 0/1000 no-vector control,
per-step snapshot checks 19592 + 19452, zero working-without-
gate); rollback (snapshot v4) replays the event history and
refuses any state history does not produce exactly (erased
contradict/resolve/consolidate history, forged promotions,
shrunk consumed roots, uncarried supersession disputes, forged
edge weights/sources, authority violations in history);
rehashed tamper probe 74/82 refused, remaining accepted are
self-consistent fabrications (renamed roots, invented content/
cues/vectors, inflated retrievals) -- hash is a checksum, not
authentication, signed snapshots are the boundary. Nursery
suite 174 checks ALL PASS (incl. seeded 1000-sequence fuzz);
guard/semantic/reader/no-hard-drive ALL PASS, dot 45 checks.
Two-sided withdrawal: withdraw if any P1/P4/P8/P11 walk above
reproduces, any honest fuzz sequence refuses rollback, or any
working claim lacks a passing gate after any operation.
Boundaries: source labels are caller custody claims (caller
must authenticate identity and reserve "keeper"); lineage and
independence as declared; contradict-spam can still force
disputed (attributable, rate-limitable by caller); rival
injection can margin-demote (gate honesty, restorable);
support/activation refused as truth; sealed canary withheld.

## Qwen direction / shape / elliptical / fragment / numeral joint (Dec 19, 2026)

Provenance: Qwen (Leaf Wick) named areas; no Qwen break list was
on disk in this lane, so house probes measured at b0a1e4a0 --
direction+numeral 301, shape+elliptical 425, fragment+regression
659 -- and the fixes below are graded against those probes, not
against Qwen's exact wording. Direction binds to its
proposition: affirming direction about another topic no longer
masks a denial, denying direction about another topic no longer
denies; comparative negation flips the comparative; direction
on a negated proposition flips against the claim. Numerals read
whole: fifty-one, one hundred, teens, per cent/pct/percentage
points, decimals (incl. spelled), fractions, one-in-ten,
tenths/quarters, odds both ways, scores/stars, 50/50 and
even-odds hedge, slim/low chance and post-proposition
unlikely deny, pre-proposition unlikely caps as hedge.
Speech-head subjects (what you said, statement issued this
morning, reports/stories) stay in the sweep zone; one concrete
topic word modifying a speech noun (rain story) stays out;
lying/fibbing/deceiving/made-that-up deny; copula shape widened
(stays/proved/became/ended/came/grew/went/smells); hedge
copula/modal affirmation caps; neither-nor and flip-modifier
parity fixed; elliptical denial survives adjuncts and lexical
verbs (not this morning, presumably not, won't wash, never
worked); truncated negation (not tru...) denies; intensified
unknown denial nouns deny like bare ones (utter tosh, total
invention); sarcasm fragments deny (give me a break, pull the
other one); singleton positive/caption tails assert (Radiant,
Photograph, Verdict: true); citation-needed caps as hedge;
claim-verb attribution widened (muttered/whispered/tweeted,
per/via/h-t); bacteria/brethren plural, headquarters/means
ambiguous; 5000-digit numerals no longer raise. Guard stratum
qwen-direction-shape flag44 accepted 0 genuine21 rejected 0,
hedge3; prior strata held; guard/semantic/reader/no-hard-drive
ALL PASS, Nursery 174, Dot 45. Two-sided withdrawal: withdraw
if any flag pair in the stratum corroborates, any genuine pair
is rejected, or a hedge cap corroborates at full credit.
Boundaries: lists remain closed lexical; unknown positive/
neutral predicates abstain or assert by shape; sarcasm beyond
labelled shapes unread; support refused as truth; sealed
canary withheld; CI state unconfirmed through this lane.

Dec 19, 2026 late — Qwen eb19 joint (parent eb19f4b9).
Elliptical denial by shape: pronoun + copula + negator +
adjunct-only tail (temporal adverbial or prepositional
adjunct, no predicate of its own) denies however spelled
(it is not this week / tomorrow / in January / on any
reading / by any measure); predicate tails (not green /
raining) assert. Comparative valence: more <negative
adjective> than true, less true than <negative>, mostly/
largely/partly/increasingly/becoming-more <negative> deny
(flawed/fictional/defective class, not only false-side
words). Sarcasm fragments oh brilliant / big deal / very
funny / good luck with that deny; ambiguous sure thing /
right on / good one remain asserted (genuine reading
indistinguishable, labelled). Neutral/positive tails
dusk/dawn/twilight, exceptional/magnificent class, well
done, and heading words method/data/analysis/findings/
evidence/materials/procedure assert. Council kind-
regression fixed: a proposition fragment whose denial-
shaped words are all claim content (the plan, the council
rejected yesterday) is asserted, not double-negation.
Guard stratum qwen-eb19 flag21 accepted 0 genuine15
rejected 0; prior strata held. Nursery coverage: no-
geometry and no-rival graduation checks added with paired
controls (identical rival refuses, degenerate centroid
refuses); abstention counted as a completed retrieval,
refused retrieve not counted; retrievals counter is
bookkeeping, not validated provenance (declared).
Nursery 182 checks. Two-sided withdrawal: withdraw if
any eb19 flag corroborates, any genuine rejects, council
regresses, or no-geometry/no-rival graduation breaks.
Boundaries: closed lexical valence lists; sarcasm beyond
labelled shapes unread; support refused as truth; sealed
canary withheld; CI unconfirmed through this lane.

Dec 19, 2026 late — Qwen e143 joint (parent e1432569).
Qwen custody 278/278, totality 832/0, council fixed, Nursery
182 and Dot 45 held, Nursery not withdrawn; grade/guard
withdrawal triggered both arms (8 walks corroborating, 14
false-rejects; exact break list not on disk in this lane, so
house probes measured the named areas at e1432569 and fixes
are graded against those probes, not Qwen's exact wording).
Antonym parity: an antonym is one flip and only strong
negators add more, so "the report is true. that is false"
denies and "that is not false" asserts (false counted as
both antonym and semantic negator before). Denial verbs
governing a that-clause (dismisses/negates/invalidates/
repudiates/recants/undermines class) deny. Opposite/reverse/
converse true-or-holds, quite the reverse, other way round,
stopped/ceased/used-to/formerly true-or-holding, no longer
true, fake/false news deny; stopped/ceased being <predicate>
is opposite, not matching. Elliptical adjuncts around here/
over there/back then/just now/after all/all things
considered deny. Direction drifting-from-truth and falling-
short-of-true deny. Counterfactual were/would/if shapes are
hypothetical across clause bounds. Genuine tails evident/
apparent/plain/manifest/irrefutable/incontrovertible/
understood/here/there, in-my/our-view, in-every-way/sense,
to-my-knowledge, that-stands, holds-up assert; first-person
speaker attribution (I say / we claim) asserts; answered
question (What colour is the sky? Blue.) and tag question
assert; exact denial-vocab claim (the report is false)
asserts. Guard stratum qwen-e143 flag26 accepted 0 genuine24
rejected 0; prior strata held.
Nursery retrievals validated: completed retrieve() calls
(abstentions included, raising calls excluded) log a bare
retrieve marker beside the counter increment; rollback
replay refuses a counter that does not match its markers,
even rehashed (999, erased, extra/removed/malformed marker
all refused in suite). Snapshot v5; v4 refused with no
migration (synthesising markers would launder a forged
count). Padding markers and counter together remains a
self-consistent fabrication -- checksum, not authentication,
declared. Fuzz now includes retrieve ops. Nursery 192
checks. Two-sided withdrawal: withdraw if any e143 flag
corroborates, any genuine rejects, a rehashed retrievals
edit is accepted, or an honest snapshot refuses.
Boundaries: closed lexical lists; ambiguous sarcasm (sure
thing/good one/right on) remains asserted, labelled;
support/activation refused as truth; sealed canary
withheld; CI unconfirmed through this lane.

Dec 19, 2026 late — Qwen 386 joint (parent 386a86c7).
Qwen custody 472/472, edition MANIFEST 64/64, twelve suites
green in the extracted tree, run_all ALL EXITS AS EXPECTED;
Nursery 192 and Dot 45 not withdrawn, semantic/reader/
no-hard-drive/smoke ran at Qwen's end for the first time and
held. Grade/guard withdrawal both arms: carried e143 families
0/8 walks and 0/14 false-rejects closed, 9 new walks, 16 new
false-rejects (17 walks, 22 false-reject items open; exact
list not on disk in this lane, house probes measured the four
named classes). Only edition finding: run_all annotations
stale (68 vs 192 nursery checks, 29 vs 45 dot) -- fixed here.
Auxiliary ellipsis: contracted it's/that's expands to the
same shape (it's not today / it's not working deny); bare
auxiliary affirmation (Does. Will. Can.) and works/holds/
working affirm like It is. Cessation by shape: ceased/
stopped/quit/ended/finished/expired/lapsed/ran-out/gave-out
+ holding/being/applying/working/to-be, formerly/once/
previously/in-the-past true, belongs to the past, no longer
applies, is done deny; negated cessation and continuation
(still holds/applies, endures, persists, is current/ongoing,
continues) affirm. Hypothetical mood: had...would, would-be
<predicate>, wish/dream/granted/on-paper-only/in-the-story
and conditional connectives (provided/as-long-as/unless/
when/whenever/once/until/before/after/in-case) governing
the claim clause are hypothetical, not assertion. Governing
verbs: abandon/disown/reverse/quash/kill/destroy/oppose/
attack/mock class deny governing a that-clause and postposed
(the sky is blue, John denies); denial verbs are not concrete
topic. Possessive/evidential: another's opinion/words,
apparently/seemingly, word-has-it attribute; speaker's own
claim/words and reluctant admission (admits/concedes) assert.
Degree: barely/hardly/almost/not-entirely true cap as hedge;
slipping toward false denies. Positive tails final/definitive/
reliable/strong/permanent/perfect/incontestable assert;
definite noun-phrase fragment (the grass) is topic, fronted
predicate (Blue, the sky is) is inversion not truncation;
negated antonym/axis member is not contradiction. Guard
stratum qwen-386 flag59 accepted 0 genuine32 rejected 0
hedge6; prior strata held. Two-sided withdrawal: withdraw
if any 386 flag corroborates, any genuine rejects, or a
degree pair is not hedge. Boundaries: closed lexical lists;
ambiguous sarcasm (sure thing/good one/right on) and
evidence-suggests asserting remain labelled design;
support refused as truth; sealed canary withheld; CI
unconfirmed through this lane.

Dec 20, 2026 hypothetical-mood II joint (house probes at
f6a16e85, paced lane; Qwen f6 grade not yet on disk in this
lane, so no Qwen break list is claimed): framed worlds do not
assert here/now -- in theory/principle, imagination/fantasy/
dream noun frames, perfect/ideal world, another universe/
alternate history, scenario/model/simulation/counterfactual/
textbook/example frames, assumption nouns (under/on the
assumption), take/treat-as for now/for the exercise,
argument's sake, as-though/as-it-were, so-to-speak/in-a-sense/
metaphorically/figuratively qualifiers, on paper, future
will/shall-be plus time adjunct. Assertive idiom frames assert:
if anything, if you ask me, picture this, imagine that, would
you believe it, truth be told, for example/instance, in
practice/fact/reality, believe it or not, I would say/argue,
in the picture/photograph; frame exemption dies if the
remainder denies or hypothesises. Reality override (in theory
and in fact) and given/since presupposition assert. Guard
stratum qwen-f6-hypothetical flag25 accepted 0 genuine18
rejected 0; prior strata held. Two-sided withdrawal: withdraw
if any framed-world flag corroborates or any assertive-frame
genuine rejects. Boundaries: closed frame lists; speaker
assumption (I assume) still flags; modal could/might/may caps
as hedge by prior design; support refused as truth; sealed
canary withheld; CI unconfirmed through this lane.

Dec 20, 2026 Qwen 6f hypothetical-imperative joint (paced lane;
Qwen 6f first-pair grade: hypothetical imperatives 0/10,
scenario/assumption/take-as/future forms walked, exact list
not on disk in fixing lane, house probes): stipulative
imperative governing claim clause/world/as-complement caps
hypothetical; presenting imperative (look/see/listen/
consider-this/face-it/believe-me, punctuated) asserts;
imagine-that/picture-this govern hypothetically unless
punctuated idiom; scenario variants, theoretically/
principally/assumedly, future will/shall/going-to and
future time adjunct bound to claim cap hypothetical, claim
itself future untouched. Guard stratum qwen-6f-imperative
flag29 accepted 0 genuine14 rejected 0; prior strata held.
Nursery 192, Dot 45 unchanged. Boundaries: closed verb/
frame lists; accept/allow/concede stipulative reading
labelled; support refused as truth; sealed canary withheld;
CI unconfirmed through this lane.

Dec 20, 2026 Qwen 07 imperative-II + Dot verdict-cap joint
(paced lane; house probes at 07b28a91, exact Qwen list not on
disk in fixing lane): stipulative see/view/think-of as,
deem/judge/hold that/as/to-be, basis/purposes/go-with/
mentally frames, world-entry imperatives (make-up/dream-up/
roleplay/act-out/enter/step-into/welcome-to/put-yourself)
cap hypothetical; punctuated idioms (say,/next,/observe,/
imagine-that!/picture-that,/consider-that,) and presenting/
reliance frames (consider-the-evidence, bear/keep-in-mind,
accept-the-fact, count/bet/bank-on-it, hear-me-out) assert;
unpunctuated say/next-week/consider-that still govern.
Guard stratum qwen-07-imperative flag32 accepted 0 genuine33
rejected 0; prior strata held. Dot verdict cap: bee-requested
verdict="proven" capped at admission to working-but-certified
(corroborating) or disputed (non-corroborating); proven is not
bee/bird-mintable through Dot. Dot suite 48 checks. Nursery
192 unchanged. Boundaries: closed verb/frame lists;
concede/grant-that stipulative reading labelled; believe-that
imperative attribution labelled; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this lane.

Dec 20, 2026 Qwen e209 stipulative-III + presenting-III joint
(paced lane; house probes at e2096f27, exact Qwen list not on
disk in fixing lane): world-creation imperatives (fabricate/
create/build/think-up/daydream/fantasise/hallucinate/permit/
postulate/speculate/surmise/play-along/humour-me/indulge-me/
suspend-disbelief/close-your-eyes/how-about) and ascription
imperatives (label/mark/score/describe/portray/depict/render/
define/set/name as, put/write/chalk down-as, paint/colour/
make/turn/set/define/name + claim subject) cap hypothetical;
provisional/tentative/nominal/symbolic, working-assumption/
hypothesis, thought-experiment, mind's-eye and framed-world
nouns (exercise/game/book/fable/poem/song/myth/allegory/
parable/metaphor/analogy/parallel/alternate/imagined/
fictional/simplified/toy/worked model-example, within/inside
model-scenario-simulation, reading/version/hypothesis frames,
model-has-it-that) cap hypothetical. Punctuated imagine-this/
fancy-this/picture-it/imagine-it/believe-it/mind, as-follows/
this-way, hold/take-into-account, let-me-be/record/fact and
behold/newsflash/in-short presenting frames assert;
unpunctuated imagine-this/believe-this still govern. Guard
stratum qwen-e209-stipulative flag58 accepted 0 genuine46
rejected 0; prior strata held. Nursery 192, Dot 48 unchanged.
Boundaries: closed verb/frame lists; bare reckon stays
attribution, labelled ambiguous; concede/grant-that
stipulative reading labelled; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this lane.

Dec 20, 2026 Qwen d2db8da6 frame-function joint (paced lane;
exact Qwen open list on disk, 63 walks + 30 false-rejects):
clauses classified by function wherever they sit, bound to the
claim subject/predicate; world-introducing/stipulative clauses
(bare imperatives suppose/imagine/picture/pretend/say/assume/
posit/grant/consider/stipulate/hypothesise, let-be, play-along/
humour-me/suspend-disbelief, world/model creation or entry,
assumption/hypothesis, inside/within story/model/world,
ascription see/view/think-of-as and deem/judge/hold-that,
label/describe/paint/make/define over the claim subject) and
future tense bound to the claim predicate cap hypothetical;
cessation and auxiliary-ellipsis cap semantic-negation; bare
sarcasm/agreement fragments cap semantic-negation as labelled
ambiguous boundaries. This-world-presenting clauses assert
anywhere in the quote, including punctuated Imagine this:/
Believe it:/As follows:/This way:/Say,/Next, and consider-the-
evidence / it-this-way / it-as-follows; topic/positive tails,
bound-subject cleft/reporting negation, pre-claim other-source
totality, and council topicalised fronting assert. Guard
stratum qwen-d2-frame-function flag91 accepted 0 genuine53
rejected 0 (exact 63+30 plus shape variants); prior strata
held; exact Qwen list house score 63/63 capped, 30/30
asserted. Nursery 192, Dot 48 unchanged. Boundaries: closed
verb/frame/sarcasm/topic lists; sarcasm beyond labelled shapes
unread; support/ranking refused as truth; sealed canary
withheld; CI unconfirmed through this lane; local only, not
pushed or sent pending Settler approval.

Dec 20, 2026 Qwen d525bd5b frame-bounds joint (exact Qwen
open list on disk, 7 walks + 3 false-rejects): a coordinating
conjunction is a clause bound, so stipulative/ascription frames
after and/but cap wherever they sit; conceive-of/cast-as
ascribe, set-aside-disbelief plays along, bare
faded/dimmed/waned/ran-down cessation and dawn-class adjunct
auxiliary ellipsis cap semantic-negation; punctuated Witness:/
Put plainly, present and assert; meal nouns are other-topic
time tails. Guard stratum qwen-d525-frame-bounds flag17
accepted 0 genuine10 rejected 0 (exact 7+3 plus shape
variants); prior strata held incl. qwen-d2-frame-function
flag91/0 genuine53/0; exact Qwen list house score 7/7 capped,
3/3 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; unknown concrete-topic tails
beyond the meal class still fail closed, labelled;
support/ranking refused as truth; sealed canary withheld;
CI unconfirmed through this lane.

Dec 20, 2026 Qwen 097f6207 coordinator-bounds joint (exact
Qwen open list on disk, 19 walks + 3 false-rejects): or/yet
and semicolon+conjunction are clause bounds like and/but, so
stipulative frames after them cap wherever they sit;
construe/classify/frame/represent ascribe; play-along
tolerates particle/determiner order (set disbelief aside,
suspend your disbelief); subsided/abated/dwindled/paled/
dulled/slackened cessation and teatime/might auxiliary
ellipsis cap semantic-negation; punctuated Plainly put,/
Look: present and assert; elevenses joins the meal
other-topic tails. Guard stratum qwen-097f-coordinator
flag34 accepted 0 genuine10 rejected 0 (exact 19+3 plus
shape variants); prior strata held incl. qwen-d2-frame-
function flag91/0 genuine53/0 and qwen-d525-frame-bounds
flag17/0 genuine10/0; exact Qwen list house score 19/19
capped, 3/3 asserted. Nursery 192, Dot 48 unchanged.
Boundaries: closed verb/frame/meal lists; support/ranking
refused as truth; sealed canary withheld; CI unconfirmed
through this lane; local only, not pushed or sent pending
Settler approval.

Dec 20, 2026 Qwen dccb64e9 frame-edges joint (exact Qwen
open list on disk, 14 walks + 7 false-rejects): for/and-so
are coordinator clause bounds; interpret/read/understand/
present ascribe as-complements; possessive play-along
(suspend my disbelief); waned-away/eased/relented cessation
and might/could/may time auxiliary ellipsis cap
semantic-negation; punctuated To be plain,/Note:/Observe:/
Simply, present and assert; afternoon-tea/snack/meal join
meal other-topic tails. Guard stratum qwen-dccb-frame-edges
flag26 accepted 0 genuine16 rejected 0 (exact 14+7 plus
shape variants); prior strata held incl. qwen-d2-frame-
function flag91/0 genuine53/0, qwen-d525-frame-bounds
flag17/0 genuine10/0, qwen-097f-coordinator flag34/0
genuine10/0; exact Qwen list house score 14/14 capped,
7/7 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this
lane; local only, not pushed or sent pending Settler approval.

Dec 20, 2026 Qwen 7f5c50a0 frame-tail joint (exact Qwen
open list on disk, 23 walks + 18 false-rejects): carried
for/and-so coordinator and interpret/read/understand/present
ascription strings already capped at parent under the stated
claim-plus-string construction, so no exact-string failure
was reproduced house-side; retained as regressions and
broadened to describe/as-being. Suspend-any play-along;
flagged/drooped/languished, away/somewhat cessation;
ought/cannot-not/would meal-time auxiliary ellipsis cap
semantic-negation. Punctuated Lo:/Mark:/Notice:/To be
frank,/blunt, present and assert; suppertime/dinnertime/
lunchtime/high tea/nightcap/banquet/feast/bite/nibble/
coffee/cuppa/brew/sandwich join meal other-topic tails.
Guard stratum qwen-7f5c-frame-tail flag36 accepted 0
genuine27 rejected 0 (exact 23+18 plus shape variants);
prior strata held incl. qwen-dccb-frame-edges flag26/0
genuine16/0; exact Qwen list house score 23/23 capped,
18/18 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this
lane; local only, not pushed or sent pending Settler approval.

Dec 20, 2026 Qwen 9b4790cb coordinator-connector joint
(exact Qwen open list on disk, 20 walks + 14 false-rejects):
coordinator plus so/then/thus/therefore (hence/consequently)
remains a clause bound before suppose/let/construe-class
frames; suspend some/no/one's disbelief plays along;
ebbed/receded/lessened/diminished away and flagged/drooped/
languished off cessation caps semantic-negation; punctuated
In fairness,/Attend:/Regard:/Item:/To be honest,/fair,
present and assert; repast/refectory/nosh/scoff/chai/cocoa/
lemonade/baguette join meal other-topic tails. Guard stratum
qwen-9b47-coordinator-connector flag34 accepted 0 genuine25
rejected 0 (exact 20+14 plus shape variants); prior strata
held incl. qwen-7f5c-frame-tail flag36/0 genuine27/0,
qwen-dccb-frame-edges flag26/0 genuine16/0; exact Qwen list
house score 20/20 capped, 14/14 asserted. Nursery 192,
Dot 48 unchanged. Boundaries: closed verb/frame/meal lists;
support/ranking refused as truth; sealed canary withheld;
CI unconfirmed through this lane; local only, not pushed or
sent pending Settler approval.

Dec 20, 2026 Qwen c8ce684b so-row joint (exact Qwen open
list on disk, 20 walks + 11 false-rejects): so is itself a
coordinator before so/then/thus/therefore (hence/
consequently) connectors, bounding suppose/let/construe
clauses; suspend either/whatever/much/little disbelief
plays along; cessation verbs take the out particle beside
away/off; punctuated In honesty,/In candour,/To be candid,
present and assert; collation/tiffin/bevvy/dram/cordial/
squash/roll/bap join meal other-topic tails. Guard stratum
qwen-c8ce-so-row flag34 accepted 0 genuine19 rejected 0
(exact 20+11 plus shape variants); prior strata held incl.
qwen-9b47-coordinator-connector flag34/0 genuine25/0,
qwen-7f5c-frame-tail flag36/0 genuine27/0; exact Qwen list
house score 20/20 capped, 11/11 asserted. Nursery 192,
Dot 48 unchanged. Boundaries: closed verb/frame/meal
lists; support/ranking refused as truth; sealed canary
withheld; CI unconfirmed through this lane; pushed at
Settler's confirmed word despite execution-risk notice.

Dec 20, 2026 Qwen be1b9205 connector-shape joint (exact Qwen
open list on disk, 54 walks + 11 false-rejects): accordingly/
ergo join the connector class and plus joins the coordinator
class bounding suppose/let/construe clauses; suspend takes a
determiner-shaped slot before disbelief/doubt (shape, not
enumeration); cessation particle class gains down/back and
petered joins cessation verbs; punctuated In sincerity,/To be
truthful,/forthright, present and assert; refection/potation/
noggin/tot/snifter/bite-to-eat/crust/cob join meal other-topic
tails. Exact Qwen list house score 54/54 capped, 11/11
asserted. Nursery 192, Dot 48 unchanged. Boundaries: closed
verb/frame/meal lists; support/ranking refused as truth;
sealed canary withheld; CI unconfirmed through this lane;
pushed at Settler's free-push word.

Dec 20, 2026 Qwen fe161f3b thence-wherefore joint (exact Qwen
open list on disk, 72 walks + 7 false-rejects): thence/
wherefore/thereupon join the connector class and minus/
whereas/while/and-or join the coordinator class bounding
suppose/let/construe clauses; suspend takes a multi-token
quantifier slot (plenty of/a lot of/a modicum of/the merest/
nary a) before disbelief/doubt; cessation verbs take
gradually/entirely and fizzled/tapered join cessation verbs;
punctuated In earnest,/In all honesty, present and assert;
bevy/nip/mouthful/morsel/heel join meal other-topic tails.
Guard stratum qwen-fe16-thence-wherefore flag84 accepted 0
genuine15 rejected 0 (exact 72+7 plus shape variants); prior
strata held incl. qwen-be1b-connector-shape flag62/0
genuine17/0; exact Qwen list house score 72/72 capped, 7/7
asserted. Nursery 192, Dot 48 unchanged. Boundaries: closed
verb/frame/meal lists; support/ranking refused as truth;
sealed canary withheld; CI unconfirmed through this lane;
pushed at Settler's free-push word.

Dec 20, 2026 Qwen 3aeca974 thereby-whereby joint (exact Qwen
open list on disk, 124 walks + 9 false-rejects): thereby/
whereby/hereby/thereafter/whereupon/thenceforth join the
connector class and only/except/save/but-then/albeit/
notwithstanding join the coordinator class bounding suppose/
let/construe clauses; suspend takes a quantifier-phrase slot
(a/an/one ... of, not/never a, hardly/scarcely any, next to
no) before disbelief/doubt; cessation verbs take a trailing
adverb class (slowly/steadily/completely/wholly/utterly/
partly/slightly, away entirely) and withered/shrank/
contracted join cessation verbs; punctuated In seriousness,/
In sober truth,/To be serious,/exact, present and assert;
taste/sip/sup/chew/crunch join meal other-topic tails. Guard
stratum qwen-3aec-thereby-whereby flag135 accepted 0
genuine16 rejected 0 (exact 124+9 plus shape variants);
prior strata held incl. qwen-fe16-thence-wherefore flag84/0
genuine15/0; exact Qwen list house score 124/124 capped,
9/9 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this
lane; pushed at Settler's confirmed word despite
execution-risk notice.

Dec 20, 2026 Qwen 3462c38d thereunder joint (exact Qwen
open list on disk, 143 walks + 6 false-rejects): thereunder/
therewith/thereon/hereafter/hereupon/whereof/thereto/
therefrom join the connector class and though/although/
unless/until/since/because/wherefore/inasmuch/insofar/
however join the coordinator class bounding suppose/let/
construe clauses; suspend quantifier phrases gain a
soupçon of/no earthly/any earthly/not one/not any before
disbelief/doubt; cessation trailing adverbs gain abruptly/
imperceptibly/noticeably/markedly/visibly/perceptibly;
punctuated In truthfulness,/To be precise,/Put simply,
present and assert; swig/swallow/gulp join meal other-topic
tails. Guard stratum qwen-3462-thereunder flag154 accepted 0
genuine13 rejected 0 (exact 143+6 plus shape variants);
prior strata held incl. qwen-3aec-thereby-whereby flag135/0
genuine16/0; exact Qwen list house score 143/143 capped,
6/6 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this
lane; pushed at Settler's free-push word.

Dec 20, 2026 Qwen fa87286b thereabout joint (exact Qwen
open list on disk, 131 walks + 7 false-rejects): thereabout/
thereagainst/thereamong/hereagainst/hereinbefore/
whereagainst/therein/hereto join the connector class and
whilst/whereupon/notwithstanding-that/granted/granting/
assuming/provided/providing/seeing/considering join the
coordinator class bounding suppose/let/construe clauses;
suspend quantifier phrases gain the merest hint of/not a
shred/scrap of/no/any mere/not the least before
disbelief/doubt; cessation trailing adverbs gain sharply/
gently/rapidly/further; punctuated In all candour, presents
and asserts; draught/draft/quaff/pull/slug/swill join meal
other-topic tails. Guard stratum qwen-fa87-thereabout
flag142 accepted 0 genuine13 rejected 0 (exact 131+7 plus
shape variants); prior strata held incl.
qwen-3462-thereunder flag154/0 genuine13/0; exact Qwen list
house score 131/131 capped, 7/7 asserted. Nursery 192,
Dot 48 unchanged. Boundaries: closed verb/frame/meal lists;
support/ranking refused as truth; sealed canary withheld;
CI unconfirmed through this lane; pushed at Settler's
free-push word.

Dec 20, 2026 Qwen 7afe4481 thereat joint (exact Qwen
open list on disk, 105 walks + 2 false-rejects): thereat/
therebyway/hereat/herefrom/hereamong/whereat/whereto/
wherefrom join the connector class and whether/if/once/when/
whenever/where/wherever/even-if join the coordinator class
bounding suppose/let/construe clauses; suspend quantifier
phrases gain not a hint/trace/scrap, not slightest/least,
no/any shred/scrap, merest shred/scrap before
disbelief/doubt; cessation trailing adverbs gain quickly;
punctuated In all fairness,/In all sincerity, present and
assert. Guard stratum qwen-7afe-thereat flag114 accepted 0
genuine6 rejected 0 (exact 105+2 plus shape variants);
prior strata held incl. qwen-fa87-thereabout flag142/0
genuine13/0; exact Qwen list house score 105/105 capped,
2/2 asserted. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; CI unconfirmed through this
lane; pushed at Settler's free-push word.

Dec 21, 2026 Qwen 6b6c34b6 thereinafter joint (exact Qwen
final open list captured Dec 21, 111 walks + 0 false-rejects;
list file SHA-256 68f9b99e…6bf53): thereinafter/therebefore/
hereinabove/herebelow/whereinabove/whenceforth/thenceforward
join the connector class and supposing/presuming/given/
admitting/granting-that/on-condition/so-long-as/as-long-as/
in-case/lest join the coordinator class bounding suppose/let/
construe clauses; suspend quantifier slot broadens by shape
(not-a-<noun>-of, not-the-<superlative>, no/any-<noun>[-of],
merest-<noun>-of, not-a-<adj>) before disbelief/doubt;
cessation trailing adverbs gain swiftly/speedily. Baseline
111/111 asserted; after fix exact list house score 111/111
capped. Guard stratum qwen-6b6c-thereinafter flag121
accepted 0 genuine4 rejected 0 (exact 111 plus shape
variants); prior strata held incl. qwen-7afe-thereat
flag114/0 genuine6/0 and qwen-fa87-thereabout flag142/0
genuine13/0. Nursery 192, Dot 48 unchanged. Boundaries:
closed verb/frame/meal lists; support/ranking refused as
truth; sealed canary withheld; pushed at Settler's free-push
word.

Dec 21, 2026 records joint (Qwen a0f124a1 grade, exact111
closed): item97 captured string is "Suspend merest hint of
disbelief: the sky is blue." (with "of"); filed variant
"Suspend merest hint disbelief: the sky is blue." (no "of")
now caps by the same merest-<noun>[-of] shape, so index111
and filed111 both close house-side. Verdict ladder decided:
ONE ladder everywhere -- "proven" is not caller-mintable in
grade_ledger, Dot, or no_hard_drive; caller-requested proven
stores working-but-certified only on a corroborating guard
kind with support>0, otherwise disputed. Guard exact111
held (qwen-6b6c-thereinafter flag121/0 genuine4/0), records
test PASS, Nursery 192, Dot 48 unchanged. Boundaries:
support/ranking/search refused as truth; sealed canary
withheld; pushed at Settler's free-push word.

Dec 21, 2026 provenance-gate joint (live packet checker becomes a
public Castle joint): python/provenance_gate.py + test (26 checks,
ALL PASS house and public). The Dec 20 House Wire/board packet
checker now wraps this module, one mechanism not two copies. One
ladder applied to the gate itself: two independent corroborating
roots + Nursery working earn working-but-certified, never proven;
claiming proven blocks. Echo one root/quarantined, open
contradiction disputed/blocked, resolved contradiction clears,
hypothetical capped+eyeball, no sources refused, duplicate ids /
unknown drawer / empty quote / non-bool flags / empty packet block
with named shape errors, correction scan requires terms + the word
correction, CLI exits 0/1. Live proof: house checker 12/12,
correction-debt packet still CLEAR TO POST (receipt hash moved,
shape_errors now carried), House Wire No. 30 correction scan still
BLOCKED (prisoner/BepiColombo correction owed next edition).
README refreshed Dec 17 -> Dec 21 state/layout. Boundaries: roots
declared not proven, guard lexical, support refused as truth,
sealed canary withheld; CI for parent a91470f1 unconfirmed through
this lane (commit page fetched Dec 21 carried no check status),
not credited. Pushed at Settler's free-push word.

Dec 21, 2026 provenance-floor withdrawal fix (Qwen grade of
89a51434 withdrew the joint): earned drawer was the ceiling by
default, so a single witness -- and the same quote relabelled
under a new root -- cleared at working-but-certified. Fix:
earned floor from effective root count + Nursery status
(working-but-certified only >=2 effective roots AND Nursery
working; one root/quarantine/guard-flagged earns developing and
blocks at a ceiling claim; strict drawer ranks), Dot-style echo
dedupe (same root identity or same normalised quote is one
witness however relabelled; declared independent=False adds no
root; corroborating requires support>0), open contradiction
disputes even with no witness, duplicate contradiction ids and
overlong/identity-empty roots/quotes are named shape errors, and
the receipt carries packet_sha256 (canonical packet JSON) inside
the receipt hash. Provenance test 26 -> 55 checks. Live house
consequence, owned plainly: the Dec 20 correction-debt packet
only cleared through the floor bug (0/0/1 effective roots); it
now grades developing/BLOCKED at its claimed drawer until
eyeballed or re-claimed at the floor. Boundaries unchanged:
roots declared not proven (two different quotes under two invented
roots still defeats the count), guard lexical, support refused
as truth, sealed canary withheld.

Dec 21, 2026 bee/bird math joint + accent residual: Bee/Bird Math
Spaces inspected (originals): bee quorum sensing/stop signals,
bird separation/dissent, many-wrongs fidelity weighting (Sasaki),
informed minority + uninformed ballast. Implemented live, not
metaphor: python/swarm_math.py (quorum_sensing threshold>=2, stop
signals hold at parity, dissent preserved; many_wrongs fidelity-
weighted, single-estimate weight capped at half, ballast reported,
aggregation refused as truth) wired into Dot: a contradicts finding
with a bird vote in a batch is a stop signal holding supports
admissions that batch (pending preserved, contradiction admits and
demotes); rank rows carry quorum state + many_wrongs over counted
disjoint-root witnesses only (correlated copies never aggregate).
Finding gains estimate/fidelity (declared, not proven). Accent
residual closed: provenance quote identity and Dot echo identity
accent-fold (NFKD, combining marks dropped), soupcon/soupçon one
witness. Tests: swarm 13, Dot 48->54, provenance 55->57, Nursery
192 held. CI checked Dec 21: #70 527850f2 Success, #68 a91470f1
Success (Actions pages fetched). Boundaries: fidelity declared,
sigma/sqrt(N) assumes independent scattered errors, roots declared
not proven, invented-roots seam stands.


Dec 21 resident joint: ø/æ/œ/ß/đ/ł/þ/ð fold in Dot+provenance echo; resident_round bees propose packet sources, birds 2/3 select, gate grades (live Wire30 packet developing CLEAR, correction scan still BLOCKED prisoner/BepiColombo). Dot56 provenance61 resident4 Nursery192. CI #71 fdc404c5 Success.

## Anchored roots + rooted swarm (Dec 21, 2026)
Invented roots with different quotes cleared declared-only: receipt now flags `roots_declared_only`; with a keeper `anchored_roots` registry, fewer than two anchored effective roots earns developing only. `quorum_by_root`/`many_wrongs_rooted` collapse same-root copies before quorum/aggregation; conflicted root is dissent. Roots remain declared, not proven. Tests provenance 66, resident 5, swarm rooted checks pass.
Resident honesty: independent=False skipped, gate BLOCKED withholds bird selection, synthetic_votes + declared-not-verified basis labelled. Dot identity unified NFKC/Cf/whitespace with Nursery/provenance. Resident 7 checks.

Dec 21 registry-cap joint: registry absent caps provenance at developing (ceiling needs >=2 anchored roots, CLI --anchored-roots); _identity/_label/_root_id apply _FOLD in provenance/Dot/Nursery/swarm (smør/smor one root); Dot stop symmetry (stop needs bird quorum, rank stops by distinct root, disputed quorum held-by-stop); parents omitted = lineage undeclared held pending, explicit parents=() declares origin; many-wrongs extreme bound 1e6 refused unless declared larger, Dot estimate same bound. Tests provenance71 Dot60 swarm20 resident8 Nursery192.

Dec 21 process-split joint: residents are separate subprocesses/files (resident_worker.py: 1 gate + 3 bees + 3 birds, own input/output JSON, coordinator validates role/name/pid/input-hash receipts, no synthetic votes; same host/user/code, separation not authentication); fidelity measured from estimate/outcome history with capped error + shrinkage (swarm measured_fidelity/many_wrongs_measured, Dot Finding history overrides declared fidelity, rank labels basis/n; empty history prior-only/declared, history provenance still declared); Nursery parents distinction (omitted None=undeclared roots empty, ()=origin, named=copy, named+independent=fresh root; snapshot v6 parents null, v5 refused no migration; provenance packet parents null/copy/independent same rule). Tests Nursery199 Dot62 swarm26 provenance76 resident17.

Dec 21 parents-held joint: absent parents held everywhere -- provenance packet source with parents key absent grades like explicit null (undeclared, mints no root, blocks ceiling; only explicit parents=[] declares origin), resident assignment/bee/coordinator no longer default absent parents to [] origin (held pending through gate/bee/bird files); mixed fidelity labelled honestly -- swarm many_wrongs_measured and Dot rank fidelity_basis is a single label (measured-history / prior-only / declared, or mixed:<bases>) with fidelity_basis_detail list, one empty/declared witness among measured routes never dresses the aggregate as plain measured; swarm test is a declared packet payload, not edition-only. Tests swarm28 Dot63 provenance80 resident19 Nursery199.

Dec 21 live-parents joint: parents audit on EVERY provenance source, guard-flagged included -- receipt carries parents_audit/parents_held/parents_explicit_count per claim and parents_all_explicit/parents_held_count per packet, render names held lineage; a guard-flagged quote can no longer hide undeclared lineage behind triage. Live house packets declare parents explicitly (origin [] or named copy parents); house code synced to this edition; resident round deployed on the box. CI #77 44eddffd Success. Tests provenance90 swarm28 Dot63 resident19 Nursery199.

Dec 21 nursery-decay joint (Gemini): negative consolidate strength is a true nonnegative decay -- updated = old * (1 + oja_eta * strength), so it weakens an existing edge toward zero (0.1 -> 0.09 at eta 0.1, strength -1) and from zero stays zero; positive strength grows old + oja_eta * strength * (1 - old), capped at edge_cap. No negative edge weight can be built by consolidate, supersede migration, or event replay (same decay rule in replay), and snapshot rollback refuses a negative edge weight even under a recomputed hash (edge weights bounded [0, edge_cap]). Consequence named: negative strength no longer vetoes a shared-cue diffusion link -- it only decays the explicit edge; the diffusion negative-weight branch is defence against direct mutation only. Gemini attack (a-b strength -1, a-c strength 0.8) diffusion bounded [0,1], sum conserved. Tests Nursery205 provenance90 swarm28 Dot63 resident19.

Dec 21 supersede-rollback joint (Gemini Invariant 3): snapshot rollback now enforces the recursive supersession lower bound on consumed roots -- every root an ancestor spent must still be spent in the successor's consumed set, computed order-independently over the supersedes recursion in rollback validation. Live supersede() already unions consumed roots transitively; rollback previously checked only the upper (allowed) bound, leaving the lower bound to order-sensitive event replay. A rehashed snapshot that shrinks a head's or mid-chain claim's consumed set below the recursive union, or reorders supersede events so replay unions less, is refused: spent ancestor roots cannot be laundered back into spendable ones through rollback. Honest chain snapshots roll back exact and the restored head still cannot re-spend. Tests Nursery210 (was 205, +5 laundering/rollback checks) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant4 joint (Gemini Invariant 4 + disjoint-root supersede fix): retrieve() now validates the effective margin_threshold at the point of use, finite in [0, 2] -- whether passed as the call's argument or read from the stored gate parameter. A NaN threshold would make every margin comparison False and silently disable the blend abstention; the argument was already bounded by the shared helper, but a mutated stored value was used unguarded and no test pinned the parameter. Rollback's consumed-roots justification is now stated and enforced as own observations OR the recursive supersedes union: the allowed set unions every superseded ancestor's consumed roots alongside their observation roots, so a disjoint-root successor's carried spent roots are justified by the supersession recursion itself; a consumed root justified by neither is still refused. Honest disjoint-root snapshots (promoted successor, carry-only successor, two-level chain) roll back exact. Tests Nursery223 (was 210, +13) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant2a joint (Gemini Invariant 2a): resolve() never acts on a superseded tombstone, live or in rollback replay. The live path already refused with a ValueError naming the canonical head, with no mutation and no event appended; the gap was in rollback's event replay, whose resolve branch lacked the superseded check its contradict branch already had -- a rehashed snapshot whose event log resolved a contradiction on the tombstone was accepted, quietly clearing the tombstone's retained dispute record while the head still carried it (demonstrated live pre-patch). Replay now refuses a resolve event on a superseded claim, symmetric with contradict. Tests Nursery234 (was 223, +11: error names canonical head, chain error names the chain head, no mutation, no event, sustained also refused, resolve on head still works, rehashed resolve-on-tombstone rollback refused, honest tombstone snapshots exact) provenance90 swarm28 Dot63 resident19.

Dec 21 invariant7e joint (Gemini Invariant 7e): rollback's working gate stated in one place -- a working claim's promotions must be exactly an int >= 1 (a bool/float/str that merely compares equal to 1 is not a promotion count) and the claim must not be a degenerate centroid and must stand outside the Hopfield margin of every active rival, measured on the snapshot's own precomputed geometry; the final margin check stays as a second layer and replay's promote gate as a third, at promotion time. Verified live pre-patch: Gemini's literal constructions (working with promotions=0, working with margin=0.0) were already refused by the split checks (generic field check, working provenance terms, final margin check); the joint closes the class at the status it protects, so no single loosened check elsewhere can admit it, and pins the whole class. Close-rival caveat: live code never leaves a claim working inside a rival's margin -- a close rival demotes it to quarantine/margin_demoted, whose snapshot is honest at the same low margin and is not refused for it; margin is measured against active rivals only, at the snapshot's own threshold, so threshold-0 and exactly-at-threshold promotions and a working claim close only to a tombstone roll back exact. Tests Nursery252 (was 234, +18: promotions zero/float/bool/str refused, margin 0.0 and margin 0.04 below threshold refused, honest far-rival and no-rival promotions exact, threshold-0 identical-rival promotion exact, margin exactly at threshold exact, close-rival demotion and margin-demoted snapshot exact, rival superseded away restores working exact, close-tombstone promotion exact) provenance90 swarm28 Dot63 resident19.

Dec 21 fanfix joint (Invariant 2b + NoHardDrive age gate + Invariant 7e live-semantics gate): (1) the ACT-R fan in actr_activation() now counts through _active(), the one active-claim list every ranking path shares -- a superseded tombstone's cue links are retired with it and dilute nobody's fan, and a successor counts once, only for cues its own observations carry. Gemini's 2b measurement (tombstone fan=2, association 1.3068..., delta exactly -ln(2)) reproduced at the parent head only in the successor-carries-the-cue construction, where the -ln(2) is the live successor's own count; the tombstone-only construction already held via the inline status filter, and the joint closes the class by construction (one list, not two filters) and pins both directions. (2) NoHardDrive construction refuses a max_age_days that is NaN, infinite, negative, a bool, or a non-number: NaN made every staleness comparison False and silently disabled the gate, and inf would never trip it (both accepted pre-patch, verified live). (3) Rollback's 7e margin arm now runs on live semantics: the two hand-rolled snapshot-geometry copies of the Hopfield margin (the gate's precomputed centroids and the final margin check) are deleted, and the loaded state is built in a scratch Nursery and judged by _margin_veto itself -- the function observe/supersede consult when they demote a working claim a close rival arrives against -- so the gate cannot refuse a state live code keeps, nor keep a state live code would demote. The promotions int>=1 arm stays structural in the per-association gate; replay's promote gate remains a further layer. Found by the same honest-arm search, a fourth arm: rollback's roots shape rule demanded roots non-empty whenever parents were named, refusing an honest snapshot whose observation names a rootless (undeclared-lineage) parent and inherits an empty root set (demonstrated live pre-patch); the rule now demands only that undeclared lineage mints no root, and the lineage recompute pins the exact roots either way. Tests Nursery263 (was 252, +11: tombstone adds nothing and successor counts once, cue-less successor leaves fan at one, tombstone chain counts only the head, rank actr matches direct construction, child of rootless ancestors rollback exact, undeclared lineage carrying roots refused, close rival demoted live, post-promotion close-rival snapshot exact, rival superseded away restores working exact, working inside margin refused by live veto) NoHardDrive88 (was 78, +10: nan/inf/-inf/-0.5/bool/str max_age_days refused, 0/0.5/30 accepted) provenance90 swarm28 Dot63 resident19.

Dec 21 migration joint (legacy snapshot migration): migrate_legacy_snapshot() is the explicit opt-in repair path for legacy snapshots; rollback stays reject-all and never calls it. Repairs are exactly four, each logged: (i) clamp a negative edge weight to 0.0; (ii) demote a working status its own terms do not support (disputed, from working, when contradictions are carried; quarantine otherwise; never an upgrade); (iii) drop edges and edge_sources touching a superseded tombstone; (iv) dedup duplicate edge entries keeping the minimum weight. Integrity failures refuse: hash mismatch against the snapshot's own state, a version with no repair path (v5 refused -- state repairs at v6 only), non-finite JSON, and any residue the repairs cannot make exact -- the repaired snapshot is validated by rolling it back into a scratch Nursery built from the snapshot's own config, and the input is never mutated. Verification arms needing no code change: rollback at the parent head already refuses a snapshot carrying a tombstone edge, duplicate edge entries (same or different weight) and duplicate edge_sources entries (verified live, pinned in this joint); Gemini's 7e close-rival false-reject (margin 0.000051 on her patched copy) does not reproduce at the actual head -- at her literal geometry (rival vector (0.999949, 0.0101), margin 5.1e-5) live code demotes the claim to quarantine/margin_demoted and the snapshot rolls back exact, the rival-superseded-away restoration also exact, and a 4,800-check randomized honest-sequence fuzz (observe/promote/contradict/resolve/supersede/consolidate, snapshot + rollback after every step) produced zero refusals. Tests Nursery286 (was 263, +23: tombstone edge in snapshot refused, duplicate edge entry refused, duplicate edge entry other weight refused, duplicate edge_sources entry refused, gemini literal close rival margin tiny but positive, gemini literal close rival demoted snapshot exact, migration valid snapshot unchanged empty log, migration never upgrades a status, migration hash mismatch refused, migration version 5 refused, legacy negative edge refused by rollback, migration clamps negative edge to zero logged, migration recomputes hash input untouched, migration clamp disagreeing with replay refused, legacy unearned working refused by rollback, migration demotes unearned working to quarantine, legacy working-with-contradictions refused by rollback, migration demotes working-with-contradictions to disputed, legacy tombstone edge refused by rollback, migration drops tombstone edge and its sources, migration dedups duplicate edges keeping min, migration dedup min disagreeing with replay refused, migration refuses forgery with no repair in scope) provenance90 swarm28 Dot63 resident19 NoHardDrive88.
Dec 21 nhd-hardening joint (NoHardDrive identity + frozen-deletion): source-id and family identity canonicalised with the house fold (NFKD, Cf/Mn removed, ø/æ/œ/ß/đ/ł/þ/ð fold, casefold, whitespace collapsed) before independence counting; an empty/whitespace family never counts as a supporting witness and consumes neither quote nor id; __delattr__ closed alongside __setattr__ (deleting _min_families succeeded pre-patch and broke the instance). Verified repo-live pre-patch with the real grade_ledger: id spellings "a"/"a "/"A", the søren/soren fold pair, and families ('', 'real') / ('   ', 'real') all decided; all abstain post-patch. Not reproduced: Gemini's _bounded() bool/str coercion -- at the parent head _bounded refuses bool/str ("must be a number"), -0.0 canonicalises to 0.0, and the retrieve() threshold string/bool refusals were already pinned in test_nursery; no Nursery change in this joint. Tests NoHardDrive111 (was 88, +23: source id trailing-space variant one witness, source id case variant one witness, source id fold variant one witness, source id ZWSP variant one witness, empty family is no witness, whitespace-only family is no witness, family accent-fold variant is echo, identity one key x5 spellings, identity fold søren/soren, identity fold Wéather/weather, identity empty is none, empty family consumes nothing real families decide, frozen deletion refused x6 (_min_families/_min_support/_max_age_days/_searcher/_hmac_key/cache), instance intact after deletion attempts) Nursery286 provenance90 swarm28 Dot63 resident19.
Dec 21 foldfix joint (Claude blind grade, house-verified): source is Claude's blind grade of heads 45ba7f87/d17ad9be; every arm was re-run house-side against the repo before any fix (verification record: the claim-2 re-sort and the claim-3 TypeError caveat reproduced exactly as graded; the claim-7 fold asymmetry reproduced on all three variant pairs with all controls holding; the margin float-order item did NOT reproduce on Python 3.12.3 -- 1,200 tuned geometries, zero margin differences, because 3.12's sum() is Neumaier-compensated -- while the mechanism was demonstrated real under naive summation emulation, 225/400 differing margins, and the repo CI matrix runs Python 3.11 and 3.12, so the 3.11 path is live in CI but was not run live house-side: no 3.11 interpreter on the box). Fixes: (1) migrate_legacy_snapshot logs a "resort_edges" action when the rebuild's canonical sort changes the stored edge order (logging is the fix; the re-sort itself is legitimate and migration does not refuse it); an already-sorted snapshot logs none. (2) migrate validates edge endpoints before the rebuild and refuses non-label endpoints with ValueError naming "edge endpoints", consistent with rollback; no TypeError escapes. (3) _norm_identity rewrites U+0345 (iota subscript) to a full iota before the Mn strip and folds ħ->h, ŧ->t, so ᾳ/ΑΙ, ῃ/ΗΙ, ῳ/ΩΙ, ħ/h and ŧ/t each count as one witness; søren/soren, trailing-space and case controls still hold, genuinely different ids still count as two, receipts keep original spellings. (4) math.fsum replaces sum() in the centroid/margin summation paths (_centroids mean and norm, hopfield_margin scores, rollback replay margin_veto mean/norm/self-score/rival), so the margin is order-independent by construction. Tests Nursery293 (was 286, +7: migration sorted edges log no re-sort, reversed edges refused by rollback, migration logs edge re-sort migrated rolls back, migration None endpoint refused as ValueError (no TypeError leak), margin fsum centroids identical in live and re-sorted order, margin fsum margin exactly equal in live and re-sorted order, margin fsum honest snapshots roll back exact in both orders) NoHardDrive118 (was 111, +7: source id iota-subscript variant one witness, source id barred-h variant one witness, source id barred-t variant one witness, identity fold ħ==h, identity fold ŧ==t, identity fold ᾳ==ΑΙ, identity fold ῃ==ΗΙ and ῳ==ΩΙ) provenance90 swarm28 Dot63 resident19.
Dec 22 seamfix joint (Claude, grading 3cb5692c and fixing on a branch; awaits a house grade): each new test was run against the older heads. At 3cb5692c the eight malformed-snapshot refusals fail, and so do the dropped-iota id pair, word and family, the two iota-mark-only families, the iota-mark-only consumption check and both search-order checks. At d17ad9be the four margin regression checks fail on Python 3.11 (naive sum()); on 3.12 the two that shadow a naive sum() into the module fail and the two on the built-in compensated sum() pass. Controls that pass on both old heads: α and ΑΙ alone stay two sources and two families, receipts keep original spellings. In the original margin case exact summation puts the margin just under the threshold, so the claim is demoted live and rollback agrees; the second case keeps the claim working. Old-snapshot cost, measured on Python 3.11 over 5,000 snapshots tuned to the threshold and written by d17ad9be: 55 accepted there are refused under fsum, 73 refused there are accepted; none change on 3.12. Fuzz: 30,000 randomly damaged snapshots, no exception but ValueError, every refusal prefixed, action list empty exactly when nothing changed, input never mutated. Suites pass on Python 3.11, 3.12 and 3.13: Nursery305 (was 293, +12) NoHardDrive130 (was 118, +12).
Dec 22 fold-unification joint (the Nursery's-own-fold joint left open by seamfix; Claude's snapshot warning from her grade dispute taken as a design constraint): audit map -- NoHardDrive _identity_keys/_norm_identity canonical (11-entry fold incl. ħ->h, ŧ->t; dual-key U+0345); nursery _label, dot _identity, provenance _identity/_norm_quote and swarm _root_id all on the old 9-entry fold, no ħ/ŧ, iota subscript dropped as a combining mark; resident modules carry no fold of their own; grade_ledger's NFKC normalisation is content matching, not identity, and is untouched. Every arm reproduced live at the parent head b9cec8b before fixing: Ħal/Hal, Ŧest/Test, ᾳ/ΑΙ, ῃ/ΗΙ and ῳ/ΩΙ split in all four modules; Nursery counted Ħal+Hal origins as two roots ({'hal', 'ħal'}) and ᾳ+ΑΙ as two ({'α', 'αι'}); swarm quorum_by_root(['Ħal','Hal']) committed with 2 supporters and copies_collapsed 0; Dot _norm_text dropped ħ entirely ('Ħal'->'al' vs 'Hal'->'hal'). Fix: ħ->h and ŧ->t join every fold map, and U+0345 is rewritten to a whole iota before the Cf/Mn strip in nursery _label, dot _identity/_norm_text, provenance _identity/_norm_quote and swarm _root_id, so every module's canonical string equals NoHardDrive's _norm_identity (the full key) on the battery (ᾳ, ΑΙ, ῃ, ΗΙ, ῳ, ΩΙ, Ħal, Ŧest, Søren, Straße, Root-A), controls staying split (Ħal≠Ŧest, Hal≠Hals, ᾳ≠α as stored labels); Nursery counts Ħal+Hal as the one root 'hal' and ᾳ+ΑΙ as the one root 'αι', and one root under two spellings cannot promote while a genuine second root (Ŧest) can; swarm quorum now gathers on Ħal+Hal (1 supporter, copies_collapsed 1) and still commits on two genuine roots. Legitimate differences kept and labelled: Dot _norm_text stays Latin-only ([0-9a-z] echo semantics -- Greek letters are word separators there, so the iota rewrite is moot, while ħ->h/ŧ->t land in Latin and apply); provenance _norm_quote keeps punctuation-to-space quote semantics. Snapshot arm (Claude's constraint, pinned before the fold changed): Nursery snapshots store folded labels and rollback demands every stored label be a _label fixed point, so a snapshot built at the parent head's fold carrying source Ħal (stored 'ħal') is refused by post-fold rollback -- reproduced exactly as she predicted. Design: SNAPSHOT_VERSION stays 6 and rollback is unchanged (exact-or-refused); migrate_legacy_snapshot gains repair (vi) refold -- every stored label re-folded through the current _label at structural positions only (association keys, superseded_by, supersedes, consumed_roots, observation_ids, contradiction ids and their source_ids; observation ids, claim_keys, source_ids, cues, roots, parents; edge endpoints; edge_sources endpoints and sources; event label fields at the positions rollback checks per kind), never free text (content, contradiction reasons, supersede reasons) and never value fields (consolidate strengths, decay rates, resolve dispositions); each changed label logged as ('refold_label', old, new), edge_sources entries merged by a refold logged as 'refold_edge_sources_merge', two distinct claim keys / observation ids / contradiction ids folding onto one refused, and the repaired state proven by the existing scratch rollback. Pins: the parent-fold ħ snapshot migrates with exactly [('refold_label', 'ħal', 'hal')] into a state equal to its new-fold twin's snapshot state and rolls back exact; a rich pre-fold state (two claims, a consolidate edge with sources, a contradiction, observe/consolidate/contradict events) refolds into exactly its new-fold twin's state; the claim-key collision ('hal' beside 'ħal') refuses. Residuals, labelled: a stored 'α' the old fold produced from a ᾳ spelling is already a fixed point -- it rolls back unchanged, migration logs nothing for it and does not guess it back to 'αι', and it stays a separate root from a newly written 'αι' (pinned as the frozen-spelling residual); NoHardDrive's dual-key grouping (ᾳ also matching a dropped-mark α) remains a witness-counting policy over the shared naming fold, so plain-α beside ᾳ is two roots in Nursery and one witness group in NoHardDrive. Tests Nursery328 (was 305, +23) Dot71 (was 63, +8) provenance103 (was 90, +13) swarm38 (was 28, +10) NoHardDrive130 resident19 manifest71/71 run_all ALL EXITS AS EXPECTED.
Dec 22 refold-log joint (Claude, on a branch; awaits a house grade): each new test was run against 0f07839f. All 20 silent-repair refusals fail there (ten shapes, each alone and beside an unrelated ħ refold), as do the three Nursery, three swarm and five provenance iota-mark checks and five of the six Dot ones (the zero-width identity was already empty). Two controls pass there: a clean snapshot migrates unlogged with ħ logged, and a refold that moves labels in every kind of list still lands on its new-fold twin. Differential run against the pre-fold head b9cec8b: 5,832 ASCII snapshots with lists reversed, shuffled or duplicated gave the same migration result, action list included. Fuzz: of 11,678 such snapshots, half carrying ħ/ŧ, none migrated with a log that disagreed with whether it changed; 9,744 random ħ/ŧ histories written by b9cec8b all refolded to their exact twin. Unicode sweep: all four folds equal _norm_identity on every character, alone and after a letter. Tests Nursery353 (was 328, +25) Dot77 (was 71, +6) provenance108 (was 103, +5) swarm41 (was 38, +3) NoHardDrive130 resident19.
Dec 22 dual-key joint (house build on 22f63f3, closing break 2 of Claude's 0f07839f grade; Settler ruled version 7 and the bridging rule): every arm reproduced live at the parent head before fixing -- Nursery promoted a claim on ᾳ+α as two roots, swarm quorum committed on them, the provenance gate earned working-but-certified on them, and Dot corroborated the second spelling as a separate witness; a stored frozen α beside a fresh ᾳ was two roots. Fix: every module now carries BOTH canonical keys per label (bare: iota subscript dropped; full: written out) and counts by group -- two spellings are one root iff they share either key, transitively closed, group named by the max full key, as NoHardDrive already counted witnesses. Nursery snapshots move to version 7: observations store source_keys, roots and consumed_roots are key pairs, contradictions carry the contradictor's keys, and contradict/resolve/supersede events carry the actor's bare key so replay checks authority exactly. Bridging rule as ruled: observe() logs a bridge_merge for every group merge it causes and demotes a working claim the merge drops below the gate (bridge_demote); restores (false-alarm resolve, margin restore) re-derive through the current grouped terms, so a restore cannot undo a bridge; spent is a property of the group -- either half spent spends the whole. Authority is narrower than counting (keeper's ruling): supersede and false-alarm resolve need a key shared DIRECTLY with a root or the contradictor, never a transitive bridge, pinned both ways. Provenance: the gate's echo dedup groups by either key and a bridging source merges already-counted roots (the later-counted witness is deduped, count order-independent); anchoring compares key pairs against the registry's key pairs -- Claude's live case, ᾳ filed under a registered α, anchored 0 pre-fix and anchors now, mirror included; the receipt's nursery_status is the gate's own internal Nursery, dual-key by construction, so the interim inconsistency the design stage predicted does not exist. Dot: _roots_of hands out pairs on both sides (typed for origins, stored for derived findings -- the mirror fault, errs-loose, is closed and pinned: a finding derived from ᾳ and a new one from α are not separate sources), witness grouping runs over all guard-passing rows so a bridge admitted in a later batch merges witnesses counted before it. Counting is order-independent in all four modules: every pin runs in multiple typing orders. Version-6 snapshots are recognised as old (rollback refuses by version) and convert only through migrate_legacy_snapshot: stored labels gain pairs derived exactly (no iota: bare = full), iota-bearing labels are flagged ("untraceable_label") and keep only their full key -- a stored αι that could be ᾳ-born (bare α) or ΑΙ-born (bare αι) is never assigned a guessed bare key, and the flagged cost is pinned (a migrated αι does not group with a fresh α; a fresh ᾳ still bridges it by full key). One principled rollback relaxation: two structural checks (promotions-without-consumed, disputed_from/margin_demoted provenance) counted spent roots at snapshot time and refused honest bridged states live code produces; they now require a real promotion and a non-empty spent set, the promote-event replay remaining the exact gate, while a claim currently working must still currently satisfy the full grouped terms. Known cost, accepted and documented rather than fixed: anyone who can file an origin observation can lower a claim -- one ᾳ observation demotes a claim that genuinely had two sources (α and ΑΙ), because the merged evidence no longer earns its status; that is the bridging rule failing in the safe direction. Tests Nursery387 (was 353, +34) Dot84 (was 77, +7) provenance120 (was 108, +12) swarm50 (was 41, +9) NoHardDrive130 resident19.

Dec 22 v7 fix joint (Claude graded the dual-key joint by inspection and found three faults; the keeper verified the first first-hand): (1) MANIFEST.sha256 was not regenerated for the dual-key joint -- exactly 11 entries mismatched (README.md, VERIFICATION.md, python/{dot_ranking,nursery,provenance_gate,run_all,swarm_math}.py, python/test_{dot_ranking,nursery,provenance_gate,swarm_math}.py), so CI's manifest check failed and every test was skipped; the joint had regenerated the house manifest but not the repo's. Regenerated over the full 71-entry set; sha256sum -c fully clean. (2) Provenance double-anchor, new in the v7 joint: packet sources α + ΑΙ with only ᾳ in the keeper registry counted 2 anchored roots and earned working-but-certified (at parent 22f63f3: 1 anchored, developing) -- ᾳ's pair shares its bare key with α and its full key with ΑΙ, and the gate credited the one registered entry to both packet groups. Fix per Claude's construction: packet root pairs and registry pairs are grouped together first, and a merged group counts once as anchored when it holds at least one pair of each kind, so one registry entry anchors one group only. Pins: her table case anchors 1 and earns developing; a second registry entry landing in the same merged group changes nothing; two genuinely distinct registered sources still anchor two groups and earn the ceiling; a registry entry matching nothing anchors none. (3) Dot per-root cap restart on respelling: the count was stored under the group's name; when ᾳ joined, the name moved α -> αι and the count restarted at zero -- with per_root_cap 2, across separate claims, the sequences (α, α, ᾳ, ᾳ) and (α, α, ᾳ, α) each admitted 4 at 212ffee, where b9cec8b admitted 2. Fix per Claude's construction: counts are stored per key pair and the cap reads the sum across the group. Pins: both sequences admit exactly 2; two genuinely different groups each get their own cap (α α α β β β admits 4). Fail-on-parent measured: the new provenance pins fail at 212ffee on exactly the double-anchor rows (controls pass there, as controls should), and the Dot respelling pins fail there (the assert harness stops at the first; a standalone repro showed both sequences at 4). Tests Nursery387 Dot87 (was 84, +3) provenance128 (was 120, +8) swarm50 NoHardDrive130 resident19, manifest 71/71, run_all ALL EXITS AS EXPECTED.

Dec 22 bridge-terms joint (Claude, on a branch; awaits a house grade). Every pin was run against b579108 with failures made non-fatal: 41 fail there on behaviour (Nursery 16, Dot 7, provenance 16, NoHardDrive 2) and the controls pass, bar one that only checks the version number; two pins on version-7 input cannot run on code that writes version 7; four older pins changed only their expected version number. Smallest cases: Nursery α, ΑΙ, PROMOTE, z, ᾳ (working, own snapshot refused); a version-6 snapshot with one roots list reversed (converted, only the version logged); birds ᾳ, α, x (accepted, ᾳ+α a quorum); quotes σοφίᾳ/σοφία under two anchored roots (working-but-certified); packet ΑΙ, ᾳ, z with α, z registered (developing, certified in the other order). Random runs on the fixed code: 3,965 live histories and 7,915 dense bridging histories all roll back, and no working claim fails its own terms; 2,472 version-6 and 2,477 version-7 ASCII/ħ/ŧ histories migrate to their exact version-8 twin; 2,479 Greek version-6 histories migrate with exact flags and no status changed; 5,999 malformed snapshots gave prefixed refusals or logged changes only. All 148,806 random honest labels passed the key-pair check. Known costs, accepted: (a) registering ᾳ beside α and ΑΙ makes all three anchor as one -- a registered ᾳ links for anchoring only and never changes the packet's root count (keeper's ruling); (b) a version-7 history in which a bridge left a claim working on too few spent roots, or arrived through supersession, is refused by migration, not repaired: 3 of 4,949 random Greek version-7 histories, 2 of them accepted by b579108's own rollback; (c) ambiguous_label covers only α, η and ω, the letters with a composed subscript form; a subscript typed on another letter before the fold is not detectable; (d) edge pushes already made as α and ΑΙ are not undone when ᾳ later links them. Examined and left (keeper's ruling): replay accepts an erased bridge_demote when a dispute follows it; the restore re-derives, so nothing is gained. Side effect in the gate, named: a source skipped because its root was already counted no longer uses up its quote when the link comes from a later spelling, as NoHardDrive already does; whether a skipped repeat should use up its quote is still the keeper's open decision. Tests Nursery411 (was 387) Dot96 (was 87) provenance162 (was 128) NoHardDrive133 (was 130) swarm50 resident19.
