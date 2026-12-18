"""Logistic regression and fraud metrics in plain Python, for Part 7."""
import math
import random


def fsum_naive(values):
    """Add floats left to right. Python 3.12 made sum() of floats more exact
    (compensated), so sum() gives different last bits on 3.11 and 3.12+, and a
    trained model's weights would differ by version. A plain loop gives the
    same result on every version."""
    total = 0.0
    for v in values:
        total += v
    return total


def dot(w, x):
    total = 0.0
    for a, b in zip(w, x):
        total += a * b
    return total


def matrix(rows, names):
    return [[r[n] for n in names] for r in rows]


class Scaler:
    def fit(self, X):
        n = len(X)
        cols = list(zip(*X))
        self.mean = [fsum_naive(c) / n for c in cols]
        self.std = [math.sqrt(fsum_naive((v - m) ** 2 for v in c) / n) or 1.0 for c, m in zip(cols, self.mean)]
        return self

    def transform(self, X):
        return [[(v - m) / s for v, m, s in zip(row, self.mean, self.std)] for row in X]


def sigmoid(z):
    """1 / (1 + e^-z), computed so that it never overflows and never rounds a
    very low score to exactly 0 (ties would scramble the ranking)."""
    if z < 0:
        e = math.exp(z)
        return e / (1.0 + e)
    return 1.0 / (1.0 + math.exp(-z))


class Logistic:
    """Logistic regression trained by stochastic gradient descent.
    loss: 'log' (plain log loss), 'weighted' (frauds count `pos_weight` times),
    or 'focal' (-alpha (1 - p_correct) ** gamma * log p_correct, with alpha
    weighting frauds and 1 - alpha honest transactions)."""

    def __init__(self, loss="log", pos_weight=50.0, gamma=2.0, alpha=0.25, lr=0.05, epochs=3, l2=1e-4, seed=0):
        self.loss, self.pos_weight, self.gamma, self.alpha = loss, pos_weight, gamma, alpha
        self.lr, self.epochs, self.l2, self.seed = lr, epochs, l2, seed

    def fit(self, X, y):
        rng = random.Random(self.seed)
        d = len(X[0])
        self.w, self.b = [0.0] * d, 0.0
        order = list(range(len(X)))
        for epoch in range(self.epochs):
            rng.shuffle(order)
            lr = self.lr / (1 + epoch)
            for i in order:
                x, t = X[i], y[i]
                p = sigmoid(self.b + dot(self.w, x))
                g = p - t                                      # gradient of log loss wrt the score
                if self.loss == "weighted" and t == 1:
                    g *= self.pos_weight
                elif self.loss == "focal":                     # derivative of focal loss wrt the score
                    a, gm = self.alpha, self.gamma
                    if t == 1:
                        g = a * (1 - p) ** gm * (gm * p * math.log(max(p, 1e-12)) + p - 1)
                    else:
                        g = (1 - a) * p ** gm * (p - gm * (1 - p) * math.log(max(1 - p, 1e-12)))
                self.b -= lr * g
                for j in range(d):
                    self.w[j] -= lr * (g * x[j] + self.l2 * self.w[j])
        return self

    def score(self, X):
        return [sigmoid(z) for z in self.decision(X)]

    def decision(self, X):
        """The linear score b + w.x, before the sigmoid: ranks without ties."""
        return [self.b + dot(self.w, x) for x in X]


# ---------------------------------------------------------------- metrics

def pr_auc(y, s):
    """Average precision: precision at each threshold, weighted by the frauds
    that threshold adds. Equal scores share one threshold, so the result does
    not depend on how ties happen to be ordered."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    hits, positives, ap, k = 0, sum(y), 0.0, 0
    while k < len(order):
        j = k
        while j < len(order) and s[order[j]] == s[order[k]]:
            j += 1
        new = sum(y[i] for i in order[k:j])
        hits += new
        ap += new * hits / j
        k = j
    return ap / positives if positives else 0.0


def roc_auc(y, s):
    """Probability that a random fraud scores above a random honest transaction."""
    order = sorted(range(len(s)), key=lambda i: s[i])
    rank_sum, pos = 0.0, 0
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and s[order[j + 1]] == s[order[i]]:
            j += 1
        avg_rank = (i + j) / 2 + 1
        for k in range(i, j + 1):
            if y[order[k]]:
                rank_sum += avg_rank
                pos += 1
        i = j + 1
    neg = len(y) - pos
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg) if pos and neg else 0.5


def at_threshold(y, s, threshold):
    tp = sum(1 for t, p in zip(y, s) if t and p >= threshold)
    fp = sum(1 for t, p in zip(y, s) if not t and p >= threshold)
    fn = sum(y) - tp
    return tp, fp, fn


def best_cost(y, s, amounts, friction=500, recover=1):
    """Expected cost at the cheapest threshold: missed fraud costs its amount;
    a flagged honest transaction costs `friction` (a call, a delay, an angry
    customer). Returns (cost, threshold, caught, flagged honest)."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    missed = sum(a for t, a in zip(y, amounts) if t)
    best = (missed, 1.0, 0, 0)
    caught = fp = 0
    for k, i in enumerate(order):
        if y[i]:
            missed -= amounts[i] * recover
            caught += 1
        else:
            fp += 1
        cost = missed + fp * friction
        if cost < best[0] and (k + 1 == len(order) or s[order[k + 1]] != s[i]):
            best = (cost, s[i], caught, fp)
    return best
