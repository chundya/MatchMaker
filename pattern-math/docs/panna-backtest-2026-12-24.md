# Panna-level backtest — 2026-12-24

Akshay's priority ("third one is the most important"). Script:
`pattern-math/panna_backtest.py`. 4,133 draws with both pannas.

## Type mix
- All history: open SP 75.05 / DP 24.75 / TP 0.19; close 75.78 / 24.12 / 0.10.
- Last 302: open 76.49 / 23.51 / 0.0; close 78.48 / 21.52 / 0.0.
- Independent digits predict 72 / 27 / 1. Triple pannas: 12 observed in
  8,266 pannas vs ~83 expected. 222, 555, 999 have never appeared;
  888 (3) is the most frequent TP. Specific TP avoidance, strengthening
  recently (zero TP in the last 604 pannas).

## Digit taste inside pannas
- Open digit share rises with digit value: 0:9.26, 1:9.20, 2:9.36,
  3:9.57, 4:9.64, 5:10.19, 6:10.69, 7:10.65, 8:10.63, 9:10.81.
  A clear picker gradient toward high digits on the open side.
- Close is flatter (9.56-10.41) but still high-digit tilted.

## Walk-forward panna model (type prior x digit taste)
Log-loss of actual panna, model vs independent-digit vs uniform-220:
- last302 open 5.2582 / 5.2790 / 5.3936; close 5.2525 / 5.2652 / 5.3936
- prior302 open 5.2735 / 5.2803; close 5.2763 / 5.2881
- prior2x302 open 5.2894 / 5.3031; close 5.2488 / 5.2617
Model beats independent-digit in every block and side. Top-10 panna hit
rate 6-10% vs 4.5% uniform. But ank distribution implied by the panna
model gives top-3 only 28-31% — panna structure is real yet largely
washes out at ank level, consistent with earlier findings.

## Salient pannas (8,266 pannas, expected SP 49.6 each)
123: 37 (suppressed), 678 (=786): 61, 018 (=108): 56, 134 (=143): 53.
Sequence 123 is the standout suppressed salient panna.

## Implication
Panna/sangam pricing: TP bets are far worse than the 700-1000x rate
implies (true rate ~0.15% vs 0.1% independent... per-panna TP ~0.015%
vs 0.1% priced). SP pannas with high digits are the least-bad panna
bets. Ank picks unchanged.
