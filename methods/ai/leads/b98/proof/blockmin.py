# blockmin.py (agent b98proof): integer side of A_K.  A_K: no integer x has a phi-word (phi(x) = ceil(9x/8) on
# D = 8Z u (8Z-1), letter s_n = [phi^n(x) = 7 mod 8]) of the form tau^K(y), i.e. a concatenation of Thue-Morse blocks
# T_K, Tbar_K of length M = 2^K.  For each K and number of blocks J we enumerate all 2^J block words, compute the residue
# r(w) mod 2^(3L) (L = MJ letters) of the integers following w, and report the least positive one, and
#   Z_J = min r / 2^(3L - J)   (random model: Z ~ Exp(1), median 0.693).
# Residue update [proved in the report]: phi^k(r + 2^(3L) d) = phi^k(r) + 9^k 2^(3(L-k)) d for k <= L, so extending a
# word by letter b fixes d = (target_b - phi^L(r)) mod 8 (9^L = 1 mod 8).
import sys, math
def tm(n): return bin(n).count("1") & 1
def run(K, Jmax):
    M = 2 ** K
    T = [tm(i) for i in range(M)]
    blocks = [T, [1 - c for c in T]]
    best = [None] * (Jmax + 1)      # least positive residue among all words with j blocks
    count_small = [0] * (Jmax + 1)
    def ext(r, v, L, letters):
        for b in letters:
            tgt = 7 if b else 0
            d = (tgt - v) % 8
            r = r + (d << (3 * L))
            u = v + pow(9, L) * d
            v = (9 * u + (1 if b else 0)) // 8
            L += 1
        return r, v, L
    sys.setrecursionlimit(10000)
    def dfs(r, v, L, j):
        if j > 0:
            if r > 0 and (best[j] is None or r < best[j]): best[j] = r
        if j == Jmax: return
        for y in (0, 1):
            r2, v2, L2 = ext(r, v, L, blocks[y])
            dfs(r2, v2, L2, j + 1)
    dfs(0, 0, 0, 0)
    for j in range(1, Jmax + 1):
        L = M * j
        Z = best[j] / 2 ** (3 * L - j)
        print(f"K={K} M={M} J={j:2d} L={L:3d}: least positive x with J aligned TM blocks: log2 x = {math.log2(best[j]):8.2f} "
              f"(3L = {3*L}); Z_J = {Z:.3f}")
    sys.stdout.flush()
if __name__ == "__main__":
    for K, J in [(0, 20), (1, 20), (2, 17), (3, 15), (4, 13)]:
        run(K, J)
