# Panna-shape test — 2026-12-30 nightly grind (workstream D)

Hypothesis: panna-shape structure beyond type (SP/DP/TP) and the
pattern classes tested 2026-12-29 (AP/run/same-parity/contains-0).
Encodings predeclared in `pattern-math/panna_shape_test.py` before
results: (a) span = max−min digit, bands narrow 0–2 / mid 3–5 /
wide 6–7 / very-wide 8–9, distribution + lag-1 transitions;
(b) raw digit sum S (0–27), bands ≤9 / 10–18 / ≥19 and within-ank
sum level (S = ank / ank+10 / ank+20), plus yesterday's sum band →
today's ank; (c) DP repeated-digit position (pair lower aab vs pair
higher abb; stored matka order noted as canonical, not draw order).
Expected counts under the type-prior × digit-taste panna model
(full-history fit for O/E tables, so type mix and digit taste cannot
fake a shape effect); era blocks last 302 / prior 302 / prior 604 /
older (n=2,930); dataset 4,138 draws through Wed 2026-12-30
(678-11-245). Negative controls: lag-6 and seeded permutation nulls.
Adoption bar predeclared: walk-forward (last 1,208, 4×302, prior-only
shrunk O/E tilt) log-loss improves ≥3/4 blocks on a side AND era sign
consistency. Break-evens: SP panna 0.625% @160x, ank 10.53% @9.5x.

## (a) Span — clean null

All-history band O/E: open 1.007 / 0.999 / 1.004 / 0.987
(|z| ≤ 0.36); close 1.007 / 1.001 / 1.007 / 0.979 (|z| ≤ 0.57).
Per-span-value O/E all within z ±0.85 (open) / ±1.48 (close).
Era cells wander either side of 1 (e.g. close wide 6–7: prior302
O/E 1.227, z +2.43, but last302 0.902 and older 0.981 — no stable
sign). Transitions: lag-1 same-band 29.66% open vs 30.11%
marginal-implied (z −0.64), 30.02% close vs 30.40% (z −0.53);
r(span_t, span_{t−1}) = −0.015 open / +0.006 close, permutation
p = 0.33 / 0.73; lag-6 controls similar. Mean span today is flat
across yesterday's band (open 4.95–5.07, close 4.96–5.09).
Walk-forward span-band tilt worsens log-loss in 4/4 open blocks and
3/4 close blocks. Nothing here.

## (b) Raw sum / within-ank sum level — null, one recent blip

All-history within-ank level O/E: open low 1.027 / mid 0.987 /
high 1.028 (|z| ≤ 1.21); close 1.002 / 0.985 / 1.083 (high z +1.96,
driven by older era 1.111, z +2.21; last 1,208 close high O/E
1.056 / 1.056 / 0.972). Mean raw sum matches model closely
(open 14.019 vs 13.964 expected; close 13.632 vs 13.617).

The one eye-catching cell is recent open high-sum: last302
high-level O/E 1.391 (57 obs vs 41.0 exp, z +2.69), prior604 1.232
(z +2.26) — but older era is 0.936 (z −1.38), i.e. the sign flipped,
and the walk-forward tilt estimated from prior data therefore had
the high-level factor below 1 (0.960–0.971) entering those blocks:
the excess was not predictable from prior data. Sum-level tilt
walk-forward: open worsens 2/4 blocks (improves last two by
≤0.0009 log-loss), close worsens 3/4. Adoption bar not met.

Yesterday's sum band does not predict today's ank: lag-1 same-ank
rate by prev sum band is flat (open 11.82% / 11.33% / 11.89% vs
11.53% overall, |z| ≤ 0.32; close 9.42% / 9.24% / 10.14% vs 9.43%,
|z| ≤ 0.65; lag-6 controls no cleaner). r(S_t, S_{t−1}) ≈ −0.007 /
+0.010, permutation p = 0.64 / 0.54; same-sum-band rates sit at
marginal expectation. No high-sum suppression either — if anything
the reverse recently on open, inconsistently.

## (c) DP pair position — mild, consistent, not adoptable

Pair-lower (aab) DP pannas run above model expectation on both
sides: open O/E 1.078 (532 vs 493.4 exp of 1,023 DP, z +2.42),
close 1.052 (520 vs 494.1 of 997, z +1.64); pooled 1,052 vs 987.5
(O/E 1.065, z ≈ +2.9 treating sides as independent, which slightly
overstates it). Sign is ≥1 in all 8 era×side cells, but the last302
is ~1.01–1.02 on both sides — the effect, if real, is currently
small. Stored-order pair-12 share is 50.9% open / 50.2% close
(canonical order, so this is composition, not draw position).

Post-hoc walk-forward tilt (labelled as such in the script): open
log-loss improves 3/4 blocks but by ≤0.0022, close 2/4; top-10
panna hits unchanged in every block (DP pannas rarely reach the
top 10, and a ~×1.06/×0.94 split does not move ank totals or the
logged picks). Against break-even: model top DP is 699 open at
0.339% (pair-higher, so the tilt would lower it) and 566 close at
0.297%, vs DP break-even 0.313% @320x / 0.357% @280x — the tilt
does not create a clear +EV DP pick. Watch/shadow-score candidate
only, in line with the scan-discovered-candidate rule; not adopted.

## Decision

No model change; Thursday 2026-12-31 picks (open 2,1,9 / close
1,2,4) untouched. Span and raw-sum shape are clean nulls beyond
type × taste; yesterday's shape does not predict today's ank.
The DP pair-lower excess is the only signal worth shadow-scoring
prospectively. Model top SP panna (679 open 0.759%, 567 close
0.683%) remains above the 0.625% SP break-even on model probability
alone, and top implied ank (~10.0% both sides) below the 10.53%
ank break-even — shape tilts tested here change neither.
