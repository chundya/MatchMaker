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
        if (r["open"].isdigit() and r["close"].isdigit()
                and len(r["open"]) == 3 and len(r["close"]) == 3):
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
    h = anks(history[-lookback * 2:])[-lookback:]
    return {"open": dist_from_counts(Counter(o for _, o, _ in h)),
            "close": dist_from_counts(Counter(c for _, _, c in h))}


def method_recency(history, lookback=200):
    """'Due' theory: longer absent -> higher weight. Pure gambler's fallacy,
    included because chart analysts use it; validation will judge it.

    Weight grows with log(gap) rather than linearly, so the method cannot
    produce wildly overconfident probabilities, and an ank absent for the
    whole lookback gets the largest gap (not, as before, a tiny weight).
    """
    h = anks(history[-lookback * 2:])[-lookback:]
    pos_o, pos_c = {}, {}
    for i, (_, o, c) in enumerate(h):
        pos_o[o] = i
        pos_c[c] = i
    n = len(h)

    def weights(pos):
        # gap = draws since last seen; never seen -> gap = n + 1 (maximum)
        return {d: 1.0 + math.log1p(n - pos[d]) if d in pos
                else 1.0 + math.log1p(n + 1) for d in range(10)}

    wo, wc = weights(pos_o), weights(pos_c)
    so, sc = sum(wo.values()), sum(wc.values())
    return {"open": {d: wo[d] / so for d in range(10)},
            "close": {d: wc[d] / sc for d in range(10)}}


def method_markov(history, lookback=400):
    h = anks(history[-lookback * 2:])[-lookback:]
    if len(h) < 2:
        return method_freq(history)
    # Separate transition tables per side: open->open and close->close
    # need not share dynamics, and pooling them hid any side-specific
    # effect (e.g. open anks repeat more often than close anks).
    counts_o = {d: Counter() for d in range(10)}
    counts_c = {d: Counter() for d in range(10)}
    for (_, o1, c1), (_, o2, c2) in zip(h, h[1:]):
        counts_o[o1][o2] += 1
        counts_c[c1][c2] += 1
    last = h[-1]
    return {"open": dist_from_counts(counts_o[last[1]]),
            "close": dist_from_counts(counts_c[last[2]])}


DAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def next_draw_day(day_label):
    """Weekday label of the next draw after `day_label` (no Sunday draw)."""
    if day_label not in DAY_ORDER:
        return None
    return DAY_ORDER[(DAY_ORDER.index(day_label) + 1) % len(DAY_ORDER)]


def method_dayfreq(history, lookback=500):
    """Per-weekday frequencies: the target day's own weekday history.

    Uses the stored day labels rather than deriving the weekday from the
    date: the source site has some weeks with wrong years, so labels are
    more trustworthy than dates, and the day after Saturday is Monday
    (there is no Sunday draw to aim at).
    """
    if not history:
        return method_freq(history)
    target_day = next_draw_day(history[-1].get("day"))
    if target_day is None:
        return method_freq(history)
    same_day = []
    for r in reversed(history):
        if r.get("day") == target_day:
            same_day.append(r)
            if len(same_day) >= lookback:
                break
    same_day.reverse()
    if len(same_day) < 30:
        return method_freq(history)
    return {"open": dist_from_counts(Counter(sum(int(c) for c in r["open"]) % 10
                                             for r in same_day if r["open"].isdigit()
                                             and len(r["open"]) == 3)),
            "close": dist_from_counts(Counter(sum(int(c) for c in r["close"]) % 10
                                              for r in same_day if r["close"].isdigit()
                                              and len(r["close"]) == 3))}


def method_family(history, lookback=200):
    """Panna digit-composition: human digit taste, mapped to anks.

    Operators/punters favour certain digits inside pannas (e.g. high
    digits, odd digits). This method measures the digit frequency inside
    recent pannas, then computes the ank distribution implied by drawing
    three digits from that frequency distribution (convolution mod 10).
    Unlike the old version it is genuinely different from `freq`, which
    counts anks directly.
    """
    h = history[-lookback:]

    def implied_ank_dist(field):
        digits = Counter()
        for r in h:
            if r[field].isdigit() and len(r[field]) == 3:
                digits.update(int(c) for c in r[field])
        total = sum(digits.values())
        if not total:
            return {d: 0.1 for d in range(10)}
        p = [(digits.get(d, 0) + SMOOTH) / (total + SMOOTH * 10)
             for d in range(10)]
        pair = [sum(p[a] * p[(s - a) % 10] for a in range(10))
                for s in range(10)]
        dist = [sum(pair[s] * p[(t - s) % 10] for s in range(10))
                for t in range(10)]
        return dict(enumerate(dist))

    return {"open": implied_ank_dist("open"),
            "close": implied_ank_dist("close")}


def method_longrun(history):
    """All-history ank frequencies, shrunk halfway toward uniform.

    Long-run frequencies were the most era-consistent signal in
    walk-forward evaluation (model_eval.py); shrinkage keeps the
    probabilities calibrated instead of chasing noise.
    """
    base = method_freq(history, lookback=100000)
    return {side: {d: 0.5 * p + 0.05 for d, p in base[side].items()}
            for side in ("open", "close")}


def method_repeat(history, boost=0.03):
    """Yesterday's open ank repeats slightly more often than chance
    (11.3% vs 10% over the full history); close shows no such effect,
    so only the open side is boosted."""
    h = anks(history[-4:])
    out = {"open": {d: 0.1 for d in range(10)},
           "close": {d: 0.1 for d in range(10)}}
    if h:
        out["open"] = {d: 0.1 - boost / 9 for d in range(10)}
        out["open"][h[-1][1]] = 0.1 + boost
    return out


METHODS = {
    "freq": method_freq,
    "recency": method_recency,
    "markov": method_markov,
    "dayfreq": method_dayfreq,
    "family": method_family,
    "longrun": method_longrun,
    "repeat": method_repeat,
}

# Ensemble weights chosen by walk-forward evaluation across eras
# (model_eval.py, 2018-2026, n=2645): long-run frequency + digit-taste
# family + open-repeat averaged 31.9% top-3 per side vs 30% fair, with
# log-loss 2.3021 vs 2.3026 uniform. Recency/markov/dayfreq/freq200
# scored below uniform on log-loss in every era, so they are reported
# for comparison but given zero ensemble weight.
WEIGHTS = {"freq": 0.0, "recency": 0.0, "markov": 0.0,
           "dayfreq": 0.0, "family": 1.0, "longrun": 2.0, "repeat": 1.0}


LAG2_OPEN_TILT = 1.15


def ensemble(history, weights=None):
    """Blend all methods into one distribution per side.

    Post-blend lag-2 open tilt (adopted 2026-12-28, see
    docs/ank-memory-window-test-2026-12-28.md): the open ank repeats
    the ank from two draws ago 11.7% of the time vs 10.0% expected
    (hazard gap 2 = 11.8%, gap >= 3 ~9.7%), and multiplying that ank
    by 1.15 improved walk-forward open ank@3 in every era block
    tested 2014-2026. Applied only when it differs from yesterday's
    open ank, which the repeat method already boosts. The close
    shows no such memory, so it is not tilted.
    """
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
    h = anks(history[-4:])
    if len(h) >= 2 and h[-2][1] != h[-1][1]:
        acc["open"][h[-2][1]] *= LAG2_OPEN_TILT
        s = sum(acc["open"])
        acc["open"] = [p / s for p in acc["open"]]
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
    # Index-based walk-forward in file (sequence) order. Comparing dates
    # would break on the source site's wrong-year weeks and duplicate
    # dates, leaking/misplacing history.
    names = list(METHODS) + ["ensemble", "uniform"]
    scores = {n: {"o1": 0, "o3": 0, "c1": 0, "c3": 0, "n": 0,
                  "logloss": 0.0} for n in names}

    for i, row in enumerate(rows):
        if row["date"] < test_from or i < 200:
            continue
        hist = rows[:i]
        to = sum(int(c) for c in row["open"]) % 10
        tc = sum(int(c) for c in row["close"]) % 10
        preds = {n: fn(hist) for n, fn in METHODS.items()}
        preds["ensemble"] = ensemble(hist)
        preds["uniform"] = {"open": {d: 0.1 for d in range(10)},
                            "close": {d: 0.1 for d in range(10)}}
        for n, pr in preds.items():
            ot, ct = top_k(pr["open"], k), top_k(pr["close"], k)
            scores[n]["o1"] += (to == ot[0])
            scores[n]["o3"] += (to in ot)
            scores[n]["c1"] += (tc == ct[0])
            scores[n]["c3"] += (tc in ct)
            scores[n]["n"] += 1
            # mean log-loss per side; uniform = ln(10) = 2.3026
            scores[n]["logloss"] += (
                -math.log(max(pr["open"][to], 1e-12))
                - math.log(max(pr["close"][tc], 1e-12))) / 2
    return scores


if __name__ == "__main__":
    rows = A.load_rows()
    # validate over the last ~2 years of draws
    scores = walk_forward_validate(rows, test_from="2025-01-01")
    print(f"{'method':10} {'n':>5} {'open@1':>7} {'open@3':>7} "
          f"{'close@1':>8} {'close@3':>8} {'logloss':>8}")
    for n, s in sorted(scores.items(), key=lambda kv: kv[1]['logloss']):
        if s["n"]:
            print(f"{n:10} {s['n']:>5} {s['o1']/s['n']:>7.1%} {s['o3']/s['n']:>7.1%} "
                  f"{s['c1']/s['n']:>8.1%} {s['c3']/s['n']:>8.1%} "
                  f"{s['logloss']/s['n']:>8.4f}")
    print("(baselines: @1 = 10%, @3 = 30%, uniform logloss = 2.3026)")
