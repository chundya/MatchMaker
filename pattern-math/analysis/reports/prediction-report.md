# Prediction Report — Kalyan (single bazar)

*Generated: 2026-12-22 15:22 · Trained on: all draws before 2026-12-23*

> **Read this first:** under fair-random conditions each ank has a
> 10% chance per guess (30% for top-3, 50% for top-5) and each jodi
> 1% (9% for the top-9 grid). If draws are independent, no method can
> do better than this persistently. The scoreboard at the bottom
> measures whether our predictions actually do — honestly.

## Target: next draw — **2026-12-23**

### Best-3 open anks: **9, 5, 3**
### Best-3 close anks: **1, 2, 4**

### Best-9 jodi grid (top-3 open × top-3 close, ranked by probability)

| rank | jodi | relative weight |
|---|---|---|
| 1 | **91** | 0.01133 |
| 2 | **92** | 0.01119 |
| 3 | **94** | 0.01112 |
| 4 | **51** | 0.01034 |
| 5 | **31** | 0.01033 |
| 6 | **52** | 0.01021 |
| 7 | **32** | 0.01020 |
| 8 | **54** | 0.01015 |
| 9 | **34** | 0.01014 |

## Method-by-method logic

### `freq`

- open top-3: [9, 7, 3] (p = 0.134, 0.129, 0.124)
- close top-3: [4, 8, 5] (p = 0.129, 0.115, 0.105)

### `recency`

- open top-3: [2, 1, 3] (p = 0.144, 0.126, 0.118)
- close top-3: [8, 5, 1] (p = 0.149, 0.129, 0.118)

### `markov`

- open top-3: [3, 7, 6] (p = 0.170, 0.150, 0.130)
- close top-3: [0, 8, 1] (p = 0.189, 0.144, 0.122)

### `dayfreq`

- open top-3: [9, 2, 3] (p = 0.120, 0.110, 0.104)
- close top-3: [2, 5, 1] (p = 0.116, 0.116, 0.114)

### `family`

- open top-3: [3, 9, 1] (p = 0.100, 0.100, 0.100)
- close top-3: [5, 3, 0] (p = 0.100, 0.100, 0.100)

### `longrun`

- open top-3: [9, 5, 3] (p = 0.105, 0.102, 0.102)
- close top-3: [1, 2, 4] (p = 0.106, 0.104, 0.103)

### `repeat`

- open top-3: [9, 0, 1] (p = 0.130, 0.097, 0.097)
- close top-3: [0, 1, 2] (p = 0.100, 0.100, 0.100)

### Ensemble blend

| ank | open p | close p |
|---|---|---|
| 0 | 0.0993 | 0.0986 |
| 1 | 0.0968 | 0.1031 |
| 2 | 0.0984 | 0.1019 |
| 3 | 0.1001 | 0.0991 |
| 4 | 0.0982 | 0.1012 |
| 5 | 0.1003 | 0.0996 |
| 6 | 0.1001 | 0.0992 |
| 7 | 0.0987 | 0.0986 |
| 8 | 0.0982 | 0.1004 |
| 9 | 0.1099 | 0.0984 |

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
| open in top-3 | 3 | 5 | 60.0% | 30% |
| close in top-3 | 2 | 5 | 40.0% | 30% |
| jodi in top-9 | 2 | 5 | 40.0% | 9% |
| jodi exact (top-1) | 0 | 5 | 0.0% | 1% |

Recent confirmed predictions:

| target date | open (pred→actual) | close (pred→actual) | jodi |
|---|---|---|---|
| 2026-10-26 | 0,3,6 → 6 (HIT) | 0,4,5 → 8 (miss) | 68 |
| 2026-10-30 | 1,0,9 → 3 (miss) | 0,5,8 → 4 (miss) | 34 |
| 2026-12-19 | 9,1,3 → 9 (HIT) | 8,9,5 → 9 (HIT) | 99 |
| 2026-12-21 | 9,5,3 → 4 (miss) | 1,2,4 → 6 (miss) | 46 |
| 2026-12-22 | 4,9,5 → 9 (HIT) | 1,2,4 → 2 (HIT) | 92 |
