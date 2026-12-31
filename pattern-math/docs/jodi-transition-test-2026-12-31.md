# Jodi transition matrix test — 2026-12-31 (jodi workstream 1/5)

Question: does P(next jodi | prev jodi), the full 100x100 transition
matrix, carry usable information beyond (a) uniform 1/100 and (b) an
independent open x close product model with shrunk marginals plus the
known open lag-1/lag-2 memory? Script:
`pattern-math/jodi_transition_test.py` (seed 20261231, ~30 s).
Dataset: 4,138 valid draws, 2012-12-31 to 2026-12-30, sequence order;
4,137 transitions. Jodi from the declared jodi field (35 rows where
panna digit sums disagree, source transcription; jodi field used, as
in `double_jodi_test.py`).

**Answer: no. Clean null at cell level.** The only serial dependence
in the matrix is the already-known diffuse open-repeat effect,
aggregated over 1,000 cells. Optimal shrinkage is infinite — online
tuning always chooses the largest shrinkage on the grid, i.e. it
throws the transition counts away and returns the prior. Ranking
jodis by raw transition counts is actively harmful walk-forward
(top-9 8.10% vs 9.00% uniform).

## The arithmetic problem

4,137 transitions over 10,000 cells = 0.414 expected per cell;
~41 transitions per prev-jodi row (min 22, max 56). A conditional
cell probability near 1% estimated from 41 trials has SE ~1.55pp —
larger than the quantity itself. Even a genuinely doubled cell
(2% vs 1%) is undetectable in one row. Observed table: 6,550 zeros,
2,850 ones, 519 twos, 75 threes, 6 fours, max 4, none >= 5.

## In-sample structure vs nulls

| statistic | observed | null | p (upper tail) |
|---|---|---|---|
| Pearson X2 vs independence (df 9,801) | 9,465 | perm. mean 9,801, sd 134 | 0.996 |
| G vs independence | 9,133 | — | — |
| max cell | 4 | perm. mean 4.52 | 1.00 |
| cells >= 4 | 6 | perm. mean 8.37 | 0.85 |
| cells >= 5 | 0 | perm. mean 0.64 | 1.00 |
| cells >= 3 | 81 | 94 expected under indep. | — |
| split-half residual r (indep. E) | -0.0002 | perm. mean 0.0001, sd 0.0102 | 0.50 |
| X2 vs product-memory E | 9,500 | bootstrap mean 9,887, sd 139 | 1.00 |
| split-half residual r (memory E) | -0.0027 | bootstrap mean -0.0007, sd 0.0100 | 0.58 |
| lag-1 open repeats (control) | 476 | perm. mean 413.4, sd 19 | 0.0005 |

Permutation = 2,000 shuffles of the jodi sequence (marginals kept,
all serial dependence destroyed, including the known open memory —
hence the control row, which the null correctly flags).
Bootstrap = 500 sequences simulated from the product-memory model
(shrunk marginals + open lag1/lag2 x1.15), which keeps the known
effect and asks whether anything exists beyond it. Nothing does:
the table is, if anything, *less* dispersed than either null
(X2 below both null means). Split-half cell-residual correlation is
zero under both expectations; note this test has essentially no
power against a diffuse class effect (the known repeat effect would
induce r ~ 0.0005, vs null sd 0.010), which is why the aggregated
classes below matter.

Top cells are pure multiple-testing fodder: six cells at count 4
(e.g. 67->71, E 0.39, Poisson p = 0.00069; 45->52, E 0.51,
p = 0.0019). Family-wise 5% over 10,000 cells needs p < 5e-6;
every Bonferroni-adjusted p = 1. About 94 cells >= 3 are expected
by chance alone; 81 observed.

## Where the dependence actually lives (aggregated classes)

Observed vs independence-expected over all 4,137 transitions:

| class | obs | expected | ratio | z |
|---|---|---|---|---|
| next open = prev open | 476 | 414.8 | 1.148 | +3.01 |
| next open = prev close | 430 | 412.6 | 1.042 | +0.86 |
| next close = prev close | 387 | 415.2 | 0.932 | -1.39 |
| next close = prev open | 417 | 412.6 | 1.011 | +0.22 |
| exact jodi repeat | 49 | 42.2 | 1.162 | +1.05 |
| reverse jodi | 46 | 41.1 | 1.120 | +0.77 |
| next open = cut(prev open) | 434 | 413.1 | 1.051 | +1.03 |
| next close = cut(prev close) | 419 | 412.8 | 1.015 | +0.30 |

Only the known lag-1 open repeat stands out (and exact repeat is
its shadow: open repeats, close must also match). No cross-side,
reverse, or cut structure at jodi level. This is consistent with
the ank-level memory window (open memory exactly 2 draws, close
none) and adds nothing to it.

## Walk-forward

Expanding window, strictly prior data. Targets t >= 500 scored for
tuning, t >= 1000 reported (3,138 targets, labels 2016-05-14 to
2026-12-30). Models: uniform; **product** (open/close marginals
shrunk halfway to uniform, as `predictor.method_longrun`);
**product-mem** (product + open lag-1 and lag-2 ank x1.15 each,
renormalised — a simplified stand-in for the ensemble's memory, not
the full ensemble); **trans-unif** add-k, (count + k)/(row_n + 100k);
**trans-mem** Dirichlet, (count + alpha*q_t)/(row_n + alpha) with
q_t the product-mem prediction (alpha -> infinity recovers
product-mem exactly, isolating the incremental value of cell
counts). k/alpha chosen **online** at each target by cumulative
log-loss on already-scored targets only — no tuning on the reported
window. Top-k uses fractional credit under ties.

Pooled reported window (n = 3,138). Jodi break-even at 95x = 1.053%.

| model | log-loss | top-1 | top-5 | top-9 | mean top-1 p |
|---|---|---|---|---|---|
| uniform | 4.6052 | 1.00% | 5.00% | 9.00% | 1.000% |
| product | 4.6052 | 1.24% | 5.49% | 9.67% | 1.134% |
| product-mem | 4.6027 | 1.40% | 6.37% | 10.62% | 1.251% |
| trans-unif (online k) | 4.6052 | 0.91% | 4.56% | 8.10% | 1.006% |
| trans-mem (online alpha) | 4.6027 | 1.40% | 6.37% | 10.66% | 1.251% |

Era blocks (log-loss / top-5 / top-9):

| block | n | product | product-mem | trans-unif | trans-mem |
|---|---|---|---|---|---|
| older (t 1000-2929) | 1,930 | 4.6049 / 5.42 / 10.18 | 4.6029 / 6.48 / 10.37 | 4.6053 / 4.33 / 7.55 | 4.6029 / 6.50 / 10.40 |
| prior 604 | 604 | 4.6061 / 4.80 / 8.77 | 4.6049 / 4.64 / 9.60 | 4.6052 / 5.54 / 9.27 | 4.6050 / 4.55 / 9.52 |
| prior 302 | 302 | 4.6059 / 5.63 / 8.44 | 4.5978 / 7.62 / 12.91 | 4.6051 / 3.93 / 8.68 | 4.5978 / 7.62 / 13.25 |
| last 302 | 302 | 4.6049 / 7.12 / 9.44 | 4.6019 / 7.95 / 11.92 | 4.6053 / 4.68 / 8.68 | 4.6019 / 7.95 / 12.09 |
| last 1,208 | 1,208 | 4.6057 / 5.59 / 8.86 | 4.6024 / 6.21 / 11.01 | 4.6052 / 4.92 / 8.97 | 4.6024 / 6.17 / 11.09 |

Key readings:

- **Online tuning rejects the matrix.** At every one of the 3,138
  reported targets it chose the largest grid value (k = 300,
  alpha = 100,000; cell counts get weight row_n/(row_n+alpha)
  ~ 0.04%). Fixed-grid log-loss improves monotonically with
  shrinkage over the whole grid (trans-mem alpha 1 -> 100,000:
  6.836 -> 4.6027; trans-unif k 0.01 -> 300: 6.836 -> 4.6052).
  There is no interior optimum; the optimum is the prior itself.
- **Raw-count ranking hurts.** Trans-unif's ranking is invariant to
  k, and its top-1/5/9 (0.91/4.56/8.10%) all sit *below* uniform
  (1/5/9%) pooled and in the last 1,208. Small-alpha trans-mem is
  the same story (top-9 8.86% for alpha <= 100). Yesterday's jodi
  row history is worse than no information for ranking.
- **Trans-mem = product-mem.** Paired log-loss difference
  +0.00002 +- 0.00002 pooled — the residual jitter of alpha =
  100,000, not signal. Its top-9 edge (+0.04pp pooled, ~1 hit) is
  tie-break noise and flips sign across blocks (prior 604: 9.52
  vs 9.60).
- Product-mem beats product on log-loss in every block (paired
  diff product - product-mem +0.00250 +- 0.00221 pooled), which is
  just the known open memory showing up at jodi level, as expected.
  Its pooled top-1 hit rate 1.40% (44/3,138; 95% CI roughly
  0.99-1.81%) and mean top-1 p 1.251% sit above the 1.053%
  break-even, but this is **not** new evidence of a profitable
  jodi: the x1.15 tilts and marginal structure were derived from
  this same history (winner's curse, cf. adversarial review
  2026-12-29), the CI includes break-even, and era top-1 ranges
  1.16-2.32%. The honest statement remains the standing one: top
  jodi is around break-even at 95x, not clearly above it.

## Verdict

No transition-matrix term, at any shrinkage, in any era. The
100x100 matrix contains exactly one real signal — diffuse open
repeat — already captured by the ensemble + lag-2 tilt at ank
level, and cell-specific deviations are indistinguishable from
noise by permutation, bootstrap, split-half, and walk-forward.
Jodi ranking should stay the product of the ank model. No model or
logged-pick change; coordinator to commit/push.
