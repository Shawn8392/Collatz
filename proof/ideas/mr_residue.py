"""Generalised Lemma 7: M_r(N) = max over odd n < 2^N of k_0 + ... + k_{r-1} (r consecutive climbs).

Statement checked here (proof sketch in REPORT.md).  Write n + 1 = a 2^{k_0}, a odd, s = max(N - k_0, 1),
u_K = 3^{-K} (2-adic), K_t = k_0 + ... + k_t, P_0 = 0, P_{t+1} = P_t + l_t + k_{t+1}, and
    C_r = sum_{t=0}^{r-2} 2^{P_t} u_{K_t} (1 - 2^{l_t}).
Some odd n < 2^N has climbs exactly k_0..k_{r-2}, falls exactly l_0..l_{r-2} and last climb >= k_{r-1}
iff  C_r mod 2^{P_{r-1}} < 2^s  (all k_t, l_t >= 1).  Hence, with j = the lowest 1-bit of C_r at or above
bit s, the best last climb is k_{r-1} = j - P_{r-2} - l_{r-2} and
    k_0 + ... + k_{r-1} = k_0 + j - (l_0 + ... + l_{r-2}).
DFS over (l_t, k_{t+1}); a prefix is feasible only if bits s..P_{t+1}-1 of C_{t+1} vanish, and l_t can only
be <= s - P_t or = j(C_t + 2^{P_t} u_{K_t}, s) - P_t (any other l_t forces the next climb to be 0).
"""
import sys

DELTA = 1.584962500721156


def v2(x):
    return (x & -x).bit_length() - 1


def mr_residue(N, r, want_pairs=False):
    """Exact M_r(N) by the residue DFS. If want_pairs: also dict S -> max sum of climbs with
    S = l_0 + ... + l_{r-2} (for the joint bound)."""
    best = 0
    pairs = {}
    B = int(2 * N * sum(DELTA ** i for i in range(1, r + 1))) + 64
    mask = (1 << B) - 1
    nodes = 0

    def jbit(C, s):
        h = (C & mask) >> s
        if h == 0:
            raise ArithmeticError("precision")
        j = s + v2(h)
        if j > B - 32:
            raise ArithmeticError("precision")
        return j

    for k0 in range(1, N + 1):
        s = max(N - k0, 1)
        # stack of (t, C_t, P_t, K_t, sumL)  (we are about to choose l_t)
        stack = [(0, 0, 0, k0, 0)]
        while stack:
            t, C, P, K, SL = stack.pop()
            nodes += 1
            u = pow(3, -K, 1 << B)
            D = (C + (u << P)) & mask
            ls = list(range(1, max(s - P, 0) + 1))
            jD = jbit(D, s)
            if jD - P > max(s - P, 0):
                ls.append(jD - P)
            for l in ls:
                C1 = (D - (u << (P + l))) & mask
                j = jbit(C1, s)
                kmax = j - P - l               # largest next climb
                if kmax < 1:
                    continue
                if t == r - 2:
                    tot = K + kmax
                    if tot > best:
                        best = tot
                    if want_pairs:
                        S = SL + l
                        if pairs.get(S, 0) < tot:
                            pairs[S] = tot
                else:
                    for k in range(1, kmax + 1):
                        stack.append((t + 1, C1, P + l + k, K + k, SL + l))
    return (best, pairs, nodes) if want_pairs else best


def mr_brute(N, r):
    best = 0
    pairs = {}
    for n in range(1, 1 << N, 2):
        x, K, S = n, 0, 0
        for i in range(r):
            k = v2(x + 1)
            K += k
            if i == r - 1:
                break
            p = ((x + 1) >> k) * 3**k - 1
            l = v2(p)
            S += l
            x = p >> l
        best = max(best, K)
        if pairs.get(S, 0) < K:
            pairs[S] = K
    return best, pairs


if __name__ == "__main__":
    Nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    rs = [int(a) for a in sys.argv[2:]] or [2, 3, 4]
    for r in rs:
        for N in range(1, Nmax + 1):
            b, pb = mr_brute(N, r)
            m, pm, nodes = mr_residue(N, r, want_pairs=True)
            # pairs from the residue method count only S of the counted falls; brute: same S
            # brute's pairs: max K for each exact S; residue: max K for each S -> must agree
            ok = (b == m) and (pb == pm)
            print(f"r={r} N={N:2d}: brute {b:3d} residue {m:3d} (M-N={m-N:2d}) pairs {'agree' if pb == pm else 'DIFFER'} nodes={nodes}",
                  flush=True)
            if not ok:
                print("  brute pairs", sorted(pb.items()))
                print("  resid pairs", sorted(pm.items()))
