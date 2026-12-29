#!/usr/bin/env python3
"""Pattern-panna avoidance test, 2026-12-29 evening grind.

Fresh hypothesis (not covered by earlier modules): if a human/software
picker rejects salient pannas (triple pannas are ~90% rejected, see
generation-model test), "pattern" pannas may also be avoided beyond
what the type-prior x digit-taste model predicts. Predeclared pattern
classes (sorted digits d1<=d2<=d3, numeric 0-9):
  AP          arithmetic progression, gaps equal, excluding TP
              (e.g. 123, 135, 246, 024, 036, 147, 258, 369, 159...)
  run         consecutive digits (gaps 1,1; subset of AP, e.g. 123)
  same_parity all three digits same parity, excluding TP
  contains0   panna contains digit 0
For each class/side: observed vs expected under the panna model
(type prior x digit taste, fitted on full history for the O/E table;
composition-adjusted, so digit taste cannot fake it), split into era
halves and last 302. Then an honest walk-forward check over the last
1,208 draws: refit every 302, tilt AP pannas by the shrunk O/E
estimated from prior data only, compare panna log-loss / top-10 vs
the untilted model. Adoption bar: log-loss improves in >=3 of 4
blocks on a side. Otherwise null/watch-only, no model change.
"""
import collections, math
import panna_backtest as PB

def classes(p):
    d = sorted(map(int, p))
    g1, g2 = d[1] - d[0], d[2] - d[1]
    tp = len(set(d)) == 1
    return {
        "AP": g1 == g2 and not tp,
        "run": g1 == 1 and g2 == 1,
        "same_parity": len({x % 2 for x in d}) == 1 and not tp,
        "contains0": 0 in d,
    }

def oe_table(data, probs, side, lo, hi, label):
    rows = data[lo:hi]
    print(f"  {label} n={len(rows)}")
    for cls in ("AP", "run", "same_parity", "contains0"):
        obs = sum(classes(PB.norm(r[side]))[cls] for r in rows)
        exp_p = sum(w for p, w in probs.items() if classes(p)[cls])
        exp = exp_p * len(rows)
        z = (obs - exp) / math.sqrt(exp * (1 - exp_p)) if exp else 0.0
        print(f"    {cls:12s} obs {obs:4d} ({obs/len(rows):5.2%}) "
              f"exp {exp:7.1f} ({exp_p:5.2%}) O/E {obs/exp:.3f} z {z:+.2f}")

def walk_forward(data, side, start):
    """AP tilt with factor from prior data only, refit every 302."""
    n = len(data)
    blocks = []
    for bstart in range(start, n, 302):
        bend = min(bstart + 302, n)
        probs = PB.model_probs(data[:bstart], side)
        prior = data[:bstart]
        obs = sum(classes(PB.norm(r[side]))["AP"] for r in prior)
        exp_p = sum(w for p, w in probs.items() if classes(p)["AP"])
        exp = exp_p * len(prior)
        factor = (obs + 20) / (exp + 20)  # shrunk O/E
        tilted = {p: w * (factor if classes(p)["AP"] else 1.0)
                  for p, w in probs.items()}
        s = sum(tilted.values())
        tilted = {p: w / s for p, w in tilted.items()}
        ll0 = ll1 = top0 = top1 = 0.0
        rank0 = sorted(probs, key=probs.get, reverse=True)
        rank1 = sorted(tilted, key=tilted.get, reverse=True)
        for r in data[bstart:bend]:
            a = PB.norm(r[side])
            ll0 -= math.log(probs[a]); ll1 -= math.log(tilted[a])
            top0 += a in rank0[:10]; top1 += a in rank1[:10]
        m = bend - bstart
        blocks.append((bstart, m, factor, (ll1 - ll0) / m,
                       (top1 - top0) / m * 100))
        print(f"    block@{bstart} n={m} factor {factor:.3f} "
              f"dll {(ll1-ll0)/m:+.5f} dtop10 {(top1-top0)/m*100:+.2f}pp")
    return blocks

def main():
    data = PB.load()
    n = len(data)
    print(f"draws {n} through {data[-1]['date']}")
    for side in ("open", "close"):
        probs = PB.model_probs(data, side)
        print(side.upper(), "observed vs model-expected")
        oe_table(data, probs, side, 0, n, "all history")
        oe_table(data, probs, side, 0, n // 2, "first half")
        oe_table(data, probs, side, n // 2, n, "second half")
        oe_table(data, probs, side, n - 302, n, "last 302")
        print(side.upper(), "walk-forward AP tilt, last 1208")
        walk_forward(data, side, n - 1208)

if __name__ == "__main__":
    main()
