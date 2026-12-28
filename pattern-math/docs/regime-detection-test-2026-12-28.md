# Regime detection — 2026-12-28 (Monday morning, before the draw)

Queue item after close-given-open (2026-12-27); archive scoring needs
more captured days, so regime detection runs next. Two earlier modules
saw the same era flip — DP clustering present in older blocks, reversed
in the last 302 — so this module asks whether the effects the model
relies on are stable, drifting, or switching on/off, and whether there
is a detectable change point. Script:
`pattern-math/regime_detection_test.py`. Dataset: 4,135 valid draws
through 2026-12-26, sequence order (some source date labels are
wrong-year, so split dates below are approximate labels).

## Method

Eleven binary series fixed from prior findings (not searched fresh):
close DP, open DP, triple panna, exact same panna open==close, open
ank repeat, open ank 1, close ank 1, same-day overlap >= 2, close DP
given open DP, close DP given previous close DP, consensus digit on
close. For each: 302-draw block rates, last-302 vs prior, and a
single change-point scan (split maximising Bernoulli log-likelihood
ratio, min segment 302, or 100 for subset series) with a permutation
null for the maximum (200 shuffles), so a best split is only claimed
if it beats what shuffled data produces.

## Results

Three related breaks cluster around the 2019-09 to 2020-07 labels:

- **Exact same panna open==close has stopped.** 12 occurrences in the
  first 1,977 draws (0.61%), then **zero in the last 2,158 draws**
  (best split at row 1977, label 2019-09-06; permutation p = 0.005).
  Controls kept happening over the same 2,158 draws: open == previous
  open 12 times, close == previous close 11, close == previous open
  15. So it is same-day exact-repeat avoidance specifically, not a
  recording change that removed repeats generally. This sharpens
  yesterday's overlap-suppression finding: at the extreme (identical
  panna) suppression now looks total.
- **Close DP rate dropped.** 26.7% before row 2201 (label 2020-07-30)
  to 21.2% after (p = 0.015); last-302 is 21.2% vs 24.3% prior.
  Open DP shows no break (p = 0.57), so this is close-side specific.
- **Close DP given open DP dropped** from 36.3% to 24.1% (split label
  2020-07-02, p = 0.005) — largely the same close-DP decline seen
  conditionally, and it explains the DP-clustering era flip in the
  transition and close-given-open modules: the clustering was mostly
  the old higher close-DP regime, not a stable conditional effect.
  Close DP given previous close DP split much earlier (label
  2014-12-27, 39.8% -> 26.7%, p = 0.035) and its recent reversal is
  within subset noise.

Stable, no detectable break: consensus-digit suppression on close
(5.9% overall; last-100 consensus days 6.0% vs 5.8% prior; split
p = 0.99 — Akshay's least-bet effect is regime-stable so far),
same-day overlap >= 2 (11.5%, p = 0.54), open ank repeat (11.5%,
last-302 12.6%, p = 0.59), close ank 1 (11.3%, p = 0.67), open DP.
Triple pannas remain near-absent throughout (0.15% per panna; the
2021 split is not significant, p = 0.11).

Watch item, not proven: open ank 1 is rising in recent blocks
(10.6%, then 11.6% in the last 302 vs 8.8% prior; best split label
2024-06-29, p = 0.16). If real, the old "open 1 rarest" effect is
fading; it does not touch Monday's picks either way (1 is not in the
open three, and Monday open 1 specifically remains low).

## Does exploiting the regime help?

Windowed refit check (panna model refit on all history vs trailing
1,208 / 604 vs post-split history only, walk-forward log-loss and
top-10, three blocks): no window wins consistently. Close last-302
log-loss improves slightly post-split (5.2476 vs 5.2494 all-history)
but prior-302 and prior-604 go the other way; open is worse with
every shorter window. The regime shift is real in the close type mix
but too small, at panna level, to beat the variance cost of throwing
away history.

## Verdict and Monday implication

No model change; Monday's logged numbers (open 0, 9, 5 / close
1, 2, 4) stand. Two usable consequences: (1) after today's open is
declared, the exact open panna can be treated as effectively excluded
from the close panna list — a tiny probability mass (~0.5% uniform),
so it reshuffles close panna ranking only at the margin and does not
move ank picks; (2) DP-clustering tilts should stay out of the model
permanently unless they reappear prospectively, because they were a
property of the pre-2020 close regime. The effects the current model
actually relies on — open repeat, close ank-1 frequency, consensus
suppression, overlap avoidance — show no regime break. Next in
queue: archive scoring once enough days are captured.
