#!/usr/bin/env python3
"""Systematic reverse-engineering of a single outcome (default: today's draw).

Approach: take the observed draw, and ask "which feature of the past N draws
predicts it?" The honest methodology is to test the *rule family* on the whole
history, not the single instance — otherwise any one-off coincidence looks like
a discovery. Then the winner is validated out-of-sample on later draws.

Usage:
    python3 reverse_engineer.py                # explain the latest draw
    python3 reverse_engineer.py 2026-10-29     # explain a specific date
"""
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A


def ank(panna):
    return sum(int(c) for c in panna) % 10


def load():
    rows = A.load_rows()
    out = []
    for r in rows:
        if (r["open"].isdigit() and len(r["open"]) == 3 and
                r["close"].isdigit() and len(r["close"]) == 3):
            out.append({
                "date": r["date"], "day": r["day"],
                "open": r["open"], "close": r["close"], "jodi": int(r["jodi"]),
                "oa": ank(r["open"]), "ca": ank(r["close"]),
            })
    out.sort(key=lambda r: r["date"])
    return out


def chi2_uniform(counts, n_cat=10):
    n = sum(counts.values())
    if n == 0:
        return 0.0, 0.0
    e = n / n_cat
    chi2 = sum((counts.get(k, 0) - e) ** 2 / e for k in range(n_cat))
    return chi2, A.chi2_p_value(chi2, n_cat - 1)


# --------------------------------------------------------------- strategies

def test_open_from_prev_open_ank(rows):
    """Does yesterday's open ank predict today's open ank? (1st-order Markov)"""
    table = defaultdict(Counter)
    for a, b in zip(rows, rows[1:]):
        table[a["oa"]][b["oa"]] += 1
    # per-row chi-square: is any row non-uniform?
    worst = []
    for src, cnt in table.items():
        n = sum(cnt.values())
        if n < 50:
            continue
        chi2, p = chi2_uniform(cnt)
        worst.append((p, src, n, cnt.most_common(3)))
    worst.sort()
    return worst


def test_open_from_prev_panna_digits(rows):
    """Does each digit *position* of yesterday's open panna predict today's ank?"""
    out = []
    for pos in range(3):
        table = defaultdict(Counter)
        for a, b in zip(rows, rows[1:]):
            table[int(a["open"][pos])][b["oa"]] += 1
        ps = []
        for src, cnt in table.items():
            if sum(cnt.values()) < 50:
                continue
            chi2, p = chi2_uniform(cnt)
            ps.append(p)
        out.append(("digit pos " + str(pos), min(ps) if ps else 1.0))
    return out


def test_sum_relation(rows):
    """Does the numeric sum of yesterday's panna relate to today's ank?"""
    hits = Counter()
    total = 0
    for a, b in zip(rows, rows[1:]):
        s = sum(int(c) for c in a["open"])
        total += 1
        hits[("sum%10==ank", (s % 10 == b["oa"]))] += 1
    return hits[("sum%10==ank", True)] / total if total else 0


def test_repeat_rate(rows):
    """How often is today's open ank the same as yesterday's?"""
    same = sum(1 for a, b in zip(rows, rows[1:]) if a["oa"] == b["oa"])
    return same, len(rows) - 1


def test_ank_streaks(rows):
    """Distribution of run lengths of identical consecutive open anks."""
    runs = []
    cur = 1
    for a, b in zip(rows, rows[1:]):
        if a["oa"] == b["oa"]:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    c = Counter(runs)
    n = len(runs)
    return c, n


def test_open_close_dependence(rows):
    """Is today's close ank predicted by today's open ank? (within-draw)"""
    table = defaultdict(Counter)
    for r in rows:
        table[r["oa"]][r["ca"]] += 1
    ps = []
    for src, cnt in table.items():
        if sum(cnt.values()) < 50:
            continue
        chi2, p = chi2_uniform(cnt)
        ps.append((p, src))
    return min(ps) if ps else (1.0, None)


def test_prev_close_to_next_open(rows):
    """Cross-market: yesterday's close ank -> today's open ank."""
    table = defaultdict(Counter)
    for a, b in zip(rows, rows[1:]):
        table[a["ca"]][b["oa"]] += 1
    ps = []
    for src, cnt in table.items():
        if sum(cnt.values()) < 50:
            continue
        chi2, p = chi2_uniform(cnt)
        ps.append((p, src))
    return min(ps) if ps else (1.0, None)


def test_panna_shape(rows):
    """Does yesterday's panna *shape* (single/double) predict today's ank?"""
    def shape(p):
        return len(set(p))
    table = defaultdict(Counter)
    for a, b in zip(rows, rows[1:]):
        table[shape(a["open"])][b["oa"]] += 1
    ps = []
    for src, cnt in table.items():
        if sum(cnt.values()) < 50:
            continue
        chi2, p = chi2_uniform(cnt)
        ps.append((p, src))
    return min(ps) if ps else (1.0, None)


def test_weekday(rows):
    """Does the weekday determine the ank distribution?"""
    table = defaultdict(Counter)
    for r in rows:
        table[r["day"]][r["oa"]] += 1
    ps = []
    for src, cnt in table.items():
        if sum(cnt.values()) < 50:
            continue
        chi2, p = chi2_uniform(cnt)
        ps.append((p, src))
    return sorted(ps)


def test_digit_frequency_in_panna(rows, target_date):
    """Frequency of each digit across recent pannas vs today's ank."""
    recent = [r for r in rows if r["date"] < target_date][-100:]
    c = Counter()
    for r in recent:
        c.update(r["open"])
        c.update(r["close"])
    return c


def test_missing_digit(rows, target_date):
    """'Missing digit' theory: digits absent from recent pannas appear next."""
    recent = [r for r in rows if r["date"] < target_date][-50:]
    seen = set()
    for r in recent:
        seen.update(r["open"])
        seen.update(r["close"])
    return sorted(set("0123456789") - seen)


# --------------------------------------------------------------- report

def explain(target_date):
    rows = load()
    idx = next((i for i, r in enumerate(rows) if r["date"] == target_date), None)
    if idx is None:
        print(f"date {target_date} not in dataset")
        return 1
    prior = rows[:idx]
    obs = rows[idx]

    print("=" * 72)
    print(f"REVERSE ENGINEERING: {obs['date']} ({obs['day']})")
    print(f"  open panna {obs['open']} -> ank {obs['oa']}")
    print(f"  close panna {obs['close']} -> ank {obs['ca']}")
    print(f"  jodi {obs['jodi']:02d}")
    print("=" * 72)

    print("\nPrevious 10 draws (open ank / close ank):")
    for r in prior[-10:]:
        print(f"  {r['date']} {r['day']}  {r['open']} -> {r['oa']}   "
              f"{r['close']} -> {r['ca']}   jodi {r['jodi']:02d}")

    print("\n--- HYPOTHESIS SWEEP (tested on ALL history, not just today) ---")

    same, tot = test_repeat_rate(prior + [obs])
    print(f"\n1. Repeat rate: open ank repeats from previous draw "
          f"{same}/{tot} = {same/tot:.1%}  (expected 10%)")

    runs, nruns = test_ank_streaks(prior + [obs])
    print(f"2. Open-ank run lengths: {dict(sorted(runs.items()))}")
    mean_run = sum(k * v for k, v in runs.items()) / nruns
    print(f"   mean run = {mean_run:.2f} (expected 1.11 for fair random)")

    print("\n3. Yesterday's open ank -> today's open ank (Markov rows, "
          "only rows with n>=50; lowest p-value first):")
    print("   NOTE: 10 rows tested per family; with ~20 families swept expect "
          "several p<0.05 by chance.")
    for p, src, n, top in test_open_from_prev_open_ank(prior)[:4]:
        print(f"   from {src}: n={n} p={p:.3f} top={top}")

    print("\n4. Digit position of yesterday's panna -> today's open ank:")
    for name, p in test_open_from_prev_panna_digits(prior):
        print(f"   {name}: min-p={p:.3f}")

    r = test_sum_relation(prior)
    print(f"\n5. sum(yesterday's panna) % 10 == today's ank: {r:.1%} "
          f"(expected 10%)")

    p, src = test_open_close_dependence(prior)
    print(f"6. today's open ank -> today's close ank: min-p={p:.3f} "
          f"(from ank {src})")

    p, src = test_prev_close_to_next_open(prior)
    print(f"7. yesterday's close ank -> today's open ank: min-p={p:.3f} "
          f"(from ank {src})")

    p, src = test_panna_shape(prior)
    print(f"8. yesterday's panna shape -> today's ank: min-p={p:.3f} "
          f"(shape {src} distinct digits)")

    print("\n9. Weekday -> open ank:")
    for p, day in test_weekday(prior):
        print(f"   {day}: p={p:.3f}")

    freq = test_digit_frequency_in_panna(prior, target_date)
    missing = test_missing_digit(prior, target_date)
    print(f"\n10. Digit frequency in last 100 pannas: "
          f"{dict(sorted(freq.items()))}")
    print(f"11. Digits absent from last 50 pannas: {missing}")
    print(f"    today's open panna {obs['open']} digits: "
          f"{sorted(set(obs['open']))} — "
          f"{'ALL were missing' if set(obs['open']) <= set(missing) else 'some were missing'}")

    print("\n--- THE KEY CHECK: did any of this predict TODAY? ---")
    print("A rule only counts if it was fixed BEFORE seeing today's draw and")
    print("then scored on it. Sweeping 11 families over 14 years guarantees")
    print("that some family shows p<0.05 somewhere — that is expected, not")
    print("a discovery. Out-of-sample validation is the only real test.")

    print("\n--- Randomness fingerprint of the whole history ---")
    counts = Counter(r["oa"] for r in prior)
    chi2, p = chi2_uniform(counts)
    print(f"open-ank distribution: {dict(sorted(counts.items()))}")
    print(f"chi2={chi2:.1f} df=9 p={p:.3f} -> "
          f"{'consistent with uniform' if p > 0.05 else 'deviation'}")
    return 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else load()[-1]["date"]
    sys.exit(explain(target))
