#!/usr/bin/env python3
"""Era confirmation for the three candidates from the one-year backtest.

Candidates (docs/backtest-last-year-2026-12-19.md): hot30-open,
least-bet exclusion top-3, and the 143 conditional. The discovery
window is the most recent 302 draws; confirmation uses the five
preceding non-overlapping 302-draw blocks (walk-forward, prior data
only), so the discovery window cannot inflate its own confirmation.
Also ablates least-bet against plain long-run frequency top-3, to
check whether the exclusion itself adds anything over the frequency
component already in the ensemble.
"""
import csv
import datetime
import math
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data" / "kalyan.csv"
PLANET = {0: 2, 1: 9, 2: 5, 3: 3, 4: 6, 5: 8}  # Mon..Sat
BLOCK = 302
N_BLOCKS = 6


def load():
    draws = []
    for r in csv.DictReader(open(DATA)):
        if len(r["jodi"]) == 2 and r["jodi"].isdigit():
            try:
                d = datetime.date.fromisoformat(r["date"])
            except ValueError:
                continue
            draws.append({"date": d, "o": int(r["jodi"][0]),
                          "c": int(r["jodi"][1])})
    return draws


def top3(counter, exclude=()):
    return [d for d, _ in sorted(counter.items(),
            key=lambda kv: (-kv[1], kv[0])) if d not in exclude][:3]


BASE = {"hot30_open": 30, "hot30_close": 30, "least_open": 30,
        "least_close": 30, "longrun_open": 30, "longrun_close": 30,
        "close_date_unit": 10, "close_date_dsum": 10,
        "repeat_open": 10, "143": 20}


def run(draws, blocks):
    R = {}

    def score(name, hit):
        h, n = R.get(name, (0, 0))
        R[name] = (h + bool(hit), n + 1)

    for start, end in blocks:
        for i in range(start, end):
            hist, t = draws[:i], draws[i]
            o, c, d = t["o"], t["c"], t["date"]
            h30 = hist[-30:]
            score("hot30_open", o in top3(Counter(x["o"] for x in h30)))
            score("hot30_close", c in top3(Counter(x["c"] for x in h30)))
            unit, dsum = d.day % 10, (d.day // 10 + d.day % 10) % 10
            planet = PLANET.get(d.weekday())
            salient = {unit, dsum} | ({planet} if planet is not None
                                      else set())
            for side, key, actual in (("open", "o", o), ("close", "c", c)):
                cnt = Counter(x[key] for x in hist)
                score(f"longrun_{side}", actual in top3(cnt))
                score(f"least_{side}", actual in top3(cnt, salient))
            score("close_date_unit", c == unit)
            score("close_date_dsum", c == dsum)
            score("repeat_open", o == hist[-1]["o"])
            if o in (1, 3, 4):
                score("143", c in ({1, 3, 4} - {o}))
    return R


def show(label, R):
    print(f"\n{label}")
    for name, (h, n) in R.items():
        base = BASE[name]
        se = math.sqrt(base / 100 * (1 - base / 100) / n) * 100
        print(f" {name:18s} {100*h/n:5.1f}% base {base:2d} "
              f"z={(100*h/n-base)/se:+.2f} {h}/{n}")


def main():
    draws = load()
    blocks, end = [], len(draws)
    for _ in range(N_BLOCKS):
        blocks.append((end - BLOCK, end))
        end -= BLOCK
    for b, (start, stop) in enumerate(blocks):
        label = (f"Block {b} {draws[start]['date']}.."
                 f"{draws[stop-1]['date']} (n={stop-start})"
                 + ("  <- discovery window" if b == 0 else ""))
        show(label, run(draws, [(start, stop)]))
    show("Prior 3 blocks pooled (confirmation, excl. discovery)",
         run(draws, blocks[1:4]))
    show("Prior 5 blocks pooled (confirmation, excl. discovery)",
         run(draws, blocks[1:6]))


if __name__ == "__main__":
    main()
