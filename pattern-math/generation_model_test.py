#!/usr/bin/env python3
"""Operator fingerprint / generation model -- 2026-12-29 (workstream 2).

Question: what digit-level generation mechanism, if any, reproduces the
joint fingerprint of the Kalyan panel (type mix, digit marginals, ank
marginals, digit-pair co-occurrence, same-day open/close overlap, TP
counts, DP clustering), and does it change between eras (pre/post 2020)?

Candidate mechanisms, fitted separately by side x era (and pooled):
  (a) independent digits with taste weights w_d
  (b) 40-card pot without replacement (4 copies/digit, no parameters);
      (b') sensitivity: same pot but copies drawn with taste weights
  (c) picker with repeat avoidance: P(panna) ~ mult * prod(w_d) * r^(#equal pairs)
      (SP factor 1, DP r, TP r^3 -- one repeat-aversion parameter)
  (d) independent digits + explicit type rejection:
      P(panna) ~ mult * prod(w_d) * a_DP / a_TP (SP factor 1);
      a = acceptance probability if rejection-and-redraw is the story.
      (d) nests (c) under a_TP = a_DP^3, so the c-vs-d likelihood ratio
      tests whether TP needs a penalty beyond pairwise repeat aversion.
  (e) same-day overlap avoidance on top of (d) marginals:
      P(open,close) ~ P_open * P_close * s_k, k = multiset digit overlap
      0..3 (k=3 is exactly the identical panna). Free s1,s2,s3 vs
      geometric s^k vs independence.

Fitting is exact maximum likelihood over the 220 pannas (no simulation
needed for the marginals); simulation (seeded) is used only for sampling
distributions of fingerprint discrepancies (ank chi2, pair adjacency,
overlap shares, exact-match count, DP clustering) under each fitted
mechanism -- a posterior-predictive style check. Note the tautology
guard: (d) matches digit marginals and type mix by construction (they
are its sufficient statistics), so the discriminating fingerprints are
ank marginals, pair co-occurrence beyond same-digit pairs, overlap,
DP clustering, cross-era parameter stability, and out-of-era log-loss.

Era split by date label < 2020-01-01 vs >= (some source labels are
wrong-year, so treat the boundary as approximate; counts printed).
"""
import collections
import csv
import itertools
import math
import os

import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2

RNG = np.random.default_rng(20261229)
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- data
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "data/kalyan.csv")))
        if len(r["open"]) == 3 and len(r["close"]) == 3
        and r["open"].isdigit() and r["close"].isdigit()]
PANNAS = ["".join(c) for c in itertools.combinations_with_replacement("0123456789", 3)]
IDX = {p: i for i, p in enumerate(PANNAS)}
DIG = np.array([[int(ch) for ch in p] for p in PANNAS])          # 220x3
DCNT = np.zeros((220, 10))
for i, p in enumerate(PANNAS):
    for ch in p:
        DCNT[i, int(ch)] += 1
TYPE = np.array([0 if len(set(p)) == 3 else 1 if len(set(p)) == 2 else 2
                 for p in PANNAS])                                # 0 SP 1 DP 2 TP
MULT = np.array([6.0, 3.0, 1.0])[TYPE]
ANK = DIG.sum(axis=1) % 10
EQPAIRS = np.array([0, 1, 3])[TYPE]
# pair counts per panna over 55 unordered digit pairs
PAIRS = [(a, b) for a in range(10) for b in range(a, 10)]
PAIRIDX = {p: i for i, p in enumerate(PAIRS)}
PAIRCNT = np.zeros((220, 55))
for i, p in enumerate(PANNAS):
    for x, y in itertools.combinations(sorted(int(c) for c in p), 2):
        PAIRCNT[i, PAIRIDX[(x, y)]] += 1
ADJ = np.array([1.0 if abs(a - b) == 1 else 0.0 for a, b in PAIRS])
SAME = np.array([1.0 if a == b else 0.0 for a, b in PAIRS])
# overlap matrix between pannas (multiset intersection size)
OVL = np.minimum(DCNT[:, None, :], DCNT[None, :, :]).sum(axis=2).astype(int)

ERAS = {"pre2020": [r for r in rows if r["date"] < "2020"],
        "post2020": [r for r in rows if r["date"] >= "2020"],
        "all": rows}


def counts(sub, side):
    c = np.zeros(220)
    for r in sub:
        c[IDX["".join(sorted(r[side]))]] += 1
    return c


# ---------------------------------------------------------------- models
def softmax_w(theta):
    lw = np.append(theta[:9], 0.0)
    lw = lw - lw.max()
    w = np.exp(lw)
    return w / w.sum(), lw - np.log(np.exp(lw).sum())


def probs_abcd(model, theta):
    """Panna probabilities for models a/c/d (theta = 9 taste + extras)."""
    _, lw = softmax_w(theta)
    logu = np.log(MULT) + DCNT @ lw
    if model == "c":
        logu = logu + EQPAIRS * theta[9]
    elif model == "d":
        logu = logu + np.where(TYPE == 1, theta[9], np.where(TYPE == 2, theta[10], 0.0))
    logu = logu - logu.max()
    p = np.exp(logu)
    return p / p.sum()


def probs_pot(k=4):
    """k copies per digit, 3 drawn without replacement, uniform copies."""
    from math import comb
    u = np.array([np.prod([comb(k, int(DCNT[i, d])) for d in range(10)
                           if DCNT[i, d] > 0]) for i in range(220)], dtype=float)
    return u / u.sum()


# ordered triples for the taste-weighted pot (b')
TRIPLES = np.array(list(itertools.product(range(10), repeat=3)))
TRIP_IDX = np.array([IDX["".join(sorted(str(d) for d in t))] for t in TRIPLES])
BEFORE = np.zeros((1000, 3, 10))   # copies of each digit used before draw j
for t_i, t in enumerate(TRIPLES):
    for j in range(3):
        for d in t[:j]:
            BEFORE[t_i, j, d] += 1


def probs_pot_taste(theta):
    w, _ = softmax_w(theta)
    p = np.ones(1000)
    for j in range(3):
        d = TRIPLES[:, j]
        num = (4 - BEFORE[:, j, :][np.arange(1000), d]) * w[d]
        den = 4 * w.sum() - BEFORE[:, j, :] @ w
        p = p * num / den
    out = np.zeros(220)
    np.add.at(out, TRIP_IDX, p)
    return out / out.sum()


NPARAM = {"a": 9, "b": 0, "b'": 9, "c": 10, "d": 11}


def fit(model, cnt, x0=None):
    n = cnt.sum()
    if model == "b":
        p = probs_pot(4)
        return {"model": model, "theta": None, "p": p,
                "ll": float(cnt @ np.log(p)), "n": n}
    k = NPARAM[model]
    if x0 is None:
        x0 = np.zeros(k)
        if model == "c":
            x0[9] = math.log(0.85)
        if model == "d":
            x0[9], x0[10] = math.log(0.85), math.log(0.15)
    fun = (lambda th: -float(cnt @ np.log(probs_pot_taste(th)))) if model == "b'" \
        else (lambda th: -float(cnt @ np.log(probs_abcd(model, th))))
    res = minimize(fun, x0, method="BFGS",
                   options={"maxiter": 500})
    p = probs_pot_taste(res.x) if model == "b'" else probs_abcd(model, res.x)
    return {"model": model, "theta": res.x, "p": p,
            "ll": float(cnt @ np.log(p)), "n": n}


def aic(f):
    return 2 * NPARAM[f["model"]] - 2 * f["ll"]


def params_str(f):
    if f["model"] == "b":
        return "-"
    w, _ = softmax_w(f["theta"])
    s = f"w0={w[0]*100:.1f} w1={w[1]*100:.1f} w9={w[9]*100:.1f} max/min={w.max()/w.min():.2f}"
    if f["model"] == "c":
        s += f" r={math.exp(f['theta'][9]):.3f}"
    if f["model"] == "d":
        s += (f" aDP={math.exp(f['theta'][9]):.3f} aTP={math.exp(f['theta'][10]):.3f}"
              f" (rej DP {1-math.exp(f['theta'][9]):.2f} TP {1-math.exp(f['theta'][10]):.2f})")
    return s


# ---------------------------------------------------------------- fingerprints
def fingerprints(p, cnt):
    """Expected (under p) vs observed fingerprint stats for one side."""
    n = cnt.sum()
    obs = cnt / n
    typ_e = np.array([p[TYPE == t].sum() for t in range(3)])
    typ_o = np.array([obs[TYPE == t].sum() for t in range(3)])
    dig_e = (p @ DCNT) / 3
    dig_o = (obs @ DCNT) / 3
    ank_e = np.array([p[ANK == a].sum() for a in range(10)])
    ank_o = np.array([obs[ANK == a].sum() for a in range(10)])
    ank_chi2 = float(n * np.sum((ank_o - ank_e) ** 2 / ank_e))
    pair_e = (p @ PAIRCNT) / 3
    pair_o = (obs @ PAIRCNT) / 3
    return dict(typ_e=typ_e, typ_o=typ_o, dig_e=dig_e, dig_o=dig_o,
                ank_e=ank_e, ank_o=ank_o, ank_chi2=ank_chi2,
                same_e=float(pair_e @ SAME), same_o=float(pair_o @ SAME),
                adj_e=float(pair_e @ ADJ), adj_o=float(pair_o @ ADJ),
                tp_exp=float(n * typ_e[2]), tp_obs=float(cnt[TYPE == 2].sum()))


# ---------------------------------------------------------------- overlap (e)
def fit_overlap(po, pc, pairs):
    """pairs: list of (open_idx, close_idx). Free s1..s3 and geometric."""
    base = np.outer(po, pc)
    mass_k = np.array([base[OVL == k].sum() for k in range(4)])
    obs_k = np.bincount([OVL[o, c] for o, c in pairs], minlength=4).astype(float)
    n = len(pairs)
    ll_indep = float(sum(math.log(po[o]) + math.log(pc[c]) for o, c in pairs))

    def nll_free(ls):
        s = np.exp(np.append(0.0, ls))
        return -(obs_k @ np.log(s) - n * math.log(mass_k @ s))

    def nll_geo(ls):
        s = np.exp(ls[0]) ** np.arange(4)
        return -(obs_k @ np.log(s) - n * math.log(mass_k @ s))

    rf = minimize(nll_free, np.zeros(3), method="Nelder-Mead",
                  options={"maxiter": 2000, "xatol": 1e-6, "fatol": 1e-8})
    rg = minimize(nll_geo, np.zeros(1), method="Nelder-Mead")
    s_free = np.exp(np.append(0.0, rf.x))
    return dict(mass_k=mass_k, obs_k=obs_k, n=n, ll_indep=ll_indep,
                s_free=s_free,
                dll_free=float(-rf.fun), s_geo=float(math.exp(rg.x[0])),
                dll_geo=float(-rg.fun))


# ---------------------------------------------------------------- simulation
def simulate(po, pc, s, n, reps=2000):
    """Simulate n-day datasets; s = overlap factors (len4) or None.
    Returns dict of fingerprint stat arrays across reps."""
    if s is None:
        joint = np.outer(po, pc).ravel()
    else:
        joint = (np.outer(po, pc) * s[OVL]).ravel()
    joint = joint / joint.sum()
    draws = RNG.choice(220 * 220, size=(reps, n), p=joint)
    o_idx, c_idx = draws // 220, draws % 220
    o_dp = TYPE[o_idx] == 1
    c_dp = TYPE[c_idx] == 1
    ovl = OVL[o_idx, c_idx]
    stats = {}
    for k in range(4):
        stats[f"ovl{k}"] = (ovl == k).mean(axis=1)
    stats["exact_n"] = (ovl == 3).sum(axis=1).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        stats["dp_diff"] = (np.where(o_dp.sum(1) > 0,
                                     (c_dp & o_dp).sum(1) / np.maximum(o_dp.sum(1), 1), np.nan)
                            - np.where((~o_dp).sum(1) > 0,
                                       (c_dp & ~o_dp).sum(1) / np.maximum((~o_dp).sum(1), 1), np.nan))
    # lag-1 DP clustering, close side (sequence within simulated dataset)
    prev_dp, cur_dp = c_dp[:, :-1], c_dp[:, 1:]
    stats["lag1_dp_diff"] = ((cur_dp & prev_dp).sum(1) / prev_dp.sum(1)
                             - (cur_dp & ~prev_dp).sum(1) / (~prev_dp).sum(1))
    # ank chi2 vs model-expected ank marginal (close side, marginal under joint)
    pc_marg = joint.reshape(220, 220).sum(axis=0)
    ank_e = np.array([pc_marg[ANK == a].sum() for a in range(10)])
    ank_o = np.stack([(ANK[c_idx] == a).mean(axis=1) for a in range(10)], axis=1)
    stats["ank_chi2_close"] = n * np.sum((ank_o - ank_e) ** 2 / ank_e, axis=1)
    # adjacent-pair share, close side
    adj_per = (PAIRCNT @ ADJ) / 3
    stats["adj_close"] = adj_per[c_idx].mean(axis=1)
    stats["close_dp"] = c_dp.mean(axis=1)
    stats["open_dp"] = o_dp.mean(axis=1)
    return stats


def obs_stats(sub):
    o = np.array([IDX["".join(sorted(r["open"]))] for r in sub])
    c = np.array([IDX["".join(sorted(r["close"]))] for r in sub])
    ovl = OVL[o, c]
    o_dp, c_dp = TYPE[o] == 1, TYPE[c] == 1
    out = {f"ovl{k}": float((ovl == k).mean()) for k in range(4)}
    out["exact_n"] = float((ovl == 3).sum())
    out["dp_diff"] = float(c_dp[o_dp].mean() - c_dp[~o_dp].mean())
    out["lag1_dp_diff"] = float(c_dp[1:][c_dp[:-1]].mean() - c_dp[1:][~c_dp[:-1]].mean())
    adj_per = (PAIRCNT @ ADJ) / 3
    out["adj_close"] = float(adj_per[c].mean())
    out["close_dp"] = float(c_dp.mean())
    out["open_dp"] = float(o_dp.mean())
    return out


# ---------------------------------------------------------------- main
def main():
    print(f"valid draws {len(rows)}  {rows[0]['date']}..{rows[-1]['date']}")
    for era, sub in ERAS.items():
        print(f"  {era}: n={len(sub)} {sub[0]['date']}..{sub[-1]['date']}")

    fits = {}
    print("\n== 1. Marginal mechanism fits (exact MLE over 220 pannas) ==")
    for era in ["pre2020", "post2020", "all"]:
        for side in ["open", "close"]:
            cnt = counts(ERAS[era], side)
            print(f"\n-- {era} {side} (n={int(cnt.sum())}) --")
            for model in ["a", "b", "b'", "c", "d"]:
                f = fit(model, cnt)
                fits[(era, side, model)] = f
                print(f"  ({model}) ll/n={f['ll']/f['n']:.4f} AIC={aic(f):.1f}  {params_str(f)}")
            fa, fb, fc, fd = (fits[(era, side, m)] for m in "abcd")
            print(f"  LR a->c (r=1): 2dll={2*(fc['ll']-fa['ll']):.1f} (1df) | "
                  f"c->d (aTP=aDP^3): 2dll={2*(fd['ll']-fc['ll']):.1f} (1df) | "
                  f"a->d: 2dll={2*(fd['ll']-fa['ll']):.1f} (2df)")
            print(f"  d vs b: dll={fd['ll']-fb['ll']:.1f} log-points over n={int(cnt.sum())}")

    print("\n== 2. k-copy pot profile (pooled both sides, all eras) ==")
    cnt_all = counts(rows, "open") + counts(rows, "close")
    for k in [3, 4, 5, 6, 7, 8, 10, 15, 30]:
        p = probs_pot(k)
        print(f"  k={k:2d} ll/n={float(cnt_all @ np.log(p))/cnt_all.sum():.4f} "
              f"type% SP/DP/TP = " + "/".join(f"{100*p[TYPE==t].sum():.2f}" for t in range(3)))

    print("\n== 3. Fingerprints: observed vs expected under fitted (a)/(b)/(c)/(d) ==")
    for era in ["pre2020", "post2020"]:
        for side in ["open", "close"]:
            cnt = counts(ERAS[era], side)
            print(f"\n-- {era} {side} --")
            for model in ["a", "b", "c", "d"]:
                fp = fingerprints(fits[(era, side, model)]["p"], cnt)
                print(f"  ({model}) type% exp " + "/".join(f"{100*x:.1f}" for x in fp["typ_e"])
                      + " obs " + "/".join(f"{100*x:.1f}" for x in fp["typ_o"])
                      + f" | TP exp {fp['tp_exp']:.1f} obs {fp['tp_obs']:.0f}"
                      + f" | ank chi2 {fp['ank_chi2']:.1f} (9df, p={chi2.sf(fp['ank_chi2'],9):.3f})"
                      + f" | pair same exp/obs {100*fp['same_e']:.2f}/{100*fp['same_o']:.2f}"
                      + f" adj {100*fp['adj_e']:.2f}/{100*fp['adj_o']:.2f}"
                      + f" | dig max|exp-obs| {100*np.abs(fp['dig_e']-fp['dig_o']).max():.2f}pp")
            fp = fingerprints(fits[(era, side, "d")]["p"], cnt)
            print("    (d) ank% obs " + " ".join(f"{100*x:.1f}" for x in fp["ank_o"])
                  + "\n    (d) ank% exp " + " ".join(f"{100*x:.2f}" for x in fp["ank_e"]))
            print("    digit% obs " + " ".join(f"{100*x:.1f}" for x in fp["dig_o"]))

    print("\n== 4. Out-of-era log-loss (fit pre -> test post, and reverse) ==")
    for side in ["open", "close"]:
        for tr, te in [("pre2020", "post2020"), ("post2020", "pre2020")]:
            cnt_te = counts(ERAS[te], side)
            line = f"  {side} {tr}->{te}: "
            for model in ["a", "b", "b'", "c", "d"]:
                p = fits[(tr, side, model)]["p"]
                line += f"({model}) {float(cnt_te @ np.log(p))/cnt_te.sum():.4f}  "
            print(line)

    print("\n== 5. Same-day overlap (e) on top of (d) marginals ==")
    ovl_fits = {}
    for era in ["pre2020", "post2020", "all"]:
        sub = ERAS[era]
        pairs = [(IDX["".join(sorted(r["open"]))], IDX["".join(sorted(r["close"]))])
                 for r in sub]
        po, pc = fits[(era, "open", "d")]["p"], fits[(era, "close", "d")]["p"]
        of = fit_overlap(po, pc, pairs)
        ovl_fits[era] = of
        print(f"\n-- {era} n={of['n']} --")
        print("  overlap k=0..3 obs%  " + " ".join(f"{100*x/of['n']:.2f}" for x in of["obs_k"]))
        print("  overlap k=0..3 exp% under indep (d) marginals "
              + " ".join(f"{100*x:.2f}" for x in of["mass_k"]))
        print(f"  free s = {np.round(of['s_free'],3)}  dll vs indep = {of['dll_free']:.2f} "
              f"(3df, LR p={chi2.sf(2*of['dll_free'],3):.4f})")
        print(f"  geometric s^k: s={of['s_geo']:.3f}  dll = {of['dll_geo']:.2f} "
              f"(1df, LR p={chi2.sf(2*of['dll_geo'],1):.4f})")
        if of["obs_k"][3] == 0:
            exp_exact = of["n"] * of["mass_k"][3]
            print(f"  exact matches 0 vs {exp_exact:.1f} expected under independence; "
                  f"Poisson 95% upper mean 3.00 -> s3 <~ {3.00/exp_exact:.2f}")

    print("\n== 6. Simulation fingerprints (2000 reps/era; obs vs sim mean+-sd, z) ==")
    for era in ["pre2020", "post2020"]:
        sub = ERAS[era]
        n = len(sub)
        po, pc = fits[(era, "open", "d")]["p"], fits[(era, "close", "d")]["p"]
        obs = obs_stats(sub)
        print(f"\n-- {era} n={n} --")
        for label, s in [("(d) indep halves", None),
                         ("(d)+(e) free overlap", ovl_fits[era]["s_free"]),
                         ("(b) 40-card indep", "pot")]:
            if isinstance(s, str):
                sim = simulate(probs_pot(4), probs_pot(4), None, n)
            else:
                sim = simulate(po, pc, s, n)
            print(f"  {label}:")
            for stat in ["ovl0", "ovl1", "ovl2", "exact_n", "dp_diff",
                         "lag1_dp_diff", "adj_close", "ank_chi2_close"]:
                arr = sim[stat]
                o = obs.get(stat, np.nan)
                if stat == "ank_chi2_close":
                    cnt_c = counts(sub, "close")
                    o = fingerprints(pc, cnt_c)["ank_chi2"]
                z = (o - arr.mean()) / arr.std() if arr.std() > 0 else float("inf")
                scale = 100 if stat.startswith("ovl") or stat in ("dp_diff", "lag1_dp_diff", "adj_close") else 1
                print(f"    {stat:14s} obs {o*scale:8.2f}  sim {arr.mean()*scale:8.2f} "
                      f"+- {arr.std()*scale:.2f}  z={z:+.2f}")

    print("\n== 7. DP clustering residual: covariance / latent day-effect size ==")
    for era in ["pre2020", "post2020", "all"]:
        sub = ERAS[era]
        o_dp = np.array([len(set(r["open"])) == 2 for r in sub], dtype=float)
        c_dp = np.array([len(set(r["close"])) == 2 for r in sub], dtype=float)
        cov = float(np.mean((o_dp - o_dp.mean()) * (c_dp - c_dp.mean())))
        # year-demeaned (era-mixing guard)
        years = np.array([r["date"][:4] for r in sub])
        od, cd = o_dp.copy(), c_dp.copy()
        for y in set(years):
            m = years == y
            od[m] -= o_dp[m].mean()
            cd[m] -= c_dp[m].mean()
        cov_y = float(np.mean(od * cd))
        lag_cov = float(np.mean((c_dp[1:] - c_dp[1:].mean()) * (c_dp[:-1] - c_dp[:-1].mean())))
        print(f"  {era}: cov(openDP,closeDP)={cov:.4f} (year-demeaned {cov_y:.4f}); "
              f"implied SD of a shared daily DP propensity = {math.sqrt(max(cov_y,0))*100:.1f}pp; "
              f"lag1 cov(closeDP)={lag_cov:.4f}")
        print(f"       P(closeDP|openDP)={c_dp[o_dp==1].mean()*100:.1f}% vs "
              f"P(closeDP|openSP)={c_dp[[len(set(r['open']))==3 for r in sub]].mean()*100:.1f}% ; "
              f"phi={cov/math.sqrt(o_dp.var()*c_dp.var()):.3f}")

    print("\n== 7b. Type-pair ratios and DP-propensity autocovariance (slots) ==")
    for era in ["pre2020", "post2020"]:
        sub = ERAS[era]
        M = np.zeros((3, 3))
        for r in sub:
            M[TYPE[IDX["".join(sorted(r["open"]))]],
              TYPE[IDX["".join(sorted(r["close"]))]]] += 1
        E = np.outer(M.sum(1), M.sum(0)) / M.sum()
        print(f"  {era} obs/exp type pairs (rows open SP/DP/TP, cols close):")
        for i in range(3):
            print("    " + " ".join(f"{M[i,j]/E[i,j]:.2f}" for j in range(3))
                  + f"   counts {M[i].astype(int)}")
        # alternating open/close DP indicator series, year-demeaned
        x = np.array([len(set(r[s])) == 2 for r in sub for s in ("open", "close")],
                     dtype=float)
        yrs = np.array([r["date"][:4] for r in sub for _ in (0, 1)])
        xd = x.copy()
        for y in set(yrs):
            m = yrs == y
            xd[m] -= x[m].mean()
        ac = [float(np.mean((xd[:-k] - xd[:-k].mean()) * (xd[k:] - xd[k:].mean())))
              for k in range(1, 13)]
        print(f"  {era} year-demeaned DP autocov lags1-12 slots (2 slots=1 day): "
              + " ".join(f"{v:.4f}" for v in ac))

    print("\n== 8. Pricing implications, post2020 (d) fit (+ (e) for jodi) ==")
    for side in ["open", "close"]:
        f = fits[("post2020", side, "d")]
        p = f["p"]
        order = np.argsort(-p)
        print(f"\n-- {side} --  {params_str(f)}")
        for t, name, rate in [(0, "SP", (140, 160)), (1, "DP", (280, 320)), (2, "TP", (700, 1000))]:
            pt = p[TYPE == t]
            print(f"  {name}: share {100*pt.sum():.2f}%  per-panna prob avg {100*pt.mean():.3f}% "
                  f"range {100*pt.min():.3f}-{100*pt.max():.3f}%  "
                  f"EV at {rate[0]}-{rate[1]}x: avg {pt.mean()*rate[0]:.2f}-{pt.mean()*rate[1]:.2f}, "
                  f"best {pt.max()*rate[0]:.2f}-{pt.max()*rate[1]:.2f}")
        print("  top-10 pannas: " + ", ".join(f"{PANNAS[i]} {100*p[i]:.2f}%" for i in order[:10])
              + f"  (top-10 mass {100*p[order[:10]].sum():.1f}%)")
        ank_p = np.array([p[ANK == a].sum() for a in range(10)])
        print("  implied ank% " + " ".join(f"{a}:{100*ank_p[a]:.2f}" for a in range(10))
              + f"  max EV at 9.5x = {ank_p.max()*9.5:.3f}")
    # jodi under (d)+(e) post2020
    po, pc = fits[("post2020", "open", "d")]["p"], fits[("post2020", "close", "d")]["p"]
    s = ovl_fits["post2020"]["s_free"].copy()
    s[3] = min(s[3], 0.05)  # MLE is ~0 boundary; cap for a conservative joint
    joint = np.outer(po, pc) * s[OVL]
    joint /= joint.sum()
    jodi = np.zeros((10, 10))
    for i in range(220):
        for j in range(220):
            jodi[ANK[i], ANK[j]] += joint[i, j]
    flat = np.argsort(-jodi.ravel())[:5]
    print("  top jodis (d)+(e) post2020: "
          + ", ".join(f"{i//10}{i%10} {100*jodi.ravel()[i]:.2f}%" for i in flat)
          + f"  max EV at 95x = {jodi.max()*95:.3f}; double-jodi share "
          + f"{100*np.trace(jodi):.2f}% (indep ~10%)")

    print("\n== 9. Bootstrap parameter uncertainty, (d), 200 resamples/cell ==")
    for era in ["pre2020", "post2020"]:
     for side in ["open", "close"]:
        sub = ERAS[era]
        idxs = np.array([IDX["".join(sorted(r[side]))] for r in sub])
        base = fits[(era, side, "d")]
        top_i = int(np.argmax(base["p"]))
        a_dps, a_tps, top_ps = [], [], []
        for _ in range(200):
            samp = RNG.choice(idxs, size=len(idxs), replace=True)
            cnt = np.bincount(samp, minlength=220).astype(float)
            fb = fit("d", cnt, x0=base["theta"])
            a_dps.append(math.exp(fb["theta"][9]))
            a_tps.append(math.exp(fb["theta"][10]))
            top_ps.append(fb["p"][top_i])
        q = lambda v: np.percentile(v, [5, 50, 95]).round(3)
        print(f"  {era} {side}: aDP 5/50/95% {q(a_dps)}  aTP {q(a_tps)}  "
              f"P(top panna {PANNAS[top_i]})% {np.percentile(top_ps,[5,50,95]).round(4)*100}")


if __name__ == "__main__":
    main()
