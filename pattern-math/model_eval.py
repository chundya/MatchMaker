#!/usr/bin/env python3
"""Walk-forward model evaluation: log-loss + top-1/top-3, by era.

Every candidate sees only draws before the target draw (sequence order).
Log-loss is the primary metric: it rewards calibrated probabilities and
punishes overconfidence, unlike top-3 hit rate alone. Uniform log-loss
is ln(10) = 2.3026; a model that cannot beat it out-of-sample has no
demonstrated signal, whatever its top-3 rate looks like in one window.

Usage: python3 model_eval.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A
import predictor as P

ERAS = [("2018-2020", "2018-01-01", "2021-01-01"),
        ("2021-2023", "2021-01-01", "2024-01-01"),
        ("2024-2026", "2024-01-01", "9999-12-31"),
        ("2025+", "2025-01-01", "9999-12-31"),
        ("ALL 2018+", "2018-01-01", "9999-12-31")]


def shrink(pred, lam):
    """Blend a prediction toward uniform; lam=1 keeps it, 0 is uniform."""
    return {side: {d: lam * p + (1 - lam) * 0.1
                   for d, p in pred[side].items()}
            for side in ("open", "close")}


def repeat_boost(history, boost=0.02):
    """Uniform plus a boost for yesterday's anks repeating."""
    h = P.anks(history)
    out = {"open": {d: 0.1 for d in range(10)},
           "close": {d: 0.1 for d in range(10)}}
    if h:
        for side, idx in (("open", 1), ("close", 2)):
            last = h[-1][idx]
            out[side] = {d: 0.1 - boost / 9 for d in range(10)}
            out[side][last] = 0.1 + boost
    return out


CANDIDATES = {
    "uniform": lambda h: {"open": {d: 0.1 for d in range(10)},
                          "close": {d: 0.1 for d in range(10)}},
    "freq200": lambda h: P.method_freq(h, 200),
    "freq500": lambda h: P.method_freq(h, 500),
    "recency": P.method_recency,
    "markov": P.method_markov,
    "dayfreq": P.method_dayfreq,
    "family": P.method_family,
    "repeat+2pt": repeat_boost,
    "ensemble": P.ensemble,
    "ensemble_shrunk50": lambda h: shrink(P.ensemble(h), 0.5),
    "freq500_shrunk50": lambda h: shrink(P.method_freq(h, 500), 0.5),
}


def evaluate(rows):
    rows = [r for r in rows if r["open"].isdigit() and len(r["open"]) == 3
            and r["close"].isdigit() and len(r["close"]) == 3]
    # scores[era][candidate] = [n, o3, c3, logloss_sum]
    scores = {era: {c: [0, 0, 0, 0.0] for c in CANDIDATES}
              for era, _, _ in ERAS}
    for i, row in enumerate(rows):
        if i < 500:
            continue
        eras = [e for e, lo, hi in ERAS if lo <= row["date"] < hi]
        if not eras:
            continue
        hist = rows[:i]
        to = sum(int(c) for c in row["open"]) % 10
        tc = sum(int(c) for c in row["close"]) % 10
        for name, fn in CANDIDATES.items():
            pr = fn(hist)
            ll = (-math.log(max(pr["open"][to], 1e-12))
                  - math.log(max(pr["close"][tc], 1e-12))) / 2
            o3 = to in P.top_k(pr["open"], 3)
            c3 = tc in P.top_k(pr["close"], 3)
            for era in eras:
                s = scores[era][name]
                s[0] += 1
                s[1] += o3
                s[2] += c3
                s[3] += ll
    return scores


def main():
    scores = evaluate(A.load_rows())
    for era, _, _ in ERAS:
        print(f"\n== {era} ==")
        print(f"{'model':20} {'n':>5} {'open@3':>7} {'close@3':>8} {'logloss':>8}")
        ranked = sorted(scores[era].items(),
                        key=lambda kv: kv[1][3] / max(kv[1][0], 1))
        for name, (n, o3, c3, ll) in ranked:
            if n:
                print(f"{name:20} {n:>5} {o3/n:>7.1%} {c3/n:>8.1%} "
                      f"{ll/n:>8.4f}")
    print("\nbaselines: @3 = 30%, uniform logloss = 2.3026")
    return 0


if __name__ == "__main__":
    sys.exit(main())
