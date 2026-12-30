# reduction_check.py (agent b98proof): checks for the reduction theorem Q(rho_K) <=> A_K in b98_proof.md.
# (b) Lemma 1, exhaustively on finite words: if every suffix of w respects the lexicographic hole of
#     alpha_1 = tau(01^inf) = 011(01)^inf, then after the first double run following the initial run, w is a tau-word.
# (c) El Jaouhari's conjugacy y = 2x - 5: the T-parity word of y is beta(phi-word of x), beta: 0 -> 110, 1 -> 101.
# (d) N-form of A_K: N_j = 2 x_{jM} + 1 satisfies N_{j+1} = (9^M N_j + eps_j D_K) / 8^M, eps = -1 (block T_K), +1 (Tbar_K),
#     D_K = prod_{j<K} (9^(2^j) - 8^(2^j)); block constants c(T_K) + c(Tbar_K) = E_K = 9^M - 8^M, difference D_K.
# (e) 2-adic closed form: x = -sum_j w_j 8^j / 9^(j+1) in Z_2 (checked mod 2^(3L)), and for w = tau^K(y):
#     x = -1/2 - (D_K / (2 * 9^M)) * sum_j eps_j q^j, q = (8/9)^M (checked mod 2^(3ML)).
# (f) h_top = h+ of A_K in bits per T-step; the blocks S_K.
# (g) complexity and repetition rate of tau^K(y): Sturmian y (Fibonacci) versus random y.
# (h) the 2-adic Thue-Morse point x_t = -1/2 - (1/18) prod_k (1 - (8/9)^(2^k)) versus the residue construction.
import random, math, itertools
from fractions import Fraction as Fr

def tm(n): return bin(n).count("1") & 1
def T(K): return [tm(i) for i in range(2 ** K)]
def tau(y):
    out = []
    for c in y: out += [c, 1 - c]
    return out
def tauK(y, K):
    for _ in range(K): y = tau(y)
    return y

# ---------- (b) Lemma 1 on finite words ----------
def lex_ok(w, alpha):
    L = len(w)
    for n in range(L):
        s = w[n:]; a = alpha[:len(s)]
        if s[0] == 0:
            if s > a: return False
        else:
            if s < [1 - c for c in a]: return False
    return True
alpha1 = [0, 1, 1] + [0, 1] * 40
L = 20
cnt = 0; bad = 0; nodouble = 0
for bits in itertools.product((0, 1), repeat=L):
    w = list(bits)
    if not lex_ok(w, alpha1): continue
    cnt += 1
    r = 1
    while r < L and w[r] == w[0]: r += 1
    p = None
    for i in range(r, L - 1):
        if w[i] == w[i + 1]: p = i; break
    if p is None: nodouble += 1; continue
    m = p + 1
    if any(w[m + 2 * i] == w[m + 2 * i + 1] for i in range((L - m) // 2)): bad += 1
print(f"(b) Lemma 1, all binary words of length {L} that respect the hole of alpha_1 = 011(01)^inf: {cnt}; "
      f"without a double after the initial run: {nodouble}; violations of the tau-parsing claim: {bad}")
# the same claim fails for a slightly larger alpha (sanity: the hypothesis alpha <= tau(01^inf) is needed)
alpha_big = [0, 1, 1, 0, 1, 1] + [0] * 80
cnt2 = 0; bad2 = 0
for bits in itertools.product((0, 1), repeat=16):
    w = list(bits)
    if not lex_ok(w, alpha_big): continue
    cnt2 += 1
    r = 1
    while r < 16 and w[r] == w[0]: r += 1
    p = next((i for i in range(r, 15) if w[i] == w[i + 1]), None)
    if p is None: continue
    m = p + 1
    if any(w[m + 2 * i] == w[m + 2 * i + 1] for i in range((16 - m) // 2)): bad2 += 1
print(f"    control alpha = 011011 0^inf (> alpha_1): {cnt2} words of length 16, tau-parsing violations: {bad2} (expected > 0)")

# ---------- residue construction for phi(x) = ceil(9x/8) on 8Z u (8Z-1) ----------
def residue(word):
    r = 0; v = 0; L = 0
    for b in word:
        tgt = 7 if b else 0
        d = (tgt - v) % 8
        r += d << (3 * L)
        u = v + pow(9, L) * d
        v = (9 * u + (1 if b else 0)) // 8
        L += 1
    return r          # least nonnegative x (mod 2^(3L)) whose first L phi-letters are `word`
def phi_word(x, L):
    out = []
    for _ in range(L):
        m = x % 8
        if m == 0: out.append(0); x = 9 * x // 8
        elif m == 7: out.append(1); x = (9 * x + 1) // 8
        else: return out, None
    return out, x
def Tmap(y): return y // 2 if y % 2 == 0 else (3 * y + 1) // 2

rnd = random.Random(1)
# ---------- (c) conjugacy ----------
fails = 0; tests = 0
for trial in range(300):
    Lw = rnd.randint(1, 40)
    w = [rnd.randint(0, 1) for _ in range(Lw)]
    x = residue(w) + (rnd.randint(-10 ** 6, 10 ** 6) << (3 * Lw))
    ww, _ = phi_word(x, Lw)
    if ww != w: fails += 1; continue
    y = 2 * x - 5; par = []
    for _ in range(3 * Lw):
        par.append(y % 2); y = Tmap(y)
    beta = []
    for c in w: beta += [1, 0, 1] if c else [1, 1, 0]
    tests += 1
    if par != beta: fails += 1
print(f"(c) conjugacy y = 2x-5: T-parity word = beta(phi-word) in {tests} random tests (both signs of x); failures {fails}")

# ---------- (d) N-form ----------
for K in (1, 2, 3, 4):
    M = 2 ** K; TK = T(K); TbK = [1 - c for c in TK]
    E = 9 ** M - 8 ** M
    D = math.prod(9 ** (2 ** j) - 8 ** (2 ** j) for j in range(K))
    cb = lambda b: sum(b[i] * 9 ** (M - 1 - i) * 8 ** i for i in range(M))
    ok_c = (cb(TK) + cb(TbK) == E) and (cb(TbK) - cb(TK) == D)
    fails = 0
    for trial in range(40):
        J = rnd.randint(1, 12)
        y = [rnd.randint(0, 1) for _ in range(J)]
        w = tauK(y, K)
        x = residue(w) + (rnd.randint(-10 ** 9, 10 ** 9) << (3 * len(w)))
        N = 2 * x + 1
        xx = x
        for j in range(J):
            ww, xx2 = phi_word(xx, M)
            eps = 1 if y[j] else -1
            N2 = (9 ** M * N + eps * D)
            if N2 % 8 ** M != 0 or N2 // 8 ** M != 2 * xx2 + 1: fails += 1; break
            N = N2 // 8 ** M; xx = xx2
    print(f"(d) K={K}: D_K = {D}, E_K = 9^{M}-8^{M} = {E}; c(T)+c(Tbar) = E and c(Tbar)-c(T) = D: {ok_c}; "
          f"N-form failures in 40 random orbits: {fails}")

# ---------- (e) 2-adic closed forms ----------
fails = 0
for trial in range(100):
    Lw = rnd.randint(1, 60)
    w = [rnd.randint(0, 1) for _ in range(Lw)]
    mod = 1 << (3 * Lw)
    inv9 = pow(9, -1, mod)
    f2 = sum(w[j] * pow(8, j, mod) * pow(inv9, j + 1, mod) for j in range(Lw)) % mod
    if (residue(w) + f2) % mod != 0: fails += 1
print(f"(e) x = -sum w_j 8^j/9^(j+1) (mod 2^(3L)) in 100 random words: failures {fails}")
for K in (1, 2, 3, 4, 5):
    M = 2 ** K
    D = math.prod(9 ** (2 ** j) - 8 ** (2 ** j) for j in range(K))
    fails = 0
    for trial in range(30):
        J = rnd.randint(1, 6)
        y = [rnd.randint(0, 1) for _ in range(J)]
        w = tauK(y, K)
        mod = 1 << (3 * M * J)
        inv9 = pow(9, -1, mod)  # 1/2 is not 2-adic, so the check uses 2x+1
        q = pow(8, M, mod) * pow(inv9, M, mod) % mod
        S = sum((1 if y[j] else -1) * pow(q, j, mod) for j in range(J)) % mod
        # claim: 2x + 1 = -(D / 9^M) * S  (mod 2^(3MJ))
        lhs = (2 * residue(w) + 1) % mod
        rhs = (-D * pow(inv9, M, mod) * S) % mod
        if lhs != rhs: fails += 1
    print(f"(e) K={K}: 2x+1 = -(D_K/9^M) sum_j eps_j q^j, q=(8/9)^M, mod 2^(3MJ): failures {fails}/30")

# ---------- (f) h+ and blocks ----------
print("(f) A_K = P(S_K): block length 3*2^K T-steps; every block has drift log2(9/8) > 0, so h+ = h_top = 1/(3*2^K)")
for K in range(0, 9):
    M = 2 ** K
    print(f"    K={K}: h_top = h+ = {1 / (3 * M):.5f} bits/T-step = {1 / M:.5f} bits/letter; "
          f"2-adic dim of C_K = {1 / (3 * M):.5f}", end="")
    if K <= 2:
        beta = lambda b: "".join("101" if c else "110" for c in b)
        print(f"; S_K = {{{beta(T(K))}, {beta([1 - c for c in T(K)])}}}")
    else:
        print()

# ---------- (g) complexity and repetition of tau^K(y) ----------
def fib(n):
    a, b = [0], [0, 1]
    while len(b) < n: a, b = b, b + a
    return b[:n]
def complexity(w, m):
    return len({tuple(w[i:i + m]) for i in range(len(w) - m + 1)})
K = 3; M = 8
yF = fib(4000); wF = tauK(yF, K)
yR = [rnd.randint(0, 1) for _ in range(4000)]; wR = tauK(yR, K)
print(f"(g) complexity p(m)/m of w = tau^3(y), |w| = {len(wF)}; Dubickas's floor for integer phi-orbits: log 8/log(9/8) = "
      f"{math.log(8) / math.log(9 / 8):.3f}")
for m in (16, 32, 64, 128, 256):
    print(f"    m={m:4d}: y Fibonacci: p_w(m)/m = {complexity(wF, m) / m:.3f};  y random: p_w(m) = {complexity(wR, m)}"
          f" (of at most {len(wR) - m + 1} windows)")
def max_rate(w, start, tmax, step=1):
    # max over aligned pairs t1 < t2 <= tmax (t2 >= start) of LCP(t1, t2) / t2
    best = 0.0
    for t2 in range(start, tmax, step):
        for t1 in range(0, t2, step):
            l = 0
            while t2 + l < len(w) and w[t1 + l] == w[t2 + l]: l += 1
            if l / t2 > best: best = l / t2
    return best
print("    repetition rate max LCP(t1,t2)/t2 over t2 in [400, 1200) (E1 excludes > log2(9/8)/3 = 0.0566 asymptotically):")
print(f"      y Fibonacci: tau^3(y): {max_rate(wF, 400, 1200):.3f}; y itself over j2 in [50,150): {max_rate(yF, 50, 150):.3f}")
print(f"      y random:    tau^3(y): {max_rate(wR, 400, 1200):.3f}; y itself over j2 in [50,150): {max_rate(yR, 50, 150):.3f}")

# ---------- (h) the 2-adic Thue-Morse point ----------
B = 3 * 1024
mod = 1 << B
inv9 = pow(9, -1, mod); zz = 8 * inv9 % mod
P = 1; k = 0
while (1 << k) * 3 < B + 3:
    P = P * (1 - pow(zz, 1 << k, mod)) % mod; k += 1
# x_t = -f_2(t), f_2(t) = (1/9) sum t_j z^j = (1/18)(9 - P)  =>  2 x_t + 1 = P/9
lhs = (2 * residue([tm(i) for i in range(1024)]) + 1) % mod
rhs = P * inv9 % mod
print(f"(h) 2-adic TM point: 2x_t + 1 = (1/9) prod_k (1 - (8/9)^(2^k)) mod 2^{B}: {lhs == rhs}; "
      f"low 64 bits of x_t: {residue([tm(i) for i in range(1024)]) % (1 << 64):#x}")
