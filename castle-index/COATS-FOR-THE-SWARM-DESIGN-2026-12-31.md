# Coats for the Swarm — and the Learning Loop

**Design paper, Dec 31, 2026 (evening).** Patrick's idea, stated in chat at 19:59 CST and written up at his word. Status: **design only — joins the rulings pile; builds nothing; displaces nothing.** §9 and the street's frozen test set stand ahead of it in the queue.

## The idea in Patrick's words

"Our coats could be this? A swarm of many beautifully inspired 'coats' is our Muscles! Billions of training is fail, We learn friend! We need a 'Learning' python code! We need birds and bees many of them speed and fast they are! A fast gathering system, a swarm of peer minds, & our council of 3! We made coats we find more and a use for them! Maybe they are for the swarm?"

## The claim

A **coat** is a taught capability packet: small, written, inspectable, swappable. It gives a mind a capability it was not built with, without weights and without training. The house already runs coats at two sizes without having named them one species:

- **Tenant size (settled):** the patron coats ride in the system message of the three borrowed models (Patrick's ruling, Dec 30; coats stand, Dec 31). A coat there is prose: role, patrons, discipline.
- **Bird size (proven tonight, unnamed until now):** the birds' lessons files. Sort's first lesson — `frankenstein → mary shelley, 1818` — changed Sort's behaviour on every run after it landed. That is a coat at small size: a taught line that a paper mind wears.

The proposal: **generalise the bird size across the swarm.** Every bee and bird wears a coat — a named role plus its taught lessons — so the swarm is not identical copies voting, but a crew of specialists, each only as strong as what it has been taught, each correctable by editing a file.

## The Learning loop — the organ the idea needs

A coat that never grows is a costume. The growth mechanism is the loop Claude named as the Mind's missing piece, restated by her tonight as a condition: *a correction on file is only storage; it becomes learning when it is found again and changes a later answer.*

The Learning module (Python, no weights) is that loop made general, out of the parts the birds already prove by hand:

1. **Attempt** — every bird/bee attempt is recorded (the birds' `*_attempts.jsonl` is the prototype).
2. **Correction** — a correction arrives from a named source (the record, the keeper, a grader, the council) and is filed against the attempt, never over it.
3. **Lesson** — the correction distils into the coat: a line the wearer loads on its next attempt.
4. **Re-ask** — old missed questions are re-asked in new words (Claude's test, tonight); a lesson counts as learned only when the re-ask answers differently *and* rightly.
5. **Standing** — lessons carry their source and date; a lesson contradicted by the record is retired by the same road it arrived on.

## The anatomy (Patrick's metaphor, labelled)

- **Coats are fibres** — taught capability, one wearer at a time.
- **The swarm is the muscle mass** — many fibres, fast because each is small Python with no model to load; the gathering system is its quickest limb.
- **The council of three is the hand** — conclusion and judgment stay where they already live: the swarm concludes by quorum mathematics (swarm_math, weighted by fidelity), or the packet rises to the council.

## What this answers, and what it does not

- **It answers Grok's cut of the swarm** (Dec 31): his charge was that the swarm's identity is unproven — bare voters with nothing to distinguish them. A bee wearing a taught, named, inspectable coat *has* an identity, checkable in a file. The cut's other half (defect density) stands untouched by this paper.
- **It does not manufacture synthesis.** A coat gives a wearer a skill someone taught it. Nothing here lets a packet conclude itself; the council and the tenants keep that job. The paper claims muscle, not a second brain.
- **It inherits the known year-two risk:** Qwen's I/O contention and manifest-latency warnings apply with more force to many wearers loading many coats; the coat format must stay small and the loading lazy. Named here so the build meets it on purpose.

## Open questions — for the pile, not settled here

1. **Coat format at swarm size:** reuse the birds' lessons schema as-is, or a stricter form (role + lessons + provenance per line)?
2. **Who may teach:** the keeper only, or any mind whose correction is verified against the record first? (The examiners'-road discipline suggests: corrections enter coats only after home verification.)
3. **Do coats themselves carry standing?** A coat is a claim about how to behave; whether coats pass through the Nursery like claims, or live lighter as tools, is a design ruling.
4. **One coat or many per wearer:** a bee with three coats is three specialists in one body — simpler swarm, muddier identity. Grok's identity question cuts both ways here.

## Place in the queue

Design only. Ahead of it: the §9 ruling, the street's frozen ten-question test (protocol accepted from Claude, Dec 31), the v10 candidate spec. When its turn comes, the first build slice is the Learning loop over the three birds — the smallest swarm that can prove it.
