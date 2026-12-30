# farkas.py  (agent "frontier", 23 Dec 2026)
# Farkas's variant (Farkas 2005, Contemp. Math. 387; as restated in Yolcu-Aaronson-Heule arXiv:2105.14697 Sec. 4.2):
#   F'(n) on odd n:  n/3 if 3|n ;  (n+1)/2 if 3!|n, n = 1 mod 4 ;  (3n+1)/2 if 3!|n, n = 3 mod 4.
#   YAH's equivalent F on N:  A: (n-1)/3 if n = 1 mod 3 ;  H: n/2 if n = 0,2 mod 6 ;  B: (3n+1)/2 if n = 3,5 mod 6.
# Questions: (1) is the entropy h+ of growing itineraries positive?  (2) what does a finite-window (SFT)
# approximation of the itinerary language see?
import math, itertools, sys
from fractions import Fraction as Fr
import numpy as np

def F(n):
    if n % 3 == 1: return (n - 1) // 3, 'A'
    if n % 2 == 0: return n // 2, 'H'
    return (3 * n + 1) // 2, 'B'

def Fp(n):   # Farkas's original on odd n
    if n % 3 == 0: return n // 3
    if n % 4 == 1: return (n + 1) // 2
    return (3 * n + 1) // 2

def part1(NMAX=10**6):
    bad = 0
    for n in range(1, 2 * NMAX, 2):        # conjugacy n -> (n-1)/2
        if (Fp(n) - 1) // 2 != F((n - 1) // 2)[0]: bad += 1
    print(f"[1] conjugacy F'(n) <-> F((n-1)/2) for odd n < {2*NMAX}: mismatches = {bad}")
    # convergence (Farkas/YAH Thm 4.2): every n reaches a smaller value
    worst = (0, 0)
    for n in range(2, NMAX):
        m, t = n, 0
        while m >= n:
            m, _ = F(m); t += 1
        worst = max(worst, (t, n))
    print(f"[1] every 2 <= n < {NMAX} drops below itself; longest drop time {worst[0]} at n = {worst[1]}")

def v3(x):
    k = 0
    while x % 3 == 0: x //= 3; k += 1
    return k

def part2(NMAX=10**6):
    # Run-cancellation lemma: a maximal B-run of length k starting at N1 is followed by H and then exactly
    # K = k + v3(N1+1) A-steps; block multiplier (3/2)^k * (1/2) * 3^-K <= 2^-(k+1).
    viol, blocks, maxk = 0, 0, 0
    for n in range(1, NMAX):
        m, w = n, []
        for _ in range(60):
            m2, c = F(m); w.append((c, m)); m = m2
        s = ''.join(c for c, _ in w)
        i = 0
        while i < len(s):
            if s[i] == 'B' and (i == 0 or s[i - 1] != 'B'):
                j = i
                while j < len(s) and s[j] == 'B': j += 1
                k = j - i; K = k + v3(w[i][1] + 1)
                if j + 1 + K + 1 <= len(s):
                    blocks += 1; maxk = max(maxk, k)
                    if s[j] != 'H' or s[j + 1: j + 1 + K] != 'A' * K or s[j + 1 + K] == 'A': viol += 1
                i = j
            else: i += 1
    print(f"[2] run-cancellation lemma on first 60 steps of n < {NMAX}: {blocks} complete blocks B^k H A^K checked, "
          f"violations = {viol}, longest B-run k = {maxk}")

def word_cycles(L):
    # all periodic itineraries of F on Z_(6) (rationals with denominator prime to 6) of period <= L:
    # fixed point of the composed affine map, checked by iterating F on the rational.
    best = {}
    def Fq(x):   # F on rationals with denominator prime to 6
        d = x.denominator; num = x.numerator
        r3 = (num * pow(d, -1, 3)) % 3; r2 = (num * pow(d, -1, 2)) % 2
        if r3 == 1: return (x - 1) / 3, 'A'
        if r2 == 0: return x / 2, 'H'
        return (3 * x + 1) / 2, 'B'
    found = []
    for l in range(1, L + 1):
        for w in itertools.product('AHB', repeat=l):
            if l > 1 and any(w[i:] + w[:i] < w for i in range(1, l)): continue   # one rotation per cycle
            a, c = Fr(1), Fr(0)                      # composed map x -> a x + c
            for ch in w:
                if ch == 'A': a, c = a / 3, (c - 1) / 3
                elif ch == 'H': a, c = a / 2, c / 2
                else: a, c = 3 * a / 2, (3 * c + 1) / 2
            if a == 1: continue
            x = c / (1 - a)
            if x.denominator % 2 == 0 or x.denominator % 3 == 0: continue
            y, ok = x, True
            for ch in w:
                y, cc = Fq(y)
                if cc != ch: ok = False; break
            if ok: found.append((math.log2(a) / l, ''.join(w), x))
    found.sort(reverse=True)
    return found

def language_words(nmax):
    # Exact itinerary language on Z_2 x Z_3.  The 2-adic coordinate never constrains (each H/B step consumes one
    # fresh bit), so the state is the set of possible 3-adic residues, kept as a set mod 3^b.
    # state: (b, frozenset of residues mod 3^b) ; counts of words.
    def step(state):
        b, S = state
        out = {}
        if b == 0: b, S = 1, frozenset(range(3))
        # A on class 1 mod 3
        SA = [r for r in S if r % 3 == 1]
        if SA:
            nb = b - 1
            T = frozenset(((r - 1) // 3) % (3 ** nb) for r in SA) if nb > 0 else frozenset([0])
            out.setdefault('A', []).append((nb, T))
        SH = [r for r in S if r % 3 != 1]
        if SH:
            inv2 = pow(2, -1, 3 ** b)
            out.setdefault('H', []).append((b, frozenset((r * inv2) % 3 ** b for r in SH)))
            nb = b + 1
            out.setdefault('B', []).append((nb, frozenset(((3 * r + 1) * pow(2, -1, 3 ** nb)) % 3 ** nb for r in SH)))
        return {c: v[0] for c, v in out.items()}
    words = {'': (0, frozenset([0]))}
    counts = [1]
    for n in range(1, nmax + 1):
        nw = {}
        for w, st in words.items():
            for c, st2 in step(st).items():
                nw[w + c] = st2
        words = nw; counts.append(len(words))
    return counts, words

def hplus_from_words(words, w, wt):
    # SFT approximation of window w: states = (w-1)-words, edges = allowed w-words; per-SCC entropy, Karp max
    # cycle mean of log2 multiplier, and hplus = min_{t>=0} pressure (as in hplus.py).
    allowed = set(x[:w] for x in words if len(x) >= w)
    states = sorted(set(x[:-1] for x in allowed) | set(x[1:] for x in allowed))
    idx = {s: i for i, s in enumerate(states)}
    E = [(idx[x[:-1]], idx[x[1:]], wt[x[-1]]) for x in allowed]
    n = len(states)
    adj = [[] for _ in range(n)]
    for u, v, _ in E: adj[u].append(v)
    # Tarjan SCC (iterative)
    index, low, onst, st, comp, c = [None]*n, [0]*n, [False]*n, [], [-1]*n, 0
    counter = [0]
    for s0 in range(n):
        if index[s0] is not None: continue
        stack = [(s0, 0)]; index[s0] = low[s0] = counter[0]; counter[0] += 1; st.append(s0); onst[s0] = True
        while stack:
            u, i = stack[-1]
            if i < len(adj[u]):
                stack[-1] = (u, i + 1); v = adj[u][i]
                if index[v] is None:
                    index[v] = low[v] = counter[0]; counter[0] += 1; st.append(v); onst[v] = True; stack.append((v, 0))
                elif onst[v]: low[u] = min(low[u], index[v])
            else:
                stack.pop()
                if stack: low[stack[-1][0]] = min(low[stack[-1][0]], low[u])
                if low[u] == index[u]:
                    while True:
                        x = st.pop(); onst[x] = False; comp[x] = c
                        if x == u: break
                    c += 1
    res = []
    for ci in range(c):
        nodes = [i for i in range(n) if comp[i] == ci]
        loc = {v: j for j, v in enumerate(nodes)}
        Ec = [(loc[u], loc[v], g) for u, v, g in E if comp[u] == ci and comp[v] == ci]
        if not Ec: continue
        m = len(nodes)
        def rho(t):
            A = np.zeros((m, m))
            for u, v, g in Ec: A[u, v] += 2.0 ** (t * g)
            return max(abs(np.linalg.eigvals(A)))
        h = math.log2(max(rho(0.0), 1.0))
        INF = -1e18
        D = [[INF] * m for _ in range(m + 1)]
        for s in range(m): D[0][s] = 0.0
        for k in range(1, m + 1):
            for u, v, g in Ec:
                if D[k-1][u] > INF/2: D[k][v] = max(D[k][v], D[k-1][u] + g)
        gmax = max(min((D[m][v] - D[k][v]) / (m - k) for k in range(m) if D[k][v] > INF/2)
                   for v in range(m) if D[m][v] > INF/2)
        if gmax <= 1e-12: hp = None
        elif h < 1e-9: hp = 0.0
        else:
            lo, hi = 0.0, 60.0
            f = lambda t: math.log2(rho(t))
            for _ in range(120):
                a = lo + (hi-lo)*0.382; b = lo + (hi-lo)*0.618
                if f(a) < f(b): hi = b
                else: lo = a
            hp = max(0.0, min(f(0.0), f((lo+hi)/2)))
        res.append((m, round(h, 4), round(gmax, 4), None if hp is None else round(hp, 4)))
    return res

if __name__ == "__main__":
    part1(10**6)
    part2(10**5)
    cyc = word_cycles(12)
    print(f"[3] periodic itineraries of F on Z_(6), period <= 12: {len(cyc)} cycles; top 6 by mean log2-growth/step:")
    for g, w, x in cyc[:6]: print(f"      growth {g:+.4f} bits/step  word {w}  point {x}")
    pos = [t for t in cyc if t[0] >= 0]
    print(f"    cycles with growth >= 0: {[(w, str(x)) for g, w, x in pos]}")
    counts, words = language_words(22)
    rates = [round(math.log2(counts[k] / counts[k-1]), 4) for k in range(12, 23, 2)]
    print(f"[4] exact itinerary language on Z_2 x Z_3: #words of length n (n=0..22): {counts}")
    print(f"    growth ratios log2(N(n)/N(n-1)) at n=12..22: {rates}  (total itinerary entropy, bits/step)")
    wt = {'A': -math.log2(3), 'H': -1.0, 'B': math.log2(1.5)}
    allw = list(words.keys())
    for w in [4, 6, 8, 10, 12, 14]:
        res = hplus_from_words(allw, w, wt)
        hp = [r[3] for r in res if r[3] is not None]
        print(f"[5] window-{w} SFT approximation: SCCs (size, h, gmax, h+) = {res} -> h+ = {max(hp) if hp else 'none'}")
