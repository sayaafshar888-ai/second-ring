"""Train the small intent network and save it as JSON, so Python and the browser run the same weights."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.engine import tokens
from training.messages import INTENTS, TRAIN, TEST, HARD, rows

HIDDEN, EPOCHS, LR, DECAY = 10, 300, 0.05, 2e-3

def vocab_of(data):
    seen = {}
    for t, _ in data:
        for w in set(tokens(t)):
            seen[w] = seen.get(w, 0) + 1
    return sorted(w for w, n in seen.items() if n >= 2)

def encode(data, vocab):
    idx = {w: i for i, w in enumerate(vocab)}
    X = np.zeros((len(data), len(vocab)))
    for r, (t, _) in enumerate(data):
        for w in set(tokens(t)):
            if w in idx: X[r, idx[w]] = 1
    return X / np.sqrt(np.maximum(X.sum(1, keepdims=True), 1))

def fit(data, seed=7):
    rng = np.random.default_rng(seed)
    vocab = vocab_of(data); X = encode(data, vocab); y = np.array([c for _, c in data])
    P = [rng.normal(0, .3, (len(vocab), HIDDEN)), np.zeros(HIDDEN), rng.normal(0, .3, (HIDDEN, len(INTENTS))), np.zeros(len(INTENTS))]
    m, v = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P]
    Y = np.eye(len(INTENTS))[y]
    for t in range(1, EPOCHS + 1):
        H = np.tanh(X @ P[0] + P[1]); Z = H @ P[2] + P[3]
        S = np.exp(Z - Z.max(1, keepdims=True)); S /= S.sum(1, keepdims=True)
        d = (S - Y) / len(y); dh = (d @ P[2].T) * (1 - H ** 2)
        G = [X.T @ dh + DECAY * P[0], dh.sum(0), H.T @ d + DECAY * P[2], d.sum(0)]
        for i, g in enumerate(G):
            m[i] = .9 * m[i] + .1 * g; v[i] = .999 * v[i] + .001 * g * g
            P[i] = P[i] - LR * (m[i] / (1 - .9 ** t)) / (np.sqrt(v[i] / (1 - .999 ** t)) + 1e-8)
    return vocab, P

def predict(vocab, P, data):
    H = np.tanh(encode(data, vocab) @ P[0] + P[1])
    return (H @ P[2] + P[3]).argmax(1)

if __name__ == "__main__":
    train, test, hard = rows(TRAIN), rows(TEST), rows(HARD)
    vocab, P = fit(train)
    pred = predict(vocab, P, test); y = np.array([c for _, c in test])
    hp, hy = predict(vocab, P, hard), np.array([c for _, c in hard])
    # Fold accuracy on the training set is used as the second, independent check.
    order = np.random.default_rng(1).permutation(len(train)); hits = 0
    for f in range(5):
        hold = set(order[f::5].tolist())
        vv, PP = fit([r for i, r in enumerate(train) if i not in hold])
        h = [r for i, r in enumerate(train) if i in hold]
        hits += int((predict(vv, PP, h) == np.array([c for _, c in h])).sum())
    report = dict(train=len(train), test=len(test), test_correct=int((pred == y).sum()), fold_correct=hits,
                  hard=len(hard), hard_correct=int((hp == hy).sum()),
                  hard_emergencies=int((hy == 0).sum()), hard_emergencies_found=int(((hp == 0) & (hy == 0)).sum()),
                  emergencies=int((y == 0).sum()), emergencies_found=int(((pred == 0) & (y == 0)).sum()),
                  misses=[dict(text=t, said=INTENTS[p], was=INTENTS[c]) for (t, c), p in zip(test + hard, np.concatenate([pred, hp])) if p != c])
    model = dict(intents=INTENTS, vocab=vocab, w1=P[0].round(4).tolist(), b1=P[1].round(4).tolist(),
                 w2=P[2].round(4).tolist(), b2=P[3].round(4).tolist(), report=report)
    (ROOT / "web/model.json").write_text(json.dumps(model, separators=(",", ":")))
    print(json.dumps(report, indent=1), len(vocab))
