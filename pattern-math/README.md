# pattern-math

Kalyan panel chart — data pipeline + statistical analysis + self-updating
markdown reports and charts.

## Files

| path | what it is |
|------|------------|
| `fetcher.py` | fetches dpbossx.net chart, parses weeks → 6 draws/week, appends to CSV |
| `analysis.py` | the maths: distributions, chi-square, gaps, streaks, Markov transitions, walk-forward backtest |
| `report.py` | renders `analysis/reports/analysis-report.md` + `analysis/charts/*.png` |
| `run.py` | one command: fetch → analyze → predict → confirm → dashboard |
| `predictor.py` | prediction methods + evidence-weighted ensemble on open/close anks, walk-forward validation |
| `model_eval.py` | walk-forward model comparison by era: log-loss + top-3 vs uniform baseline |
| `tests/` | regression tests (`python3 -m unittest discover -s tests`) |
| `predict_report.py` | prediction report + auto-confirm log + accuracy scoreboard |
| `dashboard.py` | self-contained `dashboard.html` (embeds data; `--serve` for localhost:8765) |
| `data/kalyan.csv` | stored draw data (append-only) |
| `data/history.json` | raw parsed week structure |
| `analysis/reports/` | reports: analysis, prediction, predictions-log, accuracy scoreboard |
| `analysis/charts/` | generated charts |
| `docs/math-notes.md` | every formula used, with derivations |
| `.claude/skills/` | Claude Code skills: `pattern-math-update`, `pattern-math-analyze`, `game-rules` |

## Usage

```bash
cd ~/pattern-math
.venv/bin/python run.py              # fetch + analyze + predict + dashboard
.venv/bin/python run.py --no-fetch   # no fetch (analyze stored data only)
.venv/bin/python predictor.py        # walk-forward validation table
.venv/bin/python dashboard.py --serve  # serve dashboard at localhost:8765
```

Open `dashboard.html` directly in a browser too — it is self-contained.

In Claude Code, use `/pattern-math-update` for the standard refresh,
`/pattern-math-analyze` for custom questions, and `/game-rules` knowledge
is loaded automatically when discussing game mechanics.

## What the analysis honestly does and does not do

It **describes** the historical record: frequencies, deviations from
uniformity (chi-square), recurrence gaps, streaks, first-order transitions,
and walk-forward backtests of rules against the past.

It **cannot predict** future draws: each draw is independent, and any
apparent pattern in fair-random data is noise. The backtest harness exists
precisely to test claimed rules honestly — hit rate vs the fair baseline,
with the data split so the rule never sees the future.
