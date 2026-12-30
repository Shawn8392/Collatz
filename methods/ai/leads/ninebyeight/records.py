# records.py (agent "ninebyeight", 24 Dec 2026): exact minimal starts for three aligned 2-block languages, from dfs3.c
# (= evolve's dfs2.c + problems q, r; validated against brute force for L <= 16, brute.py):
#   Q = {101,110} (El Jaouhari Question A; q139.json), (b) = {101,100} (evolve's b144.json), R = {100,110} (r133.json).
# At depth j = 3k (k complete blocks) and j = 3k+1 (k blocks + the next odd step) there are N_j = 2^k admissible words.
# Random model (evolve.md): least admissible residue = 2^j/N_j * Z with Z ~ Exp(1) (median 0.693, E log2 Z = -0.833).
import json, math, statistics as st
F = {"Q {101,110}": "/mnt/project-files/collatz/methods/ai/leads/ninebyeight/q139.json",
     "(b) {101,100}": "/mnt/project-files/collatz/methods/ai/evolve/b144.json",
     "R {100,110}": "/mnt/project-files/collatz/methods/ai/leads/ninebyeight/r133.json"}
def T(n): return (3*n+1)//2 if n & 1 else n//2
def blocks(n, k):
    out = []
    for _ in range(k):
        w = ''
        for _ in range(3): w += str(n & 1); n = T(n)
        out.append(w)
    return out
res = {}
for name, f in F.items():
    d = json.load(open(f)); mr = d["minr"]
    rows = []
    for k in range(10, (d["L"] - 1) // 3 + 1):
        for off in (0, 1):
            j = 3 * k + off
            if j > d["L"] or mr[j] <= 0: continue
            Z = mr[j] / 2 ** (j - k)
            rows.append((k, off, mr[j], Z))
    res[name] = rows
    z0 = [r[3] for r in rows if r[1] == 0]; z1 = [r[3] for r in rows if r[1] == 1]
    lz = [math.log2(r[3]) for r in rows if r[1] == 0]
    print(f"{name}: depth L = {d['L']}, k = 10..{rows[-1][0]}:  Z at j=3k: median {st.median(z0):.3f}, "
          f"mean log2 Z {st.mean(lz):+.2f} (Exp(1): median 0.693, mean log2 -0.83), #(Z<0.693) = {sum(z < 0.693 for z in z0)}/{len(z0)};"
          f"  at j=3k+1: median {st.median(z1):.3f}")
print()
print("least starts (j = 3k+1) and block content of the minimiser's word (fraction of 101 / 110 / 100 blocks):")
for name, rows in res.items():
    for (k, off, m, Z) in rows:
        if off == 1 and k in (16, 24, 32, 40, 44, 46):
            b = blocks(m, k)
            fr = {t: b.count(t) / k for t in ("101", "110", "100")}
            print(f"  {name:14s} k={k:2d} min={m} log2={math.log2(m):6.2f} Z={Z:6.3f}  101:{fr['101']:.2f} 110:{fr['110']:.2f} 100:{fr['100']:.2f}")
print()
# El Jaouhari's reported L = 54 least start, as a Z value in the same normalisation (y = 2x - 5, depth 3*54+1)
y54 = 2 * 38633279397296859081032073729415 - 5
print(f"El Jaouhari's least x with L = 54 (y = {y54}): Z = y/2^(2*54+1) = {y54 / 2**109:.3f}")
