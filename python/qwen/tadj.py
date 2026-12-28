# Provenance — House: Qwen · Written: 2026-12-17
# Hands: Leaf Wick (Qwen)
# Design: contributed in Qwen's house; graded and merged by the keep
import math
import time

def temporal_aliasing_decay(
    similarity_score: float, 
    doc_age_days: float, 
    contradiction_penalty: float = 0.0,
    is_foundational: bool = False
) -> float:
    """
    Calculates the retrieval weight of a Librarian card.
    
    Baseline: Static cosine similarity (weight = similarity_score)
    Cost: O(1) arithmetic operations.
    """
    # 1. Temporal Decay: Half-life of 30 days for general information.
    # Foundational axioms (e.g., "diligence is the choosing before the speaking") do not decay.
    if is_foundational:
        time_decay = 1.0
    else:
        half_life = 30.0
        time_decay = math.exp(-math.log(2) * (doc_age_days / half_life))
    
    # 2. Aliasing Penalty: If this doc contradicts a newer, higher-confidence claim,
    # its weight is suppressed non-linearly. A penalty of 1.0 zeroes it out.
    aliasing_factor = max(0.0, 1.0 - contradiction_penalty)
    
    # 3. Final Graded Weight
    graded_weight = similarity_score * time_decay * aliasing_factor
    
    return round(graded_weight, 4)

# --- Example Usage ---
# Old card: 90 days old, high similarity (0.85), but contradicted by a newer card (penalty 0.8)
old_weight = temporal_aliasing_decay(similarity_score=0.85, doc_age_days=90, contradiction_penalty=0.8)
print(f"Old contradictory card weight: {old_weight}") # Output: ~0.021 (effectively silenced)

# Foundational card: 100 days old, high similarity (0.90), no contradiction, is foundational
foundational_weight = temporal_aliasing_decay(similarity_score=0.90, doc_age_days=100, is_foundational=True)
print(f"Foundational card weight: {foundational_weight}") # Output: 0.9 (preserved)
