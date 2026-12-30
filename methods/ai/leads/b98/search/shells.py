# shells.py (agent b98search): is the A_2 anomaly at letter index 115 (b98dfs counts, B = 333..338) a systematic bias?
# For many disjoint shells [2^(B-1), 2^B) (independent under the random model) take the exact counts
# c_B[k] - c_{B-1}[k] (b98dfs, exact) and the binomial branching residual at each transition k -> k+1, k >= ceil(B/3);
# aggregate by offset d = k - B/3 (Stouffer z over shells) and report the largest single-cell |z|.
import sys, subprocess, math, json
from concurrent.futures import ThreadPoolExecutor
W = "/tmp/b98"
def counts(aut, B, K):
    o = subprocess.run([f"{W}/b98dfs", f"{W}/{aut}.aut", str(B), str(K), "0", "0", "1"], capture_output=True, text=True).stdout.split("\n")
    return [int(v) for v in o[1].split()[1:]]
def study(aut, Mb, Bs, K):
    with ThreadPoolExecutor(4) as ex: res = dict(zip(Bs, ex.map(lambda B: counts(aut, B, K), Bs)))
    agg = {}; cells = []
    for B in Bs[1:]:
        if B - 1 not in res: continue
        c = [a - b for a, b in zip(res[B], res[B - 1])]
        k0 = -(-B // 3)
        for k in range(k0, K):
            if c[k] < 30: break
            p = (2 if k % Mb == 0 else 1) / 8
            mu = c[k] * p; z = (c[k + 1] - mu) / math.sqrt(c[k] * p * (1 - p))
            d = round(k - B / 3, 2)
            agg.setdefault(d, []).append(z); cells.append((abs(z), z, B, k, c[k], c[k + 1]))
    return agg, sorted(cells)[-3:]
out = []
def P(s): print(s, flush=True); out.append(s)
for aut, Mb, Bs, K in [("A2", 4, list(range(150, 301)), 160), ("full", 1, list(range(40, 85)), 70), ("A3", 8, list(range(240, 441)), 200)]:
    agg, worst = study(aut, Mb, Bs, K)
    allz = [z for v in agg.values() for z in v]
    chi2 = sum(z * z for z in allz)
    P(f"## {aut}: shells B = {Bs[1]}..{Bs[-1]}, {len(allz)} (shell, transition) cells with >= 30 survivors; sum z^2 = {chi2:.1f} on {len(allz)} dof")
    rows = []
    for d in sorted(agg):
        v = agg[d]
        if len(v) >= 5: rows.append(f"d={d:+.2f}: n={len(v)} Stouffer z={sum(v)/math.sqrt(len(v)):+.2f}")
    P("   by offset d = k - B/3: " + "; ".join(rows))
    P("   largest single cells (|z|, z, B, k, survivors at k, at k+1): " + str([(round(a, 2), round(b, 2), B, k, n0, n1) for a, b, B, k, n0, n1 in worst]))
open("/mnt/project-files/collatz/methods/ai/leads/b98/search/shells.txt", "w").write("\n".join(out) + "\n")
