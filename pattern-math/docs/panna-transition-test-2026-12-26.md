# Panna transitions — 2026-12-26 grind

Next module in the queue Akshay approved on 2026-12-25 (after
digit-pair correlations): does yesterday's panna, same side, carry
information about today's panna beyond the current joint model?
Script: `pattern-math/panna_transition_test.py`. Dataset: 4,135 valid
draws through 2026-12-26 (Saturday's 280-04-347 fetched by the
pipeline and cross-checked on sattamatkaapp.online, kalyanmatka.help
and Mama567 panel charts, all agreeing). Close-given-open same-day is
a separate queue item and was not tested here.

## Predeclared test

Three encodings fixed before running, all reported: (A) digit-overlap
factor by multiset overlap k=0..3 between previous and candidate
panna; (B) type-transition factor by (prev type, candidate type);
(C) A x B. Each factor estimated from history pairs only, shrunk
toward 1 with 200 pseudo-pairs, and measured against counts expected
under the base panna model given the actual previous pannas — so it
cannot re-count type/digit-taste effects already in the model.
Walk-forward over the last 1,208 draws (blocks last302 / prior302 /
prior604), refit every 30 draws, ank ensemble every draw. Metric:
panna log-loss and top-10 hit rate vs the joint-model base.

## Results

- Descriptive (4,134 lag-1 pairs/side): exact panna repeat open
  0.63% vs 0.54% base-model expected, close 0.46% vs 0.54%; mean
  digit overlap open 0.775 vs 0.764 expected, close 0.782 vs 0.766.
  Lag-6 negative control: open exact repeat 0.58% and overlap 0.776
  — as high as lag-1, so the open elevation is not a yesterday
  effect; close lag-6 is below expectation (0.39%, overlap 0.749).
- Full-history type factors show DP-after-DP clustering (factor
  1.13 open / 1.18 close; SP->DP 0.95 / 0.93). But era check kills
  it as a live rule: DP rate after a DP vs after an SP was elevated
  in prior604 (open 34.4% vs 24.5%, close 29.1% vs 18.9%) and
  earlier, yet in the last 302 it vanished/reversed (open 23.9% vs
  23.4%, close 15.6% vs 22.7%). Recent data is what Akshay asked to
  emphasise, and there the effect is gone.
- Walk-forward log-loss, base -> A / B / C:
  - last302: open 5.2557 -> 5.2563 / 5.2559 / 5.2565 (all worse);
    close 5.2489 -> 5.2468 / 5.2535 / 5.2515 (only A better).
  - prior302: open 5.2708 -> 5.2719 / 5.2698 / 5.2709;
    close 5.2785 -> 5.2785 / 5.2749 / 5.2749.
  - prior604: open 5.2891 -> 5.2895 / 5.2856 / 5.2860;
    close 5.2493 -> 5.2501 / 5.2440 / 5.2448.
  Overlap (A) worsens open in all three blocks. Type (B) helps the
  older blocks and hurts the most recent one on both sides — the
  era pattern above. Top-10 hit rates move inconsistently and fall
  in last302 (open 8.6% -> 8.3% under A/C; close 10.3% -> 9.6%).

## Verdict

No model change. Yesterday's panna adds nothing reliable on top of
the joint model: overlap tilts hurt, and type clustering is an
older-era pattern that has switched off in the recent window.
Fitting it now would be chasing the era that suggested it. At
single-panna payout 140-160x (break-even ~0.63-0.71% per panna) and
ank 9.5x (break-even ~10.5%), a tilt this unstable does not change
which picks are least-bad. Next in queue: close-given-open at panna
level, then archive scoring and regime detection — the DP-clustering
era flip is itself a small regime-detection candidate.

## Saturday verification and Monday 2026-12-28 logged prediction

Saturday 2026-12-26 result 280-04-347 (open 0, close 4), a consensus
day (date digit-sum 8 = Saturday/Saturn 8); flagged digit 8 landed on
neither side. Logged prediction (open 6,9,5 / close 1,2,4) missed
open, hit close 4 at #3 (close panna 347 not in ank-4 top pannas),
jodi 04 outside the 9-grid. Scoreboard (9 confirmed): open@3 4/9,
close@3 4/9, jodi-in-9 3/9, exact 0/9, vs ~30% per side / 9% grid
fair baselines — nine draws prove nothing either way.

Monday 2026-12-28 is a normal draw day (Sunday 27th skipped).
Model unchanged; open 0 leads via the repeat boost after Saturday's
open 0, on the stable 9,5 core; close core 1,2,4 unchanged.
Panna-first, from the joint model:

- Open pannas by leading ank: ank 0 (p .108): 569, 578, 479;
  ank 9 (p .102): 568, 469, 379; ank 5 (p .100): 690, 267, 456.
  -> implied open anks 0, 9, 5.
- Close pannas by leading ank: ank 1 (p .103): 146, 678, 579;
  ank 2 (p .102): 156, 679, 147; ank 4 (p .101): 167, 158, 149.
  -> implied close anks 1, 2, 4.
- Top jodis 01, 02, 04 (grid 01,02,04,91,92,51,94,52,54).

Break-even honesty: only the #1 open ank 0 (model p 10.8% vs ~10.5%
break-even at 9.5x) and top jodi 01 (~1.11% vs ~1.05% at 95x) sit
above their break-even lines, and only just; every other pick is
below. No promises.
