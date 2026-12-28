#!/usr/bin/env python3
"""Close-given-open at panna level -- Sunday grind 2026-12-27.

Next queue item after panna transitions (2026-12-26): once the open
panna is declared (~3:45pm), does it carry information about the close
panna (~5:45pm) beyond the current joint model? This is the one
conditional that could still change a pick between the two declarations,
so it is tested before Monday's draw rather than after it.

Predeclared encodings (fixed before running, all reported):
  A overlap-only : factor by multiset digit overlap k=0..3 between the
                   open panna and the candidate close panna.
  B type-only    : factor by (open type, candidate type) in {SP,DP,TP}^2.
  C combined     : A x B.
  D ank-relation : factor by relation of candidate close ank to open ank
                   (same / cut (+5 mod 10) / other). Salient-completion
                   exclusion was already tested 2026-12-21 and hurt; D
                   retests the relation as a shrunk tilt, not a ban.
Each factor is estimated from history pairs only, as
  f = (O + 200 * E/N) / (E + 200 * E/N)
where O = observed count in that cell, E = count expected under the
base close model given the actual open pannas, N = history pairs.
So f shrinks toward 1 (no conditional effect) and does not re-count
type/digit-taste/ank-frequency effects already in the base model.

Walk-forward over the last 1,208 draws (blocks last302 / prior302 /
prior604), panna model + factors refit every 30 draws, ank ensemble
every draw, history strictly before target; the target day's open
panna is used (it is known before the close). Metrics: close panna
log-loss, top-10 panna hit rate (uniform 4.5%), close ank@3 hit rate
(fair 30%) -- base joint vs A / B / C / D. Descriptive checks: exact
open=close panna rate, mean overlap vs expected, close ank = open ank
and = cut rates vs expected, and a negative control pairing today's
open with the NEXT draw's close (no same-day mechanism can act there).
"""
import collections
import math

import panna_backtest as PB
import predictor as P
from joint_model_test import joint_probs

ALPHA = 200.0
CANDS = PB.ALL_PANNAS
CTYPE = {p: PB.typ(p) for p in CANDS}
CANK = {p: PB.ank(p) for p in CANDS}


def overlap(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    return sum((ca & cb).values())


OVERLAP = {(o, c): overlap(o, c) for o in CANDS for c in CANDS}


def relation(open_panna, cand):
    d = (CANK[cand] - CANK[open_panna]) % 10
    return "same" if d == 0 else "cut" if d == 5 else "other"


def factors(hist, base_close):
    """A/B/D factors from same-day (open, close) pairs inside hist."""
    pairs = [(PB.norm(r["open"]), PB.norm(r["close"])) for r in hist]
    n = len(pairs)
    obs = {m: collections.Counter() for m in "ABD"}
    exp = {m: collections.Counter() for m in "ABD"}
    for o, c in pairs:
        obs["A"][OVERLAP[(o, c)]] += 1
        obs["B"][(CTYPE[o], CTYPE[c])] += 1
        obs["D"][relation(o, c)] += 1
    for o, cnt in collections.Counter(o for o, _ in pairs).items():
        for cand in CANDS:
            w = cnt * base_close[cand]
            exp["A"][OVERLAP[(o, cand)]] += w
            exp["B"][(CTYPE[o], CTYPE[cand])] += w
            exp["D"][relation(o, cand)] += w

    def shrink(m):
        return {k: (obs[m].get(k, 0) + ALPHA * exp[m][k] / n) /
                   (exp[m][k] + ALPHA * exp[m][k] / n) for k in exp[m]}

    return {m: shrink(m) for m in "ABD"}, obs, exp, n


def apply(base, open_panna, fac, mode):
    out = {}
    for cand in CANDS:
        w = base[cand]
        if mode in ("A", "C"):
            w *= fac["A"][OVERLAP[(open_panna, cand)]]
        if mode in ("B", "C"):
            w *= fac["B"][(CTYPE[open_panna], CTYPE[cand])]
        if mode == "D":
            w *= fac["D"][relation(open_panna, cand)]
        out[cand] = w
    s = sum(out.values())
    return {p: w / s for p, w in out.items()}


def descriptive(data):
    base_open = PB.model_probs(data, "open")
    base_close = PB.model_probs(data, "close")
    for label, pairs in (
            ("same-day open->close",
             [(PB.norm(r["open"]), PB.norm(r["close"])) for r in data]),
            ("control open->next close",
             [(PB.norm(data[i]["open"]), PB.norm(data[i + 1]["close"]))
              for i in range(len(data) - 1)])):
        n = len(pairs)
        exact = sum(1 for o, c in pairs if o == c) / n
        exact_exp = sum(base_open[p] * base_close[p] for p in CANDS)
        mean_ov = sum(overlap(o, c) for o, c in pairs) / n
        exp_ov = sum(cnt * sum(base_close[c] * OVERLAP[(o, c)]
                               for c in CANDS)
                     for o, cnt in collections.Counter(
                         o for o, _ in pairs).items()) / n
        rel = collections.Counter(relation(o, c) for o, c in pairs)
        print(f"descriptive {label}: n={n} exact same panna {exact:.4%} "
              f"(indep expected {exact_exp:.4%}) mean overlap "
              f"{mean_ov:.4f} (expected {exp_ov:.4f}) close ank same "
              f"{rel['same']/n:.3%} cut {rel['cut']/n:.3%} "
              f"(fair-ish 10% each before ank frequencies)")
    fac, obs, exp, n = factors(data, base_close)
    print(f"factors full history (n={n} pairs): overlap " +
          " ".join(f"k{k}={fac['A'][k]:.3f}(O{obs['A'][k]}/E{exp['A'][k]:.0f})"
                   for k in sorted(fac["A"])) +
          " | type " +
          " ".join(f"{a}->{b}={fac['B'][(a, b)]:.3f}"
                   for a in ("SP", "DP") for b in ("SP", "DP", "TP")) +
          " | ank-relation " +
          " ".join(f"{r}={fac['D'][r]:.3f}(O{obs['D'][r]}/E{exp['D'][r]:.0f})"
                   for r in ("same", "cut", "other")))
    # Era split of the raw conditional rates, recent first.
    for label, rows in (("last302", data[-302:]),
                        ("prior302", data[-604:-302]),
                        ("prior604", data[-1208:-604]),
                        ("earlier", data[:-1208])):
        pairs = [(PB.norm(r["open"]), PB.norm(r["close"])) for r in rows]
        n = len(pairs)
        dp_after = {}
        for t in ("SP", "DP"):
            sub = [c for o, c in pairs if CTYPE[o] == t]
            dp_after[t] = (sum(1 for c in sub if CTYPE[c] == "DP")
                           / len(sub)) if sub else float("nan")
        rel = collections.Counter(relation(o, c) for o, c in pairs)
        print(f"era {label} n={n}: close DP rate after open SP "
              f"{dp_after['SP']:.3f} after open DP {dp_after['DP']:.3f} | "
              f"mean overlap {sum(overlap(o, c) for o, c in pairs)/n:.4f} | "
              f"ank same {rel['same']/n:.3f} cut {rel['cut']/n:.3f}")


def walk_forward(data, start, end):
    blocks = [("last302", end - 302, end),
              ("prior302", end - 604, end - 302),
              ("prior604", start, end - 604)]
    modes = ("base", "A", "B", "C", "D")
    agg = {label: dict(n=0, ll={m: 0.0 for m in modes},
                       top10={m: 0 for m in modes},
                       ank3={m: 0 for m in modes})
           for label, _, _ in blocks}
    panna_close, fac = None, None
    for i in range(start, end):
        if panna_close is None or (i - start) % 30 == 0:
            panna_close = PB.model_probs(data[:i], "close")
            fac = factors(data[:i], panna_close)[0]
        ens = P.ensemble(data[:i])
        base = joint_probs(panna_close, ens["close"])
        open_panna = PB.norm(data[i]["open"])
        actual = PB.norm(data[i]["close"])
        label = next(lab for lab, a, b in blocks if a <= i < b)
        r = agg[label]
        r["n"] += 1
        dists = {"base": base}
        for mode in "ABCD":
            dists[mode] = apply(base, open_panna, fac, mode)
        for mode, dist in dists.items():
            r["ll"][mode] -= math.log(dist[actual])
            ranked = sorted(dist, key=dist.get, reverse=True)
            r["top10"][mode] += actual in ranked[:10]
            ank_mass = collections.Counter()
            for p, w in dist.items():
                ank_mass[CANK[p]] += w
            r["ank3"][mode] += CANK[actual] in [
                a for a, _ in ank_mass.most_common(3)]
    for label, _, _ in blocks:
        r = agg[label]
        n = r["n"]
        print(f"{label} close n={n}: " +
              " | ".join(f"{m} ll {r['ll'][m]/n:.4f} top10 "
                         f"{r['top10'][m]/n:.3f} ank@3 {r['ank3'][m]/n:.3f}"
                         for m in modes))


if __name__ == "__main__":
    data = PB.load()
    print("draws", len(data), "through", data[-1]["date"])
    descriptive(data)
    walk_forward(data, len(data) - 1208, len(data))
