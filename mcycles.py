"""Idea 3: the m-cycle method (Steiner 1977, Simons and de Weger 2005, Hercher 2023), basic version.

Run:  python3 mcycles.py      (pure Python, under a second)

An m-cycle is a cycle of T with m local minima n_1..n_m. K = odd steps, L = even steps.

LOWER bound on K (Hercher 2023, Thm 16 + Remark 7). Around the cycle,
    2^(K+L) = product over odd members x of (3 + 1/x),
so  0 < (K+L) - K*log2(3) <= (1/(3 ln 2)) * (sum over odd x of 1/x).
The odd members after the local minimum n_i grow by at least 3/2 per step, so their
reciprocals sum to less than 3/n_i <= 3/X0. That gives
    0 < (K+L) - K*log2(3) < m / (X0 ln 2) = B(m),
where X0 is the verification bound (every n < X0 reaches 1). The smallest K allowed is the
first Stern-Brocot upper approximation p/q of log2(3) with p - q*log2(3) < B(m).

UPPER bound on K (Simons and de Weger, Acta Arith. 117 (2005); preprint v1.44 (2010), Theorem 3(d)):
K < 1.3993 * m * delta^m for 78 <= m <= 90 and K < 1.4784 * m * delta^m for 91 <= m <= 515 619,
delta = log2(3). It rests on Rhin's lower bound for |x log 2 - y log 3| (transcendence theory).
They state no such formula below m = 78; m <= 77 is settled in the literature (SdW 2010, Hercher 2023),
so this script only tests m >= 78.

If the lower bound beats the upper bound, no m-cycle exists. This basic version omits
Hercher's sharper Theorem 21, which is what pushes the published result to m >= 92.
"""

from decimal import Decimal, getcontext

getcontext().prec = 150
LN2, LN3 = Decimal(2).ln(), Decimal(3).ln()
DELTA = LN3 / LN2


def upper_approximations(qmax=10**40):
    lp, lq, up, uq = 1, 1, 2, 1
    out = [(up, uq)]
    while True:
        mp, mq = lp + up, lq + uq
        if mq > qmax:
            return out
        if Decimal(mp) > DELTA * mq:
            up, uq = mp, mq
            out.append((up, uq))
        else:
            lp, lq = mp, mq


APPROX = upper_approximations()


def k_lower(m, X0):
    """Smallest K with ceil(K*delta) - K*delta < m/(X0 ln 2): every m-cycle has at least this many odd steps."""
    B = Decimal(m) / (Decimal(X0) * LN2)
    for p, q in APPROX:
        if Decimal(p) - q * DELTA < B:
            return q
    raise ValueError("increase qmax")


def k_upper(m):
    """Simons-de Weger Theorem 3(d): every m-cycle has K below this. None outside its range."""
    if 78 <= m <= 90:
        return Decimal("1.3993") * m * DELTA**m
    if 91 <= m <= 515619:
        return Decimal("1.4784") * m * DELTA**m
    return None


def excluded_up_to(X0, mmax=400):
    """Largest M such that every 78 <= m <= M is ruled out by k_lower > k_upper (77 if none)."""
    M = 77
    for m in range(78, mmax + 1):
        if k_lower(m, X0) > k_upper(m):
            M = m
        else:
            break
    return M


def main():
    print(f"log2(3) = {str(DELTA)[:42]}...")
    for label, X0 in [("5 * 2^60", 5 * 2**60), ("2^68", 2**68), ("704 * 2^60", 704 * 2**60),
                      ("2^71 (Barina 2025)", 2**71)]:
        M = excluded_up_to(X0)
        verdict = f"rules out 78 <= m <= {M}" if M > 77 else "rules out no m >= 78"
        print(f"X0 = {label:>20}: basic method {verdict}  (m <= 77: literature)")
    print()
    X0 = 2**71
    print("At X0 = 2^71:   m   lower bound on K        upper bound on K")
    for m in (78, 80, 82, 83, 85, 88, 90, 91, 92):
        lo, hi = k_lower(m, X0), k_upper(m)
        print(f"{m:>17}   {lo:<22,}  {float(hi):.4e}   {'ruled out' if lo > hi else 'not ruled out'}")


if __name__ == "__main__":
    main()
