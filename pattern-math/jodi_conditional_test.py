"""Structured jodi conditionals test (jodi workstream 2/5, 2026-12-31).

Akshay's examples, formalised. Prev jodi XY (X=open ank, Y=close ank),
next jodi AB. Does AB land on structured transforms of XY more often
than independence predicts?

PREDECLARED ENCODING (fixed before looking at results):
  - Valid draws only, file (sequence) order; anks from the jodi field,
    cross-checked against panna digit sums.
  - Primary family (24 endpoints, Bonferroni-judged as a family):
    neighbour singletons X(Y+1) [Akshay's 35->36], (X+1)Y, X(Y-1),
    (X-1)Y; cut singletons cutX Y, X cutY, cutX cutY with
    cut(d)=(d+5)%10; reverse YX; exact XY; same open (A=X, any B);
    same close (B=Y, any A); double next (A=B, red); half-red next
    (B=cut(A)); cut family {XY,cutX Y,X cutY,cutX cutY} + reverses;
    berij/count (X+Y)%10 persist / +1 / -1; farak (Y-X)%10 persist /
    +1 / -1; absolute farak |Y-X| persist; neighbour union (4 jodis);
    cut union (3 jodis); exact+reverse union.
  - Secondary: cross-side A=Y, B=X, A=cutY, B=cutX; Sadar A=berij,
    B=berij; berij cut-transition; full berij/farak offset tables;
    red/half-red/other 3x3 transition matrix; specific 35->36 count.
  - Independence baseline: per-event expected probability from
    all-history open/close marginals, summed over the target set
    (sum of po[a]*pc[b]); z from sum of p(1-p). This is descriptive
    (marginals in-sample) but marginals are estimated on ~4.1k draws,
    so their noise is small next to the endpoint noise.
  - CONFOUND, handled explicitly: X(Y+1) contains A=X, and the open
    ank is already known to repeat at lag 1 (~11.6% vs ~10%). So a
    neighbour singleton can beat the independence baseline purely
    through side memory, with no jodi-level structure. Decomposition:
    (i) offset distributions dx=(A-X)%10, dy=(B-Y)%10 vs marginals;
    (ii) conditional rates given A=X (does B favour Y+1?) and given
    B=Y (does A favour X+1?); (iii) joint dx x dy independence
    (chi-square, df=81) and cell counts vs dx/dy-marginal product.
    Only (ii)/(iii) evidence counts as jodi-level structure.
  - Era blocks by TARGET position: last302 / prior302 / prior604 /
    older. Sign consistency across blocks is the criterion.
  - Two-day ank repeats: open X,X (or close X,X) on consecutive
    draws -> next draw outcomes vs marginals and vs the control
    (ank seen once, not repeated). Note after X,X the digit is both
    lag-1 and lag-2, and the ensemble's lag-2 tilt is not applied
    on top of the repeat boost when they coincide.
  - Walk-forward: last 1,208 targets, base = current ensemble
    open x close independent product (already contains repeat +
    lag-2 open effects). Fixed tilts x1.15 / x0.85 applied to each
    structured set (17 sets x 2 = 34 variants: selection caution),
    scored on ranked top-9 jodi hits and jodi log-loss, overall and
    by era block (last302/prior302/prior604). Adoption bar: a tilt
    must improve log-loss in every block AND have a conditional
    (decomposition) effect behind it; anything else is noise-mining.

No model or logged-pick change comes out of this script either way.
"""
import csv
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import predictor as P

DATA = Path(__file__).parent / "data" / "kalyan.csv"


def cut(d):
    return (d + 5) % 10


def load():
    rows, mism = [], 0
    for r in csv.DictReader(open(DATA)):
        j = r["jodi"].zfill(2)
        if (len(j) == 2 and j.isdigit()
                and r["open"].isdigit() and len(r["open"]) == 3
                and r["close"].isdigit() and len(r["close"]) == 3):
            oa = sum(int(c) for c in r["open"]) % 10
            ca = sum(int(c) for c in r["close"]) % 10
            if (oa, ca) != (int(j[0]), int(j[1])):
                mism += 1
            rows.append((r["date"], int(j[0]), int(j[1]), r))
    return rows, mism


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def z_vs(k, probs):
    mu = sum(probs)
    var = sum(p * (1 - p) for p in probs)
    return ((k - mu) / math.sqrt(var) if var > 0 else 0.0), mu


def z_two(k1, n1, k2, n2):
    if n1 == 0 or n2 == 0:
        return 0.0
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return (k1 / n1 - k2 / n2) / se if se > 0 else 0.0


def chi2_sf(x, df):
    """Survival function via Wilson-Hilferty (accurate enough here)."""
    t = ((x / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(t / math.sqrt(2))


def main():
    rows, mism = load()
    n = len(rows)
    print(f"{n} valid draws, {rows[0][0]}..{rows[-1][0]}, "
          f"jodi/panna-sum mismatches: {mism}")
    po = [0.0] * 10
    pc = [0.0] * 10
    for _, o, c, _ in rows:
        po[o] += 1 / n
        pc[c] += 1 / n
    print("open marginals %:  " + " ".join(f"{d}:{100*po[d]:.2f}" for d in range(10)))
    print("close marginals %: " + " ".join(f"{d}:{100*pc[d]:.2f}" for d in range(10)))

    # transitions: (target_index, X, Y, A, B)
    tr = [(i, rows[i - 1][1], rows[i - 1][2], rows[i][1], rows[i][2])
          for i in range(1, n)]
    bounds = [("last302", n - 302, n), ("prior302", n - 604, n - 302),
              ("prior604", n - 1208, n - 604), ("older", 1, n - 1208)]

    def set_prob(s):
        return sum(po[a] * pc[b] for a, b in s)

    def berij_set(v):
        return {(a, (v - a) % 10) for a in range(10)}

    def farak_set(v):
        return {(a, (a + v) % 10) for a in range(10)}

    def family(X, Y):
        base = {(X, Y), (cut(X), Y), (X, cut(Y)), (cut(X), cut(Y))}
        return base | {(b, a) for a, b in base}

    primary = [
        ("X(Y+1)  [35->36 type]", lambda X, Y: {(X, (Y + 1) % 10)}),
        ("(X+1)Y", lambda X, Y: {((X + 1) % 10, Y)}),
        ("X(Y-1)", lambda X, Y: {(X, (Y - 1) % 10)}),
        ("(X-1)Y", lambda X, Y: {((X - 1) % 10, Y)}),
        ("cutX Y", lambda X, Y: {(cut(X), Y)}),
        ("X cutY", lambda X, Y: {(X, cut(Y))}),
        ("cutX cutY", lambda X, Y: {(cut(X), cut(Y))}),
        ("reverse YX", lambda X, Y: {(Y, X)}),
        ("exact XY", lambda X, Y: {(X, Y)}),
        ("same open A=X", lambda X, Y: {(X, b) for b in range(10)}),
        ("same close B=Y", lambda X, Y: {(a, Y) for a in range(10)}),
        ("double/red next", lambda X, Y: {(a, a) for a in range(10)}),
        ("half-red next B=cutA", lambda X, Y: {(a, cut(a)) for a in range(10)}),
        ("cut family+rev", family),
        ("berij persist", lambda X, Y: berij_set((X + Y) % 10)),
        ("berij +1", lambda X, Y: berij_set((X + Y + 1) % 10)),
        ("berij -1", lambda X, Y: berij_set((X + Y - 1) % 10)),
        ("farak persist", lambda X, Y: farak_set((Y - X) % 10)),
        ("farak +1", lambda X, Y: farak_set((Y - X + 1) % 10)),
        ("farak -1", lambda X, Y: farak_set((Y - X - 1) % 10)),
        ("|farak| persist", lambda X, Y: {(a, b) for a in range(10)
                                           for b in range(10)
                                           if abs(b - a) == abs(Y - X)}),
        ("neighbour union (4)", lambda X, Y: {(X, (Y + 1) % 10), (X, (Y - 1) % 10),
                                              ((X + 1) % 10, Y), ((X - 1) % 10, Y)}),
        ("cut union (3)", lambda X, Y: {(cut(X), Y), (X, cut(Y)), (cut(X), cut(Y))}),
        ("exact+reverse", lambda X, Y: {(X, Y), (Y, X)}),
    ]
    secondary = [
        ("A=Y (open=prev close)", lambda X, Y: {(Y, b) for b in range(10)}),
        ("B=X (close=prev open)", lambda X, Y: {(a, X) for a in range(10)}),
        ("A=cutY", lambda X, Y: {(cut(Y), b) for b in range(10)}),
        ("B=cutX", lambda X, Y: {(a, cut(X)) for a in range(10)}),
        ("Sadar A=berij", lambda X, Y: {((X + Y) % 10, b) for b in range(10)}),
        ("final B=berij", lambda X, Y: {(a, (X + Y) % 10) for a in range(10)}),
        ("berij cut", lambda X, Y: berij_set(cut((X + Y) % 10))),
        ("A=X+1 any B", lambda X, Y: {((X + 1) % 10, b) for b in range(10)}),
        ("A=X-1 any B", lambda X, Y: {((X - 1) % 10, b) for b in range(10)}),
        ("B=Y+1 any A", lambda X, Y: {(a, (Y + 1) % 10) for a in range(10)}),
        ("B=Y-1 any A", lambda X, Y: {(a, (Y - 1) % 10) for a in range(10)}),
        ("A=cutX any B", lambda X, Y: {(cut(X), b) for b in range(10)}),
        ("B=cutY any A", lambda X, Y: {(a, cut(Y)) for a in range(10)}),
    ]

    def report(name, fn, eras=True):
        k, probs = 0, []
        era_k = {b[0]: 0 for b in bounds}
        era_p = {b[0]: [] for b in bounds}
        for i, X, Y, A, B in tr:
            s = fn(X, Y)
            hit = (A, B) in s
            k += hit
            probs.append(set_prob(s))
            for lab, lo, hi in bounds:
                if lo <= i < hi:
                    era_k[lab] += hit
                    era_p[lab].append(set_prob(s))
        z, mu = z_vs(k, probs)
        lo_, hi_ = wilson(k, len(tr))
        print(f"{name:26s} {k:5d}/{len(tr)} = {100*k/len(tr):6.3f}% "
              f"(CI {100*lo_:.2f}-{100*hi_:.2f}) exp {100*mu/len(tr):6.3f}% "
              f"ratio {k/mu:.3f} z={z:+.2f}")
        if eras:
            parts = []
            for lab, lo, hi in bounds:
                nn = hi - lo
                ez, emu = z_vs(era_k[lab], era_p[lab])
                parts.append(f"{lab} {100*era_k[lab]/nn:.2f}/{100*emu/nn:.2f}% z={ez:+.2f}")
            print(f"{'':26s} eras obs/exp: " + " | ".join(parts))
        return k, mu, z

    m = len(primary)
    # Bonferroni two-sided z for family alpha=0.05 (approx via erfcinv bisection)
    target = 0.05 / m
    lo_z, hi_z = 0.0, 6.0
    for _ in range(60):
        mid = (lo_z + hi_z) / 2
        if math.erfc(mid / math.sqrt(2)) > target:
            lo_z = mid
        else:
            hi_z = mid
    print(f"\n== PRIMARY family ({m} endpoints; Bonferroni |z| bar "
          f"~{(lo_z+hi_z)/2:.2f} for family alpha 0.05) ==")
    results = {}
    for name, fn in primary:
        results[name] = report(name, fn)
    print("\n== SECONDARY (descriptive, no family claim) ==")
    for name, fn in secondary:
        report(name, fn, eras=False)

    print("\n== Specific 35->36 (descriptive, tiny n) ==")
    prev35 = [(A, B) for _, X, Y, A, B in tr if (X, Y) == (3, 5)]
    k36 = sum(1 for A, B in prev35 if (A, B) == (3, 6))
    print(f"prev 35: n={len(prev35)}, next 36: {k36} "
          f"({100*k36/max(len(prev35),1):.2f}%), indep exp "
          f"{100*po[3]*pc[6]:.3f}% ({len(prev35)*po[3]*pc[6]:.2f} events); "
          f"next-jodi counts after 35: "
          f"{Counter(f'{A}{B}' for A, B in prev35).most_common(5)}")

    print("\n== Decomposition: side offsets dx=(A-X)%10, dy=(B-Y)%10 ==")
    for lab, offs, marg, prevs in [
            ("dx open", [(A - X) % 10 for _, X, Y, A, B in tr], po,
             [X for _, X, Y, A, B in tr]),
            ("dy close", [(B - Y) % 10 for _, X, Y, A, B in tr], pc,
             [Y for _, X, Y, A, B in tr])]:
        cnt = Counter(offs)
        cells = []
        for d in range(10):
            probs = [marg[(p + d) % 10] for p in prevs]
            z, mu = z_vs(cnt[d], probs)
            cells.append(f"+{d}:{100*cnt[d]/len(tr):.2f}/{100*mu/len(tr):.2f}% z={z:+.2f}")
        print(lab + " obs/exp: " + " | ".join(cells))

    print("\n== Conditional: given A=X, where does B land vs prev Y? ==")
    sub = [(X, Y, B) for _, X, Y, A, B in tr if A == X]
    for lab, tgt in [("B=Y", lambda Y: Y), ("B=Y+1", lambda Y: (Y + 1) % 10),
                     ("B=Y-1", lambda Y: (Y - 1) % 10), ("B=cutY", cut)]:
        k = sum(1 for X, Y, B in sub if B == tgt(Y))
        z, mu = z_vs(k, [pc[tgt(Y)] for X, Y, B in sub])
        print(f"given A=X (n={len(sub)}): {lab:8s} {k} = {100*k/len(sub):.2f}% "
              f"exp {100*mu/len(sub):.2f}% z={z:+.2f}")
    print("== Conditional: given B=Y, where does A land vs prev X? ==")
    sub = [(X, Y, A) for _, X, Y, A, B in tr if B == Y]
    for lab, tgt in [("A=X", lambda X: X), ("A=X+1", lambda X: (X + 1) % 10),
                     ("A=X-1", lambda X: (X - 1) % 10), ("A=cutX", cut)]:
        k = sum(1 for X, Y, A in sub if A == tgt(X))
        z, mu = z_vs(k, [po[tgt(X)] for X, Y, A in sub])
        print(f"given B=Y (n={len(sub)}): {lab:8s} {k} = {100*k/len(sub):.2f}% "
              f"exp {100*mu/len(sub):.2f}% z={z:+.2f}")

    print("\n== Joint dx x dy independence (interaction beyond side offsets) ==")
    joint = Counter(((A - X) % 10, (B - Y) % 10) for _, X, Y, A, B in tr)
    dxm = Counter((A - X) % 10 for _, X, Y, A, B in tr)
    dym = Counter((B - Y) % 10 for _, X, Y, A, B in tr)
    chi2 = 0.0
    for dx in range(10):
        for dy in range(10):
            e = dxm[dx] * dym[dy] / len(tr)
            chi2 += (joint[(dx, dy)] - e) ** 2 / e
    print(f"chi2={chi2:.1f} df=81, p~{chi2_sf(chi2, 81):.3f} "
          f"(Wilson-Hilferty approx)")
    for dx, dy, lab in [(0, 1, "X(Y+1)"), (1, 0, "(X+1)Y"), (0, 9, "X(Y-1)"),
                        (9, 0, "(X-1)Y"), (5, 0, "cutX Y"), (0, 5, "X cutY"),
                        (5, 5, "cutX cutY"), (0, 0, "exact XY")]:
        e = dxm[dx] * dym[dy] / len(tr)
        print(f"cell {lab:10s} obs {joint[(dx,dy)]} vs dx/dy-product exp "
              f"{e:.1f}, z~{(joint[(dx,dy)]-e)/math.sqrt(e):+.2f}")

    print("\n== Offset-adjusted expectations (primary sets) ==")
    print("Expected if dx,dy independent with their EMPIRICAL offset "
          "distributions (absorbs open-repeat etc.); z approx vs sqrt(E).")
    pdx = [dxm[d] / len(tr) for d in range(10)]
    pdy = [dym[d] / len(tr) for d in range(10)]
    for name, fn in primary:
        k, e_adj = 0, 0.0
        for i, X, Y, A, B in tr:
            s = fn(X, Y)
            k += (A, B) in s
            e_adj += sum(pdx[dx] * pdy[dy] for dx in range(10)
                         for dy in range(10)
                         if ((X + dx) % 10, (Y + dy) % 10) in s)
        print(f"{name:26s} obs {k:5d} offset-adj exp {e_adj:7.1f} "
              f"ratio {k/e_adj:.3f} z~{(k-e_adj)/math.sqrt(e_adj):+.2f}")

    print("\n== Sensitivity: anks from panna sums instead of jodi field ==")
    rows2 = [(d, sum(int(c) for c in r["open"]) % 10,
              sum(int(c) for c in r["close"]) % 10) for d, _, _, r in rows]
    po2 = [sum(1 for _, o, _ in rows2 if o == d) / n for d in range(10)]
    pc2 = [sum(1 for _, _, c in rows2 if c == d) / n for d in range(10)]
    tr2 = [(rows2[i - 1][1], rows2[i - 1][2], rows2[i][1], rows2[i][2])
           for i in range(1, n)]
    max_dz = 0.0
    for name, fn in primary:
        k = sum(1 for X, Y, A, B in tr2 if (A, B) in fn(X, Y))
        probs = [sum(po2[a] * pc2[b] for a, b in fn(X, Y)) for X, Y, A, B in tr2]
        z2, mu2 = z_vs(k, probs)
        max_dz = max(max_dz, abs(z2 - results[name][2]))
        if name in ("X(Y+1)  [35->36 type]", "same open A=X",
                    "cut family+rev", "berij +1", "exact+reverse"):
            print(f"{name:26s} panna-ank: {k}/{len(tr2)} = "
                  f"{100*k/len(tr2):.3f}% exp {100*mu2/len(tr2):.3f}% z={z2:+.2f} "
                  f"(jodi-field z={results[name][2]:+.2f})")
    print(f"max |z shift| across primary family: {max_dz:.2f}")

    print("\n== Red / half-red / other transition matrix ==")

    def status(o, c):
        return "red" if o == c else ("half" if c == cut(o) else "other")
    exp_status = {s: set_prob({(a, b) for a in range(10) for b in range(10)
                               if status(a, b) == s})
                  for s in ("red", "half", "other")}
    for ps in ("red", "half", "other"):
        sub = [(A, B) for _, X, Y, A, B in tr if status(X, Y) == ps]
        parts = []
        for ns in ("red", "half", "other"):
            k = sum(1 for A, B in sub if status(A, B) == ns)
            z, mu = z_vs(k, [exp_status[ns]] * len(sub))
            parts.append(f"{ns} {100*k/len(sub):.2f}/{100*mu/len(sub):.2f}% z={z:+.2f}")
        print(f"prev {ps:5s} n={len(sub)}: " + " | ".join(parts))

    print("\n== Berij / farak offset distributions (next-prev mod 10) ==")
    for lab, offs, bucket in [
            ("berij", [((A + B) - (X + Y)) % 10 for _, X, Y, A, B in tr],
             lambda v: berij_set(v)),
            ("farak", [((B - A) - (Y - X)) % 10 for _, X, Y, A, B in tr],
             lambda v: farak_set(v))]:
        cnt = Counter(offs)
        # expected: average bucket prob over prev values present
        prev_vals = ([(X + Y) % 10 for _, X, Y, A, B in tr] if lab == "berij"
                     else [(Y - X) % 10 for _, X, Y, A, B in tr])
        cells = []
        for d in range(10):
            probs = [set_prob(bucket((v + d) % 10)) for v in prev_vals]
            z, mu = z_vs(cnt[d], probs)
            cells.append(f"+{d}:{100*cnt[d]/len(tr):.2f}/{100*mu/len(tr):.2f}% z={z:+.2f}")
        print(lab + " obs/exp: " + " | ".join(cells))

    print("\n== After an ank repeats two days (X,X) ==")
    for side, idx, marg in [("open", 1, po), ("close", 2, pc)]:
        ev, ctrl = [], []
        for i in range(2, n):
            if rows[i - 1][idx] == rows[i - 2][idx]:
                ev.append(i)          # repeat completed at i-1, target i
            elif rows[i - 1][idx] != rows[i - 2][idx]:
                ctrl.append(i)
        X_of = {i: rows[i - 1][idx] for i in ev + ctrl}
        same = lambda i: rows[i][idx] == X_of[i]
        k_ev = sum(same(i) for i in ev)
        k_ct = sum(same(i) for i in ctrl)
        z, mu = z_vs(k_ev, [marg[X_of[i]] for i in ev])
        print(f"{side} X,X events n={len(ev)}: next {side}=X {k_ev} = "
              f"{100*k_ev/len(ev):.2f}% exp {100*mu/len(ev):.2f}% z={z:+.2f} | "
              f"control (no repeat) {100*k_ct/len(ctrl):.2f}% "
              f"diff z={z_two(k_ev, len(ev), k_ct, len(ctrl)):+.2f}")
        other = 2 if idx == 1 else 1
        omarg = pc if idx == 1 else po
        for lab, fn, mg in [
                (f"next {side}=X+1", lambda i: rows[i][idx] == (X_of[i] + 1) % 10, marg),
                (f"next {side}=X-1", lambda i: rows[i][idx] == (X_of[i] - 1) % 10, marg),
                (f"next {side}=cutX", lambda i: rows[i][idx] == cut(X_of[i]), marg),
                ("next other side=X", lambda i: rows[i][other] == X_of[i], omarg),
                ("next jodi XX", lambda i: rows[i][1] == X_of[i] and rows[i][2] == X_of[i], None),
                ("next double", lambda i: rows[i][1] == rows[i][2], None),
                ("next half-red", lambda i: rows[i][2] == cut(rows[i][1]), None)]:
            k = sum(1 for i in ev if fn(i))
            if mg is not None:
                tgt = {"+1": 1, "-1": -1}.get(lab[-2:])
                probs = [mg[cut(X_of[i])] if "cutX" in lab else
                         mg[(X_of[i] + (tgt or 0)) % 10] for i in ev]
            elif "XX" in lab:
                probs = [po[X_of[i]] * pc[X_of[i]] for i in ev]
            elif "double" in lab:
                probs = [exp_status["red"]] * len(ev)
            else:
                probs = [exp_status["half"]] * len(ev)
            z, mu = z_vs(k, probs)
            print(f"  {lab:20s} {k}/{len(ev)} = {100*k/len(ev):.2f}% "
                  f"exp {100*mu/len(ev):.2f}% z={z:+.2f}")
        # era split of the headline repeat-again rate
        parts = []
        for lab, lo, hi in bounds:
            sub = [i for i in ev if lo <= i < hi]
            if sub:
                kk = sum(same(i) for i in sub)
                zz, mm = z_vs(kk, [marg[X_of[i]] for i in sub])
                parts.append(f"{lab} {kk}/{len(sub)}={100*kk/len(sub):.1f}% z={zz:+.2f}")
        print(f"  eras next {side}=X: " + " | ".join(parts))
    # exact jodi two days running -> third day (descriptive)
    ev = [i for i in range(2, n)
          if (rows[i - 1][1], rows[i - 1][2]) == (rows[i - 2][1], rows[i - 2][2])]
    if ev:
        k = sum(1 for i in ev
                if (rows[i][1], rows[i][2]) == (rows[i - 1][1], rows[i - 1][2]))
        print(f"exact jodi repeated two days: n={len(ev)}, third day same "
              f"jodi {k} ({100*k/len(ev):.2f}%, indep exp ~1%)")

    print("\n== Walk-forward structured tilts vs ensemble product ==")
    raw = [r for _, _, _, r in rows]
    tilt_sets = [(name, fn) for name, fn in primary
                  if name not in ("same open A=X", "same close B=Y",
                                  "berij +1", "berij -1", "farak +1",
                                  "farak -1", "|farak| persist")]
    targets = list(range(n - 1208, n))
    base_ll = 0.0
    base_top9 = base_grid9 = 0
    # per variant: [ll_sum, top9_hits, {era: ll_sum}]
    variants = {}
    for name, _ in tilt_sets:
        for f in (1.15, 0.85):
            variants[(name, f)] = [0.0, 0, {b[0]: 0.0 for b in bounds[:3]}]
    era_base = {b[0]: 0.0 for b in bounds[:3]}
    for i in targets:
        ens = P.ensemble(raw[:i])
        X, Y = rows[i - 1][1], rows[i - 1][2]
        A, B = rows[i][1], rows[i][2]
        probs = {(a, b): ens["open"][a] * ens["close"][b]
                 for a in range(10) for b in range(10)}
        era = next(lab for lab, lo, hi in bounds[:3] if lo <= i < hi)
        base_ll += -math.log(probs[(A, B)])
        era_base[era] += -math.log(probs[(A, B)])
        ranked = sorted(probs, key=lambda j: -probs[j])
        base_top9 += (A, B) in ranked[:9]
        top_o = sorted(range(10), key=lambda d: -ens["open"][d])[:3]
        top_c = sorted(range(10), key=lambda d: -ens["close"][d])[:3]
        base_grid9 += A in top_o and B in top_c
        for name, fn in tilt_sets:
            s = fn(X, Y)
            for f in (1.15, 0.85):
                tp = {j: p * (f if j in s else 1.0) for j, p in probs.items()}
                tot = sum(tp.values())
                ll = -math.log(tp[(A, B)] / tot)
                v = variants[(name, f)]
                v[0] += ll
                v[2][era] += ll
                v[1] += (A, B) in sorted(tp, key=lambda j: -tp[j])[:9]
    nt = len(targets)
    print(f"base ensemble product, last {nt}: jodi log-loss "
          f"{base_ll/nt:.4f} (uniform {math.log(100):.4f}), ranked top-9 "
          f"{base_top9}/{nt} = {100*base_top9/nt:.2f}%, 3x3 grid "
          f"{base_grid9}/{nt} = {100*base_grid9/nt:.2f}% (fair 9%)")
    print("era base log-loss: " + " | ".join(
        f"{lab} {era_base[lab]/(hi-lo):.4f}" for lab, lo, hi in bounds[:3]))
    rows_out = []
    for (name, f), (ll, top9, era_ll) in variants.items():
        dll = (ll - base_ll) / nt
        era_d = {lab: (era_ll[lab] - era_base[lab]) /
                 next(hi - lo for l2, lo, hi in bounds[:3] if l2 == lab)
                 for lab in era_ll}
        rows_out.append((dll, name, f, top9, era_d))
    for dll, name, f, top9, era_d in sorted(rows_out):
        print(f"tilt {name:24s} x{f:.2f}: dLL {dll:+.5f}/draw, top9 "
              f"{top9} ({top9-base_top9:+d}), era dLL " +
              " ".join(f"{lab} {era_d[lab]:+.5f}"
                       for lab in ("last302", "prior302", "prior604")))

    print("\n== Era check: best tilts on the PRIOR 1,208 targets ==")
    print("(candidates selected on last 1,208; this block was not used "
          "for tilt selection, though all-history rates were seen)")
    cand = [("exact+reverse", 1.15), ("cut family+rev", 1.15),
            ("cut union (3)", 1.15), ("exact XY", 1.15),
            ("neighbour union (4)", 0.85)]
    fn_of = dict(primary)
    agg = {c: [0.0, 0.0, 0, 0] for c in cand}  # base ll, tilt ll, base top9, tilt top9
    half = {c: [0.0, 0.0] for c in cand}        # dLL sums first/second 604
    for i in range(n - 2416, n - 1208):
        ens = P.ensemble(raw[:i])
        X, Y = rows[i - 1][1], rows[i - 1][2]
        A, B = rows[i][1], rows[i][2]
        probs = {(a, b): ens["open"][a] * ens["close"][b]
                 for a in range(10) for b in range(10)}
        bll = -math.log(probs[(A, B)])
        btop = (A, B) in sorted(probs, key=lambda j: -probs[j])[:9]
        for c in cand:
            s = fn_of[c[0]](X, Y)
            tp = {j: p * (c[1] if j in s else 1.0) for j, p in probs.items()}
            tll = -math.log(tp[(A, B)] / sum(tp.values()))
            agg[c][0] += bll
            agg[c][1] += tll
            agg[c][2] += btop
            agg[c][3] += (A, B) in sorted(tp, key=lambda j: -tp[j])[:9]
            half[c][0 if i < n - 1812 else 1] += tll - bll
    for c in cand:
        bll, tll, btop, ttop = agg[c]
        print(f"tilt {c[0]:24s} x{c[1]:.2f}: prior1208 dLL "
              f"{(tll-bll)/1208:+.5f}/draw (halves {half[c][0]/604:+.5f}, "
              f"{half[c][1]/604:+.5f}), top9 {ttop} vs base {btop} "
              f"({ttop-btop:+d}), base LL {bll/1208:.4f}")


if __name__ == "__main__":
    main()
