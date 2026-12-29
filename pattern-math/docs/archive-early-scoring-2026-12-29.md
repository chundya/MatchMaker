# Guessing/loading archive — early scoring (2026-12-29)

Workstream 6 of the parallel programme approved 2026-12-29. Inventory and
first scoring of the prospective archive in `data/guessing_archive/`
(started 2026-12-25) against the pre-registered baselines in its README.
Scoring script: `archive_scoring.py` (aggregate counts only — it never prints
captured digits, and neither does this doc).

**Headline: 4 capture days is an inventory check, not a result.** Every
primary and secondary rate below has an exact 95% CI that comfortably includes
its coverage baseline. Nothing here supports any conclusion about least-bet /
popularity avoidance, in either direction, and nothing should change the model
or the logged picks. The pre-registered test needs 100+ days.

## Inventory

Capture days: Fri 2026-12-25, Sat 2026-12-26, Mon 2026-12-28, Tue 2026-12-29
(Sunday 27th correctly absent — no draw). 22 capture files + README +
MANIFEST.sha256. Results: 25/26/28 complete in `data/kalyan.csv`; Tue 29th
open known, close not yet in the dataset — open-side products scored for the
29th, close-side left pending (script flag `--pending-open 2026-12-29=679`).

| Source | Files | Present / blank-or-not-shown (of 4 days) |
|---|---|---|
| dpbossmatka.in (guessing) | 4 | golden 4-set 4/4, final ank 4/4, daily OTC open 4-set 2/4 (blank 25th, 28th), weekly lines 4/4 |
| www.dp-bosss.net (guessing) | 4 | daily OTC open 4-set 4/4, weekly OTC 4/4; **golden blank 4/4, final ank not shown 4/4** |
| dpbossx.net | 4 | **unreachable 4/4** (domain blocked by fetch policy; recorded each day, no substitute used) |
| sattamatkafixx loading | 8 (provisional + final × 4) | open ranked list 4/4 at both stages; close list only as a pre-open snapshot on 28th/29th ("waiting" before that) |
| social channels | 2 (28th, 29th only) | **0 capturable posts on either day** — no verifiable pre-open post with exact digits found for any named channel; nothing to score |

### Timestamps vs declaration

- Guessing captures 14:50 IST on 25/26/29th, 15:00 on 28th (10 min late vs
  the ~14:49 protocol; still well pre-open). Social checks 15:03 (28th),
  14:52 (29th). Loading provisional with the guessing capture; loading
  "final" 15:31 IST all four days.
- Kalyan open is 15:40 (loading site) / 15:45 (dp-bosss listing); the loading
  site freezes its open list at 15:37 and its close list at 17:37, close
  declaration 17:40/17:45. So every capture is genuinely pre-open, but the
  15:31 loading capture is **6 minutes before the site's own freeze** and the
  list still showed LIVE / "still changing" in all four final captures.
- Integrity: **MANIFEST.sha256 verifies 22/22**, covers every `.txt` capture,
  no unlisted or missing files. README itself is not hashed. Capture times
  are self-reported in-file (with page crawl times); corroboration is that
  each day's archive commit landed at 15:31 IST, before the open. Hashes
  prove the files are unchanged since hashing, not the capture time itself.

### Repetition (effective sample is smaller than 4 days)

- dp-bosss daily OTC open set: **1 distinct set across all 4 days** (the
  capture notes already flag it as identical each day) — its score below is
  one stale set scored four times, not four independent guesses.
- dpbossmatka golden set: 2 distinct sets / 4 days; final ank: 3 distinct / 4.
- dp-bosss weekly OTC sets contained a duplicated digit on 2/4 days, so their
  true coverage those days was 30%, not 40% (baselines below are adjusted
  per-set for distinct-digit count).
- Loading lists are complete 10-ank rankings every time (10 distinct anks,
  percentages descending, top = 100%). Provisional (~14:50) → final (15:31)
  movement: top-1 changed 4/4 days, top-3 set changed 3/4, bottom-1 changed
  3/4 — the meter moves materially inside the capture window, which is why
  the missing 15:37 freeze snapshot matters (below).

## Scoring definitions

Pre-registered (archive README): final ank vs 10%/session, golden/OTC 4-set
vs 40%/session, loading top-1 10% / top-3 30% / bottom-1 10%. Applied as:
golden and final ank scored against open and close separately, then pooled
(the session definition in `least-bet-popularity-research.md`); daily OTC is
explicitly an OPEN set, scored open-only; loading primary = final (15:31)
open capture. Weekly lines, jodi/panna sets, provisional loading and the
pre-open close-loading snapshot are **secondary/exploratory** — captured, but
not part of the primary pre-registration. Pooled sessions double-count the
same published digit against both sides of one day, so pooled n is not
independent trials. Baselines use distinct-digit coverage where a set
contains a duplicate.

## Primary scores (pre-registered)

Open n = 4 days, close n = 3 days (29th close pending).

| Product | Hits | Rate | Baseline | 95% CI (exact) |
|---|---|---|---|---|
| dp-bosss-net daily OTC open 4-set — open | 3/4 | 75% | 40% (exp. 1.6) | 19%–99% |
| dpbossmatka-in daily OTC open 4-set — open | 0/2 | 0% | 40% (exp. 0.8) | 0%–84% |
| dpbossmatka-in final ank — close | 0/3 | 0% | 10% (exp. 0.3) | 0%–71% |
| dpbossmatka-in final ank — open | 0/4 | 0% | 10% (exp. 0.4) | 0%–60% |
| dpbossmatka-in final ank — pooled sessions | 0/7 | 0% | 10% (exp. 0.7) | 0%–41% |
| dpbossmatka-in golden 4-set — close | 3/3 | 100% | 40% (exp. 1.2) | 29%–100% |
| dpbossmatka-in golden 4-set — open | 1/4 | 25% | 40% (exp. 1.6) | 1%–81% |
| dpbossmatka-in golden 4-set — pooled sessions | 4/7 | 57% | 40% (exp. 2.8) | 18%–90% |
| loading final open bottom-1 | 0/4 | 0% | 10% (exp. 0.4) | 0%–60% |
| loading final open top-1 | 0/4 | 0% | 10% (exp. 0.4) | 0%–60% |
| loading final open top-3 | 1/4 | 25% | 30% (exp. 1.2) | 1%–81% |

Reading: the eye-catching cells (golden close 3/3, dp-bosss OTC 3/4, final
ank 0/7) are exactly what tiny-n noise plus 11 primary rows produces, and
the dp-bosss row is one repeated set. Exploratory diagnostic: mean rank of
the actual open ank in the final loading list is 5.50 over 4 days — dead on
the 5.5 expected if rank is uninformative, and equally meaningless at n=4.

## Secondary scores (exploratory, not pre-registered)

| Product | Hits | Rate | Baseline | 95% CI (exact) |
|---|---|---|---|---|
| dp-bosss-net daily OTC jodi 4-set | 1/3 | 33% | 4% (exp. 0.1) | 1%–91% |
| dp-bosss-net daily OTC panna 4-set — open | 1/4 | 25% | 2% (exp. 0.1) | 1%–81% |
| dp-bosss-net weekly OTC 4-set — close | 1/3 | 33% | 33% (exp. 1.0) | 1%–91% |
| dp-bosss-net weekly OTC 4-set — open | 1/4 | 25% | 35% (exp. 1.4) | 1%–81% |
| dp-bosss-net weekly OTC 4-set — pooled sessions | 2/7 | 29% | 34% (exp. 2.4) | 4%–71% |
| dpbossmatka-in daily OTC jodi 4-set | 0/1 | 0% | 4% (exp. 0.0) | 0%–98% |
| dpbossmatka-in daily OTC panna 4-set — open | 0/2 | 0% | 2% (exp. 0.0) | 0%–84% |
| dpbossmatka-in weekly Kalyan ank 4-set — close | 1/3 | 33% | 40% (exp. 1.2) | 1%–91% |
| dpbossmatka-in weekly Kalyan ank 4-set — open | 3/4 | 75% | 40% (exp. 1.6) | 19%–99% |
| dpbossmatka-in weekly Kalyan ank 4-set — pooled sessions | 4/7 | 57% | 40% (exp. 2.8) | 18%–90% |
| dpbossmatka-in weekly Kalyan jodi 4-set | 1/3 | 33% | 4% (exp. 0.1) | 1%–91% |
| dpbossmatka-in weekly Kalyan panna 4-set — open | 1/4 | 25% | 2% (exp. 0.1) | 1%–81% |
| dpbossmatka-in weekly OTC 4-set — close | 0/3 | 0% | 40% (exp. 1.2) | 0%–71% |
| dpbossmatka-in weekly OTC 4-set — open | 2/4 | 50% | 40% (exp. 1.6) | 7%–93% |
| dpbossmatka-in weekly OTC 4-set — pooled sessions | 2/7 | 29% | 40% (exp. 2.8) | 4%–71% |
| loading close (pre-open snapshot only) bottom-1 | 0/1 | 0% | 10% (exp. 0.1) | 0%–98% |
| loading close (pre-open snapshot only) top-1 | 0/1 | 0% | 10% (exp. 0.1) | 0%–98% |
| loading close (pre-open snapshot only) top-3 | 0/1 | 0% | 30% (exp. 0.3) | 0%–98% |
| loading provisional open bottom-1 | 1/4 | 25% | 10% (exp. 0.4) | 1%–81% |
| loading provisional open top-1 | 0/4 | 0% | 10% (exp. 0.4) | 0%–60% |
| loading provisional open top-3 | 2/4 | 50% | 30% (exp. 1.2) | 7%–93% |

21 secondary rows at n≤4: several 1/3 and 1/4 cells against 2–4% baselines
are expected by multiplicity alone. No row is evidence of anything.

## Protocol gaps and recommended fixes

In priority order. Any change should be a **dated amendment to the archive
README, applied prospectively only** — never retro-fitted to days already
captured, and the pre-registered baselines themselves do not change.

1. **No final pre-close loading capture exists.** Close loading is only
   snapshotted incidentally before the open (scorable n=1 so far), hours
   before the site's 17:37 close freeze. If close-side loading is ever to be
   tested, add a pre-close capture (~17:31, ideally also at the 17:37
   freeze) Mon–Sat and pre-register which snapshot is primary before scoring
   any of it. This is the biggest gap: half the sessions currently have no
   loading data at the relevant time.
2. **"Final" open loading (15:31) is not the site's final list** (freeze
   15:37, list still LIVE, top-1 changed provisional→final on 4/4 days, so
   the last 6 minutes plausibly matter). Add a 15:37–15:38 snapshot while
   keeping 15:31 for continuity; pre-register prospectively which is the
   primary loading product; discard any snapshot timestamped after the open
   declaration.
3. **Effectively one guessing source for the primary products.** dpbossx.net
   unreachable 4/4 (policy block, not a transient failure) and dp-bosss
   golden/final blank 4/4, so golden + final ank rest on dpbossmatka.in
   alone. Decide explicitly: replace the dpbossx slot with another reachable
   publisher via dated amendment (keeping the unreachable records), or drop
   the slot. Also verify whether dp-bosss golden/final are truly blank or
   just not rendered in fetched text, and whether they publish later than
   14:50 — a second guessing snapshot ~15:20 would answer the late-
   publication question for all sources (matka daily OTC was blank 2/4 days
   at capture time; on both days it was present, a "passing" annotation was
   already shown pre-open — transcribed verbatim, all 4 digits scored;
   record the annotation as its own field going forward so the set
   definition stays unambiguous).
4. **Social channels: coverage log only.** Started 28th; 0 capturable posts
   in 2 days, based on search indexes (absence from search ≠ absence of a
   post). Keep recording checked/not-found, fix the channel list and the
   timestamp-verification criteria in the README amendment, and don't score
   anything until a channel actually produces verifiable pre-open digits.
5. **Write the scoring definitions into the README** (session = open/close
   separately for golden/final; daily OTC open-only; weekly/jodi/panna
   secondary; duplicate-digit coverage adjustment; repeated sets reported
   with distinct-set counts). They are currently implicit across the README,
   the research doc and this script — exactly the kind of ambiguity that
   becomes a post-hoc choice at day 100.
6. **Minor hygiene:** hash the README (and any amendment) into the manifest;
   log the reason when a capture drifts from protocol time (28th ran
   15:00/15:03); keep same-day commit+push as the external timestamp anchor.

## Sample-size reality check

At Mon–Sat cadence, 100 capture days ≈ 17 weeks from 2026-12-25. Even then:
pooled sessions n≈200 gives SE ≈2.1pp on a 10% product and ≈3.5pp on a 40%
product (per-session splits, n≈100: ≈3.0pp / ≈4.9pp), before discounting for
repeated sets and same-day pooling. That detects only large suppression.
Until then, early scorings like this one are inventory/protocol audits —
report them as such, don't peek-and-tweak products or baselines.

Reproduce: `python3 archive_scoring.py --pending-open 2026-12-29=679`
(drop the flag once the 29th close is in `kalyan.csv`).
