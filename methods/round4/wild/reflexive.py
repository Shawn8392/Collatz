# reflexive.py (round4/wild, 27 Dec 2026)
# "Reflexive splicing": construct a positive integer u >= U and an admissible segment u -> T^j(u) (avoiding S mod 16 at
# every step) such that the feature vector Psi is IDENTICAL at both ends.  Any such pair kills every disjunctive
# (transition-invariant / size-change / cyclic-proof) certificate whose atomic relations read only Psi, because a
# well-founded relation cannot contain a reflexive pair (Psi(u), Psi(u)).
# Feature class Psi (mirrors the R2 check in note.md): bit length, top K bits, x mod 2^30, x mod 3^6*5005,
#   v2 and v3 of x+1, x+12, 5x-36, all at T^i(x) for i = 0..J (J = 3 lookahead).
# Construction: closed walk L (j steps, a odd steps) in a MIXED SCC with |a log2 3 - j| tiny (a convergent of log2 3),
#   then CRT for u: parity word L.L[:e] (mod 2^(j+e)), and u(3^a - 2^j) = -c_L mod mu, and top bits mid-bucket.
import itertools, math, sys
from fractions import Fraction
sys.setrecursionlimit(100000)
L3 = math.log2(3.0)

def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)
def T(n): return (3 * n + 1) // 2 if n & 1 else n // 2

def v_p(x, p):
    if x == 0: return 10**9
    c = 0
    while x % p == 0: x //= p; c += 1
    return c

def features(x, K, J=3):
    out = []
    y = x
    for i in range(J + 1):
        l = y.bit_length()
        out.append((l, y >> (l - K), y % (1 << 30), y % (3**6 * 5005),
                    tuple((v_p(z, 2), v_p(z, 3)) for z in (y + 1, y + 12, 5 * y - 36))))
        y = T(y)
    return tuple(out)

def residue_from_word(w):
    """unique r in [0, 2^k) whose first k T-parities are w; also returns (a, c) with T^k(x) = (3^a x + c)/2^k."""
    a = 0; c = 0
    for t, bit in enumerate(w):
        if bit: c = 3 * c + (1 << t); a += 1
    k = len(w); M3 = 3**a
    z = (c * pow(2, -k, M3)) % M3 if a > 0 else 0
    r = ((1 << k) * z - c) // 3**a
    assert 0 <= r < (1 << k) and Tpar(r, k) == tuple(w)
    return r, a, c

def convergents(x, n):
    # continued fraction convergents p/q of x
    from fractions import Fraction
    xs = Fraction(x).limit_denominator(10**15)
    a = []; y = xs
    for _ in range(n):
        ai = y.numerator // y.denominator; a.append(ai)
        if y == ai: break
        y = 1 / (y - ai)
    out = []; p0, q0, p1, q1 = 1, 0, a[0], 1
    out.append((p1, q1))
    for ai in a[1:]:
        p0, q0, p1, q1 = p1, q1, ai * p1 + p0, ai * q1 + q0
        out.append((p1, q1))
    return out

def mixed_scc_walks(S):
    F = {Tpar(r, 4) for r in S}
    states = list(itertools.product((0, 1), repeat=3))
    allowed = lambda w4: w4 not in F
    # simple cycles (Johnson-light: DFS from each start, small graph)
    adj = {s: [s[1:] + (b,) for b in (0, 1) if allowed(s + (b,))] for s in states}
    cycles = []
    def dfs(start, v, path, seen):
        for w in adj[v]:
            if w == start: cycles.append(list(path))
            elif w not in seen and states.index(w) > states.index(start):
                seen.add(w); path.append(w); dfs(start, w, path, seen); path.pop(); seen.discard(w)
    for s in states: dfs(s, s, [s], {s})
    return adj, cycles

def walk_letters(cyc):
    # closed walk through states cyc[0] -> cyc[1] -> ... -> cyc[0]; letters appended = last bit of each next state
    seq = cyc[1:] + [cyc[0]]
    return [s[-1] for s in seq]

def main(S=(1, 7, 13), K=16, e=64, conv_index=None):
    adj, cycles = mixed_scc_walks(S)
    info = []
    for cyc in cycles:
        L = walk_letters(cyc); p = len(L); b = sum(L)
        info.append((cyc, L, p, b, b * L3 - p))
    print(f"S = {S}: {len(cycles)} simple cycles; drift (bits per cycle):")
    for cyc, L, p, b, d in sorted(info, key=lambda t: t[4]):
        print(f"   start {''.join(map(str, cyc[0]))}  word {''.join(map(str, L)):12s} p={p:2d} b={b:2d} drift {d:+.4f}")
    # closed walks at a common state v: the expanding 3-cycle E (3,2) and a contracting cycle C through v that
    # passes the state 000, where k extra 0-letters (loop 000->000) may be inserted: C_k has (p, b) = (pC + k, bC).
    exp = [t for t in info if t[4] > 0 and len(t[1]) > 1]          # expanding, not the -1 loop
    con = [t for t in info if t[4] < 0 and (0, 0, 0) in t[0] and set(exp[0][0]) & set(t[0])]
    if not exp or not con: print("no expanding/contracting cycles sharing a state"); return
    cE, LE, pE, bE, dE = exp[0]; cC, LC, pC, bC, dC = con[0]
    v = sorted(set(cE) & set(cC))[0]
    def rotate(cyc, v):
        i = cyc.index(v); return cyc[i:] + cyc[:i]
    WE = walk_letters(rotate(cE, v))
    rc = rotate(cC, v)
    def detour(k):
        letters = []; seq = rc[1:] + [rc[0]]
        for s in seq:
            letters.append(s[-1])
            if s == (0, 0, 0): letters += [0] * k
        return letters
    print(f"common state {''.join(map(str,v))}: expanding loop {''.join(map(str,WE))} (p={pE},b={bE}); "
          f"contracting loop {''.join(map(str,detour(0)))} (p={pC},b={bC}) with 0-insertions at state 000")
    convs = convergents(L3, 30)
    rows = []
    for (p, b) in convs:
        for nd in (1, 2, 3):                       # number of contracting detours
            if (b - nd * bC) % bE: continue
            m1 = (b - nd * bC) // bE
            ktot = p - nd * pC - m1 * pE
            if m1 >= 0 and ktot >= 0:
                rows.append((p, b, m1, nd, ktot, b * L3 - p)); break
    print("usable convergents (j, a, #E-loops, #detours, inserted zeros, a*log2(3)-j):")
    for r in rows[:8]: print("   ", r[:5], f"{r[5]:+.3e}")
    pick = [r for r in rows if abs(2 ** r[5] - 1) < 2.0 ** (-(K + 3))]
    if not pick: print("no convergent small enough for K =", K); return
    p, b, m1, nd, ktot, d = pick[0]
    W = WE * m1 + detour(ktot) + detour(0) * (nd - 1)
    assert len(W) == p and sum(W) == b
    # validity of the closed walk in the de Bruijn graph (all 4-blocks allowed, cyclically)
    F = {Tpar(r, 4) for r in S}
    cyc_word = list(v) + W
    assert cyc_word[-3:] == list(v)
    ext = cyc_word + W[:3]
    assert all(tuple(ext[i:i+4]) not in F for i in range(len(ext) - 3)), "walk uses a forbidden 4-block"
    word = list(v) + W                 # parity word of the start point: v then letters
    Lw = word[:p]                      # one period of the parity word (rotation of W)
    assert len(Lw) == p and sum(Lw) == b
    full = Lw + Lw[:e]                 # follow the loop once more for e steps
    r, a_full, c_full = residue_from_word(full)
    _, a, cL = residue_from_word(Lw)
    assert a == b
    mu = 3**20 * 5005                  # 3-adic and prime-to-6 part (3^20 >> 3^6 so v3 features are pinned)
    D = (3**a - 2**p) % mu
    from math import gcd
    g = gcd(D, mu)
    print(f"j = {p} steps, a = {a} odd steps, drift a*log2(3) - j = {d:+.3e} bits, gcd(3^a - 2^j, mu) = {g}")
    if g != 1: print("not invertible; choose another loop"); return
    s = (-cL * pow(D, -1, mu)) % mu
    Mod = (1 << (p + e)) * mu
    # CRT
    U0 = (r * mu * pow(mu, -1, 1 << (p + e)) + s * (1 << (p + e)) * pow(1 << (p + e), -1, mu)) % Mod
    assert U0 % (1 << (p + e)) == r and U0 % mu == s
    ell = Mod.bit_length() + K + 24    # target bit length
    # choose u in the middle of a top-K bucket: top bits = 0b1011... (arbitrary) + half bucket
    top = (1 << (K - 1)) | 0x2a5 % (1 << (K - 1))
    target = (top << (ell - K)) + (1 << (ell - K - 1))
    u = target - ((target - U0) % Mod)
    assert u % Mod == U0
    # verify
    x = u; ok = True; Sset = set(S)
    for t in range(p + 1):
        if x % 16 in Sset: ok = False; print("visits S at step", t); break
        if t < p: x = T(x)
    v_end = x
    Fu = features(u, K); Fv = features(v_end, K)
    print(f"u has {u.bit_length()} bits; segment of {p} steps admissible (never in S mod 16): {ok}")
    print(f"T^j(u)/u - 1 = {float(Fraction(v_end, u) - 1):+.3e};  features equal: {Fu == Fv}")
    print("   Psi(u)      [i=0] =", Fu[0][:2], Fu[0][2:4], Fu[0][4])
    print("   Psi(T^j u)  [i=0] =", Fv[0][:2], Fv[0][2:4], Fv[0][4])
    mx = 0; y = u
    for t in range(p): y = T(y); mx = max(mx, y.bit_length())
    print(f"   max bit length along the segment: {mx} (start {u.bit_length()})")
    return ok and Fu == Fv

if __name__ == "__main__":
    import time; t0 = time.time()
    res = main((1, 7, 13), K=16)
    print("toy target {1,7,13}: reflexive pair constructed and verified:", res, f"({time.time()-t0:.1f}s)")
