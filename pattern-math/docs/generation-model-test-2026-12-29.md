# Operator fingerprint / generation model — 2026-12-29

Workstream 2 of the parallel programme. Script:
`pattern-math/generation_model_test.py` (~65s, seeded simulations).
Data: 4,136 valid draws (both pannas 3-digit; 15 malformed/partial rows
excluded, as elsewhere), split by date label pre-2020 (n=2,069) /
post-2020 (n=2,067). Candidates fitted by exact maximum likelihood over
the 220 pannas, separately by side × era; simulation (2,000 replicated
datasets per era) only for sampling distributions of fingerprint
discrepancies.

- (a) independent digits, taste weights w_d
- (b) 40-card pot without replacement (4 copies/digit, no parameters);
  (b′) sensitivity: pot with taste-weighted copies
- (c) picker repeat-avoidance: P ∝ mult · Πw_d · r^(#equal pairs)
  (SP ×1, DP ×r, TP ×r³)
- (d) independent digits + explicit type rejection:
  P ∝ mult · Πw_d · a_DP / a_TP (a = acceptance rate under
  reject-and-redraw). (d) nests (c) at a_TP = a_DP³.
- (e) same-day overlap avoidance on (d) marginals:
  P(open,close) ∝ P_open·P_close·s_k, k = multiset digit overlap
  (k=3 ⟺ identical panna).

Guard against tautology: (d) matches digit marginals and type mix by
construction (its sufficient statistics). The discriminating evidence
is likelihood ratios, ank marginals, pair co-occurrence beyond
same-digit pairs, overlap, DP clustering, parameter stability, and
out-of-era log-loss.

## Verdict

The marginal fingerprint is **(d): taste-weighted digits with graded
type rejection — mild DP rejection, ~90% TP rejection** — plus, since
2020, **(e) in a specific shape: close avoids sharing ≥2 digits with
open and never repeats it exactly**. No physical sampling scheme
(40-card pot at any copy count) fits, and pairwise repeat-aversion (c)
is rejected in favour of an extra TP-specific penalty. One fingerprint
remains unexplained by all five: DP clustering across adjacent slots,
which behaves like a slowly wandering latent DP propensity and is
currently reversed in the last 302 draws, so it is not exploitable.
Ank marginals are uniform under every candidate and in the data
(chi2 p = 0.21–0.38 in all four era×side cells): generation structure
lives at panna level and washes out at ank level, as before.

## 1. Marginal fits

Log-likelihood per panna (higher better); (d) parameters with bootstrap
90% intervals in §5.

| cell | (a) indep+taste | (b) 40-card | (b′) pot+taste | (c) picker r | (d) rejection |
|---|---|---|---|---|---|
| pre open | −5.2787 | −5.2807 | −5.2729 | −5.2727 (r=0.80) | **−5.2718** (aDP 0.83, aTP 0.27) |
| pre close | −5.2968 | −5.2990 | −5.2964 | −5.2944 (r=0.87) | **−5.2897** (aDP 0.95, aTP 0.09) |
| post open | −5.2901 | −5.2940 | −5.2881 | −5.2868 (r=0.85) | **−5.2825** (aDP 0.92, aTP 0.09) |
| post close | −5.2686 | −5.2580 | −5.2562 | −5.2564 (r=0.72) | **−5.2545** (aDP 0.75, aTP 0.09) |

- (d) has the best log-likelihood in all four cells. Likelihood ratios:
  (a)→(d) 2Δll = 28–59 (2 df) per cell — type rejection is real, not
  taste. (c)→(d) 2Δll = 3.7 / 19.5 / 17.7 / 7.8 (1 df): TP needs a
  penalty beyond pairwise repeat aversion in three cells clearly and
  the fourth (pre open, the cell with most TPs, 6) marginally. Pooled:
  open 18.2, close 25.7. A human picker who merely dislikes repeats
  (c) under-suppresses TP; the operator/software specifically avoids
  triple pannas, accepting only ~9% of them post-2020 both sides
  (pre-2020 open 27%, close 9%).
- (b) 40-card pot: rejected on fingerprints even where its
  log-likelihood is respectable (post close, where the SP share 77.9%
  happens to sit near the pot's 77.7%). It predicts digit marginals
  uniform (observed max deviation 0.6–1.0pp, e.g. open 9 at 10.6–11.0%,
  1 at 9.0–9.4%), TP 8.4 expected per cell vs 2 observed in three of
  four cells, and open type mix 77.7/21.9 vs observed 75.9/23.8 (pre)
  and 74.2/25.7 (post). Copy-count profile (pooled): best k=5,
  ll/n −5.2824, still with TP 0.51% vs 0.15% observed; k=7 matches
  SP/DP (75.2/24.2) but TP 0.64%. **No symmetric pot fits TP**, as the
  draw-mechanism research predicted. Taste-weighted pot (b′) closes
  much of the gap to (c) but never beats (d).
- Taste weights: open side a stable high-digit gradient both eras
  (w1 ≈ 9.0–9.4%, w9 ≈ 10.6–11.0%, max/min ≈ 1.2); close flatter
  (max/min 1.1) with digit 1 elevated (10.1–10.2%). This is a picker/
  declarer digit taste, not bettor popularity (which would suppress
  popular digits under least-bet).
- AIC note: (b) occasionally wins AIC (post close) because (d) spends
  11 parameters, 9 of them taste. That is a parsimony statement, not
  a mechanism fit — (b)'s fingerprint failures above are decisive
  against a literal pot.

## 2. Fingerprints beyond the sufficient statistics

- **Ank marginals: null.** Every candidate implies ank ≈ 10.00% each
  (taste convolves away: implied range 9.97–10.02%). Observed ank
  chi2 vs (d): 12.0 / 9.8 / 10.5 / 11.6 on 9 df (p 0.21–0.38). The
  ank deviations the ensemble exploits (close 1 at 11.6% pre / 10.9%
  post, open 9 at 11.5% pre) are *not* generated by digit taste or
  type rejection; they are separate, small, and era-unstable.
- **Digit pairs:** same-digit pair share is matched by (c)/(d) by
  construction; adjacent-digit pair share (not fitted) matches (d)
  within simulation noise in both eras (obs 18.74/18.56% close vs sim
  18.35±0.49 / 18.60±0.48). No spacing/sequence taste beyond taste
  weights + type factors.
- **TP counts:** under (a) ~21 expected per era×side cell; observed
  6/2/2/2. Under (b) 8.4 per cell. Only (d)'s explicit aTP ≈ 0.09
  (post) reproduces 2.

## 3. Same-day overlap (e): a post-2020 regime, shape matters

Overlap k = 0/1/2/3, observed vs expected under independent (d)
marginals:

| era | obs % | exp % indep | fitted s (s0=1) | Δll vs indep |
|---|---|---|---|---|
| pre | 38.9 / 49.0 / 11.6 / 0.58 | 37.9 / 48.6 / 12.9 / 0.54 | 1, 0.98, 0.87, 1.05 | +1.9 (3 df, p=0.28) |
| post | 37.7 / 51.5 / 10.8 / 0.00 | 37.4 / 48.9 / 13.1 / 0.55 | 1, 1.05, 0.82, ~0 | +17.3 (3 df, p<0.0001) |

Pre-2020 exact repeats were normal (12 vs 11.0 expected); post-2020
zero vs 11.3 expected (s3 95% upper ≈ 0.27). The suppression is
**not geometric in k** (s^k fit: s=0.92, Δll only +3.1): sharing one
digit is slightly *favoured* (s1=1.05, overlap-1 excess z=+2.4 in
simulation), sharing two is penalised ×0.82, identical is banned.
That shape — avoid looking like a copy, not avoid the digits — reads
as a declarer/software rule ("don't declare a close panna that
resembles the open"), switched on around 2020, consistent with the
regime-detection break. It is already reflected in practice (exact
open panna excluded from close ranking); the quantified ×0.82 at k=2
is the same tilt the close-given-open module found improving
log-loss but not top-10/ank@3 recently, so no further change.

## 4. DP clustering: the unexplained fingerprint

P(close DP | open DP) vs P(close DP | open SP): pre 35.4% vs 23.2%,
post 25.8% vs 20.7%. Under (d)+(e) simulation the difference is
−0.3pp / −0.9pp (overlap avoidance slightly *anti*-clusters DP), so
observed +12.0pp / +5.1pp sits at z = +5.3 / +2.9. Lag-1 close DP
clustering post (z = +4.2) and positive DP-indicator autocovariance
at slot lags 1–6 (year-demeaned, both eras; 2 slots = 1 day) say this
is not a same-day copy rule: it looks like a **latent DP propensity
that wanders over days** (implied SD ≈ 14.5pp pre, 9.8pp post around
a ~24% mean), i.e. the DP acceptance rate aDP itself drifts — plausibly
declarer mood/personnel or a software parameter that is not constant.
Type-pair ratios confirm it is DP-specific (DP→DP obs/exp 1.35 pre,
1.17 post; SP→SP only 1.04/1.02). But it is unstable: last 302 draws
reverse it (close DP 18.6% after open DP vs 22.0% after open SP;
15.6% after previous close DP), exactly as the panna-transition and
regime modules found. A wandering-parameter state-space tilt is the
right model family if this is ever exploited; a fixed clustering tilt
is not justified, and none is adopted.

## 5. Parameter stability and out-of-era performance

Bootstrap 90% intervals for (d): aDP pre open [0.76, 0.90], pre close
[0.86, 1.02], post open [0.85, 0.99], post close [0.69, 0.82]. So the
DP-rejection burden **swapped sides around 2020**: pre-2020 the open
rejected DP (aDP 0.83) and close barely did (0.95); post-2020 open
barely does (0.92) and close rejects strongly (0.75). aTP ≈ 0.09 in
three cells, 0.27 pre open (interval [0.09, 0.46]). Out-of-era
log-loss (fit one era, test the other): (d) best in two of four
directions; pre→post close is won by the parameter-free pot (b)
(−5.2580 vs (d) −5.2624) because the close regime moved toward the
pot's SP share and pre-fitted (d) parameters went stale. Lesson:
refit (d) on recent data / shrink toward pooled; do not freeze
era-specific aDP.

## 6. Pricing implications (post-2020 (d), +(e) for jodi)

Per-panna probabilities and EV at the standing payout ranges
(return multiple per unit stake; >1 is +EV before caps/refusals):

| bet | prob avg (range) | EV avg | EV best panna |
|---|---|---|---|
| open SP (140–160×) | 0.618% (0.50–0.76) | 0.87–0.99 | 1.07–1.22 (569/679/579 ≈ 0.76%) |
| close SP | 0.649% (0.56–0.72) | 0.91–1.04 | 1.01–1.16 (478/789 ≈ 0.72%) |
| open DP (280–320×) | 0.285% (0.23–0.37) | 0.80–0.91 | 1.03–1.17 |
| close DP | 0.245% (0.20–0.28) | 0.68–0.78 | 0.79–0.90 |
| TP either (700–1000×) | 0.010% (0.008–0.013) | 0.07–0.10 | ≤0.13 |

- TP is catastrophic value: true rate ~0.10% per side vs 1% priced
  by independent digits; even at 1000× it returns ~10 paise per rupee.
- Top SP pannas sit at/above break-even *in the fitted model*, but
  bootstrap 90% interval for the top open panna is 0.69–0.83% and
  walk-forward top-10 hit rates (8.2% open / 6.5% close vs model
  top-10 mass 7.4% / 7.1%) say calibration is roughly right, not
  exact. Treat "least-bad, possibly ~fair at 150–160×" as the claim,
  not a proven edge; caps on loaded pannas would erase it.
- Ank/jodi: (d)+(e) implies max ank ≈ 10.02% (EV 0.95 at 9.5×) and
  max jodi ≈ 1.00% (EV 0.95 at 95×), double-jodi share 9.8%. The
  generation model gives **no ank or jodi edge**; any ank edge must
  come from the separate ank-level effects (frequency/repeat/
  consensus), not from panna generation.

## What changes

Nothing in the predictor. The existing panna model (type prior × digit
taste, normalised over 220) is algebraically the same family as (d)
— free type constants times taste product — so this work validates
its form and supplies interpretable parameters (aDP/aTP by era/side)
rather than replacing it. Justified refinements, for the parent
programme to schedule, not adopted here: (i) shrink/refit type
factors on recent data given the aDP side-swap; (ii) keep the exact
open panna excluded and k=2 overlap at ×~0.8 in close panna ranking
(already the practice); (iii) if DP clustering is revisited, model it
as a wandering latent aDP (state-space), never a fixed tilt — and
only prospectively, since the last 302 draws reverse it.
