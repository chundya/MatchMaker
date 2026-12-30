#!/usr/bin/env python3
"""Panna-shape structure test, 2026-12-30 nightly grind (workstream D).

Question: is there panna-shape structure beyond type (SP/DP/TP) and the
pattern classes already tested 2026-12-29 (AP / run / same-parity /
contains-0, pattern_panna_test.py)? Encodings predeclared here, before
any results were looked at:

(a) SPAN = max(digits) - min(digits), 0..9 (numeric digits, 0 is 0).
    Bands: narrow 0-2, mid 3-5, wide 6-7, very-wide 8-9.
    - Distribution: observed vs expected under the type-prior x
      digit-taste panna model (panna_backtest.model_probs, full-history
      fit, so type mix and digit taste cannot fake a shape effect),
      per span value and per band, all history + era blocks
      (last 302 / prior 302 / prior 604 / older). Era O/E uses the
      same full-history probs: descriptive, composition-adjusted.
    - Transitions lag-1 same side: same-band rate vs the rate implied
      by the empirical band marginals, Pearson r(span_t, span_{t-1}),
      mean span today by yesterday's band. Negative controls: lag-6
      same quantities, and a seeded permutation null for r.

(b) RAW DIGIT SUM S = d1+d2+d3, 0..27 (ank = S mod 10).
    - Sum bands: low S<=9, mid 10-18, high S>=19. O/E vs model, eras.
    - Within-ank sum level: for ank a the feasible sums are a, a+10,
      a+20 (edges: S=0 only 000; S=27 only 999). Level = low/mid/high
      = which of the three. O/E vs model, eras. This is the direct
      "high-sum vs low-sum panna within the same ank" test.
    - Yesterday's sum band -> today's ank: same-ank rate by prev sum
      band vs overall same-ank rate; r(S_t, S_{t-1}); same-sum-band
      rate vs marginal-implied. Controls: lag-6, permutation.

(c) REPEATED-DIGIT POSITION (DP only, quick): pair is the lower digit
    (aab) vs the higher digit (abb) on numeric-sorted digits; and, in
    the stored matka order (ascending, 0 last), pair in positions 1-2
    vs 2-3. Note stored order is canonical, not draw order, so any
    "position" effect is a digit-composition effect in disguise.
    O/E vs model, eras.

Exploitability / walk-forward: over the last 1,208 draws (4 blocks of
302, refit every block on prior data only), tilt panna probs by the
shrunk O/E of (i) span band, (ii) within-ank sum level, estimated from
prior data only; compare panna log-loss and top-10 vs untilted model.
Adoption bar (predeclared): log-loss improves in >=3/4 blocks on a side
AND the all-history O/E deviation is consistent in sign across eras.
Otherwise null/watch-only, no model change.

Break-even yardsticks: single panna 160x -> 0.625%; ank 9.5x -> 10.53%.
"""
import collections
import math

import numpy as np

import panna_backtest as PB

RNG = np.random.default_rng(20261230)
SIDES = ("open", "close")


def digits(p):
    return sorted(map(int, p))


def span(p):
    d = digits(p)
    return d[2] - d[0]


def span_band(p):
    s = span(p)
    return "narrow0-2" if s <= 2 else "mid3-5" if s <= 5 else \
        "wide6-7" if s <= 7 else "vwide8-9"


def raw_sum(p):
    return sum(map(int, p))


def sum_band(p):
    s = raw_sum(p)
    return "low<=9" if s <= 9 else "mid10-18" if s <= 18 else "high>=19"


def sum_level(p):
    """Within-ank level: 0=low (S=ank), 1=mid (S=ank+10), 2=high."""
    return raw_sum(p) // 10 if raw_sum(p) < 20 else 2


# S in 20..27 -> level 2; S in 10..19 -> 1; S in 0..9 -> 0. (S//10 capped)
LEVEL_NAME = {0: "low(ank)", 1: "mid(ank+10)", 2: "high(ank+20)"}


def dp_pair_pos(p):
    """DP only: pair lower (aab) vs pair higher (abb), numeric sorted."""
    d = digits(p)
    if len(set(d)) != 2:
        return None
    return "pair-lower(aab)" if d[0] == d[1] else "pair-higher(abb)"


def dp_pair_pos_stored(raw):
    """DP only: pair positions in stored matka-order string."""
    if len(set(raw)) != 2:
        return None
    return "stored-pair-12" if raw[0] == raw[1] else "stored-pair-23"


def oe_rows(data, probs, side, keyfn, keys, lo, hi, label, raw=False):
    rows = data[lo:hi]
    n = len(rows)
    obs = collections.Counter()
    for r in rows:
        k = keyfn(r[side] if raw else PB.norm(r[side]))
        if k is not None:
            obs[k] += 1
    exp_p = collections.Counter()
    for p, w in probs.items():
        # stored-order encoding has no model counterpart over sorted
        # pannas; handled separately by caller (raw=True skips exp).
        k = keyfn(p)
        if k is not None:
            exp_p[k] += w
    denom = sum(obs.values())
    print(f"  {label} n={n} (classified {denom})")
    for k in keys:
        o = obs.get(k, 0)
        ep = exp_p.get(k, 0.0)
        # expected count conditional on classified total
        e = ep / sum(exp_p.values()) * denom if exp_p else 0.0
        z = (o - e) / math.sqrt(e * (1 - e / denom)) if e > 0 else 0.0
        print(f"    {str(k):16s} obs {o:5d} ({o/denom:6.2%}) exp {e:8.1f} "
              f"({e/denom:6.2%}) O/E {o/e if e else float('nan'):.3f} z {z:+.2f}")


def eras(n):
    return [("all", 0, n), ("last302", n - 302, n),
            ("prior302", n - 604, n - 302),
            ("prior604", n - 1208, n - 604),
            ("older", 0, n - 1208)]


def perm_p_r(x, y, reps=2000):
    r_obs = np.corrcoef(x, y)[0, 1]
    cnt = 0
    ys = y.copy()
    for _ in range(reps):
        RNG.shuffle(ys)
        if abs(np.corrcoef(x, ys)[0, 1]) >= abs(r_obs):
            cnt += 1
    return r_obs, (cnt + 1) / (reps + 1)


def transitions(data, side, valfn, bandfn, label):
    vals = np.array([valfn(PB.norm(r[side])) for r in data], dtype=float)
    bands = [bandfn(PB.norm(r[side])) for r in data]
    marg = collections.Counter(bands)
    n = len(bands)
    exp_same = sum((c / n) ** 2 for c in marg.values())
    print(f"  {label} marginals " +
          ", ".join(f"{k} {marg[k]/n:.1%}" for k in sorted(marg)) +
          f" | marginal-implied same-band {exp_same:.2%}")
    for lag in (1, 6):
        same = np.mean([bands[i] == bands[i - lag]
                        for i in range(lag, n)])
        m = n - lag
        se = math.sqrt(exp_same * (1 - exp_same) / m)
        r, p = perm_p_r(vals[lag:], vals[:-lag])
        tag = "lag-1" if lag == 1 else "lag-6 CONTROL"
        print(f"    {tag}: same-band {same:.2%} (exp {exp_same:.2%}, "
              f"z {(same-exp_same)/se:+.2f}, n={m})  "
              f"r={r:+.4f} perm-p={p:.3f}")
    # mean today by yesterday's band (lag-1)
    by = collections.defaultdict(list)
    for i in range(1, n):
        by[bands[i - 1]].append(vals[i])
    print("    mean today by prev band: " + ", ".join(
        f"{k} {np.mean(v):.3f} (n={len(v)})" for k, v in sorted(by.items())) +
        f" | overall mean {vals.mean():.3f}")


def walk_forward_tilt(data, side, keyfn, keys, start):
    """Tilt by shrunk prior O/E per key; 4 blocks of 302."""
    n = len(data)
    out = []
    for bstart in range(start, n, 302):
        bend = min(bstart + 302, n)
        probs = PB.model_probs(data[:bstart], side)
        prior = data[:bstart]
        obs = collections.Counter(keyfn(PB.norm(r[side])) for r in prior)
        exp_p = collections.Counter()
        for p, w in probs.items():
            exp_p[keyfn(p)] += w
        factor = {k: (obs.get(k, 0) + 20) /
                  (exp_p.get(k, 0.0) * len(prior) + 20) for k in keys}
        tilted = {p: w * factor[keyfn(p)] for p, w in probs.items()}
        s = sum(tilted.values())
        tilted = {p: w / s for p, w in tilted.items()}
        ll0 = ll1 = top0 = top1 = 0.0
        rank0 = sorted(probs, key=probs.get, reverse=True)[:10]
        rank1 = sorted(tilted, key=tilted.get, reverse=True)[:10]
        for r in data[bstart:bend]:
            a = PB.norm(r[side])
            ll0 -= math.log(probs[a]); ll1 -= math.log(tilted[a])
            top0 += a in rank0; top1 += a in rank1
        m = bend - bstart
        out.append(((ll1 - ll0) / m, (top1 - top0) / m * 100))
        print(f"    block@{bstart} n={m} factors " +
              " ".join(f"{k}={factor[k]:.3f}" for k in keys) +
              f" dll {(ll1-ll0)/m:+.5f} dtop10 {(top1-top0)/m*100:+.2f}pp")
    return out


def walk_forward_dp_tilt(data, side, start):
    """POST-HOC follow-up (added after seeing (c)): tilt DP pannas by
    pair-position shrunk O/E from prior data only, last 1,208."""
    n = len(data)
    keys = ["pair-lower(aab)", "pair-higher(abb)"]
    for bstart in range(start, n, 302):
        bend = min(bstart + 302, n)
        probs = PB.model_probs(data[:bstart], side)
        prior = data[:bstart]
        obs = collections.Counter(dp_pair_pos(PB.norm(r[side]))
                                  for r in prior)
        exp_p = collections.Counter()
        for p, w in probs.items():
            k = dp_pair_pos(p)
            if k:
                exp_p[k] += w
        dp_total = sum(exp_p.values())
        n_dp = obs[keys[0]] + obs[keys[1]]
        factor = {k: (obs[k] + 20) /
                  (exp_p[k] / dp_total * n_dp + 20) for k in keys}
        tilted = {p: w * (factor[dp_pair_pos(p)] if dp_pair_pos(p)
                          else 1.0) for p, w in probs.items()}
        s = sum(tilted.values())
        tilted = {p: w / s for p, w in tilted.items()}
        ll0 = ll1 = top0 = top1 = 0.0
        rank0 = sorted(probs, key=probs.get, reverse=True)[:10]
        rank1 = sorted(tilted, key=tilted.get, reverse=True)[:10]
        for r in data[bstart:bend]:
            a = PB.norm(r[side])
            ll0 -= math.log(probs[a]); ll1 -= math.log(tilted[a])
            top0 += a in rank0; top1 += a in rank1
        m = bend - bstart
        print(f"    block@{bstart} n={m} factors " +
              " ".join(f"{k}={factor[k]:.3f}" for k in keys) +
              f" dll {(ll1-ll0)/m:+.5f} dtop10 {(top1-top0)/m*100:+.2f}pp")


def main():
    data = PB.load()
    n = len(data)
    print(f"draws {n} through {data[-1]['date']} "
          f"({data[-1]['open']}-{data[-1]['jodi']}-{data[-1]['close']})")
    span_keys = ["narrow0-2", "mid3-5", "wide6-7", "vwide8-9"]
    sum_keys = ["low<=9", "mid10-18", "high>=19"]
    level_keys = [0, 1, 2]

    for side in SIDES:
        probs = PB.model_probs(data, side)
        print(f"\n=== {side.upper()} ===")
        print("(a1) span value O/E, all history")
        oe_rows(data, probs, side, span, list(range(10)), 0, n, "all")
        print("(a1) span band O/E by era")
        for label, lo, hi in eras(n):
            oe_rows(data, probs, side, span_band, span_keys, lo, hi, label)
        print("(a2) span transitions")
        transitions(data, side, span, span_band, "span")
        print("(b1) raw-sum band O/E by era")
        for label, lo, hi in eras(n):
            oe_rows(data, probs, side, sum_band, sum_keys, lo, hi, label)
        print("(b2) within-ank sum level O/E by era")
        for label, lo, hi in eras(n):
            oe_rows(data, probs, side,
                    lambda p: LEVEL_NAME[sum_level(p)],
                    [LEVEL_NAME[k] for k in level_keys], lo, hi, label)
        obs_mean = np.mean([raw_sum(PB.norm(r[side])) for r in data])
        exp_mean = sum(w * raw_sum(p) for p, w in probs.items())
        print(f"  mean raw sum obs {obs_mean:.3f} model-exp {exp_mean:.3f}")
        print("(b3) sum transitions / prev sum band -> today")
        transitions(data, side, raw_sum, sum_band, "raw sum")
        anks = [PB.ank(PB.norm(r[side])) for r in data]
        bands = [sum_band(PB.norm(r[side])) for r in data]
        for lag in (1, 6):
            same_all = np.mean([anks[i] == anks[i - lag]
                                for i in range(lag, n)])
            tag = "lag-1" if lag == 1 else "lag-6 CONTROL"
            parts = []
            for b in sum_keys:
                idx = [i for i in range(lag, n) if bands[i - lag] == b]
                rate = np.mean([anks[i] == anks[i - lag] for i in idx])
                se = math.sqrt(same_all * (1 - same_all) / len(idx))
                parts.append(f"{b}: {rate:.2%} (z {(rate-same_all)/se:+.2f}, "
                             f"n={len(idx)})")
            print(f"    same-ank {tag} overall {same_all:.2%}; by prev "
                  f"sum band: " + "; ".join(parts))
        print("(c) DP pair position O/E by era (numeric-sorted)")
        for label, lo, hi in eras(n):
            oe_rows(data, probs, side, dp_pair_pos,
                    ["pair-lower(aab)", "pair-higher(abb)"], lo, hi, label)
        # stored-order position: descriptive counts only (canonical order)
        for label, lo, hi in eras(n):
            c = collections.Counter(
                dp_pair_pos_stored(r[side]) for r in data[lo:hi])
            tot = c["stored-pair-12"] + c["stored-pair-23"]
            print(f"  stored-order {label}: pair-12 {c['stored-pair-12']} "
                  f"({c['stored-pair-12']/tot:.1%}) pair-23 "
                  f"{c['stored-pair-23']} ({c['stored-pair-23']/tot:.1%}) "
                  f"of {tot} DP")
        print("walk-forward span-band tilt, last 1208")
        walk_forward_tilt(data, side, span_band, span_keys, n - 1208)
        print("walk-forward sum-level tilt, last 1208")
        walk_forward_tilt(data, side,
                          lambda p: LEVEL_NAME[sum_level(p)],
                          [LEVEL_NAME[k] for k in level_keys], n - 1208)
        print("walk-forward DP pair-position tilt (post-hoc), last 1208")
        walk_forward_dp_tilt(data, side, n - 1208)
        # break-even context under current model
        top_p, top_w = max(probs.items(), key=lambda kv: kv[1])
        ankp = collections.Counter()
        for p, w in probs.items():
            ankp[PB.ank(p)] += w
        top_ank, top_ank_w = ankp.most_common(1)[0]
        print(f"  model top panna {top_p} ({PB.typ(top_p)}) "
              f"{top_w:.3%} vs SP break-even 0.625% @160x; "
              f"top implied ank {top_ank} {top_ank_w:.2%} vs 10.53% @9.5x")


if __name__ == "__main__":
    main()
