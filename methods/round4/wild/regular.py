# regular.py (round4/wild, 27 Dec 2026)
# Is the closed bad set B_S = {x in Z_2 : the T-orbit of x never visits S mod 16} omega-regular in base 2 (LSB first)?
# Residual of a length-k prefix r (class r mod 2^k, parity word w, a odd steps, SFT state q = last 3 parities):
#   F(r) = {y : r + 2^k y in B} = 3^-a (B_q - z_r),  z_r = T^k(r) = least residue of c_w 2^-k mod 3^a.
# B_q is closed, non-empty and Haar-null, so it is invariant under no integer translation: for fixed (q, a) distinct
# z_r give distinct residuals.  N_k := max_(q,a) #distinct z_r is a lower bound for the number of states of any
# deterministic automaton for B_S read LSB-first.  Bounded N_k is necessary for regularity.
import itertools, math, sys
sys.path.insert(0, '/tmp/wild4')
from scc_classify import debruijn_graph, sccs

def core_states(S):
    n, E, st = debruijn_graph(S)
    # states with an infinite forward path (iteratively remove sinks)
    alive = set(range(n)); changed = True
    while changed:
        changed = False
        for v in list(alive):
            if not any(u == v and w in alive for u, w, b in E): alive.discard(v); changed = True
    return st, E, alive

def prefixes(S, kmax):
    # enumerate parity words w (length k) that are prefixes of B_S, with (a, c) for T^k = (3^a x + c)/2^k
    F = {tuple(int(c) for c in f) for f in []}
    from reflexive import Tpar
    forb = {Tpar(r, 4) for r in S}
    st, E, alive = core_states(S)
    alive_st = {st[v] for v in alive}
    level = []  # (word tuple last3, a, c)
    for w3 in itertools.product((0, 1), repeat=3):
        if w3 in alive_st:
            a = 0; c = 0
            for t, bit in enumerate(w3):
                if bit: c = 3 * c + (1 << t); a += 1
            level.append((w3, a, c))
    out = {3: level}
    for k in range(4, kmax + 1):
        new = []
        for last3, a, c in level:
            for bit in (0, 1):
                w4 = last3 + (bit,)
                if w4 in forb: continue
                nl = w4[1:]
                if nl not in alive_st: continue
                if bit: new.append((nl, a + 1, 3 * c + (1 << (k - 1))))
                else: new.append((nl, a, c))
        level = new; out[k] = level
    return out

def nerode_lower_bound(level, k):
    classes = {}
    for q, a, c in level:
        M3 = 3**a
        z = (c * pow(2, -k, M3)) % M3 if a else 0
        classes.setdefault((q, a), set()).add(z)
    return len(level), max(len(v) for v in classes.values()), sum(len(v) for v in classes.values())

if __name__ == "__main__":
    cases = [("trivial control: avoid all odd residues except 15 (bad set {0,-1,-2,-4,...})", [1, 3, 5, 7, 9, 11, 13]),
             ("zero-entropy control {1,7,9}", [1, 7, 9]), ("zero-entropy control {1,7,11}", [1, 7, 11]),
             ("toy target {1,7,13} (h+ 0.157)", [1, 7, 13])]
    for lab, S in cases:
        P = prefixes(S, 22)
        print(lab)
        for k in (6, 10, 14, 18, 22):
            n, mx, tot = nerode_lower_bound(P[k], k)
            print(f"   k={k:2d}: prefixes {n:7d}   max_(q,a) #distinct z = {mx:6d}   #distinct (q,a,z) = {tot:7d}")
    # A_3 Cantor set C = Phi({beta(T3), beta(T3bar)}^N): prefixes at block depth b
    beta = {0: (1, 1, 0), 1: (1, 0, 1)}
    T3 = [0, 1, 1, 0, 1, 0, 0, 1]; T3b = [1 - x for x in T3]
    blocks = [tuple(b for x in t for b in beta[x]) for t in (T3, T3b)]
    print("A_3 Cantor set (24-letter blocks; all prefixes at a block boundary share the state, a = 16 b)")
    level = [((), 0, 0)]; k = 0
    for bdepth in range(1, 15):
        new = []
        for _, a, c in level:
            for blk in blocks:
                aa, cc = a, c
                for t, bit in enumerate(blk):
                    if bit: cc = 3 * cc + (1 << (k + t)); aa += 1
                new.append(((), aa, cc))
        level = new; k += 24
        if bdepth in (2, 4, 6, 8, 10, 12, 14):
            n, mx, tot = nerode_lower_bound(level, k)
            print(f"   blocks={bdepth:2d} (k={k}): prefixes {n:6d}   #distinct z = {mx:6d}")
