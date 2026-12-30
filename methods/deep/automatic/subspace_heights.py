"""
subspace_heights.py -- Question (1): AB-type approximants for Phi(s) and the p-adic subspace theorem
with S = {inf, 2, 3}.

For a repetition W V^w in s (|W| = r, |V| = p, overlap lambda = (w-1)p), the eventually periodic word
W V^inf gives rho = P/Q = Phi(W V^inf) with Q = 3^a (2^p - 3^b) = 3^a 2^p - 3^(a+b)  (two S-units)
and |Phi(s) - rho|_2 <= 2^-(r+wp).  Points x = (3^a 2^p, 3^(a+b), P); linear forms
  v=2: x1, x2, Phi(s)*(x1 - x2) - x3 ;  v=3: x1, x2, x3 ;  v=inf: x1, x2, x3.
Product of the 9 absolute values = 2^-(r+wp) * |P| * |P|_3  (the S-unit parts cancel).
Subspace theorem needs Product <= H^-eps, H = max|x_i|; we print eps = -log2(Product)/log2(H).
We compare with the elementary Lemma B margin  lambda - max(G(t1),G(t2))  (t1 = r, t2 = r+p).
Also checked: v2(Q*Phi(s) - P) >= r + wp.
Run: python3 subspace_heights.py > subspace_heights.txt
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from autolib import (sturmian, alpha_bits, irr, fixed_point, code, random_uniform_morphism,
                     constant_weight_blocks, pairwise_analysis, phi_mod, LOG2_3)

def cval(word):
    c = 0
    for e, u in enumerate(word):
        if u:
            c = 3 * c + (1 << e)
    return c

def v2(z):
    return (z & -z).bit_length() - 1 if z else 10**9

def v3abs_log2(z):
    k = 0
    while z % 3 == 0 and z:
        z //= 3
        k += 1
    return -k * LOG2_3

def analyse(name, s, N=4096, top=10):
    s = np.asarray(s, dtype=np.int8)
    LPF, MARG, WIT, G = pairwise_analysis(s, N)
    sl = [int(v) for v in s]
    PREC = 2 * len(sl) - 64
    PREC = min(PREC, len(sl))
    Phi = phi_mod(sl, PREC)
    rows = []
    for t2 in range(1, N):
        t1 = int(WIT[t2])
        if t1 < 0:
            continue
        lam = 0
        while t2 + lam < len(sl) and sl[t1 + lam] == sl[t2 + lam]:
            lam += 1
        p = t2 - t1
        if p > lam or t1 + p + lam >= PREC:      # want a genuine power V^w (w >= 2 not needed, w > 1)
            continue
        r = t1
        W = sl[:r]
        V = sl[t1:t2]
        a, b = sum(W), sum(V)
        Q = 3 ** a * ((1 << p) - 3 ** b)
        P = (1 << r) * cval(V) - cval(W) * ((1 << p) - 3 ** b)
        prec_ok = v2((Q * Phi - P) % (1 << PREC)) >= r + p + lam
        H = max(abs(3 ** a * (1 << p)), 3 ** (a + b), abs(P))
        logprod = -(r + p + lam) + math.log2(abs(P)) + v3abs_log2(P)
        eps = -logprod / math.log2(H)
        marg = lam - max(G[t1], G[t2])
        rows.append((marg, eps, r, p, lam, math.log2(H), math.log2(abs(P)), prec_ok))
    rows.sort(reverse=True)
    print(f"\n* {name}: {len(rows)} powers W V^w found among margin-witness pairs (t2 < {N})")
    print("   margin(LemmaB)    eps(subspace)   r=|W|   p=|V|  lambda  log2 H   log2|P|  v2(Q Phi-P)>=r+wp")
    for row in rows[:top]:
        print("   %10.1f %15.4f %8d %7d %7d %8.1f %9.1f   %s" % row)
    pos_m = [x for x in rows if x[0] > 0]
    pos_e = [x for x in rows if x[1] > 0]
    print(f"   #rows with margin>0: {len(pos_m)};  #rows with eps>0: {len(pos_e)};  "
          f"#eps>0 but margin<=0: {sum(1 for x in rows if x[1]>0 and x[0]<=0)}")
    best_e = max(rows, key=lambda z: z[1]) if rows else None
    if best_e:
        print(f"   best eps = {best_e[1]:.4f} at r={best_e[2]}, p={best_e[3]}, lambda={best_e[4]} (margin {best_e[0]:.1f})")

LEN = 8192
num, bits = alpha_bits(irr('sqrt3/2'))
analyse("Sturmian slope sqrt3/2", sturmian(num, bits, LEN))
num, bits = alpha_bits(irr('1/sqrt2'))
analyse("Sturmian slope 1/sqrt2", sturmian(num, bits, LEN))
sigma = random_uniform_morphism(64, 2, 2)
x = fixed_point(sigma, 0, LEN // 12 + 2)
blocks = constant_weight_blocks(12, 10, 64, 9)
s = code(x, {a: blocks[a] for a in range(64)})[:LEN]
analyse("random 2-uniform morphism, 64 letters, constant-weight 12-blocks (weight 10)", s)
