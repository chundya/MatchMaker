"""Consensus-day test (daily grind, 2026-12-23).

Pre-declared in docs/least-bet-popularity-research.md: episodic
least-bet avoidance, if real, should concentrate on high-salience
"consensus" days when the date digit-sum equals the weekday planet
number (Mon=2, Tue=9, Wed=5, Thu=3, Fri=6, Sat=8), so two popular
proxies point at the same ank. 2026-12-23 is such a day (Wed, 2+3=5).

Result on 4,284 draws (2012-12-31..2026-12-22), 438 consensus days:
  open  = consensus digit 34/438 = 7.8% (9.9% expected from base rates)
  close = consensus digit 25/438 = 5.7% (9.6% expected, z ~ -3.0)
Close suppression holds in every era (5.4-6.3%) and for every digit.
Walk-forward top-3 on consensus days, excluding the consensus digit:
  open 29.8% -> 30.5%, close 35.0% -> 35.7% (n=406)
Small gain because the consensus digit is rarely in the top-3 anyway.
No model change yet: one pre-declared test, but the project has run
many tests, so treat as a candidate penalty pending prospective data.
"""
import csv
import datetime
import math
from collections import Counter
from pathlib import Path

PLANET = {0: 2, 1: 9, 2: 5, 3: 3, 4: 6, 5: 8}  # Mon..Sat
DATA = Path(__file__).parent / "data" / "kalyan.csv"


def load():
    rows = []
    for r in csv.DictReader(open(DATA)):
        try:
            d = datetime.date.fromisoformat(r["date"])
            j = r["jodi"].zfill(2)
            rows.append((d, int(j[0]), int(j[1])))
        except (ValueError, KeyError):
            continue
    return rows


def is_consensus(d):
    return d.weekday() in PLANET and (d.day // 10 + d.day % 10) % 10 == PLANET[d.weekday()]


def main():
    rows = load()
    cons = [r for r in rows if is_consensus(r[0])]
    print(f"{len(rows)} draws, {len(cons)} consensus days")
    for side, idx in (("open", 1), ("close", 2)):
        freq = Counter(r[idx] for r in rows)
        expected = sum(freq[PLANET[d.weekday()]] / len(rows) for d, _, _ in cons) / len(cons)
        k = sum(1 for r in cons if r[idx] == PLANET[r[0].weekday()])
        p = k / len(cons)
        z = (p - 0.10) / math.sqrt(0.09 / len(cons))
        print(f"{side}: {k}/{len(cons)} = {p:.1%} (expected {expected:.1%}, z={z:+.2f})")


if __name__ == "__main__":
    main()
