"""Constant lucky vs unlucky ank test (daily grind, 2026-12-24 evening).

Pre-declared encoding (P6/P7, ranked #5 in
docs/least-bet-popularity-research.md): popular/lucky anks {7, 9, 1},
predicted-unpopular {0, 4, 8} (0 has no planet/moolank, 4 = Rahu,
8 = Saturn/Shani feared). If a least-bet operator avoids crowded
numbers, the lucky set should land below the 30% uniform baseline and
the unpopular set above it, on each side separately. This matters
directly to the logged picks: the model routinely logs open 9 and
close 1, both in the "lucky" set.

Tests:
  1. Lucky-set and unpopular-set share per side vs 30%, overall, in
     six consecutive era blocks, and in the last 302 draws.
  2. Per-digit shares vs 10% and vs the 10.53% break-even hit rate
     at 9.5x single-ank payout.
  3. Walk-forward check: would swapping any lucky digit in the
     model's logged-style top-3 (shrunk all-history frequency per
     side) for the best unpopular digit have helped? Approximated by
     scoring, walk-forward, top-3 frequency with lucky digits banned
     vs unbanned, per side.

Caveat: level differences are exactly what the ensemble's frequency
component already captures, so a lucky-set excess/deficit is only
actionable if banning/penalising it beats plain frequency
walk-forward (test 3).

Result (2026-12-24, 4,147 valid draws): clean null at set level.
Lucky {7,9,1} landed 29.64% open / 30.19% close and unpopular
{0,4,8} 29.56% / 29.97%, all |z| < 0.61 vs the 30% baseline, with
no consistent era pattern. Members cancel out: open 1 is the rarest
ank (8.99%) while open 9 is the commonest (10.85%); close 1 is the
commonest close ank (11.21%, above the 10.53% break-even at 9.5x
in-sample). Recent open data runs against the hypothesis (lucky
36.09% in the last 302 draws). Walk-forward, banning lucky digits
from a frequency top-3 hurts both sides (open 29.91% -> 29.28%,
close 31.53% -> 30.55%), so no lucky penalty: the model's open 9 /
close 1 picks stand. Second salient-number null in two nights (after
double jodis); if popularity avoidance is real it remains specific
to the consensus digit.
"""
import csv
import math
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data" / "kalyan.csv"
LUCKY = {7, 9, 1}
UNPOPULAR = {0, 4, 8}


def load():
    rows = []
    for r in csv.DictReader(open(DATA)):
        j = r["jodi"].zfill(2)
        if len(j) == 2 and j.isdigit() and r["open"].isdigit() and r["close"].isdigit():
            rows.append((r["date"], int(j[0]), int(j[1])))
    return rows


def share(label, digits, target):
    n = len(digits)
    k = sum(1 for d in digits if d in target)
    p = len(target) / 10
    z = (k / n - p) / math.sqrt(p * (1 - p) / n)
    print(f"{label}: {k}/{n} = {k/n:.2%} (baseline {p:.0%}, z={z:+.2f})")
    return k / n


def main():
    rows = load()
    print(f"valid draws: {len(rows)} ({rows[0][0]} to {rows[-1][0]})")
    for side, idx in (("open", 1), ("close", 2)):
        digits = [r[idx] for r in rows]
        print(f"\n== {side} ==")
        share(f"{side} lucky {{7,9,1}}", digits, LUCKY)
        share(f"{side} unpopular {{0,4,8}}", digits, UNPOPULAR)
        counts = Counter(digits)
        for d in range(10):
            tag = "lucky" if d in LUCKY else ("unpopular" if d in UNPOPULAR else "")
            print(f"  ank {d}: {counts[d]/len(digits):.2%} {tag}")
        # era blocks: six consecutive chunks
        block = len(rows) // 6
        for b in range(6):
            chunk = digits[b * block:(b + 1) * block if b < 5 else None]
            lk = sum(1 for d in chunk if d in LUCKY) / len(chunk)
            un = sum(1 for d in chunk if d in UNPOPULAR) / len(chunk)
            print(f"  era {b+1} (n={len(chunk)}): lucky {lk:.2%}, unpopular {un:.2%}")
        recent = digits[-302:]
        share(f"{side} lucky last 302", recent, LUCKY)
        share(f"{side} unpopular last 302", recent, UNPOPULAR)

    # Walk-forward: shrunk frequency top-3, lucky banned vs not.
    print("\n== walk-forward top-3 (shrunk frequency, min history 500) ==")
    for side, idx in (("open", 1), ("close", 2)):
        counts = Counter()
        hits = {"plain": 0, "ban_lucky": 0, "ban_unpopular": 0}
        trials = 0
        for i, r in enumerate(rows):
            if i >= 500:
                trials += 1
                ranked = sorted(range(10), key=lambda d: -(counts[d] + 20))
                picks = {
                    "plain": ranked[:3],
                    "ban_lucky": [d for d in ranked if d not in LUCKY][:3],
                    "ban_unpopular": [d for d in ranked if d not in UNPOPULAR][:3],
                }
                for name, top3 in picks.items():
                    if r[idx] in top3:
                        hits[name] += 1
            counts[r[idx]] += 1
        for name, h in hits.items():
            print(f"{side} {name}: {h}/{trials} = {h/trials:.2%} (baseline 30%)")


if __name__ == "__main__":
    main()
