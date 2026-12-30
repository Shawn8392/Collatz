#!/usr/bin/env python3
"""Test 2 (transfer.md): integer points of the A_K Cantor sets at height H.
X_K = 2-adic points whose T-parity word lies in {B0,B1}^N, B0=beta(T_K), B1=beta(Tbar_K),
beta: 0->110, 1->101, T_K = Thue-Morse prefix of length 2^K (K=0: blocks 110,101).
Depth-k approximant = 2^k residue classes mod 2^{Lk}, L = 3*2^K. We count integers N with
1 <= N <= H (positive side) and -H <= N <= -1 (negative side) in the depth-k approximant,
by a pruned tree search (r and 2^{Lk}-r are monotone along the tree).
Random model: count ~ H * 2^{-(L-1)k}; dimension bound ~ H^{1/L}."""
import sys
def T(x): return x // 2 if x % 2 == 0 else (3 * x + 1) // 2
def tm(K):
    w = [0]
    for _ in range(K): w = w + [1 - b for b in w]
    return w
def block(bits): return [c for b in bits for c in ((1, 1, 0) if b == 0 else (1, 0, 1))]
def residue_for(word):
    """least r mod 2^L with T-parity word = word (Terras), plus (m, c) with T^L(x) = (3^m x + c)/2^L."""
    L = len(word); r = 0
    for bit in range(L):   # choose bits of r one at a time
        for cand in (r, r + (1 << bit)):
            x = cand; ok = True
            for t in range(bit + 1):
                if x % 2 != word[t]: ok = False; break
                x = T(x)
            if ok: r = cand; break
    m = sum(word)
    c = T_L = r
    for t in range(L): T_L = T(T_L)
    c = T_L * 2 ** L - 3 ** m * r
    return r, m, c
def run(K, H, kmax, sign):
    TMk = tm(K); B = [block(TMk), block([1 - b for b in TMk])]
    L = len(B[0]); info = [residue_for(b) for b in B]
    m = info[0][1]; assert info[1][1] == m
    nodes = [(0, 0, 0)]  # (r, s=T^{Lk}(r) computed exactly for the least residue, depth)
    # represent class by its least residue r in [0, 2^{Lk}) and s = T^{Lk}(r)
    nodes = [(0, 0)]; out = []
    for k in range(kmax):
        M = 1 << (L * k); new = []
        for (r, s) in nodes:
            for (rho, mm, c) in info:
                t = ((rho - s) * pow(3, -m * k, 1 << L)) % (1 << L)
                r2 = r + M * t; s0 = s + 3 ** (m * k) * t
                s2 = (3 ** m * s0 + c) >> L
                assert (3 ** m * s0 + c) % (1 << L) == 0
                M2 = M << L
                if sign > 0 and r2 <= H: new.append((r2, s2))
                if sign < 0 and M2 - r2 <= H: new.append((r2, s2))
        nodes = new
        M2 = 1 << (L * (k + 1))
        if sign > 0: cnt = sum((H - r) // M2 + (1 if r >= 1 else 0) for (r, s) in nodes)
        else: cnt = sum((H + r) // M2 for (r, s) in nodes)
        pts = sorted({(r if sign > 0 else r - M2) for (r, s) in nodes})[:6] if len(nodes) < 50 else []
        out.append((k + 1, len(nodes), cnt, H / 2 ** ((L - 1) * (k + 1)), pts))
        if not nodes: break
    return L, out
if __name__ == "__main__":
    for K, hb in ((0, 60), (1, 90), (2, 180), (3, 360)):
        H = 2 ** hb
        for sign in (+1, -1):
            L, out = run(K, H, 40, sign)
            print(f"# A_{K}: L={L}, h+={1/L:.4f}, H=2^{hb}, side={'+' if sign>0 else '-'}; dimension bound H^(1/L)=2^{hb/L:.1f}")
            for (k, nn, cnt, rnd, pts) in out:
                if cnt <= 50 or k % 2 == 0:
                    print(f"  depth {k:2d}: classes {nn:8d}  integers {cnt:12d}  random-model {rnd:12.3g}  {pts if pts else ''}")
            print(flush=True)
