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
- Result 2026-12-19 (Sat): 180-99-450, fetched from dpbossx and
  cross-checked on two independent chart sites (Mama567, Kurnool
  Bazar) on the evening of 2026-12-19. Open ank 9, close ank 9.
  Verification: the originally logged prediction hit both sides
  (open 9 was its #1, close 9 its #2; jodi 99 was #2 in its grid).
  The new model hit open (9 was #2 of 8, 9, 5) but missed close
  (1, 2, 4), so its 9-jodi grid missed. One draw proves nothing
  either way; note 9 was also the date unit digit and hit both
  sides, against that day's least-bet expectation. Scoreboard now
  (3 confirmed logged predictions): open@3 2/3, close@3 1/3,
  jodi-in-9 1/3, exact 0/3. Dataset now 4,284 rows / 4,143 valid
  jodis through 2026-12-19.
- New model prediction logged 2026-12-19 evening for the next draw,
  Monday 2026-12-21: open 9, 5, 3; close 1, 2, 4; top jodis 91, 92,
  94 (9 leads open via the repeat effect after Saturday's 9).
  Reports and dashboard regenerated.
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

- Least-bet follow-up research saved at
  `pattern-math/docs/least-bet-popularity-research.md`. Strongest
  operator evidence: Supreme Court of India, Zakir Abdul Mirajkar v.
  State of Maharashtra (24 Aug 2022) records the prosecution
  allegation that Mumbai Matka organisers identify the number with
  the least bets and declare it the winning digit; the judgment
  decided procedure, not whether rigging happens, and nothing proves
  it for current Kalyan. No audited draw process found. Our hints
  (date-root close avoidance, Monday open 1, close 1 commonest) are
  each ~2.5 sigma, i.e. expected extremes under multiple testing;
  treat history as exploratory and confirm on other bazars/future
  data. Even an 8.8% suppressed digit only lifts the average other
  digit to ~10.13%, below the ~10.53% break-even at 9.5x payout.
  Popularity proxies encoded in the report (date root, weekday
  planet/deity, lucky/unlucky, moolank weights, date jodis, doubles,
  786/108/143, festival tithi). Loading-ank meters publish no
  methodology and look modelled, not measured; test prospectively
  only. Ranked pre-registerable plan: prospective guessing-set
  avoidance, prospective loading, weekday-planet pooled, date-root
  pooled on untouched data, lucky/unlucky constants, panna-type mix
  diagnostic, red/date jodi shares, festival pooled. Power: a
  10%->8.8% effect needs ~4,900 sessions to detect, so pool bazars
  or accept only large effects are detectable.

- One-year rules backtest run 2026-12-19 (Akshay's chosen window;
  302 draws, walk-forward; `pattern-math/rules_backtest.py`, results
  in `pattern-math/docs/backtest-last-year-2026-12-19.md`). Current
  ensemble strongest top-3 overall (open 34.8%, close 33.1% vs 30%).
  Repeat-open 12.9%, hot30-open 35.8% (hot close below baseline),
  least-bet top-3 33.1/33.8 with close avoiding date digits
  (7.6%/7.0% vs 10%), 143 conditional 25.8% vs 20% (n=89). Weak:
  Sadar, cut transitions, same-weekday repeats, cold/due open,
  weekday frequency. No model change from one window; confirm
  hot30-open, least-bet exclusion and 143 across eras first.
  Akshay prefers recent-window backtests over old-data tests.

## Next steps when resuming

1. Done 2026-12-19 evening: result 180-99-450 verified against both
   predictions (see above), scoreboard updated, Monday 2026-12-21
   prediction logged. Next: check that Monday result when it lands.
   GitHub push of the least-bet doc + this update is still pending
   the approval card already shown to Akshay; do not re-ask or
   re-run until he answers it.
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
