#!/usr/bin/env python3
"""Regime detection module -- 2026-12-28 (Monday morning, before draw).

Queue item after close-given-open (2026-12-27); archive scoring needs
more captured days, so regime detection runs next. Two earlier modules
saw the same era flip (DP clustering present in older blocks, reversed
in the last 302), which raises the question this module answers: are
the effects the model relies on stable over time, drifting, or
switching on/off -- and is there a detectable change point?

Metrics are fixed from prior findings, not searched fresh:
  close DP rate, open DP rate, triple-panna rate (per panna),
  exact same panna open==close (same day), open ank repeat (lag-1),
  open ank 1 rate, close ank 1 rate, same-day digit overlap >= 2,
  close DP given open DP, close DP given previous close DP,
  consensus-digit hit on close (consensus days only).

For each binary series: (1) rate in 302-draw blocks from the end,
(2) last-302 vs all-prior rate, (3) single change-point scan --
split maximising the Bernoulli log-likelihood ratio, min segment 302
(100 for subset series) -- with a permutation null for the maximum
(200 shuffles, seed 1), so a "best split" is only claimed if it beats
what shuffled data produces. Sequence order is used throughout;
source date labels have known wrong-year weeks, so split dates are
approximate labels, not exact calendar claims.
"""
import collections
import csv
import datetime
import math
import random
from pathlib import Path

import panna_backtest as PB

DATA = Path(__file__).parent / "data" / "kalyan.csv"
PLANET = {"Mon": 2, "Tue": 9, "Wed": 5, "Thu": 3, "Fri": 6, "Sat": 8}


def load():
    rows = []
    for r in csv.DictReader(open(DATA)):
        if (r["open"] and r["close"] and len(r["open"]) == 3
                and len(r["close"]) == 3 and r["jodi"].isdigit()
                and len(r["jodi"]) == 2):
            rows.append(r)
    return rows


def typ(p):
    return {3: "SP", 2: "DP", 1: "TP"}[len(set(p))]


def norm(p):
    return "".join(sorted(p))


def overlap(a, b):
    return sum((collections.Counter(a) & collections.Counter(b)).values())


def series(rows):
    """name -> (list of 0/1, list of row indices, min segment)."""
    n = len(rows)
    out = {}

    def add(name, pairs, min_seg=302):
        out[name] = ([v for _, v in pairs], [i for i, _ in pairs], min_seg)

    add("close DP", [(i, typ(r["close"]) == "DP") for i, r in enumerate(rows)])
    add("open DP", [(i, typ(r["open"]) == "DP") for i, r in enumerate(rows)])
    add("triple panna (per panna)",
        [(i, typ(r[s]) == "TP") for i, r in enumerate(rows)
         for s in ("open", "close")], min_seg=604)
    add("exact same panna open==close",
        [(i, norm(r["open"]) == norm(r["close"])) for i, r in enumerate(rows)])
    add("open ank repeat lag-1",
        [(i, rows[i]["jodi"][0] == rows[i - 1]["jodi"][0])
         for i in range(1, n)])
    add("open ank 1", [(i, r["jodi"][0] == "1") for i, r in enumerate(rows)])
    add("close ank 1", [(i, r["jodi"][1] == "1") for i, r in enumerate(rows)])
    add("same-day overlap >=2",
        [(i, overlap(r["open"], r["close"]) >= 2) for i, r in enumerate(rows)])
    add("close DP | open DP",
        [(i, typ(r["close"]) == "DP") for i, r in enumerate(rows)
         if typ(r["open"]) == "DP"], min_seg=100)
    add("close DP | prev close DP",
        [(i, typ(rows[i]["close"]) == "DP") for i in range(1, n)
         if typ(rows[i - 1]["close"]) == "DP"], min_seg=100)
    cons = []
    for i, r in enumerate(rows):
        try:
            d = datetime.date.fromisoformat(r["date"])
        except ValueError:
            continue
        if r["day"] in PLANET and (d.day // 10 + d.day % 10) % 10 == PLANET[r["day"]]:
            cons.append((i, int(r["jodi"][1]) == PLANET[r["day"]]))
    add("consensus digit on close", cons, min_seg=100)
    return out


def bern_ll(k, n):
    if n == 0:
        return 0.0
    p = k / n
    ll = 0.0
    if k:
        ll += k * math.log(p)
    if n - k:
        ll += (n - k) * math.log(1 - p)
    return ll


def best_split(vals, min_seg):
    n = len(vals)
    total = sum(vals)
    base = bern_ll(total, n)
    best = (0.0, None)
    k = 0
    for s in range(1, n):
        k += vals[s - 1]
        if s < min_seg or n - s < min_seg:
            continue
        lr = 2 * (bern_ll(k, s) + bern_ll(total - k, n - s) - base)
        if lr > best[0]:
            best = (lr, s)
    return best


def perm_p(vals, min_seg, observed_lr, shuffles=200, seed=1):
    rng = random.Random(seed)
    vals = list(vals)
    hits = 0
    for _ in range(shuffles):
        rng.shuffle(vals)
        if best_split(vals, min_seg)[0] >= observed_lr:
            hits += 1
    return (hits + 1) / (shuffles + 1)


def main():
    rows = load()
    print(f"{len(rows)} valid draws, {rows[0]['date']} .. {rows[-1]['date']} "
          f"(sequence order; some source date labels are wrong-year)")
    for name, (vals, idx, min_seg) in series(rows).items():
        vals = [int(v) for v in vals]
        n, k = len(vals), sum(vals)
        last = vals[-302:] if min_seg >= 302 else vals[-100:]
        prior = vals[:-len(last)]
        lr, s = best_split(vals, min_seg)
        p = perm_p(vals, min_seg, lr)
        split_date = rows[idx[s]]["date"] if s is not None else "-"
        print(f"\n{name}: overall {k}/{n} = {100*k/n:.2f}% | "
              f"last{len(last)} {100*sum(last)/len(last):.2f}% vs prior "
              f"{100*sum(prior)/len(prior):.2f}%")
        if s is not None:
            print(f"  best split at series pos {s} (row ~{idx[s]}, "
                  f"label {split_date}): before {100*sum(vals[:s])/s:.2f}% "
                  f"-> after {100*sum(vals[s:])/(n-s):.2f}%, "
                  f"LR={lr:.1f}, permutation p={p:.3f}")
        # 302-blocks from the end (full-draw series only, for readability)
        if min_seg >= 302 and n == len(rows):
            blocks = []
            end = n
            while end > 0:
                start = max(0, end - 302)
                blocks.append(vals[start:end])
                end = start
            print("  302-blocks: " + " ".join(
                f"{100*sum(b)/len(b):.1f}" for b in blocks[::-1]))
    # Controls for the exact-same-panna series.
    same = [i for i, r in enumerate(rows)
            if norm(r["open"]) == norm(r["close"])]
    print(f"\nexact same panna occurrences: {len(same)}, last at row "
          f"{same[-1]} (label {rows[same[-1]]['date']}), "
          f"{len(rows)-1-same[-1]} draws since")
    for label, pairs in [
            ("open == prev open", [(i, norm(rows[i]["open"]) ==
                                    norm(rows[i-1]["open"]))
                                   for i in range(1, len(rows))]),
            ("close == prev close", [(i, norm(rows[i]["close"]) ==
                                      norm(rows[i-1]["close"]))
                                     for i in range(1, len(rows))]),
            ("close == prev open", [(i, norm(rows[i]["close"]) ==
                                     norm(rows[i-1]["open"]))
                                    for i in range(1, len(rows))])]:
        recent = [v for i, v in pairs if i > same[-1]]
        print(f"  control {label}: {sum(recent)} in the same "
              f"{len(recent)} draws since")
    # Does a regime-aware refit window help the panna model? Walk-forward
    # panna log-loss / top-10 with all history vs trailing windows vs
    # post-split history (row 2201, the close-DP split found above).
    def wf(side, start, end, window):
        ll = hit10 = cnt = 0
        probs = None
        for i in range(start, end):
            if probs is None or (i - start) % 30 == 0:
                if window == "all":
                    hist = rows[:i]
                elif isinstance(window, int):
                    hist = rows[max(0, i - window):i]
                else:
                    hist = rows[2201:i]
                probs = PB.model_probs(hist, side)
            actual = PB.norm(rows[i][side])
            ll -= math.log(probs[actual])
            cnt += 1
            hit10 += actual in sorted(probs, key=probs.get, reverse=True)[:10]
        return round(ll / cnt, 4), round(100 * hit10 / cnt, 1)

    n = len(rows)
    print("\nwindowed panna-model refit (log-loss, top-10%):")
    for label, s, e in [("last302", n - 302, n), ("prior302", n - 604, n - 302),
                        ("prior604", n - 1208, n - 604)]:
        for side in ("open", "close"):
            print(f"  {label} {side}: " + str(
                {w: wf(side, s, e, w) for w in ("all", 1208, 604, "post-split")}))


if __name__ == "__main__":
    main()
