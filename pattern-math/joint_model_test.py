"""Joint (dependent) panna->ank model test, 2026-12-25.

Akshay's question after 367-62-237 (open panna called exactly, close ank
hit but panna 237 not in top-3): trace panna/ank/jodi in parallel or
dependent? Dependent structure tested here, walk-forward:

  joint(panna) = panna_model(panna) * ensemble_ank[ank(panna)]
                 / panna_model_implied_ank[ank(panna)]

i.e. the ank ensemble sets each ank's total probability (its marginal is
preserved exactly) and the panna model (type prior x digit taste) decides
how that total is split among the 22 pannas inside the ank. One
distribution; anks, pannas, jodis all derived from it, so they cannot
contradict each other.

Compared walk-forward (panna model refit every 30 draws, ensemble every
draw, history strictly before target) against:
  - panna-only model (no ank tilt)
  - independent-digit pannas
Metrics per side: panna log-loss, top-10/top-20 panna hit rate,
ank top-3 hit rate. Jodi: top-9 grid from joint marginals vs ensemble.
"""
import collections, math
import panna_backtest as PB
import predictor as P


def joint_probs(panna_probs, ank_dist):
    implied = collections.Counter()
    for p, w in panna_probs.items():
        implied[PB.ank(p)] += w
    out = {p: w * ank_dist[PB.ank(p)] / implied[PB.ank(p)]
           for p, w in panna_probs.items()}
    s = sum(out.values())
    return {p: w / s for p, w in out.items()}


def run_block(data, start, end, refit_every=30):
    sides = ("open", "close")
    m = {s: dict(n=0, ll_joint=0.0, ll_panna=0.0, ll_indep=0.0,
                 j10=0, j20=0, p10=0, ank3_joint=0, ank3_panna=0)
         for s in sides}
    jodi_grid = jodi_top3 = 0
    ind = PB.indep_probs()
    panna_probs = {}
    for i in range(start, end):
        if not panna_probs or (i - start) % refit_every == 0:
            panna_probs = {s: PB.model_probs(data[:i], s) for s in sides}
        ens = P.ensemble(data[:i])
        joint = {s: joint_probs(panna_probs[s], ens[s]) for s in sides}
        for s in sides:
            actual = PB.norm(data[i][s])
            r = m[s]
            r["n"] += 1
            r["ll_joint"] -= math.log(joint[s][actual])
            r["ll_panna"] -= math.log(panna_probs[s][actual])
            r["ll_indep"] -= math.log(ind[actual])
            jr = sorted(joint[s], key=joint[s].get, reverse=True)
            pr = sorted(panna_probs[s], key=panna_probs[s].get, reverse=True)
            r["j10"] += actual in jr[:10]
            r["j20"] += actual in jr[:20]
            r["p10"] += actual in pr[:10]
            r["ank3_joint"] += PB.ank(actual) in P.top_k(ens[s], 3)
            implied = collections.Counter()
            for p, w in panna_probs[s].items():
                implied[PB.ank(p)] += w
            r["ank3_panna"] += PB.ank(actual) in [a for a, _ in implied.most_common(3)]
        # jodi from joint marginals (= ensemble marginals by construction)
        jo = [(o, c, ens["open"][o] * ens["close"][c])
              for o in range(10) for c in range(10)]
        jo.sort(key=lambda t: -t[2])
        actual_j = (PB.ank(data[i]["open"]), PB.ank(data[i]["close"]))
        jodi_grid += actual_j in [(o, c) for o, c, _ in jo[:9]]
        jodi_top3 += actual_j in [(o, c) for o, c, _ in jo[:3]]
    n = end - start
    print(f"block n={n}  jodi top9 {jodi_grid/n:.3f} (fair .09)  "
          f"jodi top3 {jodi_top3/n:.3f} (fair .03)")
    for s in sides:
        r = m[s]
        print(f"  {s}: ll joint {r['ll_joint']/n:.4f}  panna-only "
              f"{r['ll_panna']/n:.4f}  indep {r['ll_indep']/n:.4f} | "
              f"top10 joint {r['j10']/n:.3f} panna-only {r['p10']/n:.3f} "
              f"(uniform .045) | top20 joint {r['j20']/n:.3f} (.091) | "
              f"ank@3 joint/ensemble {r['ank3_joint']/n:.3f} "
              f"panna-implied {r['ank3_panna']/n:.3f} (fair .30)")


if __name__ == "__main__":
    data = PB.load()
    print("draws", len(data), "through", data[-1]["date"])
    blocks = [("last302", len(data) - 302, len(data)),
              ("prior302", len(data) - 604, len(data) - 302),
              ("prior604", len(data) - 1208, len(data) - 604),
              ("last1208 combined", len(data) - 1208, len(data))]
    for label, s, e in blocks:
        print(label)
        run_block(data, s, e)
