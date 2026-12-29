# Calendar / context effects test — 2026-12-29

Workstream 3 of the parallel programme approved 2026-12-29.
Script: `pattern-math/calendar_effects_test.py` (stdlib only, ~5 s).
Dataset: 4,136 valid draws (both pannas 3-digit), anks from panna digit
sums. Expected rates use full-sample marginals per side; z compares
observed hits with the marginal expectation over the tested rows. Eras
are sequence thirds: E1 2012-12-31..2017-08-14, E2
2017-08-16..2022-06-07, E3 2022-06-08..2026-12-28 (n≈1,379 each).
Test families A–F were predeclared in the script docstring before
running; section G and cell-level maxima are exploratory. Roughly 60
headline tests plus several hundred exploratory cells were examined, so
|z| ≈ 2 is unremarkable; the exploratory bar used here is |z| ≥ 3.5
plus era consistency.

## Date-label repair (affects all date-derived features)

42 rows in 6 blocks have a date label inconsistent with the weekday
column: 2015-11-01..06 and 2019-10-27..11-01 are Sunday-start weeks
(true dates +1 day); 2018-01-07..19, 2018-04-22..27, 2020-01-04..09 and
2020-06-20..25 are wrong-year blocks (true years 2019, 2019, 2021,
2022). Dates were reconstructed from weekday column + sequence; the
script prints the blocks. There is also a duplicated all-blank week
(28 Oct–2 Nov 2019 appears twice); the 6 duplicate blanks are excluded
from missingness denominators. Sensitivity: dropping all 42 corrected
rows changes no conclusion (consensus close 5.9% vs 6.1%, see below).
The old raw-date consensus method reproduces 8.0% open / 5.9% close on
427 days, so earlier consensus numbers were not a date-label artefact.

## Verdict

No calendar effect justifies a model change today. Weekday, month
position, festival and liquidity effects are null at headline level.
The one predeclared effect that survives refinement is consensus-day
close suppression, but penalising the consensus digit *hurts* close
top-3 walk-forward (it improves log-loss only), because when the model
ranks the consensus digit in its close top-3 it hits at a normal rate.
Two shadow candidates for prospective scoring, not adoption:
consensus open penalty ×0.8–0.9, and a week-4 close-ank-3 boost
(exploratory cell, selected on the same data).

## A. Weekday × ank — null

- Open: χ²=32.8, df=45, p=0.91. Close: χ²=38.5, df=45, p=0.74.
  Era χ² p-values 0.28–0.98 both sides. No weekday profile exists to
  exploit; dayfreq's zero ensemble weight is confirmed.
- Largest cells (60/side, exploratory): Mon open 0 12.2% (z +1.82),
  Mon open 1 7.0% (z −1.82), Sat open 6 12.5% (z +1.77), Thu close 5
  7.6% (z −1.92), Tue close 1 13.4% (z +1.75). All below the
  exploratory bar.
- Planet digit on its own weekday (all days): open 419/4,136 = 10.1%
  (exp 10.2%, z −0.25); close 391/4,136 = 9.5% (exp 9.9%, z −0.95).
  Era signs flip both sides. Null outside consensus days.
- Monday replication: open 0 = 83/683 = 12.2% (exp 10.1%, z +1.82),
  era-stable (12.1 / 12.6 / 11.8%). Open 1 = 48/683 = 7.0% (exp 9.0%,
  z −1.82) but era-unstable (8.0 / 4.8 / 8.3% — an E2 phenomenon).
  Walk-forward Monday tilts (n=602 Mondays): boosting 0 ×1.15–1.25
  improves log-loss (2.3018 → 2.2989) but *lowers* Mon open@3
  (33.7% → 33.4%); penalising 1 ×0.7 improves log-loss (→ 2.2974),
  @3 unchanged. No top-3 value; not adopted.

## B. Month position — null, one exploratory cell

- Week-of-month × ank: open χ²=26.9, df=36, p=0.86; close χ²=50.2,
  df=36, p=0.059. Month-of-year × ank (exploratory): open p=0.32,
  close p=0.24.
- Month-end (last 3 days, n=413) and month-start (days 1–3, n=408)
  digit-sum hit rates are at expectation both sides (|z| ≤ 1.2).
- The close week-of-month signal is one ank: close 3 by week is
  W1 10.3%, W2 7.3% (z −2.41), W3 9.7%, W4 12.5% (118/942, exp 9.6%,
  z +2.99), W5 6.3% (z −2.06); open 3 is flat (10.1–10.8%). W4 and W2
  deviations are era-consistent in sign (W4: 12.9 / 13.3 / 11.4%;
  W2: 7.2 / 7.6 / 7.2%). Walk-forward W4 close-3 boost ×1.2: close@3
  32.01% → 32.48%, log-loss 2.3024 → 2.3019, improving in all three
  eras; W2 penalise ×0.8 similar but smaller. **Caveat:** the cell was
  selected as the maximum of 50 week×ank cells on this same data, so
  the walk-forward is not out-of-sample with respect to selection.
  Shadow-score prospectively; do not adopt. (November open 9, z +2.87,
  is E2-only: 13.9 / 22.9 / 12.0% — dismissed.)

## C. Festival / holiday / missingness — missingness is real, outcomes null

- Blank rows: 149/4,285 = 3.5% (duplicates excluded). By month:
  Nov 58/341 (17%), Oct 30/361, Mar 17/350, Aug 16/372, Jan 14/368;
  Feb and May have zero blanks in 14 years. By weekday blanks are
  even (Mon 32, others 20–26 of ~714).
- Diwali-period window (15 Oct–15 Nov, approx): blank 78/360 = 21.7%
  vs 71/3,925 = 1.8% elsewhere. Every year has one 9–16 day gap in
  late Oct/Nov (the Diwali break), plus 2018-03-17→04-02 (16 d),
  2018-12-29→2019-01-07 (9 d, the wrong-year block boundary),
  2020-03-21→05-11 (51 d, Covid) and 2020-06-06→06-15 (9 d).
- Specific dates: 26 Jan blank 11/11 and 15 Aug blank 13/13 (market
  always closed); 1 Jan, 2 Oct, 25 Dec, 31 Dec are always drawn
  (11–12/12 valid). So "national holiday" missingness is date-specific,
  not generic.
- Outcomes on special days (exploratory, small n): Christmas 24–26 Dec
  (n=37), New Year 31 Dec–2 Jan (n=34), national holidays present
  (only 2 Oct, n=12), Diwali-window valid draws (n=282): digit-sum and
  planet hit rates all |z| ≤ 1.9 with no consistent direction. Null.

## D. Date-salience variants — close digit-sum/root suppression only

Ank == salient digit, n=4,136 each (rate / exp / z; eras E1/E2/E3):

| variant | open | close |
|---|---|---|
| day unit | 10.4 / 10.0 / +0.90 | 9.4 / 10.0 / −1.33 |
| day digit-sum mod 10 | 10.1 / 10.0 / +0.17 | 8.9 / 10.0 / **−2.44** |
| day digital root | 9.9 / 10.0 / −0.09 | 8.8 / 10.1 / **−2.81** |
| full-date root (bhagyank) | 9.8 / 10.0 / −0.38 | 9.5 / 10.1 / −1.20 |
| day+month root | 9.5 / 10.0 / −1.11 | 10.3 / 10.1 / +0.56 |
| month unit | 9.8 / 9.9 / −0.25 | 10.4 / 10.1 / +0.47 |
| year unit | 10.2 / 10.1 / +0.20 | 9.6 / 10.0 / −0.88 |
| planet | 10.1 / 10.2 / −0.25 | 9.5 / 9.9 / −0.95 |

Close digit-sum eras: 7.8 / 9.8 / 9.1% (E1-driven); close root eras:
8.3 / 9.6 / 8.6% (all below expectation). On non-consensus days alone
(n=3,708) close digit-sum is 9.2% (exp 10.0%, z −1.68; eras
7.8 / 10.4 / 9.4%) and planet is exactly at expectation (9.8%,
z −0.11) — so the suppression is tied to the date digit, concentrated
on consensus days, and mostly an early-era phenomenon outside them.
Open side: every variant null. Daily penalty tilts walk-forward
(3,636 draws from idx 500): digit-sum ×0.9 close improves log-loss
(2.3024 → 2.3018) but lowers close@3 (32.01% → 31.93%); day-root ×0.9
close @3 32.10%, log-loss 2.3016. Too small and inconsistent to adopt.

## E. Consensus refinement — close real, open era-unstable, tilt value mixed

Consensus days (digit-sum = planet) on reconstructed dates:
428/4,136 = 10.3%.

- Open == consensus digit: 33/428 = 7.7% (exp 10.3%, z −1.73).
  Eras: 4.3% (n=141, z −2.3) / 11.1% (n=144, z +0.3) / 7.7% (n=143,
  z −1.0); last-1,208 window 8.9% (n=124, z −0.51). **Not era-stable**
  — the open suppression is an E1 effect that vanished in E2.
- Close == consensus digit: 26/428 = 6.1% (exp 9.9%, z −2.64).
  Eras: 7.1 / 4.9 / 6.3% (all below expectation); last-1,208: 6.5%
  (n=124, z −1.28). Era-stable, as previously reported.
- By weekday/digit (n=66–90 each): close suppression in every cell
  (4.5–8.5%, z −0.6 to −1.4; strongest Fri 6 at 4.5%); open 4.5–9.1%
  (Fri 6 lowest at 4.5%, z −1.59). No single digit drives it.
- Contrast: digit-sum hit on consensus vs non-consensus days —
  open 7.7% vs 10.4%, close 6.1% vs 9.2%. The interaction is the
  effect; neither component alone (planet daily, digit-sum open) does
  anything.

Walk-forward interaction with the current ensemble (fast replica
verified identical to `predictor.ensemble` on valid-only history;
3,636 draws from idx 500, 374 consensus days; baseline consensus-day
open@3 27.0%, close@3 33.2%; all-days open@3 33.28%, close@3 32.01%):

- Consensus digit in baseline top-3: open 140/374, hits 7.9% in-top3
  vs 8.1% out (suppression uniform); close 118/374, hits **10.2%
  in-top3 vs 5.1% out** — the model-selected subset is not suppressed,
  which is why penalising it backfires on @3.
- Penalty tilts on consensus days only, consensus digit ×f:
  - Open-only ×0.9: cons open@3 27.0% → 28.9%, log-loss 2.3047 →
    2.3030; ×0.8: @3 28.6%, log-loss 2.3022 (best). All-days open@3
    33.28% → 33.44–33.47%. Era split ×0.8: E1 @3 19.5% → 25.3%
    (n=87), E2 28.5% → 28.5% with worse log-loss, E3 30.1% → 30.8%.
    The gain is E1-driven, matching the era instability above.
  - Close-only, any f in 0.5–0.9: cons close@3 33.2% → 31.6%
    (−6 hits), log-loss improves monotonically to ×0.6
    (2.3013 → 2.2946; all-days 2.3024 → 2.3017). Era @3 mixed
    (E1 −5.8pp, E2 +1.4pp, E3 −2.1pp).
  - Exclusion (×0) is strictly worse on log-loss, same @3 as ×0.5.
- Controls: planet-digit daily penalty ×0.7 close raises @3 slightly
  (32.29%) but worsens log-loss (2.3065); digit-sum daily ×0.7 close
  lowers both. The consensus-specific log-loss gain is not reproduced
  by daily controls, supporting a real but small calibration effect.

Decision: no consensus tilt adopted. For a top-3 product the close
penalty is negative; the open penalty's gain rests on the era where
the effect existed. If probability calibration (jodi/sangam pricing)
ever matters more than @3, close ×0.6–0.7 on consensus days is the
measured candidate. Shadow-score the open ×0.8 penalty prospectively
alongside the archive.

## F. Liquidity proxies — null (post-gap n is tiny)

Gap before draw: normal (≤2 cal days) n=4,090; gap 3–4 n=25;
gap 5–8 n=1; gap 9+ n=19; first draw after blank row(s) n=76.
Post-gap and post-blank salient rates are all within noise
(|z| ≤ 1.7, mostly ≤ 1) with no consistent direction; open repeat
after blanks 11.8% (n=76) vs 11.6% normal. Consensus-close
suppression is present in normal-gap draws (26/417 = 6.2%, z −2.50)
and absent-by-small-n elsewhere (0/11 post-blank). Nothing here is
usable; the market's closures (Diwali, 26 Jan, 15 Aug) do not
measurably change the next draw.

## G. Exploratory variants

- Root-consensus (day digital root = planet, n=450): open 7.3%
  (z −2.02, eras 4.0 / 10.7 / 7.3%), close 6.0% (z −2.79, eras
  7.4 / 4.7 / 6.0%) — same pattern as mod-10 consensus, marginally
  stronger z, same open era instability. The two definitions differ
  only on days 19/28/29 (n=404), where neither digit is suppressed
  close (root 10.1%, digit-sum 10.9%) — so root vs mod-10 is not
  distinguishable; keep the predeclared mod-10 definition.
- Unit == planet (n=407): open 8.6% (z −1.09), close 8.1% (z −1.21),
  E1-driven. Full-date root == planet (n=469): null both sides.
  Salience stacking beyond digit-sum×planet adds nothing.

## Bottom line for the model

Calendar/context adds no adopted change. Real: consensus close
suppression (6.1% vs 9.9% exp, era-stable, all digits) and
date-digit close suppression generally (root z −2.81) — but neither
converts into top-3 gains walk-forward. Null: weekday profiles,
planet daily, month position/end/start, month-of-year, festivals,
holidays, gaps/liquidity, bhagyank and other salience variants, open
side throughout. Shadow candidates only: consensus open penalty
×0.8, week-4 close-3 boost ×1.2. The date-repair blocks and duplicate
blank week should be kept in mind for any future date-derived feature.
