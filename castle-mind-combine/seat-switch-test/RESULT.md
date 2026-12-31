# Seat-switch × supersession — RESULT

**Verdict: PASS — 36 checks, all passing, exit 0.** Claude's named gap
(Script Mind room, Message 71, Dec 31, 2026, 00:05 CST — her 30 random
histories held 311 claims, none of them superseded) is closed: a
superseded claim survives the seat switch on every road the Nursery
allows, with nothing lost, nothing duplicated, and no resurrection.

Test: `test_seat_switch_supersede.py` (this folder), run Dec 31, 2026
against the fixed `../mind.py` (161,728 B) and the REAL Nursery — the
public repo's `nursery.py` from the sealed experiment package, imported
read-only (bytecode writing disabled in the test; the file's SHA-256,
`c15a87a0…9412d9`, and its folder are exactly as they stood). Every
seated session is handed a fresh `Nursery()` instance whose state the
Mind's wake rolls back from the bundle — the real restart road, not a
double. All Mind homes are tempdirs.

## How a supersession is driven here

The Mind never signs for anyone else. `Mind.replace` dockets the
supersede under the Mind's own name; against the real Nursery's fence
that first ask files only the Mind's standing **request**. The other
promotion-time roots (ada, bruno — the two outside witnesses whose
reports promoted the claim) file their requests through
`Nursery.request_supersession` under their own names, and a second
`Mind.replace` then executes (fence path (b): all promotion-time roots
together). An unpromoted claim whose only creation root is the Mind
executes in a single `replace` through the sole-author door.

## The checks

**Scenario 1 — promoted claim, fence supersession, two seat switches
(19 checks).** A is born seated, rooted, promoted to "working" in both
records (promotion spends its three roots: mind, ada, bruno). First
replace requests only; second executes. After execution: the Nursery
marks A "superseded" with `superseded_by` = B; `canonical_head(A)` = B;
B records `supersedes` = [A]; **A's spent roots travelled to B exactly**
— B's consumed set equals A's pre-supersede spent set, none lost, none
doubled; the Mind marks A `replaced_by` B and reads it "superseded";
the Mind's word on B ("quarantine") matches the Nursery's exactly.
Then a seat-less session (the Mind still reads A "superseded" from its
own record; a third invention is made), a seated restart (A and B in
the Nursery **byte-identical** to the moment of supersession; the
seat-less invention filed on reattach; replay refused nothing), a
**second seat-less save**, and a final restart: the whole Nursery
state unchanged — **the superseded original is not resurrected**.

**Scenario 2 — supersede attempted while seat-less (6 checks).** A
seat-less `replace` returns False and marks nothing (A unmarked, still
"working" in the Mind's record). On reattach the Nursery still holds A
at "working" — the attempt did not execute — and the docketed
supersede has filed **exactly once**, as the Mind's standing request
for the pair. Completing the fence afterwards (ada + bruno requests,
one more replace) executes the same supersession, and it survives the
next restart.

**Scenario 3 — superseded claim carrying an open contradiction
(9 checks).** A is promoted, then doubted by celia (Nursery:
"disputed", one contradiction, `disputed_from` "working"). The fence
supersedes the disputed claim. **Celia's doubt travels to B exactly
once, still hers** (same contradiction id, source celia); B reads
"disputed" in the Nursery and in the Mind alike; A's spent roots
travel exactly; the Mind keeps celia's open doubt on A's own record
(history not erased) while reading A "superseded". Across a seat-less
gap and a second seat-less save, A and B are unchanged — the carried
doubt is **neither lost nor carried a second time** (the re-filed
supersede doubling the carry was the live risk; the bundle's filed
count prevents it).

**Scenario 4 — the sole-author door (2 checks).** An unpromoted,
Mind-born claim supersedes in a single `replace`; that supersession
also survives a seat-less save and reattach.

## Gates re-run alongside

- `test_seat_switch.py` (the original seat-switch regression, 11
  checks): PASS, exit 0.
- `claude-dispute-test/test_dispute.py` (standalone): PASS, exit 0.
- `mind.py` is unchanged — no fix was needed, so there is no
  candidate-fix copy. Nothing about this result is a claim about the
  pre-fix `mind.py.prefix`.

One record note: the first draft of this test failed one check
(scenario 1, the first-replace check) because the draft read the
Nursery's status *after* the whole fence sequence had completed
instead of between the two replaces. The code under test was never at
fault; the check was re-sequenced and the delivered test passes whole.
