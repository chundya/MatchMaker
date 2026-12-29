#!/usr/bin/env python3
"""Calendar / context effects test (2026-12-29, MatchMaker workstream 3).

Predeclared test families (declared here before running; anything else
printed is labelled exploratory):

  A. Weekday x ank profiles, both sides (6x10 chi-square vs marginals),
     planet digit on its own weekday, Monday open 1 (low) / 0 (high)
     replication. Era stability = thirds of the valid-draw sequence.
  B. Month position: week-of-month (1-7/8-14/15-21/22-28/29-31) x ank,
     month-end (last 3 calendar days) and month-start (days 1-3)
     salient-digit rates, month-of-year x ank (exploratory).
  C. Festival/holiday: missingness (blank rows) overall, by weekday and
     month; specific dates (1 Jan, 26 Jan, 15 Aug, 2 Oct, 25 Dec);
     Diwali-period approx window 15 Oct-15 Nov missingness and long
     gaps; outcome salient rates on Christmas / New Year / national
     holidays where n allows.
  D. Date-salience variants, each tested as "ank == salient digit":
     day unit, day digit-sum mod 10, day digital root, full-date root
     (bhagyank-style: DD+MM+YYYY digit sum reduced), day+month root,
     month unit, year unit, weekday planet digit. Both sides, era
     thirds, and digit-sum/planet restricted to non-consensus days.
  E. Consensus refinement: consensus day = day digit-sum mod 10 equals
     weekday planet number (Mon2 Tue9 Wed5 Thu3 Fri6 Sat8). Strength by
     weekday/digit and era; sensitivity to date-label corrections and
     to the old raw-date method; interaction with the model top-3 and
     walk-forward value of consensus penalty tilts (factors
     0.9/0.8/0.7/0.6/0.5/0.0 on the consensus digit, consensus days
     only), with planet-every-day and digit-sum-every-day controls.
  F. Liquidity proxies: calendar gap before the draw, first draw after
     blank row(s); repeat rate and salient-digit rate by gap class.

Date handling: the CSV has 42 rows in 6 blocks whose date label does not
match the weekday column (wrong year, or a Sunday-start week). Dates are
reconstructed from the weekday column + sequence: keep the label if it
matches the weekday and is after the previous row; otherwise take the
matching candidate (label+1 day, or same month/day in a nearby year)
with the smallest positive gap from the previous row. All date-derived
features use reconstructed dates; a sensitivity check drops the 42
corrected rows. Weekday always comes from the `day` column.

Valid draw = both pannas 3-digit (4,136); anks are panna digit sums
mod 10 (as in predictor.py; 35 rows have a jodi inconsistent with the
pannas and the panna-derived ank is used). Expected rates use full-
sample marginal ank frequencies per side; z = (k - sum p_i) /
sqrt(sum p_i(1-p_i)) over the tested rows.

Multiple testing: families A-F contain roughly 60 headline tests plus
120 weekday cells and other exploratory cells. |z| ~ 2 is expected by
chance several times; treat |z| >= 3.5 as the exploratory bar and
require era consistency for any claim.
"""
import csv
import datetime
import math
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

DATA = Path(__file__).parent / "data" / "kalyan.csv"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
PLANET = {"Mon": 2, "Tue": 9, "Wed": 5, "Thu": 3, "Fri": 6, "Sat": 8}


# ------------------------------------------------------------------ utils

def gammaincc(a, x):
    """Regularised upper incomplete gamma Q(a, x) (Numerical Recipes)."""
    if x < 0 or a <= 0:
        return float("nan")
    if x == 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1.0:  # series for P, return 1-P
        ap, s, delta = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1.0
            delta *= x / ap
            s += delta
            if abs(delta) < abs(s) * 1e-14:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - gln)
    # continued fraction for Q
    tiny = 1e-300
    b, c, d = x + 1.0 - a, 1.0 / tiny, 1.0 / (x + 1.0 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_p(chi2, df):
    return gammaincc(df / 2.0, chi2 / 2.0)


def digital_root(n):
    return 9 if n % 9 == 0 else n % 9


# ------------------------------------------------------------------- load

def reconstruct(rows):
    """Attach reconstructed date `rdate` and `corrected` flag to each row."""
    prev = None
    for r in rows:
        label = datetime.date.fromisoformat(r["date"])
        want = DAYS.index(r["day"])  # Mon=0..Sat=5 matches date.weekday()
        cands = [label, label + datetime.timedelta(days=1)]
        for dy in (-1, 1, 2, 3):
            try:
                cands.append(label.replace(year=label.year + dy))
            except ValueError:
                pass
        ok = [c for c in cands if c.weekday() == want
              and (prev is None or c > prev)]
        r["duplicate"] = False
        if not ok:
            # Duplicated blank week in the source (28 Oct-2 Nov 2019
            # appears twice, second copy all blank). Assign the matching
            # date, flag it, and do not advance the sequence; duplicate
            # rows are excluded from missingness denominators.
            matching = [c for c in cands if c.weekday() == want]
            assert matching, f"no reconstruction for {r}"
            r["rdate"] = min(matching, key=lambda c: abs((c - label).days))
            r["corrected"] = r["rdate"] != label
            r["duplicate"] = True
            continue
        # prefer the label itself; else smallest positive gap from prev
        chosen = label if label in ok else min(ok)
        r["rdate"] = chosen
        r["corrected"] = chosen != label
        prev = chosen
    return rows


def load():
    rows = list(csv.DictReader(open(DATA)))
    reconstruct(rows)
    for r in rows:
        r["valid"] = (len(r["open"]) == 3 and r["open"].isdigit()
                      and len(r["close"]) == 3 and r["close"].isdigit())
        if r["valid"]:
            r["oa"] = sum(int(c) for c in r["open"]) % 10
            r["ca"] = sum(int(c) for c in r["close"]) % 10
    valid = [r for r in rows if r["valid"]]
    for i, r in enumerate(valid):
        r["idx"] = i
        r["era"] = min(2, 3 * i // len(valid))  # sequence thirds
    return rows, valid


ROWS, VALID = load()
MARG = {side: Counter(r[side] for r in VALID) for side in ("oa", "ca")}
for side in MARG:
    n = len(VALID)
    MARG[side] = {d: MARG[side].get(d, 0) / n for d in range(10)}


def hit(rows, target_fn, side):
    """k/n for ank == target_fn(row), vs marginal expectation."""
    k = exp_k = var = 0.0
    n = 0
    for r in rows:
        t = target_fn(r)
        if t is None:
            continue
        n += 1
        k += (r[side] == t)
        p = MARG[side][t]
        exp_k += p
        var += p * (1 - p)
    if n == 0:
        return dict(k=0, n=0, rate=float("nan"), exp=float("nan"), z=0.0)
    return dict(k=int(k), n=n, rate=k / n, exp=exp_k / n,
                z=(k - exp_k) / math.sqrt(var))


def fmt(h):
    return (f"{h['k']}/{h['n']} = {h['rate']:.1%} "
            f"(exp {h['exp']:.1%}, z {h['z']:+.2f})")


def era_rates(rows, target_fn, side):
    out = []
    for e in range(3):
        h = hit([r for r in rows if r["era"] == e], target_fn, side)
        out.append(f"E{e+1} {h['rate']:.1%} (n={h['n']}, z {h['z']:+.1f})")
    return " | ".join(out)


def chi2_table(groups, side):
    """Chi-square of group x ank table vs marginal expectation."""
    chi2, cells = 0.0, []
    for name, grows in groups:
        n = len(grows)
        cnt = Counter(r[side] for r in grows)
        for d in range(10):
            e = n * MARG[side][d]
            o = cnt.get(d, 0)
            chi2 += (o - e) ** 2 / e
            z = (o - e) / math.sqrt(e * (1 - MARG[side][d]))
            cells.append((abs(z), z, name, d, o, n, o / n if n else 0))
    df = (len(groups) - 1) * 9
    return chi2, df, chi2_p(chi2, df), sorted(cells, reverse=True)


def digit_sum(r):
    d = r["rdate"].day
    return (d // 10 + d % 10) % 10


def is_consensus(r):
    return digit_sum(r) == PLANET[r["day"]]


# ------------------------------------------------------------- A. weekday

def section_weekday():
    print("=" * 72)
    print("A. WEEKDAY x ANK")
    for side, name in (("oa", "open"), ("ca", "close")):
        groups = [(d, [r for r in VALID if r["day"] == d]) for d in DAYS]
        chi2, df, p, cells = chi2_table(groups, side)
        print(f"\n{name}: chi2={chi2:.1f} df={df} p={p:.3f}")
        print("      " + " ".join(f"{d:>5}" for d in range(10)) + "     n")
        for dname, grows in groups:
            cnt = Counter(r[side] for r in grows)
            print(f"{dname} " + " ".join(
                f"{cnt.get(d,0)/len(grows):5.1%}" for d in range(10))
                + f"  {len(grows)}")
        print(f"marg  " + " ".join(f"{MARG[side][d]:5.1%}" for d in range(10)))
        print("top |z| cells (exploratory, 60 cells/side):")
        for _, z, g, d, o, n, rate in cells[:6]:
            print(f"  {g} ank {d}: {o}/{n} = {rate:.1%} z {z:+.2f}")
        # era chi2
        for e in range(3):
            eg = [(d, [r for r in VALID if r["day"] == d and r["era"] == e])
                  for d in DAYS]
            c2, df2, p2, _ = chi2_table(eg, side)
            print(f"  era E{e+1} chi2={c2:.1f} df={df2} p={p2:.3f}")
    print("\nplanet digit on own weekday (predeclared):")
    for side, name in (("oa", "open"), ("ca", "close")):
        h = hit(VALID, lambda r: PLANET[r["day"]], side)
        print(f"  {name}: {fmt(h)}")
        print(f"    eras: {era_rates(VALID, lambda r: PLANET[r['day']], side)}")
        for d in DAYS:
            sub = [r for r in VALID if r["day"] == d]
            hh = hit(sub, lambda r: PLANET[r["day"]], side)
            print(f"    {d} planet {PLANET[d]}: {fmt(hh)}")
    print("\nMonday open replication (predeclared):")
    mon = [r for r in VALID if r["day"] == "Mon"]
    for d in (1, 0):
        h = hit(mon, lambda r, d=d: d, "oa")
        print(f"  Mon open {d}: {fmt(h)} | {era_rates(mon, lambda r, d=d: d, 'oa')}")
    h = hit(mon, lambda r: 2, "oa")
    print(f"  Mon open 2 (planet, control): {fmt(h)}")


# -------------------------------------------------------- B. month position

def week_of_month(r):
    d = r["rdate"].day
    return min(5, (d - 1) // 7 + 1)


def is_month_end(r):
    d = r["rdate"]
    nxt = d + datetime.timedelta(days=3)
    return nxt.month != d.month


def section_month():
    print("\n" + "=" * 72)
    print("B. MONTH POSITION")
    for side, name in (("oa", "open"), ("ca", "close")):
        groups = [(f"W{w}", [r for r in VALID if week_of_month(r) == w])
                  for w in range(1, 6)]
        chi2, df, p, cells = chi2_table(groups, side)
        print(f"\nweek-of-month {name}: chi2={chi2:.1f} df={df} p={p:.3f} "
              f"(ns {[len(g) for _, g in groups]})")
        for _, z, g, d, o, n, rate in cells[:3]:
            print(f"  top cell {g} ank {d}: {o}/{n} = {rate:.1%} z {z:+.2f}")
        mgroups = [(f"M{m:02d}", [r for r in VALID if r["rdate"].month == m])
                   for m in range(1, 13)]
        chi2, df, p, cells = chi2_table(mgroups, side)
        print(f"month-of-year {name} (exploratory): chi2={chi2:.1f} "
              f"df={df} p={p:.3f}")
        for _, z, g, d, o, n, rate in cells[:3]:
            print(f"  top cell {g} ank {d}: {o}/{n} = {rate:.1%} z {z:+.2f}")
    print("\nmonth-end (last 3 cal days) / month-start (days 1-3), "
          "digit-sum salient hit:")
    for label, sub in (("month-end", [r for r in VALID if is_month_end(r)]),
                       ("month-start", [r for r in VALID
                                        if r["rdate"].day <= 3]),
                       ("mid-month", [r for r in VALID
                                      if not is_month_end(r)
                                      and r["rdate"].day > 3])):
        for side, name in (("oa", "open"), ("ca", "close")):
            h = hit(sub, digit_sum, side)
            print(f"  {label:11} {name}: {fmt(h)}")
    print("\nweek-of-month digit-sum / planet salient (exploratory):")
    for w in range(1, 6):
        sub = [r for r in VALID if week_of_month(r) == w]
        for side, name in (("oa", "open"), ("ca", "close")):
            hd = hit(sub, digit_sum, side)
            hp = hit(sub, lambda r: PLANET[r["day"]], side)
            print(f"  W{w} {name}: digit-sum {hd['rate']:.1%} z {hd['z']:+.2f}"
                  f" | planet {hp['rate']:.1%} z {hp['z']:+.2f} (n={len(sub)})")


# ------------------------------------------------------ C. festival/holiday

def section_festival():
    print("\n" + "=" * 72)
    print("C. FESTIVAL / HOLIDAY / MISSINGNESS")
    nd = [r for r in ROWS if not r["duplicate"]]
    blank = [r for r in nd if not r["valid"]]
    print(f"rows {len(ROWS)} ({len(ROWS)-len(nd)} duplicate blanks "
          f"excluded), valid {len(VALID)}, blank {len(blank)} "
          f"({len(blank)/len(nd):.1%})")
    print("blank by weekday: " + ", ".join(
        f"{d} {sum(1 for r in blank if r['day']==d)}/"
        f"{sum(1 for r in nd if r['day']==d)}" for d in DAYS))
    print("blank by month: " + ", ".join(
        f"{m:02d}:{sum(1 for r in blank if r['rdate'].month==m)}/"
        f"{sum(1 for r in nd if r['rdate'].month==m)}"
        for m in range(1, 13)))
    for (m, d, label) in ((1, 1, "New Year 1 Jan"), (1, 26, "Republic 26 Jan"),
                          (8, 15, "Independence 15 Aug"),
                          (10, 2, "Gandhi 2 Oct"), (12, 25, "Christmas 25 Dec"),
                          (12, 31, "31 Dec")):
        sub = [r for r in nd if r["rdate"].month == m and r["rdate"].day == d]
        vb = [r for r in sub if r["valid"]]
        print(f"  {label}: rows {len(sub)}, valid {len(vb)}, "
              f"blank {len(sub)-len(vb)}")
    diwali = [r for r in nd if (r["rdate"].month == 10
                                  and r["rdate"].day >= 15)
              or (r["rdate"].month == 11 and r["rdate"].day <= 15)]
    rest = [r for r in nd if r not in diwali]
    for label, sub in (("Diwali window 15Oct-15Nov", diwali), ("rest", rest)):
        b = sum(1 for r in sub if not r["valid"])
        print(f"  {label}: blank {b}/{len(sub)} = {b/len(sub):.1%}")
    # long calendar gaps between valid draws (reconstructed dates)
    print("gaps > 6 calendar days between valid draws:")
    for a, b in zip(VALID, VALID[1:]):
        gap = (b["rdate"] - a["rdate"]).days
        if gap > 6:
            print(f"  {a['rdate']} ({a['day']}) -> {b['rdate']} ({b['day']})"
                  f"  {gap} days")
    print("\noutcome salient rates on special days (small n, exploratory):")
    sets = {
        "Christmas 24-26 Dec": [r for r in VALID if r["rdate"].month == 12
                                and 24 <= r["rdate"].day <= 26],
        "New Year 31Dec-2Jan": [r for r in VALID
                                if (r["rdate"].month == 12
                                    and r["rdate"].day == 31)
                                or (r["rdate"].month == 1
                                    and r["rdate"].day <= 2)],
        "national hol (26Jan/15Aug/2Oct)": [
            r for r in VALID if (r["rdate"].month, r["rdate"].day)
            in ((1, 26), (8, 15), (10, 2))],
        "Diwali window valid": [r for r in diwali if r["valid"]],
    }
    for label, sub in sets.items():
        for side, name in (("oa", "open"), ("ca", "close")):
            hd = hit(sub, digit_sum, side)
            hp = hit(sub, lambda r: PLANET[r["day"]], side)
            print(f"  {label:32} {name}: digit-sum {fmt(hd)} | "
                  f"planet {hp['rate']:.1%} z {hp['z']:+.2f}")


# --------------------------------------------------------- D. salience set

SALIENCE = {
    "day unit": lambda r: r["rdate"].day % 10,
    "day digit-sum mod10": digit_sum,
    "day digital root": lambda r: digital_root(r["rdate"].day),
    "full-date root (bhagyank)": lambda r: digital_root(
        sum(int(c) for c in r["rdate"].strftime("%d%m%Y"))),
    "day+month root": lambda r: digital_root(r["rdate"].day
                                             + r["rdate"].month),
    "month unit": lambda r: r["rdate"].month % 10,
    "year unit": lambda r: r["rdate"].year % 10,
    "planet": lambda r: PLANET[r["day"]],
}


def section_salience():
    print("\n" + "=" * 72)
    print("D. DATE-SALIENCE VARIANTS (ank == salient digit)")
    for label, fn in SALIENCE.items():
        for side, name in (("oa", "open"), ("ca", "close")):
            h = hit(VALID, fn, side)
            print(f"  {label:28} {name}: {fmt(h)}")
            print(f"    eras: {era_rates(VALID, fn, side)}")
    print("\nrestricted to NON-consensus days (isolates consensus):")
    nc = [r for r in VALID if not is_consensus(r)]
    for label in ("day digit-sum mod10", "planet"):
        fn = SALIENCE[label]
        for side, name in (("oa", "open"), ("ca", "close")):
            h = hit(nc, fn, side)
            print(f"  {label:28} {name}: {fmt(h)}")
            print(f"    eras: {era_rates(nc, fn, side)}")


# ---------------------------------------------------------- E. consensus

def section_consensus():
    print("\n" + "=" * 72)
    print("E. CONSENSUS REFINEMENT")
    cons = [r for r in VALID if is_consensus(r)]
    print(f"consensus days {len(cons)}/{len(VALID)} "
          f"({len(cons)/len(VALID):.1%}) on reconstructed dates")
    for side, name in (("oa", "open"), ("ca", "close")):
        h = hit(cons, digit_sum, side)
        print(f"  {name} == consensus digit: {fmt(h)}")
        print(f"    eras: {era_rates(cons, digit_sum, side)}")
        last = cons[-1:]  # placeholder to keep linters quiet
        sub = [r for r in cons if r["idx"] >= len(VALID) - 1208]
        print(f"    last-1208-draw window: {fmt(hit(sub, digit_sum, side))}")
    print("by weekday/digit:")
    for d in DAYS:
        sub = [r for r in cons if r["day"] == d]
        ho = hit(sub, digit_sum, "oa")
        hc = hit(sub, digit_sum, "ca")
        print(f"  {d} digit {PLANET[d]}: n={len(sub)} open {ho['rate']:.1%} "
              f"z {ho['z']:+.2f} | close {hc['rate']:.1%} z {hc['z']:+.2f}")
    print("sensitivity: drop 42 corrected rows:")
    clean = [r for r in cons if not r["corrected"]]
    for side, name in (("oa", "open"), ("ca", "close")):
        print(f"  {name}: {fmt(hit(clean, digit_sum, side))} "
              f"(consensus n={len(clean)})")
    print("old raw-date method (label date weekday + label digit-sum, "
          "jodi anks):")
    raw = []
    for r in ROWS:
        if r["jodi"].strip() == "":
            continue
        d = datetime.date.fromisoformat(r["date"])
        if d.weekday() > 5:
            continue
        planet = [2, 9, 5, 3, 6, 8][d.weekday()]
        if (d.day // 10 + d.day % 10) % 10 == planet:
            j = r["jodi"].zfill(2)
            raw.append((planet, int(j[0]), int(j[1])))
    for i, name in ((1, "open"), (2, "close")):
        k = sum(1 for t in raw if t[i] == t[0])
        print(f"  {name}: {k}/{len(raw)} = {k/len(raw):.1%}")
    # consensus vs non-consensus contrast for the shared digit
    print("contrast: digit-sum hit, consensus vs non-consensus days:")
    nc = [r for r in VALID if not is_consensus(r)]
    for side, name in (("oa", "open"), ("ca", "close")):
        hc, hn = hit(cons, digit_sum, side), hit(nc, digit_sum, side)
        print(f"  {name}: cons {hc['rate']:.1%} vs non-cons {hn['rate']:.1%}")


# ------------------------------------------- fast ensemble (walk-forward)

class FastEnsemble:
    """Replica of predictor.ensemble on valid-only history.

    longrun (w2): all-history ank freq, Laplace 0.5, shrunk 0.5p+0.05.
    family  (w1): digit taste of last 200 valid pannas, convolution mod10.
    repeat  (w1): prev open ank +0.03, close uniform.
    Plus lag-2 open tilt x1.15 when lag2 != prev open.
    Verified against predictor.ensemble in section_walkforward.
    """

    def __init__(self):
        self.n = 0
        self.ank = {"oa": Counter(), "ca": Counter()}
        self.win = deque(maxlen=200)
        self.dig = {"open": Counter(), "close": Counter()}
        self.prev_oa = None
        self.lag2_oa = None

    def add(self, r):
        if len(self.win) == 200:
            old = self.win[0]
            for f in ("open", "close"):
                for c in old[f]:
                    self.dig[f][int(c)] -= 1
        self.win.append(r)
        for f in ("open", "close"):
            for c in r[f]:
                self.dig[f][int(c)] += 1
        self.ank["oa"][r["oa"]] += 1
        self.ank["ca"][r["ca"]] += 1
        self.n += 1
        self.lag2_oa, self.prev_oa = self.prev_oa, r["oa"]

    def _longrun(self, side):
        return {d: 0.5 * (self.ank[side].get(d, 0) + 0.5) / (self.n + 5)
                + 0.05 for d in range(10)}

    def _family(self, field):
        total = sum(self.dig[field].values())
        p = [(self.dig[field].get(d, 0) + 0.5) / (total + 5)
             for d in range(10)]
        pair = [sum(p[a] * p[(s - a) % 10] for a in range(10))
                for s in range(10)]
        return {t: sum(pair[s] * p[(t - s) % 10] for s in range(10))
                for t in range(10)}

    def dist(self):
        out = {}
        for side, field in (("oa", "open"), ("ca", "close")):
            lr, fam = self._longrun(side), self._family(field)
            rep = {d: 0.1 for d in range(10)}
            if side == "oa" and self.prev_oa is not None:
                rep = {d: 0.1 - 0.03 / 9 for d in range(10)}
                rep[self.prev_oa] = 0.13
            out[side] = {d: (2 * lr[d] + fam[d] + rep[d]) / 4
                         for d in range(10)}
            s = sum(out[side].values())
            out[side] = {d: p / s for d, p in out[side].items()}
        if (self.lag2_oa is not None and self.lag2_oa != self.prev_oa):
            out["oa"][self.lag2_oa] *= 1.15
            s = sum(out["oa"].values())
            out["oa"] = {d: p / s for d, p in out["oa"].items()}
        return out


def top3(dist):
    return [d for d, _ in sorted(dist.items(), key=lambda kv: -kv[1])[:3]]


def section_walkforward():
    print("\nwalk-forward consensus penalty tilts:")
    # verify fast replica against predictor.ensemble on valid-only history
    try:
        import predictor as P
        for cut in (1000, 3000, len(VALID)):
            fe = FastEnsemble()
            for r in VALID[:cut]:
                fe.add(r)
            mine = fe.dist()
            theirs = P.ensemble(VALID[:cut])
            err = max(abs(mine[s][d] - theirs[s2][d])
                      for s, s2 in (("oa", "open"), ("ca", "close"))
                      for d in range(10))
            print(f"  replica check at n={cut}: max |diff| = {err:.2e}")
    except Exception as e:  # pragma: no cover
        print(f"  replica check skipped: {e}")

    # collect baseline distributions walk-forward from draw 500
    fe = FastEnsemble()
    records = []  # (row, dist)
    for i, r in enumerate(VALID):
        if i >= 500:
            records.append((r, fe.dist()))
        fe.add(r)
    cons_rec = [(r, d) for r, d in records if is_consensus(r)]
    print(f"  WF draws {len(records)} (from idx 500), "
          f"consensus {len(cons_rec)}")

    # interaction: rank of consensus digit in baseline, hit by in-top3
    for side, name in (("oa", "open"), ("ca", "close")):
        ranks = Counter()
        in3 = [0, 0]
        out3 = [0, 0]
        for r, dist in cons_rec:
            cd = digit_sum(r)
            rank = sorted(dist[side].values(), reverse=True).index(
                dist[side][cd]) + 1
            ranks[rank] += 1
            bucket = in3 if cd in top3(dist[side]) else out3
            bucket[0] += (r[side] == cd)
            bucket[1] += 1
        print(f"  {name}: consensus digit rank dist "
              f"{dict(sorted(ranks.items()))}; hit when in top3 "
              f"{in3[0]}/{in3[1]}"
              + (f" = {in3[0]/in3[1]:.1%}" if in3[1] else "")
              + f", when out {out3[0]}/{out3[1]} = {out3[0]/out3[1]:.1%}")

    def score(recs, tilt_fn):
        """tilt_fn(row, side, dist) -> new dist. Returns per-side metrics."""
        res = {}
        for side in ("oa", "ca"):
            hits = ll = 0.0
            for r, dist in recs:
                d = tilt_fn(r, side, dict(dist[side]))
                hits += (r[side] in top3(d))
                ll += -math.log(max(d[r[side]], 1e-12))
            res[side] = (hits / len(recs), ll / len(recs))
        return res

    def make_tilt(factor, sides, when, digit_fn):
        def fn(r, side, d):
            if side in sides and when(r):
                d[digit_fn(r)] *= factor
                s = sum(d.values())
                d = {k: v / s for k, v in d.items()}
            return d
        return fn

    base_c = score(cons_rec, lambda r, s, d: d)
    base_a = score(records, lambda r, s, d: d)
    print(f"  baseline consensus days: open@3 {base_c['oa'][0]:.1%} "
          f"ll {base_c['oa'][1]:.4f} | close@3 {base_c['ca'][0]:.1%} "
          f"ll {base_c['ca'][1]:.4f}")
    print(f"  baseline all WF days:    open@3 {base_a['oa'][0]:.1%} "
          f"ll {base_a['oa'][1]:.4f} | close@3 {base_a['ca'][0]:.1%} "
          f"ll {base_a['ca'][1]:.4f}")
    for factor in (0.9, 0.8, 0.7, 0.6, 0.5, 0.0):
        for label, sides in (("both", ("oa", "ca")), ("close-only", ("ca",)),
                             ("open-only", ("oa",))):
            fn = make_tilt(factor, sides, is_consensus, digit_sum)
            sc = score(cons_rec, fn)
            sa = score(records, fn)
            print(f"  tilt x{factor:.1f} {label:10} cons: "
                  f"open@3 {sc['oa'][0]:.1%} ll {sc['oa'][1]:.4f} | "
                  f"close@3 {sc['ca'][0]:.1%} ll {sc['ca'][1]:.4f} || "
                  f"all: open@3 {sa['oa'][0]:.2%} close@3 {sa['ca'][0]:.2%} "
                  f"ll_o {sa['oa'][1]:.4f} ll_c {sa['ca'][1]:.4f}")
    print("  controls (tilt every day, x0.7, close-only):")
    for label, dfn in (("planet digit daily", lambda r: PLANET[r["day"]]),
                       ("digit-sum daily", digit_sum)):
        fn = make_tilt(0.7, ("ca",), lambda r: True, dfn)
        sa = score(records, fn)
        print(f"    {label}: close@3 {sa['ca'][0]:.2%} "
              f"(base {base_a['ca'][0]:.2%}) ll {sa['ca'][1]:.4f} "
              f"(base {base_a['ca'][1]:.4f})")
    print("  daily salient-digit penalty tilts (all WF days):")
    for label, dfn in (("digit-sum", digit_sum),
                       ("day root", lambda r: digital_root(r["rdate"].day))):
        for factor in (0.9, 0.8, 0.7):
            for side, sname in (("oa", "open"), ("ca", "close")):
                fn = make_tilt(factor, (side,), lambda r: True, dfn)
                sa = score(records, fn)
                print(f"    {label} x{factor} {sname}-only: "
                      f"@3 {sa[side][0]:.2%} (base {base_a[side][0]:.2%}) "
                      f"ll {sa[side][1]:.4f} (base {base_a[side][1]:.4f})")
    print("  Monday open tilts (exploratory; Mon subset of WF):")
    mon_rec = [(r, d) for r, d in records if r["day"] == "Mon"]
    bm = score(mon_rec, lambda r, s, d: d)
    print(f"    Mon n={len(mon_rec)} baseline open@3 {bm['oa'][0]:.1%} "
          f"ll {bm['oa'][1]:.4f}")
    for label, digit, factor in (("boost 0 x1.15", 0, 1.15),
                                 ("boost 0 x1.25", 0, 1.25),
                                 ("penalise 1 x0.8", 1, 0.8),
                                 ("penalise 1 x0.7", 1, 0.7)):
        fn = make_tilt(factor, ("oa",), lambda r: r["day"] == "Mon",
                       lambda r, digit=digit: digit)
        sm, sa = score(mon_rec, fn), score(records, fn)
        print(f"    {label}: Mon open@3 {sm['oa'][0]:.1%} "
              f"ll {sm['oa'][1]:.4f} | all open@3 {sa['oa'][0]:.2%} "
              f"ll {sa['oa'][1]:.4f}")
    print("  x0.8 open-only consensus tilt by era (consensus days):")
    fn = make_tilt(0.8, ("oa",), is_consensus, digit_sum)
    for e in range(3):
        sub = [(r, d) for r, d in cons_rec if r["era"] == e]
        if not sub:
            continue
        b = score(sub, lambda r, s, d: d)
        t = score(sub, fn)
        print(f"    E{e+1} n={len(sub)}: open@3 {b['oa'][0]:.1%} -> "
              f"{t['oa'][0]:.1%}, ll {b['oa'][1]:.4f} -> {t['oa'][1]:.4f}")
    print("  W4/W2 close-ank-3 tilts (exploratory, post-hoc cell):")
    for label, when, factor in (("W4 boost close 3 x1.2",
                                 lambda r: week_of_month(r) == 4, 1.2),
                                ("W2 penalise close 3 x0.8",
                                 lambda r: week_of_month(r) == 2, 0.8)):
        fn = make_tilt(factor, ("ca",), when, lambda r: 3)
        sa = score(records, fn)
        print(f"    {label}: all close@3 {sa['ca'][0]:.2%} "
              f"(base {base_a['ca'][0]:.2%}) ll {sa['ca'][1]:.4f} "
              f"(base {base_a['ca'][1]:.4f})")
        for e in range(3):
            sub = [(r, d) for r, d in records if r["era"] == e]
            b, t = score(sub, lambda r, s, d: d), score(sub, fn)
            print(f"      E{e+1} n={len(sub)}: close@3 {b['ca'][0]:.2%} -> "
                  f"{t['ca'][0]:.2%}, ll {b['ca'][1]:.4f} -> {t['ca'][1]:.4f}")
    # era split of the x0.7 close-only consensus tilt
    print("  x0.7 close-only consensus tilt by era (consensus days):")
    fn = make_tilt(0.7, ("ca",), is_consensus, digit_sum)
    for e in range(3):
        sub = [(r, d) for r, d in cons_rec if r["era"] == e]
        if not sub:
            continue
        b = score(sub, lambda r, s, d: d)
        t = score(sub, fn)
        print(f"    E{e+1} n={len(sub)}: close@3 {b['ca'][0]:.1%} -> "
              f"{t['ca'][0]:.1%}, ll {b['ca'][1]:.4f} -> {t['ca'][1]:.4f}")


# ---------------------------------------------------------- F. liquidity

def section_liquidity():
    print("\n" + "=" * 72)
    print("F. LIQUIDITY PROXIES (gaps / missing days)")
    # gap in calendar days and blank rows since previous valid draw
    prev_valid_i = None
    nd = [r for r in ROWS if not r["duplicate"]]
    for i, r in enumerate(nd):
        if r["valid"]:
            if prev_valid_i is None:
                r["gap_days"] = None
                r["blanks_before"] = 0
            else:
                r["gap_days"] = (r["rdate"]
                                 - nd[prev_valid_i]["rdate"]).days
                r["blanks_before"] = i - prev_valid_i - 1
            prev_valid_i = i
    classes = [("normal (gap<=2)", lambda r: r["gap_days"] is not None
                and r["gap_days"] <= 2),
               ("gap 3-4", lambda r: r["gap_days"] is not None
                and 3 <= r["gap_days"] <= 4),
               ("gap 5-8", lambda r: r["gap_days"] is not None
                and 5 <= r["gap_days"] <= 8),
               ("gap 9+", lambda r: r["gap_days"] is not None
                and r["gap_days"] >= 9),
               ("after blank row(s)", lambda r: r["blanks_before"] >= 1)]
    prev_oa = {VALID[i]["idx"]: VALID[i - 1]["oa"]
               for i in range(1, len(VALID))}
    for label, pred in classes:
        sub = [r for r in VALID if pred(r)]
        rep = hit([r for r in sub if r["idx"] in prev_oa],
                  lambda r: prev_oa[r["idx"]], "oa")
        print(f"\n  {label}: n={len(sub)}")
        for side, name in (("oa", "open"), ("ca", "close")):
            hd = hit(sub, digit_sum, side)
            hp = hit(sub, lambda r: PLANET[r["day"]], side)
            print(f"    {name}: digit-sum {hd['rate']:.1%} z {hd['z']:+.2f} | "
                  f"planet {hp['rate']:.1%} z {hp['z']:+.2f}")
        print(f"    open repeat prev: {fmt(rep)}")
        cons_sub = [r for r in sub if is_consensus(r)]
        if cons_sub:
            hc = hit(cons_sub, digit_sum, "ca")
            print(f"    consensus subset close: {fmt(hc)}")
    post = [r for r in VALID if r["gap_days"] is not None
            and r["gap_days"] >= 5]
    print(f"\n  post-gap>=5 era split (n={len(post)}):")
    for side, name in (("oa", "open"), ("ca", "close")):
        print(f"    {name} digit-sum eras: "
              f"{era_rates(post, digit_sum, side)}")


def section_followups():
    """Exploratory checks prompted by A-F (not predeclared)."""
    print("\n" + "=" * 72)
    print("G. EXPLORATORY FOLLOW-UPS (prompted by A-F; higher bar)")
    # consensus variants: digital-root consensus, unit=planet, full-root=planet
    variants = {
        "root-consensus (day root == planet)":
            lambda r: digital_root(r["rdate"].day) == PLANET[r["day"]],
        "unit == planet":
            lambda r: r["rdate"].day % 10 == PLANET[r["day"]],
        "full-date root == planet":
            lambda r: digital_root(sum(int(c) for c in
                                       r["rdate"].strftime("%d%m%Y")))
            == PLANET[r["day"]],
    }
    for label, pred in variants.items():
        sub = [r for r in VALID if pred(r)]
        for side, name in (("oa", "open"), ("ca", "close")):
            h = hit(sub, lambda r: PLANET[r["day"]], side)
            print(f"  {label:38} {name}: {fmt(h)}")
            print(f"    eras: {era_rates(sub, lambda r: PLANET[r['day']], side)}")
    # where digit-sum mod10 and digital root differ
    diff = [r for r in VALID
            if digit_sum(r) != digital_root(r["rdate"].day)]
    print(f"  days where digit-sum mod10 != day root: n={len(diff)} "
          f"(day-of-month {sorted(set(r['rdate'].day for r in diff))})")
    for side, name in (("oa", "open"), ("ca", "close")):
        print(f"    {name} == root: {fmt(hit(diff, lambda r: digital_root(r['rdate'].day), side))}"
              f" | == digit-sum: {fmt(hit(diff, digit_sum, side))}")
    # era check on largest exploratory cells from A/B
    cells = [
        ("W4 close ank 3", [r for r in VALID if week_of_month(r) == 4],
         lambda r: 3, "ca"),
        ("W2 close ank 3", [r for r in VALID if week_of_month(r) == 2],
         lambda r: 3, "ca"),
        ("Nov open ank 9", [r for r in VALID if r["rdate"].month == 11],
         lambda r: 9, "oa"),
        ("Sat open ank 6", [r for r in VALID if r["day"] == "Sat"],
         lambda r: 6, "oa"),
        ("Tue close ank 1", [r for r in VALID if r["day"] == "Tue"],
         lambda r: 1, "ca"),
    ]
    for label, sub, fn, side in cells:
        print(f"  {label}: {fmt(hit(sub, fn, side))} | "
              f"{era_rates(sub, fn, side)}")
    print("  close ank 3 by week-of-month:")
    for w in range(1, 6):
        sub = [r for r in VALID if week_of_month(r) == w]
        print(f"    W{w}: {fmt(hit(sub, lambda r: 3, 'ca'))} | "
              f"open 3: {hit(sub, lambda r: 3, 'oa')['rate']:.1%}")


def main():
    corrected = [r for r in ROWS if r["corrected"]]
    print(f"rows {len(ROWS)}, valid {len(VALID)}, corrected-date rows "
          f"{len(corrected)}")
    blocks = []
    for r in corrected:
        if blocks and (r["rdate"] - blocks[-1][-1]["rdate"]).days <= 2:
            blocks[-1].append(r)
        else:
            blocks.append([r])
    for b in blocks:
        print(f"  corrected block: label {b[0]['date']}..{b[-1]['date']} "
              f"-> reconstructed {b[0]['rdate']}..{b[-1]['rdate']} "
              f"({len(b)} rows)")
    for e in range(3):
        sub = [r for r in VALID if r["era"] == e]
        print(f"era E{e+1}: {sub[0]['rdate']}..{sub[-1]['rdate']} "
              f"n={len(sub)}")
    print("marginals open:  " + " ".join(f"{d}:{MARG['oa'][d]:.1%}"
                                         for d in range(10)))
    print("marginals close: " + " ".join(f"{d}:{MARG['ca'][d]:.1%}"
                                         for d in range(10)))
    section_weekday()
    section_month()
    section_festival()
    section_salience()
    section_consensus()
    section_walkforward()
    section_liquidity()
    section_followups()


if __name__ == "__main__":
    main()
