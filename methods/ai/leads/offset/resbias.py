# resbias.py (agent "offset"): 3-adic class of the small-scale survivors. A block beta with a odd steps can be prepended to n
# (giving an admissible start at depth k+3) iff n = c_beta/8 mod 3^a, the class every beta-image lies in. So the depth-(k+3)
# hole is the depth-k density of these "preimage classes" at small t. Random model: classes uniform at every t.
import sys, math
sys.path.insert(0, '/home/user/offset')
from analyze2 import load
def blockmap(beta):   # beta as a 3-bit string, first bit first; returns (a, c) with T^3 = (3^a x + c)/8 on the block
    a, c = 0, 0
    for i, ch in enumerate(beta):
        if ch == '1': c = 3 * c + 2 ** i; a += 1
    return a, c
def run(fn, blocks, label, klo=45):
    d = load(fn); L2N = d['L2N']; m = d['m']
    cls = []
    for b in blocks:
        a, c = blockmap(b); M = 3 ** a
        rho = (c * pow(8, -1, M)) % M if a else 0
        cls.append((b, a, M, rho))
    print(f"\n{label} ({fn}): preimage classes " + ", ".join(f"{b}: n = {rho} mod {M}" for b, a, M, rho in cls if a))
    bins = [(-3, 2), (2, 4), (4, 6), (6, 8), (8, 10)]
    for lo, hi in bins:
        tot = 0; hit = {b: 0 for b, a, M, rho in cls if a}; mod3 = [0, 0, 0]
        for k in range(klo, 3 * m, 3):
            if k not in L2N: continue
            ls = k - L2N[k]
            if hi + ls > m: continue          # completeness of the enumeration at this scale
            for n, tau in d['P']:
                if tau < k: continue
                lt = math.log2(n) - ls
                if lo <= lt < hi:
                    tot += 1; mod3[n % 3] += 1
                    for b, a, M, rho in cls:
                        if a and n % M == rho: hit[b] += 1
        if tot < 20: continue
        s = " ".join(f"{b}: {hit[b] / tot * M:.2f}±{math.sqrt(hit[b]) / tot * M:.2f}" for b, a, M, rho in cls if a)
        print(f"   log2 t in [{lo},{hi}): n = {tot:6d} (point-depths)   density of preimage class / uniform: {s}   n mod 3: "
              + " ".join(f"{x / tot:.3f}" for x in mod3))
run('sw/b1_m90.txt', ['101', '100'], '{101,100} 3x+1 (hole)')
run('ctl/P45_c1_m72.txt', ['101', '100'], '{101,100} 3x+1 (hole), m=72')
run('ctl/P46_c1_m72.txt', ['100', '110'], '{100,110} (excess)')
run('ctl/P02_c1_m72.txt', ['000', '010'], '{000,010} (largest hole)')
run('ctl/P12_c1_m72.txt', ['001', '010'], '{001,010} (excess)')
run('ctl/P24_c1_m72.txt', ['010', '100'], '{010,100} (excess)')
run('ctl/P14_c1_m72.txt', ['001', '100'], '{001,100} (hole)')
run('ctl/r1_c1_m72.txt', [], 'random language (no classes)')
