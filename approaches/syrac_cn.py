# Tao (blog, 25 Jan 2020): c_n = min over b in Z/3^n, 3 not| b, of P(Syrac(Z/3^n) = b).
# Lemma 2 there: c_{n1+n2-1} >= c_{n1} c_{n2}, so beta = lim -log_3(c_n)/n satisfies
# beta <= -log_3(c_{n+1})/n for every n (Fekete). Conjecture: beta = 1.
# Distribution recursion: S_{n+1} = 2^{-a} (3 S'_n + 1) mod 3^{n+1}, a ~ Geom(2) (P(a=k) = 2^-k).
# So P_{n+1}(y) = sum_{a>=1, 2^a y = 1 mod 3} 2^-a P_n((2^a y - 1)/3 mod 3^n).
# Truncating at a <= A only drops nonnegative terms, so the computed values are lower bounds
# (up to float rounding) on the true probabilities; the dropped mass is at most 2^-A.
import numpy as np, sys, math, time
A = 72
nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
P = np.ones(1)            # n = 0: Z/1
print(" n   c_n*3^n     -log3(c_n)/n   rigorous-ish beta bound -log3(c_n)/(n-1)   max_b P*3^n   [sec]")
for n in range(0, nmax):
    t0 = time.time()
    N1 = 3 ** (n + 1); N0 = 3 ** n
    y = np.arange(N1, dtype=np.int64)
    new = np.zeros(N1)
    for a in range(1, A + 1):
        t = (pow(2, a, 3 * N1) * y) % (3 * N1)   # 2^a y mod 3^(n+2), so (t-1)/3 is exact mod 3^(n+1)
        ok = (t % 3) == 1
        x = ((t - 1) // 3) % N0
        new[ok] += 0.5 ** a * P[x[ok]]
    P = new
    m = n + 1
    unit = (y % 3) != 0
    cn = P[unit].min()
    s = P.sum()
    bound = -math.log(cn, 3) / (m - 1) if m > 1 else float('nan')
    print(f"{m:2d}  {cn * 3**m:.6f}   {-math.log(cn, 3)/m:.5f}        {bound:.5f}                              {P.max()*3**m:.4f}   mass={s:.15f} [{time.time()-t0:.1f}s]", flush=True)
