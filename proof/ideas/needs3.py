"""Where the verify_cycles3 chain (--extra --m3) asks for table values, for given (m, K) (agent "m3-table").

For each K: the rounds of verify_cycles3.rule_out (same code: chain, target, Lemma 9), and for every round the
lookups of the two- and three-step terms that land beyond the table or on a table point more than `slack` above
the lookup (where a new exact point would lower the bound).  Optional what-if: model values M_r(N) = N + e on
given lookups (NOT a proof; only to choose which exact points to compute).

usage: python3 needs3.py m K1,K2,... [--slack 0.002] [--m3max 3500] [--m2max 9000000]
                         [--whatif3 E] [--whatif2 E] [--rounds-only]"""
import sys
from fractions import Fraction as Fr

ROOT = '/mnt/project-files/collatz/'
_argv = sys.argv
sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof')
import verify_cycles3 as v          # noqa: E402
sys.argv = _argv


def opt(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def ceil64(g):
    return -((-g) >> v.SC)


def lookups(G, m, slack, m3max, m2max):
    """(needs3, needs2): lookups N = ceil(G[j]) used by the r-step term at j + r, with no table point in
    [N, N (1 + slack)] and N <= cap."""
    n3, n2 = set(), set()
    for j in range(0, m - 3):                      # three-step term at j + 3 <= m - 1
        N = ceil64(G[j])
        i = v.bisect.bisect_left(v.M3N, N)
        if N <= m3max and (i == len(v.M3N) or v.M3N[i] > N * (1 + slack)):
            n3.add(N)
    for j in range(0, m - 2):                      # two-step term at j + 2 <= m - 1
        N = ceil64(G[j])
        i = v.bisect.bisect_left(v.MN, N)
        if v.MN[0] <= N <= m2max and (i == len(v.MN) or v.MN[i] > N * (1 + slack)) and N > 131072:
            n2.add(N)
    return sorted(n3), sorted(n2)


def status(m, K, slack, m3max, m2max, verbose=True):
    """The rounds of rule_out, with lookups per round. Returns (verdict, rounds info)."""
    eta_lo = None
    P = -((-K * v.D_LO.numerator) // v.D_LO.denominator)
    eta_lo = P - K * v.D_HI
    assert eta_lo > 0
    lam = eta_lo * v.LN2_LO
    hi = Fr(m) / lam
    info = []
    for rounds in range(20):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (v.SC - 10)
        G = v.chain(X0, m)
        tot = sum(G)
        n3, n2 = lookups(G, m, slack, m3max, m2max)
        info.append(dict(round=rounds, x0=X0 / 2 ** 64, sumK=tot / (K * v.ONE), n3=n3, n2=n2))
        if verbose:
            print(f"  K = {K} m = {m} round {rounds}: x0 = {X0 / 2**64:.4f}, sum/K = {tot / (K * v.ONE):.4f}; "
                  f"M_3 needs {n3}; M_2 needs {n2}", flush=True)
        if K * v.ONE >= tot:
            return 'sum', info
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * v.ONE - S
            tf = num // (v.GEOM[m - J] * v.ONE) if num > 0 else 0
            tf = max(tf, v.target(K, S, J, m, G))
            if tf <= 71:
                A += 1
            else:
                E += Fr(1, 2 ** tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return 'none(E>=Lambda)', info
        hi2 = (1 + A) / (lam - E)
        info[-1]['n0'] = float(hi2 / 2 ** 71)
        if verbose:
            print(f"    Lemma 9: |A| = {A}, E/Lambda = {float(E / lam):.3g}, n_0 < {float(hi2 / 2**71):.4g} 2^71", flush=True)
        if hi2 <= v.LO:
            return 'n0', info
        if hi2 >= hi:
            return 'none(stuck)', info
        hi = hi2
    return 'none(rounds)', info


def main():
    m = int(sys.argv[1])
    Ks = [int(x) for x in sys.argv[2].split(',')]
    slack, m3max, m2max = opt('--slack', 0.002), opt('--m3max', 3500), opt('--m2max', 9000000)
    v.load_table(extra=True)
    v.load_m3()
    print(f"M_2: {len(v.MN)} points, N <= {v.MN[-1]}; M_3: {len(v.M3N)} points, N = {v.M3N[0]}..{v.M3N[-1]}")
    w3, w2 = opt('--whatif3', -1), opt('--whatif2', -1)
    for K in Ks:
        how, info = status(m, K, slack, m3max, m2max)
        print(f"K = {K}, m = {m}: {how}", flush=True)
        if (w3 >= 0 or w2 >= 0) and not how.startswith(('sum', 'n0')):
            # what-if: model points at every lookup of every round, repeated until nothing new is asked
            saved3, saved2 = dict(v.M3TAB), dict(v.MTAB)
            for it in range(12):
                add3 = sorted({N for r in info for N in r['n3']}) if w3 >= 0 else []
                add2 = sorted({N for r in info for N in r['n2']}) if w2 >= 0 else []
                if not add3 and not add2:
                    break
                for N in add3:
                    v.M3TAB[N] = N + w3
                for N in add2:
                    v.MTAB[N] = N + w2
                v.M3N[:] = sorted(v.M3TAB)
                v.MN[:] = sorted(v.MTAB)
                how, info = status(m, K, slack, m3max, m2max, verbose=False)
                print(f"   what-if pass {it}: +{len(add3)} M_3 (N + {w3}), +{len(add2)} M_2 (N + {w2}) -> {how}, "
                      f"sum/K {info[0]['sumK']:.4f} -> {info[-1]['sumK']:.4f}", flush=True)
            v.M3TAB.clear(); v.M3TAB.update(saved3); v.M3N[:] = sorted(v.M3TAB)
            v.MTAB.clear(); v.MTAB.update(saved2); v.MN[:] = sorted(v.MTAB)


if __name__ == '__main__':
    main()
