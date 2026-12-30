# Correlation test: Krasikov-Lagarias optimal weights c_k^m (m mod 3^k, m = 2 mod 3), from the cone
# Perron-Frobenius reformulation in /tmp/collatz_scripts/kl_pf.py, versus Tao's Syracuse distribution
# P_k(b) = P(Syrac(Z/3^k) = b).  Both live on residues mod 3^k; Tao's 2020 blog post links
# equidistribution of Syrac (beta = 1) to KL-type exponents gamma -> 1.  Is the LP "learning" Syrac?
import math, sys
import numpy as np

def build(k):
    N = 3**k; Nk1 = 3**(k-1)
    m = np.arange(2, N, 3, dtype=np.int64)
    pos = -np.ones(N, dtype=np.int64); pos[m] = np.arange(len(m))
    i4 = pos[(4*m) % N]
    r9 = m % 9
    A2 = np.where(r9 == 2)[0]; t2 = ((4*m[A2]-2)//3) % Nk1
    A8 = np.where(r9 == 8)[0]; t8 = ((2*m[A8]-1)//3) % Nk1
    lifts = lambda t: np.stack([pos[t], pos[t+Nk1], pos[t+2*Nk1]])
    return m, (len(m), i4, A2, lifts(t2), A8, lifts(t8))

alpha = math.log2(3)
def F(c, lam, S):
    n, i4, A2, L2, A8, L8 = S
    out = lam**-2 * c[i4]
    out[A2] += lam**(alpha-2) * c[L2].min(axis=0)
    out[A8] += lam**(alpha-1) * c[L8].min(axis=0)
    return out

def eigvec(k, lam, iters=20000):
    m, S = build(k)
    c = np.ones(S[0])
    for _ in range(iters):
        f = F(c, lam, S); q = f / c
        c = 0.5 * (c + f / (0.5 * (q.min() + q.max()))); c /= c.max()
    q = F(c, lam, S) / c
    return m, c, q.min(), q.max()

def syrac(k, A=72):
    P = np.ones(1)
    for n in range(k):
        N1 = 3**(n+1); N0 = 3**n
        y = np.arange(N1, dtype=np.int64); new = np.zeros(N1)
        for a in range(1, A+1):
            t = (pow(2, a, 3*N1) * y) % (3*N1); ok = (t % 3) == 1
            new[ok] += 0.5**a * P[(((t-1)//3) % N0)[ok]]
        P = new
    return P

def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return np.corrcoef(rx, ry)[0, 1]

lamk = {6: 1.6944520, 7: 1.7201909, 8: 1.7449635, 9: 1.7615325}
if __name__ == "__main__":
  for k in [6, 7, 8, 9]:
      m, c, qlo, qhi = eigvec(k, lamk[k])
      P = syrac(k); N = 3**k
      cands = {"P(m)": P[m], "P(-m)": P[(-m) % N], "P(2m)": P[(2*m) % N], "P(m/2)": P[(m * pow(2, -1, N)) % N],
               "P(-2m)": P[(-2*m) % N], "P(-m/2)": P[(-m * pow(2, -1, N)) % N]}
      line = ", ".join(f"{name}: pearson(log) {np.corrcoef(np.log(c), np.log(v))[0,1]:+.3f} spearman {spearman(c, v):+.3f}" for name, v in cands.items())
      print(f"k={k} (q in [{qlo:.6f},{qhi:.6f}]): c range {c.min():.4f}..1 ; {line}", flush=True)
