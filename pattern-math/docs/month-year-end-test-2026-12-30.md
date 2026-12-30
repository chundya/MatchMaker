# Month / year-end boundary test — 2026-12-30

Workstream B of the 2026-12-30 nightly grind. Thu 2026-12-31 is both
month-end and year-end, so this tests the exact boundary draws the
2026-12-29 calendar test did not cover (it covered weekday,
week-of-month, month-start/end 3-day windows, festivals, consensus).
Script: `pattern-math/month_year_end_test.py` (stdlib only, reuses the
date-repair loader from `calendar_effects_test.py`). Dataset: 4,138
valid draws, 2012-12-31..2026-12-30. Encodings were predeclared in
the script docstring before running. Model and logged Thursday picks
(open 2,1,9 / close 1,2,4) are unchanged by this test.

Slices: S1 last draw of month (n=166), S2 first draw of month
(n=166), S3 last draw of year (n=14), S4 first draw of year (n=14),
S5 Dec 25–31 (n=83), S6 Jan 1–7 (n=79); exact-date variants X1 last
calendar day (n=137), X2 day 1 (n=133), X3 Dec 31 (n=11), X4 Jan 1
(n=11). Dec 2012 (partial) and Dec 2026 (incomplete) excluded from
month slices; 2012 excluded from S4, 2026 from S3. Per slice: ank
distribution vs marginals (χ² df=9), salient-digit rates (day unit,
day tens, month%10, year unit, day digit-sum%10; fixed 3 and 1 on Dec
slices), double-jodi rate vs 10.2% base, panna type mix (DP+TP vs
~24–25% base). Era split pre-2020 vs 2020+ on the larger slices.
~150 overlapping tests, so the bar is |z| ≥ 3.5 plus era consistency,
same as 2026-12-29. Break-even single ank at 9.5x is 10.53%.

## Verdict

Null. No boundary effect justifies any adjustment for tomorrow or in
general. Every ank-distribution χ² is non-significant (smallest
p = 0.094, X4 open, n=11), no test reaches |z| = 3.5, and the
largest deviations sit in the smallest slices where one draw is
~7–9pp. Year-end slices (n=14, exact Dec 31 n=11) have Wilson CIs
roughly ±20pp wide; plainly, they cannot distinguish a real effect
from noise and nothing there clears break-even credibly.

## Findings

- **Month boundaries (n=166 each) are flat.** S1 χ² p = 0.92 open /
  0.70 close; S2 p = 0.86 / 0.96. Largest cells |z| ≤ 1.6. Exact-date
  variants X1/X2 likewise (p ≥ 0.62; largest cell X1 open 7 low,
  6/137 = 4.4%, z −2.14).
- **Date digits 3 and 1 are not suppressed or elevated at year-end.**
  S5 (Dec 25–31): ank==3 is 8.4% open / 7.2% close (exp 10.4/9.7%),
  ank==1 is 9.6% / 13.3% (exp 9.0/11.3%), all |z| ≤ 0.75. S3 and X3
  sit at expectation too (n=14/11, e.g. X3 open 3: 1/11, close 1:
  2/11). Year-unit digit is null on every Dec slice (|z| ≤ 0.36);
  on S6 it is high open (15.2%, z +1.54) and low close (2.5%,
  z −2.22) — opposite signs, read as noise.
- **Largest cells overall are small-n artefacts.** X4 open 3: 4/11 =
  36.4% (z +2.83); X3 open 5: 4/11 (z +2.81); S3 open 5: 4/14
  (z +2.22). S5 open 7 is 1/83 = 1.2% (exp 9.8%, z −2.64) and open 5
  is 15/83 = 18.1% (z +2.27); exploratory era split is consistent in
  sign (open 7: 0/42 pre-2020, 1/41 2020+; open 5: 19.0% / 17.1%),
  but these are the maxima of ~200 slice×digit cells, selected after
  the fact, and Dec 25–31 offers only ~6 draws a year to ever confirm
  prospectively. Noted, not adopted, not shadow-scored.
- **Close ank == month%10 on boundary days** is the only repeat
  signal: S1 25/166 = 15.1% (exp 10.2%, z +2.09, CI 10.4–21.3% —
  lower bound below break-even 10.53%), S2 also 25/166 = 15.1%
  (z +2.09), X2 15.0% (z +1.88), X1 13.1% (z +1.15). But S1 is
  era-unstable (11.9% pre-2020 → 18.3% 2020+) while S2 is stable
  (15.5% / 14.6%), the exact-date variants are weaker, and the
  all-days month-unit test on 2026-12-29 was null. Below bar; at 24
  boundary days a year prospective scoring would take years to
  resolve. Not adopted.
- **Double jodi:** at base everywhere it can be measured (S1 8.4%,
  S2 10.2%, S5 7.2%, S6 8.9% vs 10.2% base, all |z| ≤ 0.9). S3 0/14
  and X3 0/11 look low but CIs run to 21.5% and 25.9% — consistent
  with base.
- **Panna type mix:** DP+TP within |z| ≤ 1.1 of base on every slice
  except S6 open (27/79 = 34.2% vs 24.9%, z +1.90). Triple pannas:
  zero in all slices except one in S2 open; expected counts are
  ~0.1–0.3 per slice at the 0.15% base rate, so this says nothing
  beyond the known TP suppression.

## 31 Dec / 1 Jan draw history (for Thu 31 Dec, Fri 1 Jan)

- **31 Dec ran 11 of 14 years** in the dataset. Absent only 2017 and
  2023 (both Sundays, no draw by design) and Mon 2018-12-31, part of
  a missing week (no rows 31 Dec 2018–5 Jan 2019; next draw Mon
  7 Jan 2019). Every other Mon–Sat 31 Dec ran, including Thu
  2015-12-31 and Thu 2020-12-31. Expect a draw tomorrow.
- **1 Jan ran 11 of 14 years.** Absent 2017 and 2023 (Sundays) and
  Tue 2019-01-01 (same missing week). Every other Mon–Sat 1 Jan ran,
  including Thu 2026-01-01 (180-94-167). Expect a draw Fri
  2027-01-01.
- No blank rows on either date in any year; the only non-Sunday
  absence is the 2018/19 year-end week.
