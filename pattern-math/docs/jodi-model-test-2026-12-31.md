# Direct jodi model vs dependent product — 2026-12-31

Workstream 3/5. Script: `pattern-math/jodi_model_test.py`
(`cd pattern-math && python3 jodi_model_test.py`, ~30 s, deterministic).

## Question

The logged jodis are derived dependently: P(jodi) = P_ensemble(open ank)
× P_ensemble(close ank), ranked over the 100 jodis. Does modelling the
jodi **directly** — 100 candidate classes with jodi-level features — rank
the actual jodi into the top 3/5/9 more often, or with better log-loss?

## Method

- Data: 4,138 valid draws, 2012-12-31..2026-12-30 (file/sequence order).
  Target is the stored jodi column. In 35/4,138 draws (0.85%) the panna
  digit-sums disagree with the stored jodi; the ensemble sees panna anks
  exactly as in production, jodi features/target use the jodi column.
- Candidate-row logistic regression: each draw contributes 100 candidate
  jodis, one positive. One L2-penalised logistic model scores every
  candidate; scores are softmax-normalised within the draw. sklearn is
  not installed here, so the fit uses scipy L-BFGS on the same objective
  as sklearn `LogisticRegression(C=…)` (script uses sklearn if importable).
  A conditional-logit (softmax cross-entropy) refit in exploration gave
  near-identical numbers (e.g. λ=100: top-9 11.06%, LL 4.6056), so the
  formulation is not driving the result.
- 44 features per candidate, all from strictly prior history:
  - previous 1–3 jodis, each: same open, same close, exact repeat,
    reverse, cut open (+5), cut close, cut-exact, circular neighbour
    open, neighbour close (27);
  - gap since this exact jodi: log-gap, gap ≤ 7, gap > 200 (3);
  - this jodi's frequency over last 30/90/365/all draws (4);
  - weekday: this jodi's same-weekday rate, open/close ank same-weekday
    rates, open/close = weekday planet digit (5). (A raw weekday dummy
    is constant across candidates and cannot affect ranking.)
  - is-double, close = cut of open, open/close neighbours (3);
  - ank ensemble log-probabilities log P(open), log P(close) (2) —
    `predictor.ensemble` (shrunk all-history freq ×2 + digit-taste
    family ×1 + open-repeat ×1, lag-2 open tilt ×1.15), recomputed
    incrementally and verified identical to `predictor.ensemble`
    (max diff 3e-17 at sampled draws). Raw p and log-product alongside
    log p are exactly collinear and were dropped after a first run
    produced huge cancelling coefficients; same for reciprocal-gap
    alongside log-gap (corr −0.99).
- Walk-forward era blocks: expanding training window (features from draw
  400), refit at each boundary, test blocks of ~600 draws:
  1200–1800, 1800–2400, 2400–3000, 3000–3600, 3600–4138.
  Pooled test n = 2,938 draws, 2017-01-14..2026-12-30.
- Baselines on identical draws: uniform (top-3/5/9 = 3/5/9% in
  expectation, LL = ln 100 = 4.6052), product ranking, and the logged
  3×3 grid (top-9 only). Ablations: ank-probs-only logistic,
  jodi-features-only (no ank probs), direct at C = 1/0.1/0.01/0.001,
  and an exploratory geometric blend √(direct × product).

## Results (pooled, n = 2,938)

| model | top-1 | top-3 | top-5 | top-9 | log-loss | mean rank | pred. mass top-9 |
|---|---|---|---|---|---|---|---|
| uniform (expected) | 1.00% | 3.00% | 5.00% | 9.00% | 4.6052 | 50.5 | 9.00% |
| **product (current)** | 1.23% | **4.19%** | **6.77%** | **10.99%** | 4.6021 | 48.5 | 10.11% |
| direct C=1 | 1.36% | 3.54% | 6.19% | 10.38% | 4.6077 | 47.9 | 12.71% |
| direct C=0.1 | 1.29% | 3.57% | 6.16% | 10.45% | 4.6074 | 47.9 | 12.67% |
| direct C=0.01 | 1.26% | 3.57% | 5.79% | 11.06% | 4.6057 | 47.8 | 12.38% |
| direct C=0.001 | 1.06% | 3.34% | 5.58% | 10.59% | 4.6017 | 47.7 | 11.23% |
| ank-probs only | 1.02% | 4.02% | 6.57% | 10.69% | 4.6025 | 48.6 | 10.26% |
| jodi features only | 1.06% | 3.37% | 6.06% | 10.21% | 4.6089 | 48.1 | 12.66% |
| blend √(direct×product) | 1.36% | 3.68% | 5.89% | 10.79% | **4.6006** | 47.7 | 11.01% |
| logged 3×3 grid | — | — | — | 10.99% | — | — | — |

Paired differences vs product (mean ± SE, same draws):

- direct C=1: top-3 −0.65 ± 0.48 pp (z −1.35), top-9 −0.61 ± 0.74 pp
  (z −0.83), log-loss +0.006 ± 0.003 (z +1.60, worse).
- direct C=0.001 (strongest shrinkage): log-loss −0.000 ± 0.002
  (a wash), but top-3 −0.85 ± 0.48 pp (z −1.79), top-9 −0.41 ± 0.70 pp.
- jodi-features-only: log-loss +0.007 ± 0.004 (z +1.95, worse than
  product and worse than uniform 4.6052).
- blend: log-loss −0.002 ± 0.002 (z −0.90), top-3 −0.51 ± 0.45 pp,
  top-9 −0.20 ± 0.66 pp — better calibrated, worse at the top-k
  rankings we actually log.

Per-era (top-9 / log-loss), product vs direct C=1: direct's log-loss is
worse in **5/5 blocks** (4.6171/4.6087/4.6022/4.6061/4.6039 vs
4.6005/4.6030/4.6013/4.6050/4.6005); top-9 lower in 4/5 blocks
(11.33/9.33/10.67/9.67/10.97% vs 11.50/10.17/11.83/9.33/12.27%);
top-3 lower in 4/5. Last 302 draws (refit): product top-3/5/9 =
4.30/7.28/11.92%, LL 4.6016; direct 1.99/5.96/11.26%, LL 4.6023.

## Reading

- **The direct model does not beat the dependent product.** At every
  regularisation strength it is worse or equal on top-3/top-5, worse on
  log-loss except under very strong shrinkage (where it merely ties on
  log-loss while ranking worse), and it is badly overconfident:
  it assigns 12.4–12.7% predicted mass to its top-9 but hits 10.4–11.1%.
  The product assigns 10.11% and hits 10.99% (that gap is itself ~1.5σ
  of luck in this sample; predicted mass is the honest expectation).
- The jodi-level features carry no usable signal beyond the ank
  probabilities: without ank probs the model is worse than uniform on
  log-loss; with only ank probs it nearly reproduces the product
  (slightly worse — learned weights on log p distort the product form).
  Largest standardised coefficients in the final block are log-gap
  (−0.14, recently-seen jodis boosted — largely a proxy for intrinsic
  jodi rate) and log P(open) (+0.09); the lag/cut/reverse/neighbour
  flags are a long tail of small mostly-negative weights that spread
  probability without ranking power. This matches the earlier nulls:
  exact/reverse/cut transitions, double-jodi and close-given-open
  ank-relation tests all found nothing exploitable at jodi level.
- Break-even context: jodi pays 90–95×, break-even ≈ 1.05–1.11% per
  jodi. The product's predicted top-3 mass averages 3.44%/3 ≈ 1.15%
  per jodi and top-9 ≈ 1.12% — around break-even if the ensemble
  probabilities are calibrated, which is the same marginal picture as
  the ank side. The direct model's higher predicted mass is
  miscalibration, not edge.
- The blend's small log-loss gain (−0.0015) with worse top-k is not a
  basis to change the logged ranking; it was one of several variants
  examined, so selection bias applies.

## Decision

No model change. Keep the dependent product ranking (and the 3×3 grid,
which matched the product top-9 exactly at 10.99% pooled). Direct
100-class modelling of chart history adds variance, not signal — the
jodi is, as far as this data can tell, the product of its two anks.
