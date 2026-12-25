"""Panna-level deep backtest (Akshay's priority, 2026-12-24).

Questions:
1. Type mix (SP/DP/TP) by era and side vs candidate generation processes.
2. Digit marginals inside pannas (picker digit taste).
3. Walk-forward panna ranking: type prior x digit-taste product vs uniform
   over 220 pannas and vs independent-digit model. Metric: log-loss of the
   actual panna and top-10/top-20 hit rate, last 302 draws + prior blocks.
4. Ank distribution implied by the panna model (does panna structure move
   ank picks?).
Pannas are stored in matka order (ascending, 0 last); normalise to sorted
digit multiset for modelling.
"""
import csv, collections, itertools, math

def load():
    rows = list(csv.DictReader(open('data/kalyan.csv')))
    return [r for r in rows if len(r['open']) == 3 and len(r['close']) == 3
            and r['open'].isdigit() and r['close'].isdigit()]

def norm(p): return ''.join(sorted(p))
def typ(p):
    s = len(set(p)); return 'SP' if s == 3 else 'DP' if s == 2 else 'TP'
def ank(p): return sum(map(int, p)) % 10

ALL_PANNAS = sorted({norm(''.join(c)) for c in itertools.combinations_with_replacement('0123456789', 3)})

def model_probs(hist, side):
    """Type prior (shrunk) x digit taste product, normalised over 220 pannas."""
    n = len(hist)
    tc = collections.Counter(typ(norm(r[side])) for r in hist)
    type_count = collections.Counter(typ(p) for p in ALL_PANNAS)
    # shrink type rates toward independent-digit rates
    base = {'SP': 0.72, 'DP': 0.27, 'TP': 0.01}
    trate = {t: (tc[t] + 200 * base[t]) / (n + 200) for t in base}
    dc = collections.Counter(ch for r in hist for ch in r[side])
    tot = sum(dc.values())
    taste = {d: (dc[d] + 100) / (tot + 1000) for d in '0123456789'}
    probs = {}
    for p in ALL_PANNAS:
        w = trate[typ(p)] / type_count[typ(p)]
        for ch in p:
            w *= taste[ch] * 10  # relative taste
        probs[p] = w
    s = sum(probs.values())
    return {p: w / s for p, w in probs.items()}

def indep_probs():
    probs = {}
    for p in ALL_PANNAS:
        probs[p] = {'SP': 0.006, 'DP': 0.003, 'TP': 0.001}[typ(p)]
    return probs

def walk_forward(data, side, start, end, refit_every=30):
    ll_m = ll_i = ll_u = 0.0; hit10 = hit20 = n = 0
    ank_hit3 = 0
    probs = None
    ind = indep_probs()
    for i in range(start, end):
        if probs is None or (i - start) % refit_every == 0:
            probs = model_probs(data[:i], side)
        actual = norm(data[i][side])
        ll_m -= math.log(probs[actual]); ll_i -= math.log(ind[actual]); ll_u -= math.log(1/220)
        ranked = sorted(probs, key=probs.get, reverse=True)
        hit10 += actual in ranked[:10]; hit20 += actual in ranked[:20]
        ankp = collections.Counter()
        for p, w in probs.items(): ankp[ank(p)] += w
        ank_hit3 += ank(actual) in [a for a, _ in ankp.most_common(3)]
        n += 1
    return dict(n=n, ll_model=ll_m/n, ll_indep=ll_i/n, ll_uniform=ll_u/n,
                top10=hit10/n, top20=hit20/n, ank_top3=ank_hit3/n)

if __name__ == '__main__':
    data = load(); print('draws', len(data), 'pannas', len(ALL_PANNAS))
    for label, sl in [('all', data), ('last302', data[-302:])]:
        for side in ('open', 'close'):
            c = collections.Counter(typ(norm(r[side])) for r in sl); n = len(sl)
            print(label, side, {k: round(100*c[k]/n, 2) for k in ('SP', 'DP', 'TP')})
    for side in ('open', 'close'):
        dc = collections.Counter(ch for r in data for ch in r[side]); tot = sum(dc.values())
        print(side, 'digit%', {d: round(100*dc[d]/tot, 2) for d in '0123456789'})
    blocks = [('last302', len(data)-302, len(data)),
              ('prior302', len(data)-604, len(data)-302),
              ('prior2x302', len(data)-1208, len(data)-604)]
    for label, s, e in blocks:
        for side in ('open', 'close'):
            r = walk_forward(data, side, s, e)
            print(label, side, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    # salient pannas in matka-normalised form
    cnt = collections.Counter(norm(r[s]) for r in data for s in ('open', 'close'))
    for p in ['123', '678', '018', '134', '000', '111', '777', '999', '555']:
        print('panna', p, 'count', cnt.get(p, 0), 'expected indep', round(2*len(data)*indep_probs()[p], 1))
    print('TP surviving', {p: cnt[p] for p in ALL_PANNAS if typ(p) == 'TP'})
