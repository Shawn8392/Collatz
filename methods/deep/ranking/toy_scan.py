# Scan T-trajectory weakenings "avoid a set of odd classes mod 2^k" for small positive h+ (uses the lead's hplus.py).
# For each variant also report whether some SCC has positive entropy AND an expanding cycle (the A/B hypothesis of
# ranking.md, = hplus.py's COLLATZ-LIKE flag).
import sys, itertools, io, contextlib
sys.path.insert(0, '/mnt/project-files/collatz/methods/deep/frontier')
import hplus as H

def variant(R, k):
    F = set(H.Tpar(r, k) for r in R)      # odd classes only: T-trajectory avoids them
    n, E = H.graph(F, k)
    res = H.analyse(n, E)
    hp = [r[3] for r in res if r[3] is not None]
    hard = any(r[1] > 1e-9 and r[2] > 0 for r in res)
    return (max(hp) if hp else None), hard, max([r[1] for r in res], default=0.0)

for k in (3, 4, 5):
    M = 1 << k
    odds = list(range(1, M, 2))
    rows = []
    for size in (1, 2, 3):
        for R in itertools.combinations(odds, size):
            hp, hard, h = variant(R, k)
            rows.append((hp if hp is not None else -1, R, hard, h))
    rows.sort()
    pos = [r for r in rows if r[0] > 1e-9]
    print('mod %d: %d variants; smallest positive h+:' % (M, len(rows)))
    for r in pos[:8]:
        print('   avoid %-14s h+=%.4f  h=%.3f  collatz-like=%s' % (r[1], r[0], r[3], r[2]))
    zero_growing = [r for r in rows if abs(r[0]) < 1e-9]
    print('   h+ = 0 exactly (growing part of zero entropy): %d variants, e.g. %s' % (len(zero_growing), [r[1] for r in zero_growing[:6]]))
    print('   any variant with h+ = 0 but collatz-like? %s' % [r[1] for r in rows if r[0] <= 1e-9 and r[2]][:5])
    print('   any variant with h+ > 0 but not collatz-like? %s' % [r[1] for r in rows if r[0] > 1e-9 and not r[2]][:5])
