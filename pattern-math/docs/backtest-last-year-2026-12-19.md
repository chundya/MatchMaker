# Rules backtest — last one year (run 2026-12-19)

Akshay chose a one-year test window. Walk-forward: every prediction
uses only draws before the target day. Window 2025-12-20 to
2026-12-19, 302 draws. Script: `pattern-math/rules_backtest.py`.
Baselines: single ank 10%, top-3 30%, top-4 40%, exact jodi 1%.
Noise scale at n=302: top-3 ±2.6pp (1 sd), single ank ±1.7pp, so
small deviations are not proof; era consistency still required
before any rule changes the model.

| rule | hit% | base% | n |
|---|---|---|---|
| 143: close in {1,3,4} given open in {1,3,4} | 25.8 | 20 | 89 |
| hot30 open top3 | 35.8 | 30 | 302 |
| CURRENT ENSEMBLE open top3 | 34.8 | 30 | 302 |
| free-guessing recipe approx: open in 4-set | 44.0 | 40 | 302 |
| least-bet top3 close (excl. salient) | 33.8 | 30 | 302 |
| after full-red, full-red again | 13.3 | 10 | 30 |
| after half-red, half-red again | 13.3 | 10 | 30 |
| least-bet top3 open (excl. salient) | 33.1 | 30 | 302 |
| CURRENT ENSEMBLE close top3 | 33.1 | 30 | 302 |
| repeat: open = prev open | 12.9 | 10 | 302 |
| farak persists | 11.9 | 10 | 302 |
| hot90 open top3 | 31.8 | 30 | 302 |
| final: close = prev berij | 11.6 | 10 | 302 |
| date-fix: open = date unit | 11.3 | 10 | 302 |
| cold/due30 close top3 | 30.8 | 30 | 302 |
| cold/due90 close top3 | 30.8 | 30 | 302 |
| exact jodi repeats | 1.7 | 1 | 302 |
| free-guessing recipe approx: either side in 4-set | 64.6 | 64 | 302 |
| weekday planet: close = planet no. | 10.3 | 10 | 302 |
| jodi reverses | 1.0 | 1 | 302 |
| jodi in prev cut-family (8 jodis) | 7.9 | 8 | 302 |
| open = prev close | 9.9 | 10 | 302 |
| close = prev open | 9.9 | 10 | 302 |
| count persists | 9.9 | 10 | 302 |
| jodi cut-transforms | 0.7 | 1 | 302 |
| 3-day sum open in {sum, cut} | 19.5 | 20 | 302 |
| weekday freq open top3 | 29.5 | 30 | 302 |
| open in {prev o, prev c, cut(prev o)} | 29.1 | 30 | 302 |
| repeat: close = prev close | 8.9 | 10 | 302 |
| hot30 close top3 | 28.8 | 30 | 302 |
| hot90 close top3 | 28.8 | 30 | 302 |
| weekday planet: open = planet no. | 8.6 | 10 | 302 |
| cut: open = cut(prev open) | 8.3 | 10 | 302 |
| cut: close = cut(prev close) | 8.3 | 10 | 302 |
| weekday freq close top3 | 28.1 | 30 | 302 |
| Sadar: open = prev berij | 7.9 | 10 | 302 |
| same weekday last week: open repeats | 7.9 | 10 | 302 |
| same weekday last week: close repeats | 7.6 | 10 | 302 |
| date-fix: close = date unit | 7.6 | 10 | 302 |
| free-guessing recipe approx: close in 4-set | 37.1 | 40 | 302 |
| date-fix: close = date digit-sum | 7.0 | 10 | 302 |
| cold/due open top3 (30 and 90) | 26.2 | 30 | 302 |
| close in {prev c, prev o, cut(prev c)} | 25.8 | 30 | 302 |

Reading:
- Current ensemble was the strongest top-3 method overall last year
  (open 34.8%, close 33.1% vs 30% fair).
- Repeat-open remains real-looking (12.9%); hot-30 open (35.8%)
  deserves a closer look as a possible ensemble addition, but
  hot close was below baseline, so asymmetry may be noise.
- Least-bet top-3 (excluding date/planet salient digits) scored
  33.1/33.8, and close avoided date digits strongly last year
  (unit 7.6%, digit-sum 7.0% vs 10%) — consistent with the
  popularity-avoidance hypothesis, still not proof at this n.
- 143 conditional 25.8% vs 20% (n=89) is intriguing, small sample.
- Clearly weak last year: Sadar, cut transitions, same-weekday
  repeats, cold/due open, weekday frequency. Do not add.
- Cross-market earlier-bazar rules not tested: no other-bazar data.
- No model change made from this single window alone; next step is
  era-split confirmation for hot30-open, least-bet exclusion and
  143 before any weight changes.
