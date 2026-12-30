"""
autolib.py -- shared utilities for the 'automatic' deep dive (Collatz, 23 Dec 2026).

T(n) = n/2 (n even), (3n+1)/2 (n odd), extended to Z_2.
Parity sequence s = (T^t(x) mod 2)_t.  Bernstein-Lagarias: Phi(s) = -sum_i 2^{d_i} 3^{-(i+1)},
d_0 < d_1 < ... the positions of the 1s.

Key elementary quantity (Lemma B in automatic.md):
  lambda(t1,t2) = length of the common prefix of sigma^{t1} s and sigma^{t2} s,
  G(t) = log2(3) * #{i < t : s_i = 1} - t.
If x in Q with odd denominator has a non-eventually-periodic orbit, then
  lambda(t1,t2) <= max(G(t1), G(t2)) + O_x(log t2)        (Lemma B)
so the 'margin' M(N) = max_{t1<t2<N} [lambda - max(G(t1),G(t2))] must be O(log N).
"""
import numpy as np
from math import log2, log

LOG2_3 = log2(3.0)

# ----------------------------------------------------------------------------- Collatz basics
def T(x):
    return x // 2 if x % 2 == 0 else (3 * x + 1) // 2

def parity_seq_int(n, N):
    """first N parities of the T-orbit of the integer n (works for negative n too)."""
    s = []
    x = n
    for _ in range(N):
        b = x & 1
        s.append(b)
        x = (3 * x + 1) // 2 if b else x // 2
    return s

def phi_mod(s, N):
    """Phi(s) mod 2^N using the first N symbols of s: -sum 2^{d_i} 3^{-(i+1)} mod 2^N."""
    M = 1 << N
    inv3 = pow(3, -1, M)
    acc = 0
    p3 = inv3          # 3^{-(i+1)}
    for d, b in enumerate(s[:N]):
        if b:
            acc = (acc + (1 << d) * p3) % M
            p3 = (p3 * inv3) % M
    return (-acc) % M

def cycle_rational(U):
    """fixed point of T^p on the branch U: c_U/(2^p - 3^b) as (num, den)."""
    p = len(U)
    b = 0
    c = 0
    for e, u in enumerate(U):
        if u:
            c = 3 * c + (1 << e)
            b += 1
    from fractions import Fraction
    return Fraction(c, (1 << p) - 3 ** b)

# ----------------------------------------------------------------------------- sequences
def sturmian(alpha_num, alpha_den_bits, N, rho_num=0):
    """s_n = floor((n+1)a + rho) - floor(n a + rho), a = alpha_num/2^bits (exact integer arithmetic)."""
    D = 1 << alpha_den_bits
    out = np.empty(N, dtype=np.int8)
    prev = (rho_num) // D
    for n in range(N):
        cur = ((n + 1) * alpha_num + rho_num) // D
        out[n] = cur - prev
        prev = cur
    return out

def alpha_bits(alpha, bits=100):
    """alpha given as a decimal string (or Decimal) with >= 40 correct digits; returns (num, bits)."""
    from decimal import Decimal, getcontext
    getcontext().prec = 80
    return int(Decimal(alpha) * (Decimal(2) ** bits)), bits

def irr(name):
    """high-precision irrational slopes, as decimal strings."""
    from decimal import Decimal, getcontext
    getcontext().prec = 80
    five, two, three = Decimal(5), Decimal(2), Decimal(3)
    table = {
        'golden': (five.sqrt() - 1) / 2,            # 0.6180...
        '1/sqrt2': 1 / two.sqrt(),                  # 0.7071...
        'pi/4': Decimal('3.14159265358979323846264338327950288419716939937510582097494') / 4,
        'sqrt3/2': three.sqrt() / 2,                # 0.8660...
        'sqrt2-1/2': two.sqrt() - Decimal('0.5'),   # 0.9142...
        'e-2': Decimal('0.71828182845904523536028747135266249775724709369995957496697'),
        '(sqrt5+1)/5': (five.sqrt() + 1) / 5,       # 0.6472... (just above log_3 2 = 0.6309)
    }
    return str(table[name])

def thue_morse(N):
    n = np.arange(N, dtype=np.int64)
    c = np.zeros(N, dtype=np.int64)
    m = n.copy()
    while m.any():
        c += m & 1
        m >>= 1
    return (c & 1).astype(np.int8)

def period_doubling(N):
    n = np.arange(1, N + 1, dtype=np.int64)
    v = np.zeros(N, dtype=np.int64)
    m = n.copy()
    while True:
        mask = (m & 1) == 0
        if not mask.any():
            break
        v[mask] += 1
        m[mask] >>= 1
    return (v & 1).astype(np.int8)

def rudin_shapiro(N):
    n = np.arange(N, dtype=np.int64)
    c = np.zeros(N, dtype=np.int64)
    m = n.copy()
    while m.any():
        c += ((m & 3) == 3)
        m >>= 1
    return (c & 1).astype(np.int8)

def fixed_point(sigma, start, N):
    """fixed point of a (prolongable) morphism sigma: dict letter -> list of letters."""
    w = [start]
    while len(w) < N:
        nw = []
        for a in w:
            nw.extend(sigma[a])
            if len(nw) >= N:
                break
        if len(nw) <= len(w):
            raise ValueError("not growing")
        w = nw
    return w[:N]

def code(word, beta):
    out = []
    for a in word:
        out.extend(beta[a])
    return np.array(out, dtype=np.int8)

def random_uniform_morphism(A, k, seed, start=0):
    rng = np.random.default_rng(seed)
    while True:
        sigma = {a: [int(v) for v in rng.integers(0, A, size=k)] for a in range(A)}
        sigma[start][0] = start
        M = np.zeros((A, A), dtype=bool)
        for a in range(A):
            for b in sigma[a]:
                M[a, b] = True
        # primitivity check (Wielandt): M primitive iff M^(2^j) > 0 for 2^j >= (A-1)^2 + 1
        P = M.astype(np.float64)
        need = (A - 1) ** 2 + 1
        e = 1
        while e < need:
            P = ((P @ P) > 0).astype(np.float64)
            e *= 2
        ok = bool((P > 0).all())
        if ok:
            return sigma
        seed += 1000
        rng = np.random.default_rng(seed)

def constant_weight_blocks(L, c, count, seed):
    """'count' distinct binary words of length L and weight c (random choice)."""
    from itertools import combinations
    rng = np.random.default_rng(seed)
    allpos = list(combinations(range(L), L - c))   # positions of the zeros
    idx = rng.permutation(len(allpos))[:count]
    blocks = []
    for i in idx:
        w = [1] * L
        for p in allpos[i]:
            w[p] = 0
        blocks.append(w)
    return blocks

# ----------------------------------------------------------------------------- analysis
def G_array(s):
    a = np.concatenate([[0], np.cumsum(s, dtype=np.int64)])
    t = np.arange(len(s) + 1)
    return LOG2_3 * a - t

def pairwise_analysis(s, N):
    """
    s: int8 array of length >= 2N.  For all pairs t1 < t2 < N computes lambda(t1,t2)
    (truncated at len(s)), and returns
      LPF[t2] = max_{t1<t2} lambda(t1,t2),
      MARG[t2] = max_{t1<t2} [lambda(t1,t2) - max(G(t1),G(t2))],
      WIT[t2] = a witness t1 for MARG.
    """
    s = np.asarray(s, dtype=np.int8)
    L = len(s)
    G = G_array(s)
    LPF = np.zeros(N, dtype=np.int64)
    MARG = np.full(N, -np.inf)
    WIT = np.full(N, -1, dtype=np.int64)
    ar = np.arange(L, dtype=np.int64)
    for d in range(1, N):
        m = L - d
        eq = s[:m] == s[d:]
        idx = np.where(eq, m, ar[:m])
        nf = np.minimum.accumulate(idx[::-1])[::-1]
        run = nf - ar[:m]                     # lambda(t1, t1+d) for t1 < m
        cnt = N - d                           # t1 in [0, N-d), t2 = t1+d in [d, N)
        lam = run[:cnt]
        g1 = G[:cnt]
        g2 = G[d:d + cnt]
        marg = lam - np.maximum(g1, g2)
        seg = slice(d, N)
        LPF[seg] = np.maximum(LPF[seg], lam)
        better = marg > MARG[seg]
        if better.any():
            ms = MARG[seg]
            ws = WIT[seg]
            ms[better] = marg[better]
            ws[better] = np.arange(cnt)[better]
            MARG[seg] = ms
            WIT[seg] = ws
    return LPF, MARG, WIT, G

def r_from_LPF(LPF, nmax):
    """Bugeaud-Kim r(n) = n + min{t2 : LPF[t2] >= n} (0-indexed second occurrence start)."""
    PM = np.maximum.accumulate(LPF)
    out = {}
    for n in range(1, nmax + 1):
        j = np.searchsorted(PM, n, side='left')
        if j < len(PM):
            out[n] = int(j) + n
        else:
            out[n] = None
    return out

def p_from_LPF(LPF, n, Nprefix=None):
    """number of distinct length-n factors starting before Nprefix (first occurrences)."""
    if Nprefix is None:
        Nprefix = len(LPF)
    return int(np.count_nonzero(LPF[:Nprefix] < n))

# ----------------------------------------------------------------------------- added on resumption (23 Dec 2026)
def primitive_uniform_morphism(A, k, seed):
    """random k-uniform morphism on A letters that is guaranteed primitive and prolongable on 0:
    sigma(a) contains a+1 mod A (so the letter graph is strongly connected) and sigma(0) starts with 0
    (a loop, so the strongly connected graph is aperiodic, hence the incidence matrix is primitive)."""
    rng = np.random.default_rng(seed)
    sigma = {a: [int(v) for v in rng.integers(0, A, size=k)] for a in range(A)}
    for a in range(A):
        sigma[a][k - 1] = (a + 1) % A
    sigma[0][0] = 0
    return sigma

def bernoulli(N, p, seed):
    rng = np.random.default_rng(seed)
    return (rng.random(N) < p).astype(np.int8)
