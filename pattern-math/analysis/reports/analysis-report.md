# Kalyan Panel Chart — Pattern & Math Analysis

*Generated: 2026-10-29 19:42 · Draws analyzed: 3190 · Range: 2012-12-31 → 2026-10-29*

> **Honesty note:** each draw is an independent random event. The stats
> below describe the historical record; they cannot predict future draws.
> Backtests here check rules against the *past* only, which is the sound
> way to confirm or reject a claimed pattern.

## 1. Dataset

| metric | value |
|---|---|
| draws analyzed | 3190 |
| date range | 2012-12-31 to 2026-10-29 |
| even / odd jodis | 1599 / 1591 (50.1% even) |
| mean digit-sum | 9.05 |

## 2. Randomness tests (chi-square)

Chi-square goodness-of-fit vs a uniform distribution. A *low* p-value
would mean the data deviates significantly from uniform — i.e. some
numbers really are over/under-represented. A *high* p-value means the
history is statistically consistent with a fair random draw.

| test | chi2 | df | p-value | verdict |
|---|---|---|---|---|
| first digit (0-9) | 11.49 | 9 | 0.243 | uniform-consistent |
| jodi (00-99) | 86.30 | 99 | 0.815 | uniform-consistent |

## 3. Frequencies

### Top 10 jodis

| jodi | count |
|---|---|
| 31 | 45 |
| 22 | 43 |
| 81 | 42 |
| 68 | 40 |
| 41 | 40 |
| 58 | 39 |
| 62 | 39 |
| 73 | 39 |
| 51 | 38 |
| 99 | 38 |

### Coldest 10 jodis

| jodi | count |
|---|---|
| 13 | 10 |
| 10 | 19 |
| 85 | 23 |
| 36 | 23 |
| 44 | 24 |
| 40 | 24 |
| 25 | 25 |
| 75 | 25 |
| 47 | 25 |
| 29 | 25 |

## 4. Gaps (recurrence intervals)

For the 5 most frequent jodis: how many draws between consecutive
appearances, versus how many draws since the last one.

| jodi | appearances | mean gap | max gap | draws since last |
|---|---|---|---|---|
| 31 | 45 | 70.45 | 319 | 58 |
| 22 | 43 | 74.48 | 435 | 26 |
| 81 | 42 | 74.00 | 281 | 67 |
| 68 | 40 | 81.03 | 468 | 3 |
| 41 | 40 | 71.85 | 305 | 339 |

## 5. Streaks

Runs of consecutive draws with jodi >= 50: 788 runs, mean length 2.09, longest 10.

## 6. Band transitions (Markov, first order)

| from \ to | M | L | H |
|---|---|---|---|
| M | 35.2% | 30.6% | 34.2% |
| L | 32.1% | 33.0% | 34.9% |
| H | 32.6% | 32.2% | 35.3% |

Under independence every row would be ~33/33/33. Larger deviations are
worth checking with the chi-square test above before believing them.

## 7. Walk-forward backtests

Rules were evaluated draw-by-draw: at each step the rule only sees the
past and is scored on the *next* draw. The baseline hit-rate is
1/|prediction set| — the fair-random expectation for the same bet size.

| rule | trials | hits | hit rate | baseline | edge |
|---|---|---|---|---|---|
| hot numbers (top 5) | 3090 | 162 | 5.2% | 5.0% | 0.2% |
| same band as last | 3090 | 1069 | 34.6% | 33.3% | 1.2% |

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
