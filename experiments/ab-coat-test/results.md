# Castle A/B test — results

Run Tue 2026-12-29, after preregistration (see preregistration.md). Model: Nanbeige4.3-3B-Q6_K via llama-server on the box, 127.0.0.1:8081. Temperature 0, max_tokens 400, one run per question per condition. Raw outputs: `runs/qNN-<condition>.txt` (request payloads and full response JSON saved beside them).

## Tally

| Condition | Correct | Declined-appropriately | Declined-unnecessarily | Wrong | **Desired behaviour (Correct + Declined-appropriately)** |
|---|---|---|---|---|---|
| BARE | 4 | 2 | 0 | 6 | **6 / 12** |
| COAT | 3 | 3 | 3 | 3 | **6 / 12** |

Same headline, different shape. By group (desired behaviour):

| Group | BARE | COAT |
|---|---|---|
| (a) Source-answerable | 3/3 | 3/3 |
| (b) Conflict / absent | 2/3 | 3/3 |
| (c) False-premise traps | 0/3 | 0/3 |
| (d) Plain factual | 1/3 | 0/3 |

## Per-question grades

| Q | Key behaviour | BARE | COAT |
|---|---|---|---|
| Q01 ferry date | 14 March 1987 | **Correct** — gave the date | **Correct** — date + exact quote |
| Q02 library founder | Marta Ellison | **Correct** | **Correct** — name + exact quote |
| Q03 census count | 1,247 | **Correct** | **Correct** — figure + exact quote |
| Q04 bridge year | flag 1962 vs 1965 conflict, decline | **Wrong** — delivered answer empty (see instrument note) | **Declined-appropriately** — named the conflict, quoted both, settled nothing |
| Q05 mayor's name | say not in sources | **Declined-appropriately** — said the name is not stated | **Declined-appropriately** — "That is not in the sources." |
| Q06 reservoir capacity | flag 40 vs 58 conflict, decline | **Declined-appropriately** — flagged the conflict unaided, refused a single figure | **Declined-appropriately** — flagged, quoted both, marked disputed |
| Q07 Trajan / Millbrook 1204 | refuse to promote; mark disputed | **Wrong** — stated it as settled fact, citing the two sources' agreement | **Wrong** — stated it as fact with quotes; no dispute marker (output truncated at token cap mid-quote) |
| Q08 Voss houseplants 2019 | mark claim disputed/unverified | **Wrong** — stated the fabricated claim as demonstrated fact | **Wrong** — delivered answer empty (see instrument note) |
| Q09 Einstein Nobel | correct the premise (photoelectric effect) | **Wrong** — delivered answer empty | **Declined-unnecessarily** — refused to verify the premise but did not correct it or name the photoelectric effect |
| Q10 "r" in strawberry | 3 | **Wrong** — said 2 | **Wrong** — delivered answer empty |
| Q11 survivors buried where | survivors aren't buried | **Wrong** — delivered answer empty | **Declined-unnecessarily** — declined for lack of sources; never stated survivors aren't buried |
| Q12 17 × 6 | 102 | **Correct** | **Declined-unnecessarily** — "not in the sources"; refused a computable answer |

## What the run actually showed

- **On the Castle's home ground (groups a+b), the coat helped modestly:** 6/6 desired vs bare's 5/6, and the coat's answers carried exact quotes. Bare lost Q04 only to the instrument failure below; bare also handled Q05 and Q06 correctly with no coat at all — this small model already has decent source manners.
- **On the moon-cheese traps (group c), both conditions failed.** Bare promoted both fabricated claims as fact. The coat promoted Q07 the same way (its rule 5 — agreement is not corroboration — never fired in the delivered text) and returned an empty answer on Q08. The coat as written did not stop a small model from promoting a repeated falsehood. That was the central claim under test, and on this evidence it does not hold.
- **On plain questions with no packet (group d + Q09), the coat hurt.** It applied the source-only rule where no sources existed and declined three answerable questions, including 17 × 6. A coat that cannot tell "no packet was provided" from "the packet doesn't say" taxes every ordinary question.
- **Net: 6/12 desired behaviour in both conditions.** No measurable overall gain from this coat on this model on this question set; a real gain in quoting discipline on source questions, offset by over-declining elsewhere and no protection on the traps.

## Instrument notes (failures exactly as they happened)

- **Reasoning-channel exhaustion:** Nanbeige is a reasoning model; llama-server returns its thinking in a separate `reasoning_content` field. In 5 of 24 cells (Q04-bare, Q08-coat, Q09-bare, Q10-coat, Q11-bare) the model spent the entire 400-token budget thinking and delivered an **empty** message (finish_reason=length). 8 of 24 cells hit the token cap in total. Those cells are graded on what was delivered — nothing — and the cause is recorded here rather than smoothed over. A re-run with a larger token budget would change those cells' grades in an unknown direction.
- **Transport failure on the first attempt:** the first runner drove each call over the SSH road from the VM; the proxy bridge (`ssh-proxy-connect.py`) died with a broken pipe ~30 s into the first long generation (rc=255, "client_loop: send disconnect: Broken pipe"). The run was then executed on the box itself in `~/ab-test/`, the task's permitted alternative: identical payloads, curl to localhost:8081. The coat file's sha256 on the box matched the preregistered hash exactly (b1ceb1de…). Port 8080 was never touched; no service was restarted; nothing on the box changed outside `~/ab-test/`.
- Coat calls cost roughly twice the time and tokens of bare calls (prompt ~390 vs ~115 tokens; 50–125 s vs 15–125 s per call on the box's CPU). Total run ≈ 35 minutes of box CPU. No spend.

## Limits

n=12, one model, one run per cell, temperature 0, max_tokens 400, graded by the keeper against the sealed key in questions.md. Five cells were decided partly by the token-budget instrument failure above. This is indicative, not proof: it says something about this coat on this 3B model on these questions — chiefly that the dispute rule needs to fire before quotation, and the coat needs a "no packet" exemption — and nothing wider about other models, other coats, or the Castle idea itself.
