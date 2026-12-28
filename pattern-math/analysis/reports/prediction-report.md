# Prediction Report — Kalyan (single bazar)

*Generated: 2026-12-28 16:03 · Trained on: all draws before 2026-12-29*

> **Read this first:** under fair-random conditions each ank has a
> 10% chance per guess (30% for top-3, 50% for top-5) and each jodi
> 1% (9% for the top-9 grid). If draws are independent, no method can
> do better than this persistently. The scoreboard at the bottom
> measures whether our predictions actually do — honestly.

## Target: next draw — **2026-12-29**

### Best-3 open anks: **0, 5, 9**
### Best-3 close anks: **1, 2, 4**

### Best-9 jodi grid (top-3 open × top-3 close, ranked by probability)

| rank | jodi | relative weight |
|---|---|---|
| 1 | **01** | 0.01160 |
| 2 | **02** | 0.01147 |
| 3 | **04** | 0.01140 |
| 4 | **51** | 0.01103 |
| 5 | **52** | 0.01091 |
| 6 | **54** | 0.01084 |
| 7 | **91** | 0.01031 |
| 8 | **92** | 0.01019 |
| 9 | **94** | 0.01013 |

## Method-by-method logic

### `freq`

- open top-3: [6, 9, 3] (p = 0.129, 0.129, 0.124)
- close top-3: [4, 8, 5] (p = 0.129, 0.110, 0.105)

### `recency`

- open top-3: [2, 1, 3] (p = 0.150, 0.134, 0.128)
- close top-3: [8, 5, 1] (p = 0.148, 0.132, 0.124)

### `markov`

- open top-3: [5, 3, 4] (p = 0.157, 0.139, 0.139)
- close top-3: [3, 4, 7] (p = 0.148, 0.125, 0.125)

### `dayfreq`

- open top-3: [5, 6, 9] (p = 0.112, 0.112, 0.108)
- close top-3: [1, 4, 0] (p = 0.130, 0.118, 0.104)

### `family`

- open top-3: [3, 5, 7] (p = 0.100, 0.100, 0.100)
- close top-3: [5, 2, 0] (p = 0.100, 0.100, 0.100)

### `longrun`

- open top-3: [9, 5, 6] (p = 0.105, 0.102, 0.102)
- close top-3: [1, 2, 4] (p = 0.106, 0.104, 0.103)

### `repeat`

- open top-3: [5, 0, 1] (p = 0.130, 0.097, 0.097)
- close top-3: [0, 1, 2] (p = 0.100, 0.100, 0.100)

### Ensemble blend

| ank | open p | close p |
|---|---|---|
| 0 | 0.1125 | 0.0986 |
| 1 | 0.0953 | 0.1031 |
| 2 | 0.0970 | 0.1019 |
| 3 | 0.0986 | 0.0991 |
| 4 | 0.0967 | 0.1013 |
| 5 | 0.1070 | 0.0996 |
| 6 | 0.0987 | 0.0992 |
| 7 | 0.0973 | 0.0986 |
| 8 | 0.0968 | 0.1003 |
| 9 | 0.1000 | 0.0983 |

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
| open in top-3 | 5 | 10 | 50.0% | 30% |
| close in top-3 | 4 | 10 | 40.0% | 30% |
| jodi in top-9 | 3 | 10 | 30.0% | 9% |
| jodi exact (top-1) | 0 | 10 | 0.0% | 1% |

Recent confirmed predictions:

| target date | open (pred→actual) | close (pred→actual) | jodi |
|---|---|---|---|
| 2026-10-26 | 0,3,6 → 6 (HIT) | 0,4,5 → 8 (miss) | 68 |
| 2026-10-30 | 1,0,9 → 3 (miss) | 0,5,8 → 4 (miss) | 34 |
| 2026-12-19 | 9,1,3 → 9 (HIT) | 8,9,5 → 9 (HIT) | 99 |
| 2026-12-21 | 9,5,3 → 4 (miss) | 1,2,4 → 6 (miss) | 46 |
| 2026-12-22 | 4,9,5 → 9 (HIT) | 1,2,4 → 2 (HIT) | 92 |
| 2026-12-23 | 9,5,3 → 7 (miss) | 1,2,4 → 3 (miss) | 73 |
| 2026-12-24 | 7,9,5 → 6 (miss) | 1,2,4 → 0 (miss) | 60 |
| 2026-12-25 | 6,9,5 → 6 (HIT) | 1,2,4 → 2 (HIT) | 62 |
| 2026-12-26 | 6,9,5 → 0 (miss) | 1,2,4 → 4 (HIT) | 04 |
| 2026-12-28 | 0,9,5 → 5 (HIT) | 1,2,4 → 6 (miss) | 56 |
