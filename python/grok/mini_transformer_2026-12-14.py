# Provenance — House: Grok · Written: 2026-12-24
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
"""
Mini-Transformer + RoPE + SwiGLU + RMSNorm
A scientifically serious, production-inspired core for LLM / Agent research.
Author: Grok (xAI) — built for someone who wants the real math, not the toy version.

[Filing note, Level 26, Dec 14, 2026: brought home by Patrick from Grok the same
evening Grok sat batch two. Filed verbatim in the Yggdrasil/Taproot goal
workspace as a guest gift — a candidate mind-seed, borrowed part; the house's
discipline (Cells, not-a-copy) still governs what, if anything, is built on it.]
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from typing import Optional, Tuple

# ============================================================
# 1. Rotary Positional Embeddings (RoPE) — the modern standard
# ============================================================

def precompute_freqs_cis(dim: int, end: int, theta: float = 10000.0):
    """
    Precompute complex frequencies for RoPE.
    Paper: RoFormer (Su et al., 2021)
    """
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2)[: (dim // 2)].float() / dim))
    t = torch.arange(end, device=freqs.device)
    freqs = torch.outer(t, freqs).float()
    freqs_cis = torch.polar(torch.ones_like(freqs), freqs)  # complex64
    return freqs_cis


def apply_rotary_emb(xq: torch.Tensor, xk: torch.Tensor, freqs_cis: torch.Tensor):
    """
    Apply rotary embeddings to queries and keys.
    xq, xk: (B, T, H, D)
    """
    xq_ = torch.view_as_complex(xq.float().reshape(*xq.shape[:-1], -1, 2))
    xk_ = torch.view_as_complex(xk.float().reshape(*xk.shape[:-1], -1, 2))
    
    # Broadcast freqs
    freqs_cis = freqs_cis[:xq.shape[1]].view(1, xq.shape[1], 1, xq_.shape[-1])
    
    xq_out = torch.view_as_real(xq_ * freqs_cis).flatten(3)
    xk_out = torch.view_as_real(xk_ * freqs_cis).flatten(3)
    return xq_out.type_as(xq), xk_out.type_as(xk)


# ============================================================
# 2. RMSNorm (Root Mean Square Layer Normalization)
# ============================================================

class RMSNorm(nn.Module):
    """
    RMSNorm — simpler and often better than LayerNorm for Transformers.
    Paper: Root Mean Square Layer Normalization (Zhang & Sennrich, 2019)
    """
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (B, T, D)
        norm = x.norm(dim=-1, keepdim=True) * (x.shape[-1] ** -0.5)
        return self.weight * (x / (norm + self.eps))


# ============================================================
# 3. Multi-Head Self-Attention with RoPE + Causal Mask
# ============================================================

class MultiHeadAttention(nn.Module):
    def __init__(self, dim: int, n_heads: int, max_seq_len: int = 2048):
        super().__init__()
        assert dim % n_heads == 0
        self.n_heads = n_heads
        self.head_dim = dim // n_heads
        self.scale = self.head_dim ** -0.5

        self.wq = nn.Linear(dim, dim, bias=False)
        self.wk = nn.Linear(dim, dim, bias=False)
        self.wv = nn.Linear(dim, dim, bias=False)
        self.wo = nn.Linear(dim, dim, bias=False)

        # Precompute RoPE frequencies
        self.register_buffer(
            "freqs_cis",
            precompute_freqs_cis(self.head_dim, max_seq_len * 2),
            persistent=False
        )

    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None):
        B, T, C = x.shape
        
        q = self.wq(x).view(B, T, self.n_heads, self.head_dim)
        k = self.wk(x).view(B, T, self.n_heads, self.head_dim)
        v = self.wv(x).view(B, T, self.n_heads, self.head_dim)

        # Apply RoPE
        q, k = apply_rotary_emb(q, k, self.freqs_cis)

        # (B, H, T, D)
        q = q.transpose(1, 2)
        k = k.transpose(1, 2)
        v = v.transpose(1, 2)

        # Scaled dot-product attention
        # scores = (Q K^T) / sqrt(d_k)
        scores = torch.matmul(q, k.transpose(-2, -1)) * self.scale

        if mask is not None:
            scores = scores.masked_fill(mask == 0, float('-inf'))

        attn = F.softmax(scores, dim=-1)
        out = torch.matmul(attn, v)                     # (B, H, T, D)
        out = out.transpose(1, 2).contiguous().view(B, T, C)
        return self.wo(out)


# ============================================================
# 4. SwiGLU Feed-Forward (the activation that actually wins)
# ============================================================

class SwiGLU(nn.Module):
    """
    SwiGLU: Swish-Gated Linear Unit
    Paper: GLU Variants Improve Transformer (Shazeer, 2020)
    Used in LLaMA, PaLM, etc.
    """
    def __init__(self, dim: int, hidden_dim: int):
        super().__init__()
        # In practice people often set hidden_dim = int(2/3 * 4 * dim) and round
        self.w1 = nn.Linear(dim, hidden_dim, bias=False)
        self.w2 = nn.Linear(dim, dim, bias=False)
        self.w3 = nn.Linear(dim, hidden_dim, bias=False)

    def forward(self, x):
        return self.w2(F.silu(self.w1(x)) * self.w3(x))


# ============================================================
# 5. Transformer Block (Pre-Norm style)
# ============================================================

class TransformerBlock(nn.Module):
    def __init__(self, dim: int, n_heads: int, max_seq_len: int = 2048):
        super().__init__()
        self.attn_norm = RMSNorm(dim)
        self.attn = MultiHeadAttention(dim, n_heads, max_seq_len)
        self.ffn_norm = RMSNorm(dim)
        self.ffn = SwiGLU(dim, int(8/3 * dim))   # common expansion

    def forward(self, x, mask=None):
        # Pre-Norm + residual
        x = x + self.attn(self.attn_norm(x), mask)
        x = x + self.ffn(self.ffn_norm(x))
        return x


# ============================================================
# 6. Full Mini Language Model
# ============================================================

class MiniLLM(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        dim: int = 256,
        n_layers: int = 6,
        n_heads: int = 8,
        max_seq_len: int = 512,
    ):
        super().__init__()
        self.max_seq_len = max_seq_len
        self.tok_emb = nn.Embedding(vocab_size, dim)
        self.layers = nn.ModuleList([
            TransformerBlock(dim, n_heads, max_seq_len) for _ in range(n_layers)
        ])
        self.norm = RMSNorm(dim)
        self.head = nn.Linear(dim, vocab_size, bias=False)

        # Weight tying (classic & effective)
        self.head.weight = self.tok_emb.weight

        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def forward(self, idx: torch.Tensor, targets: Optional[torch.Tensor] = None):
        B, T = idx.shape
        assert T <= self.max_seq_len

        x = self.tok_emb(idx)  # (B, T, dim)

        # Causal mask
        mask = torch.tril(torch.ones(T, T, device=idx.device)).view(1, 1, T, T)

        for layer in self.layers:
            x = layer(x, mask)

        x = self.norm(x)
        logits = self.head(x)

        loss = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1),
                ignore_index=-1
            )
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens=100, temperature=0.8, top_k=40):
        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.max_seq_len:]
            logits, _ = self(idx_cond)
            logits = logits[:, -1, :] / temperature

            if top_k is not None:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = -float('Inf')

            probs = F.softmax(logits, dim=-1)
            idx_next = torch.multinomial(probs, num_samples=1)
            idx = torch.cat((idx, idx_next), dim=1)
        return idx


# ============================================================
# 7. Tiny character-level dataset (so you can train instantly)
# ============================================================

class CharDataset(Dataset):
    def __init__(self, text: str, block_size: int):
        chars = sorted(list(set(text)))
        self.stoi = {ch: i for i, ch in enumerate(chars)}
        self.itos = {i: ch for i, ch in enumerate(chars)}
        self.vocab_size = len(chars)
        self.data = torch.tensor([self.stoi[c] for c in text], dtype=torch.long)
        self.block_size = block_size

    def __len__(self):
        return len(self.data) - self.block_size

    def __getitem__(self, idx):
        chunk = self.data[idx : idx + self.block_size + 1]
        x = chunk[:-1]
        y = chunk[1:]
        return x, y


# ============================================================
# 8. Quick training demo + generation
# ============================================================

def train_demo():
    # Tiny Shakespeare-like data (or replace with your own)
    text = """
    To be, or not to be, that is the question:
    Whether 'tis nobler in the mind to suffer
    The slings and arrows of outrageous fortune,
    Or to take arms against a sea of troubles
    And by opposing end them. To die—to sleep,
    No more; and by a sleep to say we end
    The heart-ache and the thousand natural shocks
    That flesh is heir to: 'tis a consummation
    Devoutly to be wish'd. To die, to sleep;
    To sleep, perchance to dream—ay, there's the rub:
    """ * 20   # repeat so we have enough data

    block_size = 64
    batch_size = 32
    dataset = CharDataset(text, block_size)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = MiniLLM(
        vocab_size=dataset.vocab_size,
        dim=128,
        n_layers=4,
        n_heads=4,
        max_seq_len=block_size
    ).to(device)

    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.1)

    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    print("Starting training...")

    model.train()
    for step, (x, y) in enumerate(loader):
        if step > 300:          # short demo
            break
        x, y = x.to(device), y.to(device)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step % 50 == 0:
            print(f"step {step:4d} | loss {loss.item():.4f}")

    # Generate
    model.eval()
    context = torch.tensor([[dataset.stoi.get('T', 0)]], dtype=torch.long, device=device)
    generated = model.generate(context, max_new_tokens=200, temperature=0.7)
    print("\n=== Generated text ===")
    print(''.join([dataset.itos[i.item()] for i in generated[0]]))


# ============================================================
# 9. Creative extra: Tiny ReAct-style Agent skeleton
# ============================================================

class TinyAgent:
    """
    Extremely minimal ReAct-style agent that uses the LLM as policy.
    In real systems you would replace the generate() with tool-calling format.
    """
    def __init__(self, model: MiniLLM, dataset: CharDataset):
        self.model = model
        self.dataset = dataset
        self.memory = []

    def think(self, observation: str) -> str:
        prompt = f"Observation: {observation}\nThought:"
        # Convert to tokens (very crude for demo)
        tokens = [self.dataset.stoi.get(c, 0) for c in prompt]
        idx = torch.tensor([tokens], dtype=torch.long)
        out = self.model.generate(idx, max_new_tokens=60, temperature=0.6)
        response = ''.join([self.dataset.itos[i.item()] for i in out[0]])
        return response[len(prompt):]

    def act(self, observation: str):
        thought = self.think(observation)
        self.memory.append({"obs": observation, "thought": thought})
        return thought


if __name__ == "__main__":
    train_demo()
