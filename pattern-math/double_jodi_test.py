"""Double-jodi (red jodi) suppression test (daily grind, 2026-12-23 evening).

Pre-declared encoding, one only: a double jodi is open ank == close ank
(00, 11, ..., 99). Ranked in docs/least-bet-popularity-research.md
("red/date jodi shares"): doubles are salient, heavily bet jodis, so a
least-bet operator would declare them less often than the open/close
marginals predict under independence.

Tests:
  1. Observed double rate vs independence expectation from the marginal
     open/close frequencies, overall and in six consecutive blocks.
  2. Negative control: today's open ank vs the NEXT draw's close ank
     (a pairing no same-day operator choice can suppress). If the
     same-day rate is suppressed but the control is not, the effect is
     same-day specific; if both move together it is a marginal artefact.
  3. Per-digit double counts vs expectation.

Result (2026-12-23, 4,146 valid draws): clean null. Same-day doubles
420/4,146 = 10.13% vs 9.98% independence expectation (z=+0.33); the
negative controls match (open vs next close 10.11%, close vs next open
10.45%); every era block sits at 9.8-10.7%; last 302 draws 9.93%.
No double-jodi suppression, so no penalty on doubles in the jodi grid.
Contrast with the morning consensus-day close suppression: if
popularity avoidance is real, it is specific to the date/planet
consensus digit, not a general avoidance of salient jodis. At 95x a
double jodi needs 1.05% to break even; the average double runs ~1.01%,
so doubles stay below break-even like every other jodi.
"""
import csv
import math
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data" / "kalyan.csv"


def load():
    rows = []
    for r in csv.DictReader(open(DATA)):
        j = r["jodi"].zfill(2)
        if len(j) == 2 and j.isdigit() and r["open"].isdigit() and r["close"].isdigit():
            rows.append((r["date"], int(j[0]), int(j[1])))
    return rows


def expected_rate(pairs):
    """Independence expectation sum_d P(open=d) P(close=d) from marginals."""
    n = len(pairs)
    po = Counter(o for o, _ in pairs)
    pc = Counter(c for _, c in pairs)
    return sum(po[d] / n * pc[d] / n for d in range(10))


def report(label, pairs):
    n = len(pairs)
    k = sum(1 for o, c in pairs if o == c)
    exp = expected_rate(pairs)
    z = (k / n - exp) / math.sqrt(exp * (1 - exp) / n)
    print(f"{label}: {k}/{n} = {k/n:.2%} doubles "
          f"(independence expectation {exp:.2%}, z={z:+.2f})")
    return k, n, exp


def main():
    rows = load()
    print(f"{len(rows)} valid draws, {rows[0][0]}..{rows[-1][0]}")
    same_day = [(o, c) for _, o, c in rows]
    report("same-day open==close", same_day)

    # Negative control: open today vs close next draw.
    control = [(rows[i][1], rows[i + 1][2]) for i in range(len(rows) - 1)]
    report("control open vs next close", control)
    control2 = [(rows[i][2], rows[i + 1][1]) for i in range(len(rows) - 1)]
    report("control close vs next open", control2)

    # Era blocks of ~equal size.
    block = len(rows) // 6
    for i in range(6):
        chunk = rows[i * block:(i + 1) * block if i < 5 else len(rows)]
        report(f"era {i+1} {chunk[0][0]}..{chunk[-1][0]}",
               [(o, c) for _, o, c in chunk])

    # Recent window (Akshay prefers recent emphasis).
    for w in (302, 604):
        report(f"last {w}", [(o, c) for _, o, c in rows[-w:]])

    # Per-digit.
    n = len(rows)
    po = Counter(o for _, o, _ in rows)
    pc = Counter(c for _, _, c in rows)
    print("digit: observed doubles vs expected count")
    for d in range(10):
        k = sum(1 for _, o, c in rows if o == c == d)
        print(f"  {d}{d}: {k} vs {n * po[d]/n * pc[d]/n:.1f}")


if __name__ == "__main__":
    main()
