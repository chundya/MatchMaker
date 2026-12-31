# Jodi distribution fingerprints (2026-12-31)

Jodi workstream 4/5. Script: `pattern-math/jodi_fingerprint_test.py`
(~30 s, fixed seeds). Data: `pattern-math/data/kalyan.csv`, 4,138 valid
draws (3-digit pannas both sides), 2012-12-31 to 2026-12-30 in file
(sequence) order. Anks are derived from panna digit sums, not the jodi
column, which disagrees with the pannas in 35 valid rows.

## Headline

The static jodi distribution shows **no fingerprint**: it is consistent
with uniform over the 100 jodis and, more precisely, with independent
open/close anks at their observed marginals — if anything it is
*over-even* (counts more uniform than chance typically produces, which
is the anti-exploitable direction). The one anomaly is temporal:
same-jodi gaps cluster at short lags with a few extreme long gaps, but
the short-gap excess lives in the first two eras and is absent in the
most recent era, so it does not support any current adjustment.
**No model change**: jodi probabilities remain the product of the ank
probabilities; no double/red/family tilt, no due-jodi boost.

## Definitions

Repo convention (`guessing-methods-research.md`,
`least-bet-popularity-research.md`):

- **Double / full-red**: open = close (00, 11, …, 99) — 10 jodis.
- **Half-red / cut**: |open − close| = 5, i.e. close = cut(open)
  (05, 16, 27, 38, 49, 50, 61, 72, 83, 94) — 10 jodis. This is the
  "difference 5" class.
- **Red (total)**: doubles + half-reds — 20 jodis.
- **Cut family**: {ab, a+5 b, a b+5, a+5 b+5} (mod 10); representatives
  a, b ∈ 0..4 partition the 100 jodis into 25 families of 4 (reverse
  jodis are not merged).

## Uniformity and marginals

- 100 jodis vs uniform (expected 41.38/cell): χ² = 83.2, df 99,
  **p = 0.87**.
- Open marginal vs uniform: χ² = 11.2, df 9, p = 0.26
  (1 rarest at 9.04%, 9 commonest at 10.92%).
- Close marginal vs uniform: χ² = 15.7, df 9, p = 0.07
  (1 commonest at 11.26%, 2 at 10.75%, 9 rarest at 9.33%).

So what little non-uniformity exists sits in the known ank marginals,
not in the pairing.

## Doubles, half-reds, reds

| class | observed | uniform | independence exp. | z vs indep. |
|---|---|---|---|---|
| doubles (full-red) | 422/4,138 = 10.20% | 10% (binom p = 0.66) | 9.97% (412.7) | +0.48 |
| half-reds (diff 5) | 412/4,138 = 9.96% | 10% (p = 0.96) | 10.02% (414.4) | −0.13 |
| reds (total) | 834/4,138 = 20.15% | 20% (p = 0.80) | 19.99% (827.2) | +0.27 |

No suppression of salient jodis (consistent with the 2026-12-23
double-jodi test). Largest per-jodi deviations inside the classes are
unremarkable: 33 is the commonest double (49 vs 41.5 expected), 50 the
rarest half-red (28 vs 40.7).

## Cut families (25 × 4)

- Vs uniform 4% each (expected 165.5): χ² = 11.8, df 24, **p = 0.98**.
- Vs independence (mod-5 marginal products): χ² = 6.4, df 16, p = 0.98.
- Top family {01,06,51,56}: 186 (4.49%, independence exp. 177.7);
  bottom {13,18,63,68}: 149 (3.60%, exp. 159.3).
- Family-count sd is 8.8 vs 12.6 expected under uniform multinomial —
  again over-even. Simulated uniform extremes: max mean 191.3
  (P(sim max ≥ 186) = 0.82), min mean 140.7 (P(sim min ≤ 149) = 0.96).

No family is hot or cold beyond chance; family-based jodi selection
has nothing to price.

## Open × close independence

- χ² = 57.8, df 81, **p = 0.98**; G = 59.8, p = 0.96.
- Mutual information = 0.00722 nats (0.01042 bits), *below* the
  permutation null mean of 0.00983 nats (20,000 shuffles of close;
  permutation p = 0.97 for MI, 0.98 for χ²). Miller–Madow corrected
  MI is negative, i.e. zero. Cramér's V = 0.039.
- Largest standardised residual: 13 (22 observed vs 36.2 expected,
  −2.35). Only 1 of 100 cells has |residual| > 2, vs ~4.6 expected
  under independence; residual sd 0.76 vs ~0.9 expected.

Knowing the open ank tells us nothing measurable about the close ank
at jodi level (the known close-given-open effect is at panna-digit
overlap level and does not surface here). The model's product-of-anks
jodi probabilities are the right form.

## Most/least frequent jodis vs simulated extremes

Top: 31:56 (independence exp. 48.3), 51:54 (48.6), 58:52 (43.7),
04:51 (43.7), 52/62/97/91/06:50. Bottom: 13:22 (36.2), 10:25 (35.2),
50:28 (40.7), 47:29, 86/36:30.

20,000 multinomial simulations at n = 4,138:

| null | max: obs 56 | min: obs 22 | range: obs 34 |
|---|---|---|---|
| uniform | sim mean 58.4, P(≥56) = 0.84 | sim mean 26.2, P(≤22) = 0.06 | sim mean 32.2, P(≥34) = 0.34 |
| product of marginals | sim mean 61.1, P(≥56) = 0.97 | sim mean 24.8, P(≤22) = 0.16 | sim mean 36.3, P(≥34) = 0.73 |

The most frequent jodi in 14 years (31 at 1.35%) is *less* frequent
than the maximum a purely uniform process typically produces. There
is no evidence any specific jodi's true rate exceeds the
product-of-marginals value (whose static maximum, 91 at ~1.23% from
open-9 × close-1 marginals, is already captured — with shrinkage — by
the ank model). Jodi 13's low count is the only mildly unusual tail
(P ≈ 0.06 for the minimum under uniform), exactly the kind of extreme
expected when scanning 100 cells.

## Era stability

Six consecutive sequence blocks of ~690 draws (date labels approximate;
some source weeks are wrong-year labelled). p-values are χ² tests
within each era.

| era | doubles | half-red | red | unif. p | indep. p | family p | berij p |
|---|---|---|---|---|---|---|---|
| 1: 2012-12-31..2015-05-05 | 9.87% | 9.58% | 19.45% | 0.89 | 0.89 | 1.00 | 0.83 |
| 2: 2015-05-06..2017-08-12 | 10.45% | 9.58% | 20.03% | 0.90 | 0.73 | 0.55 | 0.76 |
| 3: 2017-08-14..2019-12-28 | 10.74% | 10.60% | 21.34% | 0.73 | 0.50 | 0.98 | 0.75 |
| 4: 2019-12-30..2022-06-04 | 10.16% | 10.16% | 20.32% | 0.87 | 0.74 | 0.96 | 0.99 |
| 5: 2022-06-06..2024-09-10 | 10.01% | 10.45% | 20.46% | 0.68 | 0.51 | 0.92 | 0.66 |
| 6: 2024-09-11..2026-12-30 | 9.96% | 9.38% | 19.34% | 0.88 | 0.87 | 0.73 | 0.83 |
| last 302 | 10.26% | 9.60% | 19.87% | 0.31 | 0.41 | 0.69 | 0.60 |

Era × category homogeneity: doubles p = 0.99, half-reds p = 0.96,
reds p = 0.95, family p = 1.00, berij p = 0.99, full jodi (100 cells)
p = 0.97, open p = 0.91, close p > 0.999. Nothing drifts; the
consistently high p-values are the same over-evenness seen above
(these tests are correlated, so they are one observation, not eight).

## Sum, difference, berij

χ² vs the independence expectation from the marginals (df not reduced
for fitted marginals, so conservative):

| statistic | χ² | df | p vs indep. | p vs uniform-jodi |
|---|---|---|---|---|
| sum o+c (0..18) | 8.3 | 18 | 0.97 | 0.95 |
| difference c−o (−9..9) | 12.5 | 18 | 0.82 | 0.53 |
| berij (o+c) mod 10 | 5.4 | 9 | 0.80 | 0.80 |
| difference (c−o) mod 10 | 6.3 | 9 | 0.71 | 0.72 |

Berij shares run 9.35–10.68% against a flat 10% independence
expectation. Era-level sum/difference χ² vs within-era independence:
sum p = 0.77–0.94, difference p = 0.43–0.99 across the six eras.
Count/berij-based jodi selection has no signal to exploit.

## Gap distribution (the one anomaly)

4,038 completed same-jodi gaps. Under a geometric(p = 0.01) the mean
gap is 100 and median 69; observed mean 97.1 (finite-window completed
gaps are biased low — simulations are the reference), median 68,
sd 103.7. Per-draw hazard by gap band: 1.24% at gap 1, 1.23% at
gaps 2–5, 1.21% at 6–10, then 1.02–1.05% from gap 11 to 200. So
repeats bunch inside ~10 draws, and beyond that the hazard is flat —
an overdue jodi is not "due" (gap > 200 share 12.51%, matching the
null's 12.71%).

Against 1,000 simulated sequences under three nulls — uniform jodis,
independent marginals, and circular shifts of the close sequence
(which preserve both ank sequences exactly, including ank memory and
era drift, breaking only the same-day pairing):

| statistic | observed | shift-null mean [95% range] | obs. percentile |
|---|---|---|---|
| gap ≤ 10 share | 11.57% | 10.38% [9.61, 11.22] | 100 |
| gap sd | 103.7 | 96.5 [93.8, 99.3] | 100 |
| max completed gap | 1,446 (jodi 13) | 843 [673, 1,128] | 100 |
| max overdue at end | 1,032 (jodi 86) | 524 [369, 796] | 100 |
| gap = 1 share | 1.24% | 1.12% [0.84, 1.44] | 81 |
| median gap | 68 | 68.6 [67, 71] | 45 |

Uniform and independent-marginal nulls give near-identical results.
Pooled exact-jodi repeat rate at lags 1–10 is 1.20% vs 1.07%
shift-null (percentile 99 of 300 shifts); lags 1–2 alone are
unremarkable (percentile ~80) because known ank memory explains them
(open repeat 11.53% at lag 1, 11.73% at lag 2; product-of-sides
predicts 1.09%/1.16% exact-jodi repeats vs 1.21% observed).

But the excess is **era-concentrated**. Gap ≤ 10 share by era vs
circular-shift null: era 1: 14.07% vs 12.03% (pctile 96), era 2:
13.33% vs 10.44% (pctile 99.7), era 3: 10.74% vs 10.11% (75),
era 4: 11.16% vs 9.76% (92), era 5: 10.58% vs 9.79% (79), era 6:
9.87% vs 10.43% (31). The clustering is an early-data phenomenon
that has faded to nothing in the most recent ~690 draws. Longest
completed gaps: 13:1,446, 44:1,130, 22:848, 77:831, 75:821, 50:813.
Most overdue at dataset end: 86 (1,032 draws, last seen ~2023-07),
29 (543), 41 (442), 10 (432), 61 (396).

Interpretation: some jodis ran hot/cold for long stretches in the
early data (time-heterogeneity), or early chart transcription/
ordering artefacts cluster repeats; either way it is not present in
recent data at a strength that could be priced, and the flat hazard
beyond gap 10 explicitly rejects due-jodi logic for 86. This was
also found by scanning many statistics, so its all-history
significance overstates the evidence; the era split is the honest
summary.

## Implications

- Jodi grid probabilities = product of open/close ank probabilities
  stands, now directly verified (independence p = 0.98, MI ≈ 0).
- No penalty or boost for doubles, half-reds, reds, families, berij
  or sum/difference classes — all sit on their independence
  expectations in every era.
- No due/overdue jodi effect: hazard flat at ~1.02% beyond gap 10;
  86's 1,032-draw absence is a tail event of the same early/late
  heterogeneity, not a reason to raise its probability.
- The over-evenness (χ² p-values 0.87–0.98 across correlated static
  tests, top count below the uniform-simulated max) means historical
  jodi frequencies, if anything, *overstate* how concentrated the
  true distribution is; shrinkage toward product-of-marginals is
  well justified.
