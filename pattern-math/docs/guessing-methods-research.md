# Kalyan Satta Matka panel-chart prediction methods and data sources

Research date: 2026-12-19. Public pages only; no sign-up, payment, private-group joining, or contact. No betting tips or predictions for any upcoming draw are given. Current-day guessing sets seen on pages are deliberately not reproduced.

Evidence flags: **verified live** = read in the research browser on 2026-12-19; **index** = read via search/open text index on 2026-12-19 and may be stale.

## Summary

**Answer first, with confidence.** I found **no credible evidence that any chart formula, guessing system, tipster, app, forum, YouTube/social channel, or Telegram channel predicts Kalyan ank/jodi/panna better than fair-random coverage baselines**. Confidence: **high** that the public evidence presented by promoters is inadequate (broad sets, flexible scoring, overwritten pages, winner-only celebration, paid “fix” claims); **medium** on historical chart coverage claims; **low** on how the modern Kalyan operator actually generates numbers, because no audited/official procedure was found.

The most useful quantitative checks found were not from tipsters but from debunking/analysis pages:

- MatkaPulse says it tested simple Kalyan rules on 1,216 results, Oct 2022–Oct 2026: next open = last digit of yesterday open+close 10.4% vs 10% chance; next open = yesterday close 9.6%; next open = yesterday open again 11.8%; next open = yesterday open+5 10.8%; yesterday close or its cut 20.2% vs 20%; exact jodi repeat 1.56% vs 1%. No raw data/code/numerators were provided, so this is a lead for replication, not proof. Source: https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index).
- BharatMatkaPlay claims 1,811 Kalyan results, 28 Dec 2020–17 Dec 2026, and says jodi-frequency extremes were consistent with 2,000 simulations of 1,811 random jodis. Source: https://bharatmatkaplay.com/guides/what-is-kalyan-chart (index).
- Mama567’s combinatorics are stronger than its tiny empirical sample: cut/family/date-fix/hot-cold “hits” are largely coverage and birthday/clustering effects. Source: https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index).

For the modelling project, the honest framing is: pre-register each rule, target slot, set size, lookback, tie-breaks and scoring; walk forward only; compare with exact coverage baselines (top-3 ank = 30%, exact jodi = 1%, 4 anks = 40%, 8 jodis = 8%, etc.); correct for multiple comparisons; and treat any apparent edge as data error, leakage, operator/bettor feedback, or chance until replicated out of sample and across markets/eras.

## Notation and fair-random baselines

For trading day `t`: `O_t` = open ank, `C_t` = close ank, `J_t=(O_t,C_t)`, `OP_t`/`CP_t` = open/close panna. A result is `open panna - jodi - close panna`.

- Panna/patti/panel: sorted three-digit combination, 0 conventionally last. There are 220 canonical pannas: 120 single/SP, 90 double/DP, 10 triple/TP. Under ordered uniform triples, SP each 0.6%, DP each 0.3%, TP each 0.1% per specified slot.
- Ank/single: `(d1+d2+d3) mod 10`. Each ank has 22 canonical pannas behind it; under fair uniform ordered triples each ank is 10%, each jodi 1%.
- Cut/mirror digit: `(d+5) mod 10`; pairs 0↔5, 1↔6, 2↔7, 3↔8, 4↔9.
- Berij/total/count: `(O_t+C_t) mod 10`. Farak/difference is ambiguous: directional `(C_t-O_t) mod 10` gives 10 equal buckets; absolute `|C_t-O_t|` is triangular. A backtest must choose one.
- Full-red jodis: 00,11,…,99 (10%). Half-red/cut jodis: close = cut(open), e.g. 05,50,16,61 (10%).
- “Final ank” is used inconsistently: sometimes `(O_t+C_t) mod 10` after declaration, sometimes a pre-declared anchor digit with undisclosed derivation. Only the arithmetic version is backtestable without a timestamped archive.
- “Golden ank”/OTC (open-to-close) usually means a 4-digit set. Four digits cover 40% for one specified slot and `1-(0.6)^2=64%` for at least one of open/close under fair independence. This coverage fact explains many “pass” claims.
- Sangam: compound combinations such as open panna + close ank. Cycle patti/CP and motor definitions vary; CP was defined both as pattis containing a fixed pair and as last two digits of a patti, so do not implement CP without fixing a definition.

Terminology sources include https://mama567.com/blog/satta-matka-glossary-ank-jodi-patti-panna-berij-farak-sangam-terms (index), https://en.wikipedia.org/wiki/Matka_gambling (index), and the trick pages cited below.

## Findings 1 — Taxonomy of claimed prediction rules

Predictions must use only information available before the target declaration. Close rules may use same-day open only if explicitly labelled open→close.

| # | Rule / family | Precise implementable definition | Predicts | Fair baseline / notes | Source |
|---|---|---|---|---|---|
| 1 | Sadar Ji ke figure / previous berij | `pred_O(t+1)=(O_t+C_t) mod 10`. Expanded: all jodis containing that figure. | Open ank; expanded jodi set | 10%; expanded 19% if either position, 10% if fixed position. Digital-root vs mod-10 ambiguity when sum is 10/20. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 2 | Final-ank carryover | `final_t=(O_t+C_t) mod 10`; predict `O_{t+1}=final_t` or `C_{t+1}=final_t` or jodis containing final. | Open/close ank or jodi set | 10% / set coverage. Opaque published “final ank” without derivation is not backtestable historically. | https://dpboss.buzz/evergreen-trick-zone (index); https://sattamatkaa.live/final-ank/ (index) |
| 3 | Jodi count/berij persistence | `count_t=(O_t+C_t) mod 10`; predict `(O_{t+1}+C_{t+1}) mod 10 = count_t`, or neighbours `{count_t-1,count_t,count_t+1}`. | Jodi bucket | 10% exact count (10 jodis); 30% neighbours (30 jodis). “Or neighbours” is post-hoc widening unless pre-registered. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index); https://dpboss.buzz/evergreen-trick-zone (index) |
| 4 | Farak persistence | `farak_t=(C_t-O_t) mod 10`; predict same farak next day, or `pred_C(t)=O_t+farak_{t-1} mod 10`. Test absolute-difference version separately. | Close ank / jodi bucket | 10% per directional bucket. | https://mama567.org/blog/eight-coordinate-arithmetic-breakdown-of-a-kalyan-panel-cell-berij-farak-sangam (index) |
| 5 | Three-day sum / follow-ank | Sum open+close over previous 3 days, take last digit as base, follow table maps base to `{base, base+5 mod 10}`; form jodis from those digits. | Open/close ank set; jodis | 20% per slot for 2 digits. Essentially sum-mod-10 plus cut expansion. | https://www.smartmoneytechnical.com/2025/06/kalyan-matka-trick-today-daily-jodi.html (index) |
| 6 | Date-fix / calendar digit | For calendar day digits `a,b`, candidate anks `{a,b,(a+b) mod 10}`, sometimes plus cuts. | Open ank, close ank, or either | Usually 20–30% per slot; with cuts up to 60%. Good negative control for coverage illusion. | https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index) |
| 7 | Repeat / carryover ank | `pred_O(t+1)=O_t`; `pred_O(t+1)=C_t`; `pred_C(t+1)=C_t`; etc. | Open/close ank | 10% each. MatkaPulse reported 11.8% for repeat-open and 9.6% for yesterday-close→open on its sample. | https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index) |
| 8 | Exact jodi repeat and transforms | Predict `J_{t+1}=J_t`; variants reverse `(C_t,O_t)`, cut pair `(O_t+5,C_t+5) mod 10`, half-cut variants. | Exact jodi | 1% each. MatkaPulse reported 1.56% for exact repeat; needs replication with CI and multiple-testing correction. | https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index) |
| 9 | Hot digit / repeat digit | Count ank frequencies in last `k` sessions/days; predict top-1/top-3 open anks and/or close anks, separately or pooled. Predeclare tie-breaks. | Open/close ank set | Top-3 = 30%. Tests hot-hand continuation. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index); https://www.kalyanchart.net/hot-codes/all-market-hot-no.php (index) |
| 10 | Missing/due/cold ank or jodi | Predict ank/jodi with longest absence, or absent ≥ threshold (e.g. panel count absent 4–5 days; jodi absent 30+ days). Top-1/top-3 by gap. | Ank set or exact jodi | Ank top-3 30%; exact jodi 1% per pick. Tests gambler’s fallacy. Some cold-jodi stats seen looked stale/implausible; verify data first. | https://dpboss.buzz/evergreen-trick-zone (index); https://Kalyanchart.in/kalyan-panel-chart.php (index) |
| 11 | Hot/cold panna | Most frequent pannas this week/month/all-time; or longest-absent pannas. | Open/close panna | SP 0.6%, DP 0.3%, TP 0.1% per slot under ordered uniform model. | https://www.kalyanchart.net/hot-codes/all-market-hot-no.php (index) |
| 12 | Weekly break / streak reversal | If count/family/red status repeats 2 consecutive days, predict break on 3rd; test continuation separately. “Break” must be defined as not same count/family/red status. | Jodi bucket/status | Depends on bucket; red status baseline 10% full-red, 10% half-red. | https://dpboss.buzz/evergreen-trick-zone (index) |
| 13 | Red/half-red clustering | After full-red, predict another full-red within a week; after half-red, predict half-red/cut. | Jodi status | Any given day 10%; at least one in next 6 days under independence ≈46.9%. | https://dpboss.buzz/evergreen-trick-zone (index) |
| 14 | Sequence patterns | Consecutive open-close `C=O+1 mod 10`, sum-to-9, same ank, ascending/descending jodi runs. Implement as farak/berij buckets, not narrative sequences. | Jodi bucket | Directional farak bucket 10%; berij bucket 10%. | https://sattamatkaapp.online/guides/matka-prediction-formulas (index) |
| 15 | Cut-digit transition | `pred_O(t+1)=(O_t+5) mod 10`; similarly close; open→close `pred_C(t)=(O_t+5) mod 10`. Expanded main+cut `{d,d+5}`. | Open/close ank | Single cut 10%; main+cut 20% per slot, 36% open-or-close. MatkaPulse: cut-open 10.8%; close-or-cut 20.2% vs 20%. | https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index); https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index) |
| 16 | Open-to-close ±5 | Claim close is open ±5. Mod 10, +5 and −5 are identical, so this is one digit unless source adds a neighbour. One evergreen example widened open 3 → close 8 or 7; flag inconsistency. | Close ank | 10% for cut digit; 20% if neighbour added. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 17 | 143 trick | If `O_t∈{1,3,4}`, predict `C_t∈{1,3,4}\{O_t}`, or unconditional jodi set `{13,14,31,34,41,43}`. Note “143 guessing” is also a generic label for daily DP Boss-style guessing. | Close ank conditional; jodi set | Conditional baseline 20%; unconditional 6-jodi set 6%. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index); https://sattamatkafixx.com/satta-matka-guessing (index) |
| 18 | Jodi family — incompatible definitions | Reverse family `{ab,ba}`; cut family `{ab,a+5 b,a b+5,a+5 b+5}` plus reverses (often 8 jodis); berij family all jodis with same `(a+b) mod 10` (10 jodis). Implement separately; do not treat “family” as one rule. | Jodi set | 2%, 8%, 10% respectively for those set sizes. | https://dpboss.buzz/evergreen-trick-zone (index); https://sattamatkaapp.online/guides/matka-prediction-formulas (index) |
| 19 | Panna family (mod-5/cut substitution) | Replace any subset of panna digits by cut equivalents, sort canonically; up to 8 pannas. Predict next panna in same mod-5 family as previous panna. | Open/close panna family | Baseline from family size among ordered triples, not 1/220. Only 35 mod-5 families; repeats within a week are expected by clustering. | https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index) |
| 20 | Band jodi | Claim: after a jodi is declared, other jodis in same “band” are eliminated. “Band” was not precisely defined in source found. | Jodi set | Not implementable until band = berij/count, cut-family, or another explicit partition. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 21 | Khatri panel / 80-panna groups | Claim: 10 Khatri groups, 80 pannas total; find open panna’s group, pick next group for close panna. Exact membership not obtained. | Close panna | Not implementable from public description found. | https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 22 | Lifetime panel / fixed panna sets per ank | Fixed table: for each ank 0–9, four pannas claimed to pass if open/close ank known. Weekly version: 4 pannas per ank for coming week. | Panna conditional on ank | Conditional baseline among 22 pannas for that ank, weighted by ordered-triple counts; unconditional depends SP/DP. | https://www.smartmoneytechnical.com/2021/08/kalyan-roj-panel-kaise-nikale-today-fix.html (index) |
| 23 | DP Khatri / weekday fixed line | Weekday tables Mon–Sat: four anks with one panna each and four jodis, apparently fixed/reused. Describe generically; do not reproduce upcoming picks. | Ank set, jodi set, panna set | 4 anks = 40% per slot; 4 distinct jodis = 4%. Existence verified live on DPBossX homepage; exact current sets omitted. | https://dpbossx.net/ (verified live) |
| 24 | Line dekhna / line scheme | Vertical same weekday column; horizontal Mon–Sat row; diagonal step across weeks/weekdays. Operationalize as same-weekday lag, 3-week line, diagonal predecessor repeat, or arithmetic progression mod 10. | Open/close ank or jodi | 10% single ank, 1% exact jodi, unless set widened. Vague line-reading is not a rule until vector/lookback/projection are fixed. | https://mira777bets.com/blog/how-to-read-line-schemes-matka-charts/ (index); https://manipurmatka.net.in/manipur-matka-tips.php (index) |
| 25 | Touch line / second/third touch table | Social videos circle chart cells and draw lines; no precise public textual definition found. Possible proxies: digit in neighbouring cells, touch count in previous row/column. | Ank/jodi (unclear) | Non-implementable as claimed; proxy tests must be labelled researcher-defined. | https://www.facebook.com/reel/873495568768865/ (index); https://www.facebook.com/reel/2517297155425781/ (index) |
| 26 | Lifetime 4-ank matrix / jodi-coordinate lookup | Today’s jodi coordinates (open row, close column) intersect to give four “golden digits” for next day. Full 10×10 matrix not extracted. | Ank set | 4 digits = 40% per slot if distinct. Opaque lookup until full table obtained. | https://www.scribd.com/document/587109362/SMLT (index) |
| 27 | Weekly/weekday method | Same weekday previous week: `pred_O(t)=O_{t-6}` in trading-day index for Mon–Sat Kalyan; lags 12/18/24 for 2/3/4 weeks; weekday-specific trailing frequency top-3. | Open/close ank, jodi | 10% / 30% top-3 / 1% exact jodi. | https://sattamatkaboss.com/blog/kalyan-guessing/ (index); https://manipurmatka.net.in/manipur-matka-tips.php (index) |
| 28 | Open vs close panel magnitude / OTC pattern | If open panna > close panna numerically, next open likely lower, vice versa. | Sign of next panna/ank | Baseline needs empirical distribution; canonical panna numeric value is not uniform under ordered triples. | https://dpboss.buzz/evergreen-trick-zone (index) |
| 29 | Panna-digit reuse | Next open ank equals a digit from yesterday’s open/close panna; next panna shares ≥1/≥2 digits with previous panna; cycle-patti persistence. Some “panel tricks” merely restate ank derivation from declared pannas, which is definition, not prediction. | Ank set / panna | Coverage must be computed from distinct digit set size. | https://sara777apps.com/blog/matka-guessing-tricks-mathematical-formulas-2026 (index) |
| 30 | Earlier market → Kalyan | Kalyan open/close = earlier market open/close/cut/sum/final ank, or mode/consensus of earlier-market anks same day. Requires exact declaration ordering and leakage control. | Kalyan open/close ank | 10% single ank; consensus set coverage by distinct digits. No precise named cross-market formula found; guessers publish all markets together and weekly charts imply shared sets. | https://dpbossx.net/ (verified live for market list/timing display); guessing pages below (index) |
| 31 | Published free-guessing recipe | Candidate set = last declared ank + its cut + most frequent anks in recent chart, truncated to 4; jodis are ordered pairs from two pairs; one panna per ank; changes after midnight IST. | OTC ank set, jodi set, panna set | 4 anks 40% per slot, 64% open-or-close; 4 jodis 4%. Exact frequency window/tie-break/panna choice undisclosed, but closest to actual published guessing. | https://sattamatkafixx.com/satta-matka-guessing (index); https://dpboss.men/kalyan-guessing (index) |
| 32 | Loading ank / digit-load meter | Percentages for open/close anks changing before declaration, implying betting load/market pressure predicts ank, possibly inversely if operator avoids heavily backed numbers. | Open/close ank distribution | No methodology/archive found; cannot backtest without timestamped snapshots. Important operator-factor hypothesis only. | https://dpbossx.net/ (verified live: digit-load/trend display present); https://sattamatkafixx.com/kalyan-matka-result-today (index) |
| 33 | Astrology/dream/lucky-number systems | Opaque inputs/outputs; links for astrology, dream numbers, magic calculator, VIP terminal, scratch fix ank seen live. | Ank/jodi | Non-falsifiable unless inputs/outputs archived prospectively. Paid/VIP areas not pursued. | https://dpbossx.net/ (verified live) |

## Findings 2 — Source catalogue

Timestamping key: “Dated before result” means the page/post appears dated for that day or platform-timestamped, but not immutable/archived. “After-the-fact risk” means past predictions can be overwritten, edited, deleted, or selectively shown.

| Name | URL | Type | What they publish | Timestamping / track record |
|---|---|---|---|---|
| DPBossX | https://dpbossx.net/ | Results/guessing site | Huge market list, golden/final ank, free guessing, weekly panna/jodi/OTC, weekday tables, forum link, evergreen tricks, paid membership ad, online-play promotion, impersonator-scam warning | Verified live 2026-12-19. Dated guessing appears before Kalyan close, but no immutable archive or complete track record observed. |
| DPBossX Kalyan panel chart | https://dpbossx.net/kalyan-penal-chart.php | Historical panel chart | “KALYAN MATKA PANEL RECORD 2012 - 2026”, Mon–Sat weekly grid starting week 31/12/2012–5/01/2013; `**` closure cells | Verified live 2026-12-19. Historical data, not predictions. Date-label typos and malformed cells visible; see Findings 5. |
| DPBoss Direct | https://dpboss.direct/ | Clone/results site | Results, free guessing, paid “100% fix jodi” membership ad | Index. Dated guessing; overwritten; paid-fix red flag. |
| DPBosssattamatka | https://dpbosssattamatka.com/ | Clone/results site | Results, golden/final ank, scam warning, paid membership ad | Index. No complete archive found. |
| Satta Matka Fix — DPBoss | https://sattamatkafixx.com/dpboss | Results/guessing site | Results plus daily 143 guessing | Index. Dated; no immutable record found. |
| Satta Matka Fix — guessing | https://sattamatkafixx.com/satta-matka-guessing | Guessing explainer | Daily open-close/jodi/panna; discloses recipe; says no fix/leak, never pay; claims market pages show last-30 guessing performance | Index. Last-30 claim needs verification for completeness/timestamping; could be retrospective generation. |
| Dpboss.men Kalyan guessing | https://dpboss.men/kalyan-guessing | Guessing page | Daily guessing with recipe description and disclaimer nobody can know result | Index. Dated/overwritten. |
| SattaMatkaDPBoss guessing | https://sattamatkadpboss.email/guessing | Guessing page | Daily guessing; expert vs automatic distinction; disclaimer | Index, crawl dated 07 Dec 2026 in summary evidence. Overwritten. |
| DP-Bosss.net | https://www.dp-bosss.net/ | Clone/results site | Free guessing, golden/final ank, weekly charts | Index. No archive found. |
| Dpboss Buzz EverGreen Trick Zone | https://dpboss.buzz/evergreen-trick-zone | Trick taxonomy | Named tricks: family, red/mirror, weekly break, panel-count absence, OTC pattern, etc. | Index. Methods, not timestamped predictions. |
| Satta Matka Ratan evergreen tricks | https://sattamatkaratan.me/satta-matka-evergreen-tricks | Trick taxonomy | Ten named tricks and stacking advice | Index. Methods; examples may be after-the-fact. |
| Satta Matka Ratan weekly chart | https://sattamatkaratan.me/weekly-jodi-panna-chart.php | Weekly chart | Weekly panna/jodi/line OTC sets | Index. Pre-published broad sets; archive completeness unknown. |
| FixMatka | https://fixmatka.net/ | Results/charts/forum/guessing | Results/charts/final ank/forum/free guessing; claims guessing 2 hours before open; checkmarks on some past guesses in snippet | Index. Checkmarks may be selective/retrospective; needs inspection before trusting. |
| KalyanResult.net | https://KalyanResult.net/220-patti-chart/ | Results/charts | Results/charts/final ank/forum; 220 patti chart | Index. Stale-looking date in snippet. |
| Dpbossme | https://dpbossme.net/ | Results/guessing | Hindi DP Khatri weekday line, free game zone | Index. Some guessing date stale in snippet. |
| Kalyan Final Ank Chart | https://www.kalyanfinalankchart.net/dpboss-matka.html | Final/golden ank | Golden ank/final ank/passing record; timestamped update claim | Index. Passing record not independently verified. |
| SattaMatkaa final ank | https://sattamatkaa.live/final-ank/ | Final/golden ank | Final/golden ank archives, weekly patti, free guessing | Index. Archive may help only if timestamps immutable; not established. |
| Manipur Matka tips | https://manipurmatka.net.in/manipur-matka-tips.php | Tips page | Cut ank, 3-week line, daily OTC | Index. Market-specific page, general methods. |
| Dpboss Satta Matka Guessing Forum | https://www.sattamatkadpboss.buzz/forum/satta-matka-guessing/?page=347 | Forum | Community guessing; rules found: max 3 open/close, 6 jodi, 8 panna; post ≥15 min before result; admin approval; winners lists | Index. Closest to timestamped pre-result predictions, but admin approval/editing/deletion and winner-only celebration undermine aggregate track record. No sign-up attempted. |
| MatkaPulse tested tricks | https://matkapulse.com/guide/kalyan-trick-matka-formula-tested | Debunking/backtest blog | Simple rule tests on claimed 1,216 Kalyan results | Index; page updated 2026-10-22 in evidence. No raw data/code/numerators. |
| Mama567 formula myths | https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ | Debunking/combinatorics | Cut/family/date-fix/hot-cold coverage analysis; tiny 75-record snapshot test; tipster subgroup scam description | Index. Combinatorics useful; empirical sample tiny/cross-market. |
| Sara777 guessing-trick maths | https://sara777apps.com/blog/matka-guessing-tricks-mathematical-formulas-2026 | Debunking blog | Definitional arithmetic vs prediction; coverage tricks | Index. |
| SattaMatkaBoss Kalyan guessing | https://sattamatkaboss.com/blog/kalyan-guessing/ | Explainer | Fix/single jodi/ank definitions; repeat/missing/weekday/cut methods; disclaimer | Index. |
| SattaMatkaApp formulas | https://sattamatkaapp.online/guides/matka-prediction-formulas | Explainer | Family/cut/red/OTC descriptive tricks; says none predict | Index. |
| SmartMoneyTechnical Kalyan trick | https://www.smartmoneytechnical.com/2025/06/kalyan-matka-trick-today-daily-jodi.html | Blog/tipster | 3-day sum/follow ank, “100% pass” marketing, VIP WhatsApp upsell, YouTube link | Index. Low credibility. |
| SmartMoneyTechnical lifetime panel | https://www.smartmoneytechnical.com/2021/08/kalyan-roj-panel-kaise-nikale-today-fix.html | Blog | Fixed panna table per ank | Index. |
| Mira777 line schemes | https://mira777bets.com/blog/how-to-read-line-schemes-matka-charts/ | Blog, betting-site context | Vertical/horizontal/diagonal line taxonomy | Index. Treat cautiously. |
| BharatMatkaPlay Kalyan chart guide | https://bharatmatkaplay.com/guides/what-is-kalyan-chart | Analysis/guide | Claims own record 1,811 results and simulation comparison | Index. Provenance/method not independently verified. |
| Google Sites Kalyan guide | https://sites.google.com/view/kalyan-matka-guide | Explainer | Coverage trick for 4-digit fix ank; final ank definition | Index. |
| Hudr satta articles | https://hudr.net/article/satta-number-1-us051y | Secondary/opinion | Claims operator declares number, no audit, can see money first | Index. Not primary evidence for Kalyan. |
| Medium scam explainer | https://medium.com/@manish-chaudhary/faridabad-satta-game-scams-fake-wins-payment-traps-legal-reality-e08f5b403563 | Scam explainer | Sure-shot tipster subgroup splitting, cherry-picked screenshots, fake wins | Index. Mechanism illustration, not Kalyan proof. |
| YouTube Kalyan line trick example | https://www.youtube.com/watch?v=o14QdkzOGK8 | Video | Daily dated chart/guessing video | Index. Platform timestamp, but deletion/privating/description edits possible. |
| YouTube single open/jodi trick | https://www.youtube.com/watch?v=JLrPsqzCE1Q | Video | Dated chart-trick video, educational disclaimer | Index. |
| Ready Matka Tips video | https://www.youtube.com/watch?v=_5B7UgKrMRU&lc=UgyPrgkrqGhmLkBTjjx4AaABAg | Video/channel | Matka tips; channel handle in description | Index. |
| SMT Matka Guruji | https://www.youtube.com/@SMTMatkaGuruji | YouTube channel | Linked from SmartMoneyTechnical | Index via blog. |
| Facebook Kalyan reel | https://www.facebook.com/reel/873495568768865/ | Social video | Hindi chart explanation, third-touch table; comments dominated by paid fixed-jodi WhatsApp spam and early-result claims | Index. After-the-fact/survivorship risk high. |
| Facebook Matka news reel | https://www.facebook.com/reel/2517297155425781/ | Social video | Second-touch line claim | Index. |
| Instagram thematkatrick reel | https://www.instagram.com/reel/DhHvrvcoK_G/ | Social post | Dated Kalyan guessing line graphic, “100% sure” claim | Index. Low credibility. |
| Threads chart markup | https://www.threads.com/@parbhubhadak/post/Dg5PWA7E5nc | Social post | Annotated panel chart | Index. Retroactive annotation risk. |
| Threads Kalyan boss matka | https://www.threads.com/@kalyanbossmatka/post/DhDMlxsEZM7 | Social post | Annotated chart, Telegram promotion | Index. |
| KALYAN MATKA Telegram | https://tg.me/satta_matka_satka_dp_boss | Public Telegram page | Large claimed membership, WhatsApp membership promotion, no web feed preview | Index. Not joined. No verifiable track record from public page. |
| DP BOSS KING OF KALYAN register | http://tgregister.com/channel/DP_BOS_KING_OF_KALYAN | Telegram register | Claims daily blast/guarantee, free games; register records edited/deleted posts in principle | Index/register. Potential audit source only if public data accessible without joining. |
| KALYAN DP BOSS supergroup register | http://tgregister.com/channel/MATKA_KALYAN_MILAN_SATTA | Telegram register | Very large member count, no public post preview | Index/register. Not joined. |
| DP boss matka Kalyan Milan register | http://tgregister.com/channel/dp_boss_matka_kalyan_milan_satka | Telegram register | Channel metadata | Index/register. Not joined. |
| Satta Matka AI app | https://play.google.com/store/apps/details?id=sattaking.sattamatta.sattaapp&hl=en&gl=in | Android app listing | AI predictions, results/charts/history, family generator; entertainment disclaimer | Index. Not downloaded. |
| Satta Matka Fast Result app | https://play.google.com/store/apps/details?id=ppapps.sattamatka&hl=en_ZA | Android app listing | Results/charts/guessing forum/fix game | Index. Not downloaded. |
| All In One Matka app | https://play.google.com/store/apps/details?id=com.allinonemarka&hl=en_NZ | Android app listing | “Guaranteed passing” claims, VIP guessing forum | Index. Paid/guarantee red flag. |
| Kalyan Satta Matka Fix Ank OTC app | https://play.google.com/store/apps/details?id=com.kalyan_satta_matka_fix_ank_otc&hl=en&gl=in | Android app listing | Claims Kalyan chart record 1974–current, numerology; review snippet calls it misleading | Index. Claim unverified; not downloaded. |
| SM KING app | https://play.google.com/store/apps/details?id=com.fkings.smkingfastestmatkaresults&hl=en_US | Android app listing | Results/charts/guessing | Index. Not downloaded. |

## Findings 3 — Evidence quality and credibility

**No source found kept a fully verifiable, immutable, timestamped, complete track record** including all misses, exact prediction sets, declaration times, and scoring rules.

Closest approaches and why they still fail:

- **Guessing forum**: rules requiring posts at least 15 minutes before result and capping set sizes are the right idea, but admin approval, possible edits/deletions, expert labels, winner lists, and no aggregate hit-rate denominator prevent honest scoring. Source: https://www.sattamatkadpboss.buzz/forum/satta-matka-guessing/?page=347 (index).
- **Daily free-guessing pages**: dated and apparently posted before close, but overwritten daily. Without external snapshots, yesterday’s set cannot be audited. Search-engine crawl timestamps could help for isolated days only.
- **SattaMatkaFix last-30 claim**: potentially useful if complete and pre-registered, but not verified; retrospective generation from results would be worthless. Source: https://sattamatkafixx.com/satta-matka-guessing (index).
- **FixMatka checkmarks**: likely selective/retrospective scoring unless every past guess and miss is shown with timestamps. Source: https://fixmatka.net/ (index).
- **YouTube/social**: platform timestamps exist, but creators can delete/private losing videos, edit descriptions, run multiple contradictory channels, and highlight wins. Sets often cover 4 anks/8 jodis/multiple pannas, so “pass” is weak evidence.
- **Telegram**: posts can be edited/deleted. Multiple secondary sources describe subgroup splitting: send different digits to subgroups, delete losers, screenshot the winning subgroup, sell VIP access. Sources: https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index); https://medium.com/@manish-chaudhary/faridabad-satta-game-scams-fake-wins-payment-traps-legal-reality-e08f5b403563 (index).

Paid-tip red flags observed:

- DPBossX homepage, verified live 2026-12-19, carried a paid “100% FIX JODI” membership advertisement and online matka app promotion alongside a warning that impersonators ask money in DPBoss name and DPBoss does not call/message. The contradiction matters: the site both warns about scams and hosts paid fix-jodi advertising. Source: https://dpbossx.net/ (verified live).
- Multiple clones carry similar paid membership ads. “100% pass”, “fix”, “leak”, “single shoot”, advance fee, WhatsApp/Telegram VIP, loss-cover specialist, and guarantee language recur.
- An app listing claimed guaranteed passing numbers: https://play.google.com/store/apps/details?id=com.allinonemarka&hl=en_NZ (index).

Cherry-picking/survivorship mechanisms:

- Thousands of guessers/forums/channels; winners are celebrated, losers disappear.
- Broad sets: 4 OTC digits, 8 jodis, 4–10 pannas; scoring any hit in open or close inflates pass rate.
- Flexible scoring: main or cut, open or close, today or next 2–3 days, family/count neighbours, panel-family repeat within week.
- Retroactive chart annotation: arrows/circles drawn after results are known.
- Multiple markets: a set can “pass” somewhere among many bazars.
- SEO clone ecosystem: dozens of near-identical DP Boss sites likely copy the same feed/guessing; agreement among clones is not independent confirmation.

Credibility tiers:

- **Higher** for history/law/court allegation: Wikipedia with references, Indian Kanoon court judgment, academic gambler’s-fallacy papers.
- **Medium** for chart data only if cross-checked across genuinely separate mirrors and internal checksums pass; still unofficial.
- **Medium-low** for debunking blogs with explicit methods but no raw data/code: MatkaPulse, Mama567, BharatMatkaPlay.
- **Low** for guessing/trick pages, especially paid/fix/leak, anonymous clones, social/Telegram/YouTube tipsters.
- **Very low** for Scribd OCR trick books, “100%” claims, and opaque final/golden/loading ank without derivation/archive.

## Findings 4 — Human/operator factor: fact vs allegation vs folklore

| Claim | Status | Evidence / comment |
|---|---|---|
| Matka began with betting on New York Cotton Exchange opening/closing rates transmitted to Bombay; after that ended around 1961, operators substituted slips from an earthen pot/matka and later playing cards. | Documented history | https://en.wikipedia.org/wiki/Matka_gambling (index) |
| Kalyanji Bhagat started Worli matka in 1962; Kalyan market named after him. Ratan Khatri introduced New Worli/Main Ratan matka in 1964 with card draws, later Main Bazar lineage. | Documented history | https://en.wikipedia.org/wiki/Matka_gambling (index) |
| Khatri historically drew three cards twice daily, reportedly in presence of patrons, making his game considered more genuine in that era. | Historical report | https://en.wikipedia.org/wiki/Matka_gambling (index). Does not establish modern Kalyan procedure. |
| Modern Kalyan generally runs Mon–Sat, no Sunday; open and close declared about two hours apart. | Reasonably established from chart/site consensus | DPBossX panel grid is Mon–Sat with `**` closures: https://dpbossx.net/kalyan-penal-chart.php (verified live). |
| Exact Kalyan declaration times are consistent across sites. | **False / disputed** | DPBossX live: 03:45–05:45 PM IST, 6 days (https://dpbossx.net/, verified live). Other index sources gave 03:40–05:40, 04:20–06:20, 04:35–06:35, 04:38–06:38, about 04:02–06:02, and 4:05–6:05. Interpretation: schedules changed, stale templates copied, betting-close vs declaration conflated, or mirrors unreliable on metadata. For backtesting, date-level ordering matters more than exact minute; cross-market leakage rules need conservative timing. |
| Many earlier markets declare before Kalyan; Milan Day/Rajdhani Day overlap the Kalyan afternoon window depending on source; Kalyan Night/Main Bazar later. | Reasonably established, timing-sensitive | Market lists/timings on https://dpbossx.net/ (verified live) and clone timetables (index). Earlier results are legitimately available before Kalyan close and sometimes before open. |
| Kalyan has occasional closures/holidays beyond Sundays. | Supported by chart cells; exact calendar not established | DPBossX panel shows `**` cells, including multi-day gaps around Oct/Nov in some years and a jump from week 16/03/2020–21/03/2020 to 11/05/2020–16/05/2020 in the live page text, consistent with a long closure period; do not infer cause for every gap without external calendar. Source: https://dpbossx.net/kalyan-penal-chart.php (verified live). |
| No official regulator/audited public draw for modern Kalyan was found; results sites compile operator-originated declarations. | Established as absence in public sources searched | One explainer says process is conducted by market operator, not automated machine, and DPBoss compiles operator-originated results: https://www.dpbosstoday.org/kalyan-milan-day-milan-night-and-rajdhani-timings-and-how-the-number-is-declared/ (index, low-medium credibility). |
| Matka gambling is illegal in India under Public Gambling Act/state laws; some 2026-dated secondary sources claim a 2025 online-gaming law in force 1 May 2026 banning online money games. | Legal context; verify before legal reliance | Illegality/opacity helps explain no audit. Specific 2026 law details were not central and should be checked against primary legal sources if used. |
| Organizers identify the number with least bets and declare it winning to minimize payout. | **Allegation**, not proven for current Kalyan | Indian Kanoon, Zakir Abdul Mirajkar vs State of Maharashtra, 24 Aug 2022: prosecution alleged this for Mumbai Matka organizers. Source: https://indiankanoon.org/docfragment/81353996/?formInput=matka%20%20benchid%3A%20d-y-chandrachud (index). |
| Bookie/operator decides number after seeing where money is placed; no independent auditor. | Plausible mechanism / contemporary claim | Secondary sources assert this, e.g. https://hudr.net/article/satta-number-1-us051y (index). Treat as incentive/mechanism hypothesis, not documented Kalyan fact. |
| If operator can see aggregate betting volume before declaring close (and possibly open), heavily backed anks/jodis/pannas may be avoided; popular guessing sets could be negatively predictive; genuine loading percentages could matter inversely; chart patterns could arise from bettor/operator feedback rather than RNG memory. | Modelling implication | No public betting-volume data found. Loading-ank pages disclose no source/method/archive. Open declaration may influence close betting, making close conditional on open and bets after open. |
| Operator follows chart line/family and deliberately breaks/completes patterns; heat/load forces cut digit; results leaked early to insiders; fixed weekly line known to operator/guessers; earlier bazars signal Kalyan because same syndicate coordinates numbers. | Folklore/speculation | None verified. Social comments claiming early results are not evidence. |

## Findings 5 — Data sources and cross-checking

### Current named source, verified live

- DPBossX homepage: https://dpbossx.net/ (verified live 2026-12-19). Kalyan listed 03:45–05:45 PM, 6 days; guessing, paid fix-jodi advertising, and online-play promotion present. Data may still be usable if cross-validated, but provenance is unofficial.
- DPBossX Kalyan panel chart: https://dpbossx.net/kalyan-penal-chart.php (verified live 2026-12-19). Heading “KALYAN MATKA PANEL RECORD 2012 - 2026”; Mon–Sat grid; first week shown 31/12/2012 to 5/01/2013. Closure cells shown as `**`. Data-quality problems visible in live text include wrong date-range labels (e.g. “27/10/2014 to 01/01/2014”, “02/03/2015 to 07/02/2015”, “14/05/2018 to 09/05/2018”, “07/11/2016 to 12/16/2016”), malformed cells (e.g. `9*`, `1 1 46`, truncated panna cells), and a long gap after Mar 2020 before May 2020. Therefore: parse defensively, validate every cell, and never trust row labels alone.

### Alternative panel-chart sources

| Source | URL | Claimed/observed coverage | Reliability notes |
|---|---|---|---|
| DPBosss.bet Kalyan panel | https://dpbosss.bet/kalyan-panel-chart/ | Index snippet fragments from Oct 2010, then Nov/Dec 2012 onward; weekly Mon–Sat grid; family highlighter | Index. Possible gaps; timing listed 04:38–06:38 PM, conflicting with DPBossX. |
| SattaMatkaResult.live Kalyan panel | https://sattamatkaresult.live/kalyan-panel-chart | Snippet visible from Dec 2023 onward; clean weekly table; last updated 18 Dec 2026 in snippet | Index. Shorter coverage; useful recent cross-check. |
| Satta-Matkaz Kalyan panel | https://satta-matkaz.com/record/kalyan-panel-chart.php | Snippet shows Dec 2024–Mar 2025 etc.; weekly grid | Index. Coverage depth unclear. |
| Mama567.me Kalyan panel | https://mama567.me/charts/pana/kalyan-panel-panna-patti-chart | Claims latest 36 weeks shown, 2023–2026 full archive available; clean cell format | Index. Potentially more independent than DP Boss clones; verify archive access. |
| SattaMatka11 Kalyan chart | https://sattamatka11.net/kalyan/chart/ | Claims archive 2012–2026, range selector 1/2/5 years/full | Index. Good candidate if range export/parse works. |
| BharatMatkaPlay | https://bharatmatkaplay.com/guides/what-is-kalyan-chart | Claims own record 1,811 results, 28 Dec 2020–17 Dec 2026 | Index. Useful cross-check sample if chart pages accessible. |
| MatkaPulse charts | https://matkapulse.com/guide/kalyan-trick-matka-formula-tested | Claims record 1,216 results Oct 2022–Oct 2026; chart links from article | Index. Exact chart URLs not extracted; follow links from article if needed. |
| KalyanChart.net hot/cold analyzer | https://www.kalyanchart.net/hot-codes/all-market-hot-no.php | Claims years of historical CSV data back to 2012 for most markets, nine markets, updated nightly around 12:30 AM | Index. No direct CSV URL found. |
| KalyanChart.in panel | https://Kalyanchart.in/kalyan-panel-chart.php | Panel chart plus top/cold jodi stats | Index. Some stats looked stale/implausible; validate. |
| DPBoss.tv panel record | https://dpboss.tv/market-record-panel-chart.php?tbl=100 | Snippet was Kalyan Day, not necessarily Kalyan | Index. Market-name confusion risk. |
| DPBoss2 panel | https://www.dpboss2.website/panel-chart.php?tbl=246 | “Main Kalyan” panel, snippet 2026 rows | Index. Identity vs Kalyan must be verified. |
| Scribd Kalyan panel records | https://www.scribd.com/document/812519421/Kalyan-Panel-Chart-Kalyan-Panel-Record-Live-5 | Claims 2012–2024 | Index. OCR/table quality poor; weak old-snapshot cross-check only. |
| Scribd Kalyan chart/tricks | https://www.scribd.com/document/827265124/KALYAN-CHART-Free-Guess-Chart-VIP-Trick-Chart | Claims old record 1974–present in text | Index. OCR poor; very low reliability. |
| Kalyan Fix Ank OTC app claim | https://play.google.com/store/apps/details?id=com.kalyan_satta_matka_fix_ank_otc&hl=en&gl=in | Claims Kalyan chart record 1974–current | Index. Not downloaded; unverified. |

### APIs / machine-readable options

| Source | URL | What it offers | Caveats |
|---|---|---|---|
| Matka Software API docs | https://api.matkasoftware.com/docs | Index snippet: base `https://api.matkasoftware.com/v1`; markets, results by date/market, live since timestamp, charts by market/date range up to 10 years, holidays omitted; charts need a plan | Index. Do not sign up/pay for this mission. Provenance/accuracy unknown; documentation alone is useful. |
| Mama567 JSON snapshot explainer | https://mama567apps.biz/blog/how-to-read-mama567-chart-snapshot-json-data/ | Describes `/data/chart-snapshot.json`, CC BY 4.0, 19 markets | Index. Snapshot described held only 79 records, 75 complete, 2026-09-09 to 2026-09-14. Too small for backtesting; schema/cross-check example only. No file downloaded. |
| Shree Matka data-tools blog | https://www.shreematkaofficial.com/blog/satta-matka-data-analysis-tools-software-spreadsheets-2026 | Claims platform JSON declaration feed exists, no CSV export, public windows roll, datasets are copies | Index. Unverified vendor/blog claim. |
| GitHub/Kaggle-style open dataset | — | No credible open Kalyan dataset found in searches so far | Absence in search, not proof none exists. |

### Cross-checking protocol

1. Parse at least three mirrors that are not obvious clones of each other, e.g. DPBossX, Mama567.me, SattaMatkaResult.live, DPBosss.bet, BharatMatkaPlay/MatkaPulse.
2. Normalize date, weekday, open panna, jodi, close panna; preserve raw strings and source URL per cell.
3. Internal checksum: `sum(open panna)%10 == jodi[0]`, `sum(close panna)%10 == jodi[1]`; panna sorted with 0 last; weekday matches calendar; Mon–Sat only; duplicates/gaps flagged.
4. Compare cell-by-cell; classify disagreements: missing vs blank/future, holiday, market-name confusion (Kalyan vs Kalyan Day/Morning/Night/Main Kalyan), transposed open/close, OCR digit errors, stale cache, wrong row-date label.
5. Use majority vote only after checking clone independence; many DP Boss mirrors likely share an upstream feed, so agreement may be copying, not validation.
6. Spot-check old periods against Scribd snapshots/app claims only as weak evidence.
7. Freeze dataset version/hash for backtests; keep provenance per cell; publish disagreement rate by era/source.
8. Recent-feed agreement example from index snippets: multiple sites listed the same recent Kalyan results in Dec 2026, suggesting current feed agreement but not independence. Specific recent numbers are omitted here to avoid any tip-like presentation.

## Findings 6 — Statistics: randomness, gambler’s fallacy, why patterns appear to work

Fair baselines again: 1 ank 10%; top-3 anks 30%; 4 anks 40%; exact jodi 1%; 4 jodis 4%; 8 jodis 8%; berij bucket 10%; count ± neighbours 30%; panna SP 0.6%, DP 0.3%, TP 0.1% per slot under ordered uniform triples; OTC 4 digits hitting open or close 64%.

Evidence and theory:

- MatkaPulse’s claimed 1,216-result test found simple rules near chance; repeat-open 11.8% and jodi-repeat 1.56% are the largest deviations and deserve replication, not celebration. Source: https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index).
- BharatMatkaPlay’s claimed simulation comparison found jodi-frequency extremes over 1,811 results consistent with random simulation. Source: https://bharatmatkaplay.com/guides/what-is-kalyan-chart (index).
- Mama567 explains cut/family/date-fix/hot-cold illusions by coverage, 35 panna families, birthday repeats, and small samples. Its empirical sample is only 75 complete records across markets, so combinatorics are stronger than its empirical test. Source: https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index).
- Academic lottery research: longitudinal hot-hand/gambler’s-fallacy study using hundreds of millions of entries and 118 drawings found bettors avoid individual numbers after winning then later treat them as hot; combinations show hot-hand betting behaviour. This is about bettor selection, not draw predictability. Source: https://www.cambridge.org/core/journals/judgment-and-decision-making/article/longitudinal-analysis-of-the-hot-hand-and-gamblers-fallacy-biases/FB70687B0F8B2C92B83DB439BA7DB500 (index).
- Kong et al. define gambler’s fallacy as belief in negative correlation of independent outcomes and hot-hand as positive correlation; game design affects which bias dominates. Sources: http://ai.stanford.edu/~nlambert/papers/judgment_sep2018.pdf (index); https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2703474 (index).

Why chart methods appear to work:

- Coverage widening: 4 digits, 8 jodis, neighbours, families, open-or-close scoring.
- Flexible scoring windows/positions: today/tomorrow, main/cut, open/close, any market.
- Cherry-picked chart annotations and survivorship among guessers/channels.
- Multiple comparisons: thousands of possible lines/formulas; one will fit recent weeks by chance.
- Clustering/birthday paradox in families/jodis; regression to the mean mistaken for due/hot correction; law of large numbers works by swamping, not compensation.
- Operator/bettor feedback could create real non-randomness, but that would be behavioural/operator exploitation, not chart arithmetic. Test separately via popularity/loading proxies if data ever become available.

Backtesting advice:

- Pre-register rule, target slot, set size, scoring, lookback, tie-breaks, era splits, and multiple-testing correction.
- Walk-forward only; no using same-day close to predict open; close rules may use open only with explicit timestamp logic.
- Report hit rate vs exact coverage baseline, binomial confidence interval, and log-loss/Brier score if probabilistic.
- Split by era/year/weekday/market; use other bazars as replication, not blind pooling.
- Include negative controls: shuffled dates, random digit mappings, lag +1 future-leakage check, date-fix rule.
- Power: detecting 10%→12% for a single ank needs roughly thousands of draws; exact jodi at 1% needs very large samples. Small “last 30 results” track records are almost uninformative.

## Ranked list — claimed rules most worth backtesting first

| Rank | Rule | Why first | Exact scoring/baseline |
|---:|---|---|---|
| 1 | Published free-guessing recipe: last ank + cut + recent frequent anks → 4 OTC digits/4 jodis | Most representative of actual DP Boss-style guessing; directly comparable with project baselines | 4 anks: 40% per slot, 64% open-or-close; also score top-3 subset if ranking defined =30%; 4 jodis=4%. Source: https://sattamatkafixx.com/satta-matka-guessing (index) |
| 2 | Simple persistence/cut transitions: repeat open, yesterday close→open, cut open, open→close cut | Cheap, unambiguous, partly tested by MatkaPulse; replication across full history/other markets is valuable | Single ank 10%; main+cut 20%. Source: https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index) |
| 3 | Sadar/final/berij sum rules: previous berij as next open; berij persistence/neighbours | Named, popular, precise | Open ank 10%; berij bucket 10%; neighbours 30%. Source: https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 4 | Hot vs cold/due top-3 | Directly tests hot-hand vs gambler’s fallacy and matches top-3 ank baseline | Top-3 ank =30% for open and close separately; multiple windows pre-registered. Sources: https://www.kalyanchart.net/hot-codes/all-market-hot-no.php (index); https://dpboss.buzz/evergreen-trick-zone (index) |
| 5 | Weekday/lag-6 and line lags: same weekday last week, 3-week line, diagonal lag | Tests chart-geometry claims in operationalized form | Single ank 10%; exact jodi 1%; weekday top-3 30%. Sources: https://mira777bets.com/blog/how-to-read-line-schemes-matka-charts/ (index); https://manipurmatka.net.in/manipur-matka-tips.php (index) |
| 6 | Family/count/red/half-red persistence | Core chart vocabulary; must score by exact set coverage | Reverse family 2%; cut family 8%; berij family 10%; red/half-red status 10% per day. Source: https://dpboss.buzz/evergreen-trick-zone (index) |
| 7 | Exact jodi repeat/reverse/cut transforms | MatkaPulse deviation is interesting enough to replicate; exact-jodi baseline is central to project | 1% each; require large sample and correction. Source: https://matkapulse.com/guide/kalyan-trick-matka-formula-tested (index) |
| 8 | 143 conditional close rule | Named and precise, but conditional sample smaller | Conditional close-in-set baseline 20%; unconditional 6-jodi set 6%. Source: https://sattamatkaratan.me/satta-matka-evergreen-tricks (index) |
| 9 | Date-fix | Easy negative control for coverage illusion | Set size/10 per slot; open-or-close computed exactly. Source: https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ (index) |
| 10 | Cross-market earlier-bazar rules | Potentially most interesting if operator coordination/bettor flow exists, but timing/provenance harder; test after Kalyan-only rules | Single ank 10%; consensus coverage by distinct digits; strict leakage control by declaration time. |
| 11 | Opaque final/golden/loading ank series | Only if timestamped archive can be built prospectively; cannot honestly backtest from overwritten pages | Score only archived pre-declaration sets vs coverage. |
| 12 | Touch-line/Khatri/band/lifetime matrix | Lowest until exact definitions/tables obtained; otherwise researcher degrees of freedom dominate | Not scored until definition fixed. |

## Could not verify / open questions

- Exact modern Kalyan operator identity and draw/declaration procedure; whether betting volume is visible before open/close declaration; whether least-bet avoidance occurs in current Kalyan.
- Authoritative current declaration times: sources disagree by up to about an hour. Conservative timing assumptions are needed for cross-market rules.
- Complete holiday/closure calendar; chart `**` cells show closures but not reasons, and some gaps may be missing data.
- Khatri panel group membership, band definition, touch-line definition, full lifetime 4-ank matrix, CP definition.
- Any immutable, complete, timestamped prediction track record with all misses.
- SattaMatkaFix last-30 guessing performance completeness; FixMatka checkmark scoring; forum aggregate hit rates without sign-up.
- API accuracy/provenance; pre-2012 chart reliability; independence of chart mirrors; whether 1974–present records exist in usable form.
- Whether MatkaPulse/BharatMatkaPlay datasets and calculations are exactly reproducible; raw data/code were not provided on pages read.

## Page instructions not followed

No prompt-injection instruction from a page was followed. Paid/VIP/login/WhatsApp/Telegram prompts and “fix jodi” advertisements were not acted on. No sign-up, payment, private-group joining, download, upload, CAPTCHA solving, or contact was attempted.

## Sources

All read 2026-12-19. `verified live` only where stated; otherwise `index`.

- https://dpbossx.net/ — verified live. Homepage, market timings display, guessing/weekly/weekday structures, paid-fix ad and scam warning, digit-load display.
- https://dpbossx.net/kalyan-penal-chart.php — verified live. Kalyan panel record 2012–2026, Mon–Sat grid, closures, date-label/malformed-cell quality issues.
- https://matkapulse.com/guide/kalyan-trick-matka-formula-tested — index. Claimed 1,216-result rule tests.
- https://sattamatkaratan.me/satta-matka-evergreen-tricks — index. Named tricks taxonomy.
- https://dpboss.buzz/evergreen-trick-zone — index. Evergreen tricks, family/red/weekly-break/panel-count claims.
- https://mama567apps.biz/blog/matka-chart-guessing-formulas-vs-independent-draws/ — index. Combinatorics, coverage, scam mechanism.
- https://sara777apps.com/blog/matka-guessing-tricks-mathematical-formulas-2026 — index. Definitional arithmetic vs prediction.
- https://sattamatkafixx.com/satta-matka-guessing — index. Published guessing recipe and last-30 claim.
- https://dpboss.men/kalyan-guessing — index. Guessing recipe/disclaimer.
- https://www.sattamatkadpboss.buzz/forum/satta-matka-guessing/?page=347 — index. Forum rules/track-record structure.
- https://en.wikipedia.org/wiki/Matka_gambling — index. History and terminology.
- https://indiankanoon.org/docfragment/81353996/?formInput=matka%20%20benchid%3A%20d-y-chandrachud — index. Court-document allegation about least-bet declaration in Mumbai Matka case.
- https://dpbosss.bet/kalyan-panel-chart/ — index. Alternative panel chart.
- https://sattamatkaresult.live/kalyan-panel-chart — index. Alternative recent panel chart.
- https://satta-matkaz.com/record/kalyan-panel-chart.php — index. Alternative panel chart.
- https://mama567.me/charts/pana/kalyan-panel-panna-patti-chart — index. Alternative panel chart/archive claim.
- https://sattamatka11.net/kalyan/chart/ — index. Claimed 2012–2026 archive.
- https://bharatmatkaplay.com/guides/what-is-kalyan-chart — index. Claimed 1,811-result record/simulation.
- https://www.kalyanchart.net/hot-codes/all-market-hot-no.php — index. Hot/cold analyzer and CSV-history claim.
- https://Kalyanchart.in/kalyan-panel-chart.php — index. Panel/cold-jodi stats; quality caution.
- https://api.matkasoftware.com/docs — index. API documentation claim.
- https://mama567apps.biz/blog/how-to-read-mama567-chart-snapshot-json-data/ — index. JSON snapshot schema/small sample.
- https://www.cambridge.org/core/journals/judgment-and-decision-making/article/longitudinal-analysis-of-the-hot-hand-and-gamblers-fallacy-biases/FB70687B0F8B2C92B83DB439BA7DB500 — index. Academic hot-hand/gambler’s-fallacy lottery study.
- http://ai.stanford.edu/~nlambert/papers/judgment_sep2018.pdf — index. Academic judgment-error/lottery paper.
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2703474 — index. SSRN version/record.
- Additional catalogue URLs are listed in Findings 2 with type and timestamping assessment; all are index unless marked verified live.
