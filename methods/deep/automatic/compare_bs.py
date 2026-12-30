"""
compare_bs.py -- does the p-adic subspace theorem (S = {inf,2,3}) exclude anything that Lemma B does not?

For a repetition (t1 = r, t2 = r+p, overlap lambda) in s, rho = Phi(W V^inf) = P/Q, Q = 3^a (2^p - 3^b),
|Phi(s) - rho|_2 <= 2^-(t2+lambda).
  Lemma B (Liouville for a rational target n/1):   need  D_B := t2 + lambda - log2(|Q| + |P|)  >  log2|n| + O(1)
  subspace theorem (AB-type, nine forms):          need  D_S := t2 + lambda - log2(|P| |P|_3)  >=  eps * log2 H
(D_B is computed with the REDUCED fraction P/Q; D_S with the nine-form product, which removes 3-powers from P.)
D_S - D_B = log2((|Q|+|P|)/|P|) for reduced fractions prime to 3, so the subspace hypothesis can be weaker only when
|P| << |Q|; but D_S needs eps*log2 H ~ eps*(1+gamma)*t2, D_B only log2|n| + O(log t2).  We list, over all margin-witness repetitions with t2 < 4096, the minimum of
log2|P| - log2|Q| and v3(P), and count repetitions with eps >= 0.05 but D_B < 20 ('subspace-only' cases).
Run: python3 compare_bs.py > compare_bs.txt
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from autolib import (sturmian, alpha_bits, irr, fixed_point, code, thue_morse, primitive_uniform_morphism,
                     constant_weight_blocks, pairwise_analysis, phi_mod, LOG2_3)

def cval(word):
    c = 0
    for e, u in enumerate(word):
        if u:
            c = 3 * c + (1 << e)
    return c

def v3(z):
    k = 0
    while z and z % 3 == 0:
        z //= 3
        k += 1
    return k

TMIN = 64        # both criteria are asymptotic; ignore repetitions with t2 < 64

def analyse(name, s, N=4096):
    s = np.asarray(s, dtype=np.int8)
    LPF, MARG, WIT, G = pairwise_analysis(s, N)
    sl = [int(v) for v in s]
    rows = []
    for t2 in range(1, N):
        t1 = int(WIT[t2])
        if t1 < 0:
            continue
        lam = 0
        while t2 + lam < len(sl) and sl[t1 + lam] == sl[t2 + lam]:
            lam += 1
        if lam == 0:
            continue
        r, p = t1, t2 - t1
        W, V = sl[:r], sl[t1:t2]
        a, b = sum(W), sum(V)
        D = (1 << p) - 3 ** b
        Q = 3 ** a * D
        P = (1 << r) * cval(V) - cval(W) * D
        if P == 0:
            continue
        if t2 < TMIN:
            continue
        g = math.gcd(P, Q)
        Pr, Qr = abs(P) // g, abs(Q) // g          # Liouville must use the reduced fraction
        lP, lQ = math.log2(Pr), math.log2(Qr)
        k3 = v3(P)
        H = max(3 ** a * (1 << p), 3 ** (a + b), abs(P))
        lH = math.log2(H)
        DB = t2 + lam - math.log2(Qr + Pr)
        DS = t2 + lam - (math.log2(abs(P)) - k3 * LOG2_3)
        rows.append((t2, lam, lP - lQ, v3(Pr), DB, DS, DS / lH))
    ratio_min = min(x[2] for x in rows)
    k3max = max(x[3] for x in rows)
    sub_only = [x for x in rows if x[6] >= 0.05 and x[4] < 20]
    big = [x for x in rows if x[4] >= 20]
    print(f"\n* {name}: {len(rows)} repetitions (margin witnesses, t2 < {N})")
    print(f"   (reduced fractions, t2 >= {TMIN}) min log2|P| - log2|Q| = {ratio_min:+.3f};  max v3(P_reduced) = {k3max};  "
          f"max (D_S - D_B) = {max(x[5]-x[4] for x in rows):.3f} bits")
    print(f"   repetitions with D_B >= 20 (Lemma B bites for |n| < 2^20): {len(big)};  max D_B = {max(x[4] for x in rows):.1f}; "
          f"max eps = {max(x[6] for x in rows):.3f}")
    print(f"   'subspace-only' repetitions (eps >= 0.05 but D_B < 20): {len(sub_only)}" +
          (f"; e.g. (t2, lambda, eps, D_B) = {[(x[0], x[1], round(x[6],3), round(x[4],1)) for x in sub_only[:4]]}" if sub_only else ""))

LEN = 8192
num, bits = alpha_bits(irr('sqrt3/2'))
analyse("Sturmian slope sqrt3/2 (Lemma B excludes)", sturmian(num, bits, LEN))
tm = thue_morse(LEN)
B8 = {0: [1, 1, 1, 0, 1, 1, 1, 1], 1: [1, 1, 1, 1, 1, 0, 1, 1]}
analyse("Thue-Morse, 8-blocks of weight 7 (Lemma B excludes)", code(list(tm[:LEN // 8 + 1]), B8)[:LEN])
for (A, k, L, c, seed) in [(4, 2, 8, 7, 11), (64, 2, 12, 10, 2)]:
    sigma = primitive_uniform_morphism(A, k, seed)
    x = fixed_point(sigma, 0, LEN // L + 2)
    blocks = constant_weight_blocks(L, c, A, seed + 7)
    s = code(x, {a: blocks[a] for a in range(A)})[:LEN]
    analyse(f"primitive {k}-uniform morphism, {A} letters (Lemma B does NOT exclude)", s)
