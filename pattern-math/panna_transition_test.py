#!/usr/bin/env python3
"""Panna transitions module -- daily grind 2026-12-26.

Queue item after digit-pair correlations (2026-12-25): does yesterday's
panna (same side, lag-1) carry information about today's panna beyond
the current joint model (ank ensemble tilt x type-prior/digit-taste
panna model)? Close-given-open same-day is a separate queue item and
is NOT tested here.

Predeclared encodings (fixed before running, all three reported):
  A overlap-only : factor by multiset digit overlap k=0..3 between the
                   previous same-side panna and the candidate panna.
  B type-only    : factor by (prev type, candidate type) in {SP,DP,TP}^2.
  C combined     : A x B.
Each factor is estimated from history pairs only, as
  f = (O + 200 * E/N) / (E + 200 * E/N)
where O = observed count in that cell, E = count expected under the
base panna model given the actual previous pannas, N = number of
history pairs. So f shrinks toward 1 (no transition effect) and does
not re-count type/digit-taste effects already in the base model.

Walk-forward over the last 1,208 draws (blocks last302 / prior302 /
prior604), panna + transition refit every 30 draws, ank ensemble every
draw, history strictly before target. Metrics per side: panna
log-loss and top-10 hit rate (uniform top-10 = 4.5%), base joint vs
A / B / C. Descriptive checks: exact panna repeat rate vs base-model
expectation, mean overlap lag-1 vs expected, lag-6 (same weekday last
week) as a negative control.
"""
import collections
import math

import panna_backtest as PB
import predictor as P
from joint_model_test import joint_probs

SIDES = ("open", "close")
ALPHA = 200.0


def overlap(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    return sum((ca & cb).values())


# Precompute candidate properties once.
CANDS = PB.ALL_PANNAS
CTYPE = {p: PB.typ(p) for p in CANDS}
OVERLAP = {(prev, cand): overlap(prev, cand) for prev in CANDS for cand in CANDS}


def transition_factors(hist, side, base_probs):
    """Overlap and type factors from lag-1 pairs entirely inside hist."""
    pairs = [(PB.norm(hist[i - 1][side]), PB.norm(hist[i][side]))
             for i in range(1, len(hist))]
    n = len(pairs)
    obs_o, exp_o = collections.Counter(), collections.Counter()
    obs_t, exp_t = collections.Counter(), collections.Counter()
    # Expected counts: for each distinct prev panna, base-model mass by cell.
    prev_counts = collections.Counter(prev for prev, _ in pairs)
    for prev, cnt in prev_counts.items():
        for cand in CANDS:
            w = cnt * base_probs[cand]
            exp_o[OVERLAP[(prev, cand)]] += w
            exp_t[(CTYPE[prev], CTYPE[cand])] += w
    for prev, cand in pairs:
        obs_o[OVERLAP[(prev, cand)]] += 1
        obs_t[(CTYPE[prev], CTYPE[cand])] += 1

    def shrink(obs, exp):
        return {k: (obs.get(k, 0) + ALPHA * exp[k] / n) /
                   (exp[k] + ALPHA * exp[k] / n) for k in exp}

    return shrink(obs_o, exp_o), shrink(obs_t, exp_t), obs_o, exp_o, n


def apply_transition(base, prev, f_overlap, f_type, mode):
    out = {}
    for cand in CANDS:
        w = base[cand]
        if mode in ("A", "C"):
            w *= f_overlap[OVERLAP[(prev, cand)]]
        if mode in ("B", "C"):
            w *= f_type[(CTYPE[prev], CTYPE[cand])]
        out[cand] = w
    s = sum(out.values())
    return {p: w / s for p, w in out.items()}


def descriptive(data):
    base = {s: PB.model_probs(data, s) for s in SIDES}
    for side in SIDES:
        for lag in (1, 6):
            pairs = [(PB.norm(data[i - lag][side]), PB.norm(data[i][side]))
                     for i in range(lag, len(data))]
            n = len(pairs)
            exact = sum(1 for a, b in pairs if a == b) / n
            exact_exp = sum(w * w for w in base[side].values())
            mean_ov = sum(overlap(a, b) for a, b in pairs) / n
            # Expected overlap given actual prev pannas, under base model.
            prev_counts = collections.Counter(a for a, _ in pairs)
            exp_ov = sum(cnt * sum(base[side][c] * OVERLAP[(prev, c)]
                                   for c in CANDS)
                         for prev, cnt in prev_counts.items()) / n
            print(f"descriptive {side} lag{lag}: n={n} exact-repeat "
                  f"{exact:.4%} (base-model expected {exact_exp:.4%}) "
                  f"mean overlap {mean_ov:.4f} (expected {exp_ov:.4f})")
    # Full-history factors, for reporting the size of any tilt.
    for side in SIDES:
        fo, ft, obs_o, exp_o, n = transition_factors(data, side, base[side])
        print(f"factors {side} (n={n} pairs): overlap " +
              " ".join(f"k{k}={fo[k]:.3f}(O{obs_o[k]}/E{exp_o[k]:.0f})"
                       for k in sorted(fo)) +
              " | type " +
              " ".join(f"{a}->{b}={ft[(a, b)]:.3f}"
                       for a in ("SP", "DP") for b in ("SP", "DP", "TP")))


def walk_forward(data, start, end):
    blocks = [("last302", end - 302, end),
              ("prior302", end - 604, end - 302),
              ("prior604", start, end - 604)]
    agg = {}
    for label, _, _ in blocks:
        agg[label] = {s: dict(n=0, ll={m: 0.0 for m in ("base","A","B","C")},
                               top10={m: 0 for m in ("base","A","B","C")})
                      for s in SIDES}
    panna_probs, factors = {}, {}
    for i in range(start, end):
        if not panna_probs or (i - start) % 30 == 0:
            panna_probs = {s: PB.model_probs(data[:i], s) for s in SIDES}
            factors = {s: transition_factors(data[:i], s, panna_probs[s])[:2]
                       for s in SIDES}
        ens = P.ensemble(data[:i])
        label = next(lab for lab, a, b in blocks if a <= i < b)
        for side in SIDES:
            base = joint_probs(panna_probs[side], ens[side])
            prev = PB.norm(data[i - 1][side])
            actual = PB.norm(data[i][side])
            fo, ft = factors[side]
            dists = {"base": base}
            for mode in "ABC":
                dists[mode] = apply_transition(base, prev, fo, ft, mode)
            r = agg[label][side]
            r["n"] += 1
            for mode, dist in dists.items():
                r["ll"][mode] -= math.log(dist[actual])
                ranked = sorted(dist, key=dist.get, reverse=True)
                r["top10"][mode] += actual in ranked[:10]
    for label, _, _ in blocks:
        for side in SIDES:
            r = agg[label][side]
            n = r["n"]
            print(f"{label} {side} n={n}: " +
                  " | ".join(f"{m} ll {r['ll'][m]/n:.4f} top10 "
                             f"{r['top10'][m]/n:.3f}"
                             for m in ("base", "A", "B", "C")))


if __name__ == "__main__":
    data = PB.load()
    print("draws", len(data), "through", data[-1]["date"])
    descriptive(data)
    walk_forward(data, len(data) - 1208, len(data))
