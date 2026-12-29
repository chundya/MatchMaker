# Adversarial review — 2026-12-29

Workstream 4. Attack, not extension: discovery bias / multiple testing
for the lag-2 tilt adopted 2026-12-28, shrinkage and weight optimality,
calibration, log-loss vs top-3 divergence, break-even per rank, and
scoreboard variance. Script: `pattern-math/adversarial_review_test.py`
(deterministic, ~5 s). Dataset 4,136 valid draws through 2026-12-28.
Walk-forward test window = last 3,624 draws (the five era blocks of the
ank-memory doc), history strictly before each test draw. The script's
incremental replication of `predictor.ensemble` (tilt included) matches
to max |diff| 2.8e-17, so every grid below is the real model.

**Headline verdict: keep lag-2 at x1.15, change nothing else — but
retire the +2.65pp headline. The defensible expected gain is roughly
+0.6 to +1.1pp on open@3, and almost all of the model's edge is the
two-draw open memory window; the close side is barely above uniform.**

## 1. Lag-2: discovery bias and multiple testing

Raw effect: open ank = open ank two draws ago 11.73% vs 10.03%
base-rate expectation, z = +3.65, one-sided p = 1.3e-4 (all history).
How much screening does that survive? The memory test itself looked at
6 lag/side rates, ~20 hazard gaps, 3 tilt factors x 2 sides; the wider
programme has screened 33 catalogued rules, 7 channel theories,
consensus/doubles/lucky tests, digit pairs, 3 panna-transition tilts,
4 close-given-open tilts, 11 regime series, and an ML feature/model
search. A fair estimate is **100–200 effective (correlated) candidate
effects**. Family-wise p for lag-2: m=50 -> 0.0066, m=100 -> 0.013,
m=200 -> 0.026, m=500 -> 0.064. It survives any plausible count short
of ~500 independent candidates.

Split-sample (discovery/confirmation, both directions): lag-2 open
repeat is 11.52% in the first half and 11.91% in the second — choosing
the best lag in half A (lag 1, 11.90%) confirms at 11.18% in B;
choosing in B (lag 2, 11.91%) confirms at 11.52% in A. By quarter:
11.05 / 12.02 / 12.31 / 11.53%, all above the 10.03% expectation.
Permutation null (shuffle which ank gets tilted across days, 2,000
reps, preserving the tilted-ank marginals): full window observed
d@3 +1.52pp vs null mean -0.04pp, sd 0.47pp, p = 0.001; dLL -0.00167
vs null +0.00085, sd 0.00065, p < 0.0005. Paired bootstrap full window:
d@3 95% CI [+0.30, +2.73]pp, dLL CI [-0.0031, -0.0003]; McNemar
gained 284 / lost 229, p = 0.017. This is not a screening artefact.

**But the effect size is winner's-cursed.** The tilt swaps the lag-2
ank into the top-3 on 66.4% of days, displacing a digit with mean
predicted prob 10.09%. If the lag-2 ank's true rate is the observed
11.73%, the implied top-3 gain is only **+1.09pp**; at a
discovery-shrunk 11.0% it is **+0.60pp**. Observed: +1.52pp full
window, **+2.65pp on the last 1,208** — the window the adoption doc
headlined is ~2.4x the gain the probability effect can explain; the
rest is luck amplification in that window (its dLL is only -0.00113,
bootstrap CI [-0.0035, +0.0011], P(dLL>=0) = 0.17). Prospective
expectation: open@3 ~32.5–33.5%, not 34.6%.

Cautions that argue against refining further: lag-2 repeat by digit is
heterogeneous (2: 13.97%, 0: 13.01%, 9: 12.61% vs 8: 8.54%, 1: 9.38%;
n~400/digit, SE ~1.5pp — consistent with noise, do not digit-condition).
Lags 7–9 open (z +1.6 to +2.0) and lag-8 close (11.00%, z +2.05,
superficially split-half stable 11.12/10.92%) are exactly the kind of
candidate screening produces; close lag-8 is era-concentrated
(quarters 10.14 / 11.99 / 11.89 / 9.84%) and exact-panna repeats at
lag 8 (0.65% open / 0.61% close) are no higher than at lags 1/2/6, so
no copying artefact and no adoption. Leave lag-8 alone.

## 2. Tilt size, repeat boost, shrinkage, weights — nothing clears the bar

- **Tilt size**: open@3 is *identical* for x1.05 through x1.30 (full
  33.28–33.33%): base probs are so compressed that any tilt >= 1.05
  always swaps the lag-2 ank into the top-3. Log-loss is minimised at
  x1.20–1.25 full-window (2.3000 vs 2.3001 at x1.15) and flat
  x1.125–1.20 on last1208. Keep 1.15; if anything the direction of
  miscalibration is under-tilting (lag-2 ank predicted 11.25% when
  tilted, realised 11.93%), but a 0.0001 log-loss difference on
  discovery data is not evidence to move.
- **Repeat boost** (lag-1): log-loss improves monotonically up to boost
  0.06 (2.2998 vs 2.3001 at 0.03) in both halves, @3 flat from 0.03,
  @1 falls. Same verdict: real direction, noise-sized magnitude, no
  change without prospective data.
- **Long-run shrinkage** s (current 0.5): standalone longrun log-loss
  is best at s=0.1–0.2 (2.3025) and degrades to 2.3046 at s=1 — the
  component alone is overconfident. Inside the ensemble, pooled
  log-loss is flat 2.3013 for s in [0, 0.6] (weight dilution rescues
  it); open log-loss is actually best at s=0. No change.
- **Ensemble weights**: 174-combo grid — current (2,1,1) ranks 87th by
  pooled log-loss but the winner (0.5,0.5,1) beats it by only 0.0002,
  and split-half winners do not beat current on the confirmation half
  (A->B: ll 2.3011 vs 2.3011; B->A: 2.3013 vs 2.3015, @3 identical).
  Load-bearing component is repeat (w_repeat=0: open@3 33.33% ->
  31.43%, ll +0.0011). Family is near-irrelevant (w_family=0: pooled
  ll unchanged, @3 -0.12pp). Longrun weight 1 vs 2 vs 3 is a wash.

Structural point the grids expose: **the open top-3 contains the lag-2
ank on 100% of days and the lag-1 ank on 99.83%** (#1 is lag-2 on
3,153/3,624 days, lag-1 on 470, neither on 1). The "ensemble" open pick
is lag-2 + lag-1 + one frequency/family digit, and that third digit
realises 10.07% — chance. All open edge is the memory window.

## 3. Calibration

Open is *underconfident* at the top: rank #1 predicted 11.20% /
realised 11.70%, #2 10.56% / 11.56%, #3 10.03% / 10.07%; logistic
calibration slope 1.47. Close is the opposite and worse: slope 0.88,
#1 10.40% / 10.98% but #10 9.79% / 10.98% (equal to #1), and the
lowest predicted decile realises 11.04% — above the top decile's
10.76%. Close ranking beyond the top-3 is noise-to-anti-signal,
consistent with all-history frequency going stale (close ank 4:
9.6% first half -> 11.5% second; close 9: 9.7% -> 9.0%; open 8:
10.6% -> 8.7%, open 7: 9.1% -> 10.5%). Close pooled: @3 31.95%,
log-loss 2.3025 vs uniform 2.3026 — the close model is a frequency
core with essentially no probabilistic edge. (Windowed refits were
already tested in the regime module and did not beat all-history
consistently, so no window change is proposed here.)

## 4. Log-loss vs top-3 divergence

Spearman correlation between log-loss ranking and top-3 ranking across
the 174 weight combos is only 0.53. Examples: prior-604 block, tilt
@3 +2.98pp while log-loss *worsened* (+0.0006); tilt size moves
log-loss while @3 is frozen; repeat boost improves log-loss while @1
falls. Paired SE of a top-3 difference on 1,208 draws is 1.04pp
(unpaired 1.32pp), so most block-level @3 differences quoted in this
programme are within noise. Judge candidates on pooled log-loss +
full-window @3, never a single block's @3.

## 5. Break-even per rank (ank 9.5x, BE 10.53%; jodi 95x, BE 1.053%)

Full 3,624 (discovery-contaminated — see below):

| pick | realised | Wilson 95% | EV per Rs10 |
|---|---|---|---|
| open #1 | 11.70% | [10.69, 12.79] | +1.11 |
| open #2 | 11.56% | [10.56, 12.64] | +0.98 |
| open #3 | 10.07% | [9.13, 11.09] | -0.43 |
| close #1 | 10.98% | [10.01, 12.04] | +0.43 |
| close #2 | 10.65% | [9.69, 11.70] | +0.12 |
| close #3 | 10.32% | [9.37, 11.35] | -0.20 |
| jodi #1 | 1.13% | [0.84, 1.53] | +0.75 |
| jodi #2 | 1.52% | [1.17, 1.97] | +4.42 |
| jodi 9-grid | 10.71% | — | +11.71 per Rs90 |

Only open #1 and #2 clear break-even with their CI lower bound above
10.53% — and both are the memory-window anks. Open #3 dilutes (top-3
bundle EV +1.67 per Rs30 is carried by #1/#2). No close rank credibly
clears: on last1208 close #1 realises 10.26%, *below* break-even.
Jodi #2/#3 EVs (+44%/+23% per rupee) and the 9-grid's +13% are not
believable prospectively: they are arithmetic consequences of the
in-sample open/close edges (0.333 x 0.320 = 0.107 grid rate) on the
same data that discovered lag-1, lag-2 and selected the ensemble
weights. Treat every EV in this table as an upper bound.

## 6. Scoreboard variance and power

10 logged: open 5/10 (Wilson [23.7%, 76.3%]; P(X>=5 | p=0.30) = 0.150),
close 4/10 ([16.8%, 68.7%]; P = 0.350), combined 9/20 (P(X>=9|0.30) =
0.113). The scoreboard currently contains no information about the
model. Draws needed (one-sided alpha 0.05, power 0.80): top-3 34.6%
vs 30% -> ~630 draws (2.1 yr); 32% vs 30% -> ~3,287 (10.9 yr); lag-2
rate 11.73% vs 10.03% -> ~2,025 (6.7 yr); rank-1 11.5% vs break-even
10.53% -> ~6,359 (21 yr). Prospective validation is a multi-year
proposition; pre-register open@3 + lag-2 hit rate as the primary
metrics and do not re-litigate the tilt on any single season.

## Verdicts

1. **Keep lag-2 tilt x1.15.** It survives plausible multiple-testing
   counts, split-half both directions, all four quarters, and a
   permutation null (p=0.001 @3, p<0.0005 log-loss). Do not shrink or
   remove; do not raise to 1.20 on 0.0001 log-loss of discovery data.
2. **Restate the expected gain**: +0.6 to +1.1pp open@3 prospectively
   (open@3 ~32.5–33.5%), not the +2.65pp / 34.6% last-1208 headline.
3. **No other parameter change is evidence-backed**: shrinkage s=0.5,
   weights (2,1,1), repeat boost 0.03 all sit within noise of their
   grid optima, and grid winners fail split-half confirmation.
4. **Close side is the weak half**: log-loss = uniform, calibration
   inverted at the bottom, no rank credibly above break-even. Any
   future edge hunt should start there, not on open.
5. **Staking implication of the ranks**: only open #1/#2 (the memory
   anks) clear 10.53%; #3 on both sides and the whole close top-3 are
   at/below break-even in expectation. The top-3 bundle is a
   presentation format, not an optimal staking set.
6. Do not adopt lag-8 (close) or digit-conditioned lag-2 — screened
   candidates with era concentration / noise-sized cells.
