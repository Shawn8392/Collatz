# renorm_check.py (agent b98proof): numerical check of the renormalization lemma (Lemma R^K in b98_proof.md).
# Claim: for sigma in (rho_{K+1}, rho_K] (rho_K = f(T_K Tbar_K^inf)/8, K >= 3), every word of X_sigma is eventually
# periodic or eventually tau^K(y) (Thue-Morse blocks), but not eventually tau^{K+1}(y) in general.
# Method: random long admissible words from the exact real-side system (rational interval DP with lookahead EXT),
# then repeated de-substitution of the tail w[N/2:] to find the depth of tau-structure.
import random
from fractions import Fraction as Fr
def admissible_random_word(sigma, N, EXT, seed):
    rnd = random.Random(seed)
    p, q = 9, 8
    a0, a1 = q * sigma, 1 - q * sigma
    def nxt(st, s):
        L, R = st
        if s == 0:
            if L > a0: return None
            return (p * L / q, p * min(R, a0) / q)
        if R < a1: return None
        return ((p * max(L, a1) - 1) / q, (p * R - 1) / q)
    memo = {}
    def surv(st, m):
        if m == 0: return True
        k = (st, m)
        if k not in memo:
            memo[k] = any(t is not None and surv(t, m - 1) for t in (nxt(st, 0), nxt(st, 1)))
        return memo[k]
    st = (Fr(0), Fr(1)); w = []
    for n in range(N):
        opts = [s for s in (0, 1) if nxt(st, s) is not None and surv(nxt(st, s), EXT)]
        if not opts: return None
        s = rnd.choice(opts); w.append(s); st = nxt(st, s)
        # keep interval sizes bounded: intervals shrink only via the window; exact rationals are fine for N ~ 400
    return w
def depth(tail):
    d = 0; w = tail
    while len(w) >= 8:
        ok = None
        for ph in (0, 1):
            pairs = [(w[i], w[i + 1]) for i in range(ph, len(w) - 1, 2)]
            if all(a != b for a, b in pairs):
                ok = [a for a, b in pairs]; break
        if ok is None: break
        d += 1; w = ok
    return d, w
def tm(n): return bin(n).count("1") & 1
z = Fr(8, 9)
def rho(K):
    M = 2 ** K; T = [tm(i) for i in range(M)]; Tb = [1 - c for c in T]
    a = sum(Fr(c) * z ** k for k, c in enumerate(T)) / 9
    b = sum(Fr(c) * z ** k for k, c in enumerate(Tb)) / 9 / (1 - z ** M)
    return (a + z ** M * b) / 8
if __name__ == "__main__":
    tests = [("rho_3", rho(3)), ("rho_3 + 1e-7", rho(3) + Fr(1, 10 ** 7)), ("rho_4", rho(4)),
             ("0.0624693 (c*+4.6e-9)", Fr("0.0624693")), ("rho_4 + 1e-9", rho(4) + Fr(1, 10 ** 9)), ("1/16", Fr(1, 16))]
    for name, sg in tests:
        res = []
        for seed in range(6):
            w = admissible_random_word(sg, 360, 120, seed)
            if w is None: res.append("dead"); continue
            d, y = depth(w[180:])
            res.append(f"{d}")
        print(f"sigma = {name:24s} = {float(sg):.13f}: tau-depth of tails w[180:360] over 6 random admissible words: {res}")
