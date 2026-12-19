# Math Notes — Formulas & Method

Reference for every statistic computed in `analysis.py`. Written so any future
run (or any person) can recompute a number by hand and check the code.

## 1. Data model

Each row in `data/kalyan.csv` is one draw:

| field  | meaning                                        | example |
|--------|------------------------------------------------|---------|
| date   | ISO draw date                                  | 2026-10-26 |
| day    | Mon–Sat (chart publishes 6 draws per week)     | Mon |
| open   | open *panna* (3-digit panel)                   | 159 |
| jodi   | 2-digit result (00–99)                         | 55 |
| close  | close *panna* (3-digit panel)                  | 690 |

The source page stores one HTML row per week (6 draws side by side);
`fetcher.py` splits each week row into 6 dated draws.

## 2. Frequency distributions

- **Digit distribution** — count occurrences of each leading digit d ∈ {0..9}
  of the jodi. Expected count under uniformity: `E = n / 10`.
- **Parity split** — even vs odd jodi (`v % 2`). Expected 50/50.
- **Digit-sum distribution** — `s(v) = tens(v) + units(v)`, s ∈ 0..18.
  Expected mean under uniform jodi: **4.95** (since each digit is uniform on
  0–9, mean digit = 4.5, sum of two = 9... corrected: mean = 4.5+4.5 = 9;
  the code reports the empirical mean so any drift is visible directly).

## 3. Chi-square goodness of fit

For C categories with observed counts O_k and expected E_k under uniform:

    chi2 = Σ (O_k − E_k)² / E_k ,   df = C − 1

Interpretation: large chi2 (small p) ⇒ the data deviates from uniform more
than chance would allow. Small chi2 (large p) ⇒ consistent with fair random.

**p-value** (no scipy needed) — Wilson–Hilferty approximation:

    z = ( (chi2/df)^(1/3) − (1 − 2/(9df)) ) / sqrt( 2/(9df) )
    p = 1 − Φ(z)  (computed as 0.5·erfc(z/√2))

Accurate to ~3 decimals for df ≥ 2 — fine for our df = 9 (digits) and
df = 99 (jodis).

## 4. Gap (recurrence) analysis

For a value v with occurrence positions p₁ < p₂ < … in the chronological
series:

    gaps = p_{i+1} − p_i        (recurrence intervals)
    mean gap = Σ gaps / (count−1)
    "draws since last" = n − 1 − p_last

Under fair random draws with hit probability q per draw, gaps follow a
**geometric distribution**: P(gap = g) = (1−q)^(g−1) · q, with mean 1/q.
For a jodi, q = 1/100 ⇒ mean gap ≈ 100. A jodi absent for 150+ draws is
unremarkable, not "due".

## 5. Streaks / runs

A run = maximal consecutive draws satisfying a predicate (e.g. jodi ≥ 50).
Under independence with per-draw probability p, run lengths are geometric
with mean 1/p. For jodi ≥ 50, p = 0.5 ⇒ mean run ≈ 2.

## 6. Transition (Markov) matrix

Bucket each jodi into a band: L = 00–32, M = 33–65, H = 66–99.
Count pairs (x_t, x_{t+1}) and row-normalize:

    P(to = b | from = a) = count(a→b) / Σ_b' count(a→b')

Under independence every row is ≈ (1/3, 1/3, 1/3). A 3×3 table has
4 free cells; a quick significance check is a chi-square test of the counts
table against its row sums × column proportions (df = 4).

## 7. Walk-forward backtest

The honest way to "confirm" a prediction rule:

    for t = window .. n−1:
        prediction = rule(rows[0..t))     # rule sees ONLY the past
        hit = (jodi_t ∈ prediction)

Metrics:

    hit rate = hits / trials
    baseline = mean( 1 / |prediction| )   # fair-random hit rate for same bet size
    edge     = hit rate − baseline

On fair random data the edge is noise centered on 0; only a persistent,
statistically significant positive edge would indicate structure. Standard
error of the hit rate after N trials is √(baseline·(1−baseline)/N) — use it
to judge whether an observed edge differs from 0.

## 8. Known limits

- Draw outcomes are independent; historical frequencies do not constrain
  future draws (gambler's fallacy).
- Chi-square with df = 99 has low power at n ≈ 3300 draws: real deviations
  up to ~5% can hide in noise. Absence of evidence ≠ evidence of absence.
- The site may revise/insert historical rows; fetcher only appends new dates,
  so a revised past row will not overwrite the stored one (intentional —
  keeps history immutable, but means corrections won't propagate).
