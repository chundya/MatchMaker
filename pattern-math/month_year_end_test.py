#!/usr/bin/env python3
"""Month / year-end calendar-boundary test (2026-12-30, workstream B).

Context: Thu 2026-12-31 is both month-end and year-end. The 2026-12-29
calendar test covered weekday, week-of-month, month-start/end 3-day
windows, festivals and consensus days, but not the exact boundary
draws. This test covers only those. Model and logged picks are NOT
changed by anything here; no adoption from small-n calendar slices.

Predeclared encodings (declared here before running; anything else
printed is labelled exploratory):

  Slices (valid draws only, reconstructed dates from
  calendar_effects_test.load, which repairs the 42 mislabelled rows):
    S1 last draw of month  = last valid draw in its calendar month
    S2 first draw of month = first valid draw in its calendar month
    S3 last draw of year   = last valid draw in its calendar year
    S4 first draw of year  = first valid draw in its calendar year
    S5 final week of Dec   = valid draws with Dec 25..31
    S6 first week of Jan   = valid draws with Jan 1..7 (mirror of S5)
  Secondary exact-date variants: day == last calendar day of month,
  day == 1, Dec 31 exactly, Jan 1 exactly.
  Exclusions declared up front: Dec 2012 (dataset starts 2012-12-31,
  partial month) and Dec 2026 (incomplete, 31 Dec pending) are
  excluded from S1/S2; year 2012 excluded from S4 (partial) and 2026
  excluded from S3 (incomplete). S3 keeps 2012 (its last draw is
  31 Dec 2012 itself).

  Tests per slice, both sides unless noted:
    T1 ank distribution vs full-sample marginals: chi-square df=9,
       plus largest |z| digit cells.
    T2 salient-digit hit rates ank == d for d in {day unit,
       day tens (only when day >= 10), month % 10, year % 10,
       day digit-sum % 10}; on Dec slices (S3, S5, Dec 31) also the
       fixed date digits 3 and 1. Each vs marginal expectation (z).
    T3 double-jodi rate (open ank == close ank) vs full-sample base.
    T4 panna type mix: SP / DP / TP counts vs base proportions;
       headline is merged DP+TP rate (TP alone is ~0.15%, counts
       reported raw), chi-square df=1 on DP+TP vs SP.
  Era split: pre-2020 vs 2020+ (reconstructed date), applied to T2
  salient rates and T3 for S1/S2/S5 (S3/S4 n too small, shown raw).
  Wilson 95% CIs on headline rates. Break-even for a single ank at
  9.5x is 10.53%; a slice digit would need a CI clearing that plus
  era consistency to even shadow-score.

  Also reported: draw history for Dec 31 and Jan 1 (row present?
  valid or blank? weekday; Sundays have no draw by design), for
  confirming Thu 2026-12-31 and Fri 2027-01-01 as draw days.

Multiple testing: 6 slices + 4 exact variants, each with 2 chi-square,
~10 salient tests, double-jodi and 2 type tests => ~150 tests, heavily
overlapping. |z| ~ 2 is expected by chance; bar is |z| >= 3.5 plus
era consistency, same as the 2026-12-29 calendar test. Year-end
slices have n ~ 14: a single draw is ~7pp, CIs are +-20pp wide;
nothing there can clear break-even credibly.
"""
import calendar as cal
import datetime
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from calendar_effects_test import ROWS, VALID, MARG, hit, fmt, chi2_p

BREAK_EVEN = 1 / 9.5


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def rate_ci(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k/n:.1%} [95% CI {lo:.1%}-{hi:.1%}]"


# ---------------------------------------------------------------- slices
def build_slices():
    by_month, by_year = defaultdict(list), defaultdict(list)
    for r in VALID:
        d = r["rdate"]
        by_month[(d.year, d.month)].append(r)
        by_year[d.year].append(r)
    skip_months = {(2012, 12), (2026, 12)}
    s = {}
    s["S1 last draw of month"] = [v[-1] for k, v in sorted(by_month.items())
                                  if k not in skip_months]
    s["S2 first draw of month"] = [v[0] for k, v in sorted(by_month.items())
                                   if k not in skip_months]
    s["S3 last draw of year"] = [v[-1] for y, v in sorted(by_year.items())
                                 if y != 2026]
    s["S4 first draw of year"] = [v[0] for y, v in sorted(by_year.items())
                                  if y != 2012]
    s["S5 Dec 25-31"] = [r for r in VALID
                          if r["rdate"].month == 12 and r["rdate"].day >= 25]
    s["S6 Jan 1-7"] = [r for r in VALID
                        if r["rdate"].month == 1 and r["rdate"].day <= 7]
    s["X1 exact last calendar day"] = [
        r for r in VALID
        if r["rdate"].day == cal.monthrange(r["rdate"].year,
                                            r["rdate"].month)[1]
        and (r["rdate"].year, r["rdate"].month) not in skip_months]
    s["X2 exact day 1"] = [r for r in VALID if r["rdate"].day == 1
                           and (r["rdate"].year, r["rdate"].month)
                           not in skip_months]
    s["X3 Dec 31 exact"] = [r for r in VALID
                            if (r["rdate"].month, r["rdate"].day) == (12, 31)]
    s["X4 Jan 1 exact"] = [r for r in VALID
                           if (r["rdate"].month, r["rdate"].day) == (1, 1)]
    return s


# ------------------------------------------------------------------ tests
def ank_chi2(rows, side):
    n = len(rows)
    cnt = Counter(r[side] for r in rows)
    chi2, cells = 0.0, []
    for d in range(10):
        e = n * MARG[side][d]
        o = cnt.get(d, 0)
        chi2 += (o - e) ** 2 / e
        z = (o - e) / math.sqrt(e * (1 - MARG[side][d]))
        cells.append((abs(z), z, d, o))
    return chi2, chi2_p(chi2, 9), sorted(cells, reverse=True), cnt


SALIENT = [
    ("day unit", lambda r: r["rdate"].day % 10),
    ("day tens", lambda r: r["rdate"].day // 10
     if r["rdate"].day >= 10 else None),
    ("month%10", lambda r: r["rdate"].month % 10),
    ("year unit", lambda r: r["rdate"].year % 10),
    ("day digit-sum%10", lambda r: (r["rdate"].day // 10
                                    + r["rdate"].day % 10) % 10),
]
DEC_FIXED = [("fixed 3", lambda r: 3), ("fixed 1", lambda r: 1)]


def panna_type(p):
    u = len(set(p))
    return {3: "SP", 2: "DP", 1: "TP"}[u]


BASE_DOUBLE = sum(1 for r in VALID if r["oa"] == r["ca"]) / len(VALID)
BASE_TYPE = {side: Counter(panna_type(r[p]) for r in VALID)
             for side, p in (("open", "open"), ("close", "close"))}


def double_jodi(rows):
    k, n = sum(1 for r in rows if r["oa"] == r["ca"]), len(rows)
    e = n * BASE_DOUBLE
    z = (k - e) / math.sqrt(n * BASE_DOUBLE * (1 - BASE_DOUBLE))
    return k, n, z


def type_mix(rows, panna_key):
    n = len(rows)
    cnt = Counter(panna_type(r[panna_key]) for r in rows)
    base = BASE_TYPE["open" if panna_key == "open" else "close"]
    base_dp_tp = (base["DP"] + base["TP"]) / len(VALID)
    k = cnt["DP"] + cnt["TP"]
    e = n * base_dp_tp
    z = (k - e) / math.sqrt(n * base_dp_tp * (1 - base_dp_tp))
    return cnt, k, base_dp_tp, z


def era_split(rows, target_fn, side):
    out = []
    for label, sub in (("pre-2020", [r for r in rows
                                     if r["rdate"].year < 2020]),
                       ("2020+", [r for r in rows
                                  if r["rdate"].year >= 2020])):
        h = hit(sub, target_fn, side)
        out.append(f"{label} {h['rate']:.1%} (n={h['n']}, z {h['z']:+.1f})"
                   if h["n"] else f"{label} n=0")
    return " | ".join(out)


def report_slice(name, rows, dec_fixed=False, eras=False):
    print(f"\n== {name}: n={len(rows)} "
          f"({rows[0]['rdate']} .. {rows[-1]['rdate']})")
    for side, label in (("oa", "open"), ("ca", "close")):
        chi2, p, cells, cnt = ank_chi2(rows, side)
        top = ", ".join(f"{label} {d}: {o}/{len(rows)}={o/len(rows):.1%} "
                        f"(exp {MARG[side][d]:.1%}, z {z:+.2f})"
                        for _, z, d, o in cells[:3])
        print(f"  T1 {label} ank chi2={chi2:.1f} df=9 p={p:.3f}; top |z|: {top}")
    targets = SALIENT + (DEC_FIXED if dec_fixed else [])
    for tname, fn in targets:
        for side, label in (("oa", "open"), ("ca", "close")):
            h = hit(rows, fn, side)
            if h["n"] == 0:
                continue
            line = f"  T2 {label} ank=={tname}: {fmt(h)}"
            if abs(h["z"]) >= 1.5:
                lo, hi = wilson(h["k"], h["n"])
                line += f"  CI {lo:.1%}-{hi:.1%} (break-even {BREAK_EVEN:.2%})"
            print(line)
            if eras and abs(h["z"]) >= 1.5:
                print(f"       eras: {era_split(rows, fn, side)}")
    k, n, z = double_jodi(rows)
    print(f"  T3 double jodi: {rate_ci(k, n)} vs base {BASE_DOUBLE:.1%}, "
          f"z {z:+.2f}")
    if eras and abs(z) >= 1.5:
        for label, sub in (("pre-2020", [r for r in rows
                                         if r["rdate"].year < 2020]),
                           ("2020+", [r for r in rows
                                      if r["rdate"].year >= 2020])):
            kk, nn, zz = double_jodi(sub)
            print(f"       {label}: {kk}/{nn} = {kk/nn:.1%} (z {zz:+.1f})")
    for panna_key in ("open", "close"):
        cnt, k, base, z = type_mix(rows, panna_key)
        print(f"  T4 {panna_key} panna SP {cnt['SP']} DP {cnt['DP']} "
              f"TP {cnt['TP']}; DP+TP {rate_ci(k, len(rows))} "
              f"vs base {base:.1%}, z {z:+.2f}")


def dec31_jan1_history():
    print("\n== Dec 31 / Jan 1 draw history (reconstructed dates)")
    by_date = {}
    for r in ROWS:
        if not r.get("duplicate"):
            by_date[r["rdate"]] = r
    for month, day, years in ((12, 31, range(2012, 2027)),
                              (1, 1, range(2013, 2028))):
        print(f"  -- {day} {'Dec' if month == 12 else 'Jan'}:")
        ran = blank = absent = sunday = 0
        for y in years:
            d = datetime.date(y, month, day)
            wd = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][d.weekday()]
            r = by_date.get(d)
            if d > VALID[-1]["rdate"]:
                status = "future (pending)"
            elif r is None:
                status = "no row"
                absent += 1
                sunday += (wd == "Sun")
            elif r["valid"]:
                status = f"ran {r['open']}-{r['jodi']}-{r['close']}"
                ran += 1
            else:
                status = "blank row (no draw)"
                blank += 1
            print(f"     {d} {wd}: {status}")
        print(f"     totals in dataset: ran {ran}, blank {blank}, "
              f"absent {absent} (of which Sunday {sunday})")


def main():
    print(f"Valid draws: {len(VALID)} "
          f"({VALID[0]['rdate']} .. {VALID[-1]['rdate']}); "
          f"base double-jodi {BASE_DOUBLE:.2%}; break-even {BREAK_EVEN:.2%}")
    print("Base ank marginals open:  " + " ".join(
        f"{d}:{MARG['oa'][d]:.1%}" for d in range(10)))
    print("Base ank marginals close: " + " ".join(
        f"{d}:{MARG['ca'][d]:.1%}" for d in range(10)))
    for side in ("open", "close"):
        b = BASE_TYPE[side]
        print(f"Base {side} panna mix: SP {b['SP']/len(VALID):.1%} "
              f"DP {b['DP']/len(VALID):.1%} TP {b['TP']} "
              f"({b['TP']/len(VALID):.2%})")
    slices = build_slices()
    for name, rows in slices.items():
        report_slice(name, rows,
                     dec_fixed=name.startswith(("S3", "S5", "X3")),
                     eras=name.startswith(("S1", "S2", "S5")))
    # Exploratory follow-up (not predeclared): era split of the two
    # largest S5 T1 cells, open 7 (low) and open 5 (high).
    print("\n== Exploratory: S5 largest cells by era")
    for d in (7, 5):
        for label, sub in (("pre-2020", [r for r in slices["S5 Dec 25-31"]
                                         if r["rdate"].year < 2020]),
                           ("2020+", [r for r in slices["S5 Dec 25-31"]
                                      if r["rdate"].year >= 2020])):
            k = sum(1 for r in sub if r["oa"] == d)
            print(f"  S5 open {d} {label}: {k}/{len(sub)} = {k/len(sub):.1%} "
                  f"(exp {MARG['oa'][d]:.1%})")
    dec31_jan1_history()


if __name__ == "__main__":
    main()
