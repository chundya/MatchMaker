# Kalyan Panel Chart — Pattern & Math Analysis

*Generated: 2026-12-19 12:50 · Draws analyzed: 4143 · Range: 2012-12-31 → 2026-12-19*

> **Honesty note:** each draw is an independent random event. The stats
> below describe the historical record; they cannot predict future draws.
> Backtests here check rules against the *past* only, which is the sound
> way to confirm or reject a claimed pattern.

## 1. Dataset

| metric | value |
|---|---|
| draws analyzed | 4143 |
| date range | 2012-12-31 to 2026-12-19 |
| even / odd jodis | 2086 / 2057 (50.3% even) |
| mean digit-sum | 8.99 |

## 2. Randomness tests (chi-square)

Chi-square goodness-of-fit vs a uniform distribution. A *low* p-value
would mean the data deviates significantly from uniform — i.e. some
numbers really are over/under-represented. A *high* p-value means the
history is statistically consistent with a fair random draw.

| test | chi2 | df | p-value | verdict |
|---|---|---|---|---|
| first digit (0-9) | 10.31 | 9 | 0.326 | uniform-consistent |
| jodi (00-99) | 81.55 | 99 | 0.899 | uniform-consistent |

## 3. Frequencies

### Top 10 jodis

| jodi | count |
|---|---|
| 31 | 56 |
| 51 | 54 |
| 58 | 51 |
| 6 | 51 |
| 62 | 50 |
| 97 | 50 |
| 91 | 50 |
| 4 | 50 |
| 52 | 49 |
| 41 | 49 |

### Coldest 10 jodis

| jodi | count |
|---|---|
| 13 | 22 |
| 10 | 24 |
| 36 | 29 |
| 50 | 29 |
| 86 | 30 |
| 85 | 31 |
| 47 | 32 |
| 9 | 32 |
| 23 | 34 |
| 32 | 35 |

## 4. Gaps (recurrence intervals)

For the 5 most frequent jodis: how many draws between consecutive
appearances, versus how many draws since the last one.

| jodi | appearances | mean gap | max gap | draws since last |
|---|---|---|---|---|
| 31 | 56 | 74.55 | 307 | 11 |
| 51 | 54 | 74.66 | 278 | 185 |
| 58 | 51 | 80.96 | 339 | 45 |
| 6 | 51 | 77.94 | 412 | 137 |
| 62 | 50 | 82.41 | 561 | 2 |

## 5. Streaks

Runs of consecutive draws with jodi >= 50: 1024 runs, mean length 2.07, longest 10.

## 6. Band transitions (Markov, first order)

| from \ to | M | L | H |
|---|---|---|---|
| M | 34.9% | 31.5% | 33.6% |
| L | 32.1% | 33.5% | 34.4% |
| H | 33.4% | 31.6% | 35.0% |

Under independence every row would be ~33/33/33. Larger deviations are
worth checking with the chi-square test above before believing them.

## 7. Walk-forward backtests

Rules were evaluated draw-by-draw: at each step the rule only sees the
past and is scored on the *next* draw. The baseline hit-rate is
1/|prediction set| — the fair-random expectation for the same bet size.

| rule | trials | hits | hit rate | baseline | edge |
|---|---|---|---|---|---|
| hot numbers (top 5) | 4043 | 207 | 5.1% | 5.0% | 0.1% |
| same band as last | 4043 | 1396 | 34.5% | 33.3% | 1.2% |

An 'edge' reliably above zero across many trials would be evidence of a
real pattern. On fair random data the edge fluctuates around zero.

## Charts

![digit distribution](../charts/digit-distribution.png)
![jodi frequency](../charts/jodi-frequency.png)
![digit sums](../charts/digit-sums.png)
![band transitions](../charts/band-transitions.png)

## Method notes

- Chi-square p-values use the Wilson–Hilferty approximation (see
  [docs/math-notes.md](../../docs/math-notes.md) for formulas).
- Bands: L = jodi 00–32, M = 33–65, H = 66–99 (rough thirds).
- Backtest window: rules need ≥100 prior draws before being scored.
