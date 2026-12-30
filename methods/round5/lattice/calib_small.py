# Calibration 1: for small J, the lattice search must return exactly the brute-force set {x : |x| < 2^ell, x follows J blocks}
import sys, math, itertools, time
sys.path.insert(0, '/tmp/latt')
from a3lat import setup, search, exact_rep, log2_expected_points
def brute(P):
    J, M = P['J'], P['M']; out = set()
    for bits in range(1 << J):
        w = [(bits >> j) & 1 for j in range(J)]
        r = exact_rep(w, P)
        for x in (r, r - M):
            if abs(x) < 2 ** P['ell']: out.add(x)
    return out
tot_checked = 0
for J in range(4, 15):
    P0 = setup(J, 24 * J - 1)
    allx = sorted(abs(x) for x in brute(P0))
    m = allx[0]
    base = m.bit_length()
    for ell in ((base - 1, base, base + 1, base + 2) if J < 12 else (base - 1, base, base + 1)):
        P = setup(J, ell)
        res = search(P, nmax=4_000_000)
        lat = set(x for x, w, f in res['hits'])
        bf = brute(P)
        ok = (lat == bf) and res['complete']
        tot_checked += 1
        print("J=%2d ell=%3d  brute=%3d lattice=%3d points=%7d log2E=%5.1f  %s  (%.1fs)" % (J, ell, len(bf), len(lat), res['points'], log2_expected_points(P), "MATCH" if ok else "MISMATCH", res['t_red'] + res['t_enum']), flush=True)
        assert ok
print("all", tot_checked, "cases match")
