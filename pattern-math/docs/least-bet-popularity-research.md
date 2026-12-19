# Kalyan Satta Matka — least-bet / popularity-avoidance hypothesis

**Date:** 19 Dec 2026 · Public pages only · No betting tips or predictions for any upcoming draw.
**Baselines (fair random):** single ank 10%, top-3 ank set 30%, exact jodi 1%, 4-ank set 40% in one session / 64% in at least one of open+close, 8-jodi set 8%.

## Summary

1. **The least-bet mechanism is not folklore only — it is a formal prosecution allegation, but it is not a proven finding.** In *Zakir Abdul Mirajkar v. State of Maharashtra* (Supreme Court of India, 24 Aug 2022), the prosecution alleged Mumbai Matka organisers, instead of a random draw, "identify the number on which the least bets are placed and declare that to be the winning digit" to minimise payout, with bookies forwarding risk upstream when heavily bet. The judgment decided MCOCA procedure (who can record confessions, invocation of organised-crime law), **not** whether the allegation was true. No later conviction/acquittal on that specific mechanism was found in public search. Grade: **B (credible allegation in court record) for at least one Mumbai Matka operation circa 2019; not evidence about today's Kalyan declarer specifically.**
2. **There is no audited random process for Kalyan that any public source could identify, and no identified declarer.** Historically the number came from an external source (New York cotton rates), then a pot/cards reportedly opened in front of patrons (Ratan Khatri era). Today result sites merely republish a declared line; who declares Kalyan, and from what book, is not publicly documented. That opacity makes avoidance *possible*; it does not make it *demonstrated*.
3. **Your three hints are each ≈2.5σ — exactly the size multiple testing manufactures.** With n=4,142: close ank = date digit-sum 8.79% vs 10% (SE≈0.47pp, z≈−2.6); Monday open ank 1 at 7.15% (n≈690 Mondays, SE≈1.14pp, z≈−2.5); close ank 1 overall 11.23% (z≈+2.6). If dozens of proxies × open/close × weekdays were scanned, max |z|≈2.5–3 is expected under fair randomness. Treat all three as exploratory until replicated on untouched data (other bazars, future draws, or a pre-registered pooled test).
4. **The cleanest testable proxies are pooled, not weekday-sliced:** (i) ank = weekday planet number, pooled Mon–Sat; (ii) ank = date digital-root, pooled; (iii) constant lucky digits 7/9/1 vs 0/4/8; (iv) prospectively archived published guessing sets and loading meters, scored against coverage baselines. Festival and single-weekday tests are chronically underpowered.
5. **"Loading ank" meters exist but are currently unusable as evidence:** the one prominent implementation found claims to show relative play % per ank, finalised 3 minutes before declaration, but gives no data source/methodology, keeps only a ~1-week top-3 chart, and showed implausible values (many exact 0% on the close side well before close) when checked live. Archive it prospectively if you want to test it; do not trust its provenance.
6. **Even if avoidance is real at the hinted size, it probably does not clear the payout hurdle.** Single ank commonly pays 9–9.5× gross, so break-even needs a >11.1% (at 9×) or >10.53% (at 9.5×) hit rate. A popular digit suppressed from 10% to 8.8% only lifts the average other digit to ≈10.13%. You would need to identify a *concentrated* least-bet digit, not merely avoid a popular one — and if many bettors do that, the digit stops being least-bet (self-defeating equilibrium).

---

## 1. Operator book-visibility: evidence graded

### 1.1 Documented / court record

| Claim | Source, date | Grade |
|---|---|---|
| Mumbai Matka organisers allegedly declared the least-bet number to minimise payout; a bookie allegedly forwarded money/risk upstream if he could not pay if his most-bet number won; risk passed up a chain to the main organisers | Supreme Court, *Zakir Abdul Mirajkar v. State of Maharashtra*, 24 Aug 2022, summarising prosecution case from a 2019 Kolhapur raid/FIR. Judgment is about MCOCA, not a trial finding on rigging | **B** — allegation in a court record; mechanism explicitly described; unproven in that judgment |
| Matka began as bets on NY Cotton Exchange open/close rates relayed to Bombay; when that stopped (1961), Kalyanji Bhagat (Worli, 1962) and Ratan Khatri (1964) substituted pot/card draws | Wikipedia "Matka gambling" and histories it cites; Indian Express / Times of India Khatri obituaries, May 2020 | **A−** for broad history |
| Khatri drew three cards twice daily (9pm open, midnight close), reportedly let patrons open the cards, and had a reputation for honesty; retired 1990s, died 9 May 2020 | Times of India, 10 May 2020; Indian Express, May 2020 | **B+** journalistic, partly self-reported by Khatri |
| Online money games and their advertising are banned in India under the Promotion and Regulation of Online Gaming Act, 2025, in force 1 May 2026; matka is illegal in most states under older gambling laws | Legal500 analysis of PROG Act/Rules 2026; Gazette 22 Aug 2025 | **A** for law as stated; not legal advice |

Key URLs: https://indian-supreme-court-judgments.s3.ap-south-1.amazonaws.com/data/pdf/year=2022/english/2022_9_150_206_EN.pdf · https://voxjuris.org/judgment/2022-insc-855/zakir-abdul-mirajkar-v-the-state-of-maharashtra-and-ors · https://timesofindia.indiatimes.com/city/mumbai/matka-king-ratan-khatri-dies-in-mumbai/articleshow/75660878.cms · https://indianexpress.com/article/cities/mumbai/mumbai-ratan-khatri-the-matka-king-dies-at-88-6405531/ · https://en.wikipedia.org/wiki/Matka_gambling · https://www.legal500.com/intelligence/india/media-telecoms-it-entertainment/the-promotion-and-regulation-of-online-gaming-act-2025-and-the-promotion-and-regulation-of-online-gaming-rules-2026

### 1.2 Journalistic / secondary reporting

- Result/guessing sites and 2026 explainers uniformly describe: no regulator, no licence, no independent audit, result declared by an unnamed operator, bets collected through khaiwals/agents who take commission and forward/hedge risky bets to bigger bookies or the market. These are **low-grade SEO-era sources** (many appear machine-generated and mutually copying); use them for structure vocabulary, not as proof of rigging. E.g. https://sattamatka.website/content/how-matka-works (market/bookmaker/player; bookie commission 5–10%, hedges risky bets upward), https://hudr.net/article/satta-result-h2itfs (asserts operator can see where money is stacked — assertion, no sourcing).
- No credible journalistic investigation was found that documents, with records or named insiders, the *current Kalyan* declarer seeing an aggregated book before declaring. Searches for who declares Kalyan today returned only result-republishing sites with inconsistent declaration times (3:40/3:45/4:00/4:35pm open across sites) — itself a sign there is no public official source.

### 1.3 Folklore / assertion (do not cite as evidence)

- "The operator always cuts the loaded number", "fix/final ank leak", paid Telegram "sure shot" numbers, and conversely "the draw is pure RNG" claims on result sites. None found with methodology, data, or audit.
- Claims of "audited cryptographic RNG" on some app sites: no auditor named, no certificate found. Grade **F** until documented.

### 1.4 Structural points that matter for test design

1. **Fixed-odds, uniform rates.** Published rate cards commonly list single ank ≈9.5×, jodi ≈90–95×, same for every digit (e.g. https://7xboss.com/rules ; https://sattamatka.so/page/playing-information — low-grade but consistent). Unlike a legal bookmaker, the operator does **not** shade price by digit, so if liability is managed at all, the valves are: declare an unloaded number, cap/refuse bets, cut rates locally, or hedge upstream. Rate-cutting on loaded digits, if ever documented, would be direct evidence of book visibility — none was found publicly.
2. **The declarer's book ≠ the public's book.** If khaiwals retain some risk and forward only excess, the declarer sees the *forwarded* book. A digit popular with retail punters but retained locally may not be loaded at the top. Popularity proxies are therefore noisy measures of declarer liability — expect attenuated effects.
3. **Liability is across bet types.** The operator must declare a *panna*, not just an ank. Total liability of an ank = single bets + jodi bets (for close: jodis with the already-declared open digit) + panna/sangam bets on its 22 pannas. The least-*single*-bet digit need not be least-liability overall. Close-side choice is more constrained/informative than open-side because jodi liability crystallises once open is known and close betting continues after open declaration.
4. **Credibility constraint.** A deterministic least-bet rule would be statistically glaring within months (popular digits almost never appearing) and would drive punters away. A rational operator who rigs would *tilt* — e.g. P(ank) ∝ exp(−λ·liability share) — or rig only when liability is extreme. Expect small effects (≤1–2pp), which drives the power calculations in §6.
5. **Panna-type diagnostic.** If three digits are drawn i.i.d. and sorted, panna types should be SP 72% / DP 27% / TP 1% (720/270/10 ordered triples). If a panna is chosen uniformly from the 220 valid pannas, SP 54.5% / DP 40.9% / TP 4.5%. Ank and jodi baselines are 10%/1% under both. Checking SP/DP/TP mix in your 4,142 draws is a cheap, powerful fingerprint of the generation process — and of whether a human/algorithm picks a "plausible-looking" panna after choosing an ank.

---

## 2. Popularity proxies: table with exact encodings

Conventions: `dr(n)` = digital root ((n−1) mod 9)+1, range 1–9 (moolank style, never 0). `mod10(n)` range 0–9. Pre-register **one** primary encoding per proxy; the others are secondary and count toward multiple-testing correction. "Popular set" = digits predicted to be *over-bet*, hence under avoidance to hit **below** baseline.

| # | Proxy | Exact encoding (programmer-ready) | Popular set / prediction | Source for association |
|---|---|---|---|---|
| P1 | Date digital root (moolank of the day) | `pop = dr(day_of_month)`; test open ank==pop, close ank==pop separately, each vs 10% | That digit suppressed | Moolank = birth-day reduced to 1–9 is standard Indian numerology (vedgrid, TOI numerology pieces) |
| P2 | Date mod-10 variants (secondary) | `pop = day mod 10`; `pop = (tens+units) mod 10` — note these differ from P1 (e.g. 19th: dr=1, mod10=9, digit-sum-mod10=0). **Your 8.79% hint must state which one it used** | Suppressed | Calendar salience; lottery birthday effect (below) |
| P3 | Full-date bhagyank | `pop = dr(DDMMYYYY digits sum)` | Suppressed | Bhagyank = full birth date reduced (same sources as P1) |
| P4 | Weekday planet number (pooled) | Mon=2 (Moon), Tue=9 (Mars), Wed=5 (Mercury), Thu=3 (Jupiter), Fri=6 (Venus), Sat=8 (Saturn), Sun=1 (Sun). `pop = planet[weekday]`, pooled Mon–Sat, vs 10% | Suppressed | Vedic numerology planet–number–weekday table: 1 Sun, 2 Moon, 3 Jupiter, 4 Rahu, 5 Mercury, 6 Venus, 7 Ketu, 8 Saturn, 9 Mars (https://vedgrid.com/numerology/learn/vedic-numerology-nine-grahas ; https://blueregan.com/blog/navagraha-numbers-1-to-9-planets) |
| P5 | Weekday deity number (pooled, ambiguous) | Mon Shiva ∈ {1,2}, Tue Hanuman=9, Wed Ganesha ∈ {5,7}, Thu Vishnu/Guru=3, Fri Lakshmi=6, Sat Shani=8 and/or Hanuman=9. **Must pick one mapping in advance**; Shiva=1 (one TOI piece: "Lord Shiva represents Number 1") vs Shiva=2 (tables listing "2 — Shiv Ji — Monday") is exactly the ambiguity that data-mines a Monday-ank-1 result | Suppressed | Weekday deity scheme Mon Shiva, Tue Hanuman, Wed Ganesha, Thu Vishnu, Fri Lakshmi/Devi, Sat Shani+Hanuman, Sun Surya (https://www.temple-guide.com/guides/deity-days-temple-week/ ; https://goodera.in/journal/which-god-worship-which-day/) |
| P6 | Constant lucky digits | Popular {7,9,1}; predicted-unpopular {0,4,8} (0 has no planet/moolank; 4=Rahu, 8=Saturn/Shani feared). Test pooled hit rate of {7,9,1} vs 30%, and {0,4,8} vs 30% | Lucky suppressed, unlucky elevated | 7 most over-picked in Western lotteries; India vehicle fancy-number demand for 1, 7, 9, 9999, 7777 (Deccan Chronicle 2018, https://www.deccanchronicle.com/amp/nation/current-affairs/180818/vehicle-buyers-faith-in-numerology-fills-rto-coffers.html) |
| P7 | Birthday/moolank aggregate | If punters bet own moolank, digit weights ∝ days in month with that root: 1,2,3,4 → 4/31 each; 5,6,7,8,9 → 3/31; 0 → 0. Test correlation of ank frequency with weight; note this predicts ank 1 *suppressed* under avoidance — opposite to your close-ank-1 = 11.23% hint | 1–4 suppressed, 0 elevated | Arithmetic + moolank sources; lottery conscious-selection literature |
| P8 | Date as jodi | `pop_jodi = DD` (01–31) and secondary `MM`, `DDMM` fragments; test exact jodi == DD vs 1%; pooled: jodi ∈ 01–31 vs fair 31% | Date jodis suppressed | Birthday-number effect: numbers ≤31 overplayed (Cook & Clotfelter 1993; Farrell et al. 2000; J. Gambling Studies 2024) |
| P9 | Repeated / red jodis | Doubles {00,11,…,99} fair 10%; red jodis (doubles + cut pairs 05,16,27,38,49 and reverses) fair 20%. Test observed share | Suppressed if over-bet | Red-jodi set is standard matka chart convention (https://sattamatka.website/content/learn-matka); repeated vehicle numbers 7777/9999/1111 command premiums |
| P10 | Auspicious constants as panna/jodi | 786 (panna ank 3; jodis 78/86), 108 (ank 9), 143 (ank 8; jodis 14/43; "I love you" pager code, also a matka search keyword), 8055 ("BOSS"), 786/108/7/9 listed as lucky vehicle numbers | Those pannas/jodis suppressed vs SP/DP-adjusted baseline | Spinny 0786 plate guide (786 = auspicious in Islam); 108 sacred (mala beads, Diwali diyas — TOI); 143 code (Wikipedia "143 (number)") |
| P11 | Festival tithi | For a pre-listed festival set, `pop = tithi_number mod 10` (Amavasya=0/15→, Purnima=15) or `dr(tithi)`: Dhanteras Trayodashi 13, Diwali Amavasya, Janmashtami Ashtami 8, Ram Navami 9, Ganesh Chaturthi 4, Maha Shivaratri Chaturdashi 14, Durga Ashtami 8 / Maha Navami 9, Raksha Bandhan Purnima 15. Pool all festival days into **one** test | Suppressed on festival days | Festival–tithi mapping (https://truenodeastro.com/hindu-festivals ; Drik Panchang-derived calendars). Regional date variation ±1 day is a measurement-error source — fix one calendar (e.g. Delhi Smarta) in advance |
| P12 | Festival deity number | Diwali→Lakshmi 6, Shivaratri→Shiva {1,2}, Janmashtami→Krishna/Vishnu 3, Ganesh Chaturthi→Ganesha {5,7}, Navratri→Devi 6/9. Secondary to P11 | Suppressed | Weekday-deity sources + P4/P5 |
| P13 | National/auspicious dates | Jodis 15 (15 Aug), 26 (26 Jan), 02 (2 Oct); ank = dr(day) already in P1 | Suppressed | Calendar salience (analogy, weaker source) |
| P14 | Published guessing sets | See §3 | Hit **below** coverage baseline | DP Boss-style pages |
| P15 | Loading meter | See §4 | Top-loaded hit below 10%/30%; bottom-loaded above | Loading site |
| — | Vehicle/phone last digits, birthdays of family, dream numbers | **Not encodable** from public data in aggregate; do not proxy with invented weights | — | — |

**Caveat on all of P1–P13:** sources establish that these associations *exist culturally*, not that matka punters bet them in measurable volume. That link is the hypothesis, not a premise. The lottery literature (§5) is the evidence that date/lucky salience really does move number choice in a comparable game.

---

## 3. Published guessing sets as popularity proxy

**What exists.** "DP Boss" is not one site but a brand shared by dozens of unofficial result/guessing sites (explainer: https://sites.google.com/view/dpboss-matka-guide). Typical daily products, seen live/indexed 19 Dec 2026:

- **Golden ank:** a 4-digit set for the day (all markets or per market).
- **Final ank:** one digit per market per day.
- **Free guessing / open-to-close (OTC):** typically 4 anks, 8 jodis, 4 pannas per market, updated daily, with "PASS" marking after results (e.g. https://dpbossmatka.in/ , https://www.dp-bosss.net/).
- **Weekly charts:** weekly patti/jodi/ank lines (Mon–Sat grid) published in advance for the week.
- **Telegram/WhatsApp tips:** channels from ~600 to ~42,000 subscribers in directories/registers checked (e.g. tgregister entries measured Dec 2026: 25,376; 10,832; 3,960; 1,145 subscribers). Subscriber counts are not bettor counts and many channels are clones/forwarders.

**Reach.** Third-party traffic estimates suggest very large audiences for the biggest DP Boss domain (SEMrush: dpboss.boston ≈18.31M visits in May 2026, ~98% India — an estimate, not audited analytics; https://www.semrush.com/website/dpboss.boston/overview). News18 ran DP Boss guessing/result live-blogs as early as Jan 2023 (https://www.news18.com/news/india/what-is-dpboss-check-guessing-and-winning-numbers-for-january-11-satta-matka-games-6804121.html), so the format is at least years old and mainstream-visible. It is plausible these sets concentrate some betting; the *share* of Kalyan book they move is unknown.

**Has anyone archived and scored them?** No credible study found. Sites self-report "passing" records, which are coverage illusions: a 4-digit golden set hits open-or-close ≈64% of days by chance, and OTC sets across many markets guarantee daily "passes" somewhere. Honest scoring requires fixing in advance: one publisher, one market, one product, session definition (open? close? either?), and counting all days including misses.

**Coverage baselines for scoring (avoidance predicts *below* baseline):**

| Product | Baseline |
|---|---|
| Final ank (1 digit, 1 session) | 10% |
| Final ank, "either open or close" | 19% |
| Golden/OTC 4-ank set, 1 session | 40% |
| Golden/OTC 4-ank set, either session | 64% |
| OTC 8-jodi set | 8% |
| OTC 4-panna set | SP panna 0.6% each / DP 0.3% / TP 0.1% under i.i.d. digits; 1/220≈0.45% each under uniform-220. State which |
| Weekly line (digit per weekday) | 10% per day |

**Feasibility of archiving.** Technically easy: pages are public, server-rendered or simple HTML, updated on a schedule. Capture **before** declaration (e.g. 09:00 IST for golden/final/OTC, plus a pre-open capture), store raw HTML + parsed sets + UTC timestamp + SHA-256 hash, in append-only storage. Capture 2–3 independent publishers to measure consensus/overlap (if publishers copy each other, effective popularity signal is the consensus set). Expect domain churn, blocking, and post-result edits — the hash/timestamp chain is what makes the archive evidentiary. Wayback Machine captures exist for some domains but are too sparse/irregular for daily guessing sets; do not rely on them.

**Legality (not legal advice — get Indian counsel before operating this).** Risks to assess: (i) PROG Act 2025 bans *advertising/promoting* online money games — private research archiving without republication or referral links is a different act from promotion, but publishing the sets daily could be characterised as promotion; (ii) some state gambling laws have historically penalised printing/publishing matka digits — applicability to a research archive needs advice; (iii) site terms/robots.txt and copyright in text/layout (bare numbers/facts are weaker copyright subject-matter, but do not republish pages wholesale); (iv) do not circumvent blocks, log in, pay, or join private/paid groups (also your own constraint). Safest posture: private archive, minimal extracts, no tips republication, publish only aggregate statistics.

---

## 4. "Loading ank" / digit-load meters

**What was found.** One prominent implementation: https://sattamatkafixx.com/kalyan-loading (**verified live 19 Dec 2026, ~15:45 IST**) and its all-markets page https://sattamatkafixx.com/matka-loading . Claims:

- For each market/session, a ranked list of all 10 anks with a percentage; most-loaded = 100%, others relative to it ("an ank at 50% has half of that [play]").
- Lists update live and are "final 3 minutes before" declaration time, then fixed.
- A chart keeps the **top-3** loaded anks (open and close) beside the result, but only about the last week was visible (11–19 Dec 2026 for Kalyan).
- FAQ: "Does the Kalyan loading ank come in the result? Sometimes it does, often it does not — the result does not follow the loading. Loading only shows where the play is. It is not a fix number and not a guess." So the site itself claims **no directional prediction** — neither "high load hits" nor "high load is cut".
- **No methodology**: no statement of whose bets, what sample, what aggregation, or how a result site (which says it runs no game and takes no money) would observe the book. That provenance gap is fatal for evidence purposes: a genuine book-wide load meter would require the declarer's or a major khaiwal network's data.
- **Implausibility check:** when viewed live, the close-side list well before close showed several anks at exactly 0% while the open side showed a smooth 50–100% spread. A real aggregated close book (which includes jodi bets placed all day) having literally zero play on half the digits is implausible; the pattern looks modelled/generated (e.g. seeded from guessing sets or a decay curve) rather than measured. This is an inference from one live view, flagged as such.
- Social-media "Kalyan Loading 3-8-7-2"-style tip cards also circulate (Threads/Facebook posts, Dec 2026), using "loading" to mean a recommended 4-ank set — a different, purely promotional usage. Do not conflate the two.

**Historical snapshots:** none found beyond the site's own ~1-week top-3 chart. No third-party archive of loading percentages was found.

**How to test it anyway (prospectively):** archive the final pre-declaration list daily (timestamped, hashed). Pre-register: top-1 hit rate vs 10%, top-3 vs 30%, bottom-1 vs 10%, and rank correlation between load% and hit indicator. Avoidance predicts top-loaded **below** baseline. Also test whether load% is predictable from that morning's guessing sets/date/weekday proxies — if the meter is generated from public guessing, it adds no independent information. Minimum useful run: ~1 year (≈300 sessions) detects only large effects (top-1 at 5% vs 10%); ~3 years for a 2–3pp effect. See power table.

---

## 5. Analogous evidence: what transfers, what does not

**Lottery number popularity (transfers: salience moves choice; does not transfer: effect on win probability).** Decades of research on "conscious selection": players over-pick birthdays/anniversaries (numbers ≤31), lucky 7 (and 11 in Dutch data), and under-pick high numbers. Cook & Clotfelter (1993) and Farrell, Hartley, Lanot & Walker (2000) inferred popularity from winner counts; Wang et al. (2016), with 5.1M Dutch Lotto combinations, found 7 and 11 most chosen and own birth-day included 21.0% vs 13.3% chance; a 2024 *Journal of Gambling Studies* paper documents the birthday-number effect in Belgian lotto. In a pari-mutuel lottery this changes only **prize sharing**, not win probability, because the draw is independent and audited. In matka the payout is fixed-odds (no sharing) but the declarer is unaudited — so popularity could in principle change **win probability itself**, which is precisely the hypothesis. The lottery literature supports the *input* (crowded numbers exist) and is silent on the *mechanism* (operator avoidance). Sources: https://research.dial.uclouvain.be/bitstreams/d8e07524-3750-4df9-a69d-9f86de33d10c/download · https://www.outnumber.com.au/blog/the-psychology-behind-lottery-number-selection (secondary summary of Wang/Cox/Polin/Farrell).

**Pari-mutuel vs fixed-odds incentives.** In pari-mutuel pools the operator takes a takeout and bears no outcome risk — no incentive to avoid popular outcomes. In fixed-odds, the book bears outcome risk. Matka is fixed-odds with the twist that the book (or its upstream) also declares the outcome. That combination — counterparty + declarer + no audit — is what creates the avoidance incentive. It has no clean legal-market analogue. (https://betacr.eu/reading-odds/pari-mutuel-vs-fixed-odds-payouts/)

**Bookmaker shading.** Legal bookmakers manage popular-side liability by shading *price* (favourite–longshot bias, home-team bias), limiting stakes, and hedging — they cannot shade the *result*. Studies also show books do not simply balance both sides; they take positions (Levitt 2004; Hegarty & Whelan, *Oxford Economic Papers*, https://academic.oup.com/oep/article/78/1/90/8244336?searchresult=1). Transfer: liability management is normal bookmaking. Non-transfer: in legal markets the outcome is exogenous; any matka avoidance would be outcome manipulation, a categorically different act.

**US numbers racket / policy (closest historical analogue).** Illegal numbers operators faced exactly the trust problem: if the banker picks the number, punters assume the least-bet number wins. The industry's solution was an **external, published, verifiable number source** — New York Clearing House figures, later racetrack handle/payouts printed in newspapers. Manipulation then required manipulating the external figure (e.g. betting to move the handle), which was documented as possible in Boston. Matka's own history rhymes: cotton rates (external) → pot/cards in front of patrons (visible) → opaque declaration (neither). The direction of travel is away from verifiability. (https://en.wikipedia.org/wiki/Numbers_racket)

**Audited-draw contrast.** State lotteries in India (e.g. Kerala, under the Lotteries (Regulation) Act 1998) use mechanical draws, judge panels, gazette publication. Whatever their flaws, the process is designed so the operator cannot condition the result on the book. Kalyan has no equivalent public safeguard that could be found.

---

## 6. Pre-registerable test plan (ranked)

### 6.1 Design rules (apply to all)

1. **Freeze proxies before touching outcomes.** One primary encoding per proxy (table §2), one session definition, one direction (popular hits *below* baseline). Publish/hash the plan with a timestamp.
2. **Historical Kalyan data is now exploratory** (you have already seen its hints). Confirmatory data = (a) future draws, (b) other bazars' histories *if* not yet scanned (Main Bazar, Milan, Rajdhani — but note different declarers/books; treat bazar as a stratum, cluster by date), (c) prospectively archived guessing/loading.
3. **Pool, don't slice.** Weekday-planet pooled (P4) has ~6× the n of Monday-only. Festival test pooled across festivals. Open and close are separate families (2 tests), not 12 weekday×session cells.
4. **Correct for multiplicity** across the primary family (Holm or Benjamini–Hochberg), and report all tests run, including nulls.
5. **Effect-size first, p-value second.** Report hit rate with 95% CI vs baseline and vs break-even (10.53% at 9.5×, 11.11% at 9×). A statistically significant 10.2% least-bet digit is still a losing bet.
6. **Era splits pre-declared** (e.g. by year) to check operator/regime change; do not hunt for the "good era" post hoc. Chart data quality: cross-check two chart sources, flag corrections/missing days, exclude Sundays/holidays by rule not by outcome.
7. **Negative controls:** proxies that should *not* work if the mechanism is book-avoidance (e.g. tomorrow's date digit, yesterday's weekday planet, a random digit assigned per date by hash). If controls "work" as often as real proxies, you are measuring noise/mining.

### 6.2 Ranked tests

| Rank | Test | Data | Baseline | Why ranked here |
|---|---|---|---|---|
| 1 | **Prospective guessing-set avoidance:** final ank (Kalyan) hit rate; golden 4-set hit rate, open and close separately | Archived daily ≥1yr, ideally 2–3 publishers + consensus | 10% / 40% | Only proxy that plausibly *causes* concentrated betting that day; clean timestamps; no mining if pre-registered |
| 2 | **Prospective loading avoidance:** top-1 / top-3 / bottom-1 hit rates | Archived final lists daily | 10% / 30% / 10% | Direct claim about the book; but provenance dubious — also test load vs guessing-set overlap |
| 3 | **Weekday planet pooled (P4)**, open and close | Other bazars' history + future Kalyan | 10% | Single pooled test, culturally crisp encoding, no ambiguity |
| 4 | **Date digital root pooled (P1)**, open and close | Same | 10% | Directly follows your hint but on untouched data; fix dr vs mod10 in advance |
| 5 | **Constant lucky vs unlucky (P6/P7):** {7,9,1} and {0,4,8} shares; moolank-weight correlation | Same | 30% / 30% | Tests level differences; note close-ank-1 hint already points against P7 |
| 6 | **Panna-type mix** SP/DP/TP; digit composition of pannas | Existing panel charts | 72/27/1 (i.i.d.) vs 54.5/40.9/4.5 (uniform-220) | Generation-process fingerprint; huge power; informs whether ank is chosen then panna dressed |
| 7 | **Red/double jodi share (P9); date-jodi share (P8)** | Jodi charts | 20% / 10% / 31% | Jodi liability is where close-side avoidance should bite hardest |
| 8 | **Festival tithi pooled (P11)** | History + fixed festival calendar | 10% | Low n (~15–25 festival days/yr/bazar); needs many bazars/years; exploratory only |

### 6.3 Power / expected effect sizes

Approximate sessions needed (one test, α=0.05 two-sided, 80% power) to detect a suppressed popular digit:

| True hit rate | vs 10% baseline | Sessions needed | Kalyan time (6/wk, 1 session type) |
|---|---|---|---|
| 8.0% | −2.0pp | ≈1,800 | ≈5.8 years |
| 8.8% (your date hint) | −1.2pp | ≈4,900 | ≈15.7 years |
| 9.0% | −1.0pp | ≈7,100 | ≈22.7 years |
| 9.5% | −0.5pp | ≈28,000 | impractical single-bazar |

Pooling open+close (if effect is common) halves calendar time; pooling 4 bazars quarters it, at the cost of declarer heterogeneity. Jodi tests are far hungrier: detecting 1.0%→0.8% needs ≈15,000+ draws. **Implication:** single-bazar, single-session tests can only confirm *large* avoidance. If the true tilt is ≤1pp, only pooled multi-bazar + prospective guessing/loading designs have any chance — and a ≤1pp tilt is anyway below the payout break-even for a least-bet strategy unless concentration is extreme.

**What effect size is plausible a priori?** If the operator deterministically declared the least-liability ank, popular-digit hit rates would collapse toward the frequency with which that digit is genuinely least-loaded — likely ≪8%, and digit frequencies overall would be visibly non-uniform. Your close-ank-1 at 11.23% (the *commonest* digit being a culturally popular one) argues against strong deterministic avoidance in Kalyan close over your sample, whatever the date-digit result means. A weak tilt (popular digit 9–9.5%) or episodic rigging (only on extreme-liability days, e.g. festivals/major guessing consensus) fits the hints better — and episodic rigging predicts effects concentrated in high-salience subsets, which must be defined *before* looking (e.g. days when final-ank = date-root = weekday-planet, a pre-declared "consensus" indicator).

### 6.4 Self-defeating dynamics

- **Adoption erodes the edge:** least-bet digits that attract systematic money become loaded; the operator then avoids *them*. Equilibrium is a mixed strategy where no publicly known rule earns >break-even — the same logic as pari-mutuel unpopular-number value being competed away, except here the operator actively re-optimises.
- **Operator adaptation:** caps, rate cuts on loaded digits, refusing large bets, shifting declaration time, or randomising among low-liability digits to restore credibility. Any of these breaks a backtest's stationarity.
- **Proxy decay:** guessing publishers change sets/domains; loading meters may be generated from the guessing sets themselves, creating circularity.
- **Publication effect:** publishing a working least-bet rule is itself an intervention on the book. A research project should expect its own findings, if publicised, to decay — and should not publish actionable daily numbers (also your constraint).

### 6.5 Pitfalls checklist

Multiple testing across proxies×sessions×weekdays×encodings (Shiva 1 vs 2!); date-encoding variants (dr vs mod10 vs digit-sum); chart transcription errors and copied charts (two sites agreeing may be one source); missing/cancelled draws (festivals, Diwali break) not missing at random; close conditioned on open (jodi liability); bet-type cross-liability (single vs jodi vs panna); forwarded-book vs retail-book mismatch; era/operator changes over a 2012–2026 chart; guessing-set post-result edits and "PASS" survivorship; loading-meter provenance; clustering by date across bazars; survivorship of bazars/publishers that still exist.

---

## Could not verify

- Identity of the current Kalyan declarer, whether they see an aggregated book, and whether any Kalyan-specific avoidance occurs. No public source documents this; the Supreme Court allegation concerns a Mumbai Matka operation in a 2019 case and was not adjudicated on the rigging claim.
- Any audited RNG / independent draw supervision for Kalyan or other matka bazars.
- Provenance/methodology of loading percentages; whether any loading meter reflects real bets.
- Share of betting volume driven by DP Boss-style guessing or Telegram tips; any prior honest archive/scoring of guessing sets.
- Whether bookies cut rates or cap bets on loaded digits (would be strong evidence of book visibility).
- Exact current payout rates and declaration times (sources disagree; rates vary by bookie/app).
- Legal status of privately archiving guessing pages for research in each Indian state (needs counsel; §3 is risk-spotting, not advice).

## Sources

Court/law: https://indian-supreme-court-judgments.s3.ap-south-1.amazonaws.com/data/pdf/year=2022/english/2022_9_150_206_EN.pdf (24 Aug 2022) · https://voxjuris.org/judgment/2022-insc-855/zakir-abdul-mirajkar-v-the-state-of-maharashtra-and-ors · https://www.legal500.com/intelligence/india/media-telecoms-it-entertainment/the-promotion-and-regulation-of-online-gaming-act-2025-and-the-promotion-and-regulation-of-online-gaming-rules-2026

History/journalism: https://en.wikipedia.org/wiki/Matka_gambling · https://timesofindia.indiatimes.com/city/mumbai/matka-king-ratan-khatri-dies-in-mumbai/articleshow/75660878.cms (10 May 2020) · https://indianexpress.com/article/cities/mumbai/mumbai-ratan-khatri-the-matka-king-dies-at-88-6405531/ (May 2020) · https://www.news18.com/news/india/what-is-dpboss-check-guessing-and-winning-numbers-for-january-11-satta-matka-games-6804121.html (Jan 2023)

Guessing/loading (index, except loading verified live 19 Dec 2026): https://sites.google.com/view/dpboss-matka-guide · https://dpbossmatka.in/ · https://www.dp-bosss.net/ · https://sattamatkafixx.com/kalyan-loading · https://sattamatkafixx.com/matka-loading · https://www.semrush.com/website/dpboss.boston/overview (traffic estimate, May 2026)

Cultural associations: https://www.temple-guide.com/guides/deity-days-temple-week/ · https://goodera.in/journal/which-god-worship-which-day/ · https://vedgrid.com/numerology/learn/vedic-numerology-nine-grahas · https://blueregan.com/blog/navagraha-numbers-1-to-9-planets · https://www.deccanchronicle.com/amp/nation/current-affairs/180818/vehicle-buyers-faith-in-numerology-fills-rto-coffers.html (2018) · https://www.spinny.com/blog/how-to-get-a-0786-number-plate-application-process-eligibility-prices/ · https://truenodeastro.com/hindu-festivals

Analogous literature: https://research.dial.uclouvain.be/bitstreams/d8e07524-3750-4df9-a69d-9f86de33d10c/download (J. Gambling Studies 2024) · https://www.outnumber.com.au/blog/the-psychology-behind-lottery-number-selection · https://academic.oup.com/oep/article/78/1/90/8244336?searchresult=1 · https://en.wikipedia.org/wiki/Numbers_racket · https://betacr.eu/reading-odds/pari-mutuel-vs-fixed-odds-payouts/

Low-grade structural sources (vocabulary/rates only): https://sattamatka.website/content/how-matka-works · https://sattamatka.website/content/learn-matka · https://7xboss.com/rules · https://hudr.net/article/satta-result-h2itfs
