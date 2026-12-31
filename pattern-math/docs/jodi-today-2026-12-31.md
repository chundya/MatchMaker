# Jodi probabilities for Thu 2026-12-31 (workstream 5/5)

Script: `pattern-math/jodi_today_test.py`. Graph:
`~/workspace/proactivity/jodi-today-2026-12-31.png`.
No commit/push from this workstream; logged picks unchanged.

Context: Wed 2026-12-30 was 678-**11**-245. Logged for today:
open 2 (11.16%), 1 (10.36%), 9 (10.00%); close 1 (10.31%), 2
(10.19%), 4 (10.13%); top jodis 21, 22, 24. Question: does yesterday
being a double (specifically 11) justify re-ranking today's jodis
(not the ank picks)? All data pre-today: 4,138 valid draws through
2026-12-30.

## (a) Independent product of ensemble anks

The predictor ensemble is runnable and reproduces the logged top-3
probabilities exactly, so the full 10x10 product needs no
uniform-rest approximation. Full distributions: open 2 11.16, 1
10.36, 9 10.00, 5 9.88, 6 9.87, 3 9.86, 0 9.78, 7 9.73, 8 9.68, 4
9.67; close 1 10.31, 2 10.19, 4 10.13, 8 10.03, 5 9.95, 6 9.92, 3
9.92, 0 9.86, 7 9.86, 9 9.83 (all %).

9-grid ranked by product (fair 1.000% each; break-even at 95x =
1.0526%):

| jodi | prob | vs break-even | EV @95x |
|------|------|---------------|---------|
| 21 | 1.1508% | +0.098pp | +9.3% |
| 22 | 1.1369% | +0.084pp | +8.0% |
| 24 | 1.1299% | +0.077pp | +7.3% |
| 11 | 1.0683% | +0.016pp | +1.5% |
| 12 | 1.0554% | +0.003pp | +0.3% |
| 14 | 1.0489% | -0.004pp | -0.4% |
| 91 | 1.0314% | -0.021pp | -2.0% |
| 92 | 1.0189% | -0.034pp | -3.2% |
| 94 | 1.0126% | -0.040pp | -3.8% |

- 21/22/24 are not just the grid's top 3, they are the top 3 of all
  100 jodis under the product. The logged order is already optimal
  under (a).
- Top-3 sum 3.4175% (fair 3.000%, equal-stake break-even 3.1579%,
  EV +8.2% per unit across the set at 95x). Full grid 9.6531%
  (fair 9.000%, break-even 9.4737%, EV +1.9%).
- Caveat: these EVs inherit model-probability uncertainty. The
  2026-12-29 adversarial review found only open #1/#2 clear ank
  break-even confidently and warned of winner's curse on the lag-2
  tilt, which is exactly what lifts open 2 (and hence the whole
  2-row). Treat +7-9% as an upper-bound reading, not a measured edge.
- Note the concentration: product ranks 4-10 are 28, 25, 26, 23, 20,
  27, 29 — all open=2. The top-9 overall sum to 10.061% but all die
  together if open != 2 (~88.8%). The ank-derived grid trades ~0.41pp
  of summed probability for covering three opens. That is a
  variance/coverage choice, not an EV one; no change proposed.

## (b) Empirical conditional on prev jodi, shrunk

Dirichlet shrinkage toward today's product, headline strength m=100
(m=50/200 in script output; conclusions identical).

**Prev = 11 exactly: n=40 transitions.** Uselessly small. Today's
top-3 hit 1/40 raw (22 once; 21, 24 never; marginal-expected 1.3),
grid 3/40 (expected 3.8). Shrunk m=100: 21 0.822%, 22 1.526% (one
count doing all the work), 24 0.807%; top-3 sum 3.155%, grid 9.038%;
the shrunk top-5 overall are noise jodis (29, 38, 44, 63, 50, each
seen twice in 40). Nothing here can price a re-rank.

**Prev = any double: n=416.** Raw hits of today's sets: top-3 8/416
= 1.92% (marginal-expected 13.1), grid 36/416 = 8.65% (expected
40.0). Shrunk m=100: 21 0.998%, 22 0.414% (count 1 vs expected 4.7),
24 0.800%, 11 1.370%, 14 1.172%, 92 1.360%; top-3 sum 2.213%, grid
8.848%. Taken at face value this would demote 22 hard and promote
11/92/14 — but pooled prev-double counts are confounded by which
digit doubled (a pooled "next = 92" rate mixes all doubled digits,
not d=1), and specific-cell counts of 1-6 carry huge noise. The
walk-forward below is the arbiter, and it rejects this adjustment.

## Walk-forward era test of re-ranking rules

2,416 targets in four era blocks (older1208 / prior604 / prior302 /
last302), prior-only conditional counts, each day's base = that day's
ensemble product. Candidates declared in the script docstring before
running. Strict bar: log-loss improves in ALL four blocks AND pooled
top-3 jodi hits do not fall.

Base product: pooled jodi log-loss 4.6024 (uniform 4.6052), top-3
hits 95/2,416 = 3.93% (fair 3.00%).

| candidate | dLL by block (older/prior604/prior302/last302) | pooled dLL | top-3 hits |
|-----------|------------------------------------------------|------------|------------|
| C1 exact-prev-jodi cond. m=100 | +0.066 / +0.083 / +0.067 / +0.094 | +0.0737 | 81 (-14) |
| C2 prev-double cond. m=100 | +0.015 / +0.011 / +0.003 / +0.006 | +0.0114 | 91 (-4) |
| C3 double tilt x1.15 after double | -0.0002 / -0.0005 / -0.0002 / -0.0004 | -0.0003 | 93 (-2) |

(After-double subset, n=236: C2 dLL +0.117 pooled, worse in every
block; C3 dLL -0.0029 pooled, better in every block, but top-3
9 vs base 11.)

- C1 and C2 actively hurt in every era: conditional-on-prev-jodi
  empirical distributions are noise at these sample sizes, exactly
  as the n=40 / confounded-n=416 descriptives suggested.
- C3 (tilt next-doubles x1.15 after a double, from yesterday's
  11.54% vs 9.97% next-double rate) improves log-loss by a trivial
  ~0.0003 in all blocks but LOSES top-3 hits pooled (93 vs 95) and
  in 3 of 4 blocks. It also fails the strict bar. Applied today it
  would re-order to 22 (1.288%), 11 (1.210%), 21 (1.134%), pushing
  24 out — a change bought with a diffuse, previously-flagged
  unpriceable effect and a tilt magnitude chosen from full-history
  data that includes the test window. Not adopted.

## Recommendation

**Keep today's logged jodi order 21, 22, 24.** Under the independent
product they are the top 3 of all 100 jodis and the only grid members
comfortably above the 1.0526% break-even (11 and 12 are marginal,
14/91/92/94 below). No conditional-on-yesterday adjustment survives
era-consistent walk-forward: exact-prev and prev-double empirical
conditionals hurt in every block, and the double tilt trades top-3
hits for a negligible log-loss gain. Yesterday's 11 changes nothing
about today's jodi ranking beyond what the ensemble already encodes
(open 1 repeat boost, close 1 long-run frequency).

Graph: `~/workspace/proactivity/jodi-today-2026-12-31.png` — grid
jodis (plus 28, best outside grid) under the product vs fair 1.000%
and break-even 1.053% lines, with shrunk conditional markers showing
how wildly the prev=11 / prev-double estimates scatter around the
product (noise, per the walk-forward).
