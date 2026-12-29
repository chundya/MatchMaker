# Sequence / memory structure beyond lag-2 — 2026-12-29

Workstream 1 of the parallel programme approved 2026-12-29.
Script: `pattern-math/sequence_memory_test.py` (run from `pattern-math/`).
Dataset: 4,136 valid draws in sequence order through 2026-12-28.
Current model: ensemble (shrunk long-run freq w2 + digit-taste family w1
+ open-repeat w1) + lag-2 open tilt x1.15 adopted 2026-12-28. The
walk-forward proxy replicates `predictor.ensemble` exactly (asserted
equal at sampled indices) using prefix counts.

**Headline:** no predeclared candidate beyond lag-2 passes. Markov
order 1-3, streaks, hot windows, due-boosts and cross-side lags are
null or harmful. One **post-hoc** finding does pass every check thrown
at it: the close ank last seen exactly **4 or 8 draws ago** returns at
11.7% (vs ~10.0% expected), and tilting those anks x1.10 improves
close log-loss in 8/8 era blocks and ank@3 by +1.9pp pooled. It was
discovered in this scan, so adoption is a coordinator/Akshay decision
(see Decision), but the evidence is at least as strong as the lag-2
adoption precedent.

## Design (predeclared before first run; sections 7-9 post-hoc)

- Hazard profile gap 1..14, 15+ both sides (gap g = ank last appeared
  g draws ago on that side; expected rate composition-adjusted to the
  bucket's ank mix, ~10.0% throughout), lag-repeat 1..14, cross-side
  lags, conditional entropy / mutual information, run-length and
  hot-window hazards.
- Markov order 0/1/2/3 walk-forward, strict expanding window,
  hierarchical backoff alpha=20, blocks last302 / prior302 / prior604 /
  older1208 (pooled 2,416). Uniform baseline log-loss 2.3026, @3 30%,
  @1 10% (realised uniform @3 is a tie-break artifact, 29.1% open /
  30.7% close; use the theoretical 30%).
- 14 predeclared candidate tilts (x1.10 unless stated) on the ensemble.
  Adoption bar: pooled delta log-loss <= -0.001 AND pooled delta @3 > 0,
  log-loss improves in >=3/4 blocks, @3 not worse in >=3/4 blocks.
- Multiple testing: ~100 rates/z values printed; ~5 |z|>1.96 expected
  by chance, Bonferroni |z| ~ 3.5. Lag-1/lag-2 open are prior
  findings. Post-hoc sections (extra tilts, placebos, permutation
  family-wise null) are labelled as such in script and below.

## 1. Hazard profile (all history; expected ~10.0% every bucket)

| gap | open rate (z) | close rate (z) |
|---|---|---|
| 1 | 11.54% (+3.2) | 9.43% (-1.3) |
| 2 | 11.76% (+3.5) | 10.12% (+0.2) |
| 3 | 9.64% (-0.7) | 9.33% (-1.3) |
| 4 | 9.30% (-1.3) | **11.68% (+3.1)** |
| 5 | 9.95% (-0.1) | 9.40% (-1.1) |
| 6 | 9.79% (-0.4) | 10.00% (-0.0) |
| 7 | 10.44% (+0.7) | 10.52% (+0.8) |
| 8 | 10.20% (+0.3) | **11.67% (+2.5)** |
| 9 | 9.57% (-0.6) | 10.03% (+0.0) |
| 10 | 10.13% (+0.2) | 9.87% (-0.2) |
| 11 | 9.64% (-0.5) | 9.67% (-0.4) |
| 12 | 10.51% (+0.6) | 9.37% (-0.7) |
| 13 | 8.47% (-1.7) | 10.25% (+0.3) |
| 14 | 10.61% (+0.7) | 11.13% (+1.3) |
| 15+ | 9.15% (-2.7) | 9.58% (-1.2) |

Open: the known two-draw memory window (gaps 1-2), then flat, with
long-absent anks suppressed (gap 15+ 9.15%, both eras: prior 9.25%
z-1.9, last1208 8.93% z-1.9) — anti-due, not due. Close: no gap-1/2
memory, but gaps 4 and 8 elevated in both eras (gap4: prior 11.52%
z+2.3, last1208 12.04% z+2.0; gap8: prior 11.65% z+2.1, last1208
11.70% z+1.4). Everything else is within noise. Era detail in script
output.

## 2. Lag-repeat and cross-side rates (all history, expected ~10.0%)

Open=open lags 1-14 (%): 11.54, 11.73, 9.90, 10.07, 10.05, 9.90,
10.78, 10.95, 10.78, 10.40, 9.53, 10.43, 9.97, 10.41. Beyond lag 2
only lag 8 reaches z+2.0, prior-era driven (last1208 10.76% z+0.8);
lag 3/4 — the contiguous extension of the memory window — are flat
(9.90% / 10.07%). The open memory window really is exactly 2 draws.

Close=close lags 1-14 (%): 9.43, 9.89, 9.75, 10.89, 9.85, 9.42,
10.10, 11.00, 10.25, 9.99, 9.87, 9.46, 10.74, 10.12. Lags 4/8 mirror
the hazard peaks diluted by intervening repeats; no short-lag memory.

Cross-side: close = same-day open 10.18% (z+0.4), close = yesterday's
open 10.21% (z+0.5), open = yesterday's close 10.30% (z+0.7) — all
null. Close = open 3 draws ago 10.94% (z+2.1) is recent-driven
(last1208 12.50% z+2.9, prior 10.29% z+0.6): watch-only, see §6.
Open = close lag 6 suppression (8.93%, z-2.2) is prior-driven and
absent recently (9.85%): noise.

## 3. Entropy / mutual information / transition independence

H(open)=2.3023, H|1=2.3042; H(close)=2.3018, H|1=2.3039 (nats,
Miller-Madow; uniform 2.3026). Conditioning on yesterday buys nothing
measurable. Order-2/3 plug-in conditional entropies (e.g. H|3=1.56
all-history, 0.76 last1208) are sparse-cell estimator artifacts —
3,366 nonempty cells of 10,000 at N=4,136 — and are contradicted by
walk-forward log-loss below; do not quote them as structure.
Bias-corrected MI at lags 1-7 is ~0 or negative all-history both
sides (open lag2 +0.0026 is the largest); a few recent-era MI values
(open lag4 +0.0125, close~open lag1 +0.0113, last1208) do not survive
walk-forward. Transition-table independence: open chi2=66.7 df81
p~0.87, close chi2=63.9 p~0.92 (last1208 p~0.83 / 0.61). Identity-
specific transitions (ank A tends to follow ank B) are null; the only
transition structure is the diagonal repeat on open, already modelled.

## 4. Streaks, runs, hot windows

Open repeat given current run length 1/2/3+: 11.54% / 11.85% / 9.09%
(n=3,658/422/55) — continuation does not strengthen with run length;
triple repeats 1.33% vs 1.01% expected is just lag-1+lag-2 compounded.
Close: 9.61% / 7.22% / 13.33% (n=3,745/360/30), triple 0.73% vs 1.01%
— if anything anti-streak at run 2, small n. Hot window (ank seen c
times in previous 3): open c=0 9.62%, c=1 11.04%, c=2 11.22%, c=3
9.09% — the 2-draw memory restated, no extra heat at c>=2. Close
windows flat (c=0 10.14%, c=1 9.57%, c=2 10.10%). Window-6 same story.
No streak/hot tilt is justified (tested in §6 anyway: null).

## 5. Markov walk-forward vs current ensemble (pooled 2,416)

| side | model | log-loss | ank@3 | ank@1 |
|---|---|---|---|---|
| open | uniform | 2.3026 | 30%* | 10.31% |
| open | markov0 (marginal) | 2.3041 | 30.38% | 10.72% |
| open | markov1 | 2.3194 | 30.22% | 9.23% |
| open | markov2 | 2.3686 | 30.17% | 10.43% |
| open | markov3 | 2.3942 | 30.17% | 9.89% |
| open | **ensemble** | **2.3001** | **33.49%** | **12.09%** |
| close | uniform | 2.3026 | 30%* | 9.23% |
| close | markov0 | 2.3032 | 31.79% | 10.97% |
| close | markov1 | 2.3195 | 29.22% | 10.10% |
| close | markov2 | 2.3791 | 29.84% | 9.64% |
| close | markov3 | 2.4081 | 29.88% | 9.06% |
| close | **ensemble** | **2.3023** | **31.91%** | **10.97%** |

*theoretical coverage baseline. Block detail in script output; Markov
log-loss is worse than uniform in every block both sides at every
order >=1, and worsens with order. This is not under-smoothing:
alpha=100 / 400 Markov-1 sensitivity (post-hoc) gives pooled log-loss
2.3140/2.3079 open, 2.3138/2.3074 close — still worse than uniform and
the ensemble. Markov @3 sits at the 30% coverage baseline: no usable
identity-level sequence structure. Ensemble block @3: open
35.10/35.43/33.94/32.37, close 33.11/33.44/30.46/31.95
(last302/prior302/prior604/older1208).

## 6. Predeclared candidate tilts — all fail the bar

Pooled delta log-loss / delta @3 vs ensemble, blocks improving:

| candidate | dll | d@3 | dll<0 | d@3>=0 |
|---|---|---|---|---|
| open lag3 x1.10 | +0.0007 | -0.37pp | 1/4 | 2/4 |
| open lag4 x1.10 | +0.0010 | -1.24pp | 0/4 | 1/4 |
| close lag1 x1.10 | +0.0010 | -0.87pp | 0/4 | 1/4 |
| close lag2 x1.10 | +0.0005 | -0.29pp | 2/4 | 2/4 |
| open = prev close | -0.0002 | +0.04pp | 1/4 | 2/4 |
| close = prev open | -0.0001 | +0.29pp | 3/4 | 3/4 |
| due>=10 open | +0.0019 | -2.61pp | 0/4 | 0/4 |
| due>=10 close | +0.0021 | -3.23pp | 0/4 | 0/4 |
| hot3 open | -0.0000 | 0.00pp | 2/4 | 4/4 (=0) |
| hot3 close | +0.0002 | -0.29pp | 3/4 | 2/4 |
| streak2 open | +0.0000 | 0.00pp | 2/4 | 4/4 (=0) |
| streak2 close | +0.0003 | -0.21pp | 2/4 | 2/4 |
| markov1 blend open | +0.0025 | -2.07pp | 0/4 | 0/4 |
| markov1 blend close | +0.0019 | -1.49pp | 0/4 | 1/4 |

Clean nulls: lag3/lag4 open (recent blocks flatter, older blocks
reverse), close short memory, cross-side lag-1 both directions
(pooled dll ~0 but last302 hurts both), hot/streak (tilt never even
changes open top-3). Due-boost is actively harmful everywhere —
absent anks stay absent; gambler's-fallacy picks are the worst tested.
Markov blend harmful. **No predeclared model change.**

Post-hoc tilts: open gap15+ penalty x0.90 improves log-loss pooled
(-0.0006) but worsens @3 (-0.70pp) — no. Close = open lag3 x1.10:
dll -0.0009, d@3 +0.91pp, 3/4 blocks each — just under the bar,
recent-driven hazard; watch-only.

## 7. Post-hoc: close gap-4/8 tilt — passes, with caveats

Tilting close anks whose last close appearance was exactly 4 or 8
draws ago (0-2 anks/day) by x1.10:

- Pooled 2,416: dll **-0.0020**, d@3 **+1.90pp** (close @3
  31.91% -> 33.82%, log-loss 2.3023 -> 2.3004). Passes the predeclared
  bar. All four blocks: dll -0.0005/-0.0015/-0.0025/-0.0022,
  d@3 +0.33/+1.99/+1.32/+2.57pp. Split into eight 302-blocks:
  dll negative **8/8**, d@3 positive 7/8 (one -1.32pp block still had
  dll -0.0010).
- Separately: gap4 alone dll -0.0011 d@3 +0.95pp; gap8 alone
  dll -0.0008 d@3 +1.32pp. Factor sensitivity: x1.05 dll -0.0011,
  x1.15 -0.0026, x1.20 -0.0029, d@3 +1.90pp at every factor (same
  top-3 swaps). Observed hazard ratio 11.67/10.01 = 1.17, but x1.20
  is tuned on the same data; x1.10 is the conservative choice.
- Placebos: single-gap tilts for gaps 1-14 both sides — close gaps 4
  and 8 are the only ones with dll <= -0.0008 and d@3 >= +1.0pp
  (next best close d@3 +0.3pp; all open gaps |dll| <= 0.0004 except
  known lag1/2 already in the model).
- Permutation family-wise null (1,000 shuffles of the close sequence,
  seed 20261229): observed max-gap z=3.01, family-wise p=0.028;
  max-pair (all 91 gap pairs) z=3.85, p=0.002. The scan that found it
  is priced in, within the close-hazard family. Programme-wide search
  space is larger than that family, so true p is higher — but even
  10x this family leaves the pair notable.
- Not an artifact: weekday-adjusted expected hazard leaves z at
  +3.1/+2.5; all 10 anks elevated (10.4-13.0%); all 6 weekdays
  elevated (10.5-13.1%); exact close-panna repeat at lag4/8
  (0.53%/0.61%) shows no duplication spike vs lag1/2 (0.46%/0.58%);
  both era halves elevated (§1).
- Against: discovered post-hoc in the same data used to evaluate it
  (era blocks are consistency checks, not clean confirmation); no
  known mechanism (gap12 is flat, so it is not a multiples-of-4
  cycle; close had no other memory); programme-wide multiplicity.

## Decision

- **No change** from anything predeclared: Markov (any order/blend),
  lag3/4, close lag1/2, cross-side lag1, due, hot, streak are null or
  harmful. Open memory window is exactly 2 draws; identity-level
  transitions carry no information.
- **Close gap-4/8 x1.10 is a justified candidate** by the stated bar
  plus permutation/placebo/era scrutiny — evidence comparable to the
  lag-2 open tilt when it was adopted (all-block improvement, hazard
  ~11.7% vs ~10.0%, tilted ank above the ~10.5% break-even at 9.5x).
  Difference: lag-2 extended a known effect; this one has no
  mechanism and was scan-discovered. Options for coordinator/Akshay:
  (a) adopt x1.10 (not the tuned x1.20) with the same prospective
  caveat recorded for lag-2, letting the scoreboard test it live;
  (b) hold and re-check the hazard rate on future draws in a later
  grind before adopting. This workstream did not edit the predictor.
- Watch-only: close = open lag3; open gap15+ suppression (log-loss
  only). Revisit only if future data strengthens them.
