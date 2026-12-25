"""Digit-pair correlations inside pannas, 2026-12-25 grind.

Module #2 in the queue Akshay approved 2026-12-25 evening: which digit
combinations inside a panna are favoured/avoided beyond (a) panna-type
mix (SP/DP/TP) and (b) single-digit taste, already in the panna model
(panna_backtest.model_probs)?

Predeclared test, fixed before running:
- Pair factor: for each unordered digit pair (a<=b, 55 pairs), ratio of
  observed pair slots to slots expected under the side's digit taste,
  shrunk toward 1 with alpha=200 expected slots of prior weight:
      factor(pair) = (obs + 200) / (exp + 200)
  A panna's pair score is the product of its 3 pair factors, raised to
  lambda=0.5 (half-weight, to limit double-counting with digit taste).
- Augmented panna probs = base model_probs * pair_score^0.5, renormalised.
- Walk-forward, refit every 30 draws, history strictly before target.
  Blocks: last 302 / prior 302 / prior 604. Metrics per side: panna
  log-loss and top-10 panna hit rate (uniform top-10 = 4.5%).
- Stability check: split history in halves; correlate the 55 pair
  log-ratios (obs/exp) between halves, per side. A real pair effect
  should show positive split-half correlation; noise gives ~0.
- Model changes only if log-loss improves in the recent block AND does
  not collapse in earlier blocks (standing rule).
"""
import collections, itertools, math
import panna_backtest as PB

PAIRS = [(a, b) for a in '0123456789' for b in '0123456789' if a <= b]
ALPHA = 200.0
LAMBDA = 0.5


def pair_counts(hist, side):
    obs = collections.Counter()
    for r in hist:
        p = PB.norm(r[side])
        for a, b in itertools.combinations(sorted(p), 2):
            obs[(a, b)] += 1
    dc = collections.Counter(ch for r in hist for ch in r[side])
    tot = sum(dc.values())
    taste = {d: dc[d] / tot for d in '0123456789'}
    slots = 3 * len(hist)
    exp = {}
    for a, b in PAIRS:
        exp[(a, b)] = slots * (taste[a] * taste[b] * (1 if a == b else 2))
    return obs, exp


def pair_factors(hist, side):
    obs, exp = pair_counts(hist, side)
    return {pr: (obs[pr] + ALPHA) / (exp[pr] + ALPHA) for pr in PAIRS}


def augmented_probs(hist, side):
    base = PB.model_probs(hist, side)
    fac = pair_factors(hist, side)
    out = {}
    for p, w in base.items():
        score = 1.0
        for a, b in itertools.combinations(sorted(p), 2):
            score *= fac[(a, b)]
        out[p] = w * score ** LAMBDA
    s = sum(out.values())
    return {p: w / s for p, w in out.items()}


def walk_forward(data, start, end, refit_every=30):
    m = {s: dict(n=0, ll_base=0.0, ll_pair=0.0, top10_base=0, top10_pair=0)
         for s in ('open', 'close')}
    probs = {}
    for i in range(start, end):
        if not probs or (i - start) % refit_every == 0:
            probs = {s: (PB.model_probs(data[:i], s),
                         augmented_probs(data[:i], s))
                     for s in ('open', 'close')}
        for s in ('open', 'close'):
            base, pair = probs[s]
            actual = PB.norm(data[i][s])
            r = m[s]
            r['n'] += 1
            r['ll_base'] -= math.log(base[actual])
            r['ll_pair'] -= math.log(pair[actual])
            r['top10_base'] += actual in sorted(base, key=base.get, reverse=True)[:10]
            r['top10_pair'] += actual in sorted(pair, key=pair.get, reverse=True)[:10]
    return m


def split_half_corr(data, side):
    half = len(data) // 2
    ratios = []
    for hist in (data[:half], data[half:]):
        obs, exp = pair_counts(hist, side)
        ratios.append([math.log((obs[pr] + 1) / (exp[pr] + 1)) for pr in PAIRS])
    x, y = ratios
    mx, my = sum(x) / len(x), sum(y) / len(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    vx = sum((a - mx) ** 2 for a in x)
    vy = sum((b - my) ** 2 for b in y)
    return cov / math.sqrt(vx * vy)


if __name__ == '__main__':
    data = PB.load()
    print('draws', len(data), 'through', data[-1]['date'],
          f'alpha={ALPHA} lambda={LAMBDA}')
    for side in ('open', 'close'):
        obs, exp = pair_counts(data, side)
        ranked = sorted(PAIRS, key=lambda pr: obs[pr] / exp[pr], reverse=True)
        print(side, 'split-half pair log-ratio corr r=',
              round(split_half_corr(data, side), 3))
        print('  most favoured pairs',
              [(a + b, round(obs[(a, b)] / exp[(a, b)], 3)) for a, b in ranked[:5]])
        print('  most avoided pairs ',
              [(a + b, round(obs[(a, b)] / exp[(a, b)], 3)) for a, b in ranked[-5:]])
    blocks = [('last302', len(data) - 302, len(data)),
              ('prior302', len(data) - 604, len(data) - 302),
              ('prior604', len(data) - 1208, len(data) - 604)]
    for label, s, e in blocks:
        m = walk_forward(data, s, e)
        print(label)
        for side in ('open', 'close'):
            r = m[side]
            print(f"  {side}: ll base {r['ll_base']/r['n']:.4f} pair "
                  f"{r['ll_pair']/r['n']:.4f} | top10 base "
                  f"{r['top10_base']/r['n']:.3f} pair "
                  f"{r['top10_pair']/r['n']:.3f} (uniform .045)")
