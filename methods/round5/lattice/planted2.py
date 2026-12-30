# Calibration 2 (must succeed): plant a solution x* (random word, random |x*| just under 2^ell) on the real A_3 lattice
# by moving only the target.  The exhaustive search must return x*.
import sys, math, random
sys.path.insert(0, '/tmp/latt')
from a3lat import setup, search, plant, log2_expected_points
random.seed(int(sys.argv[1]))
trials = int(sys.argv[2])
for J in [int(a) for a in sys.argv[3:]]:
    P0 = setup(J, 22 * J)
    ell = 22 * J - math.ceil(log2_expected_points(P0) - 5)
    P = setup(J, ell)
    ok = 0
    for tr in range(trials):
        word = [random.randint(0, 1) for _ in range(J)]
        x = random.randint(-(2 ** ell) + 1, 2 ** ell - 1)
        Q = plant(P, word, x)
        res = search(Q, bkz_block=20, nmax=2_000_000)
        found = any(h[0] == x and h[1] == word for h in res['hits'])
        ok += found
        print("J=%3d ell=%4d trial %d: planted |x|=2^%.2f found=%s complete=%s hits=%d enum %.1fs" % (J, ell, tr, math.log2(abs(x)), found, res['complete'], len(res['hits']), res['t_enum']), flush=True)
    print("J=%d: %d/%d planted solutions found" % (J, ok, trials), flush=True)
