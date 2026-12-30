# trend.py (agent "offset"): is the hole constant in depth? per-block survival s(t, k) at fixed scale t, depth windows,
# combining runs with different m (each run's survival table is exact for depths k >= m); plus the planted control.
import sys, math, glob, re
sys.path.insert(0, '/home/user/offset')
from analyze2 import load
def table(files):
    ds = sorted((load(f) for f in files), key=lambda d: d['m'])
    S = {}
    for d in ds:                                   # larger m overrides: use, at each depth, the largest m <= k
        for (nm, k, q), v in d['S'].items():
            if nm == 'T' and k >= d['m']: S[(k, q)] = v
    return S, ds
def show(S, label, windows, tbins):
    print(f"\n{label}: 4*s(t,k) (random model 1), pooled over depth windows; columns log2 t bins")
    print("   depths      " + "".join(f"[{a:g},{b:g})".rjust(14) for a, b in tbins))
    for lo, hi in windows:
        line = f"   [{lo:3d},{hi:3d})  "
        for a, b in tbins:
            sv = sum(v[0] for (k, q), v in S.items() if lo <= k < hi and a <= q / 2 < b)
            dd = sum(v[1] for (k, q), v in S.items() if lo <= k < hi and a <= q / 2 < b)
            n = sv + dd
            line += (f"{4 * sv / n:7.3f}±{4 * math.sqrt(0.1875 / n):.3f}" if n >= 30 else "       -     ").rjust(14)
        print(line)
    # weighted regression of 4s on k inside each t bin (binomial weights): slope per 100 steps
    print("   slope of 4s per 100 depth steps (weighted LS, each depth one point):")
    for a, b in tbins:
        pts = []
        for k in sorted(set(k for k, q in S)):
            sv = sum(v[0] for (kk, q), v in S.items() if kk == k and a <= q / 2 < b)
            dd = sum(v[1] for (kk, q), v in S.items() if kk == k and a <= q / 2 < b)
            if sv + dd >= 10: pts.append((k, 4 * sv / (sv + dd), (sv + dd) / (16 * 0.1875)))
        if len(pts) < 4: continue
        W = sum(w for k, y, w in pts); mk = sum(w * k for k, y, w in pts) / W; my = sum(w * y for k, y, w in pts) / W
        sxx = sum(w * (k - mk) ** 2 for k, y, w in pts); sl = sum(w * (k - mk) * (y - my) for k, y, w in pts) / sxx
        print(f"     log2 t in [{a:g},{b:g}): mean {my:.3f}, slope {100 * sl:+.3f} ± {100 / math.sqrt(sxx):.3f}  (depths {pts[0][0]}-{pts[-1][0]}, {len(pts)} pts)")
TB = [(2, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 14)]
S, ds = table(sorted(glob.glob('sw/b1_m*.txt')))
print("runs used:", [d['m'] for d in ds])
show(S, "{101,100}, 3x+1", [(48, 66), (66, 84), (84, 102), (102, 120), (120, 140)], TB)
Sp, dp = table(['ctl/p_c1_m60.txt', 'ctl/p_c1_m72.txt'])
show(Sp, "planted control p (hidden kill 1/7 per forced block start; expected 4s = 6/7 = 0.857 times the {101,100} value)", [(60, 72), (72, 90), (90, 110)], TB)
