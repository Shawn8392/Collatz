#!/usr/bin/env python3
"""KT1b: same LP as pagoda_lp.py (hybrid variant alpha + phi(n mod 16) + beta*v2(n+1)) but with
ALL coefficients normalised to [-1,1], so delta* <= 0 is a scale-free non-existence statement for
the class (on the sampled constraints, hence for the class), up to LP floating tolerance."""
import random, sys, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
exec(open(__file__.replace('pagoda_strict.py', 'pagoda_lp.py')).read().split('if __name__')[0])

def max_margin_strict(xs, ys, use_phi=True, use_beta=True):
    D = featmat(ys, use_phi, use_beta) - featmat(xs, use_phi, use_beta)
    D = np.unique(D, axis=0)
    A = np.hstack([D, np.ones((D.shape[0], 1))])
    nv = A.shape[1]
    cobj = np.zeros(nv); cobj[-1] = -1.0
    bounds = [(-1, 1)] * (nv - 1) + [(None, 10.0)]
    res = linprog(cobj, A_ub=csr_matrix(A), b_ub=np.zeros(A.shape[0]), bounds=bounds, method="highs")
    return (res.x[-1] if res.status == 0 else None), D.shape[0]

if __name__ == "__main__":
    t0 = time.time()
    Js = (4, 8, 12, 16)
    print("KT1b hybrid pagoda+phi+beta*v2(n+1), all coefficients in [-1,1]; cell = delta* / rows")
    print("%-62s" % "target" + "".join("  J=%-10d" % J for J in Js))
    for name, S, q, c in TARGETS:
        cells = []
        for J in Js:
            rng = random.Random(777 + J)
            xs, ys = build_pairs(S, q, c, J, rng)
            d, m = max_margin_strict(xs, ys)
            cells.append(("%+.2e" % d if d is not None else "err") + "/%d" % m)
        print("%-62s" % name + "".join("  %-12s" % x for x in cells)); sys.stdout.flush()
    print("elapsed %.1f s" % (time.time() - t0))
