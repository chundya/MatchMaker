#!/usr/bin/env python3
"""Predictor for Kalyan open/close anks (0-9 each) + jodi.

Every method here was historically claimed as a "matrix"/pattern method by
chart analysts. Each outputs a probability distribution over anks 0-9 for
open and close, learned from history strictly before the target date.
Nothing here can beat fair-random odds if draws are independent - the
validation harness measures that honestly.

Methods:
  freq     - frequency of each ank over a lookback window
  recency  - gap-weighted: anks absent longer get boosted ("due" theory)
  markov   - first-order transition matrix on anks (last draw's anks)
  dayfreq  - per-weekday ank frequencies (Monday anks differ from Friday's?)
  combo    - recency of open-ank->close-ank pairs inside the last draw
"""
import math
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A

SMOOTH = 0.5  # Laplace smoothing weight


def anks(rows):
    """[(date, open_ank, close_ank)] for valid draws, chronological."""
    out = []
    for r in rows:
        if r["open"].isdigit() and r["close"].isdigit() and len(r["open"]) == 3:
            oa = sum(int(c) for c in r["open"]) % 10
            ca = sum(int(c) for c in r["close"]) % 10
            out.append((r["date"], oa, ca))
    return out


def dist_from_counts(counts, total_slots=10):
    """Laplace-smoothed probability distribution over 0-9."""
    n = sum(counts.values())
    return {d: (counts.get(d, 0) + SMOOTH) / (n + SMOOTH * total_slots)
            for d in range(10)}


# ------------------------------------------------------------- methods

def method_freq(history, lookback=200):
    h = anks(history)[-lookback:]
    return {"open": dist_from_counts(Counter(o for _, o, _ in h)),
            "close": dist_from_counts(Counter(c for _, _, c in h))}


def method_recency(history, lookback=200):
    """'Due' theory: longer absent -> higher weight. Pure gambler's fallacy,
    included because chart analysts use it; validation will judge it."""
    h = anks(history)[-lookback:]
    pos_o, pos_c = {}, {}
    for i, (_, o, c) in enumerate(h):
        pos_o[o] = i
        pos_c[c] = i
    n = len(h)
    wo = {d: 1.0 + (n - pos_o.get(d, -1)) if d in pos_o else 2.0 for d in range(10)}
    wc = {d: 1.0 + (n - pos_c.get(d, -1)) if d in pos_c else 2.0 for d in range(10)}
    so, sc = sum(wo.values()), sum(wc.values())
    return {"open": {d: wo[d] / so for d in range(10)},
            "close": {d: wc[d] / sc for d in range(10)}}


def method_markov(history, lookback=400):
    h = anks(history)[-lookback:]
    if len(h) < 2:
        return method_freq(history)
    counts = {d: Counter() for d in range(10)}
    for (_, o1, c1), (_, o2, c2) in zip(h, h[1:]):
        counts[o1][o2] += 1
        counts[c1][c2] += 1
    last = h[-1]
    po = dist_from_counts(counts[last[1]])
    pc = dist_from_counts(counts[last[2]])
    return {"open": po, "close": pc}


def method_dayfreq(history, lookback=500):
    """Per-weekday frequencies: the target day's own weekday history."""
    if not history:
        return method_freq(history)
    # weekday of the draw right after the last history row
    last_date = date.fromisoformat(history[-1]["date"])
    target_wd = (last_date + timedelta(days=1)).weekday()  # 0=Mon
    same_day = [r for r in history if date.fromisoformat(r["date"]).weekday() == target_wd]
    same_day = same_day[-lookback:]
    if len(same_day) < 30:
        return method_freq(history)
    return {"open": dist_from_counts(Counter(sum(int(c) for c in r["open"]) % 10
                                             for r in same_day if r["open"].isdigit()
                                             and len(r["open"]) == 3)),
            "close": dist_from_counts(Counter(sum(int(c) for c in r["close"]) % 10
                                              for r in same_day if r["close"].isdigit()
                                              and len(r["close"]) == 3))}


def method_family(history, lookback=200):
    """Panna-family recency: which ank-sums appeared in recent pannas."""
    h = history[-lookback:]
    counts_o, counts_c = Counter(), Counter()
    for r in h:
        if r["open"].isdigit() and len(r["open"]) == 3:
            counts_o[sum(int(c) for c in r["open"]) % 10] += 1
        if r["close"].isdigit() and len(r["close"]) == 3:
            counts_c[sum(int(c) for c in r["close"]) % 10] += 1
    return {"open": dist_from_counts(counts_o),
            "close": dist_from_counts(counts_c)}


METHODS = {
    "freq": method_freq,
    "recency": method_recency,
    "markov": method_markov,
    "dayfreq": method_dayfreq,
    "family": method_family,
}

# Default ensemble weights (updated by validate.py tuning if desired)
WEIGHTS = {"freq": 1.0, "recency": 0.7, "markov": 1.0,
           "dayfreq": 0.8, "family": 0.9}


def ensemble(history, weights=None):
    """Blend all methods into one distribution per side."""
    weights = weights or WEIGHTS
    acc = {"open": [0.0] * 10, "close": [0.0] * 10}
    wsum = 0.0
    for name, fn in METHODS.items():
        d = fn(history)
        w = weights.get(name, 0.0)
        if w <= 0:
            continue
        wsum += w
        for side in ("open", "close"):
            for dig in range(10):
                acc[side][dig] += w * d[side][dig]
    for side in ("open", "close"):
        s = sum(acc[side])
        acc[side] = [p / s for p in acc[side]]
    return {"open": dict(enumerate(acc["open"])),
            "close": dict(enumerate(acc["close"]))}


def top_k(dist, k=3):
    """Best-k digits sorted by probability."""
    return [d for d, _ in sorted(dist.items(), key=lambda kv: -kv[1])[:k]]


def predict_next_draw(history, k=3, weights=None):
    """Predict the draw following the last history row.

    Returns dict with target date, per-method distributions, ensemble
    top-k anks for open/close, derived jodi candidates, and the honest
    chance of each level of being right.
    """
    ens = ensemble(history, weights)
    per_method = {name: fn(history) for name, fn in METHODS.items()}
    last_date = date.fromisoformat(history[-1]["date"])
    target = last_date + timedelta(days=1)
    while target.weekday() > 5:  # skip Sunday
        target += timedelta(days=1)
    # if the last draw was Sat, next is Mon (+2); else next day
    if last_date.weekday() == 5:
        target = last_date + timedelta(days=2)

    open_top = top_k(ens["open"], k)
    close_top = top_k(ens["close"], k)

    # jodi candidates: cross product of top-3 open x top-3 close = 9 jodis
    jodis = []
    for o in open_top:
        for c in close_top:
            jodis.append((o * 10 + c,
                          ens["open"][o] * ens["close"][c]))

    # honest chances under independence (fair-random baseline)
    chance = {
        "open_in_top3": 0.30, "open_in_top1": 0.10,
        "close_in_top3": 0.30, "close_in_top1": 0.10,
        "jodi_in_9": 0.09, "jodi_exact_top1": 0.01,
    }

    return {
        "target_date": target.isoformat(),
        "per_method": per_method,
        "ensemble": ens,
        "open_top": open_top,
        "close_top": close_top,
        "jodis": sorted(jodis, key=lambda x: -x[1])[:9],
        "chance": chance,
    }


# ------------------------------------------------------------- validation

def walk_forward_validate(rows, test_from="2024-01-01", k=3):
    """Score every method + ensemble on all draws from test_from onward.

    For each test draw, methods see only prior history. Metrics: top-1 and
    top-3 accuracy per side, vs the fair baseline (10% / 30%).
    """
    rows = [r for r in rows if r["open"].isdigit() and len(r["open"]) == 3
            and r["close"].isdigit() and len(r["close"]) == 3]
    truth = {r["date"]: (sum(int(c) for c in r["open"]) % 10,
                         sum(int(c) for c in r["close"]) % 10) for r in rows}
    dates = sorted(truth)
    test_dates = [d for d in dates if d >= test_from]

    names = list(METHODS) + ["ensemble"]
    scores = {n: {"o1": 0, "o3": 0, "c1": 0, "c3": 0, "n": 0} for n in names}

    for d in test_dates:
        hist = [r for r in rows if r["date"] < d]
        if len(hist) < 200:
            continue
        to, tc = truth[d]
        preds = {n: fn(hist) for n, fn in METHODS.items()}
        preds["ensemble"] = ensemble(hist)
        for n, pr in preds.items():
            ot, ct = top_k(pr["open"], k), top_k(pr["close"], k)
            scores[n]["o1"] += (to == ot[0])
            scores[n]["o3"] += (to in ot)
            scores[n]["c1"] += (tc == ct[0])
            scores[n]["c3"] += (tc in ct)
            scores[n]["n"] += 1
    return scores


if __name__ == "__main__":
    rows = A.load_rows()
    # validate over the last ~2 years of draws
    scores = walk_forward_validate(rows, test_from="2025-01-01")
    print(f"{'method':10} {'n':>5} {'open@1':>7} {'open@3':>7} {'close@1':>8} {'close@3':>8}")
    for n, s in sorted(scores.items(), key=lambda kv: -(kv[1]['o3'] + kv[1]['c3'])):
        if s["n"]:
            print(f"{n:10} {s['n']:>5} {s['o1']/s['n']:>7.1%} {s['o3']/s['n']:>7.1%} "
                  f"{s['c1']/s['n']:>8.1%} {s['c3']/s['n']:>8.1%}")
    print("(baselines: @1 = 10%, @3 = 30%)")
