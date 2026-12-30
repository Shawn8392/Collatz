# overlap regime (q*sigma >= 1/2): every f in [0,1] continues, so a word is admissible iff the L-process never blocks a 0
# (needs L <= q sigma) and the R-process never blocks a 1 (needs R >= 1 - q sigma).  Exact DP over (L,R) pairs.
import sys, math, time
from fractions import Fraction as Fr
def run(p, q, sigma, N, tmax):
    a0, a1 = q * sigma, 1 - q * sigma
    layer = {(Fr(0), Fr(1)): 1}; out = []; t0 = time.time()
    for n in range(1, N + 1):
        new = {}
        for (L, R), c in layer.items():
            if L <= a0:   # s = 0
                st = (p * L / q, p * min(R, a0) / q); new[st] = new.get(st, 0) + c
            if R >= a1:   # s = 1
                st = ((p * max(L, a1) - 1) / q, (p * R - 1) / q); new[st] = new.get(st, 0) + c
        layer = new; out.append((n, sum(layer.values()), len(layer)))
        if time.time() - t0 > tmax: break
    return out
p, q = int(sys.argv[1]), int(sys.argv[2])
for sg in sys.argv[4:]:
    s = Fr(sg); res = run(p, q, s, 400, float(sys.argv[3]))
    n, c, ns = res[-1]; n2, c2, _ = res[len(res) // 2 - 1]
    print(f"p/q={p}/{q} sigma={sg} ({float(s):.5f}): reached n={n}, words={c:.4g}, states={ns}; "
          f"log2(words)/n={math.log2(c)/n:.4f}; slope n/2..n = {math.log2(c/c2)/(n-n2):.4f}")
    for k in (10, 20, 30, 40, 60, 80, 120, 160):
        if k <= n:
            m, cc, nn = res[k - 1]; print(f"     n={m:4d} words={cc:.6g} states={nn}")
