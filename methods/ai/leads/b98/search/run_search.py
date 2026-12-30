# run_search.py: parallel driver for b98dfs (4 processes), merges, saves JSON with exact word counts N(k).
# usage: python3 run_search.py <name> <B> <K> [nproc]
import sys, json, subprocess, time, math
from concurrent.futures import ThreadPoolExecutor
name, B, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); npr = int(sys.argv[4]) if len(sys.argv) > 4 else 4
W = "/tmp/b98"; OUT = "/mnt/project-files/collatz/methods/ai/leads/b98/search/"
N = [1] + [int(v) for v in json.load(open(f"{W}/{name}.counts.json"))["counts"]]
k0 = -(-B // 3)
sd = next((k for k in range(1, len(N)) if N[k] >= 3000), 10); sd = min(sd, max(1, k0 - 6))
def run(i):
    o = subprocess.run([f"{W}/b98dfs", f"{W}/{name}.aut", str(B), str(K), str(sd), str(i), str(npr)],
                       capture_output=True, text=True).stdout.split("\n")
    return o
t0 = time.time()
with ThreadPoolExecutor(npr) as ex: res = list(ex.map(run, range(npr)))
nodes = 0; cnt = None; minr = {}; deep = []; maxd = -1
for o in res:
    nodes += int(o[0].split()[1]); c = [int(v) for v in o[1].split()[1:]]
    cnt = c if cnt is None else [a + b for a, b in zip(cnt, c)]
    for line in o[2:]:
        if line.startswith("minr"):
            _, k, h = line.split(); k = int(k); v = int(h, 16)
            if k not in minr or v < minr[k]: minr[k] = v
        if line.startswith("deep"):
            _, k, h = line.split(); k = int(k)
            if k > maxd: maxd = k; deep = []
            if k == maxd: deep.append(int(h, 16))
# least positive x with chain >= k: also the class 0 (x = 8^k) when 8^k < 2^B
least = {}
for k in range(1, K + 1):
    c = [v for v in (minr.get(k), 8 ** k if (3 * k < B and not name.startswith("A")) else None) if v is not None]  # A_K: 0^k not a word
    if c: least[k] = min(c)
json.dump({"name": name, "B": B, "K": K, "split_depth": sd, "nodes": nodes, "secs": time.time() - t0, "cnt": cnt,
           "least": {str(k): str(v) for k, v in least.items()}, "maxdepth": maxd, "deep": [str(v) for v in sorted(set(deep))],
           "N": [str(v) for v in N[:K + 1]]}, open(f"{OUT}/search_{name}.json", "w"))
print(f"{name}: B={B} k0={k0} K={K} nodes={nodes:.3e} secs={time.time()-t0:.1f} max chain length for 1 <= x < 2^B: {maxd} "
      f"(k0 + {maxd - k0}); #deepest={len(set(deep))}; cnt[k0..]={cnt[k0:maxd+1]}")
