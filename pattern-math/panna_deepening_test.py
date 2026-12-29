#!/usr/bin/env python3
"""Panna deepening -- workstream 5, 2026-12-29.

Three questions on top of the joint model (type prior x digit taste,
tilted so ank totals = ensemble ank probs; joint-panna-ank-model-
2026-12-25.md) and the close-given-open overlap tilt
(close-given-open-test-2026-12-27.md):

(a) Within type x ank cells (SP: 12 pannas/ank, DP: 9/ank, TP: 1/ank),
    are pannas uniform after digit taste, or are salient pannas
    (123, 678, sequences, double patterns, ...) systematically off?
    Conditioning on the observed cell counts removes type-mix and ank
    effects; only the within-cell split is tested. Era splits, a
    conditional chi-square with parametric-bootstrap null, split-half
    residual stability, and out-of-sample (taste fit before block)
    O/E for the last-1,208 blocks.

(b) Sangam / half-sangam / panna / ank / jodi pricing under the joint
    model: model probability of the best pick of each bet type vs
    break-even at the quoted payout ranges, EV per unit stake,
    type-average (random pick) EV, fit-window and TP-avoidance
    sensitivity, and realised walk-forward ROI over the last 1,208
    draws (with expected hits, so variance is visible).

(c) Close-given-open overlap tilt refinement: strength grid
    (factor**lambda), k>=2-only variant, and exact-panna exclusion
    (hard and soft multipliers, fixed and trailing-window estimated).
    Walk-forward last 1,208 (last302/prior302/prior604), refit every
    30 draws, ensemble every draw, target open panna used (known
    before the close). Metrics: close panna log-loss, top-10 rate,
    close ank@3. Question: does any strength improve top-10 AND
    log-loss in the recent block?

Payouts (gross multipliers, Akshay 2026-12-21): ank 9.5x, jodi 95x,
SP 140-160x, DP 280-320x, TP 700-1000x, half sangam 1000-1400x,
full sangam 10000-15000x. EV/unit = p * payout - 1.
"""
import collections
import math
import numpy as np

import panna_backtest as PB
import predictor as P
from joint_model_test import joint_probs
from close_given_open_test import factors, OVERLAP, CANDS, CANK, CTYPE

SIDES = ("open", "close")


# ---------------------------------------------------------------- (a)
def taste(hist, side):
    dc = collections.Counter(ch for r in hist for ch in r[side])
    tot = sum(dc.values())
    return {d: (dc[d] + 100) / (tot + 1000) for d in "0123456789"}


def cell_expected(rows, side, taste_d):
    """Expected count per panna conditional on observed type x ank
    cell counts in `rows`, split within cell by taste product."""
    cells = collections.defaultdict(list)
    for p in CANDS:
        cells[(CTYPE[p], CANK[p])].append(p)
    obs_cell = collections.Counter(
        (CTYPE[PB.norm(r[side])], CANK[PB.norm(r[side])]) for r in rows)
    exp = {}
    for cell, ps in cells.items():
        w = {p: math.prod(taste_d[ch] * 10 for ch in p) for p in ps}
        s = sum(w.values())
        for p in ps:
            exp[p] = obs_cell.get(cell, 0) * w[p] / s
    obs = collections.Counter(PB.norm(r[side]) for r in rows)
    return obs, exp


def salient_sets():
    seq10 = {PB.norm("".join(str((d + i) % 10) for i in range(3)))
             for d in range(10)}
    straight = {"012", "123", "234", "345", "456", "567", "678", "789"}
    ap3 = {PB.norm(f"{a}{a+d}{a+2*d}") for a in range(10)
           for d in range(1, 5) if a + 2 * d <= 9}
    sp = [p for p in CANDS if CTYPE[p] == "SP"]
    dp = [p for p in CANDS if CTYPE[p] == "DP"]

    def pair_single(p):
        c = collections.Counter(p)
        pair = [d for d, n in c.items() if n == 2][0]
        single = [d for d, n in c.items() if n == 1][0]
        return int(pair), int(single)

    return {
        "123": {"123"}, "678": {"678"}, "134 (143)": {"134"},
        "018 (108)": {"018"},
        "sequences mod10 (10)": seq10,
        "straight seq 012-789 (8)": straight,
        "SP arithmetic prog": {p for p in ap3 if CTYPE[p] == "SP"},
        "SP cut-pair (x,x+5)": {p for p in sp
                                if any(str((int(d) + 5) % 10) in p
                                       for d in p)},
        "contains 0": {p for p in CANDS if "0" in p and CTYPE[p] != "TP"},
        "contains 7": {p for p in CANDS if "7" in p and CTYPE[p] != "TP"},
        "contains 9": {p for p in CANDS if "9" in p and CTYPE[p] != "TP"},
        "DP single=pair+-1": {p for p in dp
                              if abs(pair_single(p)[0]
                                     - pair_single(p)[1]) == 1},
        "DP single=cut(pair)": {p for p in dp
                                if pair_single(p)[1]
                                == (pair_single(p)[0] + 5) % 10},
        "DP pair in {7,9,1}": {p for p in dp if pair_single(p)[0]
                               in (7, 9, 1)},
        "DP pair in {0,4,8}": {p for p in dp if pair_single(p)[0]
                               in (0, 4, 8)},
        "DP contains 0": {p for p in dp if "0" in p},
        "SP 3odd": {p for p in sp if sum(int(d) % 2 for d in p) == 3},
        "SP 2odd1even": {p for p in sp if sum(int(d) % 2 for d in p) == 2},
        "SP 1odd2even": {p for p in sp if sum(int(d) % 2 for d in p) == 1},
        "SP 3even": {p for p in sp if sum(int(d) % 2 for d in p) == 0},
        "DP pair-odd single-odd": {p for p in dp
                                   if pair_single(p)[0] % 2
                                   and pair_single(p)[1] % 2},
        "DP pair-even single-even": {p for p in dp
                                     if not pair_single(p)[0] % 2
                                     and not pair_single(p)[1] % 2},
    }


def oe_line(label, rows_by_side, taste_by_side, sets):
    """Pooled O/E per salient set; rows/taste dicts keyed by side."""
    oe = {}
    for side in SIDES:
        obs, exp = cell_expected(rows_by_side[side], side,
                                 taste_by_side[side])
        oe[side] = (obs, exp)
    print(f"  [{label}] n/side={len(rows_by_side['open'])}")
    for name, ps in sets.items():
        o = sum(oe[s][0].get(p, 0) for s in SIDES for p in ps)
        e = sum(oe[s][1][p] for s in SIDES for p in ps)
        z = (o - e) / math.sqrt(e) if e > 0 else float("nan")
        per = " ".join(
            f"{s[:2]} {sum(oe[s][0].get(p,0) for p in ps)}/"
            f"{sum(oe[s][1][p] for p in ps):.0f}" for s in SIDES)
        print(f"    {name:26s} O {o:5d} E {e:7.1f} ratio {o/e:.3f} "
              f"z {z:+.2f}  ({per})")


def chi2_bootstrap(data, rows, label, sims=2000, seed=7):
    """Within-cell chi-square (SP+DP cells) vs conditional null:
    cell counts fixed, pannas drawn by taste shares."""
    rng = np.random.default_rng(seed)
    for side in SIDES:
        t = taste(data, side)
        obs, exp = cell_expected(rows, side, t)
        cells = collections.defaultdict(list)
        for p in CANDS:
            if CTYPE[p] != "TP":
                cells[(CTYPE[p], CANK[p])].append(p)
        stat, df = 0.0, 0
        cell_data = []
        for cell, ps in cells.items():
            n = sum(obs.get(p, 0) for p in ps)
            if n == 0:
                continue
            shares = np.array([exp[p] / n for p in ps])
            stat += sum((obs.get(p, 0) - exp[p]) ** 2 / exp[p]
                        for p in ps if exp[p] > 0)
            df += len(ps) - 1
            cell_data.append((n, shares))
        ge = 0
        for _ in range(sims):
            s = 0.0
            for n, shares in cell_data:
                cnt = rng.multinomial(n, shares)
                e = n * shares
                s += float(((cnt - e) ** 2 / e).sum())
            ge += s >= stat
        print(f"  chi2 {label} {side}: stat {stat:.0f} df {df} "
              f"bootstrap p {ge/sims:.3f}")

def part_a(data):
    print("== (a) within type x ank uniformity after taste ==")
    n = len(data)
    sets = salient_sets()
    full_taste = {s: taste(data, s) for s in SIDES}
    # Descriptive, taste fit on full history (in-sample taste).
    oe_line("all history, full-history taste",
            {s: data for s in SIDES}, full_taste, sets)
    # Era split, descriptive taste (same full-history taste).
    for label, rows in (("earlier (pre last1208)", data[:-1208]),
                        ("prior604", data[-1208:-604]),
                        ("prior302", data[-604:-302]),
                        ("last302", data[-302:])):
        oe_line(label, {s: rows for s in SIDES}, full_taste, sets)
    # Out-of-sample: taste fit strictly before each last-1208 block.
    print("  -- out-of-sample taste (fit before block) --")
    for label, s0, e0 in (("prior604 OOS", n - 1208, n - 604),
                          ("prior302 OOS", n - 604, n - 302),
                          ("last302 OOS", n - 302, n),
                          ("last1208 OOS-expanding-ish", n - 1208, n)):
        tb = {s: taste(data[:s0], s) for s in SIDES}
        oe_line(label, {s: data[s0:e0] for s in SIDES}, tb, sets)
    chi2_bootstrap(data, data, "all")
    chi2_bootstrap(data, data[-1208:], "last1208")
    chi2_bootstrap(data, data[-302:], "last302")
    # Split-half residual stability (SP+DP pannas, pooled sides).
    half = n // 2
    res = []
    for rows in (data[:half], data[half:]):
        agg = {}
        for side in SIDES:
            obs, exp = cell_expected(rows, side, full_taste[side])
            for p in CANDS:
                if CTYPE[p] == "TP":
                    continue
                o, e = agg.get(p, (0, 0.0))
                agg[p] = (o + obs.get(p, 0), e + exp[p])
        res.append({p: math.log((o + 0.5) / (e + 0.5))
                    for p, (o, e) in agg.items()})
    ps = sorted(res[0])
    x = [res[0][p] for p in ps]
    y = [res[1][p] for p in ps]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    corr = (sum((a - mx) * (b - my) for a, b in zip(x, y))
            / math.sqrt(sum((a - mx) ** 2 for a in x)
                        * sum((b - my) ** 2 for b in y)))
    print(f"  split-half within-cell residual corr (210 pannas): "
          f"r {corr:+.3f} (null sd ~{1/math.sqrt(len(ps)):.3f})")
    # Individual extremes, pooled, full history.
    agg = {}
    for side in SIDES:
        obs, exp = cell_expected(data, side, full_taste[side])
        for p in CANDS:
            o, e = agg.get(p, (0, 0.0))
            agg[p] = (o + obs.get(p, 0), e + exp[p])
    ranked = sorted(((o - e) / math.sqrt(e), p, o, e)
                    for p, (o, e) in agg.items() if e >= 10)
    print("  most suppressed pannas (z, panna, O, E):",
          [(round(z, 2), p, o, round(e, 1)) for z, p, o, e in ranked[:8]])
    print("  most elevated pannas:",
          [(round(z, 2), p, o, round(e, 1)) for z, p, o, e in ranked[-8:]])
    print("  DP-cut + all-odd SP by 604-draw blocks (pooled O/E):")
    for s0 in range(0, n, 604):
        rows = data[s0:s0 + 604]
        line = f"    {rows[0]['date']}..{rows[-1]['date']} n={len(rows)}"
        for name in ("DP single=cut(pair)", "SP 3odd", "SP 3even"):
            ps = sets[name]
            o = e = 0.0
            for side in SIDES:
                obs, exp = cell_expected(rows, side, full_taste[side])
                o += sum(obs.get(p, 0) for p in ps)
                e += sum(exp[p] for p in ps)
            line += f" | {name} {o:.0f}/{e:.0f}={o/e:.2f}"
        print(line)
    tp = {p: agg[p] for p in CANDS if CTYPE[p] == "TP"}
    print("  TP counts pooled (cell-conditioned E is degenerate, "
          "1 panna/cell):", {p: o for p, (o, e) in sorted(tp.items())})


# ------------------------------------------------- walk-forward store
def walk_forward_store(data):
    """One pass over last 1,208: joint open/close dists, ensemble,
    overlap factors, trailing exact factor. Refit every 30."""
    n = len(data)
    start = n - 1208
    recs = []
    panna_probs, fac, f_trail = None, None, None
    for i in range(start, n):
        if panna_probs is None or (i - start) % 30 == 0:
            hist = data[:i]
            panna_probs = {s: PB.model_probs(hist, s) for s in SIDES}
            fac = factors(hist, panna_probs["close"])[0]
            # Trailing-1000 exact-repeat factor vs base expectation.
            trail = hist[-1000:]
            c = sum(1 for r in trail
                    if PB.norm(r["open"]) == PB.norm(r["close"]))
            e = sum(panna_probs["close"][PB.norm(r["open"])]
                    for r in trail)
            f_trail = min(1.0, max(0.02, (c + 0.5) / (e + 0.5)))
            cand = {}
            sets = salient_sets()
            for side in SIDES:
                obs, exp = cell_expected(hist, side, taste(hist, side))
                cand[side] = {}
                for name in ("SP 3odd", "DP single=cut(pair)"):
                    ps = sets[name]
                    o = sum(obs.get(p, 0) for p in ps)
                    ee = sum(exp[p] for p in ps)
                    cand[side][name] = {
                        a: (o + a * ee / len(hist))
                        / (ee + a * ee / len(hist))
                        for a in (200, 1000)}
        ens = P.ensemble(data[:i])
        joint = {s: joint_probs(panna_probs[s], ens[s]) for s in SIDES}
        recs.append(dict(i=i, date=data[i]["date"], joint=joint, ens=ens,
                         facA=dict(fac["A"]), f_trail=f_trail, cand=cand,
                         open_p=PB.norm(data[i]["open"]),
                         close_p=PB.norm(data[i]["close"])))
    return recs


# ---------------------------------------------------------------- (b)
PAYOUTS = {  # (low, mid, high) gross multipliers
    "ank": (9.5, 9.5, 9.5), "jodi": (90, 95, 95),
    "SP": (140, 150, 160), "DP": (280, 300, 320),
    "TP": (700, 850, 1000), "half": (1000, 1200, 1400),
    "full": (10000, 12500, 15000),
}


def ev(p, payout):
    return p * payout - 1


def best_picks(joint, ens, facA=None):
    """Best pick + model prob per bet type under independence
    (facA optionally tilts close given the open panna, full sangam)."""
    out = {}
    for side in SIDES:
        for t in ("SP", "DP", "TP"):
            p = max((q for q in CANDS if CTYPE[q] == t),
                    key=lambda q: joint[side][q])
            out[f"{t} {side}"] = (p, joint[side][p])
        a = max(ens[side], key=ens[side].get)
        out[f"ank {side}"] = (str(a), ens[side][a])
    jo = max(((o, c) for o in range(10) for c in range(10)),
             key=lambda oc: ens["open"][oc[0]] * ens["close"][oc[1]])
    out["jodi"] = (f"{jo[0]}{jo[1]}",
                   ens["open"][jo[0]] * ens["close"][jo[1]])
    # Half sangam: open panna + close ank; close panna + open ank.
    op = max(CANDS, key=lambda q: joint["open"][q])
    ca = max(ens["close"], key=ens["close"].get)
    out["half open-panna+close-ank"] = (
        f"{op}+{ca}", joint["open"][op] * ens["close"][ca])
    cp = max(CANDS, key=lambda q: joint["close"][q])
    oa = max(ens["open"], key=ens["open"].get)
    out["half close-panna+open-ank"] = (
        f"{cp}+{oa}", joint["close"][cp] * ens["open"][oa])
    # Full sangam, independent and overlap-tilted.
    bp = max(CANDS, key=lambda q: joint["open"][q])
    bq = max(CANDS, key=lambda q: joint["close"][q])
    out["full sangam (indep)"] = (f"{bp}-{bq}",
                                  joint["open"][bp] * joint["close"][bq])
    if facA:
        bp, bq, bv = None, None, -1
        for p in CANDS:
            denom = sum(joint["close"][q] * facA[OVERLAP[(p, q)]]
                        for q in CANDS)
            for q in CANDS:
                v = (joint["open"][p] * joint["close"][q]
                     * facA[OVERLAP[(p, q)]] / denom)
                if v > bv:
                    bp, bq, bv = p, q, v
        out["full sangam (overlap-tilted)"] = (f"{bp}-{bq}", bv)
    return out


def part_b(data, recs):
    print("== (b) sangam/panna pricing under joint model ==")
    ens = P.ensemble(data)
    panna_probs = {s: PB.model_probs(data, s) for s in SIDES}
    joint = {s: joint_probs(panna_probs[s], ens[s]) for s in SIDES}
    facA = factors(data, panna_probs["close"])[0]["A"]
    print(f"  next-draw ensemble open { {k: round(v,4) for k,v in ens['open'].items()} }")
    print(f"  next-draw ensemble close { {k: round(v,4) for k,v in ens['close'].items()} }")
    picks = best_picks(joint, ens, facA)
    key_of = {"ank": "ank", "jodi": "jodi", "SP": "SP", "DP": "DP",
              "TP": "TP", "half": "half", "full": "full"}
    for name, (pick, p) in picks.items():
        lo, mid, hi = PAYOUTS[key_of[name.split()[0]]]
        print(f"  {name:32s} best {pick:10s} p {p:.5%} "
              f"break-even payout {1/p:,.0f}x | EV/unit "
              f"@{lo:g}x {ev(p,lo):+.3f} @{mid:g}x {ev(p,mid):+.3f} "
              f"@{hi:g}x {ev(p,hi):+.3f}")
    # Type-average (random pick of that type) and top-10 basket.
    for side in SIDES:
        for t in ("SP", "DP", "TP"):
            ps = sorted((joint[side][q] for q in CANDS
                         if CTYPE[q] == t), reverse=True)
            lo, mid, hi = PAYOUTS[t]
            print(f"  {t} {side}: mean p {sum(ps)/len(ps):.5%} "
                  f"EV@mid {ev(sum(ps)/len(ps), mid):+.3f} | "
                  f"top10 avg p {sum(ps[:10])/10:.5%} "
                  f"EV@mid {ev(sum(ps[:10])/10, mid):+.3f} "
                  f"EV@high {ev(sum(ps[:10])/10, hi):+.3f} | "
                  f"total type mass {sum(ps):.3%}")
    for side in SIDES:
        ps = sorted(joint[side].values(), reverse=True)
        print(f"  top-10 panna basket {side}: avg p {sum(ps[:10])/10:.5%}")
    # Fit-window sensitivity of best-pick probs (ensemble fixed).
    print("  fit-window sensitivity (panna model fit window, "
          "ensemble current):")
    for label, hist in (("all", data), ("last1208", data[-1208:]),
                        ("last302", data[-302:])):
        pp = {s: PB.model_probs(hist, s) for s in SIDES}
        jj = {s: joint_probs(pp[s], ens[s]) for s in SIDES}
        pk = best_picks(jj, ens)
        print(f"    {label:9s} " + " | ".join(
            f"{k} {pk[k][0]} p {pk[k][1]:.5%}" for k in
            ("SP open", "SP close", "DP open", "DP close", "TP open",
             "TP close", "half open-panna+close-ank",
             "full sangam (indep)")))
    # TP sensitivity: rescale TP mass to alternative type rates.
    print("  TP sensitivity (best TP panna, taste split kept):")
    for side in SIDES:
        base_tp = {q: joint[side][q] for q in CANDS if CTYPE[q] == "TP"}
        mass = sum(base_tp.values())
        best = max(base_tp, key=base_tp.get)
        share = base_tp[best] / mass
        obs = {}
        for label, rows in (("all", data), ("last1208", data[-1208:]),
                            ("last604", data[-604:]),
                            ("last302", data[-302:])):
            obs[label] = (sum(1 for r in rows
                              if CTYPE[PB.norm(r[side])] == "TP")
                          / len(rows))
        scen = [("model (shrunk prior)", mass),
                ("empirical all", obs["all"]),
                ("empirical last1208", obs["last1208"]),
                ("empirical last604", obs["last604"]),
                ("40-card mix 0.4%", 0.004),
                ("independent digits 1%", 0.01)]
        print(f"    {side} best TP {best} share-of-TP {share:.3f}; "
              f"observed TP rates " +
              " ".join(f"{k} {v:.3%}" for k, v in obs.items()))
        for label, m in scen:
            p = m * share
            print(f"      {label:24s} TP mass {m:.3%} best p {p:.5%} "
                  f"EV@700 {ev(p,700):+.3f} @850 {ev(p,850):+.3f} "
                  f"@1000 {ev(p,1000):+.3f}")
    # Realised walk-forward strategies, last 1,208, 1 unit/day.
    print("  realised walk-forward last1208 (1 unit/day, mid payouts):")
    strat = collections.defaultdict(
        lambda: dict(hits=0.0, exp_hits=0.0, ret=0.0, exp_ret=0.0))
    for r in recs:
        for side, actual in (("open", r["open_p"]),
                             ("close", r["close_p"])):
            ranked = sorted(CANDS, key=lambda q: -r["joint"][side][q])
            top1 = ranked[0]
            s = strat[f"top1 panna {side}"]
            pay = PAYOUTS[CTYPE[top1]][1]
            s["hits"] += actual == top1
            s["exp_hits"] += r["joint"][side][top1]
            s["ret"] += pay if actual == top1 else 0
            s["exp_ret"] += r["joint"][side][top1] * pay
            s = strat[f"top10 basket {side}"]
            for q in ranked[:10]:
                pay = PAYOUTS[CTYPE[q]][1]
                s["hits"] += 0.1 * (actual == q)
                s["exp_hits"] += 0.1 * r["joint"][side][q]
                s["ret"] += 0.1 * pay if actual == q else 0
                s["exp_ret"] += 0.1 * r["joint"][side][q] * pay
            dp1 = max((q for q in CANDS if CTYPE[q] == "DP"),
                      key=lambda q: r["joint"][side][q])
            s = strat[f"best DP {side}"]
            s["hits"] += actual == dp1
            s["exp_hits"] += r["joint"][side][dp1]
            s["ret"] += 300 if actual == dp1 else 0
            s["exp_ret"] += r["joint"][side][dp1] * 300
            a1 = max(r["ens"][side], key=r["ens"][side].get)
            s = strat[f"best ank {side}"]
            s["hits"] += CANK[actual] == a1
            s["exp_hits"] += r["ens"][side][a1]
            s["ret"] += 9.5 if CANK[actual] == a1 else 0
            s["exp_ret"] += r["ens"][side][a1] * 9.5
        pk = best_picks(r["joint"], r["ens"])
        half_pick, half_p = pk["half open-panna+close-ank"]
        hp, ha = half_pick.split("+")
        hit = r["open_p"] == hp and CANK[r["close_p"]] == int(ha)
        s = strat["half sangam best"]
        s["hits"] += hit
        s["exp_hits"] += half_p
        s["ret"] += 1200 if hit else 0
        s["exp_ret"] += half_p * 1200
        full_pick, full_p = pk["full sangam (indep)"]
        fp, fq = full_pick.split("-")
        hit = r["open_p"] == fp and r["close_p"] == fq
        s = strat["full sangam best"]
        s["hits"] += hit
        s["exp_hits"] += full_p
        s["ret"] += 12500 if hit else 0
        s["exp_ret"] += full_p * 12500
        j_pick, j_p = pk["jodi"]
        hit = (CANK[r["open_p"]] == int(j_pick[0])
               and CANK[r["close_p"]] == int(j_pick[1]))
        s = strat["best jodi"]
        s["hits"] += hit
        s["exp_hits"] += j_p
        s["ret"] += 95 if hit else 0
        s["exp_ret"] += j_p * 95
    n = len(recs)
    for name, s in strat.items():
        print(f"    {name:22s} hits {s['hits']:.1f} "
              f"(model-expected {s['exp_hits']:.2f}) "
              f"realised ROI {s['ret']/n - 1:+.3f} "
              f"model EV {s['exp_ret']/n - 1:+.3f}")


# ---------------------------------------------------------------- (c)
def part_c(data, recs):
    print("== (c) close-given-open tilt refinement ==")
    # Exact-repeat history by era (grounds the exclusion variants).
    for label, rows in (("all", data), ("first1977", data[:1977]),
                        ("last2158", data[-2158:]),
                        ("last1208", data[-1208:]),
                        ("last302", data[-302:])):
        c = sum(1 for r in rows
                if PB.norm(r["open"]) == PB.norm(r["close"]))
        print(f"  exact open==close {label}: {c}/{len(rows)} "
              f"= {c/len(rows):.3%}")
    variants = {}
    for lam in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0):
        variants[f"overlap lam={lam}"] = (
            lambda r, q, lam=lam: r["facA"][OVERLAP[(r["open_p"], q)]]
            ** lam)
    variants["overlap k>=2 only lam=1"] = (
        lambda r, q: r["facA"][OVERLAP[(r["open_p"], q)]]
        if OVERLAP[(r["open_p"], q)] >= 2 else 1.0)
    variants["overlap k=3 only lam=1"] = (
        lambda r, q: r["facA"][3] if q == r["open_p"] else 1.0)
    for f in (0.0, 0.05, 0.1, 0.25, 0.5):
        variants[f"exact x{f}"] = (
            lambda r, q, f=f: f if q == r["open_p"] else 1.0)
    for f in (0.05, 0.1, 0.25):
        variants[f"overlap(k<3)+exact x{f}"] = (
            lambda r, q, f=f: f if q == r["open_p"] else
            r["facA"][OVERLAP[(r["open_p"], q)]])
    variants["exact x f_trail1000"] = (
        lambda r, q: r["f_trail"] if q == r["open_p"] else 1.0)
    variants["overlap(k<3)+exact x f_trail"] = (
        lambda r, q: r["f_trail"] if q == r["open_p"] else
        r["facA"][OVERLAP[(r["open_p"], q)]])
    n = len(recs)
    blocks = [("last302", recs[-302:]), ("prior302", recs[-604:-302]),
              ("prior604", recs[:-604]), ("last1208", recs)]
    print(f"  f_trail1000 range over walk-forward: "
          f"{min(r['f_trail'] for r in recs):.3f}-"
          f"{max(r['f_trail'] for r in recs):.3f}")
    print(f"  overlap factors at final refit: "
          f"{ {k: round(v,3) for k,v in recs[-1]['facA'].items()} }")
    results = {}
    for name, mult in [("base", None)] + list(variants.items()):
        results[name] = {}
        for label, blk in blocks:
            ll = top10 = ank3 = 0.0
            for r in blk:
                base = r["joint"]["close"]
                if mult is None:
                    dist = base
                else:
                    w = {q: base[q] * mult(r, q) for q in CANDS}
                    s = sum(w.values())
                    dist = {q: v / s for q, v in w.items()}
                actual = r["close_p"]
                ll += -math.log(max(dist[actual], 1e-300))
                ranked = sorted(CANDS, key=lambda q: -dist[q])
                top10 += actual in ranked[:10]
                mass = collections.Counter()
                for q, v in dist.items():
                    mass[CANK[q]] += v
                ank3 += CANK[actual] in [a for a, _ in
                                         mass.most_common(3)]
            m = len(blk)
            results[name][label] = (ll / m, top10 / m, ank3 / m)
    for name in results:
        cells = []
        for label, _ in blocks:
            ll, t10, a3 = results[name][label]
            cells.append(f"{label} ll {ll:.4f} t10 {t10:.3f} "
                         f"ank3 {a3:.3f}")
        print(f"  {name:36s} " + " | ".join(cells))
    # Candidate within-cell tilts from (a), both sides: factor for
    # all-odd SP / DP-cut pannas estimated from history only.
    sets = salient_sets()
    print("  candidate within-cell tilts (history-estimated, shrunk):")
    for side in SIDES:
        for name in ("SP 3odd", "DP single=cut(pair)"):
            for alpha in (200, 1000):
                cells = []
                for label, blk in blocks:
                    ll = t10 = bll = bt = 0.0
                    for r in blk:
                        base_d = r["joint"][side]
                        f = r["cand"][side][name][alpha]
                        w = {q: base_d[q] * (f if q in sets[name] else 1.0)
                             for q in CANDS}
                        ssum = sum(w.values())
                        actual = r["open_p"] if side == "open" \
                            else r["close_p"]
                        ll += -math.log(w[actual] / ssum)
                        bll += -math.log(base_d[actual])
                        ranked = sorted(CANDS, key=lambda q: -w[q])
                        branked = sorted(CANDS,
                                         key=lambda q: -base_d[q])
                        t10 += actual in ranked[:10]
                        bt += actual in branked[:10]
                    m = len(blk)
                    cells.append(f"{label} dll {(bll-ll)/m:+.4f} "
                                 f"dt10 {100*(t10-bt)/m:+.2f}pp")
                print(f"    {side} {name} alpha={alpha} "
                      f"f_final={recs[-1]['cand'][side][name][alpha]:.3f} "
                      + " | ".join(cells))
    # Exact-exclusion expected log-loss gain vs true exact rate q,
    # mean base mass on open panna m~0.0054, multiplier f.
    for f in (0.05, 0.1, 0.25):
        m = 0.0054
        gain0 = -math.log(1 - m + m * f)
        q_be = gain0 / (-math.log(f))  # E[dll] = gain0 + q*log(f)
        print(f"  exact x{f}: dll if q=0 {gain0:+.4f}, break-even "
              f"true exact rate q~{q_be:.3%} (0/2158 observed, "
              f"95% upper ~{3/2158:.3%})")
    base = results["base"]
    print("  deltas vs base (ll improvement +, top10 pp, ank3 pp):")
    for name in results:
        if name == "base":
            continue
        cells = []
        for label, _ in blocks:
            ll, t10, a3 = results[name][label]
            bll, bt, ba = base[label]
            cells.append(f"{label} dll {bll-ll:+.4f} "
                         f"dt10 {100*(t10-bt):+.2f} "
                         f"dank3 {100*(a3-ba):+.2f}")
        print(f"  {name:36s} " + " | ".join(cells))


if __name__ == "__main__":
    data = PB.load()
    print("draws", len(data), "through", data[-1]["date"])
    part_a(data)
    recs = walk_forward_store(data)
    part_b(data, recs)
    part_c(data, recs)
