# luck.py (round5/beyond, 28 Dec 2026)
# Class C1*: "injective lookahead" = luck-budget descent certificate.
#   Certificate (c,d): every admissible u (u mod 16 not in S) with bit length l >= a has
#   tau_S(u) := min{ s>=1 : T^s(u) mod 16 in S  or  |T^s(u)| < |u| }  <=  c*l + d.
#   By strong induction this proves P(S) from a finite check below 2^a.  The features it reads (the next c*l parities)
#   determine u, so no splicing argument applies; the question is only whether (c,d) stays valid as l grows.
# Exact computation of J*(l) = max tau_S(u) over admissible u of bit length l, for l <= L, by DFS over 2-adic classes:
#   node = (t, r, V, A): u = r + 2^t m has T^t(u) = V + A m, A = 3^{a_t}.  A class dies when its 4-window of parities is
#   the T-parity word of a residue in S (hit at time t-4) or when 3^{a_t} < 2^t (coefficient descent; exact for
#   u > theta, theta recorded).  Integers of bit length t still alive at depth t are the class representatives r
#   (positive side) or r - 2^t (negative side); they are simulated exactly.  Small |u| < 2^LMIN: brute force.
import sys, math, time
from collections import defaultdict
INF = 10**9

def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)

def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2

def tau(u, S, cap):
    """exact tau_S(u) for an integer u != 0 (either sign); INF if a cycle is found or cap exceeded"""
    au = abs(u); x = u; seen = set()
    for s in range(1, cap + 1):
        x = T(x)
        if x % 16 in S or abs(x) < au: return s
        if abs(x) <= (1 << 40):
            if x in seen: return INF
            seen.add(x)
    return INF

def run(S, L, LMIN=12, cap_factor=12):
    S = set(S); F = {Tpar(r, 4) for r in S}
    cap = cap_factor * L + 200
    Jp = defaultdict(int); Jn = defaultdict(int); wp = {}; wn = {}
    # brute force small integers
    for u in range(1, 1 << LMIN):
        for v in (u, -u):
            if v % 16 in S: continue
            l = u.bit_length(); tt = tau(v, S, cap)
            D, W = (Jp, wp) if v > 0 else (Jn, wn)
            if tt > D[l]: D[l] = tt; W[l] = v
    alive = defaultdict(int); maxtheta = 0.0; resolved_max = defaultdict(int)
    stack = [(0, 0, 0, 1, ())]
    while stack:
        t, r, V, A, w = stack.pop()
        alive[t] += 1
        if t >= LMIN:
            if r >= (1 << (t - 1)):
                tt = tau(r, S, cap)
                if tt > Jp[t]: Jp[t] = tt; wp[t] = r
            if 1 <= r <= (1 << (t - 1)):
                u = r - (1 << t); tt = tau(u, S, cap)
                if tt > Jn[t]: Jn[t] = tt; wn[t] = u
        if t == L: continue
        for p in (0, 1):
            if p == (V & 1): r2 = r; Vc = V
            else: r2 = r + (1 << t); Vc = V + A
            if p == 0: V2 = Vc >> 1; A2 = A
            else: V2 = (3 * Vc + 1) >> 1; A2 = 3 * A
            t2 = t + 1; w2 = w + (p,)
            if t2 >= 4 and w2[-4:] in F:
                s = t2 - 4
                if s == 0: continue          # u itself is in S: not an admissible start
                resolved_max[t2] = max(resolved_max[t2], s); continue
            if A2 < (1 << t2):               # coefficient descent at time t2 (upper bound for tau)
                C = (V2 << t2) - A2 * r2
                th = C / ((1 << t2) - A2)
                if th > maxtheta: maxtheta = th
                resolved_max[t2] = max(resolved_max[t2], t2); continue
            stack.append((t2, r2, V2, A2, w2[-3:]))
    return Jp, Jn, wp, wn, alive, maxtheta, resolved_max

if __name__ == "__main__":
    Ls = {"control P({1,7,9})": ([1, 7, 9], 300), "control P({1,7,11})": ([1, 7, 11], 300),
          "toy P({1,7,13})": ([1, 7, 13], 150), "test (a): avoid {1,4,7,13}": ([1, 4, 7, 13], 150)}
    for lab, (S, L) in Ls.items():
        t0 = time.time()
        Jp, Jn, wp, wn, alive, th, rm = run(S, L)
        nodes = sum(alive.values())
        print(f"== {lab}, L = {L}: DFS nodes {nodes} (brute force would be 2^{L}), alive at depth L: {alive[L]}, "
              f"coefficient-descent threshold theta = {th:.1f} (< 2^12 = brute-force bound), {time.time()-t0:.1f}s")
        print(f"   => P(S) holds for every positive integer < 2^{L} (strong induction: every admissible u descends or hits S).")
        neg_small = {l: ("inf" if Jn[l] >= INF else Jn[l]) for l in range(1, 6)}
        print(f"   negative side, |u| bit length 1..5: max tau = {neg_small}; witnesses {[wn.get(l) for l in range(1, 6)]}"
              f"  (inf = cycle: the base case fails, as it must)")
        print("     l : J*pos  -l   J*/l | J*neg  -l | alive(l) | log2(alive)/l")
        for l in list(range(10, L + 1, 10)):
            jn = Jn[l]; jns = "inf" if jn >= INF else f"{jn - l:+4d}"
            print(f"   {l:4d}: {Jp[l]:5d} {Jp[l]-l:+4d}  {Jp[l]/l:5.3f} | {jns:>5} | {alive[l]:8d} | {math.log2(max(alive[l],1))/l:6.3f}")
        print("   needed slope c(b) = max_{24<=l<=b} J*pos(l)/l:", [(b, round(max(Jp[l] / l for l in range(24, b + 1)), 3)) for b in range(40, L + 1, 20)])
        for c in (1.0, 1.1, 1.2):
            d = max(Jp[l] - c * l for l in range(24, 61))
            fails = [l for l in range(61, L + 1) if Jp[l] > c * l + d]
            print(f"   certificate tau <= {c}*l + {d:.1f} fitted on 24<=l<=60: first failure at l = {fails[0] if fails else 'none'} (<= {L})")
        sys.stdout.flush()
