"""Idea 3, new step: a 2-adic growth test for the cycle sizes that survive Hercher's method.

Run:  python3 blocker_search.py [m_lo [m_hi [cap [Jmax [tworise]]]]]     (pure Python; Jmax 0 = automatic)
      e.g. python3 blocker_search.py 92 100      (about 40 s plus self-checks)
           python3 blocker_search.py 101 101 400000000 26 1      (as in runs/cycles_m101_two_climb.log)

Results (runs of Dec 21 and Dec 23, 2026; logs in runs/). At X0 = 2^71 every cycle size K that survives [H]
(Cor 17 and the corrected Thm 21, checked at K itself by hercher_bootstrap.py) is ruled out for every m with
92 <= m <= 105:

    m           92  93  94  95  96  97  98  99  100  101  102  103  104  105
    sizes K      1   2   3   4   6   7   9  11   18   29   42   68  105  164     all ruled out
    Jmax         3   6   8  10  12  14  16  18   20   26   28   30   32   34     (auto_jmax)
    max nodes   68  69  70  70  70  70  72  72   74   71   76   93   77  120     (largest tree of one K)

No search found a survivor, left a class undecided or came near the node cap (4e8). Logs (Dec 23):
cycles_m92-100_two_climb_auto.log and cycles_m101_two_climb.log .. cycles_m105_two_climb.log; m = 101..103
ran with the table up to N = 51,200, the others with the table up to N = 131,072. The Dec 21 runs for m = 92..100
(Jmax = max(6, 2(m - 91) + 2), table up to N = 4000, under 5,000 nodes each) are in cycles_m92-99_two_climb.log
and cycles_m100_two_climb.log.

With [H]'s m <= 91 this gives: a nontrivial cycle has at least 106 local minima, conditional on Barina's
verification to 2^71, the Simons-de Weger ceiling K < 1.4784 m delta^m (m >= 91), [H] Thms 16 and 21 (with
the 2026 corrigendum), Remark 7 and Lemmas 8 and 20, and on this code, including the table of M(N) (computed
by fast_two_rise_max for 4000 < N <= 131,072). Not refereed. m = 92 and 93 were first ruled out without the
two-rise bound (plain search: 31,546 and 6.7 million nodes). The trees are tiny because Jmax is chosen so that
the two-rise chain bound alone misses a target for every K: from m = 101 on the result rests mainly on the
M(N) table and Growth, much less on the tree search. m = 106 is NOT done: its q41 chain needs M(N) up to about
N = 200,000 (Jmax = 36), i.e. extending the table (about an hour of CPU).

Setting (Hercher 2023 notation, shortcut map T(n) = n/2 or (3n+1)/2). An m-cycle has local minima
n_0, ..., n_{m-1} in cyclic order; take n_0 to be the smallest member (it is always a local minimum).
For an odd local minimum n:  n + 1 = a 2^k with a odd (k = climb length), the peak is a 3^k - 1,
l = v2(a 3^k - 1) (fall length), and the next local minimum is N(n) = (a 3^k - 1)/2^l.
K = sum of the k's (odd members), L = sum of the l's (even members). Write x(n) = log2(n + 1).

Facts used (all from [H] = Hercher, J. Integer Sequences 26 (2023) 23.3.5):
  Lemma 8:   k <= x(n), since n + 1 = a 2^k >= 2^k.
  Lemma 20:  x(N(n)) < delta x(n) for n > 3, delta = log2(3).
  Thm 16 + Remark 7:  eta := (K+L) - K delta < (1/(3 ln 2)) sum_i T(n_i) and T(n_i) < 3/n_i <= 3/n_0,
             so n_0 < m/(eta ln 2).
  Sharper (hi_bound21): if Thm 21 holds for some m2 < m, the m2 largest minima carry sum T <= W(m2), so
             n_0 < (m - m2)/(Lambda - W/3) with Lambda = eta ln 2. An m2 a little below the largest valid one
             makes W negligible: for K = q43 and m = 92 this gives n_0 < 2^73.9 instead of 2^79.8.
  Two-rise bound (Growth): for odd n < 2^N the first two climbs total at most M(N), computed exactly by
             two_rise_max (residue method, O(N^3); equal to brute force for N <= 16). So x(n_{t+2}) < x(n_t) +
             (delta - 1) M(ceil x(n_t)) - 2 + 2 eps: two steps grow x by about delta, not delta^2.
             fast_two_rise_max computes the same M(N) with O(N^2) word operations (5 s at N = 45,000, 33 s at
             N = 131,072). It equals two_rise_max on all 355 stored values N <= 4000 and at N = 4016, 4512 and 6016,
             row by row (the best k0 + t of each k0) for 48 values N <= 2600, and brute force for N <= 16. The table
             two_rise_table.json holds M(N) on TWO_RISE_GRID: N <= 4000 from two_rise_max, beyond that (up to
             N = 131,072, consecutive points within 0.5%, 0.625% above 81,920) from fast_two_rise_max; it is
             nondecreasing, as it must be, and M(N) - N lies in [2, 24]. Grid points missing from the file are
             computed when it is loaded. Growth uses M at the smallest grid point >= ceil x and only Lemma 20
             beyond the grid.
  Verification [Barina 2025]: n_0 > X0 = 2^71 - 1.

Chain bound (new here, elementary). With n_j = N^j(n_0): K = sum_j k_j, and for j >= J,
k_j <= x(n_j) < delta^(j-J) x(n_J). Hence for every J < m
    x(n_J) >= target_J := (K - S_J)(delta - 1)/(delta^(m-J) - 1),
where S_J >= k_0 + ... + k_{J-1}; we use S_J = log2(hi + 1)(delta^J - 1)/(delta - 1), valid because
k_j <= x(n_j) < delta^j x(n_0). A candidate K is ruled out when no odd n_0 in [2^71 + 1, hi] meets
every target_J, J <= Jmax.

Choice of Jmax (auto_jmax, used when Jmax = 0 is given). Since target_J grows like delta^J while the two-rise
chain bound G_J (Growth.G: about delta per two steps, delta^(1/2) = 1.26 per step) grows more slowly, from
some J on the chain bound alone rules out every n_0 <= hi: G_J(log2(hi + 1)) < target_J (chain_J gives the
first such J). Jmax is the smallest J for which this holds for every surviving K of the given m. Imposing more
targets never weakens the search, but the bound is only good while M(N) is tabulated along the chain, up to
N = G_{J-2}. For m <= 100 the binding size is q43 and the rule gives Jmax = 2(m - 91) + 2 (m >= 93; 3 for
m = 92). From m = 101 on q41 = 77,692,117,359,936,589,403 survives and binds: Jmax = 2(m - 88), i.e.
26, 28, 30, 32, 34 for m = 101..105, with M needed up to N = 19,936, 31,623, 50,199, 79,631 and 126,362
(q43 alone would need Jmax = 2(m - 90) and N up to 8,261, 13,113, 20,796, 32,969 for m = 101..104). At Jmax - 2
the chain bound misses the q41 target by about 10%, so the rule cannot give less (a smaller Jmax may still
work, with a larger tree).

The search. The parity vector of the first P steps of T fixes n_0 mod 2^P (Terras). We walk the parity
tree in runs (a climb of exactly k ones, then a fall of exactly l zeros), keep only residue classes with
members in [lo, hi], and prune a class at local minimum t when the exact largest value of n_t over the
class (or of the peak, before the fall is known) gives x(n_t) < tau_t := max_J target_J/delta^(J-t):
by Lemma 20 every member then misses target_J for that J. Classes with at most ENUM members are
listed and each n_0 is followed exactly. All comparisons are made on integers against
floor-type lower bounds of 2^target, so every rounding goes in the safe direction.

Why it can work: a class whose members fill [lo, hi] has used at most about log2(hi) bits, and the
growth those bits can pay for is about 0.585 per bit. A cycle near the Simons-de Weger ceiling needs
growth close to delta per local minimum, which only exact 2-adic coincidences can supply; the search
lists them all.
"""

import os
import sys
import time
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hercher_bootstrap as hb  # noqa: E402  (sets the Decimal precision to 250 digits)

DELTA, LN2 = hb.DELTA, hb.LN2
X0 = 2**71 - 1
LO = 2**71 + 1                     # smallest odd n_0 above X0
POW3 = [3**i for i in range(3000)]
MARGIN = Decimal(10) ** -40


def pow3(k):
    return POW3[k] if k < len(POW3) else 3**k


def v2(n):
    return (n & -n).bit_length() - 1


def next_min(n):
    """For odd n: (climb k, fall l, next local minimum N(n))."""
    k = v2(n + 1)
    peak = ((n + 1) >> k) * pow3(k) - 1
    l = v2(peak)
    return k, l, peak >> l


def lower_pow2(t):
    """An integer B with 0 < B <= 2^t, for a Decimal t >= 0."""
    e = int(t)
    m = int((Decimal(2) ** (t - e)) * Decimal(10) ** 60) - 1
    return max(1, (m << e) // 10**60)


def x_of(n):
    return (Decimal(n + 1).ln() / LN2)


def targets(K, m, hi, Jmax):
    """Lower bounds target_J (J = 1..Jmax) on x(n_J) for an m-cycle with K odd members and n_0 <= hi."""
    x0ub = Decimal((hi + 1).bit_length())          # >= log2(hi + 1)
    out = {}
    for J in range(1, Jmax + 1):
        S = x0ub * (DELTA**J - 1) / (DELTA - 1)
        out[J] = (Decimal(K) - S) * (DELTA - 1) / (DELTA ** (m - J) - 1) * (1 - MARGIN)
    return out


# ---------------------------------------------------------------- two-rise bound (pruning aid)

def two_rise_max(N):
    """M(N): the largest k0 + k1 over odd n < 2^N (k0 = climb of n, k1 = climb of the next minimum N(n)).
    Residue method, exact: n = a 2^k0 - 1 with a odd and a <= 2^(N-k0) (a = 1 if k0 = N). After a fall of
    exactly l, the next minimum n1 = (a 3^k0 - 1)/2^l has n1 + 1 = 0 mod 2^t iff
    a = r := (1 - 2^l) 3^(-k0) (mod 2^(l+t)), and such an admissible a exists iff r mod 2^(l+t) < 2^s,
    s = max(N - k0, 1), i.e. iff bits s .. l+t-1 of r are 0. So the best t for (k0, l) is s + v2(r >> s) - l."""
    best = 0
    for k0 in range(1, N + 1):
        s = max(N - k0, 1)
        B = 2 * N + 2 * k0 + 10                       # > l + t always (l <= N + k0 + 2, t <= N + k0)
        mask = (1 << B) - 1
        inv = pow(3, -k0, 1 << B)
        for l in range(1, N + k0 + 3):
            hi = ((inv - (inv << l)) & mask) >> s
            if hi == 0:
                raise ArithmeticError("precision")
            t = s + v2(hi) - l
            if t >= 1 and k0 + t > best:
                best = k0 + t
    return best


def two_rise_brute(N):
    best = 0
    for n in range(1, 1 << N, 2):
        k0, _, n1 = next_min(n)
        best = max(best, k0 + v2(n1 + 1))
    return best


def fast_two_rise_max(N, rows=None):
    """Exactly two_rise_max(N) (same t(k0, l) = j - l, where j is the lowest 1-bit at or above s of the 2-adic
    r_l = u (1 - 2^l), u = 3^(-k0)), with O(N) word operations per k0 instead of O(N) big-integer ones.
    u = 3^(-k0) mod 2^(4N+10) is updated by u <- 3u, k0 = N, N-1, ..., 1. Write U_w(p) = bits p..p+w-1 of u.
    For each k0 the l are split up:
      l > s:        r_l = u (mod 2^l), so t >= 1 needs bits s..l-1 of u to be 0, i.e. l <= j_u (the lowest 1-bit
                    of u at or above s); then bits l..l+63 of r_l are U_64(l) - U_64(0) (mod 2^64), which is odd
                    (t = 0) for l < j_u, as bit l of u is 0 and u is odd. So only l = j_u counts: t = v2 of that
                    difference if it is not 0 (else exact, as in two_rise_max).
      s < 128:      every l <= s exactly.
      l <= 32:      bits P..s+63 of r_l (P = s - 64) are w - beta (mod 2^128), where w = c - c_l is read off a
                    160-bit chunk of u (c = U_128(P), c_l = U_128(P - l)) and beta in {0, 1} is the borrow from
                    below P. If the low 64 bits of w are not all 0, beta cannot reach bit s, so bits s..s+63 of
                    r_l are w >> 64, and if that is not 0 it gives j exactly. Otherwise: exact.
      32 < l <= s:  bits s..s+31 of r_l are U_32(s) - U_32(s - l) - borrow (mod 2^32). If that is not 0, then
                    j <= s + 31 and k0 + t = N + (j - s) - l <= N - 2, which cannot be the maximum (asserted at
                    the end: the result is >= N - 1). It is 0 only if U_32(s - l) = U_32(s) or U_32(s) - 1
                    (mod 2^32); those l are found by a byte search (the 3 or 4 whole bytes such a window
                    contains), checked, and evaluated exactly.
    rows (a list, for tests): receives for k0 = 1..N the best k0 + t found; it equals the true per-k0 maximum
    whenever that exceeds N - 2."""
    S0, L1 = 128, 32
    BM = 4 * N + 10                          # = the B of two_rise_max for k0 = N, the largest
    MASK = (1 << BM) - 1
    M32, M64, M128, MG = (1 << 32) - 1, (1 << 64) - 1, (1 << 128) - 1, (1 << (L1 + 128)) - 1
    nbytes = (BM + 7) // 8
    best, u, bks = 0, pow(3, -N, 1 << BM), [0] * (N + 1)
    for k0 in range(N, 0, -1):
        if k0 < N:
            u = (3 * u) & MASK                               # u = 3^(-k0) mod 2^BM
        s = max(N - k0, 1)
        B = 2 * N + 2 * k0 + 10                              # as in two_rise_max
        lmax = N + k0 + 2
        bk, cand = 0, []                                     # cand: l to evaluate exactly
        if s < S0:
            us = (u & ((1 << B) - 1)) >> s
            if us == 0:
                raise ArithmeticError("precision")
            ju = s + v2(us)
            if ju <= lmax:
                cand.append(ju)
            cand += range(1, s + 1)
        else:
            full = u.to_bytes(nbytes, "little")
            q0 = (s - 96) >> 3
            C = int.from_bytes(full[q0:q0 + 37], "little") >> ((s - 96) & 7)   # bits s-96 .. s+192 of u
            G, H = C & MG, C >> 96
            if H & M64:
                ju = s + v2(H & M64)
            else:
                us = (u & ((1 << B) - 1)) >> s
                if us == 0:
                    raise ArithmeticError("precision")
                ju = s + v2(us)
            if ju <= lmax:                                   # l = j_u > s
                d = (((H >> (ju - s)) & M64) - (u & M64)) & M64 if ju - s <= 128 else 0
                if d:
                    bk = k0 + v2(d)
                else:
                    cand.append(ju)
            c = G >> L1                                      # l <= 32
            for l in range(1, L1 + 1):
                w = (c - (G >> (L1 - l))) & M128
                W = w >> 64
                if W and w & M64:
                    if k0 + s + v2(W) - l > bk:               # t = s + v2(W) - l >= s - 32 >= 1
                        bk = k0 + s + v2(W) - l
                else:
                    cand.append(l)
            Us = H & M32                                     # 32 < l <= s: p = s - l <= pmax
            pmax = s - L1 - 1
            buf = full[:(pmax + 32) // 8 + 2]
            qmax = pmax >> 3
            for T in (Us, (Us - 1) & M32):
                q = buf.find(T.to_bytes(4, "little"))       # p = 8q
                while 0 <= q <= qmax:
                    cand.append(s - 8 * q)
                    q = buf.find(T.to_bytes(4, "little"), q + 1)
                for rr in range(1, 8):                       # p = 8q + rr: bytes q+1..q+3 are whole
                    needle = ((T >> (8 - rr)) & 0xFFFFFF).to_bytes(3, "little")
                    i = buf.find(needle, 1)
                    while 1 <= i <= qmax + 1:
                        q = i - 1
                        if 8 * q + rr <= pmax and (int.from_bytes(buf[q:q + 5], "little") >> rr) & M32 == T:
                            cand.append(s - 8 * q - rr)
                        i = buf.find(needle, i + 1)
        if cand:
            mask = (1 << B) - 1
            uB = u & mask
            for l in cand:
                hi = ((uB - (uB << l)) & mask) >> s
                if hi == 0:
                    raise ArithmeticError("precision")
                t = s + v2(hi) - l
                if t >= 1 and k0 + t > bk:
                    bk = k0 + t
        bks[k0] = bk
        best = max(best, bk)
    if rows is not None:
        rows.extend(bks[1:])
    assert N <= S0 or best >= N - 1
    return best


TWO_RISE_GRID = (list(range(16, 161)) + list(range(164, 401, 4)) + list(range(416, 1601, 16))
                 + list(range(1632, 4001, 32)) + list(range(4016, 6401, 16)) + list(range(6432, 12801, 32))
                 + list(range(12864, 25601, 64)) + list(range(25728, 51201, 128)) + list(range(51456, 81921, 256))
                 + list(range(82432, 131073, 512)))
TWO_RISE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "two_rise_table.json")


def _two_rise_job(N):
    t = time.time()
    return N, fast_two_rise_max(N), time.time() - t


def two_rise_table(grid=TWO_RISE_GRID, path=TWO_RISE_FILE, procs=1, log=None):
    """M(N) on a grid, cached in a JSON file. Grid points missing from the file are computed with
    fast_two_rise_max (in `procs` processes, largest N first; the file is rewritten after every new value, so an
    interrupted run loses nothing). The whole table is then checked to be nondecreasing, as M must be."""
    import json
    tab = {}
    if os.path.exists(path):
        with open(path) as f:
            tab = {int(k): v for k, v in json.load(f).items()}
    todo = sorted(set(grid) - set(tab), reverse=True)

    def save():
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump({str(N): tab[N] for N in sorted(tab)}, f)
        os.replace(tmp, path)

    if todo:
        if procs > 1:
            import multiprocessing as mp
            with mp.Pool(procs) as pool:
                results = pool.imap_unordered(_two_rise_job, todo)
                for N, v, dt in results:
                    tab[N] = v
                    save()
                    if log:
                        log(f"M({N}) = {v} = N + {v - N} ({dt:.1f} s)")
        else:
            for N in todo:
                N, v, dt = _two_rise_job(N)
                tab[N] = v
                save()
                if log:
                    log(f"M({N}) = {v} = N + {v - N} ({dt:.1f} s)")
    Ns = sorted(tab)
    assert all(tab[a] <= tab[b] for a, b in zip(Ns, Ns[1:])), "M(N) is not nondecreasing"
    return tab


class Growth:
    """Upper bounds on x(n_{t+s}) from x(n_t) <= X, for chains of cycle minima (all > 2^71 - 1).
    One step (Lemma 20): x' < delta X. Two steps: x(n_{t+1}) < x(n_t) + (delta - 1) k_t - l_t + eps with
    eps = log2(1 + 1/n_{t+1}) and l_t >= 1, so x(n_{t+2}) < X + (delta - 1) M(ceil X) - 2 + 2 eps, where M is
    taken at the smallest grid point >= ceil X (M is nondecreasing). Beyond the grid only Lemma 20 is used."""

    def __init__(self, table, eps=2.0**-60):
        import bisect
        self.Ns, self.M, self.eps, self._bis = sorted(table), table, eps, bisect.bisect_left
        self.d = float(DELTA)

    def G2(self, X):
        i = self._bis(self.Ns, -int(-X // 1))
        b = self.d * self.d * X
        if i < len(self.Ns):
            b = min(b, X + (self.d - 1) * self.M[self.Ns[i]] - 2 + 2 * self.eps)
        return b

    def G(self, s, X):
        g = [X, self.d * X]
        for i in range(2, s + 1):
            g.append(min(self.d * g[i - 1], self.G2(g[i - 2])))
        return g[s]

    def inverse(self, s, y):
        """A value X with G_s(X) < y, as large as bisection finds (0 if none)."""
        lo, hi = 0.0, float(y)
        if self.G(s, lo) >= y:
            return 0.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if self.G(s, mid) < y * (1 - 1e-12):
                lo = mid
            else:
                hi = mid
        return lo


class Search:
    """Every odd n_0 in [lo, hi] with x(N^J(n_0)) >= tgt[J] for all J <= Jmax (exact, by 2-adic tree search)."""

    def __init__(self, lo, hi, tgt, enum_limit=32, cap=2 * 10**7, growth=None):
        self.lo, self.hi, self.Jmax = lo, hi, max(tgt)
        self.THt = {J: lower_pow2(tgt[J]) for J in tgt}
        tau = {t: max(tgt[J] / DELTA ** (J - t) for J in range(t, self.Jmax + 1)) * (1 - MARGIN)
               for t in range(1, self.Jmax + 1)}
        if growth is not None:          # sharper: x(n_t) <= X forces x(n_J) <= G_{J-t}(X) < target_J
            for t in tau:
                g = max(growth.inverse(J - t, float(tgt[J])) for J in range(t, self.Jmax + 1))
                tau[t] = max(tau[t], Decimal(repr(g)) * (1 - Decimal(10) ** -9))
        self.THp = {t: lower_pow2(tau[t]) for t in tau}
        self.enum_limit, self.cap = enum_limit, cap
        self.nodes = self.followed = 0
        self.survivors, self.undecided = [], []
        self.best = None          # (fraction of target reached at the worst J, n_0) among followed n_0

    # residue classes n_0 = r (mod 2^P), members r + s 2^P in [lo, hi]
    def members(self, r, P):
        step = 1 << P
        s_min = max(0, -((r - self.lo) // step))
        s_max = (self.hi - r) // step
        return (s_min, s_max) if s_max >= s_min else None

    @staticmethod
    def extend(r, P, o, c, bit):
        """Fix the parity of T^P(n_0) to `bit`. (o, c): T^P(n_0) = (3^o n_0 + c)/2^P on the class."""
        y = (pow3(o) * r + c) >> P
        r2 = r + (((bit ^ y) & 1) << P)
        if bit:
            return r2, P + 1, o + 1, 3 * c + (1 << P)
        return r2, P + 1, o, c

    def follow(self, r, P, mem):
        for s in range(mem[0], mem[1] + 1):
            self.check(r + (s << P))

    def check(self, n0):
        """Follow n_0 exactly; it survives if n_J + 1 >= 2^target_J (lower bound) for every J."""
        self.followed += 1
        n, worst = n0, None
        for J in range(1, self.Jmax + 1):
            _, _, n = next_min(n)
            if n + 1 < self.THt[J]:
                frac = (n + 1).bit_length() / self.THt[J].bit_length()
                if self.best is None or frac > self.best[0]:
                    self.best = (frac, n0, J)
                return
        self.survivors.append(n0)

    def run(self):
        stack = [(0, 0, 1, 1, 1, 1)]          # (t, M_t, r, P, o, c): prefix of length P = M_t + 1, last bit 1
        while stack:
            t, M, r, P, o, c = stack.pop()
            self.climb(t, M, r, P, o, c, stack)
            if self.nodes > self.cap:
                raise RuntimeError("node cap reached")
        return self

    def climb(self, t, M, r, P, o, c, stack):
        S = (r, P, o, c)                      # climb of length >= k, k = P - M
        while True:
            self.nodes += 1
            rS, PS, oS, cS = S
            k = PS - M
            child = self.extend(rS, PS, oS, cS, 0)          # climb exactly k
            mem = self.members(child[0], child[1])
            if mem:
                n0max = child[0] + (mem[1] << child[1])
                peak_max = (pow3(oS) * n0max + cS) >> PS     # the peak T^{M+k}(n_0) is even; n_{t+1} <= peak/2
                if (peak_max >> 1) + 1 >= self.THp[t + 1]:
                    if mem[1] - mem[0] < self.enum_limit:
                        self.follow(child[0], child[1], mem)
                    else:
                        self.fall(t, child, peak_max, stack)
            S = self.extend(rS, PS, oS, cS, 1)             # climb at least k + 1
            mem = self.members(S[0], S[1])
            if not mem:
                return
            if mem[1] - mem[0] < self.enum_limit:
                self.follow(S[0], S[1], mem)
                return

    def fall(self, t, F, peak_max, stack):
        l = 1
        while True:
            self.nodes += 1
            rF, PF, oF, cF = F                                  # fall of length >= l
            B = self.extend(rF, PF, oF, cF, 1)                 # fall exactly l: next minimum n_{t+1}
            mem = self.members(B[0], B[1])
            if mem:
                n0max = B[0] + (mem[1] << B[1])
                nmax = (pow3(oF) * n0max + cF) >> PF            # n_{t+1} = T^{PF}(n_0)
                if nmax + 1 >= self.THp[t + 1]:
                    if mem[1] - mem[0] < self.enum_limit:
                        self.follow(B[0], B[1], mem)
                    elif t + 1 == self.Jmax:
                        self.undecided.append((B[0], B[1], mem))
                    else:
                        stack.append((t + 1, PF, B[0], B[1], B[2], B[3]))
            if (peak_max >> (l + 1)) + 1 < self.THp[t + 1]:    # every longer fall is pruned
                return
            F = self.extend(rF, PF, oF, cF, 0)
            l += 1
            mem = self.members(F[0], F[1])
            if not mem:
                return
            if mem[1] - mem[0] < self.enum_limit:
                self.follow(F[0], F[1], mem)
                return


# ---------------------------------------------------------------- candidates from the exact check

def all_survivors(m, cap=5000):
    """Every K below U(m) that Cor 17 + Thm 21 of [H] allow at X0 = 2^71 - 1, with its eta."""
    cyc = hb.Cycle(m, X0)
    stop = hb.floor_(hb.upper_bound(m)) + 1
    c17 = cyc.S17() / (3 * LN2) * (1 + hb.SAFE)
    out, A = [], 1
    while A < stop and len(out) < cap:
        B = min(stop, max(2 * A, A + 10**6))
        for q in hb.hits(A, B, c17):
            eta = hb.ceil_(q * DELTA) - q * DELTA
            if eta < cyc.best_S(q) / (3 * LN2) * (1 + hb.SAFE):
                out.append((q, eta))
        A = B
    return out


def hi_bound(m, eta):
    """An integer at least m/(eta ln 2): the smallest member n_0 is below it."""
    return hb.floor_(Decimal(m) / (eta * LN2) * (1 + MARGIN)) + 1


def window(cyc, m2, K):
    """[H] Thm 21 as corrected (2026 corrigendum): for a valid m2, the m2 largest minima carry
    sum T(n_i) <= 3/(2^v - 1) + 3(m2 - 1)/(2^v - 1)^delta. This is S21 without the term F for the rest."""
    m, X0d = cyc.m, cyc.X0
    F = 0 if m2 == m else (3 / X0d if m2 == m - 1 else Decimal(97 * (m - m2) + 73) / (54 * X0d))
    return cyc.S21(m2, K) - F


def hi_bound21(m, K, eta):
    """A sharper bound on n_0 (None if no valid m2 helps). By Thm 16, sum_i T(n_i) > 3 eta ln 2 = 3 Lambda.
    If the m2 largest minima carry at most W < 3 Lambda, the other m - m2 carry more than 3 Lambda - W,
    and each carries T(n_i) < 3/n_i <= 3/n_0 (Remark 7), so n_0 < (m - m2)/(Lambda - W/3)."""
    cyc = hb.Cycle(m, X0)
    lam = eta * LN2 * (1 - MARGIN)
    best = None
    for m2 in cyc.valid_m2(K):
        if m2 == m:
            continue
        den = lam - window(cyc, m2, K) / 3 * (1 + MARGIN)
        if den > 0:
            h = hb.floor_(Decimal(m - m2) / den) + 1
            if best is None or h < best[0]:
                best = (h, m2)
    return best


def rule_out(K, m, eta, Jmax=6, enum_limit=32, cap=2 * 10**7, growth=None):
    hi = hi_bound(m, eta)
    b21 = hi_bound21(m, K, eta)
    if b21 and b21[0] < hi:
        hi = b21[0]
    tgt = targets(K, m, hi, Jmax)
    s = Search(LO, hi, tgt, enum_limit=enum_limit, cap=cap, growth=growth).run()
    return s, hi, tgt


# ---------------------------------------------------------------- self-checks

def brute_survivors(lo, hi, THt):
    out = []
    for n0 in range(lo | 1, hi + 1, 2):
        n, ok = n0, True
        for J in range(1, max(THt) + 1):
            _, _, n = next_min(n)
            if n + 1 < THt[J]:
                ok = False
                break
        if ok:
            out.append(n0)
    return out


def self_checks(quick=True):
    import random
    rng = random.Random(1)
    # next_min agrees with stepping T one step at a time
    for _ in range(2000):
        n = rng.randrange(3, 10**30) | 1
        k, l, nxt = next_min(n)
        y, kk, ll = n, 0, 0
        while y & 1:
            y, kk = (3 * y + 1) // 2, kk + 1
        while not y & 1:
            y, ll = y // 2, ll + 1
        assert (k, l, nxt) == (kk, ll, y)
        assert k <= x_of(n) and x_of(nxt) < DELTA * x_of(n)          # Lemmas 8 and 20
    # the parity tree: extend() reproduces n mod 2^P and the affine form of T^P
    for _ in range(300):
        n = rng.randrange(3, 2**90) | 1
        r, P, o, c, y = 1, 1, 1, 1, (3 * n + 1) // 2
        while P < 120:
            bit = y & 1
            r, P, o, c = Search.extend(r, P, o, c, bit)
            y = (3 * y + 1) // 2 if bit else y // 2
            assert r == n % (1 << P) and (pow3(o) * n + c) >> P == y and (pow3(o) * n + c) % (1 << P) == 0
    # the two-rise maximum M(N): residue method = brute force = fast routine; fast routine = residue method
    # (its window paths start at N = 129) and = the stored values that two_rise_max computed (N <= 4000)
    for N in range(2, 15):
        assert two_rise_max(N) == two_rise_brute(N) == fast_two_rise_max(N), N
    for N in ([130, 200, 300] if quick else [130, 200, 300, 600, 1000]):
        assert fast_two_rise_max(N) == two_rise_max(N), N
    if os.path.exists(TWO_RISE_FILE):
        import json
        with open(TWO_RISE_FILE) as f:
            stored = {int(k): v for k, v in json.load(f).items()}
        for N in sorted(stored):
            if N <= (1000 if quick else 4000):
                assert fast_two_rise_max(N) == stored[N], N
    small_growth = Growth({N: two_rise_max(N) for N in range(1, 81)}, eps=1.0)
    # the search finds exactly the brute-force survivors on small ranges
    ranges = [(2**14 + 1, 2**18)] if quick else [(2**14 + 1, 2**18), (2**18 + 1, 2**22)]
    for lo, hi in ranges:
        x0 = Decimal((hi + 1).bit_length())
        for f, Jmax in [(Decimal("0.30"), 4), (Decimal("0.40"), 4), (Decimal("0.22"), 5), (Decimal("0.5"), 3)]:
            tgt = {J: f * DELTA**J * x0 for J in range(1, Jmax + 1)}
            s = Search(lo, hi, tgt, enum_limit=8).run()
            assert not s.undecided
            want = brute_survivors(lo, hi, s.THt)
            assert sorted(s.survivors) == want, (lo, hi, f, Jmax)
            # the same with two-rise pruning (eps = 1 bit: these chains may contain tiny minima)
            s2 = Search(lo, hi, tgt, enum_limit=8, growth=small_growth).run()
            assert not s2.undecided and sorted(s2.survivors) == want, ("two-rise", lo, hi, f, Jmax)
            assert s2.nodes <= s.nodes
    print("self-checks: PASS (next_min vs T, Lemmas 8 and 20, parity tree residues, two-rise M(N): residue method "
          "= brute force = fast routine = stored table, search with and without two-rise pruning = brute force)")


def chain_J(K, m, hi, growth):
    """The smallest J < m at which the two-rise chain bound from x(n_0) <= log2(hi + 1) misses the target,
    G_J(log2(hi + 1)) < target_J (None if there is none). Floating point: it only chooses Jmax."""
    x0 = float(x_of(hi))
    tgt = targets(K, m, hi, m - 1)
    for J in range(1, m):
        if growth.G(J, x0) < float(tgt[J]):
            return J
    return None


def auto_jmax(m, surv, growth):
    """Automatic Jmax: the smallest J such that for every surviving K the two-rise chain bound misses some
    target_J' with J' <= J (the largest chain_J). Without two-rise pruning, or if chain_J is None for some K,
    the old rule max(6, 2(m - 91) + 2)."""
    old = max(6, 2 * (m - 91) + 2)
    if growth is None:
        return old
    Js = []
    for K, eta in surv:
        hi = hi_bound(m, eta)
        b21 = hi_bound21(m, K, eta)
        if b21 and b21[0] < hi:
            hi = b21[0]
        Js.append(chain_J(K, m, hi, growth))
    return old if None in Js else max(Js)


def run_m(m, Jmax=0, cap=2 * 10**7, log=print, growth=None):
    """Try to rule out every K that survives [H] for this m (Jmax = 0: auto_jmax). True if all are ruled out."""
    t0 = time.time()
    surv = all_survivors(m)
    log(f"m = {m}: {len(surv)} cycle size(s) survive [H] below U({m})")
    if not Jmax:
        Jmax = auto_jmax(m, surv, growth)
        log(f"  Jmax = {Jmax} (automatic)")
    ok_all = True
    for K, eta in sorted(surv, key=lambda s: -s[1]):          # larger eta = smaller range for n_0 first
        t1 = time.time()
        b21 = hi_bound21(m, K, eta)
        try:
            s, hi, tgt = rule_out(K, m, eta, Jmax=Jmax, cap=cap, growth=growth)
        except RuntimeError as e:
            ok_all = False
            log(f"  K = {K:,}: {e} ({time.time() - t1:.0f} s)")
            continue
        ok = not s.survivors and not s.undecided
        ok_all &= ok
        src = f"Thm 21 with m2 = {b21[1]}" if b21 and b21[0] == hi else "Thm 16 + Remark 7"
        log(f"  K = {K:,} ({float(Decimal(K) / 205632218873398596256):.3f} q43): eta = {float(eta):.4e}, "
            f"n_0 < {float(hi):.4e} = 2^{float(x_of(hi)):.2f} ({src})")
        log("    targets x(n_J) >= " + ", ".join(f"{float(v):.1f}" for v in tgt.values()))
        log(f"    {s.nodes:,} tree nodes, {s.followed:,} n_0 followed, survivors {len(s.survivors)}, "
            f"undecided {len(s.undecided)} -> {'RULED OUT' if ok else 'NOT ruled out'} ({time.time() - t1:.1f} s)")
    log(f"m = {m}: {'EXCLUDED' if ok_all else 'NOT excluded'} ({time.time() - t0:.0f} s)")
    return ok_all


def main():
    """python3 blocker_search.py [m_lo [m_hi [cap [Jmax [tworise]]]]]
    default: self-checks, then m = 92..93 with cap 2e7, automatic Jmax (auto_jmax), two-rise pruning on
    (tworise = 0: off)."""
    args = [int(float(a)) for a in sys.argv[1:]]
    m_lo = args[0] if args else 92
    m_hi = args[1] if len(args) > 1 else (m_lo if args else 93)
    cap = args[2] if len(args) > 2 else 2 * 10**7
    Jmax = args[3] if len(args) > 3 else 0                 # 0 = automatic (auto_jmax)
    growth = Growth(two_rise_table(), eps=2.0**-60) if (args[4] if len(args) > 4 else 1) else None
    t0 = time.time()
    self_checks()
    print(f"\nX0 = 2^71 - 1; candidates come from the exact check in hercher_bootstrap.py; "
          f"Jmax = {Jmax or 'automatic'}; "
          f"two-rise pruning {'on (M(N) for N <= %d)' % max(growth.Ns) if growth else 'off'}", flush=True)
    for m in range(m_lo, m_hi + 1):
        run_m(m, Jmax=Jmax, cap=cap, log=lambda s: print(s, flush=True), growth=growth)
    print(f"time {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
