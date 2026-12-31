"""Jodi transition matrix test (jodi workstream 1/5, 2026-12-31).

Question: does P(next jodi | prev jodi), the full 100x100 transition
matrix, carry usable information beyond (a) uniform 1/100 and (b) an
independent open x close product model with shrunk marginals plus the
known open lag-1/lag-2 memory (x1.15 tilts, adopted 2026-12-28)?

The arithmetic problem, stated up front: ~4,137 transitions spread over
10,000 cells = ~0.41 expected per cell, ~41 transitions per prev-jodi
row. Any single cell estimate is almost pure noise; only heavy
shrinkage toward a structured prior can work, and shrinkage that heavy
mostly returns the prior. This script measures exactly how much room
is left.

PREDECLARED ENCODING (fixed before looking at results):
  - Valid draws only, file (sequence) order; jodi = 10*open_ank +
    close_ank from the declared jodi field (the convention of
    double_jodi_test.py / after_double_jodi_test.py). In 35/4,138
    rows the panna digit sums disagree with the jodi field (source
    transcription errors); the declared jodi is treated as
    authoritative and the count is printed.
  - In-sample structure tests on all transitions:
      * Pearson X2 / G / max cell / cells>=4,>=5 vs independence,
        null by permuting the jodi sequence (marginals preserved,
        serial dependence destroyed), 2,000 permutations.
      * The same X2 but with expected counts from the product-memory
        model (shrunk marginals + open lag1/lag2 x1.15), null by
        parametric bootstrap: simulate sequences from that model
        (500 sims). This asks whether anything exists BEYOND the
        already-known open memory, which the permutation null cannot
        separate (shuffling destroys the known effect too).
      * Split-half stability: correlation across the 10,000 cells of
        standardised residuals (O-E)/sqrt(E) in first vs second half,
        for both E = independence and E = product-memory, with the
        matching null distribution (permutation / bootstrap).
      * Aggregated cell classes (next open = prev open / prev close,
        next close = prev close / prev open, exact repeat, reverse,
        cut-open, cut-close): where does any dependence actually live?
      * Top cells vs Bonferroni: 10,000 cells, family-wise 5% needs
        per-cell p < 5e-6.
  - Walk-forward (expanding window, strictly prior data only):
      targets t >= 500 scored for tuning, t >= 1000 reported.
      Models: uniform; product (shrunk marginals, halfway to
      uniform, as in predictor.method_longrun); product-mem (open
      lag1 and lag2 ank x1.15 each, renormalised; close no memory);
      trans-unif: (count_ij + k) / (row_n + 100k), k on a grid;
      trans-mem: (count_ij + alpha * q_t(j)) / (row_n + alpha) with
      q_t the product-mem prediction for that day, alpha on a grid
      (alpha -> inf recovers product-mem exactly, so this isolates
      the incremental value of cell-specific counts).
      k / alpha chosen ONLINE: at each target, the value minimising
      cumulative log-loss on already-scored targets (500..t-1) only.
      Fixed-grid results also printed, but picking the best fixed
      value on the reported window would be in-sample tuning and is
      labelled as such.
      Metrics: log-loss, top-1/5/9 hit rate (fractional credit under
      ties), mean p(actual), mean top-1 p vs jodi break-even
      1/95 = 1.053%, EV/unit at 95x betting top-1 and top-5.
      Era blocks by target: older (1000..N-1209), prior 604,
      prior 302, last 302; pooled reported + last 1,208.
  - Adoption bar: trans-* must beat product-mem on log-loss AND
    top-9 in the pooled window with era consistency, and its top-1
    probability must clear 1.053% by enough to survive winner's
    curse. Otherwise no model change (coordinator decides; this
    script changes nothing).

Deterministic: seed 20261231. Runtime ~1 min.
"""
import csv
import math
from pathlib import Path

import numpy as np

DATA = Path(__file__).parent / "data" / "kalyan.csv"
SEED = 20261231
BREAK_EVEN = 1 / 95
LAG_TILT = 1.15
K_GRID = [0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0]
ALPHA_GRID = [1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0,
              10000.0, 30000.0, 100000.0]
TUNE_START, EVAL_START = 500, 1000


def load():
    dates, jodis, mismatch = [], [], 0
    for r in csv.DictReader(open(DATA)):
        j = r["jodi"].zfill(2)
        if (len(j) == 2 and j.isdigit() and r["open"].isdigit()
                and len(r["open"]) == 3 and r["close"].isdigit()
                and len(r["close"]) == 3):
            oa = sum(int(c) for c in r["open"]) % 10
            ca = sum(int(c) for c in r["close"]) % 10
            mismatch += (oa, ca) != (int(j[0]), int(j[1]))
            dates.append(r["date"])
            jodis.append(int(j))
    print(f"({mismatch} rows where panna sums disagree with jodi field; "
          f"jodi field used)")
    return dates, np.array(jodis)


def shrunk_marginals(jodis):
    """Open/close ank marginals, halfway shrunk to uniform (longrun)."""
    n = len(jodis)
    om = np.bincount(jodis // 10, minlength=10) / n
    cm = np.bincount(jodis % 10, minlength=10) / n
    return 0.5 * om + 0.05, 0.5 * cm + 0.05


def product_mem_probs(om, cm, lag1_open, lag2_open):
    """100-vector: open marginal with lag1/lag2 tilts x close marginal."""
    o = om.copy()
    o[lag1_open] *= LAG_TILT
    o[lag2_open] *= LAG_TILT
    o /= o.sum()
    return np.outer(o, cm).ravel()


def transition_table(seq):
    return np.bincount(seq[:-1] * 100 + seq[1:], minlength=10000).reshape(100, 100)


def expected_indep(tab):
    n = tab.sum()
    return np.outer(tab.sum(1), tab.sum(0)) / n


def _q_table(om, cm):
    """Q[lag1_open, lag2_open] = product-mem 100-vector (100 combos)."""
    return np.array([[product_mem_probs(om, cm, a, b) for b in range(10)]
                     for a in range(10)])


def expected_mem(seq, om, cm):
    """E_ij = sum over t with prev=i of product-mem q_t(j).

    q_t depends only on (prev open, lag2 open), so group transitions
    by (prev jodi, lag2 open) and contract with the q table.
    """
    Q = _q_table(om, cm)                       # [lag1, lag2, next]
    opens = seq // 10
    lag2 = np.concatenate([[opens[0]], opens[:-2]]) if len(seq) > 2 \
        else opens[:1]
    # lag2[t-1] is open two draws before target t; for t=1 use opens[0]
    cnt = np.bincount(seq[:-1] * 10 + lag2, minlength=1000).reshape(100, 10)
    # E[i] = sum_b cnt[i, b] * Q[i//10, b]
    return np.einsum("ib,ibj->ij", cnt,
                     Q[np.arange(100) // 10])


def pearson(tab, E):
    return float((((tab - E) ** 2) / E).sum())


def split_half_r(seq, expected_fn):
    """Corr of standardised residuals, first vs second half transitions."""
    mid = (len(seq) - 1) // 2          # transitions split at this count
    res = []
    for part in (seq[:mid + 1], seq[mid:]):
        tab = transition_table(part)
        E = expected_fn(part)
        res.append(((tab - E) / np.sqrt(E)).ravel())
    return float(np.corrcoef(res[0], res[1])[0, 1])


def simulate_mem(rng, n, om, cm, first_two):
    """Sequence from product-mem model (open tilts, close independent)."""
    seq = np.empty(n, dtype=int)
    seq[0], seq[1] = first_two
    # cumulative open probs for each (lag1, lag2) pair, precomputed
    cum_o = np.empty((10, 10, 10))
    for a in range(10):
        for b in range(10):
            o = om.copy()
            o[a] *= LAG_TILT
            o[b] *= LAG_TILT
            cum_o[a, b] = np.cumsum(o / o.sum())
    cum_c = np.cumsum(cm)
    u = rng.random((n, 2))
    for t in range(2, n):
        oa = int(np.searchsorted(cum_o[seq[t - 1] // 10, seq[t - 2] // 10],
                                 u[t, 0]))
        ca = int(np.searchsorted(cum_c, u[t, 1]))
        seq[t] = 10 * min(oa, 9) + min(ca, 9)
    return seq


def in_sample(dates, jodis, rng):
    n = len(jodis)
    tab = transition_table(jodis)
    E_ind = expected_indep(tab)
    om, cm = shrunk_marginals(jodis)
    E_mem = expected_mem(jodis, om, cm)
    print(f"== In-sample: {n} draws {dates[0]}..{dates[-1]}, "
          f"{n-1} transitions, 10,000 cells, "
          f"{(n-1)/10000:.3f} expected/cell avg, "
          f"row n mean {tab.sum(1).mean():.1f} "
          f"(min {tab.sum(1).min()}, max {tab.sum(1).max()})")
    print(f"cell counts: zeros {(tab==0).sum()}, 1s {(tab==1).sum()}, "
          f"2s {(tab==2).sum()}, 3s {(tab==3).sum()}, "
          f">=4 {(tab>=4).sum()}, >=5 {(tab>=5).sum()}, max {tab.max()}")
    x2_ind, x2_mem = pearson(tab, E_ind), pearson(tab, E_mem)
    g = 2 * float((tab[tab > 0] * np.log(tab[tab > 0] / E_ind[tab > 0])).sum())
    r_ind = split_half_r(jodis, lambda s: expected_indep(transition_table(s)))
    r_mem = split_half_r(jodis, lambda s: expected_mem(s, om, cm))
    print(f"X2 vs independence = {x2_ind:.0f} (df 9801), G = {g:.0f}")
    print(f"X2 vs product-memory expectation = {x2_mem:.0f}")
    print(f"split-half residual r: independence E {r_ind:+.4f}, "
          f"product-memory E {r_mem:+.4f}")

    # Aggregated classes: observed vs independence expectation.
    prev, nxt = jodis[:-1], jodis[1:]
    po, pc, no, nc = prev // 10, prev % 10, nxt // 10, nxt % 10
    classes = [
        ("next open = prev open (lag1 repeat)", no == po),
        ("next open = prev close", no == pc),
        ("next close = prev close", nc == pc),
        ("next close = prev open", nc == po),
        ("exact jodi repeat", nxt == prev),
        ("reverse jodi", nxt == pc * 10 + po),
        ("next open = cut(prev open)", no == (po + 5) % 10),
        ("next close = cut(prev close)", nc == (pc + 5) % 10),
    ]
    # independence expectation per class from E_ind over matching cells
    ii, jj = np.meshgrid(np.arange(100), np.arange(100), indexing="ij")
    masks = [
        jj // 10 == ii // 10, jj // 10 == ii % 10,
        jj % 10 == ii % 10, jj % 10 == ii // 10,
        jj == ii, jj == (ii % 10) * 10 + ii // 10,
        jj // 10 == (ii // 10 + 5) % 10, jj % 10 == (ii % 10 + 5) % 10,
    ]
    print("\naggregated classes (obs vs independence-expected):")
    for (label, hit), mask in zip(classes, masks):
        obs, exp = int(hit.sum()), float(E_ind[mask].sum())
        z = (obs - exp) / math.sqrt(exp)
        print(f"  {label:38s} {obs:4d} vs {exp:7.1f}  "
              f"ratio {obs/exp:.3f}  z={z:+.2f}")

    # Permutation null (destroys ALL serial dependence incl. known).
    nperm = 2000
    perm = {k: [] for k in ("x2", "max", "ge4", "ge5", "r", "repeat_open")}
    for _ in range(nperm):
        s = rng.permutation(jodis)
        t = transition_table(s)
        perm["x2"].append(pearson(t, expected_indep(t)))
        perm["max"].append(t.max())
        perm["ge4"].append((t >= 4).sum())
        perm["ge5"].append((t >= 5).sum())
        perm["r"].append(split_half_r(
            s, lambda x: expected_indep(transition_table(x))))
        perm["repeat_open"].append(int(((s[1:] // 10) == (s[:-1] // 10)).sum()))
    def pval(null, obs):
        null = np.array(null, dtype=float)
        return (1 + (null >= obs).sum()) / (len(null) + 1), null.mean(), null.std()
    print(f"\npermutation null ({nperm} shuffles; kills known open memory too):")
    for key, obs, label in [
            ("x2", x2_ind, "X2 vs independence"),
            ("max", tab.max(), "max cell"),
            ("ge4", (tab >= 4).sum(), "cells >=4"),
            ("ge5", (tab >= 5).sum(), "cells >=5"),
            ("r", r_ind, "split-half r (indep E)"),
            ("repeat_open", int((no == po).sum()), "lag1 open repeats")]:
        p, mu, sd = pval(perm[key], obs)
        print(f"  {label:26s} obs {obs:.4g}  null mean {mu:.4g} sd {sd:.3g}  p={p:.4f}")

    # Parametric bootstrap under product-memory (known effect retained).
    nsim = 500
    sim_x2, sim_r = [], []
    for _ in range(nsim):
        s = simulate_mem(rng, n, om, cm, jodis[:2])
        t = transition_table(s)
        sim_x2.append(pearson(t, expected_mem(s, om, cm)))
        sim_r.append(split_half_r(s, lambda x: expected_mem(x, om, cm)))
    for label, obs, null in [("X2 vs product-memory E", x2_mem, sim_x2),
                             ("split-half r (mem E)", r_mem, sim_r)]:
        p, mu, sd = pval(null, obs)
        print(f"  bootstrap {label:26s} obs {obs:.4g}  null mean {mu:.4g} "
              f"sd {sd:.3g}  p={p:.4f}  ({nsim} sims)")

    # Top cells + multiple testing.
    flat = np.argsort(tab.ravel())[::-1][:10]
    print("\ntop cells (prev -> next): count, indep-expected, "
          "Poisson p, Bonferroni x10000:")
    for f in flat:
        i, j = divmod(int(f), 100)
        c, e = int(tab[i, j]), float(E_ind[i, j])
        # Poisson upper tail
        term, cdf = math.exp(-e), math.exp(-e)
        for m in range(1, c):
            term *= e / m
            cdf += term
        p = 1 - cdf
        print(f"  {i:02d} -> {j:02d}: {c} vs E {e:.2f}  p={p:.2g}  "
              f"Bonf p={min(1.0, p*10000):.3g}")
    print(f"family-wise 5% per-cell threshold: p < {0.05/10000:.1g}; "
          f"expected cells >=3 under indep: "
          f"{sum(1 - math.exp(-e)*(1+e+e*e/2) for e in E_ind.ravel()):.0f}")


def topk_credit(p, actual, k):
    pa = p[actual]
    greater = int((p > pa + 1e-15).sum())
    equal = int((np.abs(p - pa) <= 1e-15).sum())
    return min(1.0, max(0.0, (k - greater) / equal))


def walk_forward(dates, jodis):
    n = len(jodis)
    models = (["uniform", "product", "product-mem", "trans-unif(online k)",
               "trans-mem(online alpha)"]
              + [f"trans-unif k={k}" for k in K_GRID]
              + [f"trans-mem a={a:g}" for a in ALPHA_GRID])
    # per target >= TUNE_START: logloss, top1/5/9 credit, p(actual), top1 p
    rec = {m: [] for m in models}
    chosen_k, chosen_a = [], []
    cum_ll_k = np.zeros(len(K_GRID))
    cum_ll_a = np.zeros(len(ALPHA_GRID))

    counts = np.zeros((100, 100))       # transitions ending before t
    open_c = np.zeros(10)
    close_c = np.zeros(10)
    for t in range(n):
        if t >= TUNE_START:
            om = 0.5 * (open_c / t) + 0.05
            cm = 0.5 * (close_c / t) + 0.05
            prev = jodis[t - 1]
            row = counts[prev]
            row_n = row.sum()
            q_prod = np.outer(om, cm).ravel()
            q_mem = product_mem_probs(om, cm, jodis[t - 1] // 10,
                                      jodis[t - 2] // 10)
            preds = {"uniform": np.full(100, 0.01), "product": q_prod,
                     "product-mem": q_mem}
            ll_k, ll_a = [], []
            for idx, k in enumerate(K_GRID):
                p = (row + k) / (row_n + 100 * k)
                preds[f"trans-unif k={k}"] = p
                ll_k.append(-math.log(p[jodis[t]]))
            for idx, a in enumerate(ALPHA_GRID):
                p = (row + a * q_mem) / (row_n + a)
                preds[f"trans-mem a={a:g}"] = p
                ll_a.append(-math.log(p[jodis[t]]))
            ki = int(np.argmin(cum_ll_k))
            ai = int(np.argmin(cum_ll_a))
            preds["trans-unif(online k)"] = preds[f"trans-unif k={K_GRID[ki]}"]
            preds["trans-mem(online alpha)"] = preds[f"trans-mem a={ALPHA_GRID[ai]:g}"]
            if t >= EVAL_START:
                chosen_k.append(K_GRID[ki])
                chosen_a.append(ALPHA_GRID[ai])
            for m, p in preds.items():
                rec[m].append((t, -math.log(p[jodis[t]]),
                               topk_credit(p, jodis[t], 1),
                               topk_credit(p, jodis[t], 5),
                               topk_credit(p, jodis[t], 9),
                               p[jodis[t]], p.max()))
            cum_ll_k += ll_k
            cum_ll_a += ll_a
        # update training state with draw t (transition t-1 -> t)
        if t >= 1:
            counts[jodis[t - 1], jodis[t]] += 1
        open_c[jodis[t] // 10] += 1
        close_c[jodis[t] % 10] += 1

    blocks = [("older", EVAL_START, n - 1208),
              ("prior604", n - 1208, n - 604),
              ("prior302", n - 604, n - 302),
              ("last302", n - 302, n),
              ("last1208", n - 1208, n),
              ("POOLED eval", EVAL_START, n)]
    print(f"\n== Walk-forward: tuning targets {TUNE_START}..{EVAL_START-1} "
          f"then online; reported t>={EVAL_START} "
          f"({dates[EVAL_START]}..{dates[-1]}, {n-EVAL_START} targets)")
    for label, lo, hi in blocks:
        print(f"-- {label}: t {lo}..{hi-1} ({dates[lo]}..{dates[hi-1]}, "
              f"n={hi-lo})  [uniform: LL {math.log(100):.4f}, "
              f"top5 5.00%, top9 9.00%]")
        for m in models:
            rows = [r for r in rec[m] if lo <= r[0] < hi]
            a = np.array([r[1:] for r in rows])
            ll, t1, t5, t9, pa, ptop = a.mean(0)
            if m.startswith(("trans-unif k", "trans-mem a")) and label != "POOLED eval":
                continue
            print(f"   {m:26s} LL {ll:.4f}  top1 {t1:.2%} top5 {t5:.2%} "
                  f"top9 {t9:.2%}  mean p(act) {pa:.4%}  "
                  f"mean top1 p {ptop:.3%}  EV95 top1 {95*t1-1:+.3f} "
                  f"top5 {95*t5/5-1:+.3f}")
    # Paired log-loss differences vs product-mem, pooled + last1208.
    base = {r[0]: r[1] for r in rec["product-mem"]}
    for m in ["product", "trans-unif(online k)", "trans-mem(online alpha)"]:
        for label, lo, hi in [("POOLED", EVAL_START, n),
                              ("last1208", n - 1208, n)]:
            d = np.array([r[1] - base[r[0]] for r in rec[m]
                          if lo <= r[0] < hi])
            se = d.std(ddof=1) / math.sqrt(len(d))
            print(f"paired LL diff {m} - product-mem [{label}]: "
                  f"{d.mean():+.5f} +- {1.96*se:.5f} (95% CI, naive SE)")
    from collections import Counter
    print(f"online k chosen over eval: {Counter(chosen_k)}")
    print(f"online alpha chosen over eval: {Counter(chosen_a)}")
    print(f"jodi break-even at 95x: {BREAK_EVEN:.3%}")


def main():
    dates, jodis = load()
    rng = np.random.default_rng(SEED)
    in_sample(dates, jodis, rng)
    walk_forward(dates, jodis)


if __name__ == "__main__":
    main()
