# After-double-jodi test — 2026-12-30 evening grind (workstream A)

Trigger: Wednesday 2026-12-30 result 678-11-245 is a double (red)
jodi, open ank = close ank = 1. Question: does the draw *after* a
double behave differently? Script: `pattern-math/after_double_jodi_test.py`.
Dataset: 4,138 valid draws, 2012-12-31 to 2026-12-30.

## Predeclared encoding (fixed before results)

- Double at t: open_t = close_t = d; next draw is t+1 in sequence
  order (valid draws only, calendar gaps ignored, as in prior
  sequence tests).
- Primary endpoints (family of 4): **P1** next open = d, **P2** next
  close = d, **P3** next draw is a double, **P4** open at t+2 =
  open at t stratified by double at t (does the known lag-2 open
  memory change when the lag-2 draw was a double?).
- Controls are essential here: the model already boosts yesterday's
  open ank (repeat method) and the lag-2 open ank (x1.15 tilt), and
  after a double, d is yesterday's open *and* close ank. So P1/P2
  are judged against the generic lag-1 repeat rates after
  non-double draws, not just against 10%. Expectations under
  independence use per-event digit marginals; Wilson 95% CIs;
  two-proportion z vs control.
- Era blocks by target position: last 302 / prior 302 / prior 604 /
  older. After-double n is ~10% of targets, so block rates are
  noisy; sign consistency is the criterion.
- Candidate tilts declared in advance, both directions: multiply d
  by 1.15 (boost) or 0.85 (penalty) in the current ensemble on the
  day after a double, open/close/both, walk-forward on the last
  1,208 targets. Adoption bar is high — this is a context-triggered
  scan, so even a positive would be shadow-score-only. Single-ank
  break-even at 9.5x is 10.53%.

## Results (all history: 416 after-double, 3,721 after-non-double transitions)

| endpoint | after double | indep. expected | z | control (after non-double) | diff z |
|---|---|---|---|---|---|
| P1 next open = d | 42/416 = 10.10% (CI 7.6-13.4) | 10.02% | +0.05 | lag-1 open repeat 11.66% | -0.95 |
| P2 next close = d | 39/416 = 9.38% (CI 6.9-12.6) | 9.99% | -0.42 | lag-1 close repeat 9.35% | +0.02 |
| P3 next draw double | 48/416 = 11.54% (CI 8.8-15.0) | 9.97% | +1.07 | 9.92% | +1.04 |
| P4 open t+2 = open t | 49/416 = 11.78% (CI 9.0-15.2) | 10.02% | +1.19 | 11.67% | +0.07 |

Secondary: either side = d next day 18.27% vs 19.02% expected
(z=-0.39); exact dd repeat 1.20% vs 1.00% expected (control exact
jodi repeat 1.18%); next open = cut(d) 10.10% (z=+0.08), next
close = cut(d) 8.41% (z=-1.08); close lag-2 repeat after double
9.38% vs control 10.03% (z=-0.42). Cross-controls: next open =
prev close after non-double 10.43%, next close = prev open 10.16% —
both also above the after-double rates.

## Era blocks (after-double rate vs control)

| block | n after dbl | next open=d (ctrl) | next close=d (ctrl) | next double (ctrl) | lag-2 open repeat (ctrl) |
|---|---|---|---|---|---|
| last 302 | 30 | 10.0% (12.5%) | 10.0% (8.8%) | 13.3% (9.9%) | 13.3% (11.0%) |
| prior 302 | 34 | 14.7% (12.7%) | 5.9% (9.7%) | 11.8% (10.8%) | 11.8% (14.6%) |
| prior 604 | 53 | 7.6% (12.0%) | 15.1% (9.6%) | 15.1% (8.4%) | 15.1% (10.2%) |
| older | 299 | 10.0% (11.4%) | 8.7% (9.3%) | 10.7% (10.2%) | 11.0% (11.8%) |

No endpoint is era-consistent in a usable direction. P1 sits below
its control in 3 of 4 blocks; P2 flips sign block to block. P3
(next-day double) is above control in all four blocks, but the
pooled excess is only z=+1.04 on n=416, it is not driven by dd
repeats (exact repeat is at expectation), and a double-jodi rate
of ~11.5% does not price any individual jodi above the 1.05%
break-even at 95x — it would need to concentrate on specific
digits, and the per-digit table shows no such concentration
(after-11 specifically: next open = 1 in 4/40, next close = 1 in
3/40, both at/below marginals; all per-digit cells n=36-48, pure
noise territory).

## Walk-forward tilts (last 1,208 targets, 117 after-double)

Key structural fact: after a double, d is *always* already in the
model's open top-3 (117/117, rank 1-2, via the repeat boost), so an
open boost changes no picks at all and slightly worsens open
log-loss on the subset (2.2979 -> 2.2994). An open penalty x0.85
gains +2.6pp after-double open@3 (33.3% -> 35.9%, 3 extra hits of
117) but *worsens* log-loss vs base (2.2986 vs 2.2979) — the
classic signature of noise, and it directly contradicts the
all-history P1 rate sitting exactly at independence. A close boost
gains +2.6pp after-double close@3 (29.9% -> 32.5%, again 3 hits)
with a hair better log-loss (2.3021 -> 2.3014), but that rides on
the window's next-close=d rate of 13/117 = 11.1% vs 9.38% over all
history and 5.9% in the prior-302 block — window-specific, not an
effect. Boost helping one side while penalty helps the other, each
by exactly 3 hits, is what chance looks like. Overall-window
metrics move by <=0.25pp under every variant.

## Verdict

Clean null for modelling purposes. The doubled digit returns next
day at exactly its independence rate on the open (10.10% vs 10.02%
expected) and slightly below it on the close (9.38% vs 9.99%) —
both below the 10.53% break-even at 9.5x, and the open rate is if
anything *below* the generic lag-1 open-repeat rate (11.66%) the
model already prices in, though not significantly (z=-0.95). The
lag-2 open memory is identical after doubles and non-doubles
(11.78% vs 11.67%), so the adopted x1.15 tilt needs no
double-specific adjustment. The only above-control signal, P3
next-day double rate 11.54% (z~+1.0, all four eras positive), is
far too weak and too diffuse across digits to price a jodi, and
does not clear the shadow-score bar as a candidate tilt — noted
here only so a future re-test can be pre-registered against it.

No model change, no shadow candidate adopted. Thursday 2026-12-31
logged picks stand as logged (open 2,1,9 / close 1,2,4): d=1 is
already open #2 (10.36%, repeat boost) and close #1 (10.31%,
long-run frequency), both just below break-even, and this test
gives no reason to move it up or down. Friday's lag-2 open ank
will be Wednesday's 1; P4 says the standard tilt applies unchanged.
