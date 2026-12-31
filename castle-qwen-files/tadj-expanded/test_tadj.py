#!/usr/bin/env python3
# Provenance — House: Qwen · Written: 2026-12-30
# Hands: Level 26 (expansion tests, at Patrick's order)
# Design: pins and breaks for the Castle line; see the build record
"""Tests for the expanded tadj.py.

Qwen's two documented examples must still return their documented
values, and the store must honour the house rules: foundational cards
do not decay; a contradicted card's weight falls and the card is
marked disputed, not deleted; copies never stack; a corrected card
stays in the record, struck through, its weight fallen.

Exit integrity in the saj style: PASS means exit 0, any FAIL exits
nonzero — a return code that cannot fail certifies nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tadj import CardStore, temporal_aliasing_decay

_FAILURES = []
_CHECKS = 0

def _check(name, cond):
    global _CHECKS
    _CHECKS += 1
    if not cond:
        _FAILURES.append(name)
    print(f'{"PASS" if cond else "FAIL"}  {name}')

DAY = 86400.0
T0 = 1_700_000_000.0   # a fixed epoch, so ages are exact

def main():
    # --- Qwen's two documented examples, unchanged ---
    w_old = temporal_aliasing_decay(similarity_score=0.85, doc_age_days=90,
                                    contradiction_penalty=0.8)
    _check("original example: old contradicted card ~0.021", abs(w_old - 0.021) < 0.001)
    w_found = temporal_aliasing_decay(similarity_score=0.90, doc_age_days=100,
                                      is_foundational=True)
    _check("original example: foundational card 0.9", w_found == 0.9)

    # --- expansion guards ---
    _check("guards: similarity clamped, negative age counts as 0",
           temporal_aliasing_decay(1.7, -5) == 1.0)
    _check("guards: penalty clamped at 1 zeroes the weight",
           temporal_aliasing_decay(0.5, 0, contradiction_penalty=3.0) == 0.0)

    # --- foundational cards do not decay ---
    s = CardStore()
    f = s.register_card("diligence is the choosing", lineage="root://keep",
                        similarity=0.9, foundational=True, ts=T0)
    _check("foundational card does not decay",
           s.weight(f, now=T0 + 1000 * DAY) == 0.9)

    # --- contradiction: weight falls, card marked disputed, not deleted ---
    s2 = CardStore()
    a = s2.register_card("the sky is green", lineage="root://a",
                         similarity=0.9, confidence=0.4, ts=T0)
    before = s2.weight(a, now=T0)
    b = s2.register_card("the sky is blue", lineage="root://b",
                         similarity=0.9, confidence=0.9, ts=T0 + DAY)
    s2.record_contradiction(a, b)
    after = s2.weight(a, now=T0)
    _check("contradicted card's weight falls", after < before)
    _check("contradicted card is disputed, not deleted",
           s2.get(a) is not None and s2.get(a)["status"] == "disputed")

    # --- copies never stack ---
    s3 = CardStore()
    c1 = s3.register_card("learn be nice share", lineage="root://x",
                          similarity=0.8, ts=T0)
    w1 = s3.weight(c1, now=T0)
    c2 = s3.register_card("learn be nice share", lineage="root://x",
                          similarity=0.8, ts=T0)
    _check("a copy returns the same card", c1 == c2 and len(s3.cards()) == 1)
    _check("a copy adds no weight", s3.weight(c1, now=T0) == w1)

    # --- correction: record stays visible, weight fallen, link both ways ---
    s4 = CardStore()
    d = s4.register_card("the meeting is on tuesday", lineage="root://y",
                         similarity=0.8, ts=T0)
    w_before = s4.weight(d, now=T0)
    new = s4.correct_card(d, "the meeting is on wednesday",
                          new_key="the meeting is on wednesday", ts=T0)
    rows = {r["card_id"]: r for r in s4.rank(now=T0)}
    _check("corrected card stays in the record",
           s4.get(d) is not None and s4.get(d)["status"] == "corrected")
    _check("corrected card remains in rank, struck, weight fallen",
           rows[d]["struck"] and rows[d]["weight"] < w_before)
    _check("correction stands beside, linked both ways",
           s4.get(new)["corrects"] == d and s4.get(d)["corrected_by"] == new)

    # --- Qwen's pin (her grade, Dec 30, 2026): a corrected challenger
    # loses suppression power — a corrected lie must not keep
    # silencing the truth at full strength ---
    s5 = CardStore()
    target = s5.register_card("the meeting is on tuesday", lineage="root://a",
                              similarity=0.8, confidence=0.5, ts=T0)
    challenger = s5.register_card("the meeting is on wednesday", lineage="root://b",
                                  similarity=0.9, confidence=0.9, ts=T0 + DAY)
    s5.record_contradiction(target, challenger)
    penalty_before = s5.contradiction_penalty(s5.get(target))
    s5.correct_card(challenger, "the meeting is on thursday", ts=T0 + 2 * DAY)
    penalty_after = s5.contradiction_penalty(s5.get(target))
    _check("corrected challenger loses suppression power",
           penalty_after < penalty_before)

    # --- Qwen's correct_claim (her ruling, Dec 30, 2026): correction is
    # a claim-level act — every lineage holding the claim is corrected ---
    s6 = CardStore()
    trio = [s6.register_card("the bridge is safe", lineage=f"root://{x}",
                             similarity=0.9, confidence=0.8, ts=T0) for x in "abc"]
    new_claim = s6.correct_claim("the bridge is safe", "the bridge is unsafe",
                                 new_key="the bridge is unsafe", ts=T0 + DAY)
    _check("correct_claim corrects every lineage",
           all(s6.get(t)["status"] == "corrected" for t in trio))
    _check("correct_claim links all three to the new card",
           all(s6.get(t)["corrected_by"] == new_claim for t in trio))
    rows6 = s6.rank(now=T0 + DAY)
    _check("correct_claim: the new card stands above the struck three",
           rows6[0]["card_id"] == new_claim
           and all(r["struck"] for r in rows6[1:4]))

    print(f"tadj tests: {_CHECKS - len(_FAILURES)}/{_CHECKS} PASS")
    if _FAILURES:
        print("FAILURES:", "; ".join(_FAILURES))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
