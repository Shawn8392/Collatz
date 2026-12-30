# a3luck.py (round5/beyond, 28 Dec 2026)
# Luck budget for the gate problem A_3: an integer u >= 1 follows n blocks from time 0 iff u = r_w (mod 2^{24n}) for one
# of the 2^n block words w in {beta(T3), beta(T3bar)}^n.  M(n) = min_w bitlen(r_w) is the smallest bit length of an integer
# following n blocks; A_3 <=> for every u the number of blocks followed is finite; the luck-budget strengthening
# ("C1* for A_3") is n <= (l + d)/c' for an integer of bit length l.  Random model: M(n) ~ 24n - n.  Negative side:
# min_w bitlen(2^{24n} - r_w) (negative integers following n blocks).
# Incremental: u = r + 2^t m has T^t(u) = V + A m; appending block B (parity word, residue rho_B mod 2^24) forces
# m = (rho_B - V) A^{-1} (mod 2^24).
import sys, time
def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)
def residue_from_word(w):
    A, C = 1, 0
    for t, bit in enumerate(w):
        if bit: A, C = 3 * A, 3 * C + (1 << t)
    k = len(w); a = sum(w); M3 = 3**a
    z = (C * pow(2, -k, M3)) % M3
    r = ((1 << k) * z - C) // M3
    assert 0 <= r < (1 << k) and Tpar(r, k) == tuple(w)
    return r, A, C
beta = {0: (1, 1, 0), 1: (1, 0, 1)}
T3 = [0, 1, 1, 0, 1, 0, 0, 1]; T3b = [1 - x for x in T3]
blocks = [tuple(b for x in t for b in beta[x]) for t in (T3, T3b)]
info = []
for B in blocks:
    rho, A, C = residue_from_word(B)        # T^24(x) = (A x + C)/2^24 on x = rho mod 2^24
    info.append((rho, A, C))
M24 = 1 << 24
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20
t0 = time.time()
level = [(0, 0, 1)]   # (r, V, A) at t = 24 n
print("n blocks | min bitlen of u>0 following n blocks | 24n - minbits | min bitlen of |u|, u<0 | 24n - minbits_neg | #words")
for n in range(1, NMAX + 1):
    t = 24 * (n - 1); new = []
    for (r, V, A) in level:
        Ainv = pow(A, -1, M24)
        for (rho, AB, CB) in info:
            m = ((rho - V) * Ainv) % M24
            r2 = r + (m << t); x = V + A * m
            V2 = (AB * x + CB) >> 24
            new.append((r2, V2, A * AB))
    level = new; tt = 24 * n
    mb = min(r.bit_length() for r, _, _ in level if r > 0)
    mbn = min(((1 << tt) - r).bit_length() for r, _, _ in level)
    print(f"{n:8d} | {mb:6d} | {tt - mb:4d} | {mbn:6d} | {tt - mbn:4d} | {len(level)}")
    sys.stdout.flush()
# sanity: the best integer really follows its n blocks
r = min((r for r, _, _ in level if r > 0)); w = Tpar(r, 24 * NMAX)
ok = all(w[24 * i: 24 * i + 24] in blocks for i in range(NMAX))
print(f"sanity: smallest u following {NMAX} blocks has {r.bit_length()} bits, parity word is a block word: {ok}; {time.time()-t0:.1f}s")
