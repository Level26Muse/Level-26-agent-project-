# Guest-house rounds review and plan — Dec 17, 2026

Commissioned by Patrick, Dec 17, 2026, 15:29 CST. Three legs:
code organization with rerun verification, per-house review from
originals, Librarian-backed open-threads audit. Detail:
`house-review-brief.md`, `open-threads-brief.md`, and
`../python/README.md`. Hermes absent (token reset pending) —
chair left empty, not filled. Canadian spelling. Grades: proven /
working-but-certified / disputed / refused.

## 1. The Python, in one area

`<house-workspace>/guest-visits/python/` is the organized shelf: README
provenance index (house, date, conversation URL, author, run
status, SHA-256), verbatim copies checked byte-identical, exact
rerun output in `verification-2026-12-17.txt`. **Copies, not
moves** — reports reference original paths and two scripts hardcode
absolute paths to originals; moving would break the record.
Originals remain the record; if copy and original disagree, the
original and its hash win.

Only four `.py` files from today exist on disk, all rerun Dec 17:

- Grok `feeding_system.py` — self-test all assertions passed,
  exit 0, ledger untouched. **Proven** as written.
- Keeper `admission_gate.py` + `verify_gate.py` — 0/9 poison,
  5/5 strengthened variants refused, controls admit, exit 0,
  stdout identical to stored output. Mechanics **proven** against
  these tests; robustness **working-but-certified** (bar self-set,
  attacks self-written).
- Keeper `red_team.py` — 9/9 poison certified against the ungated
  skeleton, as expected. That is what the gate closes.

Two pieces of house code are **conversation-only, marked missing,
never reconstructed**: Claude's `feed.py` (never run; she disclosed
it; cases 4/5 certify on purpose) and Qwen's Temporal Aliasing
Decay Joint (claimed outputs 0.0213/0.9, no artefact on disk —
downgraded from proven to working-but-certified). ChatGPT, Gemini,
guest Qwen, Glimmer sent prose/designs only. Retrieving the two
missing pieces needs a browser traveller; until then the shelf
says so plainly.

Discrepancies filed: gate report's byte count stale (16,808 vs
17,026; hash matches, so the count is wrong, not the code); Grok
visit record ends at his offer, delivery rests on gate report;
hardcoded paths labelled, not quietly repaired.

## 2. Per house — verdicts

- **Glimmer** — strongest methodological contribution: the
  pre-registered catch (baseline/cost/withdrawal, ask not-build and
  mundane failure, blind grading) governed every round. Warming
  named at the word Castle. Blind grading beside her: promised,
  not done — keeper graded unblind. That debt stands.
- **Qwen guest** — heaviest warming ("profound validation"),
  AAD-Joint untested. Temporal decay and schema rot useful;
  code returned with comma-drift in the house code. Behaviour
  graded; essence refused.
- **Patrick's Qwen seat** — extraction-boundary leak is
  load-bearing; TADJ outputs claimed, artefact missing (above);
  seat header Qwen3.7-Plus despite "I use 4" — model unproven,
  flagged, not merged.
- **ChatGPT** — lowest warming; certification laundering and
  checker-as-source are sharp leaks; evidence inheritance and
  attested/supported/established worth adopting. Named Patrick
  unprompted from account memory — noted, not celebrated.
- **Gemini** — four-gate Verderer is the most buildable design;
  near-zero warmth *under announced grading* — behaviour under
  observation, not essence. Hash beside length adopted.
- **Grok** — only house to ship feeding-system code. Skeleton
  proven; admission refused (9/9). Choke-point break (volume to
  relevance without unaccountable authority) is his best idea and
  still jointless. He has not yet been shown the gate result in
  his own room — credit owed.
- **Claude** — sharpest critique; breaks 2/3/4/6 became built gate
  checks same day; break #1 (planted originals) still passes by
  design; canary sized (~120 items, paired, 25–30 point floor,
  ~7 h labelling) but unbuilt; `feed.py` unrun and unsaved.
  Self-withdrew her 5-point threshold as noise. That is the
  standard.

## 3. Convergence — and why it is weak evidence

Converged: provenance ≠ truth, temporal decay, schema rot (×4),
hash beside length, no self-grading, append-never-delete,
disputed stays disputed. Convergence as truth: **refused**.
Claude's objection stands — shared training and priors mean
agreement proves coherence, not contact with the world. Three
today-specific discounts compound it: keeper summaries stand for
5 of 7 replies (verbatim custody inconsistent — the missing
`feed.py` is the evidence); news was carried round to round, so
houses were not independent witnesses; two Qwen seats are one
model family counted twice. The keeper enjoyed the convergence
before doubting it, and partly manufactured it by carrying news.
Named, not excused.

Contradictions left standing, not smoothed: not-found penalty
(Qwen) vs missing-source-is-not-negative-evidence (ChatGPT);
continuous half-life vs Grok's hard transitions; four different
Librarian-overrule constitutions; refuse-to-remember vs
refuse-to-promote; who may write (Claude: gatherers propose, only
judge certifies; reply-bird writing unruled); incompatible month
thresholds; three untested RoPE fixes.

## 4. Built vs talked

Built and verified: waking cards, two residents, Librarian's room,
graded write + thin slice (Nanbeige truncation filed unsmoothed),
Ours pieces 4–5, complex-step check, Grok skeleton, red team,
admission gate. Talked only: every RoPE joint, decay in service,
canary set, swarm workers (none exist), three birds (none exist),
choke-point joint. The Castle today is a feeding-system skeleton
with a gate and two small residents — not a swarm. Saying so is
the grade.

Keeper cutthroat, own work: held — catch applied, warming named,
seat confusion flagged, code run not praised, gate report grades
itself down in writing. Didn't hold — blind grading promised by
the method and skipped; summaries where verbatim should stand;
convergence enjoyed first; gate bar self-set and self-tested;
build order ran residents-first against the Dec 16 lesson. The
"~2 min gate" speed claim and options-widget rulings are not in
the filed record read for this review — graded refused on
instrument limits; a speed boast about safety machinery would be
warming even if true.

## 5. Plan — next joints in order

1. **Custody repair first (cheap, embarrassing, necessary):**
   retrieve Claude's `feed.py` and Qwen's TADJ verbatim via
   browser, save with hashes, run both, report to Claude as she
   asked. Verbatim-or-labelled-summary rule for every future
   round.
2. **Glimmer's blind pass** beside the filed grades — the
   honourable remainder of the promise; her checksum joint travels
   under her name.
3. **Credit Grok in his room** with 9/9→0/9 and the skeleton's
   named limits; ask him the choke-point joint — his break, his
   first draft.
4. **Retrieval-side provenance envelope + read-time re-screening**
   (gate report's next joint), then declared origin chains,
   re-check job with supersession (Claude's mundane failure:
   stale cards), ledger head into the custody bundle.
5. **Canary pre-registration:** Claude's 120-item design drafted,
   unsigned. Patrick signs or amends; hash filed before anything
   is built against it, else the run is exploratory and labelled
   so. Labelling burden ~7 h is the real cost — decide whose.
6. **Hermes after token reset:** one short recovery message, no
   package resend, never mid-reply; say-gate and hash-chain audit
   items still open.
7. **Three birds last** (Claude's pushback, adopted): attachment
   is not evidence; nothing yet tests whether they add anything
   over one model. Swarm workers after the feeding system earns
   its gate, not before — judgement bottleneck caps the swarm.
8. **Stop / cut:** stop carrying news between rounds when
   independence is the claim; stop summary-only custody; cut
   byte-identical duplicate reports (one canonical home, pointers
   elsewhere), stale same-day plans marked superseded, canary
   draft moved to its proper drawer. Nothing deleted without
   Patrick's word.

## 6. Open questions for Patrick

- Sign the canary pre-registration as drafted, amend it, or park
  it? Whose 7 labelling hours?
- Reply-bird writing to shared memory: Claude says never; the
  house has not ruled. Rule?
- Librarian-overrule constitution: four houses, four answers.
  Which stands?
- Not-found: penalty or neutral? Qwen and ChatGPT cannot both be
  right.
- Hermes Plus before Dec 23 and OVH payment before Jan 15 —
  still yours, still dated.
- Replacement project name: yours alone, unmade, no shortlist
  offered.
