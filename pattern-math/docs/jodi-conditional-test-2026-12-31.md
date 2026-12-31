# Structured jodi conditionals test — 2026-12-31

Jodi workstream 2/5. Akshay's examples formalised: after prev jodi XY
(X = open ank, Y = close ank), does next jodi AB land on structured
transforms of XY — his 35→36 type X(Y+1), neighbours, cuts, reverse,
family, berij/count, farak — more often than independence predicts?
Script: `pattern-math/jodi_conditional_test.py`. No model or logged-pick
change; nothing committed/pushed by this workstream.

Data: 4,138 valid draws, 2012-12-31..2026-12-30, 4,137 transitions,
sequence order. Anks from the jodi field (35 old rows where jodi ≠ panna
digit sums; sensitivity with panna-sum anks shifts no primary z by more
than 0.31 and changes no conclusion). Baselines are exact independence
expectations from all-history open/close marginals (open 1 rarest 8.99%,
9 commonest 10.87%; close 1 commonest 11.26%), summed per event over the
target set — not flat 1%/10% approximations, though they land close.

**Multiple testing:** 24 predeclared primary endpoints; Bonferroni bar
|z| ≈ 3.08 for family α = 0.05. Only one endpoint clears it — same open
(A = X), the already-known lag-1 open repeat. Everything else is below
the bar and must be read as exploratory.

## Headline: 35→36 type

Pooled over all XY: X(Y+1) happened **41/4,137 = 0.991%** vs **1.003%**
expected under independence (ratio 0.988, z = −0.08). Eras
(last302/prior302/prior604/older): 0.99 / 1.32 / 0.66 / 1.02% vs ~1.00%
expected — no era pattern. The literal 35→36 never happened: prev 35
occurred 42 times, next 36 zero times (0.42 expected; tiny n, purely
descriptive).

Worse for the idea: X(Y+1) contains A = X, so it should inherit the
known open-repeat boost (11.51% vs 10.03%). It doesn't even do that —
conditional on A = X (n = 476), B = Y+1 only **8.61%** vs 10.02%
expected (z = −1.02). There is no 35→36 effect; if anything the close
side leans away from Y+1 after a repeated open.

## Primary family (obs vs independence expected)

| Endpoint | Obs | Exp | Ratio | z | Era obs% (302/302/604/older) |
|---|---|---|---|---|---|
| X(Y+1) [35→36 type] | 0.991% | 1.003% | 0.988 | −0.08 | 0.99/1.32/0.66/1.02 |
| (X+1)Y | 0.798% | 1.004% | 0.795 | −1.33 | 0.33/1.32/0.66/0.82 |
| X(Y−1) | 1.039% | 1.003% | 1.036 | +0.24 | 0.99/0.99/0.83/1.09 |
| (X−1)Y | 0.798% | 1.004% | 0.795 | −1.33 | 0.00/0.66/1.32/0.79 |
| cutX Y | 1.112% | 1.002% | 1.109 | +0.71 | 0.99/0.66/2.15/0.96 |
| X cutY | 1.088% | 1.001% | 1.087 | +0.56 | 1.32/1.32/1.49/0.96 |
| cutX cutY | 1.039% | 0.996% | 1.043 | +0.28 | 0.66/1.32/0.50/1.16 |
| reverse YX | 1.112% | 0.995% | 1.118 | +0.76 | 0.99/1.32/0.99/1.13 |
| exact XY | 1.184% | 1.006% | 1.177 | +1.15 | 1.66/1.32/1.49/1.06 |
| same open A=X | 11.506% | 10.027% | 1.148 | **+3.17** | 12.25/12.91/11.59/11.27 |
| same close B=Y | 9.355% | 10.037% | 0.932 | −1.46 | 8.94/9.27/10.10/9.25 |
| double/red next | 10.080% | 9.974% | 1.011 | +0.23 | 10.26/10.93/8.94/10.21 |
| half-red next (B=cutA) | 10.007% | 10.014% | 0.999 | −0.01 | 9.60/10.60/9.60/10.07 |
| cut family + reverses | 8.170% | 7.199% | 1.135 | +2.42 | 7.62/7.62/9.93/7.92 |
| berij persist | 9.741% | 10.000% | 0.974 | −0.55 | 9.93/10.93/8.77/9.80 |
| berij +1 | 8.920% | 10.000% | 0.892 | −2.32 | 8.61/8.94/9.11/8.91 |
| berij −1 | 10.080% | 10.000% | 1.008 | +0.17 | 8.61/10.26/10.10/10.21 |
| farak persist | 9.717% | 10.000% | 0.972 | −0.61 | 11.92/8.94/9.77/9.56 |
| farak +1 | 9.548% | 10.000% | 0.955 | −0.97 | 7.95/10.60/10.10/9.49 |
| farak −1 | 10.321% | 10.000% | 1.032 | +0.69 | 10.93/8.28/10.43/10.45 |
| \|farak\| persist | 12.352% | 12.342% | 1.001 | +0.02 | 14.90/10.93/12.42/12.22 |
| neighbour union (4) | 3.626% | 4.013% | 0.904 | −1.27 | 2.32/4.30/3.48/3.72 |
| cut union (3) | 3.239% | 2.999% | 1.080 | +0.90 | 2.98/3.31/4.14/3.07 |
| exact+reverse | 2.175% | 1.901% | 1.145 | +1.29 | 2.65/2.32/2.32/2.08 |

(count = berij, same endpoint; family set size is 8, or 4 when XY is
red/half-red, hence expected 7.20% not 8%.)

Reading: neighbours as a class run **below** baseline (union ratio
0.904, driven by (X±1)Y at 0.795 each). Cuts/reverse/exact run mildly
above (ratios 1.04–1.18) but each is a ~1%-rate endpoint with z ≤ 1.15.
Berij and farak persistence are flat (0.97 ratios); the only berij/farak
signal is a **deficit** at berij+1 (z = −2.32, below expectation in all
four eras) — and, in the secondary full offset scan, farak+8 at 8.53%
vs 10% (z = −3.15, below in all eras: 7.6/9.6/8.6/8.5%). Both are
projections of the same dx×dy table (below), found by scanning ~20
offset cells on top of the 24 primaries; across everything tested the
Bonferroni bar is ~3.35, so neither is claimable. Watch-only.

## Decomposition: is any of this jodi-level, beyond side memory?

Side offsets dx = (A−X) mod 10, dy = (B−Y) mod 10 vs marginals:
dx = 0 is the known open repeat (11.51 vs 10.03%, z = +3.17); dx = +5
(cut) 10.49 vs 9.99% (z = +1.08); all other dx cells |z| ≤ 1.76.
Close dy: dy = 0 low (9.35 vs 10.04%, z = −1.46), dy = +1 low
(9.26%, z = −1.59), dy = +4/+6/+8 mildly high (z ≈ +1.2–1.4).

Joint dx×dy independence (interaction beyond the two side offset
distributions): χ² = 76.3, df = 81, p ≈ 0.63 — **no interaction**.
Offset-adjusted expectations (dx, dy independent with empirical offset
distributions) shrink the interesting primaries: cut family ratio
1.135 → 1.101 (z ≈ +1.76, and its era excess is concentrated in
prior604, z = +2.53, vs +0.27/+0.33 in the last 604), exact+reverse
1.145 → 1.106 (z ≈ +0.95), cut union 1.080 → 1.009 (z ≈ +0.11),
neighbour union 0.904 → 0.895. Conditional tables agree: given A = X,
B hits Y/Y±1/cutY at or below expectation (z = +0.19/−1.02/−0.67/−0.39);
given B = Y, A hits X+1/X−1 below expectation (z ≈ −0.96 each), cutX
above (11.89 vs 9.96%, z = +1.26).

Secondary cross-side/Sadar endpoints are all flat: A=Y z = +0.90,
B=X +0.23, A=cutY +0.09, B=cutX −0.95, Sadar A=berij −1.13,
final B=berij −1.11, berij-cut +1.10.

## Red / half-red transitions

| Prev \ Next | red (exp 9.97%) | half-red (exp 10.01%) | other (exp 80.01%) |
|---|---|---|---|
| red (n=416) | 11.54% z=+1.07 | 10.82% z=+0.55 | 77.64% z=−1.21 |
| half-red (n=414) | 8.94% z=−0.70 | 9.66% z=−0.24 | 81.40% z=+0.71 |
| other (n=3,307) | 10.04% z=+0.13 | 9.95% z=−0.12 | 80.01% z=0.00 |

No red/half-red persistence worth pricing (red→red matches yesterday's
after-double finding; diffuse, z = +1.07).

## After an ank repeats two days (X,X)

- **Open X,X** (n = 476): next open = X **11.34%** vs 10.02% expected
  (z = +0.96) and vs 11.53% control after a non-repeated open
  (diff z = −0.12). A double repeat adds **nothing** beyond the generic
  lag-1 repeat — consistent with the ensemble not stacking lag-2 tilt
  on the repeat boost. Next open X+1 8.61% (z = −1.03), X−1 10.92%
  (+0.72), cutX 7.98% (−1.47), close = X 9.24% (−0.55), jodi XX 0.84%
  (−0.35), double 10.08%, half-red 10.92%. Eras for next open = X:
  8.1 / 17.9 / 12.9 / 10.6% — noisy, no trend.
- **Close X,X** (n = 387): next close = X **7.49%** vs 10.11% expected
  (z = −1.71) and vs 9.55% control (diff z = −1.32). Eras flip sign
  (3.7 / 10.7 / 13.1 / 6.3%), so this is not a stable suppression.
  Next close X−1 11.37% (+0.91), cutX 7.75% (−1.46), open = X 11.37%
  (+0.94), jodi XX 1/387.
- Exact jodi two days running (n = 49): third day same jodi 0 times
  (~0.5 expected; descriptive only).

## Walk-forward: structured tilts vs independent product

Base = current ensemble open × close product (already contains repeat +
lag-2), last 1,208 targets: jodi log-loss **4.6026** (uniform 4.6052),
ranked top-9 **130/1,208 = 10.76%**, 3×3 grid 138/1,208 = 11.42%
(fair 9%). Fixed tilts ×1.15/×0.85 on 17 structured sets (34 variants —
selection caution; best-of-34 will look good by chance):

- Best log-loss: cut family ×1.15, ΔLL −0.00136/draw, top-9 +3 — but
  era ΔLL +0.00023 / +0.00012 / −0.00290 (last302/prior302/prior604):
  entirely a prior604 effect, hurts the recent 604. Era check on the
  prior 1,208 targets: ΔLL −0.00024 but top-9 −2, halves flip sign.
  **Not adoptable.**
- Most consistent: exact+reverse ×1.15, ΔLL −0.00042/draw with all
  three era blocks negative (−0.00077/−0.00033/−0.00029), top-9 +9;
  prior-1,208 era check ΔLL −0.00008, top-9 +6 (halves flip). Exact
  alone ×1.15 similar (−0.00049, all eras negative, top-9 +4; prior
  block −0.00003, +6). Magnitudes are tiny (~0.01% of log-loss) and
  these were selected from 34 variants; the underlying rates
  (exact 1.184% vs 1.006% exp, z = +1.15) do not clear the family bar.
  Shadow-score at most; no pick change.
- Neighbour/cut singletons: ×1.15 tilts on X(Y+1), X(Y−1), (X±1)Y all
  **hurt** log-loss (+0.0003 to +0.0005/draw); neighbour union ×0.85
  helps slightly (−0.00067) but flips sign across eras and on the
  prior block (+0.00054). Berij/farak persistence ×1.15 hurt badly
  (+0.00147/+0.00130, top-9 −26/−12) because a 10-jodi bucket tilt
  floods the top-9. Red/half-red ×1.15 likewise hurt (+0.00123/+0.00112).

Break-even note: yesterday's exact jodi repeating at 1.184%
(CI 0.90–1.56%) nominally sits above jodi break-even (1.05% at 95x,
1.11% at 90x), but the CI includes break-even and below, z = +1.15
before multiple-testing correction — arithmetic, not an edge claim.

## Verdict

No structured jodi conditional survives: 35→36 pooled is dead on
baseline (0.991 vs 1.003%) and below baseline conditional on the open
repeat; neighbours run cold, cuts/reverse/exact run mildly warm but
within noise and largely explained by side offsets (dx×dy interaction
p ≈ 0.63); berij/farak persistence flat; family excess is one era
(prior604) and fails walk-forward era consistency; two-day ank repeats
add nothing beyond generic lag-1 (open) and flip sign by era (close).
The only Bonferroni-clearing endpoint is the known same-open repeat,
already in the model. **No model change.** Watch-only: berij+1 /
farak+8 deficits and the exact+reverse tilt, for prospective
shadow-scoring if the parent wants it — neither justifies touching
picks.
