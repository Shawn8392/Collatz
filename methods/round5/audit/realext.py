#!/usr/bin/env python3
"""Round 5 audit, kill test B: real-line interpolation (Chamberland 1996) + Singer's theorem for cycles.

f(x) = (x/2) cos^2(pi x/2) + ((q x + c)/2) sin^2(pi x/2) interpolates T(n) = n/2 or (qn+c)/2.
At an integer, f'(n) = 1/2 (n even) or q/2 (n odd), so an integer cycle with a odd steps in L steps has
multiplier q^a / 2^L.  For c = +1, n (2^L - q^a) = (positive) forces: positive cycle <=> attracting.
Singer: with negative Schwarzian, every attracting cycle attracts a critical point, so
"no unknown positive cycle" <== "no critical point of f is attracted to an unknown cycle".
Test: (1) multipliers of all integer cycles |n| <= 2000 for 3x+1, 5x+1, 3x-1;
      (2) where the critical points c_n (one within O(1/n) of each integer n) go, and how long
          c_n shadows the integer orbit of n.  Must-succeed: 3x+1 critical points reach A1/A2;
          must-fail-correctly: 5x+1 critical points find the 13- and 17-cycles; negative side blind.
"""
import math, sys
import mpmath as mp

mp.mp.dps = 120
PI = mp.pi

def make(q, c):
    def f(x):
        s2 = mp.sin(PI * x / 2) ** 2
        return x / 2 * (1 - s2) + (q * x + c) / 2 * s2
    def fp(x):          # derivative
        return (1 - mp.cos(PI * x) * 1) / 2 * 0 + mp.mpf(1) / 2 + ((q - 1) * x + c) / 2 * (PI / 2) * mp.sin(PI * x) + (q - 1) / 2 * mp.sin(PI * x / 2) ** 2
    return f, fp

def Tint(n, q, c):
    return (q * n + c) // 2 if n & 1 else n // 2

def int_cycles(q, c, B=2000, steps=400):
    cyc = {}
    for n0 in range(-B, B + 1):
        if n0 == 0: continue
        x, seen = n0, []
        for _ in range(steps):
            if abs(x) > 10 ** 12: break
            seen.append(x); x = Tint(x, q, c)
            if x in seen:
                i = seen.index(x); cy = seen[i:]
                key = min(cy)
                if key not in cyc:
                    a = sum(1 for y in cy if y & 1)
                    cyc[key] = (len(cy), a, (q ** a) / 2 ** len(cy))
                break
    return cyc

print("== (1) multipliers q^a/2^L of integer cycles (|n|<=2000)")
for (q, c, name) in [(3, 1, "3x+1"), (5, 1, "5x+1"), (3, -1, "3x-1")]:
    cy = int_cycles(q, c)
    for k in sorted(cy):
        L, a, m = cy[k]
        print("  %s cycle min %6d  L=%3d a=%3d  multiplier %.5f  %s" % (name, k, L, a, m, "attracting" if m < 1 else "REPELLING"))

def crit_near(fp, n, q, c):
    # f'(x) = 0 has one root within O(1/n) of each integer n: first-order guess
    g = n - 2 / (PI ** 2 * ((q - 1) * n + c)) if n % 2 == 0 else n + 2 * q / (PI ** 2 * ((q - 1) * n + c))
    return mp.findroot(fp, g)

def fate_run(q, c, ns, A, maxit=1500, tol=1e-8):
    f, fp = make(q, c)
    res = {}
    sep_times = []
    dist = []
    for n in ns:
        try:
            x = crit_near(fp, n, q, c)
            dist.append(float(abs(x - n) * abs(n)))
        except Exception:
            res['nocrit'] = res.get('nocrit', 0) + 1; continue
        m, sep = n, None
        fate = 'other'
        for t in range(maxit):
            if sep is None:
                if abs(x - m) > 0.25: sep = t
                else: m = Tint(m, q, c)
            x = f(x)
            if abs(x) > 1e40: fate = 'escape'; break
            hit = None
            for name, pts in A.items():
                if min(abs(x - p) for p in pts) < tol: hit = name
            if hit:
                y = x                               # persistence check: still near after 300 steps?
                for _ in range(300): y = f(y)
                if min(abs(y - p) for p in A[hit]) < tol: fate = hit; break
                fate = 'visits ' + hit + ' then leaves'
        res[fate] = res.get(fate, 0) + 1
        sep_times.append(sep)
    shadow_all = sum(1 for s in sep_times if s is None)
    print('    |c_n - n|*|n| ranges over [%.4f, %.4f]' % (min(dist), max(dist)))
    return res, shadow_all, len(ns)

def attractor_points(q, c, seeds):
    f, fp = make(q, c)
    out = []
    for s in seeds:
        x = mp.mpf(s)
        for _ in range(3000): x = f(x)
        pts = [x]
        for _ in range(40):
            x = f(x)
            if abs(x - pts[0]) < mp.mpf(10) ** -60: break
            pts.append(x)
        out.append(pts)
    return out

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
print("\n== (2) fates of critical points c_n, n = 3..%d" % N)
A1, A2 = attractor_points(3, 1, ['1.0', '1.19253'])
print("  3x+1 attractors: A1 =", [mp.nstr(p, 8) for p in A1], " A2 =", [mp.nstr(p, 8) for p in A2])
res, sh, tot = fate_run(3, 1, range(3, N + 1), {'A1': A1, 'A2': A2})
print("  3x+1 positive: fates", res, "| c_n shadows n's integer orbit all the way: %d of %d" % (sh, tot))
B = attractor_points(5, 1, ['1.0', '13.0', '17.0'])
names = {'5:1-cycle': B[0], '5:13-cycle': B[1], '5:17-cycle': B[2]}
for k, v in names.items(): print("  ", k, [mp.nstr(p, 6) for p in v][:8])
names['zero'] = [mp.mpf(0)]
res5, sh5, tot5 = fate_run(5, 1, range(3, N + 1), names, maxit=1500, tol=1e-4)
print("  5x+1 positive: fates", res5, "| shadow all the way: %d of %d" % (sh5, tot5))
negc = {'zero': [mp.mpf(0)], 'A1': A1, 'A2': A2, 'neg-int-cycles': [mp.mpf(v) for v in (-1, -5, -7, -10, -17, -25, -37, -55, -41, -61, -91, -50, -74, -110, -164, -82, -122, -182, -136, -68, -34, -20)]}
resneg, shn, totn = fate_run(3, 1, range(-N, -2), negc, maxit=1500, tol=1e-4)
print("  3x+1 negative side: fates", resneg, "| shadow: %d of %d" % (shn, totn))
