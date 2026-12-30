# entropy_grid.py: h(sigma) in bits per 9/8-step on (c*, 1/16], with brackets
#   h(X_{F'_M}) <= h(L_sigma) <= h(X_{F_M})  (M-step SFT approximations from the kneading sequence alpha(sigma); lang.py),
# plus the renormalized full shifts alpha_n = theta^n(0 1^inf), whose entropy should be exactly 2^-n.
import sys, time
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from fractions import Fraction as Fr
from mpmath import mp, mpf
from kneading import alpha_of, tm, theta, pi_val
from lang import AC, patterns
M = int(sys.argv[1]) if len(sys.argv) > 1 else 1200
out = []
def P(s): print(s, flush=True); out.append(s)
t = tm(8192); cstar = pi_val(t) / 64
P(f"# M = {M}; c* = {mp.nstr(cstar, 16)}")
P("## renormalized full shifts alpha_n = theta^n(0 1^inf) (automaton built from the exact sequence)")
for n in range(3, 8):
    s = [0] + [1] * (M + 10)
    for _ in range(n): s = theta(s)
    s = s[:M + 5]
    lo = AC(patterns(s, M, lower=True)).entropy(iters=60000, tol=1e-15)
    up = AC(patterns(s, M)).entropy(iters=60000, tol=1e-15)
    P(f"n={n}: sigma_n = {mp.nstr(pi_val(s)/64, 16)}  h in [{lo[0]:.10f}, {up[0]:.10f}]   2^-n = {2.0**-n:.10f}  (states {up[1]}, iters {up[2]})")
P("## grid: sigma = c* + d, and a uniform grid up to 1/16")
grid = []
for k in range(14, 5, -1):
    for m in (1, 3):
        grid.append(("c*+%de-%d" % (m, k), cstar + m * mpf(10) ** (-k)))
for v in ["0.06247", "0.062472", "0.062474", "0.062476", "0.062478", "0.06248", "0.062482", "0.062485", "0.06249", "0.062495", "0.0625"]:
    grid.append((v, mpf(v)))
for name, sg in grid:
    t0 = time.time()
    sgr = Fr(mp.nstr(sg, 50))
    al = alpha_of(sgr, M + 5)
    lo = AC(patterns(al, M, lower=True)).entropy(iters=60000, tol=1e-14)
    up = AC(patterns(al, M)).entropy(iters=60000, tol=1e-14)
    k = next((i for i in range(len(al)) if al[i] != t[i]), None)
    P(f"sigma = {mp.nstr(sg, 16):>20s} ({name:>10s}): h in [{lo[0]:.8f}, {up[0]:.8f}]  alpha leaves TM at digit {k}  ({time.time()-t0:.1f}s)")
open("/mnt/project-files/collatz/methods/ai/leads/b98/search/entropy_grid.txt", "w").write("\n".join(out) + "\n")
