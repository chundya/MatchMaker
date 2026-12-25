# Digit-pair correlations inside pannas — 2026-12-25 grind

Module #2 from the queue Akshay approved on 2026-12-25 evening
("try to find figure out more modules... multiple approaches").
Script: `pattern-math/digit_pair_test.py`. Dataset: 4,134 valid draws
through 2026-12-25 (Friday's 367-62-237 fetched by the pipeline and
cross-checked on sattamatkaapp.online, kalyanmatka.help and Mama567
panel charts, all agreeing).

## Question and predeclared test

Beyond panna-type mix (SP/DP/TP) and single-digit taste — both already
in the panna model — are particular digit *pairs* inside a panna
favoured or avoided? Fixed before running: pair factor =
(obs + 200)/(expected-under-taste + 200) for each of the 55 unordered
pairs; a panna's score is the product of its 3 pair factors, applied at
half weight (lambda = 0.5) on top of the base panna model. Walk-forward,
refit every 30 draws, blocks last 302 / prior 302 / prior 604. Plus a
split-half stability check on the 55 pair log-ratios.

## Results

- Split-half correlation of pair log-ratios: r = 0.58 open, 0.59 close.
  Looks strong — but decomposed (exploratory), almost all of it is the
  10 *double* pairs (11, 55, 66, 77, 99 most avoided, ratios 0.71-0.83):
  r = 0.55/0.62 for doubles vs only r = 0.20/0.23 for the 45
  distinct-digit pairs. Double-pair avoidance is the DP/TP suppression
  the type prior already captures; it is not new pair information.
- Most favoured distinct pairs (full history, obs/expected): open 13
  (1.17), 57 (1.14), 08 (1.12); close 59 (1.17), 26 (1.15), 67 (1.14).
  With 45 pairs tried per side, extremes of this size are expected
  under noise; the weak split-half r for distinct pairs says most of
  it does not persist.
- Walk-forward panna log-loss, base -> pair-augmented:
  - last 302: open 5.2577 -> 5.2572, close 5.2493 -> 5.2473
  - prior 302: open 5.2741 -> 5.2750 (worse), close 5.2797 -> 5.2783
  - prior 604: open 5.2889 -> 5.2891 (worse), close 5.2488 -> 5.2481
  Top-10 panna hit rate moves inconsistently (e.g. prior-604 close
  6.3% -> 4.5%, last-302 open 9.9% -> 9.6%; uniform 4.5%).

## Verdict

No model change. The pair layer mostly re-discovers type avoidance;
distinct-pair effects are weak and unstable, log-loss gains are
close-only and tiny (<=0.002), and open gets worse in two of three
blocks. At single-panna payout 140-160x, break-even is ~0.63-0.71%
per panna and our top pannas sit ~0.69-0.76%, so a pair tilt this size
does not change which pannas are least-bad. If revisited, the honest
next encoding is distinct-pairs-only with the type prior held fixed,
predeclared before testing — not tuned on these blocks.

## Saturday 2026-12-26 logged prediction (panna-first format)

Pipeline rerun 2026-12-25 evening; Friday confirmed in the log
(open hit, close hit, jodi in grid). Scoreboard (8 confirmed):
open@3 4/8, close@3 3/8, jodi-in-9 3/8, exact 0/8. Saturday is a
normal Mon-Sat draw day. Model unchanged; numbers repeat Friday's
because Friday's open 6 renews the repeat boost on top of the stable
9,5 core, and the close core 1,2,4 is long-run frequency.

- Open pannas by leading ank: ank 6 (p .109): 367, 790, 169, 268, 457;
  ank 9 (p .102): 568, 469, 379, 478, 289;
  ank 5 (p .100): 690, 267, 456, 780, 168.
  -> implied open anks 6, 9, 5.
- Close pannas by leading ank: ank 1 (p .103): 146, 678, 579, 489, 560;
  ank 2 (p .102): 156, 679, 147, 589, 246;
  ank 4 (p .101): 167, 158, 149, 356, 789.
  -> implied close anks 1, 2, 4.
- Top jodis 61, 62, 64 (grid 61,62,64,91,92,51,94,52,54).

Top single panna ~0.74% vs ~30% top-3 ank chance per side: pannas are
the finer, harder layer, exactly as Akshay noted. No promises.
