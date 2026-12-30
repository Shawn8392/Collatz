# Independent rough re-run of the "chain" idea for m=92, K=q43, using two-rise maxima
# M(N) computed by the previous worker's residue() (validated vs brute force for N<=18).
import sys, math
sys.path.insert(0, "/tmp/cc_scripts")
from tworise import residue
from fractions import Fraction
d = math.log(3)/math.log(2)
K92 = 205632218873398596256
K101 = 77692117359936589403
Lam92 = 8.900755e-23
Ub = 22470003712282620694381
print("Ub*Lambda =", Ub*Lam92, " log2(Ub+1) =", math.log2(Ub+1), " 4753/64 =", 4753/64)
cache = {}
def M(N):
    if N not in cache:
        cache[N] = residue(N)[0]
    return cache[N]
def chain(x0, m, Ncap):
    xs = [x0, d*x0]
    for t in range(2, m):
        a = d*xs[-1]
        N = math.ceil(xs[-2])
        if N <= Ncap:
            b = xs[-2] + (d-1)*M(N) - 2 + 1e-9
            a = min(a, b)
        xs.append(a)
    return xs
for m, K in ((92, K92), (101, K101)):
    for Ncap in (0, 120, 200, 320):
        xs = chain(4753/64, m, Ncap)
        print("m=%d Ncap=%d  sum x_t = %.4e  K = %.4e  ratio = %.4f" % (m, Ncap, sum(xs), K, sum(xs)/K), flush=True)
print("M values used:", sorted(cache.items()))
