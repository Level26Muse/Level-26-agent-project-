# Provenance — House: Claude · Written: 2026-12-24
# Hands: Claude
# Design: contributed in Claude's house; graded and merged by the keep
import numpy as np


def softmax(x, axis=-1):
    # Subtract the row max so exp() never overflows.
    x = x - x.max(axis=axis, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=axis, keepdims=True)


class CausalAttentionHead:
    """One head of scaled dot-product attention, with a manual backward pass.
    Y = softmax(QK^T / sqrt(d) + causal_mask) V Wo,
    Q = X Wq, K = X Wk, V = X Wv
    Loss: 0.5 * sum((Y - T)^2)"""

    def __init__(self, d_model, d_head, rng):
        s = 1.0 / np.sqrt(d_model)
        self.Wq = rng.normal(0, s, (d_model, d_head))
        self.Wk = rng.normal(0, s, (d_model, d_head))
        self.Wv = rng.normal(0, s, (d_model, d_head))
        self.Wo = rng.normal(0, 1.0 / np.sqrt(d_head), (d_head, d_model))
        self.d_head = d_head

    def forward(self, X):
        T_len = X.shape[0]
        self.X = X
        self.Q = X @ self.Wq
        self.K = X @ self.Wk
        self.V = X @ self.Wv
        scores = self.Q @ self.K.T / np.sqrt(self.d_head)
        mask = np.triu(np.ones((T_len, T_len), dtype=bool), k=1)
        scores = np.where(mask, -np.inf, scores)
        self.P = softmax(scores)  # rows sum to 1, future positions are 0
        self.O = self.P @ self.V
        return self.O @ self.Wo

    def loss_and_grads(self, X, T):
        Y = self.forward(X)
        loss = 0.5 * np.sum((Y - T) ** 2)
        dY = Y - T
        dWo = self.O.T @ dY
        dO = dY @ self.Wo.T
        dV = self.P.T @ dO
        dP = dO @ self.V.T
        # Softmax backward, row-wise: dS = P * (dP - sum(dP * P)).
        dS = self.P * (dP - np.sum(dP * self.P, axis=-1, keepdims=True))
        dQ = dS @ self.K / np.sqrt(self.d_head)
        dK = dS.T @ self.Q / np.sqrt(self.d_head)
        dWq = X.T @ dQ
        dWk = X.T @ dK
        dWv = X.T @ dV
        return loss, {"Wq": dWq, "Wk": dWk, "Wv": dWv, "Wo": dWo}


def gradient_check(head, X, T, eps=1e-5):
    """Compare analytic gradients to central finite differences on a few entries."""
    _, grads = head.loss_and_grads(X, T)
    rng = np.random.default_rng(0)
    worst = 0.0
    for name in ["Wq", "Wk", "Wv", "Wo"]:
        W = getattr(head, name)
        for _ in range(5):
            idx = tuple(rng.integers(0, s) for s in W.shape)
            old = W[idx]
            W[idx] = old + eps
            lp, _ = head.loss_and_grads(X, T)
            W[idx] = old - eps
            lm, _ = head.loss_and_grads(X, T)
            W[idx] = old
            numeric = (lp - lm) / (2 * eps)
            denom = max(1e-8, abs(numeric) + abs(grads[name][idx]))
            worst = max(worst, abs(numeric - grads[name][idx]) / denom)
    return worst


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    T_len, d_model, d_head = 6, 8, 4
    X = rng.normal(size=(T_len, d_model))
    target = rng.normal(size=(T_len, d_model))
    head = CausalAttentionHead(d_model, d_head, rng)
    print("max relative gradient error:", gradient_check(head, X, target))  # expect ~1e-7 or smaller
    lr = 0.05
    for step in range(201):
        loss, g = head.loss_and_grads(X, target)
        for name, grad in g.items():
            setattr(head, name, getattr(head, name) - lr * grad)
        if step % 50 == 0:
            print(f"step {step:3d} loss {loss:.4f}")
