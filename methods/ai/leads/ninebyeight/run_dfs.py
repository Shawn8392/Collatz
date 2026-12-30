# run_dfs.py (agent "evolve"): parallel driver for dfs2 (4 workers), merges the split runs, saves JSON.
# usage: python3 run_dfs.py <problem> <L> <log2 bound> <K> <nsplit> <split_depth> <out.json> [ids, e.g. 0-3]
import subprocess, sys, json, time, os
from concurrent.futures import ThreadPoolExecutor
prob, L, lb, K, nsplit, sd, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
ids = list(range(nsplit))
if len(sys.argv) > 8:
    a, b = sys.argv[8].split('-'); ids = list(range(int(a), int(b) + 1))
exe = os.environ.get("DFS_EXE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dfs2"))
def run(i):
    t = time.time()
    o = subprocess.run([exe, prob, str(L), lb, str(K), str(sd), str(i), str(nsplit)], capture_output=True, text=True).stdout.split("\n")
    return i, o, time.time() - t
t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(run, ids))
best = []; minr = None; cnt = None; nodes = 0
for i, o, dt in res:
    nodes += int(o[0].split()[5])
    best += [int(v) for v in o[1].split()[1:]]
    mr = [int(v) for v in o[2].split()[1:]]; c = [int(v) for v in o[3].split()[1:]]
    minr = mr if minr is None else [min(a, b) if a >= 0 and b >= 0 else max(a, b) for a, b in zip(minr, mr)]
    cnt = c if cnt is None else [a + b for a, b in zip(cnt, c)]
best = sorted(set(best))[:K]
# merge with an existing partial file for the other split ids
if os.path.exists(out):
    old = json.load(open(out))
    if old.get("L") == L and old.get("prob") == prob and old.get("lb") == lb and set(old["ids"]).isdisjoint(ids):
        best = sorted(set(best + old["best"]))[:K]
        minr = [min(a, b) if a >= 0 and b >= 0 else max(a, b) for a, b in zip(minr, old["minr"])]
        cnt = [a + b for a, b in zip(cnt, old["cnt"])]; nodes += old["nodes"]; ids = sorted(old["ids"] + ids)
json.dump({"prob": prob, "L": L, "lb": lb, "K": K, "nsplit": nsplit, "ids": ids, "nodes": nodes, "best": best,
           "minr": minr, "cnt": cnt, "secs": time.time() - t0}, open(out, "w"))
print(f"{prob} L={L} ids={ids} nodes={nodes:.3e} secs={time.time()-t0:.1f} best[:3]={best[:3]} complete={len(ids)==nsplit}")
