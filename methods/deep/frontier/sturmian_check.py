# sturmian_check.py  (agent "frontier", 23 Dec 2026)
# Checks the combinatorial step of the Sturmian proposition in frontier.md:
#   for a Sturmian word w of slope theta (lower mechanical, intercept rho) and a convergent denominator q_n,
#   there is t <= q_n + q_(n+1) + 1 with LCP(t, t+q_n) >= q_(n+1) - 2      (three-gap + best approximation).
# Then, with the shadowing lemma, a positive integer of l0 bits following w violates
#   LCP <= 1 + max(g q_n + l_t, 0.585 a)  at that (t, q_n) as soon as (1-g) q_(n+1) > 2 g q_n + l0 + O(1).
import math
import numpy as np

def sturmian(theta, rho, n):
    k = np.arange(n + 1); f = np.floor(k * theta + rho)
    return (f[1:] - f[:-1]).astype(np.int8)

def cf_value(pq):
    x = pq[-1]
    for a in reversed(pq[:-1]): x = a + 1.0 / x
    return x

def cf_expand(x, n):
    out = []
    for _ in range(n):
        a = int(math.floor(x)); out.append(a); x = 1.0 / (x - a)
    return out

if __name__ == "__main__":
    rng = np.random.default_rng(2)
    phi = (1 + math.sqrt(5)) / 2
    L3 = math.log2(3)
    for cf in ([1, 1, 1, 2], [1, 2], [1, 3], [1, 7], [1, 19], [1, 1, 3, 1, 4, 1, 5, 1, 6]):
        th = 1.0 / cf_value(cf + [phi]); g = th * L3 - 1
        a = cf_expand(1.0 / th, 30)                  # theta = [0; a0, a1, ...]
        q = [1, a[0]]
        for k in range(1, 25): q.append(a[k] * q[-1] + q[-2])
        N = 400000
        ok = bad = 0; worst = []
        for trial in range(5):
            w = sturmian(th, rng.random(), N)
            for i in range(1, len(q) - 1):
                qn, qn1 = q[i], q[i + 1]
                if qn < 3 or qn + 2 * qn1 + 5 > N: continue
                E = (w[:-qn] == w[qn:]); n = len(E); tt = np.arange(n)
                nxt = np.minimum.accumulate(np.where(E, n, tt)[::-1])[::-1]
                R = nxt - tt
                T0 = qn + qn1 + 2
                hit = np.flatnonzero(R[:T0] >= qn1 - 2)
                if len(hit): ok += 1; worst.append(hit[0] / qn1)
                else: bad += 1
        print(f"theta={th:.5f} (cf {a[:8]}...), g={g:+.4f}: claim holds in {ok} cases, fails in {bad}; "
              f"first good t / q_(n+1): max {max(worst):.3f}, mean {np.mean(worst):.3f}; "
              f"violation needs q_(n+1)/q_n > 2g/(1-g) = {2*g/(1-g):.3f} (g < 1/3: always)")
