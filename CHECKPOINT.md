# MatchMaker checkpoint

**Resume phrase:** say **"Resume MatchMaker"** in any chat and Muse will
pick this project up from here.

Saved: 2026-12-19 (Asia/Kolkata)
Repo: https://github.com/chundya/MatchMaker
Local workspace: `~/workspace/projects/MatchMaker/`
Project: `pattern-math/` — Kalyan panel chart statistical analysis +
ank prediction.

## Where things stand

- Dataset rebuilt and complete: 4,283 rows / 4,142 valid jodis,
  2012-12-31 to 2026-12-18, in true sequence order.
  - The old dataset was missing 2023-04-17 to 2026-04-25 entirely;
    the old append-only fetcher could never fill a mid-history gap.
  - Fetcher now fills missing historical draws, never stores blank
    placeholders for unpublished draws, and preserves sequence order
    (the source site has some wrong-year weeks).
- Predictor bugs fixed: `family` is a real digit-taste method (was a
  copy of `freq`), recency no longer punishes never-seen anks,
  weekday targeting no longer aims at Sunday, Markov tables are
  separate per side.
- New ensemble, chosen by walk-forward evaluation 2018-2026
  (n=2,645, see `pattern-math/model_eval.py`): shrunk all-history
  frequency (weight 2) + digit-taste family (1) + open-repeat boost
  (1). Averaged 31.9% top-3 per side vs 30% fair baseline, log-loss
  2.3021 vs 2.3026 uniform, consistent across eras. Recency, Markov,
  dayfreq and freq200 scored below uniform in every era and carry
  zero ensemble weight.
- Honest ceiling: top-3 anks hit ~30% by chance per side, both sides
  ~9%. No model can hit every day.
- Prediction for 2026-12-19 from the new model: open 8, 9, 5;
  close 1, 2, 4; top jodis 81, 82, 84. The originally logged
  prediction for that day (open 9, 1, 3; close 8, 9, 5) was kept in
  `analysis/reports/predictions-log.csv` for integrity.
- Reports, charts and dashboard regenerated 2026-12-19.
- Tests: `cd pattern-math && python3 -m unittest discover -s tests`
- Full pipeline: `cd pattern-math && python3 run.py`
- Model evaluation: `cd pattern-math && python3 model_eval.py`

## Research findings (2026-12-19)

- Full web research on Kalyan guessing maths saved at
  `pattern-math/docs/guessing-methods-research.md` (also built into a
  "Kalyan Guessing Methods Research" page for Akshay). Headline: no
  credible evidence any chart formula, tipster, app, forum, channel
  or Telegram source beats fair-random baselines; no complete
  immutable timestamped track record found anywhere. Apparent hits
  are explained by coverage (a 4-digit set hits open-or-close 64% by
  chance), flexible after-the-fact scoring, and winner-only
  celebration. 33 claimed rules catalogued with implementable
  definitions; ranked backtest queue: published free-guessing
  recipe, persistence/cut transitions, Sadar/final/berij, hot vs
  cold/due top-3, weekday/line lags, family/count/red persistence,
  exact jodi repeat/transforms, 143 conditional, date-fix negative
  control, cross-market earlier-bazar rules. Alternative chart data
  sources listed there for cross-checking dpbossx (which has wrong
  date labels and malformed cells).
- Operator/human factor: no audited official draw procedure found;
  declaration times differ between sources; "operator picks the
  least-bet number" is an allegation, not proven for modern Kalyan.
- Akshay's least-bet / popularity-avoidance hypothesis: if bettors
  pile onto salient numbers (date digits, weekday/god/planet
  numbers, published guessing sets) and the operator sees the book,
  declared numbers should avoid the popular ones. Quick tests on the
  4,142 draws: close ank = date digit-sum only 8.79% (8.5% in
  2013-19, 9.08% in 2020-26) and = date unit digit 9.34%, while
  open matches the date at ~10.2%; Monday open ank 1 only 7.15%
  with 0 at 12.41%, consistent across eras; weekday planet-number
  matching ~10.1% open / 9.4% close; overall open 1 rarest (9.01%)
  but close 1 commonest (11.23%). Hints, not proof; multiple-testing
  caution applies. Test properly with pre-registered popularity
  proxies: date digits, weekday/god numbers, festivals, daily
  archived published guessing sets, loading-ank snapshots. Model
  form: base frequency minus popularity penalty, walk-forward.
- The 2026-12-19 prediction was deliberately NOT changed after this
  research, to keep the test clean.
- Standing instruction from Akshay (2026-12-19): every finding and
  update gets documented and pushed to GitHub each time.

## Next steps when resuming

1. Fetch latest data and check the 2026-12-19 result against both
   predictions; confirm the scoreboard updated.
2. Decide: daily scheduled run with the best-3 numbers.
   (GitHub is connected and the 2026-12-19 work was pushed to
   chundya/MatchMaker main as 5f99fa8, except the four chart PNGs,
   which the snapshot push cannot carry; regenerate them with
   pattern-math/run.py.)
3. Backtest the ranked rule queue from the research doc, plus the
   least-bet/popularity-avoidance proxies, pre-registered and
   walk-forward on the full dataset.
4. Optional deeper work: human-factor hypotheses (other bazars,
   calendar effects, close conditional on open) tested on holdout;
   betting-book data would be needed for a true operator model.
