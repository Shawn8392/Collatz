"""Plain multi-climb chain vs the joint (sum k, sum l) form, q43, exact M3 points from the cache."""
import sys
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm, ondemand as od
cache = od.load_cache()
Ns2, T2 = cm.load_m2()
SMAXP = 4096       # mr_exact's pair cap (mr3_fast: 8192); the extra pair (M, SMAXP) covers every S >= SMAXP
def joint_from_cache(c):
    J = {}
    for r, t in c.items():
        J[r] = {N: [(K, S) for S, K in d["pairs"]] + [(d["M"], SMAXP)] for N, d in t.items()}   # cache pairs are [S, K]
    return J
caps = [100, 140, 215, 340, 560, 870, 1400, 2200]
print("q43: sum g / K with exact M3 (N <= cap): plain (delta-1) M3 - 3  vs  joint max_S((delta-1) K(S) - S) - 1")
for m in range(111, 119):
    row = []
    for cap in caps:
        c2 = {3: {N: d for N, d in cache.get(3, {}).items() if N <= cap}}
        tabs = od.tabs_from_cache(c2, Ns2, T2, [3])
        X0 = None
        a = cm.rule_out(m, cm.Q43, tabs)[2][-1]['sumK']
        b = cm.rule_out(m, cm.Q43, tabs, joint=joint_from_cache(c2))[2][-1]['sumK']
        row.append(f"{a:.4f}/{b:.4f}")
    print(f"m={m}: " + " ".join(row))
print("caps:", caps)
