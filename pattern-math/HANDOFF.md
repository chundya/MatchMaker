# HANDOFF — pattern-math project state

*Written: 2026-10-29 evening. Read this first in a new session.*

## Where we are

Project at `~/pattern-math/` — statistical analysis + prediction system for
the Kalyan panel chart (single bazar), data from dpbossx.net.

- **Dataset**: 3,292 draws (2012-12-31 → 2026-10-29) in `data/kalyan.csv`,
  append-only. Includes the current partial week (Mon 26 – Thu 29 Oct).
- **Venv**: `.venv/` with matplotlib + numpy already installed.

## What was established (do not re-derive)

1. **Game rule (verified on 3,186 rows)**: `open ank = sum(open panna digits)
   mod 10`, same for close; `jodi = open ank + close ank`. Only ~1.5% site
   typos violate it. Predicting jodi == predicting two digits 0–9.
2. **Data is fair-random**: jodi χ² p=0.82, open-ank χ² p=0.17, parity 50.1%,
   mean digit-sum 9.04, mean runs 2.08. All five prediction methods score at
   or near the fair baseline (10% top-1, 30% top-3) in walk-forward validation.
3. **Reverse engineering of 2026-10-29 (130-48-558)**: every candidate rule
   (digit-position, within-draw open→close, panna reuse) collapsed to
   baseline out-of-sample. Tool: `reverse_engineer.py <date>`.
4. **Adjacent-panna reuse** (close t == open t+1) is a marginal effect of
   popular pannas (1.22×, z=0.9) — NOT a mechanism.
5. **Baselines are the yardstick**: ank top-1 = 10%, top-3 = 30%; jodi
   top-9 = 9%, exact = 1%. Judge everything against these.

## Predictions currently logged (auto-confirm on next fetch)

| target | open top-3 | close top-3 | status |
|---|---|---|---|
| 2026-10-26 | 0,3,6 | 0,4,5 | confirmed: open HIT, close miss, jodi miss |
| 2026-10-30 (Fri) | 1,0,9 | 0,5,8 | **PENDING — check first thing tomorrow** |
| 2026-10-31 (Sat) | *(not yet logged — predict after Friday's result)* | | |

Top jodis for Oct 30: 10, 00, 90, 15, 18, 05, 08, 95, 98.

## First commands for a new session

```bash
cd ~/pattern-math
.venv/bin/python run.py        # fetch latest results -> auto-confirm pending
                               #   predictions -> regenerate reports + dashboard
cat analysis/reports/prediction-accuracy.md   # scoreboard after confirm
open dashboard.html            # or: .venv/bin/python dashboard.py --serve
```

- Fetching is **incremental** — only new dates are appended; history.json
  keeps just the last 8 weeks. Never re-download everything.
- If the newest site row is missing, remember the site omits `</tr>` on the
  live row and publishes partial weeks Mon→Sat progressively (fixed in
  `fetcher.py` — parser splits on `<tr>` and accepts 3-cell groups).

## Key files

| file | role |
|---|---|
| `fetcher.py` | incremental fetch+parse (append-only CSV) |
| `analysis.py` | distributions, chi-square, gaps, streaks, transitions, backtests |
| `predictor.py` | 5 methods + ensemble; `walk_forward_validate()`; run directly for the validation table |
| `predict_report.py` | prediction report, `predictions-log.csv`, auto-confirm, scoreboard |
| `dashboard.py` | self-contained `dashboard.html`; `--serve` → localhost:8765 |
| `reverse_engineer.py` | forensic sweep of any past draw: `python3 reverse_engineer.py 2026-10-29` |
| `report.py` | statistical analysis report + 4 charts |
| `run.py` | one command: fetch → analysis → prediction → dashboard |
| `docs/math-notes.md` | all formulas |
| `.claude/skills/` | `game-rules`, `pattern-math-update`, `pattern-math-analyze` |

## Skills available in-session

- `game-rules` — terminology, derivation rule, schedule, baselines (read it
  before discussing game mechanics).
- `pattern-math-update` — the standard refresh procedure.
- `pattern-math-analyze` — ad-hoc questions ("is X due?", "test this rule").

## Tomorrow's agenda (as discussed)

1. Run `run.py`, confirm the Oct 30 prediction (open 1/0/9, close 0/5/8).
2. Log + predict the next draw (Sat 31 Oct) using data through Friday.
3. Watch the scoreboard trend — meaningful only after ~50 confirmations;
   single hits/misses are noise either way.
4. User may want: more bazars, weight-tuning of the ensemble, or new rule
   families for `reverse_engineer.py`.

## Honest-positioning reminders

- Present predictions WITH their fair-random chances; never as certainties.
- "Confirming" means walk-forward backtesting, never in-sample pattern fit.
- Matka betting is illegal in most Indian states — keep this on the
  analysis side of the line.
- Env setup for the session lives in `~/pattern-math/env.sh` (contains the
  auth token — do not commit/share).
