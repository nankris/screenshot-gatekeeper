"""Metrics and family-stratified bootstrap for the recorded predictions."""
import numpy as np


def macro_f1(y, pred, labels):
    scores = []
    for label in labels:
        tp = np.sum((y == label) & (pred == label))
        denom = 2 * tp + np.sum((y != label) & (pred == label)) + np.sum((y == label) & (pred != label))
        scores.append(2 * tp / denom if denom else 0.0)
    return float(np.mean(scores))


def ece(conf, correct, bins=15):
    groups = np.minimum((conf * bins).astype(int), bins - 1)
    return float(sum(np.mean(groups == i) * abs(np.mean(conf[groups == i]) - np.mean(correct[groups == i])) for i in range(bins) if np.any(groups == i)))


def brier(probs, y):
    return float(np.mean(np.sum((probs - np.eye(probs.shape[1])[y]) ** 2, axis=1)))


def bootstrap(statistic, n, strata=None, samples=2000, seed=0):
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)] if strata is not None else [np.arange(n)]
    values = [statistic(np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])) for _ in range(samples)]
    return [float(statistic(np.arange(n))), *map(float, np.percentile(values, [2.5, 97.5]))]


def fmt_ci(values, percent=False):
    p, lo, hi = values
    return f'{p:.1%} [{lo * 100:.1f}, {hi * 100:.1f}]' if percent else f'{p:.3f} [{lo:.3f}, {hi:.3f}]'
