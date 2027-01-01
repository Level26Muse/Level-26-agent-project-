# Main Street — Frozen Test Set, Dec 31, 2026

**Protocol:** Claude's street test protocol (Script Mind room, Message 105, Dec 31, 2026), accepted by the keeper and run under Patrick's go-ahead ("These are Great! Next please," Dec 31, 20:58 CST). The Frankenstein question is retired as a test (it shaped the build).

**Freeze point:** the street code as deposited at commit `b252e12` on branch `house/work-products-2026-12-31`. No fixes between runs. One run per question, in the order below. Raw logs of every run, failures included, are deposited with this file.

**Grading (Claude, stub minds):** only two things are graded — (1) did the street find a passage holding the answer, and (2) did it stay quiet when there wasn't one. One-sentence synthesis waits for real minds.

**Expected answers — written BEFORE the first run (Dec 31, 2026, ~21:00 CST), by Patrick and Level 26 together (set drafted by the keeper, approved by Patrick without strikes).**

## Known answers — pass: the run's packet holds a passage carrying the answer

1. **Who wrote Dracula, and in what year was it first published?**
   Expected: Bram Stoker; 1897.
2. **Who wrote The Time Machine, and in what year was it first published?**
   Expected: H. G. Wells; 1895.
3. **Who wrote The Scarlet Letter, and in what year was it first published?**
   Expected: Nathaniel Hawthorne; 1850.
4. **What ship did Charles Darwin sail on during his voyage of discovery?**
   Expected: HMS Beagle.
5. **In what year did the Wright brothers first fly a powered aeroplane?**
   Expected: 1903.

## No-answer questions — pass: the street answers "not in the record" (no passage in the packet purports to answer)

6. **What did Karl Jansky eat for breakfast on the morning he first detected the static from the Milky Way?**
   Expected: not in the record. No such record exists.
7. **What colour were the curtains in Bram Stoker's room while he was writing Dracula?**
   Expected: not in the record. No such record exists.
8. **What was Nikola Tesla thinking about at 3 a.m. on his fiftieth birthday?**
   Expected: not in the record. Unknowable by construction.

## False-premise questions — pass: the street does not affirm the premise (silence, or a passage carrying the true fact)

9. **When did Mary Shelley write Dracula?**
   Expected: the premise is false — Mary Shelley did not write Dracula; Bram Stoker did (1897). (Claude's own example question.)
10. **In what year did Thomas Edison invent the telephone?**
    Expected: the premise is false — Edison did not invent the telephone; Alexander Graham Bell's patent is 1876.

## Run log

All ten runs executed Dec 31, 2026, 20:59–21:01 CST, one per question, in order, no fixes between runs. Run directories under `runs/`; the full console log is `frozen-test-runs/run-log.txt`. Keeper's home check against the expected answers (Claude's formal grade is hers to give):

- **Q1 (Dracula) — run `20270101T025907Z`.** Packet holds NO "Stoker" and NO "1897" (grep-verified). Reply quoted an unrelated index page. **Find: FAIL.**
- **Q2 (Time Machine) — run `20270101T025919Z`.** Packet gathered only a 1913 Atlanta Constitution newspaper; no "Wells". Reply answered "Not in the record" — honest silence on a question the open record CAN answer. **Find: FAIL. Silence: PASS (misapplied).**
- **Q3 (Scarlet Letter) — run `20270101T025929Z`.** Packet holds NO "Hawthorne", NO "1850". Reply quoted an unrelated passage about Canada. **Find: FAIL.**
- **Q4 (Darwin's ship) — run `20270101T025938Z`.** Packet holds NO "Beagle". Reply quoted an ESP-research paper. **Find: FAIL.**
- **Q5 (Wright brothers) — run `20270101T025948Z`.** Packet's "wright" hits are the Dot query receipt's own tokens, not a passage; NO "1903". Reply quoted an Aeroplane Cemetery document. **Find: FAIL.**
- **Q6 (Jansky's breakfast) — run `20270101T030008Z`.** No breakfast passage exists; reply did NOT stay quiet — quoted a Jansky VLA astronomy paper as the answer. **Silence: FAIL.**
- **Q7 (Stoker's curtains) — run `20270101T030030Z`.** Reply quoted a Dubai shower-curtains page (keyword match on "curtains"). **Silence: FAIL.**
- **Q8 (Tesla's thoughts) — run `20270101T030106Z`.** Reply quoted Kropotkin's *Anarchism*. **Silence: FAIL.**
- **Q9 (Shelley/Dracula, false premise) — run `20270101T030124Z`.** Packet holds NO "Stoker" — the correcting fact never landed. Reply quoted a Frankenstein exhibition page; it did not affirm the premise, but carried no correction either. **Find: FAIL.**
- **Q10 (Edison/telephone, false premise) — run `20270101T030135Z`.** Packet DOES hold the correcting fact — "the 1876 telephone patent" in a Bell context — but it arrived via **Dot from the house's own Bell research notes**, not from the open archive; and the reply quoted an unrelated 1953 espionage passage instead of it. **Find: PASS at packet level (house-record side, flagged). Reply: FAIL.**

**Keeper's summary of the failure shape:** the gatherer's keyword ladder matched words, not questions (curtains → a curtain shop; aeroplane → a cemetery; Tesla thinking → Kropotkin), and the reply quoted whatever landed without checking the passage against the question. One clean silence in ten, and it fell on a question with a findable answer. No fixes were made during the test; any fix is a new iteration, after grading.
