"""After-double-jodi test (daily grind workstream A, 2026-12-30 evening).

Trigger: Wed 2026-12-30 result 678-11-245 is a double (red) jodi,
open ank == close ank == 1. Question: does the draw AFTER a double
behave differently, beyond what the current model already captures
(the ensemble already boosts yesterday's open ank via the repeat
method and the lag-2 open ank via LAG2_OPEN_TILT; after a double,
the doubled digit d is yesterday's open AND close ank, so any
incremental effect must beat those generic lag effects)?

PREDECLARED ENCODING (fixed before looking at any results):
  - Valid draws only, in file (sequence) order; anks from the jodi.
  - Double at t: open_t == close_t == d. Next draw is t+1 in sequence
    (Mon-Sat calendar gaps ignored, as in all prior sequence tests).
  - Primary endpoints (family of 4, judge with multiple-testing care):
      P1  next open  == d            | double at t
      P2  next close == d            | double at t
      P3  next draw is a double      | double at t
      P4  open at t+2 == open at t, stratified by double at t
          (does the known lag-2 open memory strengthen/weaken when
          the lag-2 draw was a double?)
  - Secondary/descriptive: either/both sides == d next day, exact
    dd repeat, cut digit (d+5 mod 10) next day, close lag-2 repeat
    stratified, per-digit table, after-11 specifically (tomorrow's
    case, d=1).
  - Controls: the same lag-1 repeats after NON-double draws
    (next open == prev open, next open == prev close, next close ==
    prev close, next close == prev open, next double rate). After a
    double all four collapse to "= d", so P1/P2 must be compared
    against these generic repeat rates, not just against 10%.
  - Expectations under independence: per-event marginal probabilities
    (all-history open/close marginal of the relevant digit), summed
    over events; z from sum of p(1-p). Two-proportion z vs control.
    Wilson 95% CIs on headline rates.
  - Era blocks by TARGET draw position: last 302, prior 302,
    prior 604, older (rest). After-double n is only ~10% of targets,
    so block rates are noisy by construction; consistency of sign
    across blocks is the criterion, not any single block.
  - Walk-forward candidate tilts (declared now, both directions):
    on the day after a double, multiply d by 1.15 (boost) or 0.85
    (penalty) in the current ensemble, open / close / both, scored
    on the last 1,208 target draws (ank@3 + log-loss, overall and
    on the after-double subset). 1.15 matches the adopted lag-2
    tilt magnitude. Adoption bar is high: this is a context-triggered
    scan, so even a positive result is shadow-score-only, never a
    same-day model change. Break-even for a single ank at 9.5x is
    1/9.5 = 10.53%; a tilt only matters if P(next side == d) clears
    that with margin AND improves on picks the model already makes
    (d is usually already boosted after a double).

No model or logged-pick change comes out of this script either way;
Thursday 2026-12-31 logged picks (open 2,1,9 / close 1,2,4) stand.
"""
import csv
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import predictor as P

DATA = Path(__file__).parent / "data" / "kalyan.csv"
BREAK_EVEN = 1 / 9.5


def load():
    """[(date, open_ank, close_ank, raw_row)] valid draws, sequence order."""
    rows = []
    for r in csv.DictReader(open(DATA)):
        j = r["jodi"].zfill(2)
        if (len(j) == 2 and j.isdigit()
                and r["open"].isdigit() and len(r["open"]) == 3
                and r["close"].isdigit() and len(r["close"]) == 3):
            rows.append((r["date"], int(j[0]), int(j[1]), r))
    return rows


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def z_vs_expected(k, probs):
    """z of observed count vs sum of per-event independence probs."""
    mu = sum(probs)
    var = sum(p * (1 - p) for p in probs)
    return (k - mu) / math.sqrt(var) if var > 0 else 0.0, mu


def z_two_prop(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return (p1 - p2) / se if se > 0 else 0.0


def fmt(label, k, n, probs=None, ctrl=None):
    lo, hi = wilson(k, n)
    s = f"{label}: {k}/{n} = {k/n:.2%} (95% CI {lo:.2%}-{hi:.2%})"
    if probs is not None:
        z, mu = z_vs_expected(k, probs)
        s += f" | indep. expected {mu/n:.2%} ({mu:.1f}), z={z:+.2f}"
    if ctrl is not None:
        ck, cn = ctrl
        s += (f" | control {ck}/{cn} = {ck/cn:.2%}, "
              f"diff {k/n - ck/cn:+.2%}pp, z={z_two_prop(k, n, ck, cn):+.2f}")
    print(s)
    return k, n


def main():
    rows = load()
    n = len(rows)
    print(f"{n} valid draws, {rows[0][0]}..{rows[-1][0]}; "
          f"last draw {rows[-1][0]} open {rows[-1][1]} close {rows[-1][2]}")
    po = Counter(o for _, o, _, _ in rows)
    pc = Counter(c for _, _, c, _ in rows)
    po = {d: po[d] / n for d in range(10)}
    pc = {d: pc[d] / n for d in range(10)}
    p_double_indep = sum(po[d] * pc[d] for d in range(10))
    print(f"marginals: open {['%.2f%%' % (100*po[d]) for d in range(10)]}")
    print(f"           close {['%.2f%%' % (100*pc[d]) for d in range(10)]}")
    print(f"independence double rate {p_double_indep:.2%}; "
          f"break-even single ank at 9.5x = {BREAK_EVEN:.2%}")

    # Transitions t -> t+1, split by double at t.
    dbl = [i for i in range(n - 1) if rows[i][1] == rows[i][2]]
    nond = [i for i in range(n - 1) if rows[i][1] != rows[i][2]]
    print(f"\ntransitions: {len(dbl)} after double, {len(nond)} after non-double "
          f"(double rate {len(dbl)/(n-1):.2%} of draws with a successor)")

    def ctrl_counts(side_next, side_prev):
        # side: 1=open, 2=close in row tuple
        k = sum(1 for i in nond if rows[i + 1][side_next] == rows[i][side_prev])
        return k, len(nond)

    print("\n== Primary endpoints (all history) ==")
    # P1 next open == d
    k = sum(1 for i in dbl if rows[i + 1][1] == rows[i][1])
    fmt("P1 next open == d | double", k, len(dbl),
        probs=[po[rows[i][1]] for i in dbl], ctrl=ctrl_counts(1, 1))
    print(f"   (control detail: next open == prev close after non-double: "
          f"{ctrl_counts(1, 2)[0]}/{len(nond)} = "
          f"{ctrl_counts(1, 2)[0]/len(nond):.2%})")
    # P2 next close == d
    k = sum(1 for i in dbl if rows[i + 1][2] == rows[i][2])
    fmt("P2 next close == d | double", k, len(dbl),
        probs=[pc[rows[i][2]] for i in dbl], ctrl=ctrl_counts(2, 2))
    print(f"   (control detail: next close == prev open after non-double: "
          f"{ctrl_counts(2, 1)[0]}/{len(nond)} = "
          f"{ctrl_counts(2, 1)[0]/len(nond):.2%})")
    # P3 next draw double
    k = sum(1 for i in dbl if rows[i + 1][1] == rows[i + 1][2])
    kn = sum(1 for i in nond if rows[i + 1][1] == rows[i + 1][2])
    fmt("P3 next draw double | double", k, len(dbl),
        probs=[p_double_indep] * len(dbl), ctrl=(kn, len(nond)))
    # P4 lag-2 open repeat stratified (t -> t+2)
    dbl2 = [i for i in range(n - 2) if rows[i][1] == rows[i][2]]
    nond2 = [i for i in range(n - 2) if rows[i][1] != rows[i][2]]
    k = sum(1 for i in dbl2 if rows[i + 2][1] == rows[i][1])
    kn = sum(1 for i in nond2 if rows[i + 2][1] == rows[i][1])
    fmt("P4 open t+2 == open t | double at t", k, len(dbl2),
        probs=[po[rows[i][1]] for i in dbl2], ctrl=(kn, len(nond2)))

    print("\n== Secondary (descriptive) ==")
    k = sum(1 for i in dbl if rows[i + 1][1] == rows[i][1]
            or rows[i + 1][2] == rows[i][1])
    fmt("either side == d next day", k, len(dbl),
        probs=[1 - (1 - po[rows[i][1]]) * (1 - pc[rows[i][1]]) for i in dbl])
    k = sum(1 for i in dbl if rows[i + 1][1] == rows[i][1]
            and rows[i + 1][2] == rows[i][1])
    fmt("both sides == d (exact dd repeat)", k, len(dbl),
        probs=[po[rows[i][1]] * pc[rows[i][1]] for i in dbl])
    kn = sum(1 for i in nond if rows[i + 1][1] == rows[i][1]
             and rows[i + 1][2] == rows[i][2])
    print(f"   control exact jodi repeat after non-double: "
          f"{kn}/{len(nond)} = {kn/len(nond):.2%}")
    for side, name, marg in ((1, "open", po), (2, "close", pc)):
        k = sum(1 for i in dbl if rows[i + 1][side] == (rows[i][1] + 5) % 10)
        fmt(f"next {name} == cut(d)", k, len(dbl),
            probs=[marg[(rows[i][1] + 5) % 10] for i in dbl])
    k = sum(1 for i in dbl2 if rows[i + 2][2] == rows[i][2])
    kn = sum(1 for i in nond2 if rows[i + 2][2] == rows[i][2])
    fmt("close t+2 == close t | double at t", k, len(dbl2),
        probs=[pc[rows[i][2]] for i in dbl2], ctrl=(kn, len(nond2)))
    # Lag-1 same-side repeats stratified (the model's existing boosts).
    for side, name in ((1, "open"), (2, "close")):
        k = sum(1 for i in dbl if rows[i + 1][side] == rows[i][side])
        kn = sum(1 for i in nond if rows[i + 1][side] == rows[i][side])
        print(f"lag-1 {name} repeat: after double {k/len(dbl):.2%} vs "
              f"after non-double {kn/len(nond):.2%} "
              f"(z={z_two_prop(k, len(dbl), kn, len(nond)):+.2f})")

    print("\n== Era blocks (by target draw position) ==")
    # Target index j = i+1 ranges 1..n-1. Blocks from the end.
    bounds = [("last302", n - 302, n), ("prior302", n - 604, n - 302),
              ("prior604", n - 1208, n - 604), ("older", 1, n - 1208)]
    for label, lo_i, hi_i in bounds:
        bd = [i for i in dbl if lo_i <= i + 1 < hi_i]
        bn = [i for i in nond if lo_i <= i + 1 < hi_i]
        if not bd:
            continue
        def rate(idxs, fn):
            return (sum(1 for i in idxs if fn(i)) / len(idxs)) if idxs else float("nan")
        print(f"{label} ({rows[lo_i][0]}..{rows[hi_i-1][0]}): "
              f"after-double n={len(bd)}, after-non-double n={len(bn)}")
        print(f"   next open==d {rate(bd, lambda i: rows[i+1][1]==rows[i][1]):.2%} "
              f"(ctrl open repeat {rate(bn, lambda i: rows[i+1][1]==rows[i][1]):.2%}) | "
              f"next close==d {rate(bd, lambda i: rows[i+1][2]==rows[i][2]):.2%} "
              f"(ctrl close repeat {rate(bn, lambda i: rows[i+1][2]==rows[i][2]):.2%}) | "
              f"next double {rate(bd, lambda i: rows[i+1][1]==rows[i+1][2]):.2%} "
              f"(ctrl {rate(bn, lambda i: rows[i+1][1]==rows[i+1][2]):.2%})")
        bd2 = [i for i in dbl2 if lo_i <= i + 2 < hi_i]
        bn2 = [i for i in nond2 if lo_i <= i + 2 < hi_i]
        if bd2 and bn2:
            print(f"   lag-2 open repeat after double "
                  f"{rate(bd2, lambda i: rows[i+2][1]==rows[i][1]):.2%} (n={len(bd2)}) "
                  f"vs after non-double "
                  f"{rate(bn2, lambda i: rows[i+2][1]==rows[i][1]):.2%} (n={len(bn2)})")

    print("\n== Per-digit (after double dd; small n, descriptive only) ==")
    for d in range(10):
        idx = [i for i in dbl if rows[i][1] == d]
        if not idx:
            continue
        ko = sum(1 for i in idx if rows[i + 1][1] == d)
        kc = sum(1 for i in idx if rows[i + 1][2] == d)
        print(f"  {d}{d}: n={len(idx):3d}  next open=={d} {ko} ({ko/len(idx):.1%}, "
              f"marginal {po[d]:.1%})  next close=={d} {kc} ({kc/len(idx):.1%}, "
              f"marginal {pc[d]:.1%})")

    print("\n== Walk-forward candidate tilts (last 1,208 targets) ==")
    raw = [r for _, _, _, r in rows]
    variants = ["base", "open_boost", "close_boost", "both_boost",
                "open_penalty", "close_penalty", "both_penalty"]
    # scores[variant] = dict overall + after-double subset
    scores = {v: {"n": 0, "o3": 0, "c3": 0, "oll": 0.0, "cll": 0.0,
                  "dn": 0, "do3": 0, "dc3": 0, "doll": 0.0, "dcll": 0.0}
              for v in variants}
    d_in_top3 = {"open": 0, "close": 0, "n": 0}
    d_rank = {"open": Counter(), "close": Counter()}
    for j in range(n - 1208, n):
        hist = raw[:j]
        ens = P.ensemble(hist)
        to, tc = rows[j][1], rows[j][2]
        after_dbl = rows[j - 1][1] == rows[j - 1][2]
        d = rows[j - 1][1]
        if after_dbl:
            d_in_top3["n"] += 1
            for side in ("open", "close"):
                ranking = sorted(ens[side], key=lambda x: -ens[side][x])
                d_rank[side][ranking.index(d) + 1] += 1
                d_in_top3[side] += d in ranking[:3]
        for v in variants:
            dist = {side: dict(ens[side]) for side in ("open", "close")}
            if after_dbl and v != "base":
                factor = 1.15 if "boost" in v else 0.85
                sides = ("open", "close") if v.startswith("both") else \
                    ("open",) if v.startswith("open") else ("close",)
                for side in sides:
                    dist[side][d] *= factor
                    s = sum(dist[side].values())
                    dist[side] = {x: p / s for x, p in dist[side].items()}
            sc = scores[v]
            sc["n"] += 1
            sc["o3"] += to in P.top_k(dist["open"], 3)
            sc["c3"] += tc in P.top_k(dist["close"], 3)
            sc["oll"] += -math.log(max(dist["open"][to], 1e-12))
            sc["cll"] += -math.log(max(dist["close"][tc], 1e-12))
            if after_dbl:
                sc["dn"] += 1
                sc["do3"] += to in P.top_k(dist["open"], 3)
                sc["dc3"] += tc in P.top_k(dist["close"], 3)
                sc["doll"] += -math.log(max(dist["open"][to], 1e-12))
                sc["dcll"] += -math.log(max(dist["close"][tc], 1e-12))
    print(f"after-double targets in window: {scores['base']['dn']}; "
          f"d already in base top-3: open {d_in_top3['open']}/{d_in_top3['n']} "
          f"({d_in_top3['open']/d_in_top3['n']:.1%}), close "
          f"{d_in_top3['close']}/{d_in_top3['n']} "
          f"({d_in_top3['close']/d_in_top3['n']:.1%})")
    print(f"d base rank distribution open: "
          f"{dict(sorted(d_rank['open'].items()))}")
    print(f"d base rank distribution close: "
          f"{dict(sorted(d_rank['close'].items()))}")
    for v in variants:
        sc = scores[v]
        print(f"{v:14s} overall open@3 {sc['o3']/sc['n']:.2%} "
              f"close@3 {sc['c3']/sc['n']:.2%} "
              f"oll {sc['oll']/sc['n']:.4f} cll {sc['cll']/sc['n']:.4f} | "
              f"after-double open@3 {sc['do3']/sc['dn']:.2%} "
              f"close@3 {sc['dc3']/sc['dn']:.2%} "
              f"oll {sc['doll']/sc['dn']:.4f} cll {sc['dcll']/sc['dn']:.4f}")

    # Tomorrow's specific case: ensemble now, d=1 rank/probability.
    ens = P.ensemble(raw)
    print("\n== Current ensemble for next draw (after 2026-12-30 double 11) ==")
    for side in ("open", "close"):
        ranking = sorted(ens[side], key=lambda x: -ens[side][x])
        print(f"{side}: " + ", ".join(
            f"{x} {ens[side][x]:.2%}" for x in ranking[:5])
            + f" | d=1 rank {ranking.index(1)+1}, p={ens[side][1]:.2%}")


if __name__ == "__main__":
    main()
