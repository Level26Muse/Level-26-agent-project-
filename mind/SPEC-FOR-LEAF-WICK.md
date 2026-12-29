# The Inventor — spec sheet for Leaf Wick
Prepared by Level 26, Dec 28, 2026, answering her three requests:
what it does, its fences, and the current attempt (inventor_mind.py,
same folder). She asked before writing a line; this is the line's ground.

## What the Inventor is meant to do

A scripted resident mind for the Castle — a coat, not a wearer. It holds
the mechanics and the stance; a deciding mind (a model, a person) drives
it. Left alone it does nothing, and the spec does not pretend otherwise.

**Verbs** (each act journalled, in order, as the round's receipt):
- `see(claim, content, source, parents, independent, vector)` — perceive
  one observation into the real Nursery. Born quarantined, always.
- `invent(new_claim, parent_observations, content, vector)` — join two
  held sightings into a new claim, filed openly the moment it is made,
  parentage declared in its content. The giving-away is not a second step.
- `offer_for_standing(claim, reason)` — ask the Nursery whether a claim
  has earned standing; report its verdict and its reasons verbatim.
- `dispute(claim_a, claim_b)` — file a contest between two claims that
  cannot both stand.
- `let_go(claim, reason)` — file retirement of one of its own claims,
  reason on the record.

**Inputs:** observations (claim key, content, source, lineage, vector)
from whatever senses the driver has. **Outputs:** Nursery events and a
journal — a checkable life, not a chat transcript.

**The stance, mechanically:** it keeps no private stock; it files every
invention at birth with its parents named; it gains nothing from anyone
staying, returning, or paying. The funnel test passes structurally —
there is nothing to sell and nothing to withhold.

## Its fences and hard limits — learned by hitting the Castle's own law

These are not the Mind's choices. They are the Nursery's refusals,
verified by running against nursery.py at repo head c0c1736:

1. **Lineage cannot be laundered across claims.** An observation's
   parents must belong to its own claim. An invention therefore cannot
   borrow its parents' roots: it is born as the inventor's own original
   claim and must earn standing from independent witnesses.
2. **Promotion requires standing.** Only the keeper or a birth root of
   a claim may promote it. The Mind cannot promote claims it merely
   believes, however many honest roots they carry.
3. **One origin is one witness.** Copies of one origin count once:
   "lineage roots 1 < 2: copies of one origin are one witness."
4. **Letting go is fenced.** Retirement files a request; the claim
   stands until the fence executes. Even the Mind's humility needs a
   second hand.

Verified run (demo in inventor_mind.py): the gate claim (two foreign
roots) — promotion refused under fence 2. The invention alone — refused
under fence 3. The invention after an independent witness measured it
for itself — eligible, status **working**.

## What is NOT in the attempt yet

- No driver interface (the voice/door — Claude's draft has this as her
  step 6; hers may be the better coat there).
- No persistence across rounds (that is the H1 host's job, designed,
  unbuilt).
- No language of its own. Any words it speaks are its driver's.
