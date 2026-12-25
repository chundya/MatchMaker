# Joint (dependent) panna -> ank model — 2026-12-25

Trigger: Friday 2026-12-25 result 367-62-237. Open ank 6 hit at #1 and
367 was the panna model's top pick inside ank 6; close ank 2 hit at #2
but close panna 237 was not in that ank's top-3 pannas. Akshay asked
whether to trace panna/ank/jodi in parallel or dependent, noting panna
determines ank but not vice versa. Decision: dependent, one joint model.

## Structure

    joint(panna) = panna_model(panna) * ensemble_ank[ank(panna)]
                   / panna_model_implied_ank[ank(panna)]

The ank ensemble (shrunk long-run frequency + digit-taste family +
open-repeat boost) sets each ank's total probability — its marginal is
preserved exactly — and the panna model (type prior x digit taste,
`panna_backtest.py`) splits that total among the 22 pannas inside the
ank. Top pannas, top-3 anks, jodis and sangam candidates all read off
this one distribution, so they cannot contradict each other. Script:
`pattern-math/joint_model_test.py`.

## Walk-forward test (full, not sampled)

4,133 draws through 2026-12-24 (Friday's result not in the dataset yet,
so no leakage). Panna model refit every 30 draws, ensemble every draw,
history strictly before target. Blocks: last 302 / prior 302 / prior
604 / last 1,208 combined.

Combined last 1,208:
- Open: panna log-loss joint 5.2764 vs panna-only 5.2776 vs
  independent-digit 5.2913. Top-10 panna 8.2% joint / 8.3% panna-only
  (uniform 4.5%); top-20 joint 16.7% (uniform 9.1%).
- Close: log-loss joint 5.2565 vs panna-only 5.2567 vs independent
  5.2692. Top-10 panna 6.5% both (uniform 4.5%); top-20 joint 13.2%.
- Ank top-3: joint/ensemble 32.0% open / 31.8% close vs panna-implied
  anks 31.1% / 28.4% (fair 30%). This is the dependent structure's real
  value: panna-only ranking would give up the ensemble's ank edge,
  especially on the close; the joint model keeps it exactly.
- Jodi: top-9 grid 10.7%, top-3 jodis 4.0% (fair 9% / 3%).

Era blocks are consistent in direction (joint log-loss <= panna-only
in 5 of 6 block-sides, the exception prior-604 close by 0.0005), but
the joint-vs-panna-only panna gain is tiny; the gain over
independent-digit pannas is the larger, real effect, as in the
2026-12-24 panna backtest. Note the sampled estimate quoted to Akshay
on 2026-12-25 evening (top-10 panna 11-16%) was optimistic; the full
walk-forward figure is 6.5-8.2% depending on side. Still well above
the 4.5% uniform baseline, and still nowhere near daily certainty:
a top-10 panna list misses ~92-94% of days.

## What changes

- Presentation from Saturday 2026-12-26: pannas first (top pannas
  inside each leading ank), then the anks they imply, then jodis —
  the order the result is generated in.
- Ank picks themselves do not change: by construction the joint
  model's ank marginal is the existing ensemble.
- Panna/sangam pricing guidance from the 2026-12-24 backtest stands
  (triple pannas especially poor value; high-digit single pannas
  least-bad). At 140-160x for a single panna, break-even is ~0.65%
  per panna; even the joint model's top panna is only ~0.70-0.76%,
  so this is a least-bad ranking, not a money printer.
