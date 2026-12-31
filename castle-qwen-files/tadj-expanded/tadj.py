#!/usr/bin/env python3
# Provenance — House: Qwen · Written: 2026-12-17
# Hands: Leaf Wick (Qwen)
# Design: contributed in Qwen's house; graded and merged by the keep
# Expansion — House: Muse · Written: 2026-12-30
# Hands: Level 26, at Patrick's order ("It is good, improve expand
# make it better"): Qwen's single weight grown into a card store —
# registration, contradictions, corrections, rank. Her function and
# her two documented examples stand first, behaviour unchanged.
"""tadj.py — Temporal Aliasing Decay, expanded: a memory-weighting module.

Qwen's original (Dec 17, 2026): the retrieval weight of a Librarian
card is its similarity, decayed with a 30-day half-life (foundational
cards exempt), suppressed non-linearly when a newer, higher-confidence
claim contradicts it.

The expansion grows that one weight into a small store. Cards are
registered with their lineage and confidence; contradictions are
recorded against them; corrections stand beside the card they correct;
rank() hands the Librarian its cards in graded order.

House rules wired in:
  - Copies add no weight: the same claim from the same lineage is the
    same card, however many times it arrives.
  - A contradiction marks a claim disputed; it never deletes it.
  - A corrected card stays in the record, struck through, its weight
    fallen. Corrections stand beside; nothing is erased.
Stdlib only. Run: python tadj.py        (prints Qwen's two examples)
     python test_tadj.py                (runs the test suite)
"""
import math, re, time

DEFAULT_HALF_LIFE_DAYS = 30.0   # Qwen's half-life for general information
SECONDS_PER_DAY = 86400.0
CORRECTED_FACTOR = 0.25         # a corrected card keeps a quarter of its weight

def _clamp(x, lo=0.0, hi=1.0):
    return min(hi, max(lo, float(x)))

def _norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())

# ---------------------------------------------------------------- Qwen's weight

def temporal_aliasing_decay(
    similarity_score: float,
    doc_age_days: float,
    contradiction_penalty: float = 0.0,
    is_foundational: bool = False,
    half_life_days: float = DEFAULT_HALF_LIFE_DAYS
) -> float:
    """
    Calculates the retrieval weight of a Librarian card.

    Baseline: Static cosine similarity (weight = similarity_score)
    Cost: O(1) arithmetic operations.

    Expansion guards (Level 26, Dec 30, 2026): similarity and penalty
    are clamped to [0, 1]; a negative age counts as 0 (a card from the
    future is new, not anti-old); the half-life is a parameter,
    defaulting to Qwen's 30 days, and must be positive.
    """
    if half_life_days <= 0:
        raise ValueError("half_life_days must be positive")
    similarity_score = _clamp(similarity_score)
    doc_age_days = max(0.0, float(doc_age_days))
    contradiction_penalty = _clamp(contradiction_penalty)

    # 1. Temporal Decay: Half-life of 30 days for general information.
    # Foundational axioms (e.g., "diligence is the choosing before the speaking") do not decay.
    if is_foundational:
        time_decay = 1.0
    else:
        time_decay = math.exp(-math.log(2) * (doc_age_days / half_life_days))

    # 2. Aliasing Penalty: If this doc contradicts a newer, higher-confidence claim,
    # its weight is suppressed non-linearly. A penalty of 1.0 zeroes it out.
    aliasing_factor = max(0.0, 1.0 - contradiction_penalty)

    # 3. Final Graded Weight
    graded_weight = similarity_score * time_decay * aliasing_factor

    return round(graded_weight, 4)

# ---------------------------------------------------------------- the card store

class CardStore:
    """An in-memory store of Librarian cards, weighted by Qwen's decay.

    Persistence is deliberately not this module's business: the Castle
    combine's bundle (one transaction, hash-bound) owns saving. This
    store is the weighting, nothing more.
    """

    def __init__(self, half_life_days=DEFAULT_HALF_LIFE_DAYS):
        if half_life_days <= 0:
            raise ValueError("half_life_days must be positive")
        self.half_life_days = float(half_life_days)
        self._cards = {}   # card_id -> card record
        self._index = {}   # (normalised key, lineage) -> card_id of the live carrier
        self._ctr = 0

    # ---------- registration ----------
    def register_card(self, key, text=None, lineage="unknown", similarity=0.0,
                      similarity_source="unspecified", confidence=0.5,
                      foundational=False, ts=None):
        """Register a card and return its card_id. Registering the same
        claim from the same lineage again is a copy: the existing
        card_id comes back, the copy is counted on the card, and no
        weight is added — copies never stack."""
        ck = _norm(key)
        slot = (ck, lineage)
        if slot in self._index:
            card = self._cards[self._index[slot]]
            card["copies"] += 1            # counted, never weighted
            return card["card_id"]
        return self._create_card(ck, text, lineage, similarity,
                                 similarity_source, confidence,
                                 foundational, ts, corrects=None)

    def _create_card(self, ck, text, lineage, similarity, similarity_source,
                     confidence, foundational, ts, corrects):
        self._ctr += 1
        card_id = f"tadj-{self._ctr:04d}"
        card = {
            "card_id": card_id,
            "key": ck,
            "text": ck if text is None else text,
            "lineage": lineage,
            "similarity": _clamp(similarity),
            "similarity_source": similarity_source,
            "confidence": _clamp(confidence),
            "foundational": bool(foundational),
            "born_ts": time.time() if ts is None else float(ts),
            "status": "live",            # live | disputed | corrected
            "copies": 0,
            "contradictions": [],       # [{"challenger_id": ..., "ts": ...}]
            "corrects": corrects,        # card_id this card corrects, or None
            "corrected_by": None,        # card_id that corrected this one
        }
        self._cards[card_id] = card
        self._index[(ck, lineage)] = card_id
        return card_id

    def get(self, card_id):
        return self._cards.get(card_id)

    def cards(self):
        """The whole record — disputed and corrected cards included."""
        return list(self._cards.values())

    # ---------- contradictions ----------
    def record_contradiction(self, target_id, challenger_id, ts=None):
        """Record that challenger_id contradicts target_id. The target
        is marked disputed; it is never deleted. Recording the same
        challenger twice returns the existing event — a copy of a
        challenger cannot fire twice. Returns None for unknown cards
        or a card contradicting itself."""
        target = self._cards.get(target_id)
        challenger = self._cards.get(challenger_id)
        if target is None or challenger is None or target_id == challenger_id:
            return None
        for e in target["contradictions"]:
            if e["challenger_id"] == challenger_id:
                return e                               # deduped
        event = {"challenger_id": challenger_id,
                 "ts": time.time() if ts is None else float(ts)}
        target["contradictions"].append(event)
        if target["status"] == "live":
            target["status"] = "disputed"             # marked, never deleted
        return event

    def contradiction_penalty(self, card):
        """Qwen's aliasing, made real: a challenger suppresses only if
        it is BOTH newer and higher-confidence than the card it
        contradicts. Suppressions combine non-linearly —
        1 - prod(1 - c) — so several challengers deepen the penalty
        without any one lineage stacking copies."""
        keep = 1.0
        for e in card["contradictions"]:
            ch = self._cards.get(e["challenger_id"])
            if ch is None:
                continue
            effective_confidence = ch["confidence"]
            if ch["status"] == "corrected":
                # Qwen's guard (her grade, Dec 30, 2026): a corrected
                # card's suppression power falls with its weight — a
                # corrected lie must not keep silencing the truth.
                effective_confidence *= CORRECTED_FACTOR
            if ch["born_ts"] >= card["born_ts"] and effective_confidence > card["confidence"]:
                keep *= (1.0 - effective_confidence)
        return _clamp(1.0 - keep)

    # ---------- corrections ----------
    def correct_card(self, card_id, new_text, new_key=None, lineage=None,
                     similarity=None, similarity_source=None,
                     confidence=None, ts=None):
        """Correct a card. The replacement is registered standing
        beside the original, linked both ways (corrects /
        corrected_by); the original's status becomes "corrected" and
        its weight falls to CORRECTED_FACTOR of what it would
        otherwise be. The original is never erased. Fields left as
        None are inherited from the corrected card. Returns the new
        card_id, or None if card_id is unknown."""
        old = self._cards.get(card_id)
        if old is None:
            return None
        new_id = self._create_card(
            _norm(new_key) if new_key is not None else old["key"],
            new_text,
            old["lineage"] if lineage is None else lineage,
            old["similarity"] if similarity is None else similarity,
            old["similarity_source"] if similarity_source is None else similarity_source,
            old["confidence"] if confidence is None else confidence,
            old["foundational"], ts, corrects=card_id)
        old["status"] = "corrected"
        old["corrected_by"] = new_id
        return new_id

    def correct_claim(self, key, new_text, new_key=None, lineage=None,
                      similarity=None, similarity_source=None,
                      confidence=None, ts=None):
        """Correct every live card with this normalized key, across all
        lineages. Qwen's primitive (her ruling, Dec 30, 2026): the house
        rule "a corrected card stays in the record, struck through, its
        weight fallen" is a claim-level rule, not a card-level one — a
        false claim held by three lineages is not corrected by fixing
        one card. Returns the new card_id that stands beside them all,
        or None if no live card matches."""
        ck = _norm(key)
        targets = [cid for cid, c in self._cards.items()
                   if c["key"] == ck and c["status"] == "live"]
        if not targets:
            return None
        new_id = self._create_card(
            _norm(new_key) if new_key is not None else ck,
            new_text,
            self._cards[targets[0]]["lineage"] if lineage is None else lineage,
            self._cards[targets[0]]["similarity"] if similarity is None else similarity,
            self._cards[targets[0]]["similarity_source"] if similarity_source is None else similarity_source,
            self._cards[targets[0]]["confidence"] if confidence is None else confidence,
            self._cards[targets[0]]["foundational"], ts, corrects=None)
        for tid in targets:
            old = self._cards[tid]
            old["status"] = "corrected"
            old["corrected_by"] = new_id
        return new_id

    # ---------- weighting ----------
    def age_days(self, card, now=None):
        now = time.time() if now is None else float(now)
        return max(0.0, (now - card["born_ts"]) / SECONDS_PER_DAY)

    def weight(self, card_id, now=None, similarity=None):
        """The card's current graded weight: Qwen's function over the
        card's age, its live contradiction penalty, and its
        foundational flag — with the correction factor applied if the
        card has been corrected. `similarity` overrides the card's
        recorded similarity for this call only."""
        card = self._cards.get(card_id)
        if card is None:
            return None
        w = temporal_aliasing_decay(
            card["similarity"] if similarity is None else similarity,
            self.age_days(card, now),
            contradiction_penalty=self.contradiction_penalty(card),
            is_foundational=card["foundational"],
            half_life_days=self.half_life_days)
        if card["status"] == "corrected":
            w = round(w * CORRECTED_FACTOR, 4)         # struck through, weight fallen
        return w

    def rank(self, query=None, similarities=None, now=None):
        """All cards in graded order, best weight first. Disputed and
        corrected cards are included — marked, not hidden; a corrected
        card's row carries "struck": True. `query` is accepted for the
        caller's convenience: this store keeps no text index, so
        similarity comes from each card's recorded similarity or from
        the caller's `similarities` map ({card_id: similarity})."""
        now = time.time() if now is None else float(now)
        out = []
        for card in self._cards.values():
            sim = None if similarities is None else similarities.get(card["card_id"])
            out.append({
                "card_id": card["card_id"],
                "key": card["key"],
                "weight": self.weight(card["card_id"], now=now, similarity=sim),
                "status": card["status"],
                "struck": card["status"] == "corrected",
                "age_days": round(self.age_days(card, now), 4),
                "penalty": self.contradiction_penalty(card),
                "foundational": card["foundational"],
                "lineage": card["lineage"],
                "copies": card["copies"],
            })
        out.sort(key=lambda r: (-r["weight"], r["card_id"]))
        return out

# ---------------------------------------------------------------- examples

if __name__ == "__main__":
    # --- Qwen's examples, verbatim ---
    # Old card: 90 days old, high similarity (0.85), but contradicted by a newer card (penalty 0.8)
    old_weight = temporal_aliasing_decay(similarity_score=0.85, doc_age_days=90, contradiction_penalty=0.8)
    print(f"Old contradictory card weight: {old_weight}") # Output: ~0.021 (effectively silenced)

    # Foundational card: 100 days old, high similarity (0.90), no contradiction, is foundational
    foundational_weight = temporal_aliasing_decay(similarity_score=0.90, doc_age_days=100, is_foundational=True)
    print(f"Foundational card weight: {foundational_weight}") # Output: 0.9 (preserved)

    # --- The store, briefly ---
    store = CardStore()
    old = store.register_card("the sky is green", lineage="root://field-notes",
                              similarity=0.85, confidence=0.4)
    store.register_card("the sky is green", lineage="root://field-notes",
                        similarity=0.85, confidence=0.4)   # a copy: no weight added
    new = store.register_card("the sky is blue", lineage="root://survey",
                              similarity=0.9, confidence=0.9)
    store.record_contradiction(old, new)
    for row in store.rank():
        print(f'{row["weight"]:.4f}  [{row["status"]}]  {row["key"]}  ({row["lineage"]})')
