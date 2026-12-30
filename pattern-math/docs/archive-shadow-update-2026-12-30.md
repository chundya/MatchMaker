# Guessing/loading archive + close gap-4/8 shadow — update 2026-12-30

Workstream C of the nightly grind, 2026-12-30. Two updates, neither changes
the model or any logged pick (Thursday 2026-12-31 logged: open 2,1,9 /
close 1,2,4):

1. Archive scoring extended from 4 to 5 capture days
   (`docs/archive-early-scoring-2026-12-29.md` is the previous scoring).
2. First prospective score for the close gap-4/8 shadow candidate
   (scan-discovered 2026-12-29, `docs/sequence-memory-test-2026-12-29.md`
   §7; decision recorded that day: shadow-score prospectively, do not adopt).

Aggregate counts only for the archive — captured digits are never republished
here, per the archive protocol.

## 1. Archive: 5 capture days scored

Capture days: Fri 2026-12-25, Sat 2026-12-26, Mon 2026-12-28,
Tue 2026-12-29, Wed 2026-12-30 (Sunday absent, no draw). 28 capture files.
All five days now have complete results in `data/kalyan.csv` (through Wed
2026-12-30, 678-11-245), so no `--pending-open` flag is needed any more;
this scoring adds both the Tue 29th close (pending in yesterday's scoring)
and the full Wed 30th result. Script: `archive_scoring.py`, run as-is,
unchanged.

**Integrity: MANIFEST.sha256 verifies 28/28**, no unlisted `.txt` files,
none listed-but-missing. (README still unhashed, as before.)

**Headline unchanged: 5 days is still an inventory check, not a result.**
Every primary rate's exact 95% CI includes its pre-registered baseline.
Nothing here supports any conclusion about least-bet / popularity
avoidance in either direction; the pre-registered test needs 100+ days.

### Primary scores (pre-registered baselines)

Open n = 5 days, close n = 5 days (pooled sessions n = 10, not independent
trials — the same published digit is scored against both sides).

| Product | Hits | Rate | Baseline | 95% CI (exact) |
|---|---|---|---|---|
| dp-bosss-net daily OTC open 4-set — open | 3/5 | 60% | 40% (exp. 2.0) | 15%–95% |
| dpbossmatka-in daily OTC open 4-set — open | 0/2 | 0% | 40% (exp. 0.8) | 0%–84% |
| dpbossmatka-in final ank — open | 0/5 | 0% | 10% (exp. 0.5) | 0%–52% |
| dpbossmatka-in final ank — close | 0/5 | 0% | 10% (exp. 0.5) | 0%–52% |
| dpbossmatka-in final ank — pooled sessions | 0/10 | 0% | 10% (exp. 1.0) | 0%–31% |
| dpbossmatka-in golden 4-set — open | 2/5 | 40% | 40% (exp. 2.0) | 5%–85% |
| dpbossmatka-in golden 4-set — close | 4/5 | 80% | 40% (exp. 2.0) | 28%–99% |
| dpbossmatka-in golden 4-set — pooled sessions | 6/10 | 60% | 40% (exp. 4.0) | 26%–88% |
| loading final open top-1 | 1/5 | 20% | 10% (exp. 0.5) | 1%–72% |
| loading final open top-3 | 2/5 | 40% | 30% (exp. 1.5) | 5%–85% |
| loading final open bottom-1 | 0/5 | 0% | 10% (exp. 0.5) | 0%–52% |

Reading: the two cells that look extreme (golden close 4/5, final ank
0/10 pooled) are still well inside tiny-n noise across 11 primary rows,
and both rest on a single publisher (see gaps). Loading final-open mean
rank of the actual open ank is 4.60 over 5 days vs 5.5 if rank were
uninformative — exploratory, meaningless at n=5, and note the direction
(loaded anks landing slightly *more* often than baseline so far) is the
opposite of least-bet suppression, equally without significance.

### Secondary scores (exploratory, not pre-registered)

| Product | Hits | Rate | Baseline | 95% CI (exact) |
|---|---|---|---|---|
| dp-bosss-net daily OTC jodi 4-set | 1/5 | 20% | 4% (exp. 0.2) | 1%–72% |
| dp-bosss-net daily OTC panna 4-set — open | 1/5 | 20% | 2% (exp. 0.1) | 1%–72% |
| dp-bosss-net weekly OTC 4-set — open | 2/5 | 40% | 34% (exp. 1.7) | 5%–85% |
| dp-bosss-net weekly OTC 4-set — close | 2/5 | 40% | 34% (exp. 1.7) | 5%–85% |
| dp-bosss-net weekly OTC 4-set — pooled | 4/10 | 40% | 34% (exp. 3.4) | 12%–74% |
| dpbossmatka-in daily OTC jodi 4-set | 0/2 | 0% | 4% (exp. 0.1) | 0%–84% |
| dpbossmatka-in daily OTC panna 4-set — open | 0/3 | 0% | 2% (exp. 0.1) | 0%–71% |
| dpbossmatka-in weekly Kalyan ank 4-set — open | 4/5 | 80% | 40% (exp. 2.0) | 28%–99% |
| dpbossmatka-in weekly Kalyan ank 4-set — close | 2/5 | 40% | 40% (exp. 2.0) | 5%–85% |
| dpbossmatka-in weekly Kalyan ank 4-set — pooled | 6/10 | 60% | 40% (exp. 4.0) | 26%–88% |
| dpbossmatka-in weekly Kalyan jodi 4-set | 1/5 | 20% | 4% (exp. 0.2) | 1%–72% |
| dpbossmatka-in weekly Kalyan panna 4-set — open | 1/5 | 20% | 2% (exp. 0.1) | 1%–72% |
| dpbossmatka-in weekly OTC 4-set — open | 2/5 | 40% | 40% (exp. 2.0) | 5%–85% |
| dpbossmatka-in weekly OTC 4-set — close | 0/5 | 0% | 40% (exp. 2.0) | 0%–52% |
| dpbossmatka-in weekly OTC 4-set — pooled | 2/10 | 20% | 40% (exp. 4.0) | 3%–56% |
| loading provisional open top-1 | 0/5 | 0% | 10% (exp. 0.5) | 0%–52% |
| loading provisional open top-3 | 3/5 | 60% | 30% (exp. 1.5) | 15%–95% |
| loading provisional open bottom-1 | 1/5 | 20% | 10% (exp. 0.5) | 1%–72% |
| loading close (pre-open snapshot only) top-1 | 0/3 | 0% | 10% (exp. 0.3) | 0%–71% |
| loading close (pre-open snapshot only) top-3 | 2/3 | 67% | 30% (exp. 0.9) | 9%–99% |
| loading close (pre-open snapshot only) bottom-1 | 0/3 | 0% | 10% (exp. 0.3) | 0%–71% |

21 secondary rows at n≤5: multiplicity alone produces cells like these.
No row is evidence of anything.

### Inventory / protocol gaps (status after day 5)

- **dpbossx.net unreachable 5/5 days** (fetch-policy block, recorded each
  day, no substitute used) — unchanged, still needs an explicit decision
  (replace via dated README amendment or drop the slot).
- **dp-bosss golden + final ank blank/not-shown 5/5** — golden and final
  ank still rest on dpbossmatka.in alone.
- **Social channels: 0 capturable posts in 3 checked days** (28/29/30th);
  coverage log only, nothing scorable.
- **No final pre-close loading capture** — close loading exists only as
  the pre-open snapshot (now n=3, 28/29/30th), hours before the site's
  17:37 close freeze. Still the biggest gap; the "final" open capture at
  15:31 is still 6 minutes before the site's 15:37 open freeze, and the
  provisional→final list moved again on day 5 (over 5 days: top-1 changed
  5/5, top-3 set 3/5, bottom-1 4/5, full order 5/5).
- **Repetition:** dp-bosss daily OTC open set is still **1 distinct set
  across all 5 days** (one stale set scored five times, not five
  independent guesses — its 3/5 is that set's coverage of this week's
  opens). dpbossmatka golden 2 distinct sets / 5 days, final ank 3
  distinct / 5. dp-bosss weekly sets contained a duplicated digit on
  3/5 days (true coverage 30% those days; baselines adjusted per-set).
- **New key on 30th:** the dpbossmatka capture recorded a daily OTC
  *close* 4-set for the first time (1 present). `archive_scoring.py` does
  not score it — daily OTC is pre-registered as an OPEN set, open-only —
  and it should stay unscored unless a dated README amendment pre-registers
  it prospectively. (The same source's daily OTC open set remains present
  on only 2/5 days.)
- Capture times on the 30th were on protocol: guessing 14:50 IST, social
  14:52, loading provisional 14:50, loading final 15:31.

Reproduce: `python3 archive_scoring.py` (from `pattern-math/`).

## 2. Close gap-4/8 shadow candidate

Definition (as in `sequence_memory_test.py`): for the next draw, a close
ank is a shadow candidate if its most recent close appearance was exactly
4 or exactly 8 draws ago (0–2 anks per day). Historical return rate
11.68% (gap 4) / 11.67% (gap 8) vs ~10.0% expected; candidate tilt
x1.10 was **not adopted** — shadow-scored prospectively only.

**Shadow start, defined here:** the candidate was discovered on
2026-12-29 from data through 2026-12-28, and the shadow decision was
recorded that day. Tue 2026-12-29 itself is excluded from the shadow
record (discovery day; the candidate was not pre-logged before that
draw). **Wed 2026-12-30 is shadow day 1** — the first full draw after
the decision.

Recent close anks (for the gap arithmetic): …22 Dec 2, 23 Dec 3,
24 Dec 0, 25 Dec 2, 26 Dec 4, 28 Dec 6, 29 Dec 3, 30 Dec 1.

| Shadow day | Gap-4 ank | Gap-8 ank | Candidate set | Actual close | Hit? |
|---|---|---|---|---|---|
| Wed 2026-12-30 | 2 (last close 25 Dec) | — (ank 8 draws ago was 2, but it reappeared 25 Dec, so its gap was 4) | {2} | 1 | No |
| Thu 2026-12-31 (pending) | 4 (last close 26 Dec) | — (ank 8 draws ago was 2, last seen 25 Dec, gap 5) | {4} | — | — |

**Prospective record so far: 0 hits in 1 shadow day** (1 candidate ank,
coverage baseline 10%, expected hits 0.1; claimed rate ~11.7% would
expect 0.12). One day carries no information either way — this is a
ledger entry, not a verdict. For reference, the shadow ank on day 1 (2)
was already inside that day's logged close top-3 (1,2,4), so even an
adopted x1.10 tilt would not have changed Wednesday's picks.

**Thursday 2026-12-31: the shadow candidate points to close ank 4 only**
(gap exactly 4; no ank sits at gap exactly 8). **4 is already inside the
logged close 1,2,4** (as the third pick), so the shadow candidate and
the unchanged model agree on Thursday's close set membership — the tilt,
had it been adopted, would at most have reordered within the top-3, not
changed it. No change to the logged picks; shadow scoring continues
prospectively until there are enough days (order of 100+ candidate-days)
to judge the ~11.7% claim against the 10% baseline and the ~10.5%
break-even at 9.5x.
