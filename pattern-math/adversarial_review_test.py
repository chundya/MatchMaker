"""Adversarial review of the MatchMaker ensemble, 2026-12-29.

Attacks, rather than extends, the current model:
  ensemble = 2*shrunk-longrun(s=0.5) + 1*family + 1*repeat, then
  lag-2 open tilt x1.15 (adopted 2026-12-28, discovered same day).

Sections:
  0. Exact replication check of predictor.ensemble (incremental, so the
     grids below are cheap) -- max abs prob difference must be ~0.
  1. Lag-repeat rates lags 1..10 both sides + raw p for lag-2, and what
     multiple-testing over m screened candidates does to that p.
  2. Lag-2 tilt: era blocks, split-half discovery/confirmation (choose
     best lag in one half, score it in the other, both directions),
     permutation null (shuffle which ank gets tilted), paired bootstrap
     CI / McNemar for the top-3 and log-loss deltas, and the top-3 gain
     the *probability* effect actually implies vs the observed gain.
  3. Tilt-size sensitivity 1.00..1.30; repeat-boost size sensitivity.
  4. Long-run shrinkage optimality s in 0..1 (standalone + in ensemble).
  5. Ensemble weight sensitivity (one-at-a-time + full grid, split-half
     stability of the grid winner).
  6. Calibration: realised vs predicted by rank and by prob decile,
     logistic calibration slope.
  7. Log-loss vs top-3 divergence across all variants above.
  8. Break-even per rank (ank 9.5x -> 10.53%, jodi 95x -> 1.053%),
     conditional on lag-1/lag-2 status, strategy EVs.
  9. Scoreboard variance (10 logged: open 5/10, close 4/10) and power:
     days needed to distinguish the claimed edges from baseline.

Walk-forward throughout: test window = last 3,624 draws (the five era
blocks of the 2026-12-28 doc: 302+302+604+1208+1208), history strictly
before each test draw. Deterministic (seed fixed).
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A
import predictor as P

rng = np.random.default_rng(20261229)
TEST_N = 3624


# ------------------------------------------------------------------ data
def load():
    rows = [r for r in A.load_rows()
            if r["open"].isdigit() and len(r["open"]) == 3
            and r["close"].isdigit() and len(r["close"]) == 3]
    O = np.array([sum(int(c) for c in r["open"]) % 10 for r in rows])
    C = np.array([sum(int(c) for c in r["close"]) % 10 for r in rows])
    odig = np.array([[int(c) for c in r["open"]] for r in rows])
    cdig = np.array([[int(c) for c in r["close"]] for r in rows])
    return rows, O, C, odig, cdig


def family_dist(digit_counts):
    p = (digit_counts + 0.5) / (digit_counts.sum() + 5.0)
    pair = np.array([sum(p[a] * p[(s - a) % 10] for a in range(10))
                     for s in range(10)])
    return np.array([sum(pair[s] * p[(t - s) % 10] for s in range(10))
                     for t in range(10)])


def components(rows, O, C, odig, cdig, start):
    """Walk-forward component probs for test draws start..n-1.

    Returns freq (raw all-history, Laplace), fam (last-200 digit taste),
    rep (repeat method), each (T, 2, 10) [open, close]."""
    n = len(rows)
    T = n - start
    freq = np.zeros((T, 2, 10)); fam = np.zeros((T, 2, 10))
    rep = np.full((T, 2, 10), 0.1)
    ank_cnt = [np.bincount(O[:start], minlength=10).astype(float),
               np.bincount(C[:start], minlength=10).astype(float)]
    dig_cnt = [np.bincount(odig[start - 200:start].ravel(),
                           minlength=10).astype(float),
               np.bincount(cdig[start - 200:start].ravel(),
                           minlength=10).astype(float)]
    for j, i in enumerate(range(start, n)):
        for s in (0, 1):
            freq[j, s] = (ank_cnt[s] + 0.5) / (i + 5.0)
            fam[j, s] = family_dist(dig_cnt[s])
        rep[j, 0] = 0.1 - 0.03 / 9
        rep[j, 0, O[i - 1]] = 0.13
        # advance history to include draw i
        ank_cnt[0][O[i]] += 1; ank_cnt[1][C[i]] += 1
        for s, dg in ((0, odig), (1, cdig)):
            for d in dg[i]:
                dig_cnt[s][d] += 1
            for d in dg[i - 200]:
                dig_cnt[s][d] -= 1
    return freq, fam, rep


def ensemble_probs(freq, fam, rep, s_shrink=0.5, w=(2.0, 1.0, 1.0)):
    lr = s_shrink * freq + (1 - s_shrink) * 0.1
    return (w[0] * lr + w[1] * fam + w[2] * rep) / sum(w)


def tilt_open(probs_open, lag1, lag2, factor):
    """probs_open (T,10); multiply lag2 ank by factor when != lag1."""
    p = probs_open.copy()
    mask = lag2 != lag1
    p[np.arange(len(p))[mask], lag2[mask]] *= factor
    return p / p.sum(axis=1, keepdims=True)


# ---------------------------------------------------------------- metrics
def ranks_of(p):
    return np.argsort(-p, axis=1, kind="stable")  # (T,10) digits by rank


def metrics(p, y):
    r = ranks_of(p)
    py = p[np.arange(len(y)), y]
    return dict(n=len(y), top1=float((r[:, 0] == y).mean()),
                top3=float((r[:, :3] == y[:, None]).any(1).mean()),
                ll=float(-np.log(py).mean()))


def fmt(m):
    return f"n={m['n']} @1 {m['top1']:.4f} @3 {m['top3']:.4f} ll {m['ll']:.4f}"


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 2
    ph = k / n
    den = 1 + z * z / n
    cen = (ph + z * z / (2 * n)) / den
    half = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return cen - half, cen + half


def binom_sf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
               for i in range(k, n + 1))


# ------------------------------------------------------------------- main
def main():
    rows, O, C, odig, cdig = load()
    n = len(rows)
    start = n - TEST_N
    print(f"valid draws {n} through {rows[-1]['date']}; "
          f"test window last {TEST_N} from {rows[start]['date']} "
          f"(history before first test draw: {start})")
    freq, fam, rep = components(rows, O, C, odig, cdig, start)
    base = ensemble_probs(freq, fam, rep)          # pre-tilt ensemble
    y = [O[start:], C[start:]]
    lag1 = O[start - 1:-1]; lag2 = O[start - 2:-2]
    cur_open = tilt_open(base[:, 0], lag1, lag2, P.LAG2_OPEN_TILT)

    # ---- 0. replication check vs predictor.ensemble (tilt included)
    print("\n== 0. replication vs predictor.ensemble ==")
    for i in (start, n - 302, n - 1):
        ens = P.ensemble(rows[:i])
        mine_o = cur_open[i - start]; mine_c = base[i - start, 1]
        d = max(max(abs(mine_o[d] - ens["open"][d]) for d in range(10)),
                max(abs(mine_c[d] - ens["close"][d]) for d in range(10)))
        print(f"  i={i} {rows[i]['date']} max|diff| = {d:.2e}")

    # ---- 1. lag rates + multiple testing
    print("\n== 1. lag-repeat rates (all history) ==")
    lag_p = {}
    for name, S in (("open", O), ("close", C)):
        marg = np.bincount(S, minlength=10) / n
        exp = float((marg ** 2).sum())
        line = []
        for lag in range(1, 11):
            hit = (S[lag:] == S[:-lag])
            rate = hit.mean(); m = len(hit)
            z = (rate - exp) / math.sqrt(exp * (1 - exp) / m)
            p1 = 0.5 * math.erfc(z / math.sqrt(2))
            lag_p[(name, lag)] = (rate, exp, z, p1)
            line.append(f"L{lag} {rate:.4f} z{z:+.2f}")
        print(f"  {name} exp={exp:.4f}: " + "  ".join(line))
    rate, exp, z, p1 = lag_p[("open", 2)]
    print(f"  open lag2 raw one-sided p = {p1:.2e} (z={z:.2f})")
    for m in (6, 20, 50, 100, 200, 500):
        adj = 1 - (1 - p1) ** m
        print(f"    if m={m:4d} candidates screened: family-wise p "
              f"= {adj:.4f}; expected max |z| under null "
              f"~ {math.sqrt(2 * math.log(m)):.2f}")

    # ---- 2. lag-2 tilt: blocks, split-half, permutation, bootstrap
    print("\n== 2. lag-2 tilt x1.15 vs pre-tilt (open) ==")
    blocks = [("last302", TEST_N - 302, TEST_N),
              ("prior302", TEST_N - 604, TEST_N - 302),
              ("prior604", TEST_N - 1208, TEST_N - 604),
              ("era 2018-22 blk", TEST_N - 2416, TEST_N - 1208),
              ("era 2014-18 blk", 0, TEST_N - 2416),
              ("last1208", TEST_N - 1208, TEST_N),
              ("full3624", 0, TEST_N),
              ("first half", 0, TEST_N // 2),
              ("second half", TEST_N // 2, TEST_N)]
    for label, a, b in blocks:
        mb = metrics(base[a:b, 0], y[0][a:b])
        mt = metrics(cur_open[a:b], y[0][a:b])
        print(f"  {label:16s} base @3 {mb['top3']:.4f} ll {mb['ll']:.4f}"
              f" -> tilt @3 {mt['top3']:.4f} ({mt['top3']-mb['top3']:+.4f})"
              f" ll {mt['ll']:.4f} ({mt['ll']-mb['ll']:+.4f})")

    # split-sample discovery/confirmation on raw lag rates, both ways
    print("  split-sample: best lag (of 1..10) in half A, its rate in B")
    for name, S in (("open", O), ("close", C)):
        h = n // 2
        for (la, lb, tag) in ((0, h, "A->B"), (h, n, "B->A")):
            rates = []
            for lag in range(1, 11):
                seg = S[la:lb]
                rates.append((seg[lag:] == seg[:-lag]).mean())
            best = int(np.argmax(rates)) + 1
            other = S[h:] if tag == "A->B" else S[:h]
            conf = (other[best:] == other[:-best]).mean()
            print(f"    {name} {tag}: best lag {best} "
                  f"({rates[best-1]:.4f} in discovery) -> {conf:.4f} "
                  f"in confirmation; lag2 disc {rates[1]:.4f} "
                  f"conf {(other[2:] == other[:-2]).mean():.4f}")

    # per-day deltas (actual tilt) for bootstrap / McNemar / implied gain
    def tilt_deltas(a, b, factor=1.15):
        p0 = base[a:b, 0]; p1d = tilt_open(p0, lag1[a:b], lag2[a:b], factor)
        yy = y[0][a:b]
        r0, r1 = ranks_of(p0), ranks_of(p1d)
        h0 = (r0[:, :3] == yy[:, None]).any(1)
        h1 = (r1[:, :3] == yy[:, None]).any(1)
        ll0 = -np.log(p0[np.arange(b - a), yy])
        ll1 = -np.log(p1d[np.arange(b - a), yy])
        return h1.astype(float) - h0, ll1 - ll0, h0, h1

    for label, a, b in (("last1208", TEST_N - 1208, TEST_N),
                        ("full3624", 0, TEST_N)):
        d3, dll, h0, h1 = tilt_deltas(a, b)
        T = b - a
        gain = int((h1 & ~h0).sum()); loss = int((h0 & ~h1).sum())
        # McNemar exact two-sided on discordant pairs
        nd = gain + loss
        mc = 2 * sum(math.comb(nd, i) for i in range(min(gain, loss) + 1)) \
            / 2 ** nd if nd else 1.0
        boot3, bootll = [], []
        for _ in range(200):  # 200 x 50 = 10k resamples, chunked
            idx = rng.integers(0, T, size=(50, T))
            boot3.append(d3[idx].mean(1)); bootll.append(dll[idx].mean(1))
        boot3 = np.concatenate(boot3); bootll = np.concatenate(bootll)
        print(f"  {label}: d@3 {d3.mean():+.4f} (gained {gain}, lost "
              f"{loss}, McNemar p={min(mc,1):.3f}; boot95 "
              f"[{np.percentile(boot3,2.5):+.4f},"
              f"{np.percentile(boot3,97.5):+.4f}], "
              f"P(d<=0)={float((boot3<=0).mean()):.3f})  "
              f"dLL {dll.mean():+.5f} (boot95 "
              f"[{np.percentile(bootll,2.5):+.5f},"
              f"{np.percentile(bootll,97.5):+.5f}], "
              f"P(d>=0)={float((bootll>=0).mean()):.3f})")

    # permutation null: shuffle which ank is tilted (preserve marginals)
    print("  permutation null (shuffle tilted ank across days, "
          "2000 reps):")
    for label, a, b in (("last1208", TEST_N - 1208, TEST_N),
                        ("full3624", 0, TEST_N)):
        p0 = base[a:b, 0]; yy = y[0][a:b]; T = b - a
        r0 = ranks_of(p0)
        top3 = r0[:, :3]; rank3_digit = r0[:, 2]
        p_rank3 = p0[np.arange(T), rank3_digit]
        base_hit = (top3 == yy[:, None]).any(1)
        in_top3 = np.zeros((T, 10), bool)
        np.put_along_axis(in_top3, top3, True, axis=1)

        def perm_delta(target):
            active = target != lag1[a:b]
            pt = p0[np.arange(T), target]
            enters = active & ~in_top3[np.arange(T), target] & \
                (pt * 1.15 > p_rank3)
            hit = base_hit.copy()
            hit[enters & (yy == target)] = True
            hit[enters & (yy == rank3_digit)] = False
            dll = np.where(active,
                           np.log1p(0.15 * pt)
                           - np.where(yy == target, math.log(1.15), 0.0),
                           0.0)
            return hit.mean() - base_hit.mean(), dll.mean()

        obs3, obsll = perm_delta(lag2[a:b])
        null3 = np.empty(2000); nullll = np.empty(2000)
        tgt = lag2[a:b].copy()
        for k in range(2000):
            rng.shuffle(tgt)
            null3[k], nullll[k] = perm_delta(tgt)
        print(f"    {label}: obs d@3 {obs3:+.4f} vs null mean "
              f"{null3.mean():+.4f} sd {null3.std():.4f} "
              f"p={float((null3>=obs3).mean()):.4f}; "
              f"obs dLL {obsll:+.5f} vs null mean {nullll.mean():+.5f} "
              f"sd {nullll.std():.5f} p={float((nullll<=obsll).mean()):.4f}")

    # implied vs observed top-3 gain
    p0 = base[:, 0]; r0 = ranks_of(p0)
    active = lag2 != lag1
    pt = p0[np.arange(TEST_N), lag2]
    in3 = (r0[:, :3] == lag2[:, None]).any(1)
    enters = active & ~in3 & (pt * 1.15 > p0[np.arange(TEST_N), r0[:, 2]])
    p_disp = p0[np.arange(TEST_N), r0[:, 2]]
    for p_true in (0.11, 0.1173, 0.12):
        implied = float((enters * (p_true - p_disp)).mean())
        print(f"  implied d@3 if lag2 ank true p={p_true:.4f}: "
              f"{implied:+.4f} (swap-in rate {enters.mean():.3f}, "
              f"mean displaced prob {p_disp[enters].mean():.4f}, "
              f"mean base prob of lag2 ank {pt[active].mean():.4f})")

    # ---- 3. tilt / repeat size sensitivity
    print("\n== 3. tilt-size sensitivity (open) ==")
    for f in (1.00, 1.05, 1.075, 1.10, 1.125, 1.15, 1.20, 1.25, 1.30):
        pf = tilt_open(base[:, 0], lag1, lag2, f)
        mf = metrics(pf, y[0]); ml = metrics(pf[-1208:], y[0][-1208:])
        mh1 = metrics(pf[:TEST_N//2], y[0][:TEST_N//2])
        mh2 = metrics(pf[TEST_N//2:], y[0][TEST_N//2:])
        print(f"  x{f:.3f}: full @3 {mf['top3']:.4f} ll {mf['ll']:.4f} | "
              f"last1208 @3 {ml['top3']:.4f} ll {ml['ll']:.4f} | "
              f"halves ll {mh1['ll']:.4f}/{mh2['ll']:.4f} "
              f"@3 {mh1['top3']:.4f}/{mh2['top3']:.4f}")
    print("  repeat-boost size (open, lag2 tilt x1.15 on top):")
    for boost in (0.0, 0.015, 0.03, 0.045, 0.06):
        rep_b = rep.copy()
        rep_b[:, 0, :] = 0.1 - boost / 9
        rep_b[np.arange(TEST_N), 0, lag1] = 0.1 + boost
        pb = tilt_open(ensemble_probs(freq, fam, rep_b)[:, 0],
                       lag1, lag2, 1.15)
        mb = metrics(pb, y[0])
        print(f"    boost {boost:.3f}: @1 {mb['top1']:.4f} "
              f"@3 {mb['top3']:.4f} ll {mb['ll']:.4f}")
    # lag1/lag2 raw conditional rates in test window halves
    for lab, sl in (("full", slice(None)), ("1st half", slice(0, TEST_N//2)),
                    ("2nd half", slice(TEST_N//2, None)),
                    ("last1208", slice(TEST_N-1208, None))):
        yy, l1, l2 = y[0][sl], lag1[sl], lag2[sl]
        print(f"    open repeat rates {lab}: lag1 {(yy==l1).mean():.4f} "
              f"lag2 {(yy==l2).mean():.4f} lag2&!=lag1 "
              f"{(yy[(l2!=l1)]==l2[(l2!=l1)]).mean():.4f} "
              f"(n_active {(l2!=l1).sum()})")

    # ---- 4. shrinkage
    print("\n== 4. longrun shrinkage s (p = s*freq + (1-s)*0.1) ==")
    for s in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
        lr = s * freq + (1 - s) * 0.1
        solo = [metrics(lr[:, k], y[k]) for k in (0, 1)]
        ens = ensemble_probs(freq, fam, rep, s_shrink=s)
        eo = metrics(tilt_open(ens[:, 0], lag1, lag2, 1.15), y[0])
        ec = metrics(ens[:, 1], y[1])
        print(f"  s={s:.1f}: solo ll {(solo[0]['ll']+solo[1]['ll'])/2:.4f} "
              f"@3 {(solo[0]['top3']+solo[1]['top3'])/2:.4f} | ensemble "
              f"ll {(eo['ll']+ec['ll'])/2:.4f} @3 "
              f"{(eo['top3']+ec['top3'])/2:.4f} "
              f"(open ll {eo['ll']:.4f} close ll {ec['ll']:.4f})")

    # ---- 5. ensemble weights
    print("\n== 5. ensemble weights (w_longrun, w_family, w_repeat) ==")

    def eval_w(w, sl=slice(None)):
        ens = ensemble_probs(freq[sl], fam[sl], rep[sl], w=w)
        yy0, yy1 = y[0][sl], y[1][sl]
        eo = metrics(tilt_open(ens[:, 0], lag1[sl], lag2[sl], 1.15), yy0)
        ec = metrics(ens[:, 1], yy1)
        return (eo['ll'] + ec['ll']) / 2, (eo['top3'] + ec['top3']) / 2, eo, ec

    for w in [(2, 1, 1), (1, 1, 1), (3, 1, 1), (4, 1, 1), (2, 0, 1),
              (2, 0.5, 1), (2, 2, 1), (2, 1, 0), (2, 1, 0.5), (2, 1, 2),
              (1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        ll, t3, eo, ec = eval_w(w)
        print(f"  w={w}: pooled ll {ll:.4f} @3 {t3:.4f} | open "
              f"@3 {eo['top3']:.4f} ll {eo['ll']:.4f} | close "
              f"@3 {ec['top3']:.4f} ll {ec['ll']:.4f}")
    grid = []
    for wl in (0, 0.5, 1, 1.5, 2, 3, 4):
        for wf in (0, 0.5, 1, 1.5, 2):
            for wr in (0, 0.5, 1, 1.5, 2):
                if wl + wf + wr == 0:
                    continue
                ll, t3, _, _ = eval_w((wl, wf, wr))
                grid.append(((wl, wf, wr), ll, t3))
    by_ll = sorted(grid, key=lambda g: g[1])
    by_t3 = sorted(grid, key=lambda g: -g[2])
    cur_ll, cur_t3, _, _ = eval_w((2, 1, 1))
    rank_ll = [g[0] for g in by_ll].index((2, 1, 1)) + 1
    rank_t3 = [g[0] for g in by_t3].index((2, 1, 1)) + 1
    print(f"  grid {len(grid)} combos: current ll {cur_ll:.4f} "
          f"(rank {rank_ll}), @3 {cur_t3:.4f} (rank {rank_t3})")
    print("  best by ll: " + "; ".join(
        f"{g[0]} ll {g[1]:.4f} @3 {g[2]:.4f}" for g in by_ll[:5]))
    print("  best by @3: " + "; ".join(
        f"{g[0]} ll {g[1]:.4f} @3 {g[2]:.4f}" for g in by_t3[:5]))
    # split-half stability of grid winner
    for tag, sl_a, sl_b in (("A->B", slice(0, TEST_N//2),
                             slice(TEST_N//2, None)),
                            ("B->A", slice(TEST_N//2, None),
                             slice(0, TEST_N//2))):
        scored = [(eval_w(g[0], sl_a)[0], g[0]) for g in grid]
        best_w = min(scored)[1]
        ll_b, t3_b, _, _ = eval_w(best_w, sl_b)
        ll_c, t3_c, _, _ = eval_w((2, 1, 1), sl_b)
        print(f"  {tag}: winner on discovery half {best_w} -> confirm "
              f"ll {ll_b:.4f} @3 {t3_b:.4f} vs current ll {ll_c:.4f} "
              f"@3 {t3_c:.4f}")

    # ---- 6. calibration
    print("\n== 6. calibration (current model, full window) ==")
    cur = np.stack([cur_open, base[:, 1]], axis=1)
    for s, name in ((0, "open"), (1, "close")):
        p, yy = cur[:, s], y[s]
        r = ranks_of(p)
        print(f"  {name} by rank: " + "  ".join(
            f"#{k+1} pred {p[np.arange(TEST_N), r[:, k]].mean():.4f}/"
            f"real {(r[:, k] == yy).mean():.4f}" for k in range(10)))
        flat_p = p.ravel()
        flat_y = (np.arange(10)[None, :] == yy[:, None]).ravel().astype(float)
        qs = np.quantile(flat_p, np.linspace(0, 1, 11))
        bins = []
        for b in range(10):
            m = (flat_p >= qs[b]) & (flat_p <= qs[b + 1] if b == 9
                                     else flat_p < qs[b + 1])
            bins.append(f"d{b+1} {flat_p[m].mean():.4f}/"
                        f"{flat_y[m].mean():.4f} (n{m.sum()})")
        print(f"  {name} prob deciles pred/real: " + "  ".join(bins))
        # logistic calibration: y ~ a + b*logit(p), Newton iterations
        x = np.log(flat_p / (1 - flat_p))
        ab = np.array([0.0, 1.0])
        X = np.stack([np.ones_like(x), x], axis=1)
        for _ in range(50):
            mu = 1 / (1 + np.exp(-X @ ab))
            W = mu * (1 - mu)
            step = np.linalg.solve(X.T @ (X * W[:, None]),
                                   X.T @ (flat_y - mu))
            ab += step
            if np.abs(step).max() < 1e-10:
                break
        print(f"  {name} calibration intercept {ab[0]:+.3f} slope "
              f"{ab[1]:.3f} (1.0 = perfect; <1 overconfident)")

    # ---- 7. log-loss vs top-3 divergence
    print("\n== 7. log-loss vs top-3 divergence ==")
    lls = np.array([g[1] for g in grid]); t3s = np.array([g[2] for g in grid])
    rho = np.corrcoef(np.argsort(np.argsort(lls)),
                      np.argsort(np.argsort(-t3s)))[0, 1]
    print(f"  weight grid: Spearman(rank by ll, rank by @3) = {rho:.3f}")
    print(f"  ll range across grid {lls.min():.4f}..{lls.max():.4f}; "
          f"@3 range {t3s.min():.4f}..{t3s.max():.4f}")
    # sampling noise of each metric on last1208 (paired, tilt example)
    d3, dll, _, _ = tilt_deltas(TEST_N - 1208, TEST_N)
    print(f"  last1208 paired SE: d@3 {d3.std(ddof=1)/math.sqrt(1208):.4f}, "
          f"dLL {dll.std(ddof=1)/math.sqrt(1208):.5f}; unpaired @3 SE "
          f"{math.sqrt(0.3*0.7/1208):.4f}")

    # ---- 8. break-even per rank
    print("\n== 8. break-even per rank (ank 9.5x BE 10.53%, "
          "jodi 95x BE 1.053%) ==")
    for label, sl in (("full3624", slice(None)),
                      ("last1208", slice(TEST_N - 1208, None))):
        T = TEST_N if label == "full3624" else 1208
        for s, name in ((0, "open"), (1, "close")):
            p, yy = cur[sl, s], y[s][sl]
            r = ranks_of(p)
            out = []
            for k in range(3):
                hits = int((r[:, k] == yy).sum())
                lo, hi = wilson(hits, T)
                out.append(f"#{k+1} {hits/T:.4f} [{lo:.4f},{hi:.4f}] "
                           f"EV/Rs10 {hits/T*95-10:+.2f}")
            print(f"  {label} {name}: " + "  ".join(out))
        # jodi ranks from product probs
        jp = (cur[sl, 0][:, :, None] * cur[sl, 1][:, None, :]).reshape(T, 100)
        jr = np.argsort(-jp, axis=1, kind="stable")
        jy = y[0][sl] * 10 + y[1][sl]
        out = []
        for k in (0, 1, 2, 8):
            hits = int((jr[:, k] == jy).sum())
            lo, hi = wilson(hits, T)
            out.append(f"jodi#{k+1} {hits/T:.4f} [{lo:.4f},{hi:.4f}] "
                       f"EV/Rs10 {hits/T*950-10:+.2f}")
        grid9 = (jr[:, :9] == jy[:, None]).any(1)
        out.append(f"9-grid {grid9.mean():.4f} "
                   f"EV/Rs90 {grid9.mean()*950-90:+.2f}")
        print(f"  {label} jodi: " + "  ".join(out))
    # conditional: what kind of ank is open #1 / where lag2 lands
    r = ranks_of(cur_open)
    for tag, mask in (("#1 is lag1 repeat", r[:, 0] == lag1),
                      ("#1 is lag2 tilted", (r[:, 0] == lag2) & (lag2 != lag1)),
                      ("#1 is neither", (r[:, 0] != lag1) & (r[:, 0] != lag2))):
        hits = int((y[0][mask] == r[mask, 0]).sum()); m = int(mask.sum())
        lo, hi = wilson(hits, m)
        print(f"  open {tag}: n={m} hit {hits/m:.4f} [{lo:.4f},{hi:.4f}] "
              f"mean pred {cur_open[mask, r[mask,0]].mean():.4f}")
    act = lag2 != lag1
    for tag, mask in (("lag2 ank in top3", act & (r[:, :3] == lag2[:, None]).any(1)),
                      ("lag2 ank not top3", act & ~(r[:, :3] == lag2[:, None]).any(1))):
        m = int(mask.sum())
        if m == 0:
            print(f"  {tag}: n=0 (tilt always puts lag2 ank in top3)")
            continue
        hits = int((y[0][mask] == lag2[mask]).sum())
        print(f"  {tag}: n={m} realised {hits/m:.4f} "
              f"mean pred {cur_open[mask, lag2[mask]].mean():.4f}")
    print(f"  open top3 composition: lag2 in top3 "
          f"{(r[:,:3]==lag2[:,None]).any(1).mean():.4f} of days, lag1 in "
          f"top3 {(r[:,:3]==lag1[:,None]).any(1).mean():.4f}, both "
          f"{((r[:,:3]==lag2[:,None]).any(1) & (r[:,:3]==lag1[:,None]).any(1)).mean():.4f}")
    # strategy EVs per day, Rs10 per number, full window
    ro, rc = ranks_of(cur[:, 0]), ranks_of(cur[:, 1])
    print(f"  EV/day full window: open#1 only "
          f"{(ro[:,0]==y[0]).mean()*95-10:+.2f}, open top3 "
          f"{(ro[:,:3]==y[0][:,None]).any(1).mean()*95-30:+.2f} (Rs30), "
          f"close#1 {(rc[:,0]==y[1]).mean()*95-10:+.2f}, close top3 "
          f"{(rc[:,:3]==y[1][:,None]).any(1).mean()*95-30:+.2f} (Rs30)")

    # ---- 8b. extra adversarial diagnostics
    print("\n== 8b. lag-2 by digit / quarter; artifact check; "
          "close-freq era ==")
    for d in range(10):
        m = O[:-2] == d
        print(f"  lag2 digit {d}: n={int(m.sum())} repeat "
              f"{(O[2:][m] == d).mean():.4f} (base rate "
              f"{(O == d).mean():.4f})")
    for q in range(4):
        a, b = q * n // 4, (q + 1) * n // 4
        seg = O[a:b]
        print(f"  quarter {q+1} ({rows[a]['date']}..{rows[b-1]['date']}): "
              f"open lag1 {(seg[1:]==seg[:-1]).mean():.4f} lag2 "
              f"{(seg[2:]==seg[:-2]).mean():.4f} lag8 "
              f"{(seg[8:]==seg[:-8]).mean():.4f}; close lag8 "
              f"{(C[a:b][8:]==C[a:b][:-8]).mean():.4f}")
    op = np.array([r["open"] for r in rows]); cp = np.array([r["close"] for r in rows])
    jd = np.array([r["jodi"] for r in rows])
    for lag in (1, 2, 6, 8):
        print(f"  exact repeat lag{lag}: open panna "
              f"{(op[lag:]==op[:-lag]).mean():.4f} close panna "
              f"{(cp[lag:]==cp[:-lag]).mean():.4f} jodi "
              f"{(jd[lag:]==jd[:-lag]).mean():.4f} "
              f"(chance ~0.0054/0.0054/0.01)")
    print("  close ank freq 1st half vs 2nd half: " + "  ".join(
        f"{d}:{(C[:n//2]==d).mean():.3f}/{(C[n//2:]==d).mean():.3f}"
        for d in range(10)))
    print("  open ank freq 1st half vs 2nd half: " + "  ".join(
        f"{d}:{(O[:n//2]==d).mean():.3f}/{(O[n//2:]==d).mean():.3f}"
        for d in range(10)))
    for boost in (0.03, 0.045, 0.06):
        rep_b = rep.copy()
        rep_b[:, 0, :] = 0.1 - boost / 9
        rep_b[np.arange(TEST_N), 0, lag1] = 0.1 + boost
        pb = tilt_open(ensemble_probs(freq, fam, rep_b)[:, 0],
                       lag1, lag2, 1.15)
        print(f"  repeat boost {boost:.3f} halves ll "
              f"{metrics(pb[:TEST_N//2], y[0][:TEST_N//2])['ll']:.4f}/"
              f"{metrics(pb[TEST_N//2:], y[0][TEST_N//2:])['ll']:.4f} @3 "
              f"{metrics(pb[:TEST_N//2], y[0][:TEST_N//2])['top3']:.4f}/"
              f"{metrics(pb[TEST_N//2:], y[0][TEST_N//2:])['top3']:.4f}")

    # ---- 9. scoreboard variance + power
    print("\n== 9. scoreboard variance / power ==")
    for k, name in ((5, "open 5/10"), (4, "close 4/10")):
        lo, hi = wilson(k, 10)
        print(f"  {name}: Wilson95 [{lo:.3f},{hi:.3f}]; "
              f"P(X>={k}|p=.30)={binom_sf(k,10,0.30):.3f}, "
              f"P(X>={k}|p=.346)={binom_sf(k,10,0.346):.3f}")
    print(f"  combined 9/20: P(X>=9|p=.30)={binom_sf(9,20,0.30):.3f} "
          f"(sides ~independent); sd of 10-day count at p=.30 "
          f"= {math.sqrt(10*.3*.7):.2f} hits")
    for p1_, p0_, lab in ((0.346, 0.30, "top3 34.6 vs 30"),
                          (0.32, 0.30, "top3 32 vs 30"),
                          (0.1173, 0.1003, "lag2 rate 11.73 vs 10.03"),
                          (0.115, 0.1053, "rank1 11.5 vs BE 10.53")):
        # one-sided alpha .05, power .80, normal approx
        za, zb = 1.645, 0.842
        nn = ((za * math.sqrt(p0_ * (1 - p0_))
               + zb * math.sqrt(p1_ * (1 - p1_))) / (p1_ - p0_)) ** 2
        print(f"  days to detect {lab}: ~{nn:,.0f} draws "
              f"({nn/302:.1f} years at 302/yr)")


if __name__ == "__main__":
    main()
