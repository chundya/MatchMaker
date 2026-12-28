# Close-given-open at panna level — 2026-12-27 (Sunday, no draw)

Next module in the queue after panna transitions (2026-12-26), run on
the Sunday off-day so the answer is in hand before Monday's draw: once
the open panna is declared (~3:45pm), does it carry information about
the close panna (~5:45pm) beyond the current joint model? This is the
one conditional that could still change a pick between declarations.
Script: `pattern-math/close_given_open_test.py`. Dataset: 4,135 valid
draws through 2026-12-26.

## Predeclared test

Four encodings fixed before running, all reported: (A) digit-overlap
factor by multiset overlap k=0..3 between open and candidate close
panna; (B) type factor by (open type, candidate type); (C) A x B;
(D) ank-relation factor (close ank same / cut / other vs open ank —
retesting the 2026-12-21 salient-completion idea as a shrunk tilt
rather than a ban). Factors estimated from history pairs only, shrunk
toward 1 with 200 pseudo-pairs, measured against counts expected
under the base close model given the actual open pannas. Walk-forward
over the last 1,208 draws (last302 / prior302 / prior604), refit every
30 draws, target day's open panna used (known before the close).
Metrics: close panna log-loss, top-10 panna rate, close ank@3.

## Results

- Descriptive (4,135 same-day pairs): the close panna avoids the open
  panna's digits. Exact same panna 0.29% vs 0.54% expected under
  independence; mean overlap 0.734 vs 0.764 expected; overlap k>=2
  observed 474 vs 561 expected (ratio 0.85), below expectation in
  every era block (last302 0.87, prior302 0.94, prior604 0.74,
  earlier 0.85) and within SP-open/SP-close pairs alone (k2: 376 vs
  424 expected; k3: 11 vs 20), so it is not a type-mix artefact.
  Negative control (today's open vs next draw's close) goes the other
  way: exact repeat 0.82%, mean overlap 0.781 vs 0.764 expected — the
  suppression is same-day specific.
- Type (B): DP-after-DP clustering again (full-history factor 1.24;
  close DP rate after open DP 32.5% in earlier data, 36.8% prior302)
  but reversed in the last 302 (18.3% after open DP vs 22.1% after
  open SP) — the same era flip as yesterday's panna-transition test.
- Ank-relation (D): clean null. Close ank = open ank 10.18%, = cut
  9.96%, factors 1.017 / 0.997 against base-model expectation. The
  open ank tells us nothing about the close ank.
- Walk-forward log-loss, base -> A / B / C / D:
  - last302: 5.2489 -> 5.2461 / 5.2540 / 5.2507 / 5.2492
  - prior302: 5.2785 -> 5.2778 / 5.2711 / 5.2698 / 5.2786
  - prior604: 5.2493 -> 5.2445 / 5.2491 / 5.2438 / 5.2500
  Overlap (A) improves log-loss in all three blocks — the first
  conditional tilt to do that — but the gains are small
  (0.0007-0.0048) and do not convert: top-10 panna rate falls in
  last302 (10.3% -> 8.9%) while rising in the older blocks, and
  close ank@3 falls in two of three blocks (last302 33.4% -> 32.1%,
  prior604 30.6% -> 29.5%). Type (B) helps older blocks, hurts the
  recent one, as in the transition test.

## Verdict and Monday implication

No model change, and Monday's logged close (anks 1, 2, 4) stands
whatever the open is. The overlap suppression looks real at panna
level — consistent across eras, same-day specific, not explained by
type mix — but at the shrunk strength tested it reshuffles panna
rankings without reliably improving top-10 or ank@3, so it does not
yet earn a place in the picks. It is the strongest conditional signal
found so far and the first candidate for the panna/sangam ranking if
it keeps improving log-loss prospectively; at single-panna payout
140-160x (break-even ~0.63-0.71% per panna) a tilt of this size moves
individual panna probabilities by only a few percent relative.

Concrete Monday check: applying the full-history A-tilt to Monday's
close distribution, only 7 of the 220 possible open pannas would
change the close ank top-3 set at all (058, 089, 166, 234, 247, 248,
258 — each swapping 4 out for 8), and the evidence is not strong
enough to act on even those. So: open declaration Monday afternoon
needs no close revision; the logged numbers are final. Next in
queue: archive scoring (needs more captured days), regime detection
(the DP-clustering era flip now seen in two independent tests).
