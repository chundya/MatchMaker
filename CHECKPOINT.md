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
- Era check run 2026-12-19 evening (`pattern-math/era_check.py`,
  `pattern-math/docs/era-check-2026-12-19.md`): six 302-draw
  blocks, confirmation pooled over the five years before the
  discovery window. Hot30-open does not confirm (35.8% last year,
  30.3% prior five years) and 143 does not confirm (25.8% vs
  20.6% prior pooled, baseline 20%) — both dropped as candidates.
  Least-bet close partly confirms (31.9% prior pooled, z +1.57,
  above baseline 4 of 5 prior years) but plain long-run frequency
  close scored 31.6% over the same period, so the salient-digit
  exclusion itself added only ~+0.3pp — most of the effect is the
  frequency component already in the ensemble. Least-bet open
  does not confirm (29.7%). No model change; a small close-side
  popularity penalty stays a possible future tweak pending
  prospective guessing-set archives or pooled other-bazar data.

## Stakes (keep in mind — Akshay, 2026-12-21)

Typical payout multipliers (rates vary by bookie/app): single ank
9-9.5x (fair 10x, break-even ~10.5% hit rate), jodi 90-95x (fair
100x), single panna 140-160x, double panna 280-320x, triple panna
700-1,000x, half sangam 1,000-1,400x (Rs10 -> Rs10,000+), full
sangam 10,000-15,000x (Rs10 -> Rs1,00,000+). Every rate sits below
fair odds: the house edge is built in, so any model edge must first
clear that margin (top-3 ank at fair randomness loses ~5% of stake
in expectation).

- Draw-mechanism research (2026-12-21, Akshay's request to consider
  all factors): full report in
  `pattern-math/docs/draw-mechanism-research.md`. No audited/witnessed
  modern Kalyan draw or named declarer found. History: NY cotton
  rates (external) -> Kalyanji Bhagat 1962 card picking (Q=11/K=12,
  Jack discarded) -> Ratan Khatri 40-card pot (face cards removed,
  A-10 x4 suits, 10->0, reporters/patrons drew) -> private
  declaration; police allege computer/mobile fixing (2008),
  prosecutors alleged least-bet declaration (SC 2022). Panna-type
  mix in our data (~75.4/24.5/0.15 SP/DP/TP) fits no symmetric
  sampling: independent digits predict 72/27/1, Khatri 40-card
  without replacement 77.7/21.9/0.4; triple pannas are far rarer
  than any card model predicts, implying specific TP avoidance
  (operator liability / human picker / software), with mild DP
  avoidance. Ranked tests: type model, close-given-open salient
  jodi completion, pre-registered popularity proxies, digit/ank/
  within-cell fingerprints, cross-bazar merge, regime breaks, data
  audit. Tilt models only; no deterministic least-bet assumption.

- 2026-12-21 result 347-46-600 (open 4, close 6): logged prediction
  missed both sides and jodi grid. Salient-completion exclusion test
  (exclude close digits that are repeat/cut/date/planet/143-salient,
  pick top-3 frequent of rest): last 302 draws 32.5% vs 33.1% base,
  prior 1,510 draws 30.3% vs 31.6% base — exclusion hurts, so no
  close-logic change. Panna-type avoidance is symmetric across anks,
  so it changes panna/sangam modelling, not ank picks.

- Scoreboard after 2026-12-21 (4 logged predictions): open@3 2/4,
  close@3 1/4, jodi-in-9 1/4. Tuesday 2026-12-22 prediction logged:
  open 4,9,5; close 1,2,4; top jodis 41,42,44. Pipeline rerun and
  reports/dashboard regenerated 2026-12-21 evening.
- 2026-12-22 result 379-92-679 (open 9, close 2), cross-checked on
  sattamatkaapp.online and kalyanmatka.help panel charts and fetched
  into the dataset from dpbossx by the pipeline (716 weeks, 1 draw
  added). Logged prediction hit both sides (open 9 was #2 of 4,9,5;
  close 2 was #2 of 1,2,4) and jodi 92 was in the 9-grid (not in the
  top-3 jodis 41,42,44). Against the ~30% per-side / 9% jodi-grid
  fair baselines, one day proves nothing. Scoreboard after
  2026-12-22 (5 logged predictions): open@3 3/5, close@3 2/5,
  jodi-in-9 2/5, exact 0/5. Model unchanged; Wednesday 2026-12-23
  prediction logged by pipeline rerun 2026-12-22 evening: open
  9,5,3; close 1,2,4; top jodis 91,92,94. Reports/dashboard
  regenerated. No paper-trading, shadow/consensus or after-open
  tracking added (Akshay declined those 2026-12-21).

- 2026-12-24 late: Akshay asked to push top-3 hit rate from ~30% toward
  50%. Ran deep ML search (pattern-math/ml_search.py): candidate-digit
  features (frequencies, gaps, lags, calendar salience, consensus flag),
  logistic regression / random forest / gradient boosting, walk-forward
  era blocks. Best: open logreg 32.3% top-3, close ~30.6-31.8%; log-loss
  no better than ensemble (2.3021). No ML model finds structure beyond
  the ensemble in chart history alone. 50% top-3 would need the three
  picks to average ~16.7% each vs ~10-11% observed maximum digit rates;
  only new information (cross-bazar data, prospective guessing/loading
  archive) could plausibly move the needle, and even then not to 50%.

- 2026-12-24 late: Akshay chose avenue 2 (prospective guessing/loading
  archive, now scheduled Mon-Sat pre-open) and avenue 3 (panna-level,
  his priority), skipping cross-bazar. Panna backtest done same night:
  docs/panna-backtest-2026-12-24.md. TP avoidance strengthening (0 TP in
  last 604 pannas; 222/555/999 never seen); open digit taste gradient
  toward high digits; panna model beats independent-digit log-loss in
  every block/side but implied ank top-3 only 28-31%.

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

- Daily grind 2026-12-23 (morning, before the draw): consensus-day
  test — the pre-declared indicator from the least-bet research
  (date digit-sum = weekday planet number; today Wed 23rd: 2+3=5=
  Mercury). On 438 such days in 4,284 draws, the consensus digit
  landed open 7.8% (9.9% expected from base rates) and close only
  5.7% (9.6% expected, z ~ -3.0), suppressed in every era
  (close 5.4-6.3%) and for every digit. Walk-forward top-3 on
  consensus days improves only ~+0.7pp by excluding it (open
  29.8->30.5%, close 35.0->35.7%, n=406) since it is rarely in the
  top-3 anyway. Script: pattern-math/consensus_day_test.py. No
  model/prediction change: today's logged open 9,5,3 / close 1,2,4
  stands (close already excludes 5; open 5 is the flagged risk).
  Candidate small consensus-day penalty pending prospective data;
  tonight's grind should pick a different test.

- 2026-12-23 result 160-73-689 (open 7, close 3), cross-checked on
  kalyanmatka.help and Mama567 panel charts (close watch had already
  confirmed it on Kurnool Bazar and kalyanmatka.help; pipeline fetch
  from dpbossx added the same draw). Logged prediction (open 9,5,3 /
  close 1,2,4) missed both sides and jodi 73 was outside the 9-grid —
  a clean miss, in line with the ~30% per-side / 9% grid fair
  baselines. Note the consensus digit 5 did not land on either side,
  consistent with the morning test but one day proves nothing.
  Scoreboard after 2026-12-23 (6 logged predictions): open@3 3/6,
  close@3 2/6, jodi-in-9 2/6, exact 0/6. Model unchanged; Thursday
  2026-12-24 prediction logged by pipeline rerun 2026-12-23 evening:
  open 7,9,5; close 1,2,4; top jodis 71,72,74 (7 leads open via the
  repeat boost after Wednesday's open 7; 9,5 are the stable core and
  the close core 1,2,4 is unchanged). Reports/dashboard regenerated,
  tests pass (5/5).
- Daily grind 2026-12-23 (evening): double-jodi (red jodi 00-99)
  suppression test, pre-declared in the least-bet research queue.
  Clean null: doubles landed 420/4,146 = 10.13% vs 9.98% expected
  under open/close independence (z=+0.33), negative controls matched
  (open vs next close 10.11%), every era block 9.8-10.7%, last 302
  draws 9.93%. No penalty on doubles in the jodi grid; if popularity
  avoidance is real it is specific to the consensus digit, not
  salient jodis generally. Script: pattern-math/double_jodi_test.py.

- 2026-12-24 result 790-60-479 (open 6, close 0), cross-checked on
  sattamatkaapp.online and kalyanmatka.help panel charts (close watch
  had already confirmed it on Mama567 and satta4umatka.live; pipeline
  fetch from dpbossx added the same draw). Logged prediction (open
  7,9,5 / close 1,2,4) missed both sides and jodi 60 was outside the
  9-grid — second clean miss in a row, in line with the ~30% per-side
  / 9% grid fair baselines. Scoreboard after 2026-12-24 (7 logged
  predictions): open@3 3/7, close@3 2/7, jodi-in-9 2/7, exact 0/7.
  Model unchanged; Friday 2026-12-25 prediction logged by pipeline
  rerun 2026-12-24 evening: open 6,9,5; close 1,2,4; top jodis 61,
  62, 64 (6 leads open via the repeat boost after Thursday's open 6).
  Christmas Day is a draw day: Kalyan ran on 25 Dec every year in the
  dataset including 2025, and the 25 Dec 2026 market timetable lists
  Kalyan as usual. Reports/dashboard regenerated, tests pass (5/5).
- Daily grind 2026-12-24 (evening): constant lucky vs unlucky ank
  test (P6/P7, ranked #5 in the least-bet research queue): lucky
  {7,9,1} vs predicted-unpopular {0,4,8}. Clean null at set level on
  4,147 draws — lucky 29.64% open / 30.19% close, unpopular 29.56% /
  29.97%, all |z| < 0.61 vs 30%, no consistent era pattern; members
  cancel (open 1 rarest at 8.99%, open 9 commonest at 10.85%, close 1
  commonest close ank at 11.21%). Recent open data runs against the
  hypothesis (lucky 36.09% in the last 302). Walk-forward, banning
  lucky digits from a frequency top-3 hurts both sides (open
  29.91% -> 29.28%, close 31.53% -> 30.55%), so no lucky penalty and
  the model's open 9 / close 1 picks stand. Script:
  pattern-math/lucky_unlucky_test.py.
- 2026-12-25 result 367-62-237 (open 6, close 2), cross-checked live
  on two sources each side (open DPBOSS + Satta Matka Result ~16:03
  IST; close kalyanmatka.help + sattamatkaapp.online ~18:01 IST, both
  sides landed late). Logged prediction (open 6,9,5 / close 1,2,4)
  hit both sides: open 6 at #1 with 367 exactly the panna model's top
  panna inside ank 6; close 2 at #2, jodi 62 in the grid and #2 of top
  jodis 61,62,64; close panna 237 was NOT in ank 2's top-3 pannas.
  Scoreboard after 2026-12-25 (8 logged): open@3 4/8, close@3 3/8,
  jodi-in-9 3/8, exact 0/8. Both sides hitting is ~9% by chance: a
  good day, not proof. Guessing/loading archive day one captured
  pre-open (two guessing sources + provisional/final loading,
  timestamped and hashed; dpbossx.net unreachable, recorded as such),
  committed locally as 5304864.
- 2026-12-25 evening: Akshay asked parallel vs dependent tracing for
  panna/ank/jodi (panna determines ank, not vice versa). Decision:
  dependent, one joint model — panna probabilities (type prior x digit
  taste) tilted so each ank's total equals the ensemble ank
  probability; pannas/anks/jodis all derived from that single
  distribution. Full walk-forward test run same evening
  (pattern-math/joint_model_test.py, docs/joint-panna-ank-model-
  2026-12-25.md): last 1,208 draws, top-10 panna 8.2% open / 6.5%
  close vs 4.5% uniform (the sampled 11-16% quoted earlier that
  evening was optimistic — corrected in the doc), panna log-loss
  joint <= panna-only in 5 of 6 block-sides, and ank@3 preserved at
  ensemble level (32.0/31.8%) where panna-implied anks alone drop to
  31.1/28.4%. Ank picks unchanged by construction.
- Daily grind 2026-12-25 (evening): Friday formally verified —
  pipeline fetch added 367-62-237 (dataset 4,134 valid draws),
  cross-checked on sattamatkaapp.online, kalyanmatka.help and Mama567
  panel charts; log confirmed open/close/jodi-grid hits, scoreboard
  open@3 4/8, close@3 3/8, jodi-in-9 3/8, exact 0/8. Saturday
  2026-12-26 (normal draw day) logged in panna-first format, model
  unchanged, numbers repeat Friday's (open 6 repeat boost renewed +
  stable 9,5 core; close core 1,2,4): open ank 6 pannas 367/790/169,
  ank 9 568/469/379, ank 5 690/267/456 -> anks 6,9,5; close ank 1
  146/678/579, ank 2 156/679/147, ank 4 167/158/149 -> anks 1,2,4;
  top jodis 61,62,64. Exploration: digit-pair correlations (module #2
  of Akshay's approved queue; pattern-math/digit_pair_test.py,
  docs/digit-pair-test-2026-12-25.md). Split-half pair stability
  r~0.58 both sides is mostly double pairs (DP/TP avoidance already in
  the type prior); distinct pairs only r~0.20-0.23. Pair-augmented
  panna log-loss improves close in all 3 blocks (<=0.002) but worsens
  open in 2 of 3; top-10 inconsistent. No model change. Next module
  in queue: panna transitions. Tests pass (5/5).
- 2026-12-26 result 280-04-347 (open 0, close 4), cross-checked on
  sattamatkaapp.online, kalyanmatka.help and Mama567 panel charts;
  pipeline fetch added the same draw (dataset 4,135 valid draws).
  Consensus day (2+6=8 = Saturday/Saturn); flagged digit 8 landed on
  neither side. Logged prediction (open 6,9,5 / close 1,2,4) missed
  open, hit close 4 at #3 (panna 347 not in ank-4 top pannas), jodi
  04 outside the 9-grid. Scoreboard after 2026-12-26 (9 confirmed):
  open@3 4/9, close@3 4/9, jodi-in-9 3/9, exact 0/9. Earlier that
  day Akshay asked for channel logic, not outcomes ("keep digging");
  seven formalised channel theories all sat at coverage baseline
  (docs/channel-logic-2026-12-26.md). Guessing/loading archive day
  two captured pre-open (dpbossx.net unreachable, recorded).
- Daily grind 2026-12-26 (evening): panna transitions module
  (pattern-math/panna_transition_test.py,
  docs/panna-transition-test-2026-12-26.md). Predeclared overlap /
  type / combined lag-1 same-side tilts on top of the joint model,
  walk-forward last 1,208 draws. Overlap worsens open log-loss in
  all three blocks; DP-after-DP type clustering is real in older
  blocks (prior604 DP rate 34.4% open / 29.1% close after a DP) but
  vanished/reversed in the last 302 (23.9% / 15.6%), and the type
  tilt hurts the recent block on both sides. Lag-6 negative control
  matches lag-1 on open. No model change. Next queue: close-given-
  open at panna level, archive scoring, regime detection.
- Monday 2026-12-28 (normal draw day) logged panna-first, model
  unchanged: open ank 0 pannas 569/578/479, ank 9 568/469/379,
  ank 5 690/267/456 -> anks 0,9,5 (0 leads via repeat boost after
  Saturday's open 0, stable 9,5 core); close ank 1 146/678/579,
  ank 2 156/679/147, ank 4 167/158/149 -> anks 1,2,4; top jodis
  01,02,04. Only #1 open ank and top jodi sit (barely) above
  break-even at 9.5x/95x. Reports/dashboard regenerated, tests
  pass (5/5).
- Sunday 2026-12-27 (no draw): close-given-open module run early so
  the answer is in hand before Monday (pattern-math/
  close_given_open_test.py, docs/close-given-open-test-2026-12-27.md).
  Predeclared overlap / type / combined / ank-relation tilts on the
  joint close model, walk-forward last 1,208 draws. Close panna
  avoids open digits: exact same panna 0.29% vs 0.54% expected,
  overlap k>=2 ratio 0.85 vs expected, below expectation in every
  era and within SP-SP pairs; next-day control goes the other way.
  Overlap tilt improves close log-loss in all three blocks (first
  conditional to do so) but top-10 falls in last302 and ank@3 falls
  in two of three blocks, so no model change. Type DP-clustering
  reversed in last302 again (same era flip as transitions);
  ank-relation clean null (same 10.18%, cut 9.96%). Monday's logged
  close 1,2,4 stands whatever the open: only 7/220 possible open
  pannas would swap 4->8 under the tilt, evidence too weak to act.
  Next queue: archive scoring, regime detection.
- Monday 2026-12-28 morning (before draw): regime detection module
  run next (archive scoring needs more captured days;
  pattern-math/regime_detection_test.py,
  docs/regime-detection-test-2026-12-28.md). Change-point scan with
  permutation null over 11 predeclared series: three related breaks
  cluster around 2019-09..2020-07 labels — exact same panna
  open==close stopped (12 in first 1,977 draws, zero in last 2,158,
  p=0.005; lagged-repeat controls kept occurring 11-15 times),
  close DP rate fell 26.7% -> 21.2% (p=0.015), close DP given open
  DP fell 36.3% -> 24.1% (p=0.005), explaining the DP-clustering era
  flip as the old close regime, not a stable conditional. Stable
  with no break: consensus-digit close suppression (last-100 6.0%
  vs 5.8% prior), overlap>=2, open repeat, close ank 1, open DP.
  Open ank 1 rising recently (11.6% last302) is a watch item only
  (p=0.16). Windowed/post-split panna refits do not beat all-history
  consistently, so no model change; Monday logged open 0,9,5 /
  close 1,2,4 stands, with the exact open panna effectively excluded
  from close panna ranking after declaration. Next queue: archive
  scoring once enough days captured.
- 2026-12-28 result 780-56-268 (open 5, close 6), cross-checked on
  sattamatkaapp.online, kalyanmatka.help and Mama567 panel charts;
  pipeline fetch added the same draw (dataset 4,136 valid draws).
  Logged prediction (open 0,9,5 / close 1,2,4) hit open 5 at #3
  (panna 780 not in ank-5 top pannas), missed close, jodi 56 outside
  the 9-grid. Scoreboard after 2026-12-28 (10 confirmed): open@3
  5/10, close@3 4/10, jodi-in-9 3/10, exact 0/10. Archive day three
  captured pre-open (586a5a7).
- Daily grind 2026-12-28 (evening): ank memory-window module
  (pattern-math/ank_memory_window_test.py,
  docs/ank-memory-window-test-2026-12-28.md). Open ank repeats at
  lag 2 as well as lag 1 (11.73% vs 10.03% expected all history;
  hazard gap 1 11.5%, gap 2 11.8%, gap >=3 ~9.7%; close has no
  memory; lag-6 control flat). Walk-forward tilt x1.15 on the lag-2
  open ank improved open ank@3 in all five era blocks 2014-2026
  (last 1,208: 31.95% -> 34.60%), close control did not improve.
  First candidate to pass every era block, so ADOPTED into
  predictor.ensemble (LAG2_OPEN_TILT=1.15, regression test added,
  6/6 tests pass), with the caveat that the effect was discovered
  same-day and prospective days are the real test. Tuesday
  2026-12-29 (normal draw day) re-logged pre-draw with the tilt:
  open ank 0 pannas 569/578/479, ank 5 690/267/780, ank 9
  568/469/379 -> anks 0,5,9 (0 leads at 11.25% via lag-2 tilt from
  Saturday's open 0, above ~10.5% break-even at 9.5x; pre-tilt log
  was 5,9,6, amended transparently); close ank 1 146/678/579,
  ank 2 156/679/147, ank 4 167/158/356 -> anks 1,2,4; top jodis
  01,02,04. Next queue: archive scoring once enough days captured.
- Tuesday 2026-12-29 morning (before draw): lag-2 calendar stress
  test (docs/lag2-calendar-stress-test-2026-12-29.md). Open memory
  looks calendar-based in older data: lag-2 repeat Wed-Sat (2 cal
  days) 12.45% vs Mon+Tue (3 cal, spans Sunday) 10.29%; lag-1 Mon
  10.41% vs Tue-Sat 11.76%. But last 1,208 draws the lag-2 split
  vanishes (11.69% vs 11.63%), so no model change on a post-hoc
  split. Tuesday logged open 0,5,9 stands; 0 (lag-2 across weekend,
  Tue-only history 11.05%) and 5 (lag-1, 11.76%) are closer than
  the order suggests. Committed locally; push rides with tonight's
  grind.
- Tuesday 2026-12-29 afternoon: Akshay unhappy with one-module-a-day
  pace, approved deeper parallel programme. Six workstreams run in
  parallel, each script+doc in pattern-math/docs/*-2026-12-29.md:
  (1) sequence/memory: open memory window exactly 2 draws (gap3+
  ~9.6%), Markov 1-3 worse than uniform every block, due-boost
  harmful; NEW candidate: close ank last seen exactly 4 or 8 draws
  ago returns 11.68/11.67%, tilt x1.10 improves close log-loss and
  @3 (+1.90pp) in all blocks, permutation max-pair p=0.002 — but
  scan-discovered, no mechanism, adversarial review flags close
  lag-8 era concentration; DECISION: shadow-score prospectively,
  do not adopt yet. (2) generation model: taste-weighted digits +
  explicit type rejection (~90% TP rejected) fits best all cells;
  40-card pot and picker repeat-aversion rejected; post-2020 close
  overlap rule (share-2 x0.82, identical banned); validates panna
  model form, no ank edge. (3) calendar: consensus close suppression
  confirmed 6.1% vs 9.9% expected, broader date-digit close
  suppression; weekday/month/festival/liquidity null; consensus
  penalty hurts close@3 (suppression sits in model-rejected subset),
  shadow only. Date-label repair documented (42 rows). (4)
  adversarial: lag-2 survives (z+3.65, split-half both ways,
  permutation p=0.001) KEEP x1.15, but +2.65pp headline is
  winner's-cursed; realistic prospective open@3 ~32.5-33.5%; only
  open #1/#2 (memory anks) clear 10.53% break-even with CI above;
  close is weak half (log-loss ~uniform). (5) panna deepening:
  within-cell uniformity mostly null; TP/full-sangam never clear
  break-even, half sangam only at top 1400x rate; adopt soft exact
  open-panna exclusion x0.1 in post-open close ranking only.
  (6) archive: 4 days, 22 captures, hashes verify 22/22, all scores
  CI-include baseline (n tiny); gaps: no final pre-close loading
  capture, dpbossx unreachable 4/4, social 0 capturable posts.
  MODEL CHANGE: none to pre-draw picks. Wednesday numbers to be
  logged by tonight's grind with current model (ensemble + lag-2).
- 2026-12-29 result 679-23-157 (open 2, close 3), cross-checked on
  sattamatkaapp.online, kalyanmatka.help, Mama567 and other chart
  sources; pipeline fetch added the same draw (dataset 4,137 valid
  draws). Logged prediction (open 0,5,9 / close 1,2,4) missed both
  sides, jodi 23 outside the 9-grid — clean miss, lag-2 tilt's first
  live day (its weakest, weekend-spanning form). Scoreboard after
  2026-12-29 (11 confirmed): open@3 5/11, close@3 4/11, jodi-in-9
  3/11, exact 0/11 — in line with ~30% per-side / 9% grid baselines.
- Daily grind 2026-12-29 (evening): pattern-panna avoidance test
  (pattern-math/pattern_panna_test.py,
  docs/pattern-panna-test-2026-12-29.md). Predeclared AP / run /
  same-parity / contains-0 classes vs type-prior x digit-taste model
  expectation on 4,137 draws: clean null — AP O/E 1.012 open /
  0.986 close, runs 1.003/1.007, no era-consistent suppression;
  walk-forward AP tilt (prior-only factor, last 1,208) worsens open
  log-loss 4/4 blocks. The old 123 suppression is a single-panna
  fluctuation, not a class effect; TP avoidance stays specific.
  Last-302 AP runs hot both sides (O/E ~1.22) — watch only.
  Wednesday 2026-12-30 (normal draw day) logged panna-first, model
  unchanged (ensemble + lag-2): open ank 5 pannas 690/267/780
  (11.36%, lag-2 from Monday's open 5, above ~10.5% break-even at
  9.5x), ank 2 679/589/570 (10.52%, lag-1 repeat, ~break-even),
  ank 9 568/469/379 (10.00%) -> anks 5,2,9; close ank 1
  146/678/579, ank 2 156/679/147, ank 4 167/158/356 -> anks 1,2,4
  (all ~10.1-10.3%, below break-even); top jodis 51,52,54. Reports/
  dashboard regenerated, tests pass (6/6). Push tonight carries the
  parallel programme + archive + lag-2 stress test as well (origin
  was at 577d43c, the 2026-12-28 grind).
- 2026-12-30 result 678-11-245 (open 1, close 1), cross-checked on
  sattamatkaapp.online and kalyanmatka.help panel charts (close watch
  had confirmed it on kurnool.vip and kalyanmatka.help). Pipeline
  fetcher (dpbossx) had not yet published Wednesday, so the verified
  row was appended to kalyan.csv directly and the pipeline rerun
  offline; fetcher's history.json churn from mislabelled weeks was
  discarded. Logged prediction (open 5,2,9 / close 1,2,4) missed
  open, hit close 1 at #1 (panna 245 was not in ank-1 top pannas
  146/678/579), jodi 11 outside the 9-grid. Scoreboard after
  2026-12-30 (12 confirmed): open@3 5/12, close@3 5/12, jodi-in-9
  3/12, exact 0/12 — small sample, in line with ~30% per-side / 9%
  grid fair baselines. Archive day five captured pre-open (822e2e1).
- Daily grind 2026-12-30 (evening): four parallel workstreams, no
  model change. (A) After-double-jodi (docs/after-double-jodi-test-
  2026-12-30.md): next open = doubled ank 10.10% vs 10.02% expected
  (below the 11.66% generic lag-1 repeat control), next close 9.38%
  vs 9.99%, lag-2 repeat after a double 11.78% vs 11.67% control —
  clean null, no double adjustment to the lag-2 tilt; next-draw
  double rate 11.54% vs 9.97% expected is diffuse and unpriceable.
  (B) Month/year-end (docs/month-year-end-test-2026-12-30.md): last/
  first draw of month (n=166 each) dead flat, date digits 3/1 not
  suppressed in late December, year-end slices n=11-14 too small to
  resolve anything; 31 Dec ran 11/14 years and 1 Jan 11/14 (absent
  only Sundays and the missing 2018-19 week), so Thu 31 Dec and Fri
  1 Jan are expected draw days. (C) Archive + shadow (docs/archive-
  shadow-update-2026-12-30.md): 5 capture days, hashes verify 28/28,
  every primary score's CI includes baseline (final ank 0/10 pooled
  vs 10%, golden 6/10 vs 40%, loading top-3 2/5 vs 30%); gaps
  unchanged (dpbossx unreachable 5/5, no final pre-close loading).
  Close gap-4/8 shadow day 1 (Wed) pointed to {2}, actual close 1 —
  miss, record 0/1; Thursday it points to close 4 only, already
  inside logged close 1,2,4. (D) Panna shape (docs/panna-shape-test-
  2026-12-30.md): span distribution and lag-1 span transitions clean
  null vs type x taste model; raw digit-sum level null all-history
  (recent open high-sum heat flips sign vs older era, unpredictable
  walk-forward); DP pair-lower (aab) excess O/E 1.078 open / 1.052
  close is watch-only, fading in last 302, moves no ank picks.
- Thursday 2026-12-31 (normal draw day, month/year-end but no
  boundary effect found) logged panna-first, model unchanged
  (ensemble + lag-2): open ank 2 pannas 679/589/057 (11.16%, lag-2
  from Tuesday's open 2, above ~10.5% break-even at 9.5x), ank 1
  678/579/489 (10.36%, lag-1 repeat after Wednesday's double, below
  break-even per workstream A), ank 9 568/469/379 (10.00%) -> anks
  2,1,9; close ank 1 146/678/579 (10.31%), ank 2 156/679/147
  (10.19%), ank 4 167/158/356 (10.13%, also the gap-4 shadow digit)
  -> anks 1,2,4, all below break-even; top jodis 21,22,24. Graph
  attached to the grind report (after-double rates and Thursday
  pick probabilities vs fair/break-even lines). Reports/dashboard
  regenerated, tests pass (6/6).
- Thursday 2026-12-31 (before draw): Akshay asked for jodi-level
  analysis as a whole (e.g. after 35 does 36 come more often?).
  Five parallel workstreams, scripts+docs pattern-math/jodi_*_test.py
  / docs/jodi-*-2026-12-31.md, 4,138 draws. (1) Transition matrix
  100x100: less dispersed than permutation null (p=0.996), split-half
  r~0, online shrinkage tuning chose maximum shrinkage at every
  target; raw-count ranking below uniform walk-forward. Only class
  standing out is known open lag-1 repeat. (2) Structured
  conditionals: 35->36 type X(Y+1) 0.991% vs 1.003% expected (z=-0.08,
  literal 35->36 0/42); neighbours cold, cuts/reverse/exact mildly
  warm but sub-Bonferroni; berij/farak persistence flat; two-day ank
  repeats add nothing beyond generic lag-1. (3) Direct jodi ML
  (44 features, 100 candidates): worse than dependent product
  walk-forward (top-9 10.38% vs 10.99%, LL worse 5/5 eras).
  (4) Fingerprints: uniformity p=0.87, doubles 10.20% vs 9.97% exp,
  open x close independence p=0.98, families/berij flat, extremes
  below uniform-simulation typical; gap hazard flat (no due jodi),
  early-era gap clustering absent recently. (5) Today: logged top
  jodis 21/22/24 = 1.151/1.137/1.130% under product, top-3 of all
  100, above 1.053% break-even (winner's-curse caveat on lag-2);
  conditional-on-11/double re-rankings fail walk-forward every era.
  VERDICT: no jodi-level structure beyond ank marginals + open
  memory; jodi ranking stays product of ank model; today's logged
  open 2,1,9 / close 1,2,4 and jodis 21,22,24 unchanged pre-draw.
