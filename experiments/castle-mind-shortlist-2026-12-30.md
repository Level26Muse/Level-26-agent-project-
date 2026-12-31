# Three coats, three minds — small-model shortlist for the box
Researched Dec 30, 2026 at Patrick's word ("3 coats 3 minds, maybe you need different small minds… let me know what fits and works good in our little box"). Sources: Hugging Face model cards and GGUF repos, makers' published benchmark tables, third-party GGUF size trackers (ggufmodels/zxo/deskgpu). Maker numbers are labelled maker's; nothing here was run on the box yet — every pick still has to pass the house way: preregistered bare-vs-coat, on the box, before a seat is declared.

## The box envelope (measured on the box, Dec 30, 2026)
- OVH VPS-2: 4 CPU cores, no GPU, 7,489 MB RAM, no swap, 46 GB disk free.
- Taproot (Bienenelfe-Mini, port 8080) stays resident. Seat models rotate one at a time beside him.
- Comfortable class: GGUF Q4_K_M / Q6_K files of ~1.6–3.7 GB. A 7B at Q4_K_M (4.7 GB) fits alone but crowds Taproot.
- Tempo measured on this box: Nanbeige Q6_K ≈ 4 tok/s on the experiment's long generations. Thinking models multiply their token appetite; budgets must be capped, as the A/B rerun's context wall taught.

## The picks (Level 26's lean, for Patrick to rule on)

### Mathematician — Phi-4-mini-reasoning (Microsoft, 3.8B)
- AIME 57.5, MATH-500 94.6, GPQA Diamond 52.0 (Microsoft's table; in that same table it edges DeepSeek-R1-Distill-Qwen-7B's AIME 53.3 at half the weight).
- Q4_K_M ≈ 2.5 GB, 128K context, MIT license.
- Runner-up: Qwen3-4B-Thinking-2507 — AIME25 81.3 and IFEval 87.4 (Qwen's own numbers), Q4_K_M 2.63 GB, Apache-2.0 — but it always thinks and Qwen recommends 131K+ context for its reasoning; on 4 cores its chains would eat the night unless hard-capped. The honest heavyweight alternative: R1-Distill-Qwen-7B (AIME 2024 55.5, MATH-500 92.8, Q4_K_M 4.7 GB) — fits, slowly, and crowds Taproot.
- Also on file: Phi-4-mini-instruct (the non-reasoning sibling) — MATH 64.0, GSM8K 88.6, MIT; Microsoft's own card says pair it with search/RAG when facts matter.

### Inventor — Hermes 3 (NousResearch, Llama-3.2-3B)
- The steerability specialist: a full fine-tune built for persona control, roleplay, structured output and ChatML system-prompt obedience — the trait a coat most needs is being *inhabitable*, and this family is famous for exactly that.
- Q4_K_M 2.0 GB, 128K context, Llama-3 license. Older brain (2024, Llama-3.2-3B class) — it will propose vividly and know less; the Nursery and the mathematician check what it invents.
- Alternative: Liquid AI LFM2-2.6B — hybrid convolution/attention built for CPU, ~2× decode/prefill speed vs Qwen3 (Liquid's claim), IFEval 79.56, GSM8K 82.41, 32K context, Q4 ≈ 1.6 GB (estimated). Custom LFM license; Liquid itself recommends fine-tuning it for narrow uses. The tempo pick if the inventor seat becomes high-volume.

### The odd one (Viktor — reads whole, or declines to grade) — Qwen3-4B-Instruct-2507
- 256K native context, non-thinking mode (won't burn budget reasoning), Apache-2.0, Q4_K_M 2.5 GB. KV cache 144 KB/token at fp16: run it at 16K context beside Taproot (≈2.3 GB KV) — far beyond the length of anything the Castle actually asks it to read whole (letters, drafts, files of a few thousand tokens).
- In-house alternative: the incumbent Nanbeige4.3-3B itself — released Dec 8, 2026, Apache-2.0, listed at 524K context with strong long-context retrieval in third-party comparisons (AA-LCR 79.1; its GPQA figure on the same page looks inflated and is NOT verified). Already on the box, zero download.
- Considered and passed: Gemma 3 4B — 128K and multimodal, but weak long-context retrieval in comparisons and a custom Gemma license with conditions.

### The control stays
Nanbeige4.3-3B remains the A/B subject and the four-memory experiment's engine. Claude's experiment is sealed; changing its engine mid-run would void the design. The three new minds are for the three coats, tested the same preregistered way before any seat is declared.

## Cost if Patrick says go
Phi-4-mini-reasoning Q4_K_M ~2.5 GB + Hermes-3 Q4_K_M 2.0 GB + Qwen3-4B-Instruct-2507 Q4_K_M 2.5 GB ≈ 7 GB of downloads against 46 GB free. No other cost; all licenses permit house research use.
