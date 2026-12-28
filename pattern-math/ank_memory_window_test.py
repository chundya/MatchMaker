"""Ank memory-window test, 2026-12-28 (daily grind exploration).

Question: the ensemble already boosts yesterday's open ank (repeat
effect). Does the open ank also remember the day before that, and does
the close remember anything? Predeclared design before running the
walk-forward:

  1. Lag-repeat rates for open/close at lags 1, 2, 6 (lag 6 = same
     weekday last week, negative control) vs base-rate expectation,
     all history + last302 + prior906.
  2. Hazard by gap since an ank last appeared on that side
     (gap 1, 2, 3, ...), all history + last1208.
  3. Walk-forward tilt test, last 1,208 draws in blocks
     (last302 / prior302 / prior604): ensemble open probs multiplied
     by a fixed factor for the ank that was open two draws ago (only
     when it differs from yesterday's open ank, which is already
     boosted), factors 1.10 / 1.15 / 1.20 predeclared. Metrics:
     ank@3, ank@1, log-loss vs untilted ensemble. Same tilt applied
     to close as a control (close shows no lag-1 repeat, so a close
     lag-2 tilt should not help if the open effect is real).
"""
import collections
import math

import panna_backtest as PB
import predictor as P


def ank(p):
    return sum(int(c) for c in p) % 10


def lag_rates(A, name, n):
    for lag in (1, 2, 6):
        for label, s in (("all", 0), ("last302", n - 302),
                         ("prior906", n - 1208)):
            e = n if label != "prior906" else n - 302
            idx = [i for i in range(max(s, lag), e)]
            hit = sum(A[i] == A[i - lag] for i in idx)
            pa = collections.Counter(A[i] for i in idx)
            pb = collections.Counter(A[i - lag] for i in idx)
            exp = sum(pa[k] / len(idx) * pb[k] / len(idx)
                      for k in range(10))
            print(f"{name} lag{lag} {label:9s} n={len(idx)} "
                  f"rate={hit / len(idx):.4f} expected={exp:.4f}")


def hazard(A, name, n):
    for label, s in (("all", 0), ("last1208", n - 1208)):
        num, den, last = collections.Counter(), collections.Counter(), {}
        for i, a in enumerate(A):
            if i >= s:
                for k in range(10):
                    g = min(i - last.get(k, -999), 10)
                    den[g] += 1
                    num[g] += (a == k)
            last[a] = i
        print(name, "hazard", label,
              {g: round(num[g] / den[g], 4)
               for g in sorted(den) if den[g] > 200})


def tilt_block(data, O, C, start, end, factors=(1.10, 1.15, 1.20)):
    sides = {"open": O, "close": C}
    res = {s: {f: dict(a3=0, a1=0, ll=0.0) for f in (1.0,) + factors}
           for s in sides}
    for i in range(start, end):
        ens = P.ensemble(data[:i])
        for side, A in sides.items():
            target = A[i - 2] if A[i - 2] != A[i - 1] else None
            for f in (1.0,) + factors:
                probs = dict(ens[side])
                if f != 1.0 and target is not None:
                    probs[target] *= f
                    tot = sum(probs.values())
                    probs = {k: v / tot for k, v in probs.items()}
                r = res[side][f]
                r["a3"] += A[i] in P.top_k(probs, 3)
                r["a1"] += A[i] == P.top_k(probs, 1)[0]
                r["ll"] -= math.log(probs[A[i]])
    n = end - start
    for side in sides:
        for f in (1.0,) + factors:
            r = res[side][f]
            print(f"  {side} tilt {f:.2f}: ank@3 {r['a3'] / n:.4f} "
                  f"ank@1 {r['a1'] / n:.4f} logloss {r['ll'] / n:.4f}")


if __name__ == "__main__":
    data = PB.load()
    n = len(data)
    print("draws", n, "through", data[-1]["date"])
    O = [ank(d["open"]) for d in data]
    C = [ank(d["close"]) for d in data]
    lag_rates(O, "open", n)
    lag_rates(C, "close", n)
    hazard(O, "open", n)
    hazard(C, "close", n)
    for label, s, e in (("last302", n - 302, n),
                        ("prior302", n - 604, n - 302),
                        ("prior604", n - 1208, n - 604),
                        ("last1208", n - 1208, n)):
        print(label)
        tilt_block(data, O, C, s, e)
