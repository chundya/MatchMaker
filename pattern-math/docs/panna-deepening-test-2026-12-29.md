# Panna deepening — 2026-12-29 (workstream 5)

Script: `pattern-math/panna_deepening_test.py` (~40s). Dataset: 4,136
valid draws through 2026-12-28. Joint model as in
`joint-panna-ank-model-2026-12-25.md` (type prior x digit taste tilted
to ensemble ank totals; ensemble now includes the 2026-12-28 lag-2 open
tilt). Three questions: (a) within type x ank uniformity after taste,
(b) sangam/panna pricing at quoted payouts, (c) close-given-open tilt
refinement. Payouts are gross multipliers; EV/unit = p x payout - 1.

## (a) Within type x ank cells: mostly uniform, two watch items

Method: condition on the observed type x ank cell counts (SP 12
pannas/ank, DP 9/ank, TP 1/ank so TP is degenerate here), split each
cell by digit-taste product. This removes type-mix and ank effects;
only the within-cell split is tested. Salient sets pooled over sides;
era blocks plus out-of-sample taste (fit before block) for last 1,208.

Salient pannas are **null** after taste, all history and last-1,208 OOS:

| set | all-history O/E (ratio, z) | last1208 OOS O/E (ratio, z) |
|---|---|---|
| 123 | 37/45.6 (0.81, -1.3) | 10/13.5 (0.74, -0.9) |
| 678 | 61/59.2 (1.03, +0.2) | 19/17.5 (1.09, +0.4) |
| 134 (143) | 53/47.9 (1.11, +0.7) | 8/13.4 (0.60, -1.5) |
| 018 (108) | 56/51.0 (1.10, +0.7) | 17/14.5 (1.17, +0.6) |
| sequences mod-10 (10) | 517/520.5 (0.99, -0.2) | 144/154.0 (0.94, -0.8) |
| straight seq 012-789 | 421/419.6 (1.00, +0.1) | 124/124.4 (1.00, -0.0) |
| SP arithmetic progression | 1042/1055.9 (0.99, -0.4) | 279/313.4 (0.89, -1.9) |
| SP cut-pair (x, x+5) | 2060/2077.9 (0.99, -0.4) | 628/614.7 (1.02, +0.5) |
| contains 0 / 7 / 9 | ratios 0.98 / 1.02 / 1.01 | 1.00 / 1.04 / 1.02 |
| DP single = pair+-1 | 420/408.6 (1.03, +0.6) | 127/116.7 (1.09, +1.0) |
| DP pair in {7,9,1} / {0,4,8} | 0.95 / 1.03 | 1.01 / 1.06 |
| DP contains 0 | 359/385.7 (0.93, -1.4) | 103/106.7 (0.97, -0.4) |

678's earlier elevation (61 vs ~50 under independent digits) is fully
explained by digit taste (high digits taste high); 123's suppression
mostly is. Sequences flip sign by era (prior604 ratio 0.80, last302
1.25; 678 prior604 2/8.0, last302 10/4.7) — noise, not a stable tilt.

Two deviations survive, both era-dependent:

1. **All-odd SP elevated**: 613/533.8, ratio 1.148, z +3.4 all
   history (open 326/268, close 287/266). But it is fading: by
   604-draw blocks the ratio runs 1.36, 1.20, 1.14, 1.07, 1.14, 1.06,
   1.08, and last-1,208 OOS is only 1.086 (z +1.1). All-even SP shows
   the same early pattern (1.45 in the first block) decaying to 0.89 —
   an early same-parity preference that is mostly gone. Mixed-parity
   SP classes sit at 0.97-0.99.
2. **DP-cut suppressed recently**: DP pannas whose single digit is the
   cut of the pair (005, 116, 227, ...) are 205/223.9 all history
   (0.92, z -1.3) but 38/63.3 in last 1,208 OOS (0.60, z -3.2), with
   every recent block at 0.59-0.63 and 604-blocks at 0.96-1.29 before
   2023-04, then 0.63 and 0.55. Same post-~2020/2023 regime flavour
   as the exact-repeat stop and close-DP fall, but discovered here
   among ~22 sets x several eras, so multiple-testing discount applies.

Global checks: within-cell chi-square (SP+DP, df 190, parametric
bootstrap) — all-history open p 0.055, close p 0.80; last1208 open
p 0.007, close p 0.25; last302 open p 0.32, close p 0.74. Split-half
residual correlation over 210 pannas r +0.150 (null sd 0.069): some
stable within-cell structure beyond taste, modest. Individual extremes
are near multiple-testing expectation (max |z| ~3 expected over 210):
most suppressed 258 (28 vs 54.3, z -3.6), 044 (7 vs 20.4), 166
(11 vs 24.8); most elevated 224 (33 vs 19.7, z +3.0), 026 (69 vs 48.7),
135 (69 vs 51.2). No single-panna action.

Walk-forward candidate tilts (factor from history only, shrunk,
applied to joint dist, last 1,208): all-odd boost helps open recent
blocks (last302 dll +0.0037, top-10 +1.3pp; prior302 +0.0006, +2.3pp)
but hurts prior604 top-10 (-2.3pp) and hurts close last302
(dll -0.0005, top-10 -2.0pp). DP-cut penalty gives dll +0.0003..+0.0010
on open, ~0 on close, and never changes top-10 (DP-cut pannas are
never near it). **No model change from (a)**; both are watch items,
and DP-cut pannas can simply be deprioritised in DP ranking/pricing.

## (b) Pricing: SP/DP-open and jodi clear under the model; full sangam and TP never

Next-draw joint model (open ank 0 at 11.25% via repeat + lag-2 boosts,
close ank 1 at 10.31%). Best pick per bet type:

| bet | best | model p | break-even payout | EV @ low/mid/high |
|---|---|---|---|---|
| SP open | 569 | 0.816% | 123x | +0.14 / +0.22 / +0.31 (140/150/160x) |
| DP open | 668 | 0.372% | 269x | +0.04 / +0.12 / +0.19 (280/300/320x) |
| TP open | 999 | 0.028% | 3,591x | -0.81 / -0.76 / -0.72 (700/850/1000x) |
| ank open | 0 | 11.25% | 8.9x | +0.07 @9.5x |
| SP close | 146 | 0.695% | 144x | -0.03 / +0.04 / +0.11 |
| DP close | 669 | 0.298% | 335x | -0.17 / -0.11 / -0.05 |
| TP close | 666 | 0.016% | 6,434x | -0.89 / -0.87 / -0.85 |
| ank close | 1 | 10.31% | 9.7x | -0.02 @9.5x |
| jodi | 01 | 1.160% | 86x | +0.04 @90x, +0.10 @95x |
| half sangam open-panna+close-ank | 569+1 | 0.084% | 1,189x | -0.16 / +0.01 / +0.18 (1000/1200/1400x) |
| half sangam close-panna+open-ank | 146+0 | 0.078% | 1,279x | -0.22 / -0.06 / +0.10 |
| full sangam | 569-146 | 0.0057% | 17,635x | -0.43 / -0.29 / -0.15 (10000/12500/15000x) |

Overlap-tilting the close leg of full sangam lifts p only to 0.0059%
(break-even 17,072x) — still above the 15,000x ceiling. **Full sangam
and TP are structurally bad at every quoted rate; half sangam clears
only at the top of its range (1400x) and only in the
open-panna+close-ank orientation.** SP close needs >=144x, DP close
never clears (needs 335x > 320x max), close ank never clears at 9.5x.

Type-average (random pick of the type, mid payout): SP -0.06/-0.05
(open/close), DP -0.17/-0.19, TP -0.80/-0.88 — the house edge plus
type avoidance. Top-10 panna basket average p is 0.751% open /
0.683% close (EV @150x +0.13 / +0.02). All of the apparent edge is
concentration: best ank x within-ank taste concentration. It is
fragile to the ank edge — 569 at 150x breaks even if open ank 0 is
really 9.2% instead of the model's 11.25% (within-ank split held
fixed), so these EVs inherit every doubt about the repeat/lag-2 boosts.

TP sensitivity: TP EV is -0.72 or worse under the model, empirical
all-history (open TP rate 0.193%, close 0.097%), empirical last-1,208
(0.083% / 0.000%), and even the 40-card mix (0.4% mass, EV -0.52 open
@1000x). Only the ruled-out independent-digit world (1% mass) makes
TP ~break-even. Note the model's TP shrinkage (200 pseudo-draws toward
1%) overstates TP in short windows — fit on last302 alone it still
prices best TP at ~0.05% despite zero TP observed — so for pricing,
use empirical TP mass; ranking is unaffected (TP last regardless).
Fit-window sensitivity otherwise inflates best-pick p as the window
shrinks (SP open 0.816% all-history fit, 0.828% last1208, 0.881%
last302): winner's-curse direction, another reason to discount the
headline EVs.

Realised walk-forward, last 1,208, 1 unit/day at mid payouts (hits vs
model-expected hits; ROI vs model EV): top-1 panna open 10 vs 9.7
expected, ROI +0.24 (model EV +0.21); top-10 basket open +0.20
(+0.12); best DP open 4 vs 4.5, -0.01 (+0.12); best ank open 141 vs
135.1, +0.11 (+0.06); top-1 panna close 8 vs 8.5, -0.01 (+0.06);
top-10 basket close -0.07 (+0.03); best DP close 3 vs 3.8, -0.26
(-0.06); best ank close 124 vs 125.1, -0.02 (-0.02); best jodi 12 vs
14.0, -0.06 (+0.10); half sangam 0 vs 1.01 expected, full sangam 0 vs
0.07 expected, both ROI -1.00. Calibration of expected hits is
respectable, but panna/sangam ROI over 1,208 days is dominated by
Poisson noise (top-1 open ROI sd ~0.39; full sangam expects one hit
per ~17,000 daily bets). Pricing verdict stands on model p, not on
realised ROI.

## (c) Close-given-open: no overlap strength fixes top-10 recent; soft exact exclusion does

Walk-forward last 1,208 (refit every 30, target open panna used).
Base close: ll 5.2565, top-10 6.2%, ank@3 31.9% (last302: 5.2487,
10.3%, 33.1%). Deltas vs base (dll = log-loss improvement):

| variant | last302 dll / dt10 / dank3 | prior302 | prior604 | last1208 |
|---|---|---|---|---|
| overlap lam=0.25 | +0.0012 / -1.0pp / 0.0 | +0.0006/+0.7/+0.3 | +0.0016/+1.5/-0.3 | +0.0013/+0.7/-0.1 |
| overlap lam=0.5 | +0.0020 / -2.0 / 0.0 | +0.0009/+1.3/+1.3 | +0.0030/+1.3/-1.5 | +0.0022/+0.5/-0.4 |
| overlap lam=1.0 | +0.0029 / -1.7 / -1.3 | +0.0007/+1.3/+0.3 | +0.0051/+1.5/-1.0 | +0.0034/+0.7/-0.8 |
| overlap lam=1.5 | +0.0029 / -1.3 / -2.3 | -0.0006/+1.7/+0.7 | +0.0062/+1.7/-0.7 | +0.0037/+0.9/-0.8 |
| overlap lam=2.0 | +0.0019 / -1.7 / -4.6 | -0.0027/+1.7/-0.3 | +0.0065/+1.8/-0.3 | +0.0031/+0.9/-1.4 |
| overlap lam=3.0 | -0.0022 / -1.3 / -3.0 | -0.0096/+1.3/+1.7 | +0.0049/+1.7/-1.8 | -0.0005/+0.8/-1.2 |
| k>=2 only, lam=1 | +0.0029 / -1.3 / -0.3 | +0.0010/+1.3/0.0 | +0.0049/+1.3/-1.0 | +0.0034/+0.7/-0.6 |
| exact x0.1 | **+0.0049 / +0.3 / +1.0** | +0.0049/0.0/-1.0 | +0.0048/0.0/+0.7 | +0.0049/+0.1/+0.3 |
| exact x0 (hard) | +0.0055 / +0.3 / +1.0 | +0.0055/0.0/-1.3 | +0.0053/0.0/+0.7 | +0.0054/+0.1/+0.3 |
| overlap(k<3)+exact x0.1 | +0.0056 / -1.7 / -1.7 | +0.0036/+1.3/+0.7 | +0.0083/+1.5/-0.5 | +0.0064/+0.7/-0.1 |

**No overlap strength improves top-10 in the recent block** — every
lambda loses 1.0-2.0pp there while gaining in older blocks; log-loss
improves up to lam~1.5 combined but ank@3 falls at every strength.
The overlap signal remains real-but-unusable for picks, as on
2026-12-27. Combined overlap+exact has the best log-loss everywhere
(+0.0064 combined) but still loses recent top-10/ank@3, so it is a
pricing distribution, not a ranking.

**Exact-panna exclusion is different.** Exact open==close: 12/1,977
(0.61%) early, **0/2,158 since**. Soft multiplier x0.1 on the exact
open panna (renormalised) is the only variant improving log-loss,
top-10 and ank@3 together in last302, improves log-loss by ~+0.0049
in every block, and never hurts top-10. Break-even arithmetic: at
mean base mass ~0.54% on the exact panna, x0.1 gains +0.0049 dll if
the true exact rate q=0 and stays positive for q < 0.21%; 0/2,158
puts the 95% upper bound on q at ~0.14%. Hard exclusion (x0) gains
only +0.0006 more and risks infinite log-loss if the regime reverts —
not justified. Trailing-1,000 estimated factor (range 0.08-0.26 over
the walk-forward) performs identically to fixed x0.1; fixed is simpler.
Caveat: the variant was chosen knowing the regime break (2026-12-28),
so the walk-forward is not a clean prospective test — but the
break-even q analysis does not depend on the test window.

## Verdict / justified changes

1. **Adopt soft exact-panna exclusion (x0.1) in the post-open close
   distribution** — close panna ranking and any close-side pricing
   after the open declaration. It does not change pre-draw ank picks
   (ank@3 moves <=1pp, only after open is known). Monitor
   prospectively; if an exact repeat lands, revisit q.
2. No overlap tilt in picks at any strength; combined
   overlap(k<3)+exact x0.1 only if a pure pricing distribution is
   wanted (best log-loss, worse recent top-10).
3. No within-cell salient tilt. Watch all-odd SP (fading) and DP-cut
   suppression (recent, z -3.2 OOS) prospectively; deprioritise
   DP-cut pannas in DP lists.
4. Pricing guidance: full sangam (needs ~17,600x) and TP (needs
   ~3,600-6,400x) never clear quoted ranges; half sangam only at
   1400x in open-panna+close-ank orientation; DP close and close ank
   do not clear; SP open / DP open / jodi / open ank clear under the
   model, contingent on the ensemble ank edge being real. Use
   empirical TP mass for pricing, not the shrunk prior.
