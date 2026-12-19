# Prediction Report — Kalyan (single bazar)

*Generated: 2026-10-29 19:42 · Trained on: all draws before 2026-10-30*

> **Read this first:** under fair-random conditions each ank has a
> 10% chance per guess (30% for top-3, 50% for top-5) and each jodi
> 1% (9% for the top-9 grid). If draws are independent, no method can
> do better than this persistently. The scoreboard at the bottom
> measures whether our predictions actually do — honestly.

## Target: next draw — **2026-10-30**

### Best-3 open anks: **1, 0, 9**
### Best-3 close anks: **0, 5, 8**

### Best-9 jodi grid (top-3 open × top-3 close, ranked by probability)

| rank | jodi | relative weight |
|---|---|---|
| 1 | **10** | 0.01545 |
| 2 | **00** | 0.01516 |
| 3 | **90** | 0.01499 |
| 4 | **15** | 0.01288 |
| 5 | **18** | 0.01283 |
| 6 | **05** | 0.01264 |
| 7 | **08** | 0.01259 |
| 8 | **95** | 0.01250 |
| 9 | **98** | 0.01244 |

## Method-by-method logic

### `freq`

- open top-3: [9, 3, 1] (p = 0.144, 0.134, 0.120)
- close top-3: [8, 4, 5] (p = 0.134, 0.120, 0.110)

### `recency`

- open top-3: [0, 8, 3] (p = 0.258, 0.202, 0.129)
- close top-3: [0, 9, 7] (p = 0.348, 0.170, 0.107)

### `markov`

- open top-3: [1, 6, 9] (p = 0.180, 0.127, 0.113)
- close top-3: [1, 5, 8] (p = 0.137, 0.126, 0.126)

### `dayfreq`

- open top-3: [5, 9, 8] (p = 0.120, 0.114, 0.104)
- close top-3: [4, 2, 3] (p = 0.118, 0.110, 0.110)

### `family`

- open top-3: [9, 3, 1] (p = 0.144, 0.134, 0.120)
- close top-3: [8, 4, 5] (p = 0.134, 0.120, 0.110)

### Ensemble blend

| ank | open p | close p |
|---|---|---|
| 0 | 0.1177 | 0.1288 |
| 1 | 0.1199 | 0.1022 |
| 2 | 0.0951 | 0.0823 |
| 3 | 0.1137 | 0.0901 |
| 4 | 0.0611 | 0.0910 |
| 5 | 0.0955 | 0.1074 |
| 6 | 0.0940 | 0.0982 |
| 7 | 0.0884 | 0.0981 |
| 8 | 0.0982 | 0.1070 |
| 9 | 0.1163 | 0.0948 |

(uniform would be 0.100 per digit; deviations beyond ~±0.02 are
noise-level given sample sizes)

## Honest chances for this prediction

| what you're checking | chance |
|---|---|
| open ank is in our top-3 | 30% |
| open ank is our #1 pick | 10% |
| close ank is in our top-3 | 30% |
| close ank is our #1 pick | 10% |
| exact jodi is in our 9-grid | 9% |
| exact jodi is our #1 jodi | 1% |

## Prediction scoreboard (auto-confirmed from logged predictions)

| target | hits | trials | accuracy | fair baseline |
|---|---|---|---|---|
| open in top-3 | 1 | 1 | 100.0% | 30% |
| close in top-3 | 0 | 1 | 0.0% | 30% |
| jodi in top-9 | 0 | 1 | 0.0% | 9% |
| jodi exact (top-1) | 0 | 1 | 0.0% | 1% |

Recent confirmed predictions:

| target date | open (pred→actual) | close (pred→actual) | jodi |
|---|---|---|---|
| 2026-10-26 | 0,3,6 → 6 (HIT) | 0,4,5 → 8 (miss) | 68 |
