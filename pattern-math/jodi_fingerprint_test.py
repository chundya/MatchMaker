"""Jodi distribution fingerprints (jodi workstream 4/5, 2026-12-31).

Question: does the joint distribution of the jodi (open ank, close ank)
show any fingerprint beyond (a) uniform over the 100 jodis and
(b) independent open/close anks with their observed marginals?
If neither null is rejected in a way that survives era splits, there is
no jodi-level structure to price: the best jodi probabilities remain
the product of the two ank marginals (as the current model assumes),
and every jodi stays below break-even at 90-95x (needs >~1.05-1.11%).

Definitions (repo convention, docs/guessing-methods-research.md and
docs/least-bet-popularity-research.md):
  - double / full-red jodi: open == close (00, 11, ..., 99), 10 jodis.
  - half-red / cut jodi: close = cut(open) = open +/- 5, i.e.
    |open - close| == 5 (05, 16, 27, 38, 49, 50, 61, 72, 83, 94),
    10 jodis. This is the "difference 5" class.
  - red jodi (total): doubles + half-reds, 20 jodis.
  - cut family: the 4 jodis {ab, a+5 b, a b+5, a+5 b+5} (mod 10);
    representatives a, b in 0..4 give a partition of the 100 jodis
    into 25 families of 4 (reverse jodis are NOT merged).

Tests:
  1. Uniformity chi-square over 100 jodis; open/close marginal
     chi-squares to locate any departure.
  2. Doubles / half-reds / reds vs uniform and vs independence
     expectation from the marginals.
  3. Family shares: chi-square vs uniform (4% each) and vs the
     independence expectation (mod-5 marginal products); extremes.
  4. Open x close independence: 10x10 chi-square (df 81), G-test,
     mutual information with permutation null (close shuffled),
     largest standardised residuals.
  5. Era stability: six consecutive blocks + era x category
     homogeneity tests for every fingerprint above.
  6. Most/least frequent jodis vs simulated extremes under uniform
     and under product-of-marginals multinomials.
  7. Gap distribution per jodi (draws between repeats of the same
     jodi) vs geometric / simulated sequences; current overdue list.
  8. Jodi sum (o+c), difference (c-o), berij (o+c mod 10) and
     difference mod 10 vs uniform-jodi and independence expectations.

All simulations use fixed seeds. Multiple-testing caution: this script
runs dozens of tests, so isolated p ~ 0.01-0.05 results are expected
under the nulls and only era-consistent, mechanism-backed departures
would justify a model change.

Result (2026-12-31, 4,138 valid draws): the static jodi distribution
is a clean null, if anything over-even. Uniformity chi2=83.2 df=99
p=0.87; open x close independence chi2=57.8 df=81 p=0.98, MI below
its permutation null mean; doubles 10.20% (indep exp 9.97%),
half-reds 9.96% (exp 10.02%), reds 20.15% (exp 19.99%); families
chi2 p=0.98; sum/difference/berij all match independence; era
homogeneity p=0.95-1.00 throughout; most frequent jodi 31 (56) is
below the simulated uniform max mean (58.4). The one anomaly is
temporal: same-jodi gaps cluster short (gap<=10: 11.57% vs 10.38%
circular-shift null, percentile 100/1000) with extreme long gaps
(13: 1,446; 86 overdue 1,032), but the short-gap excess is
concentrated in the first two eras and absent in the latest
(9.87% vs 10.43% null), so it reads as early-era heterogeneity,
not a current exploitable effect. No model change: jodi
probabilities stay the product of the ank probabilities, with no
double/red/family adjustment and no due-jodi boost.
"""
import csv
import math
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

DATA = Path(__file__).parent / "data" / "kalyan.csv"
SEED = 20261231


def load():
    """Valid draw = 3-digit pannas both sides (repo convention, 4,138 rows).

    Anks are derived from the panna digit sums, not the jodi column:
    the jodi column disagrees with the pannas in 35 valid rows
    (transcription errors in the source chart), and recent scripts
    (adversarial_review_test, calendar_effects_test) all derive anks
    from pannas. File order is the true draw sequence; some date
    labels are wrong-year, so era labels below are approximate.
    """
    rows, bad_jodi = [], 0
    for r in csv.DictReader(open(DATA)):
        if len(r["open"]) == 3 and r["open"].isdigit() \
                and len(r["close"]) == 3 and r["close"].isdigit():
            o = sum(int(d) for d in r["open"]) % 10
            c = sum(int(d) for d in r["close"]) % 10
            if r["jodi"].zfill(2) != f"{o}{c}":
                bad_jodi += 1
            rows.append((r["date"], o, c))
    return rows, bad_jodi


def chi2(obs, exp):
    obs, exp = np.asarray(obs, float), np.asarray(exp, float)
    return float(np.sum((obs - exp) ** 2 / exp))


def p_chi2(x, df):
    return float(stats.chi2.sf(x, df))


def table(pairs):
    t = np.zeros((10, 10))
    for o, c in pairs:
        t[o, c] += 1
    return t


def indep_expected(t):
    n = t.sum()
    return np.outer(t.sum(1), t.sum(0)) / n


def mutual_info_nats(t):
    n = t.sum()
    p = t / n
    po, pc = p.sum(1), p.sum(0)
    nz = p > 0
    return float(np.sum(p[nz] * np.log(p[nz] / np.outer(po, pc)[nz])))


def class_report(label, k, n, p_uniform, p_indep):
    """Rate vs uniform (exact binomial) and vs independence expectation (z)."""
    z = (k - n * p_indep) / math.sqrt(n * p_indep * (1 - p_indep))
    bt = stats.binomtest(k, n, p_uniform)
    print(f"{label}: {k}/{n} = {k/n:.2%} | uniform {p_uniform:.0%} "
          f"(exact binom p={bt.pvalue:.3f}) | independence exp "
          f"{p_indep:.2%} ({n*p_indep:.1f}), z={z:+.2f}")
    return k / n


def is_double(o, c):
    return o == c


def is_half_red(o, c):
    return abs(o - c) == 5


def family_id(o, c):
    return (o % 5) * 5 + (c % 5)


def fingerprints(rows, label):
    """One-line fingerprint summary for a slice (used for eras)."""
    pairs = [(o, c) for _, o, c in rows]
    n = len(pairs)
    t = table(pairs)
    exp_i = indep_expected(t)
    x_unif = chi2(t.ravel(), np.full(100, n / 100))
    x_ind = chi2(t.ravel(), exp_i.ravel())
    mi = mutual_info_nats(t)
    dbl = sum(is_double(o, c) for o, c in pairs) / n
    half = sum(is_half_red(o, c) for o, c in pairs) / n
    fam = Counter(family_id(o, c) for o, c in pairs)
    fam_counts = [fam.get(i, 0) for i in range(25)]
    x_fam = chi2(fam_counts, np.full(25, n / 25))
    berij = Counter((o + c) % 10 for o, c in pairs)
    x_ber = chi2([berij.get(i, 0) for i in range(10)], np.full(10, n / 10))
    print(f"{label} n={n}: unif chi2={x_unif:.1f} p={p_chi2(x_unif,99):.3f} | "
          f"indep chi2={x_ind:.1f} p={p_chi2(x_ind,81):.3f} MI={mi*1000:.2f} mnats | "
          f"dbl {dbl:.2%} half-red {half:.2%} red {dbl+half:.2%} | "
          f"fam chi2={x_fam:.1f} p={p_chi2(x_fam,24):.3f} | "
          f"berij chi2={x_ber:.1f} p={p_chi2(x_ber,9):.3f}")


def gap_stats(seq):
    """Completed same-jodi gaps + current overdue for a jodi sequence."""
    last = {}
    gaps = []
    for i, j in enumerate(seq):
        if j in last:
            gaps.append(i - last[j])
        last[j] = i
    gaps = np.asarray(gaps, float)
    n = len(seq)
    overdue = np.array([n - 1 - last.get(j, -1) for j in range(100)])
    return {
        "n_gaps": len(gaps), "mean": gaps.mean(), "median": np.median(gaps),
        "sd": gaps.std(), "gap1": float(np.mean(gaps == 1)),
        "le10": float(np.mean(gaps <= 10)), "gt200": float(np.mean(gaps > 200)),
        "max_gap": gaps.max(), "max_overdue": overdue.max(),
        "never": int(np.sum(overdue == n)),
    }, gaps, overdue


def main():
    rows, bad = load()
    n = len(rows)
    pairs = [(o, c) for _, o, c in rows]
    opens = np.array([o for o, _ in pairs])
    closes = np.array([c for _, c in pairs])
    jodis = opens * 10 + closes
    t = table(pairs)
    exp_i = indep_expected(t)
    po, pc = t.sum(1) / n, t.sum(0) / n
    print(f"{n} valid draws, {rows[0][0]}..{rows[-1][0]}; "
          f"jodi/panna-sum mismatches: {bad}")

    # ---- 1. Uniformity + marginals -------------------------------------
    print("\n== 1. Uniformity ==")
    x = chi2(t.ravel(), np.full(100, n / 100))
    print(f"100 jodis vs uniform (exp {n/100:.2f}/cell): chi2={x:.2f} df=99 "
          f"p={p_chi2(x,99):.4f}")
    for name, marg in (("open", t.sum(1)), ("close", t.sum(0))):
        xm = chi2(marg, np.full(10, n / 10))
        print(f"{name} marginal vs uniform: chi2={xm:.2f} df=9 p={p_chi2(xm,9):.4f} "
              f"counts={marg.astype(int).tolist()}")
    print(f"open %:  {[round(100*v,2) for v in po]}")
    print(f"close %: {[round(100*v,2) for v in pc]}")

    # ---- 2. Doubles / reds ---------------------------------------------
    print("\n== 2. Doubles, half-reds (diff 5), reds ==")
    p_dbl_i = float(np.sum(po * pc))
    p_half_i = float(sum(po[o] * pc[c] for o in range(10) for c in range(10)
                         if abs(o - c) == 5))
    class_report("doubles (full-red) ", sum(is_double(o, c) for o, c in pairs),
                 n, 0.10, p_dbl_i)
    class_report("half-reds (diff 5) ", sum(is_half_red(o, c) for o, c in pairs),
                 n, 0.10, p_half_i)
    class_report("reds (dbl+half)    ",
                 sum(is_double(o, c) or is_half_red(o, c) for o, c in pairs),
                 n, 0.20, p_dbl_i + p_half_i)
    print("per-double observed vs independence-expected count:")
    for d in range(10):
        print(f"  {d}{d}: {int(t[d,d])} vs {exp_i[d,d]:.1f}")
    print("per-half-red observed vs independence-expected count:")
    for o in range(10):
        c = o + 5 if o < 5 else o - 5
        print(f"  {o}{c}: {int(t[o,c])} vs {exp_i[o,c]:.1f}")

    # ---- 3. Families ----------------------------------------------------
    print("\n== 3. Cut families (25 x 4 jodis) ==")
    fam_counts = np.array([sum(t[o, c] for o in range(10) for c in range(10)
                               if family_id(o, c) == f) for f in range(25)], float)
    # Independence expectation: P(open mod5=a) * P(close mod5=b) * n.
    po5 = np.array([po[a] + po[a + 5] for a in range(5)])
    pc5 = np.array([pc[b] + pc[b + 5] for b in range(5)])
    fam_exp_i = np.outer(po5, pc5).ravel() * n
    xf = chi2(fam_counts, np.full(25, n / 25))
    xfi = chi2(fam_counts, fam_exp_i)
    print(f"vs uniform 4% each (exp {n/25:.1f}): chi2={xf:.2f} df=24 p={p_chi2(xf,24):.4f}")
    print(f"vs independence (mod-5 marginals): chi2={xfi:.2f} df=16 p={p_chi2(xfi,16):.4f}")
    order = np.argsort(-fam_counts)
    def fam_name(f):
        a, b = divmod(int(f), 5)
        return "{" + ",".join(f"{o}{c}" for o in (a, a + 5) for c in (b, b + 5)) + "}"
    print("top families:    " + "; ".join(
        f"{fam_name(f)} {int(fam_counts[f])} ({fam_counts[f]/n:.2%}, "
        f"indep exp {fam_exp_i[f]:.1f})" for f in order[:5]))
    print("bottom families: " + "; ".join(
        f"{fam_name(f)} {int(fam_counts[f])} ({fam_counts[f]/n:.2%}, "
        f"indep exp {fam_exp_i[f]:.1f})" for f in order[-5:][::-1]))
    print(f"family count mean {fam_counts.mean():.1f} sd {fam_counts.std():.1f} "
          f"(uniform multinomial sd {math.sqrt(n*0.04*0.96):.1f})")

    # ---- 4. Independence ------------------------------------------------
    print("\n== 4. Open x close independence ==")
    xi = chi2(t.ravel(), exp_i.ravel())
    g = 2 * float(np.sum(t[t > 0] * np.log(t[t > 0] / exp_i[t > 0])))
    mi = mutual_info_nats(t)
    mi_mm = mi - 81 / (2 * n)  # Miller-Madow bias correction (nats)
    print(f"chi2={xi:.2f} df=81 p={p_chi2(xi,81):.4f}; G={g:.2f} p={p_chi2(g,81):.4f}")
    print(f"MI={mi:.5f} nats = {mi/math.log(2):.5f} bits; "
          f"Miller-Madow corrected {mi_mm:.5f} nats; "
          f"Cramer V={math.sqrt(xi/(n*9)):.4f}")
    rng = np.random.default_rng(SEED)
    nperm = 20000
    base = opens * 10
    perm_chi2 = np.empty(nperm)
    perm_mi = np.empty(nperm)
    for i in range(nperm):
        tp = np.bincount(base + rng.permutation(closes),
                         minlength=100).reshape(10, 10).astype(float)
        perm_chi2[i] = chi2(tp.ravel(), exp_i.ravel())
        perm_mi[i] = mutual_info_nats(tp)
    print(f"permutation ({nperm} shuffles of close): chi2 p="
          f"{np.mean(perm_chi2 >= xi):.4f}, MI p={np.mean(perm_mi >= mi):.4f}; "
          f"null MI mean {perm_mi.mean():.5f} nats, 95th pct "
          f"{np.percentile(perm_mi,95):.5f}")
    resid = (t - exp_i) / np.sqrt(exp_i)
    flat = np.argsort(-np.abs(resid.ravel()))[:10]
    print("largest |standardised residuals| (obs vs indep exp):")
    for idx in flat:
        o, c = divmod(int(idx), 10)
        print(f"  {o}{c}: obs {int(t[o,c])} exp {exp_i[o,c]:.1f} resid {resid[o,c]:+.2f}")
    print(f"residual sd {resid.std():.3f} (expect ~0.9 under independence "
          f"after fitting marginals); cells |resid|>2: "
          f"{int(np.sum(np.abs(resid)>2))}, >2.5: {int(np.sum(np.abs(resid)>2.5))}, "
          f">3: {int(np.sum(np.abs(resid)>3))} (expect ~4.6 / 1.2 / 0.3 of 100)")

    # ---- 5. Era stability ----------------------------------------------
    print("\n== 5. Era stability (six consecutive blocks + last 302) ==")
    block = n // 6
    eras = []
    for i in range(6):
        chunk = rows[i * block:(i + 1) * block if i < 5 else n]
        eras.append(chunk)
        fingerprints(chunk, f"era{i+1} {chunk[0][0]}..{chunk[-1][0]}")
    fingerprints(rows[-302:], f"last302 {rows[-302][0]}..{rows[-1][0]}")
    fingerprints(rows, "ALL    ")
    # Homogeneity across eras.
    def homogeneity(label, cat_fn, k):
        tab = np.zeros((6, k))
        for i, chunk in enumerate(eras):
            for _, o, c in chunk:
                tab[i, cat_fn(o, c)] += 1
        exp = np.outer(tab.sum(1), tab.sum(0)) / tab.sum()
        xh = chi2(tab.ravel(), exp.ravel())
        df = 5 * (k - 1)
        print(f"homogeneity era x {label}: chi2={xh:.1f} df={df} p={p_chi2(xh,df):.4f}")
    homogeneity("double(2)", lambda o, c: int(is_double(o, c)), 2)
    homogeneity("half-red(2)", lambda o, c: int(is_half_red(o, c)), 2)
    homogeneity("red(2)", lambda o, c: int(is_double(o, c) or is_half_red(o, c)), 2)
    homogeneity("family(25)", family_id, 25)
    homogeneity("berij(10)", lambda o, c: (o + c) % 10, 10)
    homogeneity("jodi(100)", lambda o, c: o * 10 + c, 100)
    homogeneity("open(10)", lambda o, c: o, 10)
    homogeneity("close(10)", lambda o, c: c, 10)

    # ---- 6. Extremes vs simulation --------------------------------------
    print("\n== 6. Most/least frequent jodis vs simulated extremes ==")
    counts = t.ravel()
    order = np.argsort(-counts)
    print("top 10:    " + ", ".join(
        f"{int(j):02d}:{int(counts[j])} (indep exp {exp_i.ravel()[j]:.1f})"
        for j in order[:10]))
    print("bottom 10: " + ", ".join(
        f"{int(j):02d}:{int(counts[j])} (indep exp {exp_i.ravel()[j]:.1f})"
        for j in order[-10:][::-1]))
    nsim = 20000
    for label, probs in (("uniform", np.full(100, 0.01)),
                         ("product-of-marginals", np.outer(po, pc).ravel())):
        sims = rng.multinomial(n, probs, size=nsim)
        mx, mn = sims.max(1), sims.min(1)
        rng_ = mx - mn
        sim_chi2 = np.sum((sims - n * probs) ** 2 / (n * probs), axis=1)
        obs_chi2 = chi2(counts, n * probs)
        print(f"{label}: obs max {int(counts.max())} (sim mean {mx.mean():.1f}, "
              f"95% range {np.percentile(mx,2.5):.0f}-{np.percentile(mx,97.5):.0f}, "
              f"P(sim max>=obs)={np.mean(mx>=counts.max()):.3f}); "
              f"obs min {int(counts.min())} (sim mean {mn.mean():.1f}, "
              f"95% range {np.percentile(mn,2.5):.0f}-{np.percentile(mn,97.5):.0f}, "
              f"P(sim min<=obs)={np.mean(mn<=counts.min()):.3f}); "
              f"obs range {int(counts.max()-counts.min())} (sim mean {rng_.mean():.1f}, "
              f"P(sim range>=obs)={np.mean(rng_>=counts.max()-counts.min()):.3f}); "
              f"chi2 vs this null obs {obs_chi2:.1f} sim p={np.mean(sim_chi2>=obs_chi2):.4f}"
              + (" (unadjusted for fitted marginals; permutation p in "
                 "section 4 is the reference)" if label != "uniform" else ""))
    # Family extremes under uniform.
    sims_f = rng.multinomial(n, np.full(25, 0.04), size=nsim)
    print(f"family extremes uniform sim: obs max {int(fam_counts.max())} "
          f"(sim mean {sims_f.max(1).mean():.1f}, P>=obs "
          f"{np.mean(sims_f.max(1)>=fam_counts.max()):.3f}); obs min "
          f"{int(fam_counts.min())} (sim mean {sims_f.min(1).mean():.1f}, P<=obs "
          f"{np.mean(sims_f.min(1)<=fam_counts.min()):.3f})")

    # ---- 7. Gaps ---------------------------------------------------------
    print("\n== 7. Same-jodi gap distribution vs geometric/simulated ==")
    obs, gaps, overdue = gap_stats(jodis.tolist())
    print(f"completed gaps: {obs['n_gaps']} (geometric p=0.01 mean 100, "
          f"median {math.log(0.5)/math.log(0.99):.0f}, sd ~99.5; finite-window "
          f"completed-gap mean is biased low, compare with sims)")
    print(f"obs mean {obs['mean']:.1f} median {obs['median']:.0f} sd {obs['sd']:.1f} "
          f"gap=1 {obs['gap1']:.2%} (geom 1.00%) gap<=10 {obs['le10']:.2%} "
          f"(geom {1-0.99**10:.2%}) gap>200 {obs['gt200']:.2%} "
          f"(geom {0.99**200:.2%}) max gap {obs['max_gap']:.0f}")
    # Hazard by gap band: P(gap in band | gap >= band start), completed gaps.
    bands = [(1, 1), (2, 5), (6, 10), (11, 25), (26, 50), (51, 100),
             (101, 200), (201, 10 ** 9)]
    print("hazard per draw by gap band (completed gaps; geom p=0.01 flat):")
    for lo, hi in bands:
        at_risk = np.sum(gaps >= lo)
        hits = np.sum((gaps >= lo) & (gaps <= hi))
        width = hi - lo + 1 if hi < 10 ** 9 else None
        haz = 1 - (1 - hits / at_risk) ** (1 / width) if width else hits / at_risk
        print(f"  gap {lo}-{hi if hi<10**9 else '+'}: {hits}/{at_risk} "
              f"per-draw hazard {haz:.2%}")
    ks = stats.kstest(gaps, lambda x: 1 - 0.99 ** np.floor(x))
    print(f"KS vs geometric(0.01): D={ks.statistic:.4f} p={ks.pvalue:.4f} "
          f"(discrete + completed-gap censoring make this approximate; "
          f"sims below are the reference)")
    # Lag-repeat decomposition: exact-jodi repeats can be elevated purely
    # by ank-level memory (known open lag-1/lag-2 repeat) with no
    # jodi-specific clustering. Product of the two sides' repeat rates
    # is the no-jodi-clustering prediction.
    for lag in (1, 2, 3, 6):
        ro = np.mean(opens[lag:] == opens[:-lag])
        rc = np.mean(closes[lag:] == closes[:-lag])
        rj = np.mean(jodis[lag:] == jodis[:-lag])
        print(f"lag {lag} repeat: open {ro:.2%} close {rc:.2%} "
              f"product {ro*rc:.2%} exact jodi {rj:.2%}")
    nseq = 1000
    for label, gen in (
            ("uniform jodi sequences",
             lambda: rng.integers(0, 100, size=n)),
            ("independent marginals sequences",
             lambda: rng.choice(10, size=n, p=po) * 10
                     + rng.choice(10, size=n, p=pc)),
            # Circular shift of the close sequence: preserves BOTH sides'
            # exact sequences (marginals, era drift, ank memory) and
            # breaks only the same-day open-close pairing. This is the
            # right null for "jodi clustering beyond ank-level effects".
            ("circular-shift close (ank sequences preserved)",
             lambda: opens * 10 + np.roll(
                 closes, int(rng.integers(30, n - 30))))):
        keys = ["mean", "median", "sd", "gap1", "le10", "gt200",
                "max_gap", "max_overdue", "never"]
        sim = {k: np.empty(nseq) for k in keys}
        for i in range(nseq):
            s, _, _ = gap_stats(gen().tolist())
            for k in keys:
                sim[k][i] = s[k]
        print(f"{label} ({nseq} sims), obs vs sim mean [2.5-97.5 pct], obs percentile:")
        for k in keys:
            pct = 100 * np.mean(sim[k] <= obs[k]) if sim[k].std() > 0 else float("nan")
            print(f"  {k}: obs {obs[k]:.4g} sim {sim[k].mean():.4g} "
                  f"[{np.percentile(sim[k],2.5):.4g}, {np.percentile(sim[k],97.5):.4g}] "
                  f"pctile {pct:.0f}")
    # Where does the short-gap excess live? Pooled exact-jodi repeat at
    # lags 1-10 and gap<=10 share by era, both vs circular-shift null.
    def lag_repeat(seq, lags):
        return float(np.mean([np.mean(seq[l:] == seq[:-l]) for l in lags]))
    def era_le10(seq):
        last_d, out = {}, [[] for _ in range(6)]
        for i, j in enumerate(seq.tolist()):
            if j in last_d:
                out[min(5, 6 * i // n)].append(i - last_d[j] <= 10)
            last_d[j] = i
        return np.array([np.mean(x) for x in out])
    nshift = 300
    shift_seqs = [opens * 10 + np.roll(closes, int(rng.integers(30, n - 30)))
                  for _ in range(nshift)]
    for lags in (range(1, 11), range(1, 21)):
        lags = list(lags)
        obs_lr = lag_repeat(jodis, lags)
        sim_lr = np.array([lag_repeat(s, lags) for s in shift_seqs])
        print(f"pooled exact-jodi repeat lags {lags[0]}-{lags[-1]}: "
              f"obs {obs_lr:.2%} shift-null mean {sim_lr.mean():.2%} "
              f"obs pctile {100*np.mean(sim_lr<=obs_lr):.1f}")
    obs_era = era_le10(jodis)
    sim_era = np.array([era_le10(s) for s in shift_seqs])
    print("gap<=10 share by era (obs vs circular-shift mean, obs pctile):")
    for i in range(6):
        print(f"  era{i+1}: obs {obs_era[i]:.2%} shift {sim_era[:,i].mean():.2%} "
              f"pctile {100*np.mean(sim_era[:,i]<=obs_era[i]):.1f}")
    od_order = np.argsort(-overdue)[:10]
    print("most overdue jodis at dataset end (draws since last seen): " +
          ", ".join(f"{int(j):02d}:{int(overdue[j])}" for j in od_order))
    # Longest completed gap per jodi, top few.
    last, longest = {}, {}
    for i, j in enumerate(jodis.tolist()):
        if j in last:
            longest[j] = max(longest.get(j, 0), i - last[j])
        last[j] = i
    print("longest completed gaps: " + ", ".join(
        f"{j:02d}:{g}" for j, g in sorted(longest.items(), key=lambda kv: -kv[1])[:8]))

    # ---- 8. Sum / difference --------------------------------------------
    print("\n== 8. Sum, difference, berij ==")
    def dist_report(label, values, support, p_uniform_jodi, p_indep):
        cnt = np.array([np.sum(values == v) for v in support], float)
        xu = chi2(cnt, np.array(p_uniform_jodi) * n)
        xi_ = chi2(cnt, np.array(p_indep) * n)
        df = len(support) - 1
        print(f"{label}: chi2 vs uniform-jodi {xu:.1f} df={df} p={p_chi2(xu,df):.4f}; "
              f"vs independence {xi_:.1f} p={p_chi2(xi_,df):.4f} "
              f"(df not reduced for fitted marginals: conservative)")
        print(f"  obs%:  {[round(100*v/n,2) for v in cnt]}")
        print(f"  indep%: {[round(100*v,2) for v in p_indep]}")
        return cnt
    sums = opens + closes
    sup = list(range(19))
    p_unif = [ (10 - abs(s - 9)) / 100 for s in sup]
    p_ind = [sum(po[o] * pc[s - o] for o in range(10) if 0 <= s - o < 10)
             for s in sup]
    dist_report("sum o+c (0..18)", sums, sup, p_unif, p_ind)
    diffs = closes - opens
    sup = list(range(-9, 10))
    p_unif = [(10 - abs(d)) / 100 for d in sup]
    p_ind = [sum(po[o] * pc[o + d] for o in range(10) if 0 <= o + d < 10)
             for d in sup]
    dist_report("difference c-o (-9..9)", diffs, sup, p_unif, p_ind)
    berij = (opens + closes) % 10
    p_ind = [sum(po[o] * pc[(b - o) % 10] for o in range(10)) for b in range(10)]
    dist_report("berij (o+c) mod 10", berij, list(range(10)),
                [0.1] * 10, p_ind)
    dmod = (closes - opens) % 10
    p_ind = [sum(po[o] * pc[(o + d) % 10] for o in range(10)) for d in range(10)]
    dist_report("difference (c-o) mod 10", dmod, list(range(10)),
                [0.1] * 10, p_ind)
    # Era stability for sum/diff (chi2 vs within-era independence).
    print("era sum/diff chi2 vs within-era independence (df=18 each):")
    for i, chunk in enumerate(eras):
        cp = [(o, c) for _, o, c in chunk]
        ct = table(cp)
        cpo, cpc = ct.sum(1) / len(cp), ct.sum(0) / len(cp)
        co = np.array([o for o, _ in cp]); cc = np.array([c for _, c in cp])
        out = []
        for vals, support, fn in (
                (co + cc, range(19),
                 lambda s: sum(cpo[o] * cpc[s - o] for o in range(10)
                               if 0 <= s - o < 10)),
                (cc - co, range(-9, 10),
                 lambda d: sum(cpo[o] * cpc[o + d] for o in range(10)
                               if 0 <= o + d < 10))):
            cnt = np.array([np.sum(vals == v) for v in support], float)
            exp = np.array([fn(v) for v in support]) * len(cp)
            xv = chi2(cnt, exp)
            out.append(f"chi2={xv:.1f} p={p_chi2(xv,18):.3f}")
        print(f"  era{i+1} {chunk[0][0]}..{chunk[-1][0]}: sum {out[0]} | diff {out[1]}")


if __name__ == "__main__":
    main()
