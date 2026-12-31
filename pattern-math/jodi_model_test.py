#!/usr/bin/env python3
"""Direct jodi model (100 classes) vs dependent product ranking.

Question: does modelling the jodi directly -- candidate-jodi features
(previous 1-3 jodis, gap since this jodi, jodi frequency windows,
weekday, plus the ank ensemble's probabilities as features) -- beat
the current derived ranking, P(jodi) = P_ensemble(open) x
P_ensemble(close), at ranking the actual jodi into the top 3/5/9?

Formulation: candidate rows. For each draw, 100 candidate jodis
(00-99), exactly one positive. A single L2-penalised logistic
regression scores every candidate from features describing that
candidate's relationship to strictly prior history; scores are
softmax-normalised within the draw (equivalently: the binary
logistic probabilities renormalised to sum to 1 over the 100
candidates -- we use the raw logits in a softmax, which is the
multinomial-logit reading of the same linear score).

Walk-forward era blocks: expanding training window, refit at each
block boundary, test on the next block. No feature uses the target
draw or later draws. The ank ensemble probabilities fed as features
are predictor.ensemble (shrunk all-history frequency x2 + digit-taste
family x1 + open-repeat x1, then lag-2 open tilt x1.15), recomputed
incrementally here and verified against predictor.ensemble itself.

Baselines on identical test draws:
  uniform   1/100 each (top-3 3%, top-5 5%, top-9 9%, LL ln100)
  product   ensemble open x ensemble close, ranked over all 100
  grid9     the logged 3x3 grid (top-3 open x top-3 close), top-9 only

Ablations (same blocks): ank-probs-only logistic, jodi-features-only
(no ank probs), full model at stronger regularisation, and an
exploratory geometric blend sqrt(direct x product).

sklearn is not installed in this environment, so the logistic
regression is fit with scipy L-BFGS on the penalised log-likelihood
(objective matches sklearn LogisticRegression(C=...): sum of binary
log-losses + ||w||^2 / (2C), intercept unpenalised). If sklearn is
importable it is used instead.

Target is the stored jodi column. Note: in 35/4,138 valid draws the
panna digit-sums disagree with the stored jodi (transcription noise
in the source chart); the ensemble sees panna anks exactly as in
production, the jodi target/features use the jodi column.
"""
import csv
import math
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import predictor as P

DATA = Path(__file__).parent / "data" / "kalyan.csv"
WARMUP = 400                      # first draw index with features
BLOCKS = [(1200, 1800), (1800, 2400), (2400, 3000),
          (3000, 3600), (3600, None)]   # test [start, end), train < start
DAY_IDX = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5}
PLANET = [2, 9, 5, 3, 6, 8]       # Mon..Sat (least-bet research mapping)

CAND_O = np.repeat(np.arange(10), 10)   # candidate open ank, jodi = 10*o+c
CAND_C = np.tile(np.arange(10), 10)


def load():
    rows = list(csv.DictReader(open(DATA)))
    valid = [r for r in rows
             if len(r["open"]) == 3 and r["open"].isdigit()
             and len(r["close"]) == 3 and r["close"].isdigit()
             and len(r["jodi"]) == 2 and r["jodi"].isdigit()]
    return valid


# ------------------------------------------------- incremental ensemble
class EnsembleState:
    """predictor.ensemble recomputed incrementally (verified in main)."""

    def __init__(self):
        self.n = 0
        self.ank_count = {"open": np.zeros(10), "close": np.zeros(10)}
        self.digit_window = {"open": deque(), "close": deque()}  # last 200
        self.digit_count = {"open": np.zeros(10), "close": np.zeros(10)}
        self.prev_open = []       # last two open anks, oldest first

    def probs(self):
        out = {}
        for side in ("open", "close"):
            # longrun: shrunk all-history frequency
            p = (self.ank_count[side] + 0.5) / (self.n + 5.0)
            longrun = 0.5 * p + 0.05
            # family: digit taste of last 200 pannas -> implied ank dist
            dc = self.digit_count[side]
            pd = (dc + 0.5) / (dc.sum() + 5.0)
            pair = np.array([sum(pd[a] * pd[(s - a) % 10]
                                 for a in range(10)) for s in range(10)])
            family = np.array([sum(pair[s] * pd[(t - s) % 10]
                                   for s in range(10)) for t in range(10)])
            # repeat: open only
            repeat = np.full(10, 0.1)
            if side == "open" and self.prev_open:
                repeat[:] = 0.1 - 0.03 / 9
                repeat[self.prev_open[-1]] = 0.13
            blend = (2.0 * longrun + 1.0 * family + 1.0 * repeat) / 4.0
            out[side] = blend / blend.sum()
        # lag-2 open tilt
        if len(self.prev_open) >= 2 and self.prev_open[-2] != self.prev_open[-1]:
            out["open"] = out["open"].copy()
            out["open"][self.prev_open[-2]] *= P.LAG2_OPEN_TILT
            out["open"] /= out["open"].sum()
        return out["open"], out["close"]

    def update(self, row):
        for side in ("open", "close"):
            digits = [int(ch) for ch in row[side]]
            self.ank_count[side][sum(digits) % 10] += 1
            dq = self.digit_window[side]
            dq.append(digits)
            for d in digits:
                self.digit_count[side][d] += 1
            if len(dq) > 200:
                for d in dq.popleft():
                    self.digit_count[side][d] -= 1
        self.prev_open.append(sum(int(ch) for ch in row["open"]) % 10)
        self.prev_open = self.prev_open[-2:]
        self.n += 1


# ------------------------------------------------------------- features
FEATURE_NAMES = []
for lag in (1, 2, 3):
    FEATURE_NAMES += [f"lag{lag}_same_open", f"lag{lag}_same_close",
                      f"lag{lag}_exact", f"lag{lag}_reverse",
                      f"lag{lag}_cut_open", f"lag{lag}_cut_close",
                      f"lag{lag}_cut_exact",
                      f"lag{lag}_nbr_open", f"lag{lag}_nbr_close"]
FEATURE_NAMES += ["gap_log", "gap_le7", "gap_gt200",
                  "freq30", "freq90", "freq365", "freq_all",
                  "wd_jodi_rate", "wd_open_rate", "wd_close_rate",
                  "open_is_planet", "close_is_planet",
                  "is_double", "close_is_cut_of_open", "oc_nbr",
                  "log_p_open", "log_p_close"]
# Only log-probs: adding raw p and log-product alongside is exactly
# collinear (corr ~0.99+) and produced huge cancelling coefficients
# and overconfident top-k mass in a first run; same for a reciprocal
# gap transform alongside log-gap (corr -0.99). One transform each.
ANK_FEATURES = ["log_p_open", "log_p_close"]


def circ_dist(a, b):
    d = np.abs(a - b)
    return np.minimum(d, 10 - d)


def build(rows):
    """Returns X (n_draws,100,n_feat) float32 for draws >= WARMUP,
    plus per-draw arrays: index, actual jodi, ensemble open/close probs."""
    n = len(rows)
    jodis = np.array([int(r["jodi"]) for r in rows])
    ens = EnsembleState()
    counts_all = np.zeros(100)
    windows = {w: deque() for w in (30, 90, 365)}
    wcount = {w: np.zeros(100) for w in windows}
    last_seen = np.full(100, -10**6)
    wd_jodi = np.zeros((6, 100))
    wd_open = np.zeros((6, 10))
    wd_close = np.zeros((6, 10))
    wd_n = np.zeros(6)

    X, idx, actual, p_open_all, p_close_all = [], [], [], [], []
    for i, row in enumerate(rows):
        if i >= WARMUP:
            po, pc = ens.probs()
            wd = DAY_IDX[row["day"]]
            feats = []
            for lag in (1, 2, 3):
                lo, lc = divmod(int(jodis[i - lag]), 10)
                feats += [
                    (CAND_O == lo).astype(float),
                    (CAND_C == lc).astype(float),
                    ((CAND_O == lo) & (CAND_C == lc)).astype(float),
                    ((CAND_O == lc) & (CAND_C == lo)).astype(float),
                    (CAND_O == (lo + 5) % 10).astype(float),
                    (CAND_C == (lc + 5) % 10).astype(float),
                    ((CAND_O == (lo + 5) % 10)
                     & (CAND_C == (lc + 5) % 10)).astype(float),
                    (circ_dist(CAND_O, lo) == 1).astype(float),
                    (circ_dist(CAND_C, lc) == 1).astype(float),
                ]
            gap = i - last_seen            # draws since this jodi last hit
            feats += [
                np.log1p(np.minimum(gap, 1000)) / math.log1p(1000),
                (gap <= 7).astype(float),
                (gap > 200).astype(float),
                wcount[30] / 30.0, wcount[90] / 90.0,
                wcount[365] / 365.0, counts_all / i,
                (wd_jodi[wd] + 0.5) / (wd_n[wd] + 50.0) * 100.0,
                ((wd_open[wd] + 0.5) / (wd_n[wd] + 5.0))[CAND_O],
                ((wd_close[wd] + 0.5) / (wd_n[wd] + 5.0))[CAND_C],
                (CAND_O == PLANET[wd]).astype(float),
                (CAND_C == PLANET[wd]).astype(float),
                (CAND_O == CAND_C).astype(float),
                (CAND_C == (CAND_O + 5) % 10).astype(float),
                (circ_dist(CAND_O, CAND_C) == 1).astype(float),
                np.log(po)[CAND_O], np.log(pc)[CAND_C],
            ]
            X.append(np.stack(feats, axis=1).astype(np.float32))
            idx.append(i)
            actual.append(int(jodis[i]))
            p_open_all.append(po)
            p_close_all.append(pc)
        # update state with draw i (only after features for i are built)
        j = int(jodis[i])
        counts_all[j] += 1
        last_seen[j] = i
        for w, dq in windows.items():
            dq.append(j)
            wcount[w][j] += 1
            if len(dq) > w:
                wcount[w][dq.popleft()] -= 1
        wd = DAY_IDX[row["day"]]
        wd_jodi[wd, j] += 1
        wd_open[wd, j // 10] += 1
        wd_close[wd, j % 10] += 1
        wd_n[wd] += 1
        ens.update(row)
    return (np.stack(X), np.array(idx), np.array(actual),
            np.stack(p_open_all), np.stack(p_close_all))


# --------------------------------------------------------------- fitting
def fit_logistic(Xtr, ytr, C=1.0):
    """Binary logistic on candidate rows; returns (w, b, mu, sd).
    Objective matches sklearn LogisticRegression(C=C)."""
    mu, sd = Xtr.mean(axis=0), Xtr.std(axis=0)
    sd[sd == 0] = 1.0
    Xs = (Xtr - mu) / sd
    try:
        from sklearn.linear_model import LogisticRegression
        m = LogisticRegression(max_iter=1000, C=C)
        m.fit(Xs, ytr)
        return m.coef_[0], float(m.intercept_[0]), mu, sd
    except ImportError:
        pass
    from scipy.optimize import minimize
    lam = 1.0 / C                      # penalty ||w||^2 / (2C)
    d = Xs.shape[1]

    def obj(theta):
        w, b = theta[:d], theta[d]
        z = Xs @ w + b
        # sum log(1+exp(z)) - y*z, stably
        ll = np.sum(np.logaddexp(0.0, z) - ytr * z)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = np.empty(d + 1)
        grad[:d] = Xs.T @ (p - ytr) + lam * w
        grad[d] = np.sum(p - ytr)
        return ll + 0.5 * lam * w @ w, grad

    res = minimize(obj, np.zeros(d + 1), jac=True, method="L-BFGS-B",
                   options={"maxiter": 500})
    assert res.success or res.fun < obj(np.zeros(d + 1))[0], res.message
    return res.x[:d], float(res.x[d]), mu, sd


def predict_probs(model, X):
    """X (n,100,d) -> softmax over candidates of the linear score."""
    w, b, mu, sd = model
    Xs = (X.reshape(-1, X.shape[2]).astype(float) - mu) / sd
    z = (Xs @ w + b).reshape(X.shape[0], 100)
    z -= z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


# -------------------------------------------------------------- scoring
def score(probs, actual):
    """probs (n,100); returns dict of hit rates, log-loss, top-k mass,
    and per-draw arrays for paired comparisons."""
    n = len(actual)
    order = np.argsort(-probs, axis=1)
    rank = np.empty(n, dtype=int)
    rows_i = np.arange(n)
    # rank of actual (0-based)
    rank = np.array([int(np.where(order[i] == actual[i])[0][0])
                     for i in range(n)])
    p_act = probs[rows_i, actual]
    out = {"n": n, "ll": float(-np.log(np.maximum(p_act, 1e-15)).mean()),
           "mean_rank": float(rank.mean() + 1)}
    for k in (1, 3, 5, 9):
        out[f"top{k}"] = float((rank < k).mean())
        out[f"mass{k}"] = float(np.sort(probs, axis=1)[:, -k:].sum(axis=1).mean())
    out["_rank"] = rank
    out["_ll_i"] = -np.log(np.maximum(p_act, 1e-15))
    return out


def paired(a, b, key="top9"):
    """Paired difference a-b on a per-draw indicator / log-loss."""
    if key == "ll":
        diff = a["_ll_i"] - b["_ll_i"]
    else:
        k = int(key[3:])
        diff = (a["_rank"] < k).astype(float) - (b["_rank"] < k).astype(float)
    se = diff.std(ddof=1) / math.sqrt(len(diff))
    return float(diff.mean()), float(se)


def run_variant(X, idx, actual, feat_cols, C=1.0):
    """Walk-forward era blocks; returns (per-block probs dict, pooled probs
    aligned to pooled test indices)."""
    pos = {int(v): k for k, v in enumerate(idx)}   # draw index -> X row
    block_probs, pooled_rows, pooled_probs = [], [], []
    for start, end in BLOCKS:
        end = end or (idx[-1] + 1)
        tr = [pos[i] for i in idx if i < start]
        te = [pos[i] for i in idx if start <= i < end]
        Xtr = X[tr][:, :, feat_cols].reshape(-1, len(feat_cols)).astype(float)
        ytr = np.zeros(len(tr) * 100)
        ytr[np.arange(len(tr)) * 100 + actual[tr]] = 1.0
        model = fit_logistic(Xtr, ytr, C=C)
        probs = predict_probs(model, X[te][:, :, feat_cols])
        block_probs.append((start, end, te, probs))
        pooled_rows += te
        pooled_probs.append(probs)
    return block_probs, pooled_rows, np.vstack(pooled_probs)


def main():
    rows = load()
    n = len(rows)
    mismatch = sum(1 for r in rows
                   if sum(map(int, r["open"])) % 10 != int(r["jodi"][0])
                   or sum(map(int, r["close"])) % 10 != int(r["jodi"][1]))
    print(f"valid draws {n}  {rows[0]['date']}..{rows[-1]['date']}  "
          f"panna/jodi ank mismatches {mismatch}")

    X, idx, actual, p_open, p_close = build(rows)
    print(f"features {X.shape}  names={len(FEATURE_NAMES)}")

    # verify incremental ensemble == predictor.ensemble
    for i in (401, 1000, 2500, n - 1):
        ref = P.ensemble(rows[:i])
        k = int(np.where(idx == i)[0][0])
        err = max(np.abs(p_open[k] - [ref["open"][d] for d in range(10)]).max(),
                  np.abs(p_close[k] - [ref["close"][d] for d in range(10)]).max())
        print(f"ensemble check i={i} max|diff|={err:.2e}")
        assert err < 1e-12

    product = p_open[:, CAND_O] * p_close[:, CAND_C]
    product = product / product.sum(axis=1, keepdims=True)

    all_cols = list(range(len(FEATURE_NAMES)))
    ank_cols = [FEATURE_NAMES.index(f) for f in ANK_FEATURES]
    noank_cols = [c for c in all_cols if c not in ank_cols]

    variants = {}
    for name, cols, C in [("direct_full_C1", all_cols, 1.0),
                          ("direct_full_C0.1", all_cols, 0.1),
                          ("direct_full_C0.01", all_cols, 0.01),
                          ("direct_full_C0.001", all_cols, 0.001),
                          ("ank_only", ank_cols, 1.0),
                          ("jodi_only_noank", noank_cols, 1.0)]:
        block_probs, pooled_rows, pooled_probs = run_variant(
            X, idx, actual, cols, C=C)
        variants[name] = (block_probs, pooled_rows, pooled_probs)
        print(f"fit {name}: pooled test n={len(pooled_rows)}")

    pooled_rows = variants["direct_full_C1"][1]
    act = actual[pooled_rows]
    scores = {}
    scores["uniform"] = score(np.full((len(act), 100), 0.01), act)
    scores["product"] = score(product[pooled_rows], act)
    # logged 3x3 grid, top-9 only
    grid_hit = []
    for k in pooled_rows:
        ot = np.argsort(-p_open[k])[:3]
        ct = np.argsort(-p_close[k])[:3]
        grid = {int(o * 10 + c) for o in ot for c in ct}
        grid_hit.append(actual[k] in grid)
    for name, (_, _, probs) in variants.items():
        scores[name] = score(probs, act)
    blend = np.sqrt(variants["direct_full_C1"][2] * product[pooled_rows])
    blend /= blend.sum(axis=1, keepdims=True)
    scores["blend_sqrt"] = score(blend, act)

    print(f"\nPOOLED walk-forward test: draws {idx[pooled_rows[0]]}.."
          f"{idx[pooled_rows[-1]]}  n={len(act)}  "
          f"({rows[idx[pooled_rows[0]]]['date']}.."
          f"{rows[idx[pooled_rows[-1]]]['date']})")
    print(f"{'model':18} {'top1':>6} {'top3':>6} {'top5':>6} {'top9':>6} "
          f"{'logloss':>8} {'meanrank':>8} {'mass3':>6} {'mass9':>6}")
    for name, s in scores.items():
        print(f"{name:18} {s['top1']:6.2%} {s['top3']:6.2%} {s['top5']:6.2%} "
              f"{s['top9']:6.2%} {s['ll']:8.4f} {s['mean_rank']:8.1f} "
              f"{s['mass3']:6.2%} {s['mass9']:6.2%}")
    print(f"{'grid9 (3x3)':18} {'':6} {'':6} {'':6} "
          f"{np.mean(grid_hit):6.2%}")

    print("\nPaired differences vs product (mean +- SE):")
    for name in scores:
        if name in ("product", "uniform"):
            continue
        for key in ("top3", "top9", "ll"):
            d, se = paired(scores[name], scores["product"], key)
            unit = "" if key == "ll" else "pp"
            scale = 1 if key == "ll" else 100
            print(f"  {name:18} {key:5} {d*scale:+.3f}{unit} +- {se*scale:.3f}"
                  f"  (z={d/se:+.2f})" if se else f"  {name} {key} {d}")

    print("\nPer-era blocks (top9 / log-loss):")
    print(f"{'block':22} {'n':>5} {'product':>16} {'direct_C1':>16} "
          f"{'direct_C0.01':>16} {'ank_only':>16} {'jodi_only':>16} "
          f"{'blend':>16}")
    # rebuild blend per block from direct block probs
    for bi, (start, end) in enumerate(BLOCKS):
        end = end or n
        _, _, te, dprobs = variants["direct_full_C1"][0][bi]
        a = actual[te]
        cells = []
        for probs in (product[te], dprobs,
                      variants["direct_full_C0.01"][0][bi][3],
                      variants["ank_only"][0][bi][3],
                      variants["jodi_only_noank"][0][bi][3]):
            s = score(probs, a)
            cells.append(f"{s['top9']:6.2%} {s['ll']:.4f}")
        bl = np.sqrt(dprobs * product[te])
        bl /= bl.sum(axis=1, keepdims=True)
        s = score(bl, a)
        cells.append(f"{s['top9']:6.2%} {s['ll']:.4f}")
        print(f"{start:>5}-{end:<5} {rows[start]['date']}.."
              f"{rows[end-1]['date']} {len(te):>5} " +
              " ".join(f"{c:>16}" for c in cells))

    # top3/top5 per block for product vs direct
    print("\nPer-era top3/top5: product vs direct_C1")
    for bi, (start, end) in enumerate(BLOCKS):
        end = end or n
        _, _, te, dprobs = variants["direct_full_C1"][0][bi]
        sp, sd = score(product[te], actual[te]), score(dprobs, actual[te])
        print(f"  {start}-{end} n={len(te)}  product {sp['top3']:.2%}/"
              f"{sp['top5']:.2%}  direct {sd['top3']:.2%}/{sd['top5']:.2%}")

    # last-302 supplementary: refit direct on all but last 302 draws
    te = list(range(len(idx) - 302, len(idx)))
    tr = list(range(len(idx) - 302))
    Xtr = X[tr].reshape(-1, X.shape[2]).astype(float)
    ytr = np.zeros(len(tr) * 100)
    ytr[np.arange(len(tr)) * 100 + actual[tr]] = 1.0
    model = fit_logistic(Xtr, ytr, C=1.0)
    dprobs = predict_probs(model, X[te])
    for name, probs in (("product", product[te]), ("direct_C1", dprobs)):
        s = score(probs, actual[te])
        print(f"last302 {name}: top3 {s['top3']:.2%} top5 {s['top5']:.2%} "
              f"top9 {s['top9']:.2%} LL {s['ll']:.4f} "
              f"({rows[idx[te[0]]]['date']}..{rows[idx[te[-1]]]['date']})")

    # coefficients of the final-block full model (standardised scale)
    start = BLOCKS[-1][0]
    tr = [k for k, i in enumerate(idx) if i < start]
    Xtr = X[tr].reshape(-1, X.shape[2]).astype(float)
    ytr = np.zeros(len(tr) * 100)
    ytr[np.arange(len(tr)) * 100 + actual[tr]] = 1.0
    w, b, mu, sd = fit_logistic(Xtr, ytr, C=1.0)
    print("\nFull-model coefficients (final block, standardised features):")
    for name, wi in sorted(zip(FEATURE_NAMES, w), key=lambda t: -abs(t[1])):
        print(f"  {name:22} {wi:+.4f}")


if __name__ == "__main__":
    main()
