# push the certified frontier: for each J, raise ell until one exhaustive run exceeds the time budget
import sys, json, subprocess, math
sys.path.insert(0, '/tmp/latt')
from a3lat import setup, log2_expected_points
budget = float(sys.argv[1]); out = open(sys.argv[2], 'a')
for J in [int(a) for a in sys.argv[3:]]:
    P0 = setup(J, 22 * J)
    ell_star = 22 * J - math.ceil(log2_expected_points(P0))      # ell where E[points] ~ 1
    ell = ell_star - int(1.2 * J)                                  # start well below
    step = max(4, J // 6)
    best = None
    while True:
        try:
            r = subprocess.run(['/tmp/lat/bin/python', '/tmp/latt/cert.py', str(J), str(ell)], capture_output=True, text=True, timeout=budget)
        except subprocess.TimeoutExpired:
            print("J=%d ell=%d: over budget" % (J, ell), flush=True)
            if step > 2:
                ell -= step; step //= 2; ell += step
                continue
            break
        d = json.loads(r.stdout.strip().splitlines()[-1])
        out.write(json.dumps(d) + "\n"); out.flush()
        print("J=%3d ell=%4d (ell/J %.2f, ell*-ell %d) log2E=%6.1f points=%d complete=%s hits=%d nodes=%.1e enum %.1fs" % (J, ell, ell / J, ell_star - ell, d['log2E'], d['points'], d['complete'], len(d['hits']), d['nodes'], d['t_enum']), flush=True)
        if not d['complete']: break
        best = (ell, d)
        if ell >= ell_star + 5: break
        ell += step
    if best:
        print("==> J=%d certified: no |x| < 2^%d follows %d blocks (ratio %.2f)" % (J, best[0], J, best[0] / J), flush=True)
