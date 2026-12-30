# summarize.py (agent "offset"): one line per surv.c output: Z statistics, hole profile, forced survival at small scale.
# usage: python3 summarize.py k_lo k_hi file1 file2 ...   (depth window for Z and profile; block depths only for 3-periodic languages)
import sys, math
sys.path.insert(0, '/home/user/offset')
from analyze2 import load, zlist, complete
klo, khi = int(sys.argv[1]), int(sys.argv[2])
print(f"{'file':28s} {'#k':>3s} {'Zmed':>5s} {'<log2Z>':>7s} {'fZ<.69':>6s} | C(t)/t: {'t=4':>9s} {'t=16':>9s} {'t=64':>9s} {'t=256':>9s} | s(t)/0.25: log2t 3-6     6-9      9-12")
for fn in sys.argv[3:]:
    d = load(fn)
    lang = fn.split('/')[-1][0]
    blocks = lang in 'bePrpq'
    ks = [k for k in d['L2N'] if klo <= k < khi and (not blocks or k % 3 == 0)]
    zz = []; prof = {t: [0, 0] for t in (4, 16, 64, 256)}
    for k in ks:
        zs = zlist(d, k)
        if zs and complete(d, k, max(zs[0], 0.5)): zz.append(zs[0])
        for t in prof:
            if complete(d, k, t): prof[t][0] += sum(1 for x in zs if x < t); prof[t][1] += t
    zz.sort()
    if not zz: print(fn, "no data"); continue
    med = zz[len(zz) // 2] if len(zz) % 2 else 0.5 * (zz[len(zz) // 2 - 1] + zz[len(zz) // 2])
    ml = sum(math.log2(max(z, 1e-30)) for z in zz) / len(zz)
    fl = sum(z < 0.693 for z in zz) / len(zz)
    ps = " ".join(f"{prof[t][0] / prof[t][1]:5.2f}±{1 / math.sqrt(prof[t][1]):.2f}" if prof[t][1] else "    -    " for t in (4, 16, 64, 256))
    S = d['S']; ss = []
    for lo, hi in ((6, 12), (12, 18), (18, 24)):   # half-log2 bins: log2 t in [3,6), [6,9), [9,12)
        sv = sum(v[0] for (nm, k, q), v in S.items() if nm == 'T' and lo <= q < hi and k >= d['m'])
        dd = sum(v[1] for (nm, k, q), v in S.items() if nm == 'T' and lo <= q < hi and k >= d['m'])
        ss.append(f"{4 * sv / (sv + dd):.3f}±{4 * math.sqrt(0.1875 / (sv + dd)):.3f}" if sv + dd > 20 else "   -   ")
    print(f"{fn.split('/')[-1]:28s} {len(zz):3d} {med:5.2f} {ml:+7.2f} {fl:6.2f} | {ps} | " + " ".join(ss))
