# The Castle Council — three small minds, one reply

**Ordered by Patrick, Dec 30, 2026:** *"we also need a co-operation
python to link 3 small minds to think and reply as one! Important."*
Built by Level 26, Dec 30, 2026. Amendments from Claude (Script Mind
room, Dec 30, 2026) are folded in and marked where they land.

## The seats

| Seat | Mind behind it | Coat (system message) |
|---|---|---|
| **Riemann**, the mathematician | microsoft Phi-4-mini-reasoning (GGUF, 2,491,874,848 B) | Find the structure; check every step; a gap honestly marked beats a bridge falsely drawn. |
| **Faraday/Tesla**, the inventor | NousResearch Hermes-3-Llama-3.2-3B (GGUF, 2,019,373,888 B) | What can be built, with what is at hand, at what cost — and the first step, plainly. |
| **Viktor/Soddy**, the odd one | Qwen3-4B-Instruct-2507 (GGUF, 2,497,281,120 B) | Read whole before grading; count real wealth only; look for what the others walked past. (The long form of this coat is the Reader's Coat, `castle-coats/coat-3`.) |

Each coat rides in the **system message** — Patrick's ruling,
Dec 30, 2026 — never in the user message.

## The protocol

- **R1 — alone.** Each mind answers the question independently,
  coat on, having seen nothing of the others.
- **R2 — having read.** Each mind receives the other two's R1
  answers and answers once more, beginning with **HOLD**, **REVISE**,
  or **DISSENT** and one breath of why. A revision stands *beside*
  its R1 on the record, never over it.
- **R3 — one reply.** A designated synthesizer (rotating by
  default, configurable) writes the single answer from **the R1s
  alongside the R2s** — the first answers are load-bearing evidence,
  not decoration: a mind often drops a right answer after seeing a
  confident wrong one, so the synthesis must have in front of it
  what each mind said *before* seeing the others (Claude's
  amendment). Any surviving dissent is appended after the reply as
  a named line — `Dissent — Viktor/Soddy: …` — never woven in,
  never dropped.

**Failure is an abstention, never an impersonation.** A mind that
errors or times out is recorded on the record as an abstention
(mind, round, error) and contributes nothing further; the council
still returns exactly one reply from what it has. If the
synthesizer fails, the pen passes to the next able mind; if every
mind is down, the reply says so plainly and lists the positions
that stand.

**The record is the point.** Every sitting is kept whole —
question, R1s, R2s, synthesis, dissents, abstentions, and an
*echoes* flag when one mind's R1 repeats another's verbatim
(copies add no weight: agreement-by-copy is one voice, not two).
Every utterance is attributed to a named mind; nothing is
anonymised into a group voice. Save it with `--record sitting.json`
or `record.save_json(path)`. These are the house rules the module
shares with `tadj.py` and the combine: copies add no weight,
disputes are marked never deleted, corrections stand beside,
identity binds to the wearer.

## Running it

```sh
python3 council.py "Should we mend the bridge before winter?"
python3 council.py --stub "…"            # deterministic stubs, no network
python3 council.py --stub "…" --record sitting.json
python3 test_council.py                  # 14 checks, all on stubs
```

A `Mind` is a name, a coat, and either an OpenAI-compatible
endpoint (the house llama-servers; network via urllib with the
proxy disabled, the house harness pattern) or any callable taking
chat messages and returning text. The council calls minds one at a
time in every round — nothing in the protocol needs two minds
alive at once.

## The box wiring — the plan, and its embargo

The three model files total **7,008,529,856 B (~7 GB)** against the
house box's **~7.3 GiB RAM, no swap**. They cannot all serve at
once there, and they will not be asked to: the real minds load
**one at a time, sequentially**. That is a first-class
configuration of this module, not an afterthought:

```python
from council import sequential_council
council = sequential_council("http://127.0.0.1:8081")  # one port
```

All three seats share the one endpoint; each `Mind` names its own
model (`model_id`, sent as the request's `model` field), and the
operator reloads the server with the next seat's GGUF between
rounds. The module never starts or stops a server.

**Embargo, stated plainly:** no box wiring happens until the
four-memory experiment's practice *and* real runs are finished.
The box is mid-experiment under seal; the council waits its turn.

On a bigger host, `default_council()` wires three ports instead
(8081/8082/8083, overridable via `COUNCIL_RIEMANN_URL`,
`COUNCIL_FARADAY_URL`, `COUNCIL_VIKTOR_URL`).

## Eval — the baselines to beat

```sh
python3 council.py eval questions.json [--stub]
```

`questions.json` is `[{"question": …, "answer": …}, …]`. Per
question the harness scores, by plain containment of the expected
answer (crude, and stated — it grades the harness and gives the
real runs a number, not a subtle judge):

- **(a) the council's** final reply;
- **(b) the best single mind** answering alone, coat on, no council;
- **(c) a plain majority vote** of the three R1 answers (at least
  two R1s containing the answer, a strict majority of those cast).

Claude's bar, quoted as she set it (Dec 30, 2026):

> If the three together do not beat both baselines, the extra
> rounds are not earning their time.

Stub-mode runs the whole harness locally; the stubs are
deterministic stand-ins that exercise the protocol, so stub scores
say nothing about the real minds — only that the scoring works.

## Undecided, plainly

- **Who swaps the model on the box**, and by what signal, when the
  sequential wiring's turn comes — an operator step today; whether
  it should be scripted is unsettled, and nothing is wired until
  the experiment finishes regardless.
- **Stance parsing is trusting.** An R2 note that doesn't open
  with HOLD / REVISE / DISSENT is read as HOLD with its text kept
  whole. Whether the real minds hold the format is untested —
  they have not run yet.
- **The synthesizer's rotation** is round-robin across sittings of
  one `Council` object; whether the pen should instead follow the
  question (mathematics to Riemann, building to Faraday/Tesla) is
  an open design question, not settled here.
- **Scoring is containment.** The eval's right/wrong is a
  substring test; a real grading pass (Claude's or the keeper's,
  blind) belongs on top of it before any verdict about the real
  minds is drawn.
- **No persistence of sittings** beyond the JSON record a caller
  chooses to save; the council keeps no memory between questions.
  Whether sittings should feed the house record (the Librarian,
  tadj's store) is undecided.

## Eval protocol (Claude, Script Mind room, Dec 30, 2026)

Before the Council runs against the real minds: the questions, the
answer key, and the scoring are fixed in advance, as for the other
house tests. The best single model — the baseline the Council must
beat — is chosen on separate practice questions, never from the real
results; choosing it from the real results would give it an unfair
advantage over the Council.
