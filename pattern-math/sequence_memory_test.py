"""Sequence / memory structure beyond lag-2, 2026-12-29.

Workstream 1 of the parallel programme approved 2026-12-29. Known before
running (CHECKPOINT.md): open ank repeats at lag 1 (~11.5%) and lag 2
(~11.7% vs ~10.0% expected); lag-2 tilt x1.15 adopted 2026-12-28 into
predictor.ensemble; close shows no lag-1/lag-2 memory. Everything else
below is tested fresh here.

Predeclared design (written before first run):

  1. Hazard profile: P(ank k today | k last appeared g draws ago on that
     side), g = 1..14 and 15+, both sides, all history + last 1,208 +
     prior. Expected rate per bucket = mean overall marginal p_k over
     the bucket's opportunities (frequent anks sit in short-gap buckets,
     so a flat 10% expectation would be composition-biased). Naive z
     from sum p(1-p); dependence ignored, so z is indicative only.
  2. Lag-repeat rates lag 1..14 both sides vs base-rate expectation
     sum_k p_k^2. Cross-side: close today = open lag L (L=0..7) and
     open today = close lag L (L=1..7) vs sum_k p_open,k * p_close,k.
  3. Conditional entropy H(X), H(X|X-1), H(X|X-1,X-2), H(X|3 lags),
     plug-in with Miller-Madow correction, all + last1208 + prior.
     Mutual information at lags 1..7 (same side) and cross-side lag 0/1,
     bias-corrected. Order-3 entropy is sparse-cell territory; the
     walk-forward log-loss in (5) is the trustworthy version.
  4. Run-length / streak: P(repeat | current run length r=1,2,3+),
     triple-repeat rate, and hot-window hazard P(k today | k appeared
     c times in previous 3 / previous 6 draws), c=0,1,2,3+. Expected
     rates composition-adjusted as in (1).
  5. Markov order 0/1/2/3 walk-forward, strict expanding window
     (training transitions end strictly before the target draw),
     hierarchical backoff P_k = (count_k + 20 * P_{k-1}) / (N_ctx + 20),
     P_0 = shrunk expanding marginal. Blocks: last302, prior302,
     prior604, older1208 (the 1,208 draws before prior604), pooled
     2,416. Metrics log-loss, ank@3, ank@1 vs uniform (2.3026 / 30% /
     10%) and vs the current-model proxy.
  6. Current-model proxy: exact replica of predictor.ensemble (shrunk
     long-run freq w2 + digit-taste family w1 + open-repeat w1, lag-2
     open tilt x1.15 when lag-2 ank != lag-1 ank), computed with prefix
     counts for speed and asserted equal to predictor.ensemble at
     sampled indices.
  7. Candidate tilts on the ensemble, fixed factors, same blocks.
     Adoption bar (predeclared): pooled log-loss improves by >= 0.001
     AND pooled ank@3 improves, log-loss improves in >= 3 of 4 blocks,
     ank@3 not worse in >= 3 of 4 blocks. Anything short of that is
     reported as null / watch-only, however pretty a single block looks.
     Candidates:
       open lag3 x1.10, open lag4 x1.10 (only if that ank is not the
         lag-1/lag-2 ank already boosted),
       close lag1 x1.10, close lag2 x1.10 (lag2 only if != lag1 ank),
       open = yesterday's close x1.10 (if != yesterday's open ank),
       close = yesterday's open x1.10,
       due boost: anks absent >= 10 draws on that side x1.10,
       hot window: anks seen >= 2 times in previous 3 draws x1.10,
       streak continuation: run length >= 2 ank x1.10,
       Markov-1 geometric blend ens^0.75 * markov1^0.25.
     Each applied per side where meaningful (due/hot/streak/blend both
     sides; lag/cross as named).

Sections 7-9 are POST-HOC follow-ups added after seeing sections 1-6
(close hazard gaps 4 and 8 stood out): extra tilts, Markov shrinkage
sensitivity, placebo gap tilts, weekday-adjusted hazard, per-ank /
per-weekday breakdowns, exact-panna artifact check, and a permutation
family-wise null for the close hazard scan. They are labelled as such
in the output; discovery-in-sample caveats apply however clean they
look.

Multiple testing: sections 1-4 print roughly a hundred rates/z values.
At |z| > 1.96 about five would appear by chance alone; Bonferroni for
~100 tests needs |z| ~ 3.5. Lag-1/lag-2 open are prior findings, not
discoveries of this script. Era consistency + walk-forward improvement
over the current model, not a single z, is the adoption criterion.
"""
import collections
import math

import analysis as A
import panna_backtest as PB
import predictor as P

ALPHA = 20.0          # Markov backoff pseudo-count, all orders
BLOCKS = None         # filled in main(): (label, start, end)


def ank(p):
    return sum(int(c) for c in p) % 10


def marginals(S):
    c = collections.Counter(S)
    return [c[k] / len(S) for k in range(10)]


def z_of(hits, exps):
    """hits vs list of per-opportunity expected probs -> (rate, exp, z)."""
    n = len(exps)
    e = sum(exps) / n
    var = sum(p * (1 - p) for p in exps)
    z = (hits - sum(exps)) / math.sqrt(var) if var > 0 else 0.0
    return hits / n, e, z


# --------------------------------------------------------------- hazard

def hazard(S, p, lo, hi):
    """Buckets g=1..14,15+ : (n_opportunities, hits, [expected probs]).

    Opportunity = (draw i in [lo,hi), ank k seen before i) with
    gap g = i - last index of k before i. Censored never-seen anks are
    excluded (their true gap is unknown, not infinite).
    """
    last = {}
    buckets = {g: [0, 0, []] for g in list(range(1, 15)) + [15]}
    for i, a in enumerate(S):
        if lo <= i < hi:
            for k in range(10):
                if k not in last:
                    continue
                g = min(i - last[k], 15)
                b = buckets[g]
                b[0] += 1
                b[1] += (a == k)
                b[2].append(p[k])
        last[a] = i
    return buckets


def print_hazard(name, S, p, n):
    for label, lo, hi in (("all", 0, n), ("last1208", n - 1208, n),
                          ("prior", 0, n - 1208)):
        bk = hazard(S, p, lo, hi)
        print(f"{name} hazard {label} (draws {lo}..{hi - 1})")
        print("  gap   n_opp   rate    exp      z")
        for g in list(range(1, 15)) + [15]:
            cnt, hits, exps = bk[g]
            if not cnt:
                continue
            rate, e, z = z_of(hits, exps)
            gl = "15+" if g == 15 else str(g)
            print(f"  {gl:>3} {cnt:7d}  {rate:.4f}  {e:.4f}  {z:+.2f}")


# ------------------------------------------------------------ lag rates

def lag_table(name, S, T, pS, pT, lags, n):
    """Rate S[i] == T[i-lag] vs sum pS*pT, all + last1208 + prior."""
    exp = sum(pS[k] * pT[k] for k in range(10))
    for lag in lags:
        cells = []
        for lo, hi in ((0, n), (n - 1208, n), (0, n - 1208)):
            idx = range(max(lo, lag), hi)
            m = len(idx)
            hits = sum(S[i] == T[i - lag] for i in idx)
            z = (hits - m * exp) / math.sqrt(m * exp * (1 - exp))
            cells.append(f"{hits / m:.4f} (z{z:+.1f},n={m})")
        print(f"  {name} lag{lag}: all {cells[0]}  last1208 {cells[1]}"
              f"  prior {cells[2]}  exp {exp:.4f}")


# --------------------------------------------------------------- entropy

def entropy_mm(counts):
    n = sum(counts.values())
    h = -sum((c / n) * math.log(c / n) for c in counts.values() if c)
    return h + (len(counts) - 1) / (2 * n)   # Miller-Madow


def cond_entropy(S, order, lo, hi):
    joint, ctx = collections.Counter(), collections.Counter()
    for i in range(max(lo, order), hi):
        c = tuple(S[i - order:i]) if order else ()
        joint[c + (S[i],)] += 1
        ctx[c] += 1
    return (entropy_mm(joint) - entropy_mm(ctx),
            len(joint), sum(joint.values()))


def mutual_info(S, T, lag, lo, hi):
    joint, cs, ct = collections.Counter(), collections.Counter(), \
        collections.Counter()
    for i in range(max(lo, lag), hi):
        joint[(S[i], T[i - lag])] += 1
        cs[S[i]] += 1
        ct[T[i - lag]] += 1
    n = sum(joint.values())
    mi = sum((c / n) * math.log(c * n / (cs[a] * ct[b]))
             for (a, b), c in joint.items())
    return mi - 81 / (2 * n)   # plug-in bias approx (9x9)/(2N)


def print_entropy(name, S, n):
    for label, lo, hi in (("all", 0, n), ("last1208", n - 1208, n),
                          ("prior", 0, n - 1208)):
        hs = [cond_entropy(S, k, lo, hi) for k in range(4)]
        print(f"  {name} {label}: H={hs[0][0]:.4f} H|1={hs[1][0]:.4f} "
              f"H|2={hs[2][0]:.4f} H|3={hs[3][0]:.4f}  (uniform ln10=2.3026)")
        print(f"    nonempty joint cells {[h[1] for h in hs]} of "
              f"{[10 ** (k + 1) for k in range(4)]}, N={hs[0][2]}: "
              "order>=2 plug-in/MM is sparse-cell biased downward; "
              "walk-forward log-loss (sec.5) is the honest estimate")


# ------------------------------------------------------- streaks / runs

def print_streaks(name, S, p, n):
    # run length of S[i-1] ending at i-1
    run = [1] * n
    for i in range(1, n):
        run[i] = run[i - 1] + 1 if S[i] == S[i - 1] else 1
    for label, lo, hi in (("all", 0, n), ("last1208", n - 1208, n)):
        for r in (1, 2, 3):
            idx = [i for i in range(max(lo, 1), hi)
                   if min(run[i - 1], 3) == r]
            hits = sum(S[i] == S[i - 1] for i in idx)
            rate, e, z = z_of(hits, [p[S[i - 1]] for i in idx])
            rl = "3+" if r == 3 else str(r)
            print(f"  {name} repeat|run={rl} {label}: n={len(idx)} "
                  f"rate={rate:.4f} exp={e:.4f} z={z:+.2f}")
    trip = sum(S[i] == S[i - 1] == S[i - 2] for i in range(2, n))
    exp_trip = sum(pk ** 3 for pk in p)
    print(f"  {name} triple repeat all: {trip}/{n - 2} = "
          f"{trip / (n - 2):.4f} exp {exp_trip:.4f}")
    # hot-window hazard
    for w in (3, 6):
        for label, lo, hi in (("all", 0, n), ("last1208", n - 1208, n)):
            buckets = collections.defaultdict(lambda: [0, []])
            for i in range(max(lo, w), hi):
                window = S[i - w:i]
                for k in range(10):
                    c = min(window.count(k), 3)
                    buckets[c][0] += (S[i] == k)
                    buckets[c][1].append(p[k])
            cells = []
            for c in sorted(buckets):
                hits, exps = buckets[c]
                rate, e, z = z_of(hits, exps)
                cells.append(f"c={c}{'+' if c == 3 else ''}: "
                             f"{rate:.4f}/exp{e:.4f} z{z:+.1f} "
                             f"(n={len(exps)})")
            print(f"  {name} window{w} {label}: " + "  ".join(cells))


# ------------------------------------------- current-model proxy (exact)

class EnsembleProxy:
    """predictor.ensemble via prefix counts; asserted equal in main()."""

    def __init__(self, data, O, C):
        self.data, self.O, self.C = data, O, C
        n = len(data)
        self.ank_pref = {"open": [[0] * 10], "close": [[0] * 10]}
        self.dig_pref = {"open": [[0] * 10], "close": [[0] * 10]}
        for i, r in enumerate(data):
            for side, S in (("open", O), ("close", C)):
                a = list(self.ank_pref[side][-1]); a[S[i]] += 1
                self.ank_pref[side].append(a)
                d = list(self.dig_pref[side][-1])
                for ch in r[side]:
                    d[int(ch)] += 1
                self.dig_pref[side].append(d)

    def probs(self, i):
        """Ensemble distribution for draw i given data[:i]."""
        out = {}
        for side in ("open", "close"):
            # longrun: all-history freq, Laplace 0.5, shrunk 0.5p+0.05
            cnt = self.ank_pref[side][i]
            tot = sum(cnt)
            longrun = [0.5 * (cnt[d] + 0.5) / (tot + 5.0) + 0.05
                       for d in range(10)]
            # family: digit taste in last 200 rows -> convolution mod 10
            lo = max(0, i - 200)
            dc = [self.dig_pref[side][i][d] - self.dig_pref[side][lo][d]
                  for d in range(10)]
            dt = sum(dc)
            pd = [(dc[d] + 0.5) / (dt + 5.0) for d in range(10)]
            pair = [sum(pd[a] * pd[(s - a) % 10] for a in range(10))
                    for s in range(10)]
            family = [sum(pair[s] * pd[(t - s) % 10] for s in range(10))
                      for t in range(10)]
            # repeat: open only
            repeat = [0.1] * 10
            if side == "open" and i >= 1:
                repeat = [0.1 - 0.03 / 9] * 10
                repeat[self.O[i - 1]] = 0.13
            acc = [2.0 * longrun[d] + family[d] + repeat[d]
                   for d in range(10)]
            s = sum(acc)
            out[side] = [x / s for x in acc]
        if i >= 2 and self.O[i - 2] != self.O[i - 1]:
            out["open"][self.O[i - 2]] *= P.LAG2_OPEN_TILT
            s = sum(out["open"])
            out["open"] = [x / s for x in out["open"]]
        return out


# ------------------------------------------------------------- Markov WF

class Markov:
    """Expanding-window order-k with hierarchical backoff, one side."""

    def __init__(self, S, order, start, alpha=ALPHA):
        self.S, self.order, self.alpha = S, order, alpha
        self.counts = [collections.defaultdict(collections.Counter)
                       for _ in range(order + 1)]
        self.marg = collections.Counter()
        # training transitions with target t < start
        for t in range(start):
            self._add(t)

    def _add(self, t):
        self.marg[self.S[t]] += 1
        for k in range(1, self.order + 1):
            if t >= k:
                self.counts[k][tuple(self.S[t - k:t])][self.S[t]] += 1

    def probs(self, i):
        n = sum(self.marg.values())
        p = [(self.marg[d] + 0.5) / (n + 5.0) for d in range(10)]
        for k in range(1, self.order + 1):
            ctx = tuple(self.S[i - k:i])
            c = self.counts[k].get(ctx, {})
            nc = sum(c.values())
            p = [(c.get(d, 0) + self.alpha * p[d]) / (nc + self.alpha)
                 for d in range(10)]
        return p

    def advance(self, i):
        self._add(i)


def top3(p):
    return sorted(range(10), key=lambda d: -p[d])[:3]


def score_into(res, p, actual):
    t = top3(p)
    res[0] += -math.log(max(p[actual], 1e-12))
    res[1] += actual in t
    res[2] += actual == t[0]
    res[3] += 1


def fmt(res):
    ll, a3, a1, n = res
    return f"ll {ll / n:.4f}  @3 {a3 / n:.4f}  @1 {a1 / n:.4f}  (n={n})"


# ------------------------------------------------------------------ main

def main():
    data = PB.load()
    n = len(data)
    O = [ank(d["open"]) for d in data]
    C = [ank(d["close"]) for d in data]
    pO, pC = marginals(O), marginals(C)
    blocks = [("last302", n - 302, n), ("prior302", n - 604, n - 302),
              ("prior604", n - 1208, n - 604),
              ("older1208", n - 2416, n - 1208)]
    print(f"draws {n} through {data[-1]['date']}")
    for label, s, e in blocks:
        print(f"  block {label}: idx {s}..{e - 1} "
              f"{data[s]['date']}..{data[e - 1]['date']}")
    print("marginals open ", [round(x, 4) for x in pO])
    print("marginals close", [round(x, 4) for x in pC])

    print("\n== 1. Hazard profile ==")
    print_hazard("open", O, pO, n)
    print_hazard("close", C, pC, n)

    print("\n== 2. Lag-repeat and cross-side rates ==")
    lag_table("open=open", O, O, pO, pO, range(1, 15), n)
    lag_table("close=close", C, C, pC, pC, range(1, 15), n)
    lag_table("close=open", C, O, pC, pO, range(0, 8), n)
    lag_table("open=close", O, C, pO, pC, range(1, 8), n)

    print("\n== 3. Entropy / mutual information (nats) ==")
    print_entropy("open", O, n)
    print_entropy("close", C, n)
    for name, S, T, lags in (("open~open", O, O, range(1, 8)),
                             ("close~close", C, C, range(1, 8)),
                             ("close~open", C, O, range(0, 4)),
                             ("open~close", O, C, range(1, 4))):
        cells = []
        for lag in lags:
            mi_all = mutual_info(S, T, lag, 0, n)
            mi_recent = mutual_info(S, T, lag, n - 1208, n)
            cells.append(f"lag{lag} {mi_all:+.4f}/{mi_recent:+.4f}")
        print(f"  MI {name} (all/last1208): " + "  ".join(cells))
    # Markov-1 independence chi-square on transition table
    for name, S in (("open", O), ("close", C)):
        for label, lo, hi in (("all", 0, n), ("last1208", n - 1208, n)):
            tab = collections.Counter((S[i - 1], S[i])
                                      for i in range(max(lo, 1), hi))
            m = sum(tab.values())
            row = collections.Counter(a for (a, _), c in tab.items()
                                      for _ in range(c))
            col = collections.Counter(b for (_, b), c in tab.items()
                                      for _ in range(c))
            chi2 = sum((tab.get((a, b), 0) - row[a] * col[b] / m) ** 2
                       / (row[a] * col[b] / m)
                       for a in range(10) for b in range(10))
            print(f"  {name} transition independence {label}: "
                  f"chi2={chi2:.1f} df=81 p~{A.chi2_p_value(chi2, 81):.3f}")

    print("\n== 4. Streaks / runs / hot windows ==")
    print_streaks("open", O, pO, n)
    print_streaks("close", C, pC, n)

    # ---- walk-forward over pooled block range, collect probs
    start = blocks[-1][1]
    proxy = EnsembleProxy(data, O, C)
    for i in (start, n - 1208, n - 302, n - 1):
        ref = P.ensemble(data[:i])
        got = proxy.probs(i)
        for side in ("open", "close"):
            diff = max(abs(ref[side][d] - got[side][d]) for d in range(10))
            assert diff < 1e-12, (i, side, diff)
    print("\nproxy == predictor.ensemble at sampled indices: OK")

    models = ["uniform", "markov0", "markov1", "markov2", "markov3",
              "ensemble"]
    res = {m: {side: {b[0]: [0.0, 0, 0, 0] for b in blocks}
               for side in ("open", "close")} for m in models}
    ens_probs, mk1_probs = {}, {}
    mk = {(side, k): Markov(S, k, start)
          for side, S in (("open", O), ("close", C)) for k in range(4)}
    block_of = {}
    for label, s, e in blocks:
        for i in range(s, e):
            block_of[i] = label
    for i in range(start, n):
        ep = proxy.probs(i)
        ens_probs[i] = ep
        mk1_probs[i] = {}
        for side, S in (("open", O), ("close", C)):
            probs = {"uniform": [0.1] * 10, "ensemble": ep[side]}
            for k in range(4):
                probs[f"markov{k}"] = mk[(side, k)].probs(i)
            mk1_probs[i][side] = probs["markov1"]
            for m in models:
                score_into(res[m][side][block_of[i]], probs[m], S[i])
            for k in range(4):
                mk[(side, k)].advance(i)

    print("\n== 5. Markov / ensemble walk-forward ==")
    for side in ("open", "close"):
        for m in models:
            pooled = [sum(res[m][side][b[0]][j] for b in blocks)
                      for j in range(4)]
            print(f"{side} {m:9s} pooled2416 {fmt(pooled)}")
            for label, s, e in blocks:
                print(f"    {label:10s} {fmt(res[m][side][label])}")

    # ---- candidate tilts
    # per-draw features
    gap_at = {"open": {}, "close": {}}
    for side, S in (("open", O), ("close", C)):
        last = {}
        for i, a in enumerate(S):
            if i >= start:
                gap_at[side][i] = [i - last[k] if k in last else 999
                                   for k in range(10)]
            last[a] = i
    run = {"open": [1] * n, "close": [1] * n}
    for side, S in (("open", O), ("close", C)):
        for i in range(1, n):
            run[side][i] = run[side][i - 1] + 1 if S[i] == S[i - 1] else 1

    def tilt(p, targets, f=1.10):
        q = list(p)
        for d in targets:
            q[d] *= f
        s = sum(q)
        return [x / s for x in q]

    # candidate -> function(i, side) -> probs
    def cand_probs(name, i, side):
        S = O if side == "open" else C
        p = ens_probs[i][side]
        if name == "lag3" and side == "open":
            t = O[i - 3]
            return tilt(p, [t]) if t not in (O[i - 1], O[i - 2]) else p
        if name == "lag4" and side == "open":
            t = O[i - 4]
            return tilt(p, [t]) if t not in (O[i - 1], O[i - 2]) else p
        if name == "close_lag1" and side == "close":
            return tilt(p, [C[i - 1]])
        if name == "close_lag2" and side == "close":
            return tilt(p, [C[i - 2]]) if C[i - 2] != C[i - 1] else p
        if name == "open_eq_prev_close" and side == "open":
            return tilt(p, [C[i - 1]]) if C[i - 1] != O[i - 1] else p
        if name == "close_eq_prev_open" and side == "close":
            return tilt(p, [O[i - 1]])
        if name == "due10":
            return tilt(p, [k for k in range(10)
                            if gap_at[side][i][k] >= 10])
        if name == "hot3":
            w = S[i - 3:i]
            return tilt(p, [k for k in range(10) if w.count(k) >= 2])
        if name == "streak2":
            return tilt(p, [S[i - 1]]) if run[side][i - 1] >= 2 else p
        if name == "markov1_blend":
            m = mk1_probs[i][side]
            q = [p[d] ** 0.75 * m[d] ** 0.25 for d in range(10)]
            s = sum(q)
            return [x / s for x in q]
        return None

    candidates = [("lag3", "open"), ("lag4", "open"),
                  ("close_lag1", "close"), ("close_lag2", "close"),
                  ("open_eq_prev_close", "open"),
                  ("close_eq_prev_open", "close"),
                  ("due10", "open"), ("due10", "close"),
                  ("hot3", "open"), ("hot3", "close"),
                  ("streak2", "open"), ("streak2", "close"),
                  ("markov1_blend", "open"), ("markov1_blend", "close")]
    print("\n== 6. Candidate tilts vs ensemble (delta ll / delta @3) ==")
    print("adoption bar: pooled dll <= -0.001, pooled d@3 > 0, "
          "dll<0 in >=3/4 blocks, d@3>=0 in >=3/4 blocks")
    for name, side in candidates:
        S = O if side == "open" else C
        cells, pooled = [], [0.0, 0, 0, 0]
        for label, s, e in blocks:
            r = [0.0, 0, 0, 0]
            for i in range(s, e):
                score_into(r, cand_probs(name, i, side), S[i])
            base = res["ensemble"][side][label]
            dll = (r[0] - base[0]) / r[3]
            da3 = (r[1] - base[1]) / r[3]
            cells.append(f"{label} dll{dll:+.4f} d@3{da3:+.4f}")
            for j in range(4):
                pooled[j] += r[j]
        base = [sum(res["ensemble"][side][b[0]][j] for b in blocks)
                for j in range(4)]
        dll = (pooled[0] - base[0]) / pooled[3]
        da3 = (pooled[1] - base[1]) / pooled[3]
        print(f"{side} {name:20s} pooled dll{dll:+.4f} d@3{da3:+.4f} "
              f"ll {pooled[0] / pooled[3]:.4f} @3 {pooled[1] / pooled[3]:.4f}")
        print("    " + "  ".join(cells))


    # ---- post-hoc follow-ups (discovered in sections 1-2 above, same
    # data: era consistency here is necessary, not sufficient; even a
    # clean pass earns prospective watch, not adoption)
    def posthoc_probs(name, i, side):
        p = ens_probs[i][side]
        if name == "close_gap4":
            return tilt(p, [k for k in range(10)
                            if gap_at["close"][i][k] == 4])
        if name == "close_gap8":
            return tilt(p, [k for k in range(10)
                            if gap_at["close"][i][k] == 8])
        if name == "close_gap4or8":
            return tilt(p, [k for k in range(10)
                            if gap_at["close"][i][k] in (4, 8)])
        if name == "open_gap15plus_pen":
            return tilt(p, [k for k in range(10)
                            if gap_at["open"][i][k] >= 15], f=0.90)
        if name == "close_eq_open_lag3":
            return tilt(p, [O[i - 3]])
        raise ValueError(name)

    print("\n== 7. POST-HOC tilts (discovered above; watch-only bar) ==")
    for name, side in (("close_gap4", "close"), ("close_gap8", "close"),
                       ("close_gap4or8", "close"),
                       ("open_gap15plus_pen", "open"),
                       ("close_eq_open_lag3", "close")):
        S = O if side == "open" else C
        cells, pooled = [], [0.0, 0, 0, 0]
        for label, s, e in blocks:
            r = [0.0, 0, 0, 0]
            for i in range(s, e):
                score_into(r, posthoc_probs(name, i, side), S[i])
            base = res["ensemble"][side][label]
            cells.append(f"{label} dll{(r[0]-base[0])/r[3]:+.4f} "
                         f"d@3{(r[1]-base[1])/r[3]:+.4f}")
            for j in range(4):
                pooled[j] += r[j]
        base = [sum(res["ensemble"][side][b[0]][j] for b in blocks)
                for j in range(4)]
        print(f"{side} {name:20s} pooled "
              f"dll{(pooled[0]-base[0])/pooled[3]:+.4f} "
              f"d@3{(pooled[1]-base[1])/pooled[3]:+.4f} "
              f"ll {pooled[0]/pooled[3]:.4f} @3 {pooled[1]/pooled[3]:.4f}")
        print("    " + "  ".join(cells))

    # ---- Markov-1 shrinkage sensitivity (is the Markov null just
    # under-smoothing at alpha=20?)
    print("\n== 8. Markov-1 alpha sensitivity (standalone) ==")
    for alpha in (100.0, 400.0):
        for side, S in (("open", O), ("close", C)):
            mk1 = Markov(S, 1, start, alpha=alpha)
            r = {b[0]: [0.0, 0, 0, 0] for b in blocks}
            for i in range(start, n):
                score_into(r[block_of[i]], mk1.probs(i), S[i])
                mk1.advance(i)
            pooled = [sum(r[b[0]][j] for b in blocks) for j in range(4)]
            print(f"{side} markov1 alpha={alpha:.0f} pooled2416 "
                  f"{fmt(pooled)}")
            for label, s, e in blocks:
                print(f"    {label:10s} {fmt(r[label])}")

    # ---- hostile scrutiny of the post-hoc close gap-4/8 finding
    print("\n== 9. Close gap-4/8 scrutiny (all post-hoc) ==")
    # (a) placebo single-gap tilts, both sides
    for side in ("open", "close"):
        S = O if side == "open" else C
        cells = []
        for g in range(1, 15):
            r = [0.0, 0, 0, 0]
            for i in range(start, n):
                p = tilt(ens_probs[i][side],
                         [k for k in range(10) if gap_at[side][i][k] == g])
                score_into(r, p, S[i])
            base = [sum(res["ensemble"][side][b[0]][j] for b in blocks)
                    for j in range(4)]
            cells.append(f"g{g}:{(r[0]-base[0])/r[3]:+.4f}/"
                         f"{(r[1]-base[1])/r[3]:+.3f}")
        print(f"  placebo gap tilts {side} pooled dll/d@3: "
              + "  ".join(cells))
    # (b) factor sensitivity + 8x302 split for close gap4or8
    for f in (1.05, 1.15, 1.20):
        r = [0.0, 0, 0, 0]
        for i in range(start, n):
            p = tilt(ens_probs[i]["close"],
                     [k for k in range(10)
                      if gap_at["close"][i][k] in (4, 8)], f=f)
            score_into(r, p, C[i])
        base = [sum(res["ensemble"]["close"][b[0]][j] for b in blocks)
                for j in range(4)]
        print(f"  close_gap4or8 x{f:.2f} pooled "
              f"dll{(r[0]-base[0])/r[3]:+.4f} d@3{(r[1]-base[1])/r[3]:+.4f}")
    for j in range(8):
        s8, e8 = n - 302 * (8 - j), n - 302 * (7 - j)
        r, rb = [0.0, 0, 0, 0], [0.0, 0, 0, 0]
        for i in range(s8, e8):
            p = tilt(ens_probs[i]["close"],
                     [k for k in range(10)
                      if gap_at["close"][i][k] in (4, 8)])
            score_into(r, p, C[i])
            score_into(rb, ens_probs[i]["close"], C[i])
        print(f"  close_gap4or8 block {data[s8]['date']}.."
              f"{data[e8-1]['date']} dll{(r[0]-rb[0])/302:+.4f} "
              f"d@3{(r[1]-rb[1])/302:+.4f}")
    # (c) per-ank and per-weekday close gap-4/8 hazard, all history
    last = {}
    by_ank = {k: [0, 0] for k in range(10)}
    by_day = collections.defaultdict(lambda: [0, 0])
    for i, a in enumerate(C):
        for k in range(10):
            if k in last and i - last[k] in (4, 8):
                by_ank[k][0] += 1
                by_ank[k][1] += (a == k)
                by_day[data[i]["day"]][0] += 1
                by_day[data[i]["day"]][1] += (a == k)
        last[a] = i
    print("  close gap4/8 by ank (opp/hits/rate):",
          {k: (v[0], v[1], round(v[1] / v[0], 3))
           for k, v in by_ank.items()})
    print("  close gap4/8 by weekday (opp/hits/rate):",
          {d: (v[0], v[1], round(v[1] / v[0], 3))
           for d, v in sorted(by_day.items())})
    # (d) weekday-adjusted expected hazard (close all gaps, open 1/2)
    for side, S in (("close", C), ("open", O)):
        day_marg = {}
        for d in P.DAY_ORDER:
            idx = [i for i in range(n) if data[i]["day"] == d]
            cnt = collections.Counter(S[i] for i in idx)
            day_marg[d] = [cnt[k] / len(idx) for k in range(10)]
        last = {}
        bk = {g: [0, []] for g in range(1, 15)}
        for i, a in enumerate(S):
            for k in range(10):
                if k in last and i - last[k] <= 14:
                    g = i - last[k]
                    bk[g][0] += (a == k)
                    bk[g][1].append(day_marg[data[i]["day"]][k])
            last[a] = i
        cells = []
        for g in range(1, 15):
            hits, exps = bk[g]
            rate, e, z = z_of(hits, exps)
            cells.append(f"g{g}:{rate:.4f}/exp{e:.4f} z{z:+.1f}")
        print(f"  {side} hazard weekday-adjusted: " + "  ".join(cells))
    # (e) exact-panna repeat artifact check
    for side in ("open", "close"):
        pannas = [d[side] for d in data]
        for lag in (1, 2, 4, 8):
            hits = sum(pannas[i] == pannas[i - lag]
                       for i in range(lag, n))
            print(f"  exact {side} panna repeat lag{lag}: {hits}/{n-lag} "
                  f"= {hits/(n-lag):.4f} (uniform-220 exp ~0.0045, "
                  "type-mix exp higher)")
    # (f) permutation family-wise null for close hazard scan
    try:
        import numpy as np
    except ImportError:
        print("  permutation skipped: numpy unavailable")
        return
    rng = np.random.default_rng(20261229)
    e0 = sum(pk * pk for pk in pC)

    def gap_hits_opp(S):
        hits = np.zeros(14)
        opp = np.zeros(14)
        for g in range(1, 15):
            m = S[g:] == S[:-g]
            for d in range(1, g):
                m &= S[g:] != S[g - d:n - d]
            hits[g - 1] = m.sum()
            m2 = np.ones(n - g, dtype=bool)
            for d in range(1, g):
                m2 &= S[:n - g] != S[d:n - g + d]
            opp[g - 1] = m2.sum()
        return hits, opp

    def max_stats(hits, opp):
        z = (hits - opp * e0) / np.sqrt(opp * e0 * (1 - e0))
        ph = hits[:, None] + hits[None, :]
        po = opp[:, None] + opp[None, :]
        pz = (ph - po * e0) / np.sqrt(po * e0 * (1 - e0))
        iu = np.triu_indices(14, 1)
        return z.max(), pz[iu].max(), z[3], (hits[3] + hits[7]
                                             - (opp[3] + opp[7]) * e0) / \
            math.sqrt((opp[3] + opp[7]) * e0 * (1 - e0))

    obs = max_stats(*gap_hits_opp(np.array(C)))
    print(f"  close hazard observed: max-gap z={obs[0]:.2f} "
          f"max-pair z={obs[1]:.2f} gap4 z={obs[2]:.2f} "
          f"gap4or8 z={obs[3]:.2f}")
    nperm = 1000
    exceed = [0, 0, 0, 0]
    Carr = np.array(C)
    for _ in range(nperm):
        st = max_stats(*gap_hits_opp(rng.permutation(Carr)))
        for j in range(4):
            exceed[j] += st[j] >= obs[j]
    print(f"  permutation ({nperm} shuffles of close sequence) "
          f"family-wise p: max-gap {exceed[0]/nperm:.3f} "
          f"max-pair {exceed[1]/nperm:.3f} gap4-alone "
          f"{exceed[2]/nperm:.3f} gap4or8-alone {exceed[3]/nperm:.3f}")

if __name__ == "__main__":
    main()
