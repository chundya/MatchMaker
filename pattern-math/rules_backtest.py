#!/usr/bin/env python3
"""Walk-forward backtest of claimed guessing rules + least-bet proxies.

Test window: last 365 days of valid draws (Akshay's chosen window,
2026-12-19). Every prediction uses only draws before the target day.
Baselines: single ank 10%, top-3 30%, top-4 40%, exact jodi 1%,
8-jodi family 8%, red status 10%, 143 conditional close 20%.

Rules are the implementable ones from docs/guessing-methods-research.md
(ranked queue) and docs/least-bet-popularity-research.md. Ambiguous
published recipes are implemented transparently and labelled approx.
Cross-market rules are skipped: no other-bazar data yet.
"""
import csv
import datetime
from collections import Counter
from pathlib import Path

import predictor as P

DATA = Path(__file__).parent / "data" / "kalyan.csv"
PLANET = {0: 2, 1: 9, 2: 5, 3: 3, 4: 6, 5: 8}  # Mon..Sat Vedic weekday numbers


def load():
    rows = list(csv.DictReader(open(DATA)))
    draws = []
    for r in rows:
        if len(r["jodi"]) == 2 and r["jodi"].isdigit():
            try:
                d = datetime.date.fromisoformat(r["date"])
            except ValueError:
                continue
            draws.append({"date": d, "o": int(r["jodi"][0]),
                          "c": int(r["jodi"][1]), "row": r})
    return rows, draws


def top3_from_counts(counter):
    return [d for d, _ in sorted(counter.items(),
            key=lambda kv: (-kv[1], kv[0]))[:3]]


def main():
    rows, draws = load()
    latest = draws[-1]["date"]
    start = latest - datetime.timedelta(days=365)
    test_idx = [i for i, x in enumerate(draws) if x["date"] > start]
    print(f"Test window: {draws[test_idx[0]]['date']} to {latest} "
          f"({len(test_idx)} draws, walk-forward, prior data only)\n")

    # each rule: name -> [hits, trials, baseline%]
    R = {}

    def score(name, hit, baseline):
        r = R.setdefault(name, [0, 0, baseline])
        r[0] += bool(hit)
        r[1] += 1

    for i in test_idx:
        hist = draws[:i]
        prev, prev2 = hist[-1], hist[-2]
        t = draws[i]
        o, c, d = t["o"], t["c"], t["date"]
        cut = lambda x: (x + 5) % 10

        # --- persistence / cut transitions (single ank, 10%) ---
        score("repeat: open = prev open", o == prev["o"], 10)
        score("open = prev close", o == prev["c"], 10)
        score("repeat: close = prev close", c == prev["c"], 10)
        score("close = prev open", c == prev["o"], 10)
        score("cut: open = cut(prev open)", o == cut(prev["o"]), 10)
        score("cut: close = cut(prev close)", c == cut(prev["c"]), 10)
        score("open in {prev o, prev c, cut(prev o)} top3",
              o in {prev["o"], prev["c"], cut(prev["o"])}, 30)
        score("close in {prev c, prev o, cut(prev c)} top3",
              c in {prev["c"], prev["o"], cut(prev["c"])}, 30)

        # --- Sadar / final / berij / farak ---
        berij = (prev["o"] + prev["c"]) % 10
        score("Sadar: open = prev berij", o == berij, 10)
        score("final: close = prev berij", c == berij, 10)
        score("count persists: (o+c)%10 = prev berij",
              (o + c) % 10 == berij, 10)
        score("farak persists: (c-o)%10 = prev farak",
              (c - o) % 10 == (prev["c"] - prev["o"]) % 10, 10)
        s3 = sum(x["o"] + x["c"] for x in hist[-3:]) % 10
        score("3-day sum: open in {sum, cut(sum)}", o in {s3, cut(s3)}, 20)

        # --- hot vs cold/due top-3 (30%) ---
        for win in (30, 90):
            h = hist[-win:]
            score(f"hot{win} open top3",
                  o in top3_from_counts(Counter(x["o"] for x in h)), 30)
            score(f"hot{win} close top3",
                  c in top3_from_counts(Counter(x["c"] for x in h)), 30)
            for side, key, actual in (("open", "o", o), ("close", "c", c)):
                last_seen = {}
                for j, x in enumerate(h):
                    last_seen[x[key]] = j
                due = sorted(range(10),
                             key=lambda dd: last_seen.get(dd, -1))[:3]
                score(f"cold/due{win} {side} top3", actual in due, 30)

        # --- weekday / line lags ---
        if len(hist) >= 6:
            score("same weekday last week: open repeats",
                  o == hist[-6]["o"], 10)
            score("same weekday last week: close repeats",
                  c == hist[-6]["c"], 10)
        same_wd = [x for x in hist if x["date"].weekday() == d.weekday()][-52:]
        score("weekday freq open top3",
              o in top3_from_counts(Counter(x["o"] for x in same_wd)), 30)
        score("weekday freq close top3",
              c in top3_from_counts(Counter(x["c"] for x in same_wd)), 30)

        # --- family / count / red persistence ---
        fam = {(prev["o"] + a) % 10 * 10 + (prev["c"] + b) % 10
               for a in (0, 5) for b in (0, 5)}
        fam |= {(x % 10) * 10 + x // 10 for x in list(fam)}
        score("jodi in prev cut-family (8 jodis)", o * 10 + c in fam, 8)
        score("full-red repeats next day",
              prev["o"] == prev["c"] and o == c, 1)  # joint, see note
        if prev["o"] == prev["c"]:
            score("after full-red, full-red again", o == c, 10)
        if prev["c"] == cut(prev["o"]):
            score("after half-red, half-red again", c == cut(o), 10)

        # --- exact jodi repeat / transforms (1%) ---
        score("exact jodi repeats", (o, c) == (prev["o"], prev["c"]), 1)
        score("jodi reverses", (o, c) == (prev["c"], prev["o"]), 1)
        score("jodi cut-transforms",
              (o, c) == (cut(prev["o"]), cut(prev["c"])), 1)

        # --- 143 conditional (20% when open in {1,3,4}) ---
        if o in (1, 3, 4):
            score("143: close in {1,3,4} given open in {1,3,4}",
                  c in ({1, 3, 4} - {o}), 20)

        # --- date-fix negative control + least-bet proxies ---
        unit, dsum = d.day % 10, (d.day // 10 + d.day % 10) % 10
        score("date-fix: open = date unit", o == unit, 10)
        score("date-fix: close = date unit", c == unit, 10)
        score("date-fix: close = date digit-sum", c == dsum, 10)
        planet = PLANET.get(d.weekday())
        if planet is not None:
            score("weekday planet: open = planet no.", o == planet, 10)
            score("weekday planet: close = planet no.", c == planet, 10)
        # least-bet: exclude salient {date unit, digit-sum, planet},
        # pick top-3 long-run frequent among the rest
        salient = {unit, dsum} | ({planet} if planet is not None else set())
        for side, key, actual in (("open", "o", o), ("close", "c", c)):
            cnt = Counter(x[key] for x in hist)
            picks = [dd for dd, _ in sorted(cnt.items(),
                     key=lambda kv: (-kv[1], kv[0]))
                     if dd not in salient][:3]
            score(f"least-bet top3 {side} (excl. salient)",
                  actual in picks, 30)

        # --- published free-guessing recipe (approx, top-4 = 40%) ---
        recent = Counter()
        for x in hist[-30:]:
            recent[x["o"]] += 1
            recent[x["c"]] += 1
        cand = []
        for dd in [prev["c"], cut(prev["c"])] + \
                  [k for k, _ in recent.most_common()]:
            if dd not in cand:
                cand.append(dd)
            if len(cand) == 4:
                break
        score("free-guessing recipe approx: open in 4-set", o in cand, 40)
        score("free-guessing recipe approx: close in 4-set", c in cand, 40)
        score("free-guessing recipe approx: either side in 4-set",
              o in cand or c in cand, 64)

        # --- current ensemble top-3 (30%) ---
        hist_rows = [x["row"] for x in hist]
        pred = P.predict_next_draw(hist_rows, k=3)
        score("CURRENT ENSEMBLE open top3", o in pred["open_top"], 30)
        score("CURRENT ENSEMBLE close top3", c in pred["close_top"], 30)

    print(f"{'rule':58s} {'hit%':>6s} {'base%':>6s} {'n':>5s}")
    for name, (hits, n, base) in sorted(
            R.items(), key=lambda kv: -(kv[1][0] / kv[1][1] - kv[1][2] / 100)):
        print(f"{name:58s} {100*hits/n:6.1f} {base:6.0f} {n:5d}")


if __name__ == "__main__":
    main()
