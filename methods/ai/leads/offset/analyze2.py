# analyze2.py (agent "offset"): hole profile, Z statistics, survival-vs-scale and features from surv.c outputs.
# usage: python3 analyze2.py out.txt [--short]
# t = n * N_k / 2^k is the scale in units of the random-model mean spacing at depth k (Z_k = t of the minimum).
import sys, math, re, collections
TG = [0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512]
def load(fn):
    m = int(re.search(r'_m(\d+)', fn).group(1))
    d = dict(m=m, L2N={}, P=[], S=collections.defaultdict(lambda: [0, 0]))
    for line in open(fn):
        f = line.split()
        if not f: continue
        if f[0] == 'N': d['L2N'][int(f[1])] = float(f[2])
        elif f[0] == 'P': d['P'].append((int(f[1]), int(f[2])))
        elif f[0] == 'S':
            key = (f[1], int(f[2]), int(f[3])); d['S'][key][0] += int(f[4]); d['S'][key][1] += int(f[5])
    d['P'] = sorted(set(d['P']))
    return d
def zlist(d, k):
    ls = k - d['L2N'][k]
    return sorted(n * 2.0 ** (-ls) for n, tau in d['P'] if tau >= k and math.log2(n) - ls < 10)
def complete(d, k, t):  # all n < t 2^k / N_k are enumerated (n < 2^m) and the P list holds every z < 1000
    return math.log2(t) + k - d['L2N'][k] <= d['m'] and t <= 1000 and k >= 27
def stats(d, blocks=True, lo=30, label=""):
    m = d['m']; L2N = d['L2N']
    ks = [k for k in L2N if k >= lo and (not blocks or k % 3 == 0) and complete(d, k, 0.5)]
    rows = []
    for k in ks:
        zs = zlist(d, k)
        if not zs: z = None
        else: z = zs[0]
        prof = {t: (sum(1 for x in zs if x < t) if complete(d, k, t) else None) for t in TG}
        rows.append((k, z, prof))
    return rows
def report(d, rows, windows, title):
    print(f"\n== {title} (m = {d['m']}) ==")
    print("  aggregated profile: sum_k C_k(t) / (t * #depths)   [random model 1; Poisson error]")
    for lo, hi in windows:
        line = f"   k in [{lo:3d},{hi:3d}):"
        for t in TG:
            cs = [p[t] for k, z, p in rows if lo <= k < hi and p[t] is not None]
            if len(cs) < 2: line += "       -      "; continue
            e = t * len(cs); line += f" {t:g}:{sum(cs) / e:4.2f}±{1 / math.sqrt(e):.2f}"
        nd = len([1 for k, z, p in rows if lo <= k < hi and p[TG[-1]] is not None])
        print(line)
    print("  Z_k (t of the least admissible n) over depths:")
    for lo, hi in windows:
        zz = sorted(z for k, z, p in rows if lo <= k < hi and z is not None and complete(d, k, max(z, 0.5)))
        if len(zz) < 3: continue
        med = zz[len(zz) // 2] if len(zz) % 2 else 0.5 * (zz[len(zz) // 2 - 1] + zz[len(zz) // 2])
        print(f"   k in [{lo:3d},{hi:3d}): n = {len(zz):3d}  median {med:5.2f}  mean log2 Z {sum(math.log2(z) for z in zz) / len(zz):+.2f}"
              f"  frac Z < 0.693: {sum(z < 0.693 for z in zz) / len(zz):.2f}   [Exp(1): 0.69, -0.83, 0.50]")
    xs = [k for k, z, p in rows if z is not None]; ys = [math.log2(z) for k, z, p in rows if z is not None]
    if len(xs) > 4:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys); sxx = sum((x - mx) ** 2 for x in xs)
        s = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
        res = [y - my - s * (x - mx) for x, y in zip(xs, ys)]
        se = math.sqrt(sum(r * r for r in res) / (len(xs) - 2) / sxx)
        print(f"   trend: log2 Z_k = {my:+.2f} + ({s:+.4f} ± {se:.4f})(k - {mx:.0f})  (naive se; depths correlated)")
def survival(d, windows):
    S = d['S']
    print("  per-block survival P(next block admissible | depth k, scale t)  [random model 0.25]; columns log2 t bins:")
    bins = sorted(set(q for (nm, k, q) in S if nm == 'T'))
    hdr = "   window    " + "".join(f"{q / 2:>13.1f}" for q in bins if q % 2 == 0 and -2 <= q <= 26)
    print(hdr)
    for lo, hi in windows:
        line = f"   [{lo:3d},{hi:3d}) "
        for q in bins:
            if q % 2 or not (-2 <= q <= 26): continue
            sv = sum(S[('T', k, qq)][0] for k in range(lo, hi) for qq in (q, q + 1))
            dd = sum(S[('T', k, qq)][1] for k in range(lo, hi) for qq in (q, q + 1))
            n = sv + dd
            line += f"{sv / n:6.3f}±{math.sqrt(0.1875 / n):.3f}" if n >= 20 else "      -      "
        print(line)
def features(d):
    S = d['S']
    def tab(nm, tbins, keys, kf=str):
        for tb in tbins:
            line = f"   log2 t in [{tb},{tb + 1}): "
            for q in keys:
                sv, dd = S[(nm, tb, q)]
                if sv + dd >= 30: line += f" {kf(q)}:{sv / (sv + dd):.3f}({sv + dd})"
            print(line)
    print("  survival by x = T^k(n) mod 27 at the block start (x = 2 mod 3 always):")
    tab('X27', range(-2, 10), range(27))
    print("  survival by n mod 9:")
    tab('N9', range(-2, 10), range(9))
    for l in (0, 1):
        print(f"  survival by length of the trailing run of the last block type ({'101' if l else '100 (or 110 for e)'}):")
        tab(f'RUN{l}', range(-2, 10), range(1, 8))
if __name__ == "__main__":
    d = load(sys.argv[1])
    m = d['m']
    rows = stats(d)
    W = [(30, 2 * m // 3), (2 * m // 3, m), (m, m + m // 6), (m + m // 6, 2 * m), (30, 2 * m)]
    report(d, rows, W, sys.argv[1])
    survival(d, [(m, m + 12), (m + 12, m + 24), (m + 24, m + 36), (m + 36, 2 * m), (m, 2 * m)])
    if '--short' not in sys.argv: features(d)
