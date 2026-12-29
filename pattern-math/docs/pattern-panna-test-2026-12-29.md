# Pattern-panna avoidance test — 2026-12-29 evening grind

Hypothesis: if the declaration process rejects salient pannas (triple
pannas are ~90% rejected, generation-model test 2026-12-29), other
"pattern" pannas might also be avoided beyond what the type-prior x
digit-taste panna model predicts. Predeclared classes (sorted digits
d1<=d2<=d3): AP (equal gaps, excl. TP; 123, 135, 246, ...), run
(gaps 1,1), same-parity (excl. TP), contains-0. Script:
`pattern-math/pattern_panna_test.py`. Dataset 4,137 valid draws
through 2026-12-29.

## Observed vs model-expected (all history)

| class | open O/E | open z | close O/E | close z |
|---|---|---|---|---|
| AP | 1.012 | +0.29 | 0.986 | -0.34 |
| run | 1.003 | +0.05 | 1.007 | +0.10 |
| same-parity | 1.052 | +1.87 | 1.025 | +0.88 |
| contains-0 | 0.986 | -0.53 | 0.987 | -0.52 |

Era halves: AP open O/E 1.105 first half, 0.919 second; close 1.009 /
0.963 — no consistent suppression. Same-parity excess is first-half
only (open 1.100, close 1.076) and gone in the second half
(1.005 / 0.974), consistent with the pre-2020 close regime change
found earlier rather than a live effect. Last 302 draws AP actually
runs hot on both sides (open O/E 1.217, close 1.226, z ~ +1.4/+1.5) —
opposite to the avoidance hypothesis, watch-only at most.

## Walk-forward AP tilt (last 1,208 draws)

Tilt factor = shrunk O/E from prior data only, refit every 302.
Open: log-loss worsens in 4/4 blocks (+0.0001 to +0.0012).
Close: worsens 2/4, improves 2/4 by <=0.0004. Adoption bar
(improve >=3/4 blocks) not met on either side.

## Decision

Clean null. Pattern pannas are not avoided; the earlier 123
suppression (37 vs 49.6 expected) is a single-panna fluctuation, not
a class effect — runs as a class sit exactly at expectation
(O/E 1.003/1.007). TP avoidance remains specific, not a general
salience penalty. No model change; Wednesday 2026-12-30 picks
unchanged. At payout rates nothing here moves panna/sangam EV:
pattern pannas carry the same model probability as any other panna
in their ank, far below the ~0.63% break-even for a single panna at
160x for all but the very top-ranked pannas (~0.7-0.8%).
