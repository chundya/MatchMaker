# Ank memory-window test — 2026-12-28

Daily grind exploration. The ensemble already boosts yesterday's open
ank (repeat effect). Question: does either side remember further back?
Script: `pattern-math/ank_memory_window_test.py`. Dataset 4,136 valid
draws through 2026-12-28. Note: the script's tilt comparison was run
against the pre-tilt ensemble; `predictor.ensemble` now includes the
adopted tilt, so re-running the script would double-count it.

## Lag-repeat rates vs base-rate expectation

| relation | all history | last 302 | prior 906 |
|---|---|---|---|
| open = open lag 1 | 11.54% (exp 10.03) | 12.25% | 12.03% |
| open = open lag 2 | 11.73% (exp 10.03) | 11.26% | 11.81% |
| open = open lag 6 (control) | 9.90% | 7.62% | 10.93% |
| close = close lag 1 | 9.43% (exp 10.04) | 8.94% | 9.82% |
| close = close lag 2 | 9.89% | 10.93% | 9.82% |
| close = close lag 6 (control) | 9.42% | 7.95% | 9.16% |

Hazard by gap since the ank last appeared on that side: open gap 1
11.54%, gap 2 11.76%, gap >= 3 roughly 9.3-10.4% (last-1,208: gap 1
12.09%, gap 2 11.49%, gap 3 9.90%, gap 4 7.79%). Close hazard shows
no gap-1/2 elevation. So the open side has a two-draw memory window;
the close side has none. Open lag-2 z ~ +3.6 against expectation over
4,134 draws.

## Walk-forward tilt test

Predeclared factors 1.10 / 1.15 / 1.20 multiplying the ensemble open
probability of the ank open two draws ago (only when it differs from
yesterday's open ank). Factor 1.15 shown; 1.10 and 1.20 were similar.

| block | open ank@3 base -> tilt | open log-loss base -> tilt | close ank@3 base -> tilt (control) |
|---|---|---|---|
| last 302 | 34.77 -> 35.10 | 2.3008 -> 2.2993 | 33.11 -> 32.45 |
| prior 302 | 31.13 -> 35.43 | 2.3018 -> 2.2975 | 33.44 -> 33.44 |
| prior 604 | 30.96 -> 33.94 | 2.3013 -> 2.3019 | 30.46 -> 28.97 |
| 2018-10..2022-12 (1,208) | 31.21 -> 32.37 | 2.3030 -> 2.3001 | 31.95 -> 32.28 |
| 2014-09..2018-10 (1,208) | 32.28 -> 33.03 | 2.3012 -> 2.3001 | 32.04 -> 32.53 |

Open ank@3 improves in all five era blocks (last 1,208 combined
31.95% -> 34.60%); the close control does not improve. This is the
first candidate since the original ensemble to pass the era check in
every block.

## Decision

Adopted: `predictor.ensemble` now multiplies the lag-2 open ank by
1.15 (constant `LAG2_OPEN_TILT`), with a regression test. Caveat
recorded honestly: the lag-2 effect was noticed in exploratory rates
the same day, so the era blocks are confirmation of a discovered
effect, not a clean pre-registration; prospective scoreboard days
will be the real test. At the observed 11.5-11.8% rate, the lag-2
ank sits above the ~10.5% break-even at 9.5x single-ank payout,
unlike most picks.

Effect on Tuesday 2026-12-29: Saturday's open ank was 0, so 0 is
tilted to 11.25% and leads; open becomes 0, 5, 9 instead of the
pre-tilt 5, 9, 6. The Tuesday row was re-logged before the draw
with this amendment documented here and in CHECKPOINT.md; close
1, 2, 4 and top jodis 01, 02, 04 follow.
