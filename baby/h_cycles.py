# Lower bound on the length of a positive H-cycle from a verification bound "all m < 2^X stop".
# H-cycle with kC C-steps, kE E-steps, elements m_i >= 2^X:
#   (3/4)^kC (9/8)^kE prod_E (1 + 1/(9 m_i)) = 1  =>  0 < L ln2 - K ln3 = sum_E ln(1+1/(9m_i)) < kE/(9*2^X),
#   K = kC + 2kE (odd Collatz steps), L = 2kC + 3kE (halvings), s = kC + kE = L - K (H-steps), kE = 2K - L < (2-a)K,
#   a = log2 3.  Hence 0 < L - K a < K*delta,  delta = (2-a)/(9 ln2 2^X).
# f(K) = ceil(K a) - K a.  Records of f (one-sided best approximations from above) = upper Stern-Brocot bounds.
# For K in [q_j, q_{j+1}): f(K) >= f(q_j), so a cycle needs K > f(q_j)/delta.  Usage: python3 h_cycles.py X [X ...]
import sys
from decimal import Decimal as D, getcontext, ROUND_CEILING, ROUND_FLOOR
getcontext().prec = 120
mpf = D
a = D(3).ln() / D(2).ln()
def ceil(x): return x.to_integral_value(rounding=ROUND_CEILING)
def floor(x): return x.to_integral_value(rounding=ROUND_FLOOR)
def log(x, b=None): return D(x).ln() if b is None else D(x).ln() / D(b).ln()

def upper_records(qmax):
    lo, hi = (1, 1), (2, 1)            # 1/1 < a < 2/1, as (p, q)
    recs = [(2, 1)]
    while hi[1] < qmax:
        med = (lo[0] + hi[0], lo[1] + hi[1])
        if D(med[0]) / D(med[1]) > a: hi = med; recs.append(med)
        else: lo = med
    return recs

def check_records_bruteforce(N=200000):
    best, recs = 2, []
    for K in range(1, N):
        f = ceil(K * a) - K * a
        if f < best: best = f; recs.append(K)
    sb = [q for p, q in upper_records(N) if q < N]
    assert recs == sb, (recs[:20], sb[:20])
    return len(recs)

def cycle_bound(X):
    delta = (2 - a) / (9 * D(2).ln() * D(2)**X)
    recs = upper_records(2**(X + 10))
    best = None
    for j in range(len(recs) - 1):
        q, qn = recs[j][1], recs[j + 1][1]
        f = ceil(q * a) - q * a
        lb = max(q, int(floor(f / delta)) + 1)        # smallest admissible K in [q, qn)
        if lb < qn:
            best = lb if best is None else min(best, lb)
    return best

if __name__ == "__main__":
    print("record check vs brute force (K < 2e5):", check_records_bruteforce(), "records agree")
    for X in [int(x) for x in sys.argv[1:]] or [68, 112]:
        K = cycle_bound(X)
        s = int(floor((a - 1) * K)) + 1
        print(f"X={X}: any positive H-cycle has K >= {K} (~2^{float(log(K,2)):.2f}) odd steps, "
              f"s = L-K >= {s} (~{float(s):.3e}) H-steps, total Collatz length L+K >= {int(floor((a+1)*K))+1:.3e}")
