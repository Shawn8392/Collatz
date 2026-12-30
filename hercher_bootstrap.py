"""Idea 3, sharper step: Hercher's m-cycle bootstrap, reproduced, then rerun at 2^71.

Run:  python3 hercher_bootstrap.py        (pure Python, about 1-2 minutes)

An m-cycle is a nontrivial cycle with m local minima n_1..n_m. K = number of odd members,
L = number of even members, delta = log2(3), X0 = verification bound (every n <= X0 reaches 1).
Everything here is conditional on the published theorems cited below. Nothing is a new theorem;
the "exact" check is a sharper way of using the same inequalities.

Sources
  [H]   C. Hercher, There are no Collatz m-cycles with m <= 91, J. Integer Sequences 26 (2023),
        Article 23.3.5, plus the corrigendum to Theorem 21 (proof repaired, statement unchanged).
  [SdW] J. Simons and B. de Weger, Acta Arith. 117 (2005) 51-70; preprint v1.44 (2010), Thm 3(d):
            78 <= m <= 90:          1.1173e17 < K < 1.3993 m delta^m
            91 <= m <= 515 619:     7.5311e11 < K < 1.4784 m delta^m
  [B]   D. Barina (2025): convergence verified up to 2^71; we use X0 = 2^71 - 1 to be safe.

Inequalities used, all from [H]:
  Cor 17:  0 < (K+L) - K delta < S17/(3 ln 2),  S17 = 97 m / (54 X0).
  Thm 21:  if 1 <= m2 <= m and (delta^m2 - 1)/(delta - 1) * log2(162 X0 / 97) <= (m2/m) K, let
           v = (m2/m) K (delta - 1)/(delta^m2 - 1). Then 0 < (K+L) - K delta < S/(3 ln 2), where
           S = F + 3/(2^v - 1) + 3 (m2 - 1)/(2^v - 1)^delta and
           F = (97 (m - m2) + 73)/(54 X0), or 3/X0 if m2 = m - 1, or 0 if m2 = m.

Two ways to turn these into "no m-cycle":
  bootstrap (Hercher, Thm 23): from K >= K0 we get delta < (K+L)/K < delta + S(K0)/(3 ln2 K0),
      so K is at least the smallest denominator of a fraction in that interval (Lemma 22).
      Repeat with the new K0 until it stops growing, then compare with the upper bound U(m).
  exact (this file): list every integer q <= U(m) with 0 < ceil(q delta) - q delta < S17/(3 ln 2)
      (a short list, found exactly with a lattice basis of consecutive convergents), and test
      Thm 21 at K = q itself. If no q survives, there is no m-cycle.

Results (run Dec 21, 2026)
  1. Hercher's seven rounds for m = 91 at X0 = 695 * 2^60 come out as published: same m2 in every
     round and K > 5.27e15, 3.98e17, 4.64e18, 2.74e19, 7.77e19, 2.06e20, 7.94e21. His Table 1 rows
     from Thm 21 (m <= 98, 117, 276) come out with the same breakpoints.
  2. At X0 = 2^71 both checks still stop at m = 91. The larger limit alone gives nothing new.
  3. The only obstacle for m = 92 is K = 205,632,218,873,398,596,256 odd steps with
     K + L = 325,919,355,854,421,968,365: a convergent of log2(3) followed by the partial quotient 37.
     Thm 21 rules it out only once X0 >= 14,948 * 2^60, about 7.3 * 2^71.
"""

import time
from decimal import Decimal, getcontext, ROUND_FLOOR, ROUND_CEILING

getcontext().prec = 250
getcontext().Emax = 10**9
getcontext().Emin = -(10**9)

LN2 = Decimal(2).ln()
DELTA = Decimal(3).ln() / LN2
DM1 = DELTA - 1
SAFE = Decimal(10) ** -60       # every comparison is made in the cautious direction by this margin
TINY = Decimal(10) ** -6000     # upper bound for 3/(2^v-1) + 3m/(2^v-1)^delta once v > 20000
POW = [DELTA**j for j in range(0, 4000)]


def floor_(x):
    return int(x.to_integral_value(rounding=ROUND_FLOOR))


def ceil_(x):
    return int(x.to_integral_value(rounding=ROUND_CEILING))


# ---------------------------------------------------------------- continued fractions of delta

def convergents(qmax=10**80):
    """Convergents (p, q, eta = p - q delta) of delta, in order."""
    out, y = [], DELTA
    p0, q0, p1, q1 = 0, 1, 1, 0
    while True:
        a = floor_(y)
        p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
        if q1 > qmax:
            return out
        out.append((p1, q1, p1 - q1 * DELTA))
        y = 1 / (y - a)


def upper_nodes(qmax=10**80):
    """Every fraction p/q > delta on the Stern-Brocot path to delta, by increasing q."""
    lp, lq, up, uq = 1, 1, 2, 1
    out = [(up, uq)]
    while True:
        mp, mq = lp + up, lq + uq
        if mq > qmax:
            return out
        if mp > DELTA * mq:
            up, uq = mp, mq
            out.append((up, uq))
        else:
            lp, lq = mp, mq


QMAX = 10**80
CONV = convergents(QMAX)
UPPER = upper_nodes(QMAX)


def smallest_den_in(eps):
    """Smallest q such that some p/q lies in (delta, delta + eps)  ([H] Lemma 22).

    The answer is always an upper node. If none up to QMAX qualifies, the answer exceeds
    QMAX, and QMAX + 1 is returned as a valid lower bound."""
    for p, q in UPPER:
        if p - q * DELTA < q * eps:
            return q
    return QMAX + 1


def hits(A, B, c):
    """All integers q with A <= q < B and 0 < ceil(q delta) - q delta < c, found exactly.

    Write (p, q) = a (p_k, q_k) + b (p_k+1, q_k+1) in the basis of two consecutive convergents
    (determinant +-1, so every integer pair has integer a, b). The conditions become a small
    parallelogram in (a, b); we pick k to keep it small and test every lattice point in it.
    """
    best = None
    for k in range(len(CONV) - 1):
        qk1, ek1 = CONV[k + 1][1], CONV[k + 1][2]
        a_span = abs(ek1) * (B - A) + qk1 * c
        b_span = min(Decimal(B - A) / qk1, c / abs(ek1))
        work = (a_span + 2) * (b_span + 2)
        if best is None or work < best[0]:
            best = (work, k)
    if best[0] > 10**7:
        raise ValueError("window too large for exact enumeration")
    k = best[1]
    pk, qk, ek = CONV[k]
    pk1, qk1, ek1 = CONV[k + 1]
    det = pk * qk1 - pk1 * qk                     # +1 or -1
    assert det in (1, -1)

    def a_of(q, eta):
        return (eta * qk1 - q * ek1) / det

    corners = [a_of(Decimal(q), eta) for q in (A, B) for eta in (Decimal(0), c)]
    found = set()
    for a in range(floor_(min(corners)) - 1, ceil_(max(corners)) + 2):
        lo_q, hi_q = Decimal(A - a * qk) / qk1, Decimal(B - a * qk) / qk1
        e1, e2 = (-a * ek) / ek1, (c - a * ek) / ek1
        lo, hi = max(lo_q, min(e1, e2)), min(hi_q, max(e1, e2))
        for b in range(floor_(lo) - 1, ceil_(hi) + 2):
            p, q = a * pk + b * pk1, a * qk + b * qk1
            if A <= q < B:
                eta = p - q * DELTA
                if 0 < eta < c:
                    found.add(q)
    return sorted(found)


# ---------------------------------------------------------------- the bounds of [H] and [SdW]

def upper_bound(m):
    """[SdW] Thm 3(d): every m-cycle has K < U(m). None outside the proven range."""
    if 78 <= m <= 90:
        return Decimal("1.3993") * m * POW[m]
    if 91 <= m <= 515619:
        return Decimal("1.4784") * m * POW[m]
    return None


def sdw_start(m):
    """[SdW] Thm 3(d) lower bound, the starting point Hercher used."""
    return int(Decimal("1.1173e17")) if m <= 90 else 753110000000


class Cycle:
    def __init__(self, m, X0):
        self.m, self.X0 = m, Decimal(X0)
        self.lg = (Decimal(162) * self.X0 / 97).ln() / LN2

    def S17(self):
        return Decimal(97 * self.m) / (54 * self.X0)

    def m2_ok(self, m2, K):
        return (POW[m2] - 1) / DM1 * self.lg <= Decimal(m2) / self.m * Decimal(K) * (1 - SAFE)

    def S21(self, m2, K):
        m, X0 = self.m, self.X0
        v = Decimal(m2) / m * Decimal(K) * DM1 / (POW[m2] - 1)
        F = 0 if m2 == m else (3 / X0 if m2 == m - 1 else Decimal(97 * (m - m2) + 73) / (54 * X0))
        if v > 20000:
            return F + TINY
        y = (v * LN2).exp() - 1
        return F + 3 / y + 3 * (m2 - 1) / (DELTA * y.ln()).exp()

    def valid_m2(self, K):
        """Valid m2 form an initial segment 1..j, because (delta^j - 1)/j increases with j."""
        out = []
        for j in range(1, self.m + 1):
            if not self.m2_ok(j, K):
                break
            out.append(j)
        return out

    def best_S(self, K):
        """Smallest bracket S that [H] proves at this exact K (Cor 17 or any valid m2 in Thm 21)."""
        return min([self.S17()] + [self.S21(j, K) for j in self.valid_m2(K)])


def bootstrap(m, X0, K0, stop=None):
    """Hercher's Theorem 23 procedure: interval method, largest valid m2 each round.
    Stops when K no longer grows, or once K passes `stop` (the upper bound U(m))."""
    cyc, K, runs = Cycle(m, X0), K0, []
    while stop is None or K <= stop:
        valid = cyc.valid_m2(K)
        m2 = max(valid) if valid else 0
        S = cyc.S21(m2, K) if valid else cyc.S17()
        eps = S / (3 * LN2 * Decimal(K)) * (1 + SAFE)
        q = smallest_den_in(eps)
        runs.append((m2, eps, q))
        if q <= K:
            return K, runs
        K = q
    return K, runs


def exact_survivor(m, X0, stop):
    """First q < stop that [H] does not rule out as K for an m-cycle, or None."""
    cyc = Cycle(m, X0)
    c17 = cyc.S17() / (3 * LN2) * (1 + SAFE)
    A, checked = 1, 0
    while A < stop:
        B = min(stop, max(2 * A, A + 10**6))
        for q in hits(A, B, c17):
            checked += 1
            eta = ceil_(q * DELTA) - q * DELTA
            if eta < cyc.best_S(q) / (3 * LN2) * (1 + SAFE):
                return q, checked
        A = B
    return None, checked


# ---------------------------------------------------------------- self-checks

def self_checks():
    # convergents: alternate sides, shrink, unimodular
    for (p0, q0, e0), (p1, q1, e1) in zip(CONV, CONV[1:]):
        assert e0 * e1 < 0 and abs(e1) < abs(e0) and abs(p0 * q1 - p1 * q0) == 1
    # Lemma 22 search agrees with brute force
    for eps in [Decimal("0.01"), Decimal("1e-4"), Decimal("3e-7"), Decimal("1e-9")]:
        brute = next(q for q in range(1, 10**6) if ceil_(q * DELTA) - q * DELTA < q * eps)
        assert brute == smallest_den_in(eps), eps
    # exact enumeration agrees with brute force on three windows
    for A, B, c in [(1, 20000, Decimal("0.004")), (10**9, 10**9 + 20000, Decimal("1e-3")),
                    (5 * 10**11, 5 * 10**11 + 30000, Decimal("2e-4"))]:
        brute = [q for q in range(A, B) if ceil_(q * DELTA) - q * DELTA < c]
        assert brute == hits(A, B, c), (A, B)
    # [SdW] Section 6.2: K2(91) is about 2.1408e20, and Hercher quotes 1.4784 m delta^m < 2.2e20
    assert Decimal("2.13e20") < upper_bound(91) < Decimal("2.2e20")
    print("self-checks: PASS (convergents, Lemma 22 vs brute force, exact enumeration vs brute force, U(91))")


def sci(x, d=3):
    return f"{Decimal(x):.{d}e}"


def k_table(X0, m_lo=92, m_hi=700):
    """Rows (first m, last m, K): every m-cycle with m in that range has at least K odd members."""
    rows, prev, first = [], None, m_lo
    for m in range(m_lo, m_hi + 1):
        q, _ = exact_survivor(m, X0, 10**40)
        if q != prev:
            if prev is not None:
                rows.append((first, m - 1, prev))
            prev, first = q, m
    rows.append((first, m_hi, prev))
    return rows


def main():
    t0 = time.time()
    self_checks()

    print("\n1) Reproduce [H] Theorem 23: m = 91, X0 = 695 * 2^60, start K > 7e11")
    published = [(47, "6.9e-32", "5.2e15"), (67, "5.1e-36", "3.97e17"), (77, "4.1e-38", "4.64e18"),
                 (82, "2.3e-39", "2.74e19"), (86, "2.3e-40", "7.76e19"), (88, "5.3e-41", "2.05e20"),
                 (91, "1.11e-43", "7.94e21")]
    K, runs = bootstrap(91, 695 * 2**60, 7 * 10**11, stop=upper_bound(91))
    print("   run  m2 (paper/ours)   interval width (paper/ours)    new K (paper/ours)")
    for i, (m2, eps, q) in enumerate(runs[:len(published)]):
        pm2, peps, pq = published[i]
        print(f"   {i+1}    {pm2:>3} / {m2:<3}        {peps:>8} / {sci(eps, 2):<10}       {pq:>7} / {sci(q, 3)}")
    print(f"   final K >= {K:,}  vs  U(91) = {sci(upper_bound(91))}  ->  m = 91 excluded: {K > upper_bound(91)}")

    limits = [("695 * 2^60 (paper, journal)", 695 * 2**60),
              ("704 * 2^60 (paper, arXiv)", 704 * 2**60),
              ("2^71 - 1 (Barina 2025)", 2**71 - 1)]
    print("\n2) Largest M with every m-cycle for 78 <= m <= M ruled out ([SdW]+[H] cover m <= 77)")
    blocker = None
    for label, X0 in limits:
        M_boot = 77
        for m in range(78, 200):
            K, _ = bootstrap(m, X0, sdw_start(m), stop=upper_bound(m))
            if K > upper_bound(m) * (1 + SAFE):
                M_boot = m
            else:
                break
        M_exact, surv = 77, None
        for m in range(78, 200):
            U = upper_bound(m)
            q, n = exact_survivor(m, X0, floor_(U) + 1)
            if q is None:
                M_exact = m
            else:
                surv = (m, q, n, U)
                break
        m, q, n, U = surv
        blocker = (m, q, X0)
        print(f"   X0 = {label:<28} bootstrap: M = {M_boot:<4} exact: M = {M_exact}")
        print(f"        first m not ruled out: m = {m}; K = {q:,} passes every test (U(m) = {sci(U)})")

    m, K, X0 = blocker
    P = ceil_(K * DELTA)
    cyc = Cycle(m, X0)
    i = next(j for j, (_, q, _) in enumerate(CONV) if q == K) if any(q == K for _, q, _ in CONV) else None
    print(f"\n3) What blocks m = {m} at 2^71")
    print(f"   K = {K:,} odd steps, K + L = {P:,} steps in all")
    if i is not None:
        a_next = CONV[i + 1][1] // K
        print(f"   {P}/{K} is a convergent of log2(3); the next partial quotient is {a_next}, "
              f"so 2^{P} is unusually close to 3^{K}")
    print(f"   gap (K+L) - K*delta = {sci(P - K * DELTA)},  Thm 21 only forbids gaps >= {sci(cyc.best_S(K) / (3 * LN2))}")
    for j in (14947, 14948):
        q, _ = exact_survivor(m, j * 2**60, floor_(upper_bound(m)) + 1)
        print(f"   at X0 = {j} * 2^60 ({j / 2048:.2f} * 2^71): m = {m} " + ("survives" if q else "is ruled out"))

    print("\n4) [H] Cor 24 Table 1, the Theorem 21 rows: every m-cycle with m in range has K >= ...")
    print("   paper (X0 = 695 * 2^60): m <= 98: 7.76e19 | m <= 117: 2.74e19 | m <= 276: 4.68e18")
    for label, X0 in (("695 * 2^60", 695 * 2**60), ("2^71 - 1", 2**71 - 1)):
        rows = "  |  ".join(f"{a}-{b}: {sci(q, 3)}" for a, b, q in k_table(X0))
        print(f"   ours, X0 = {label}: {rows}")
    print(f"\n   time {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
