"""Jodi probabilities for Thu 2026-12-31 (workstream 5/5, 2026-12-31).

Context: Wed 2026-12-30 result 678-11-245 (double jodi 11). Logged for
today, model unchanged: open 2 (11.16%), 1 (10.36%), 9 (10.00%);
close 1 (10.31%), 2 (10.19%), 4 (10.13%); top jodis 21, 22, 24.
This script does NOT change logged picks; it asks whether the JODI
ranking (only) should be re-ordered given yesterday was 11.

Questions, using only pre-today data (dataset ends 2026-12-30):
  (a) Independent product: full 10x10 jodi distribution from the
      predictor ensemble's open/close distributions (runnable, and it
      reproduces the logged top-3 probabilities exactly, so no
      uniform-rest approximation is needed). Where do 21/22/24 and the
      full 9-grid sit vs fair 1.00% per jodi / 9% grid and vs the
      95x break-even 1/95 = 1.0526% per jodi (9.4737% for 9 jodis
      staked equally)?
  (b) Empirical conditional: next-jodi distribution after prev jodi
      exactly 11 (n is tiny) and after any prev double dd, shrunk
      toward today's independent product (Dirichlet prior, strength
      m = 50/100/200 shown; m=100 is the headline). Pooled prev-double
      raw counts are confounded by which digit doubled, so they are
      descriptive; the walk-forward below is the judge.

Walk-forward candidates (declared before running; prior-only counts,
era blocks by target position: older1208 / prior604 / prior302 /
last302 = 2,416 targets):
  base  independent product of that day's ensemble anks.
  C1    exact-prev-jodi conditional, shrunk m=100 toward base
        (applies every day; each prev jodi has ~40 past transitions).
  C2    prev-double raw conditional, shrunk m=100 toward base
        (only on days after a double; base otherwise).
  C3    double tilt: after a double, multiply next-double jodis by
        1.15 and renormalise (motivated by yesterday's after-double
        test: next double 11.54% vs 9.97% expected, diffuse).
Metrics: 100-cell jodi log-loss and top-3 jodi hit rate, per block
and pooled (plus after-double subset for C2/C3).

STRICT adoption bar for re-ranking today's jodis: a candidate must
improve log-loss in ALL FOUR era blocks and not lose top-3 hits
pooled. Anything less = keep logged order 21, 22, 24. Note the 9-grid
itself is fixed by the ank picks; re-ranking inside it cannot change
the grid hit rate, only which jodis get the top-3 slots.
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import predictor as P

DATA = Path(__file__).parent / "data" / "kalyan.csv"
GRAPH = Path.home() / "workspace" / "proactivity" / "jodi-today-2026-12-31.png"
FAIR = 0.01
BE = 1 / 95  # break-even per jodi at 95x gross payout
GRID = [21, 22, 24, 11, 12, 14, 91, 92, 94]
TOP3 = [21, 22, 24]


def load():
    rows = [r for r in csv.DictReader(open(DATA))
            if r["open"].isdigit() and len(r["open"]) == 3
            and r["close"].isdigit() and len(r["close"]) == 3]
    jodis = [int(r["jodi"].zfill(2)) for r in rows]
    return rows, jodis


def product_dist(ens):
    return {o * 10 + c: ens["open"][o] * ens["close"][c]
            for o in range(10) for c in range(10)}


def shrunk(counts, n, prior, m):
    return {j: (counts.get(j, 0) + m * prior[j]) / (n + m) for j in range(100)}


def main():
    rows, jodis = load()
    n = len(rows)
    assert rows[-1]["date"] == "2026-12-30" and jodis[-1] == 11, rows[-1]
    print(f"{n} valid draws {rows[0]['date']}..{rows[-1]['date']}; "
          f"prev jodi {jodis[-1]:02d} (Wed 678-11-245)")
    print(f"fair per jodi {FAIR:.3%}, break-even at 95x {BE:.4%} "
          f"(9-jodi equal-stake break-even {9*BE:.3%}, fair grid 9.000%)")

    ens = P.ensemble(rows)
    for side in ("open", "close"):
        ranking = sorted(ens[side].items(), key=lambda kv: -kv[1])
        print(f"{side}: " + ", ".join(f"{d} {p:.2%}" for d, p in ranking))
    base = product_dist(ens)

    print("\n== (a) Independent product, top 15 of 100 ==")
    for j, p in sorted(base.items(), key=lambda kv: -kv[1])[:15]:
        tag = "GRID" if j in GRID else "    "
        print(f"  {j:02d} {p:.4%}  EV@95x {95*p-1:+.2%}  {tag}")
    print("\n9-grid ranked by product:")
    for j in sorted(GRID, key=lambda j: -base[j]):
        print(f"  {j:02d} {base[j]:.4%}  vs fair {base[j]-FAIR:+.4%}pp  "
              f"vs BE {base[j]-BE:+.4%}pp  EV@95x {95*base[j]-1:+.2%}")
    for label, js in (("top3 21/22/24", TOP3), ("9-grid", GRID)):
        s = sum(base[j] for j in js)
        print(f"{label}: {s:.4%} (fair {len(js)*FAIR:.3%}, "
              f"equal-stake BE {len(js)*BE:.4%}, EV@95x {95*s/len(js)-1:+.2%} "
              f"per unit staked across the set)")

    # All-history marginals, for expected counts of specific jodis.
    po = Counter(j // 10 for j in jodis)
    pc = Counter(j % 10 for j in jodis)
    marg = {o * 10 + c: (po[o] / n) * (pc[c] / n)
            for o in range(10) for c in range(10)}

    print("\n== (b) Empirical conditional on prev jodi ==")
    conds = {}
    for label, pred in (("prev=11", lambda j: j == 11),
                        ("prev=double", lambda j: j // 10 == j % 10)):
        nxt = [jodis[i + 1] for i in range(n - 1) if pred(jodis[i])]
        counts = Counter(nxt)
        conds[label] = (counts, len(nxt))
        print(f"\n{label}: n={len(nxt)} transitions; most common next: "
              + ", ".join(f"{j:02d}x{c}" for j, c in counts.most_common(8)))
        print(f"  next double: {sum(c for j, c in counts.items() if j//10==j%10)}"
              f"/{len(nxt)} = "
              f"{sum(c for j, c in counts.items() if j//10==j%10)/len(nxt):.2%}")
        for j in sorted(GRID, key=lambda j: -base[j]):
            print(f"  {j:02d}: count {counts.get(j,0):2d} raw "
                  f"{counts.get(j,0)/len(nxt):.3%} | expected under "
                  f"marginals {len(nxt)*marg[j]:.1f}, under today product "
                  f"{len(nxt)*base[j]:.1f} | shrunk m=50/100/200: "
                  + "/".join(f"{shrunk(counts, len(nxt), base, m)[j]:.3%}"
                             for m in (50, 100, 200)))
        for m in (50, 100, 200):
            post = shrunk(counts, len(nxt), base, m)
            top = sorted(post.items(), key=lambda kv: -kv[1])[:5]
            print(f"  shrunk m={m}: top3-sum {sum(post[j] for j in TOP3):.4%}, "
                  f"grid-sum {sum(post[j] for j in GRID):.4%}, top5 "
                  + ", ".join(f"{j:02d} {p:.3%}" for j, p in top))
        raw_top3 = sum(counts.get(j, 0) for j in TOP3)
        raw_grid = sum(counts.get(j, 0) for j in GRID)
        print(f"  raw hits of today's sets: top3 {raw_top3}/{len(nxt)} "
              f"({raw_top3/len(nxt):.2%}, marginal-expected "
              f"{len(nxt)*sum(marg[j] for j in TOP3):.1f}), grid "
              f"{raw_grid}/{len(nxt)} ({raw_grid/len(nxt):.2%}, "
              f"marginal-expected {len(nxt)*sum(marg[j] for j in GRID):.1f})")

    print("\n== Walk-forward era blocks (2,416 targets) ==")
    blocks = [("older1208", n - 2416, n - 1208), ("prior604", n - 1208, n - 604),
              ("prior302", n - 604, n - 302), ("last302", n - 302, n)]
    # Prior-only conditional counts, initialised from transitions whose
    # target precedes the first walk-forward target, then updated online.
    start = blocks[0][1]
    exact_counts = defaultdict(Counter)
    exact_n = Counter()
    dbl_counts = Counter()
    dbl_n = 0
    for i in range(start - 1):
        exact_counts[jodis[i]][jodis[i + 1]] += 1
        exact_n[jodis[i]] += 1
        if jodis[i] // 10 == jodis[i] % 10:
            dbl_counts[jodis[i + 1]] += 1
            dbl_n += 1
    variants = ["base", "C1_exact_m100", "C2_dbl_m100", "C3_dbl_tilt115"]
    # scores[(block, variant)] = [n, logloss_sum, top3_hits]; subset after double
    scores = defaultdict(lambda: [0, 0.0, 0])
    sub = defaultdict(lambda: [0, 0.0, 0])
    for bname, lo, hi in blocks:
        for j in range(lo, hi):
            ens_j = P.ensemble(rows[:j])
            b = product_dist(ens_j)
            prev, actual = jodis[j - 1], jodis[j]
            after_dbl = prev // 10 == prev % 10
            dists = {"base": b}
            dists["C1_exact_m100"] = shrunk(exact_counts[prev], exact_n[prev], b, 100)
            if after_dbl:
                dists["C2_dbl_m100"] = shrunk(dbl_counts, dbl_n, b, 100)
                tilt = {x: p * (1.15 if x // 10 == x % 10 else 1.0)
                        for x, p in b.items()}
                s = sum(tilt.values())
                dists["C3_dbl_tilt115"] = {x: p / s for x, p in tilt.items()}
            else:
                dists["C2_dbl_m100"] = b
                dists["C3_dbl_tilt115"] = b
            for v in variants:
                d = dists[v]
                top3 = sorted(d, key=lambda x: -d[x])[:3]
                for store in (scores, sub) if after_dbl else (scores,):
                    sc = store[(bname, v)]
                    sc[0] += 1
                    sc[1] += -math.log(max(d[actual], 1e-12))
                    sc[2] += actual in top3
            # online update with transition prev -> actual
            exact_counts[prev][actual] += 1
            exact_n[prev] += 1
            if after_dbl:
                dbl_counts[actual] += 1
                dbl_n += 1
    for store, title in ((scores, "all targets"), (sub, "after-double subset")):
        print(f"\n-- {title} --")
        for bname, lo, hi in blocks + [("POOLED", 0, 0)]:
            def agg(v):
                if bname != "POOLED":
                    return store[(bname, v)]
                tot = [0, 0.0, 0]
                for bn, _, _ in blocks:
                    s = store[(bn, v)]
                    tot[0] += s[0]; tot[1] += s[1]; tot[2] += s[2]
                return tot
            bn_, bll, bt3 = agg("base")
            if bn_ == 0:
                continue
            line = (f"{bname:10s} n={bn_:4d} base LL {bll/bn_:.4f} "
                    f"top3 {bt3}/{bn_} ({bt3/bn_:.2%})")
            for v in variants[1:]:
                vn, vll, vt3 = agg(v)
                line += (f" | {v} dLL {(vll-bll)/vn:+.4f} "
                         f"top3 {vt3} ({vt3/vn:.2%}, {vt3-bt3:+d})")
            print(line)
    print("\n(uniform 100-cell LL = ln100 = 4.6052, top3 fair = 3.00%)")

    make_graph(base, conds)
    print(f"\ngraph: {GRAPH}")


def make_graph(base, conds):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = sorted(GRID, key=lambda j: -base[j]) + [28]  # 28 = best outside grid
    labels = [f"{j:02d}" + ("\n(outside\ngrid)" if j == 28 else "") for j in order]
    post11 = shrunk(conds["prev=11"][0], conds["prev=11"][1], base, 100)
    postdbl = shrunk(conds["prev=double"][0], conds["prev=double"][1], base, 100)
    x = range(len(order))
    fig, ax = plt.subplots(figsize=(10, 5.6))
    bars = ax.bar(x, [100 * base[j] for j in order], width=0.62,
                  color=["#3a7ca5" if j in TOP3 else
                         "#b9cdd9" if j in GRID else "#d9d9d9" for j in order],
                  label="Independent product (ensemble anks)")
    for xi, j in zip(x, order):
        ax.text(xi, 100 * base[j] + 0.012, f"{100*base[j]:.3f}%",
                ha="center", fontsize=8)
    ax.scatter(x, [100 * post11[j] for j in order], marker="D", s=42,
               color="#c0392b", zorder=5,
               label="Shrunk cond. on prev=11 (n=40, m=100)")
    ax.scatter(x, [100 * postdbl[j] for j in order], marker="^", s=58,
               color="#e67e22", zorder=5,
               label="Shrunk cond. on prev double (n=416, m=100)")
    ax.axhline(100 * FAIR, color="#555555", ls="--", lw=1.2,
               label="Fair 1.000%")
    ax.axhline(100 * BE, color="#27ae60", ls="-", lw=1.4,
               label="Break-even 95x = 1.053%")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Jodi probability (%)")
    ax.set_ylim(0, 1.65)
    ax.set_title("Thu 2026-12-31 jodi probabilities after Wed 11\n"
                 "logged top jodis 21, 22, 24 (dark) in 9-grid "
                 "open 2,1,9 x close 1,2,4")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    GRAPH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(GRAPH, dpi=160)


if __name__ == "__main__":
    main()
