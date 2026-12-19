#!/usr/bin/env python3
"""Statistical analysis of the Kalyan panel chart dataset.

All functions take the CSV rows (list of dicts with date/day/open/jodi/close)
and return plain dicts that report.py renders into markdown.

The math here is descriptive + hypothesis-testing statistics:
  - digit/frequency distributions with expected values under uniformity
  - chi-square goodness-of-fit test for randomness
  - gap (recurrence interval) analysis per number
  - streak / runs analysis
  - first-order transition (Markov) matrix between consecutive draws
  - backtest harness: does rule X, evaluated only on data before time t,
    beat the uniform baseline on data after t?

Important: these tests describe the historical record. For a fair draw each
outcome is independent, so any "signal" found is expected to be noise; the
backtest exists to check that honestly rather than assume it.
"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
CSV_PATH = DATA_DIR / "kalyan.csv"

PANNA_SET = {f"{i:02d}" for i in range(100) if i % 111 != 0}  # 00..99 minus triples


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["jodi"]]
    # Preserve file order: it is the true draw sequence. Sorting by date
    # would misplace the source site's wrong-year weeks (e.g. Jan 2019
    # labelled 2018) a year earlier and scramble every sequence statistic.
    return rows


def _valid_jodi(v):
    """Site masks missing/unreleased results as '**' or 'xx'."""
    return bool(v) and v.isdigit()


def jodi_series(rows):
    """Jodi values in chronological order, ignoring missing draws."""
    return [int(r["jodi"]) for r in rows if _valid_jodi(r["jodi"])]


def panna_series(rows, field):
    """Panna (open/close) values as 3-digit strings."""
    return [r[field] for r in rows if r[field] and r[field].isdigit()]


# ---------------------------------------------------------------- distributions

def digit_distribution(series):
    """Count leading digits of jodis (0-9) vs uniform expectation."""
    counts = Counter(int(str(v).zfill(2)[0]) for v in series)
    n = sum(counts.values())
    expected = n / 10
    return {
        "counts": {d: counts.get(d, 0) for d in range(10)},
        "expected": expected,
        "total": n,
    }


def parity_split(series):
    """Even vs odd jodi counts."""
    counts = Counter(v % 2 for v in series)
    n = sum(counts.values())
    return {"even": counts.get(0, 0), "odd": counts.get(1, 0), "total": n}


def sum_distribution(series):
    """Distribution of jodi digit-sums (0..18)."""
    sums = [int(str(v).zfill(2)[0]) + int(str(v).zfill(2)[1]) for v in series]
    return {"counts": Counter(sums), "mean": sum(sums) / len(sums), "total": len(sums)}


# ---------------------------------------------------------------- chi-square

def chi_square_gof(observed, expected):
    """Chi-square goodness of fit + df. Returns (chi2, df)."""
    total_obs = sum(observed.values())
    total_exp = sum(expected.values())
    if total_obs == 0 or total_exp == 0:
        return 0.0, 0
    chi2 = 0.0
    df = 0
    for k in set(observed) | set(expected):
        e = expected[k] * total_obs / total_exp
        o = observed.get(k, 0)
        if e > 0:
            chi2 += (o - e) ** 2 / e
            df += 1
    return chi2, max(df - 1, 1)


def chi_square_uniform(series, categories):
    """Chi2 vs uniform over `categories` (a list of keys)."""
    counts = Counter(series)
    expected = {k: len(series) / len(categories) for k in categories}
    return chi_square_gof({k: counts.get(k, 0) for k in categories}, expected)


# chi-square p-value via survival function (Wilson-Hilferty approximation,
# good to ~3 decimal places for df >= 2, avoids needing scipy)
def chi2_p_value(chi2, df):
    if df <= 0:
        return 1.0
    z = ((chi2 / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


# ---------------------------------------------------------------- gaps & streaks

def gap_stats(series, value):
    """Positions of `value` in the series and its recurrence gaps."""
    positions = [i for i, v in enumerate(series) if v == value]
    gaps = [b - a for a, b in zip(positions, positions[1:])]
    if not gaps:
        since = len(series) - positions[0] - 1 if positions else None
        return {"count": len(positions), "gaps": [], "mean_gap": None,
                "max_gap": None, "since": since}
    return {
        "count": len(positions),
        "gaps": gaps,
        "mean_gap": sum(gaps) / len(gaps),
        "max_gap": max(gaps),
        "since": len(series) - positions[-1] - 1,
    }


def streaks(series, predicate):
    """Run-length stats for predicate-matching segments."""
    runs, current = [], 0
    for v in series:
        if predicate(v):
            current += 1
        elif current:
            runs.append(current)
            current = 0
    if current:
        runs.append(current)
    if not runs:
        return {"n_runs": 0, "mean": 0, "max": 0}
    return {"n_runs": len(runs), "mean": sum(runs) / len(runs), "max": max(runs)}


# ---------------------------------------------------------------- transitions

def transition_matrix(series, buckets):
    """First-order transition counts between bucketed values.

    buckets: function mapping a value to a bucket key.
    Returns (order, counts dict-of-dicts, row-normalized probs).
    """
    keys = []
    seen = []
    for v in series:
        k = buckets(v)
        if k not in keys:
            keys.append(k)
        seen.append(k)
    counts = {a: {b: 0 for b in keys} for a in keys}
    for a, b in zip(seen, seen[1:]):
        counts[a][b] += 1
    probs = {}
    for a, row in counts.items():
        total = sum(row.values())
        probs[a] = {b: (c / total if total else 0.0) for b, c in row.items()}
    return keys, counts, probs


def band(v):
    """Jodi -> band label: L (00-32), M (33-65), H (66-99)."""
    if v < 33:
        return "L"
    if v < 66:
        return "M"
    return "H"


# ---------------------------------------------------------------- backtest

def backtest(rows, rule, window=100):
    """Honest walk-forward backtest.

    rule(history) -> predicted set of jodis for the next draw.
    At each step t (>= window), the rule sees only rows[:t] and is scored
    on rows[t]. Baseline is the uniform hit-rate 1/100.
    Returns dict with hits, trials, hit_rate, baseline.
    """
    series = jodi_series(rows)
    aligned = [r for r in rows if _valid_jodi(r["jodi"])]
    hits = trials = 0
    sizes = 0
    for t in range(window, len(aligned)):
        history = aligned[:t]
        try:
            pred = rule(history)
        except Exception:
            continue
        if not pred:
            continue
        actual = int(aligned[t]["jodi"])
        trials += 1
        sizes += len(pred)
        if actual in pred:
            hits += 1
    # Baseline: under fair randomness the chance of hitting a predicted set
    # of size k is k/100. Average the per-trial set size to get the baseline.
    return {
        "trials": trials,
        "hits": hits,
        "hit_rate": hits / trials if trials else 0.0,
        "baseline": sizes / (100 * trials) if trials else 0.0,
    }


# Two example rules, used by report.py to demonstrate the backtest harness.

def rule_hot_numbers(history, k=5):
    """Predict the k most frequent jodis in the visible history."""
    counts = Counter(jodi_series(history))
    top = [j for j, _ in counts.most_common(k)]
    return set(top)


def rule_last_band(history):
    """Predict all jodis in the same band as the previous draw."""
    s = jodi_series(history)
    if not s:
        return set()
    b = band(s[-1])
    lo, hi = {"L": (0, 32), "M": (33, 65), "H": (66, 99)}[b]
    return set(range(lo, hi + 1))


# ---------------------------------------------------------------- top-level

def full_analysis():
    rows = load_rows()
    jodis = jodi_series(rows)
    opens = panna_series(rows, "open")
    closes = panna_series(rows, "close")

    digit_keys = list(range(10))
    jodi_keys = list(range(100))

    chi_digits = chi_square_uniform([int(str(v).zfill(2)[0]) for v in jodis], digit_keys)
    chi_jodis = chi_square_uniform(jodis, jodi_keys)

    keys, t_counts, t_probs = transition_matrix(jodis, band)

    return {
        "n_draws": len(jodis),
        "first_date": rows[0]["date"] if rows else None,
        "last_date": rows[-1]["date"] if rows else None,
        "digit_dist": digit_distribution(jodis),
        "parity": parity_split(jodis),
        "sums": sum_distribution(jodis),
        "chi_digits": {"chi2": chi_digits[0], "df": chi_digits[1],
                       "p": chi2_p_value(*chi_digits)},
        "chi_jodis": {"chi2": chi_jodis[0], "df": chi_jodis[1],
                      "p": chi2_p_value(*chi_jodis)},
        "top_jodis": Counter(jodis).most_common(10),
        "cold_jodis": Counter(jodis).most_common()[-10:][::-1],
        "top_pannas_open": Counter(opens).most_common(10),
        "gap_examples": {str(j): gap_stats(jodis, j) for j, _ in Counter(jodis).most_common(5)},
        "high_streaks": streaks(jodis, lambda v: v >= 50),
        "band_transitions": {"order": keys, "counts": t_counts, "probs": t_probs},
        "backtest_hot": backtest(rows, rule_hot_numbers),
        "backtest_band": backtest(rows, rule_last_band),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(full_analysis(), indent=1, default=str))
