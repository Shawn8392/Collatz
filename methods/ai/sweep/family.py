# family.py (agent "sweep", 24 Dec 2026)
# h+ for T-variants "stop on entering S mod 2^k" (T-convention: only T-values n, (3n+1)/2, n/2 are tested against S),
# using the lead's hplus.py (graph / analyse).  Parity words: n mod 2^k <-> first k T-parities (Terras), so
# "the T-orbit avoids S" <-> the parity sequence avoids F = {Tpar(r,k) : r in S} at every position.
# Also: C-convention value (hplus.forbidden) for comparison, the SCC data, and an SRS generator in YAH's format.
# Usage: python3 family.py check | scan | srs K S1,S2,... OUTFILE
import sys, itertools, math
sys.path.insert(0, '/mnt/project-files/collatz/methods/deep/frontier')
import hplus as H

def hp_T(S, k):
    F = set(H.Tpar(r, k) for r in S)
    n, E = H.graph(F, k)
    res = H.analyse(n, E)
    hp = [r[3] for r in res if r[3] is not None]
    hard = any(r[1] > 1e-9 and r[2] > 0 for r in res)          # positive-entropy SCC with an expanding cycle
    growing = any(r[2] > 0 for r in res)
    return (max(hp) if hp else None), hard, growing, res

def hp_C(S, k):
    n, E = H.graph(H.forbidden(list(S), k), k)
    res = H.analyse(n, E)
    hp = [r[3] for r in res if r[3] is not None]
    return max(hp) if hp else None

# ---- SRS generator (YAH alphabet: a=bin 0, b=bin 1, c='/', d='.', e,f,g = ternary 0,1,2) ----
X = ['ae ->= ea', 'af ->= eb', 'ag ->= fa', 'be ->= fb', 'bf ->= ga', 'bg ->= gb', 'ce ->= cb', 'cf ->= caa', 'cg ->= cab']
def B(x, n): return ''.join('b' if (x >> (n - 1 - i)) & 1 else 'a' for i in range(n))

def srs_T(k, S):
    """Relative top-termination problem for the T-variant that stops on n mod 2^k in S.
    If S has no even class: YAH style, 'ad ->| d' plus one rule per allowed odd class (k-bit context).
    If S has even classes: every allowed class (even or odd) gets a rule with k-bit context."""
    M = 1 << k
    S = set(x % M for x in S)
    rules = []
    if not any(r % 2 == 0 for r in S):
        rules.append('ad ->| d')
    else:
        for r in range(0, M, 2):
            if r not in S:
                rules.append('%sd ->| %sd' % (B(r, k), B(r >> 1, k - 1)))
    for r in range(1, M, 2):
        if r in S: continue
        y = (3 * r + 1) // 2; j, s_ = divmod(y, 1 << (k - 1))
        rules.append('%sd ->| %s%sd' % (B(r, k), 'efg'[j], B(s_, k - 1)))
    return '\n'.join(rules + X) + '\n'

def check_generator():
    # must reproduce YAH's relative/*.srs for the T-variants (order-insensitive)
    import os
    base = '/home/user/work/relative_yah/'
    cases = {'collatz-T-1mod4': (2, [1]), 'collatz-T-3mod4': (2, [3]), 'collatz-T-1or5mod8': (3, [1, 5]),
             'collatz-T-1or7mod8': (3, [1, 7]), 'collatz-T-3mod8': (3, [3])}
    for name, (k, S) in cases.items():
        mine = set(srs_T(k, S).strip().split('\n'))
        theirs = set(l.strip() for l in open(base + name + '.srs') if l.strip())
        print('%-20s generator matches YAH file: %s' % (name, mine == theirs), '' if mine == theirs else (sorted(mine ^ theirs)))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'check':
        print('Reproduction of the three reference values:')
        for k, S, ref, conv in [(4, [4, 7, 13], 0.1436, 'C'), (4, [1, 4, 7, 13], 0.1436, 'T'), (4, [1, 7, 13], 0.1566, 'T'),
                                (3, [5, 7], 0.3209, 'T'), (4, [4, 7, 13], None, 'T')]:
            v = hp_C(S, k) if conv == 'C' else hp_T(S, k)[0]
            print('  %s-convention S=%s mod %d: h+ = %s   (reference %s)' % (conv, S, 1 << k, 'none' if v is None else '%.4f' % v, ref))
        check_generator()
    elif cmd == 'scan':
        for k in (3, 4):
            M = 1 << k
            rows = []
            for size in (range(1, M) if k == 3 else range(1, 5)):
                for S in itertools.combinations(range(M), size):
                    hp, hard, growing, res = hp_T(S, k)
                    rows.append((S, hp, hard, growing))
            pos = sorted([r for r in rows if r[1] is not None and r[1] > 1e-9], key=lambda r: (r[1], len(r[0])))
            zero = [r for r in rows if r[1] is not None and r[1] <= 1e-9]
            none = [r for r in rows if r[1] is None]
            print('mod %d (T-convention), %d nonempty S (all for k=3, |S|<=4 for k=4): no growing SCC %d, h+ = 0 with growing SCC %d, h+ > 0 %d' % (M, len(rows), len(none), len(zero), len(pos)))
            print('   flag check: h+>0 <-> positive-entropy SCC with expanding cycle: %s' % all((r[1] is not None and r[1] > 1e-9) == r[2] for r in rows))
            vals = sorted(set(round(r[1], 4) for r in pos))
            print('   distinct positive h+ values <= 0.40:', [v for v in vals if v <= 0.40])
            for v in [v for v in vals if v <= 0.40]:
                ex = [r[0] for r in pos if round(r[1], 4) == v]
                odd = [S for S in ex if all(x % 2 for x in S)]
                print('     h+=%.4f: %d sets; smallest: %s; odd-only smallest: %s' % (v, len(ex), sorted(ex, key=len)[:4], sorted(odd, key=len)[:4]))
            for size in (1, 2, 3):
                z = [r[0] for r in zero if len(r[0]) == size]
                zo = [S for S in z if all(x % 2 for x in S)]
                print('   |S|=%d with h+=0 (growing SCC present): %d, odd-only: %d e.g. %s' % (size, len(z), len(zo), zo[:12]))
    elif cmd == 'srs':
        k = int(sys.argv[2]); S = [int(x) for x in sys.argv[3].split(',')]
        open(sys.argv[4], 'w').write(srs_T(k, S))
