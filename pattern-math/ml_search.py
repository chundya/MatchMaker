"""Deep model search: can any ML model beat ~32% top-3 per side?

Candidate-digit formulation: for each draw and each digit 0-9, features
describe that digit's relationship to history (frequencies, gaps, lags,
calendar salience, consensus flag). Models: logistic regression, random
forest, gradient boosting. Walk-forward by era blocks; metric top-3 hit
rate and log-loss vs the current ensemble baseline (~31.9%, LL 2.3021).

Akshay asked 2026-12-24 to push top-3 from ~30% toward 50%. This script
tests whether richer models find structure the ensemble misses.
"""
import csv, datetime, math
import numpy as np
from collections import Counter, deque

PLANET = {0: 2, 1: 9, 2: 5, 3: 3, 4: 6, 5: 8, 6: 1}  # Mon..Sun

def load():
    rows = list(csv.DictReader(open('data/kalyan.csv')))
    out = []
    for r in rows:
        if len(r['jodi']) == 2 and r['jodi'].isdigit() and len(r['open']) == 3 and len(r['close']) == 3:
            out.append((datetime.date.fromisoformat(r['date']), r['open'], int(r['jodi'][0]),
                        r['close'], int(r['jodi'][1])))
    return out

def build(data, side):
    """side 0=open ank idx2, 1=close ank idx4. Returns X,y,draw_id per candidate row."""
    ai = 2 if side == 0 else 4
    oi = 4 if side == 0 else 2
    pi = 1 if side == 0 else 3
    anks = [d[ai] for d in data]
    other = [d[oi] for d in data]
    X, y, did = [], [], []
    last_seen = [-10**6] * 10
    total = Counter()
    windows = {30: deque(), 90: deque(), 365: deque()}
    wcount = {w: Counter() for w in windows}
    for i, d in enumerate(data):
        date = d[0]
        if i >= 400:  # warm-up
            root = sum(map(int, str(date.day))) % 10 or 0
            root = (date.day - 1) % 9 + 1
            planet = PLANET[date.weekday()]
            for dig in range(10):
                f = []
                f.append(total[dig] / max(i, 1))
                for w in (30, 90, 365):
                    f.append(wcount[w][dig] / max(len(windows[w]), 1))
                f.append(min(i - last_seen[dig], 60) / 60)
                for lag in (1, 2, 3, 7):
                    f.append(1.0 if anks[i - lag] == dig else 0.0)
                    f.append(1.0 if other[i - lag] == dig else 0.0)
                f.append(1.0 if dig == root else 0.0)
                f.append(1.0 if dig == planet else 0.0)
                f.append(1.0 if dig == root == planet else 0.0)
                f.append(1.0 if dig == date.day % 10 else 0.0)
                f.append(1.0 if dig in (7, 9, 1) else 0.0)
                f.append(1.0 if dig in (0, 4, 8) else 0.0)
                f.append(1.0 if dig == (anks[i-1] + 5) % 10 else 0.0)  # cut
                # digit taste: digit frequency inside recent pannas
                X.append(f); y.append(1 if anks[i] == dig else 0); did.append(i)
        a = anks[i]
        total[a] += 1; last_seen[a] = i
        for w, dq in windows.items():
            dq.append(a); wcount[w][a] += 1
            if len(dq) > w:
                wcount[w][dq.popleft()] -= 1
    return np.array(X), np.array(y), np.array(did), anks

def evaluate(model_fn, X, y, did, anks, blocks):
    hits = n = 0; ll = 0.0
    for tr_end, te_start, te_end in blocks:
        tr = did < tr_end; te = (did >= te_start) & (did < te_end)
        m = model_fn(); m.fit(X[tr], y[tr])
        p = m.predict_proba(X[te])[:, 1].reshape(-1, 10)
        p = p / p.sum(axis=1, keepdims=True)
        draws = sorted(set(did[te]))
        for k, di in enumerate(draws):
            top3 = np.argsort(-p[k])[:3]
            hits += anks[di] in top3; n += 1
            ll -= math.log(max(p[k][anks[di]], 1e-12))
    return hits / n, ll / n

if __name__ == '__main__':
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
    data = load()
    print('draws', len(data))
    # era blocks: train <2000 test 2000-3000; train <3000 test 3000-4000; train <4000 test 4000+
    blocks = [(2000, 2000, 3000), (3000, 3000, 4000), (4000, 4000, len(data))]
    models = {
        'logreg': lambda: LogisticRegression(max_iter=1000, C=1.0),
        'rf': lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=50, n_jobs=-1, random_state=0),
        'gb': lambda: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_depth=3, random_state=0),
    }
    for side, name in [(0, 'open'), (1, 'close')]:
        X, y, did, anks = build(data, side)
        for mname, fn in models.items():
            top3, ll = evaluate(fn, X, y, did, anks, blocks)
            print(f'{name} {mname}: top3 {top3:.3f} logloss {ll:.4f}')
        # last-year only for best-looking check
        blocks1 = [(len(data)-302, len(data)-302, len(data))]
        for mname, fn in models.items():
            top3, ll = evaluate(fn, X, y, did, anks, blocks1)
            print(f'{name} {mname} last302: top3 {top3:.3f} logloss {ll:.4f}')
