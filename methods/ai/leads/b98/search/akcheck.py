# akcheck.py (agent b98search): real-side test of b98proof's A_K reduction.  Claim (b98proof, obstruction.py): the aligned
# Thue-Morse block shift tau^K({0,1}^N) lies in X_sigma iff sigma >= rho_K := f(T_K Tbar_K^inf)/8 (= my sigma_K).
# Test: (1) every aligned tau^K word (exhaustive up to J blocks, plus 300 random words of length ~1400) is ACCEPTED by the
# lower automaton F'_M of L_sigma (sufficient for membership) at sigma = rho_K and at the grid points above c*;
# (2) at sigma = rho_K - 1e-20 the word T_K Tbar_K^m is REJECTED by the upper automaton F_M (necessary condition);
# (3) for the grid points sigma in (c*, 1/16]: K(sigma) = min{K: rho_K <= sigma}; tau^{K(sigma)} accepted, tau^{K(sigma)-1} not.
import sys, random, itertools
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from fractions import Fraction as Fr
from kneading import alpha_of, theta
from lang import AC, patterns
z = Fr(8, 9)
def tmb(K): return [bin(i).count("1") & 1 for i in range(2 ** K)]
def rho(K):
    T = tmb(K); Tb = [1 - c for c in T]; M = len(T)
    a = sum(Fr(c) * z ** k for k, c in enumerate(T)) / 9
    b = sum(Fr(c) * z ** k for k, c in enumerate(Tb)) / 9 / (1 - z ** M)
    return (a + z ** M * b) / 8
def accepts(ac, w):
    v = 0
    for c in w:
        v = ac.go[v][c]
        if not ac.alive[v]: return False
    return True
def blockword(K, y):
    T = tmb(K); Tb = [1 - c for c in T]
    return [c for b in y for c in (Tb if b else T)]
M = 1600
out = []
def P(s): print(s, flush=True); out.append(s)
rnd = random.Random(1)
def test_family(sig, K, label, ntrials=300, L=1400):
    al = alpha_of(sig, M + 5)
    lo = AC(patterns(al, M, lower=True)); up = AC(patterns(al, M))
    Mb = 2 ** K; Jex = max(1, min(12, 96 // Mb))
    ex = all(accepts(lo, blockword(K, y)) for J in range(1, Jex + 1) for y in itertools.product((0, 1), repeat=J))
    rw = [blockword(K, [rnd.randint(0, 1) for _ in range(L // Mb)]) for _ in range(ntrials)]
    ra = sum(accepts(lo, w) for w in rw)
    ru = sum(accepts(up, w) for w in rw)
    # adversarial: the extremal word T_K Tbar_K^m and its complement, and T_K^m
    T = tmb(K); Tb = [1 - c for c in T]
    ext = {"T Tbar^m": T + Tb * (L // Mb), "Tbar T^m": Tb + T * (L // Mb), "T^m": T * (L // Mb)}
    exs = {k: (accepts(lo, w), accepts(up, w)) for k, w in ext.items()}
    P(f"{label}: tau^{K} exhaustive (J <= {Jex} blocks) accepted by lower aut: {ex}; random L~{L}: lower {ra}/{ntrials}, "
      f"upper {ru}/{ntrials}; extremal (lower,upper): {exs}")
    return ex, ra, ru
cstar = Fr(1, 16) - Fr(1, 144) * Fr(1)  # placeholder (not used)
P("## (1)-(2) at sigma = rho_K and rho_K - 1e-20")
for K in (3, 4, 5, 6):
    r = rho(K)
    test_family(r, K, f"K={K} sigma=rho_K={float(r):.15f}")
    test_family(r - Fr(1, 10 ** 20), K, f"K={K} sigma=rho_K-1e-20")
P("## (3) grid points above c*: K(sigma) = min{K: rho_K <= sigma}")
cst = 0.0624692535712157
rhos = {K: rho(K) for K in range(2, 9)}
for d in ("1e-14", "1e-12", "1e-9", "1e-8", "3e-7", "1e-6", "3e-6"):
    sig = Fr(cst) + Fr(d)
    K = min(k for k in rhos if rhos[k] <= sig)
    test_family(sig, K, f"sigma=c*+{d}: K(sigma)={K}", ntrials=100)
    test_family(sig, K - 1, f"sigma=c*+{d}: K(sigma)-1={K-1}", ntrials=100)
open("/mnt/project-files/collatz/methods/ai/leads/b98/search/akcheck.txt", "w").write("\n".join(out) + "\n")
