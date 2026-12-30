"""
mahler_check.py -- the Mahler-function structure of Phi(s) for constant-weight codings of automatic words.

Claim (automatic.md, "Mahler route"): let x = sigma(x) be the fixed point of a k-uniform morphism on A letters
and s = tau(x), tau(a) a word of length L and weight w (same L, w for every letter, tau injective).  Then
   Phi(s) = sum_q phi(x_q) alpha^q   in Z_2,    alpha = 2^L / 3^w,
   phi(a) = - sum_{j<L, tau(a)_j=1} 2^j 3^-(1 + #1s in tau(a)[0,j)),
and g_a(z) = sum_{q: x_q=a} z^q satisfy the Mahler system g(z) = M(z) g(z^k), M(z)_{a,b} = sum_{j: sigma(b)_j=a} z^j.
So Phi(s) = h(alpha) with h = sum_a phi(a) g_a a transcendental k-Mahler function (Fatou: finitely many
coefficient values, not eventually periodic), evaluated at a point with |alpha|_2 = 2^-L < 1 (and |alpha|_inf < 1).
Checks:
 (a) the identity Phi(s) = sum phi(x_q) alpha^q mod 2^NB, and the Mahler relation g_a(alpha) = sum_b M_ab(alpha) g_b(alpha^k);
 (b) regularity of alpha: det M(alpha^(k^l)) != 0 for ALL l >= 0  (rigorous: small l by det mod primes, large l by a
     2-adic argument: det M(z) = z^e u(z), |coeffs| <= k^A (Hadamard+Cauchy), so v2(u(0)) <= A log2 k < L k^l);
 (c) 2-adic rational reconstruction of Phi(s) mod 2^NB (shortest lattice vector ~ 2^(NB/2) for a 'random' 2-adic
     number; a rational of height H would give a vector of length <= H);
 (d) the real and 2-adic sums of the SAME series differ: on an integer orbit, n + S_t = 2^-G(t) u_t exactly, so the
     2-adic limit is -n while the real partial sums tend to kappa - n, kappa = lim 2^-G(t) u_t > n.
Run: python3 mahler_check.py > mahler_check.txt   (about 1 minute)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction
from autolib import (primitive_uniform_morphism, fixed_point, constant_weight_blocks, code, thue_morse,
                     phi_mod, parity_seq_int, LOG2_3)

NB = 4096                      # 2-adic precision in bits
MOD = 1 << NB
INV3 = pow(3, -1, MOD)

def block_phi(block):
    """phi(a) as a 2-adic integer mod 2^NB (and as an exact Fraction)."""
    acc = Fraction(0)
    ones = 0
    for j, b in enumerate(block):
        if b:
            acc -= Fraction(1 << j, 3 ** (ones + 1))
            ones += 1
    return acc

def frac_mod(fr):
    return (fr.numerator * pow(fr.denominator, -1, MOD)) % MOD

def det_mod_p(Mint, p):
    """determinant of an integer matrix mod prime p (numpy int64, p < 2^31)."""
    a = (np.array(Mint, dtype=np.int64) % p).copy()
    n = a.shape[0]
    det = 1
    for c in range(n):
        piv = None
        for r in range(c, n):
            if a[r, c] % p:
                piv = r
                break
        if piv is None:
            return 0
        if piv != c:
            a[[c, piv]] = a[[piv, c]]
            det = (-det) % p
        det = (det * int(a[c, c])) % p
        inv = pow(int(a[c, c]), p - 2, p)
        rows = slice(c + 1, n)
        factors = (a[rows, c] * inv) % p
        a[rows, c:] = (a[rows, c:] - (factors[:, None] * a[c, c:][None, :]) % p) % p
    return det

def M_at(sigma, A, k, zval, p):
    """M(z) mod p evaluated at z = zval (an integer residue mod p)."""
    Mm = np.zeros((A, A), dtype=np.int64)
    zp = [pow(zval, j, p) for j in range(k)]
    for b in range(A):
        for j, a in enumerate(sigma[b]):
            Mm[a, b] = (Mm[a, b] + zp[j]) % p
    return Mm

def rational_reconstruction_log2(xi, nbits):
    """Lagrange-Gauss reduction of the lattice {(P,Q): P = xi*Q mod 2^nbits}; returns log2 of shortest vector."""
    u = (1 << nbits, 0)
    v = (xi % (1 << nbits), 1)
    def n2(w): return w[0] * w[0] + w[1] * w[1]
    if n2(u) < n2(v):
        u, v = v, u
    while True:
        # make v the shorter one, reduce u by v
        dot = u[0] * v[0] + u[1] * v[1]
        nv = n2(v)
        m = (2 * dot + nv) // (2 * nv)      # round(dot/nv)
        u = (u[0] - m * v[0], u[1] - m * v[1])
        if n2(u) >= nv:
            break
        u, v = v, u
    return 0.5 * math.log2(n2(v))

def run_case(name, sigma, A, k, blocks, L, w):
    nq = NB // L + 2
    x = fixed_point(sigma, 0, nq * k + 2)
    s = code(x[:nq], {a: blocks[a] for a in range(A)})
    s = [int(b) for b in s]
    PhiS = phi_mod(s, NB)
    alpha = (pow(2, L, MOD) * pow(INV3, w, MOD)) % MOD
    phis = [frac_mod(block_phi(blocks[a])) for a in range(A)]
    # (a1) series identity
    acc, apow = 0, 1
    for q in range(nq):
        acc = (acc + phis[x[q]] * apow) % MOD
        apow = (apow * alpha) % MOD
    ok_series = (acc == PhiS)
    # (a2) Mahler relation g_a(alpha) = sum_b M_ab(alpha) g_b(alpha^k), all mod 2^(NB) (truncation exact: alpha^q = 0 mod 2^NB for q*L >= NB)
    def gvals(beta, nterms):
        g = [0] * A
        bp = 1
        for q in range(nterms):
            g[x[q]] = (g[x[q]] + bp) % MOD
            bp = (bp * beta) % MOD
            if bp == 0:
                break
        return g
    g1 = gvals(alpha, nq)
    alphak = pow(alpha, k, MOD)
    g2 = gvals(alphak, nq)
    ok_mahler = True
    apows = [pow(alpha, j, MOD) for j in range(k)]
    for a in range(A):
        rhs = 0
        for b in range(A):
            for j, c in enumerate(sigma[b]):
                if c == a:
                    rhs = (rhs + apows[j] * g2[b]) % MOD
        if rhs != g1[a]:
            ok_mahler = False
            break
    # (b) regularity of alpha
    bound_bits = A * math.log2(k)          # v2(u(0)) <= log2|u(0)| <= A log2 k
    lmax = 0
    while L * k ** lmax <= bound_bits:
        lmax += 1
    primes = [2147483629, 2147483587, 2147483579]
    reg_small = []
    for l in range(lmax + 1):
        good = False
        for p in primes:
            beta = (pow(2, L * k ** l, p) * pow(pow(3, w * k ** l, p), p - 2, p)) % p
            if det_mod_p(M_at(sigma, A, k, beta, p), p) != 0:
                good = True
                break
        reg_small.append(good)
    regular = all(reg_small)
    # (c) rational reconstruction
    rr = {nb: rational_reconstruction_log2(PhiS % (1 << nb), nb) / nb for nb in (512, 1024, 2048, 4096)}
    print(f"\n* {name}: A={A}, k={k}, block length L={L}, weight w={w}, alpha = 2^{L}/3^{w} "
          f"(|alpha|_inf = 2^{L - w * LOG2_3:+.2f}, |alpha|_2 = 2^-{L})")
    print(f"   (a) Phi(s) == sum phi(x_q) alpha^q mod 2^{NB}: {ok_series};  Mahler relation g(alpha) = M(alpha) g(alpha^k): {ok_mahler}")
    print(f"   (b) det M(alpha^(k^l)) != 0 mod a prime for l = 0..{lmax}: {reg_small}; for l > {lmax}: "
          f"L k^l > A log2 k = {bound_bits:.0f} >= v2(u(0)) => nonzero.  alpha REGULAR: {regular}")
    print("   (c) log2(shortest vector)/N for P = Phi(s) Q mod 2^N: " +
          ", ".join(f"N={nb}: {v:.4f}" for nb, v in rr.items()) + "   (0.5 = generic; rational of height H gives <= log2(H)/N)")
    return ok_series and ok_mahler

print(f"2-adic precision NB = {NB} bits")
cases = []
# Thue-Morse with the constant-weight 8-blocks
sig_tm = {0: [0, 1], 1: [1, 0]}
B8 = {0: [1, 1, 1, 0, 1, 1, 1, 1], 1: [1, 1, 1, 1, 1, 0, 1, 1]}
run_case("Thue-Morse, 8-blocks of weight 7 (excluded by Lemma B too)", sig_tm, 2, 2, B8, 8, 7)
for (A, k, L, c, seed) in [(4, 2, 8, 7, 11), (64, 2, 12, 10, 2), (64, 4, 12, 10, 3), (256, 2, 16, 13, 4)]:
    sigma = primitive_uniform_morphism(A, k, seed)
    blocks = constant_weight_blocks(L, c, A, seed + 7)
    run_case(f"primitive {k}-uniform morphism, {A} letters (NOT excluded by Lemma B, see excluded.txt)",
             sigma, A, k, {a: blocks[a] for a in range(A)}, L, c)

# (d) real vs 2-adic sums of the same series on actual integer orbits
print("\n(d) real vs 2-adic value of the partial sums S_t = sum_{d_i<t} 2^d_i 3^-(i+1) along integer orbits")
def partial_sums(n, tmax, report):
    u, a = n, 0
    S = Fraction(0)
    ok = True
    rows = []
    for t in range(1, tmax + 1):
        if u & 1:
            S += Fraction(1 << (t - 1), 3 ** (a + 1))
            a += 1
            u = (3 * u + 1) // 2
        else:
            u //= 2
        if n + S != Fraction((1 << t) * u, 3 ** a):        # exact identity n + S_t = 2^-G(t) u_t
            ok = False
            break
        if t in report or u == 1:
            twoadic_ok = ((S.numerator * pow(S.denominator, -1, 1 << t)) + n) % (1 << t) == 0
            rows.append((t, a * LOG2_3 - t, float(S), twoadic_ok, u.bit_length()))
        if u == 1:
            break
    return ok, rows
random.seed(7)
for label, n, tmax, rep in [("n = 2^400 - 1 (orbit grows for 400 steps, parity 1^400)", (1 << 400) - 1, 400, (10, 100, 200, 400)),
                            ("n = random 400-bit integer (orbit decays to 1)", random.getrandbits(400) | (1 << 399) | 1, 4000, (50, 400, 1600))]:
    ok, rows = partial_sums(n, tmax, rep)
    print(f"   {label}: exact identity n + S_t = 2^t u_t / 3^a_t holds for every t: {ok}")
    for (t, G, Sr, tw, ub) in rows:
        print(f"      t={t:5d}  G(t)={G:8.1f}  log2 u_t={ub:4d}  real S_t = {Sr:.6g}   S_t == -n (mod 2^t): {tw}")
print("   => along a growing stretch the real partial sums converge (here to kappa - n = 1, kappa = lim 2^-G(t) u_t),")
print("      while the 2-adic ones converge to -n. The two completions of one series of rationals are unrelated, so")
print("      irrationality of the real limit (Lopez-Stoll 2021) says nothing about the 2-adic value Phi(s).")
