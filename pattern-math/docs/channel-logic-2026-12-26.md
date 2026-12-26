# YouTube/Instagram channel logic — extracted and backtested 2026-12-26

Akshay: "We dont want their outcomes but the logic behind it."
Channels surveyed: OFFICIAL MATKA KING, Dp Boss Matka (second touch /
panel line), SattaMatkaAI, Instagram OTC accounts, SK Jain family
confluence. Recurring logic families, formalised and backtested on
4,128 draws (walk-forward, exact coverage baselines):

- Lifetime OTC chart (prev open family -> 2 digits either side):
  36.43% vs 36.0% baseline.
- 3-day sum + follow-ank (base + cut, 2-set): open 19.28, close 20.25
  vs 20.0.
- Panel memory (last-10 closes, repeat=2/neighbour=1/mirror=1, top-3):
  28.37% vs 30.0.
- Sum-anchor ring {(o+c)-1, o+c, (o+c)+1, cut}: open 39.75, close
  40.36 vs 40.0.
- Second touch (digits appearing >=2 in last 10 closes, top-3):
  29.48% vs 30.0.
- Weekly vertical lag-6 repeat: open 9.88, close 9.35 vs 10.0.
- Horizontal pivot (prev close digit either side): 19.16 vs 19.0.

Verdict: every formalised channel logic sits at its coverage baseline.
The hits viewers see are coverage + selective celebration. No rule
earns model weight. SK Jain family-confluence is not formalisable
without the author's exact definitions (post-hoc pattern matching).
Archive continues for least-bet scoring of published sets, but channel
logic extraction is the priority per Akshay.
