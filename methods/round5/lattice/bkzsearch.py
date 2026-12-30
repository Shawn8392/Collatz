# Heuristic (not exhaustive) search at large J: if an extremely lucky x existed, its embedded vector would be far
# shorter than every other lattice vector, and BKZ would put it in the reduced basis.  Planted runs calibrate this.
import sys, math, random, time
sys.path.insert(0, '/tmp/latt')
from a3lat import setup, plant, exact_rep, follows, log2_expected_points
from fpylll import IntegerMatrix, LLL, BKZ
J = int(sys.argv[1]); ratio = float(sys.argv[2]); beta = int(sys.argv[3]); mode = sys.argv[4]
random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
ell = round(ratio * J)
P = setup(J, ell)
planted = None
if mode == "plant":
    word = [random.randint(0, 1) for _ in range(J)]
    x = random.randint(-(2 ** ell) + 1, 2 ** ell - 1)
    P = plant(P, word, x); planted = x
W = P['W']; K = W; n = P['n']
rows = [r + [0] for r in P['rows']] + [[0] * J + [-P['target'][J], K]]
t0 = time.time()
B = IntegerMatrix.from_matrix(rows)
LLL.reduction(B)
t1 = time.time()
BKZ.reduction(B, BKZ.Param(block_size=beta, max_loops=6, flags=BKZ.MAX_LOOPS | BKZ.AUTO_ABORT))
t2 = time.time()
found = []
for i in range(n + 1):
    v = [B[i, j] for j in range(n + 1)]
    if abs(v[-1]) != K: continue
    if v[-1] < 0: v = [-e for e in v]
    if all(abs(v[j]) == W for j in range(J)):
        w = [1 if v[j] > 0 else 0 for j in range(J)]
        r = exact_rep(w, P)
        for xx in (r, r - P['M']):
            if abs(xx) < 2 ** ell:
                found.append(xx)
ok = (planted in found) if planted is not None else None
real = [xx for xx in found if planted is None and follows(xx, J + 10, P['c']) >= J]
print("J=%d ell=%d (ratio %.2f, log2E %.0f) BKZ-%d %s: solutions in reduced basis %d%s  LLL %.0fs BKZ %.0fs" % (
    J, ell, ratio, log2_expected_points(P), beta, mode, len(found),
    (" planted found=%s" % ok) if planted is not None else (" verified real=%d" % len(real)), t1 - t0, t2 - t1), flush=True)
