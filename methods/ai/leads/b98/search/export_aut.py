# export_aut.py: write the trimmed automaton of L_sigma (upper SFT approximation F_M, exact for words of length < M as
# checked in check_lang.txt) for b98dfs.c, plus exact word counts N(k), k = 1..K.
# usage: python3 export_aut.py <name> <spec> <M> <K> <outdir>
#   spec = decimal/fraction sigma, or "renorm:n" for alpha = theta^n(0 1^inf), or "full" (sigma = 1/9: full shift)
import sys, json
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from fractions import Fraction as Fr
from kneading import alpha_of, theta, pi_val
from lang import AC, patterns
name, spec, M, K, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
if spec == "full":
    go = [[0, 0]]; root = 0; counts = [2 ** k for k in range(1, K + 1)]; S = 1
else:
    if spec.startswith("renorm:"):
        n = int(spec.split(":")[1]); al = [0] + [1] * (M + 10)
        for _ in range(n): al = theta(al)
        al = al[:M + 5]
    else:
        al = alpha_of(Fr(spec), M + 5)
    ac = AC(patterns(al, M))
    alive = [v for v in range(len(ac.ch)) if ac.alive[v]]
    pos = {v: i for i, v in enumerate(alive)}
    go = [[pos.get(ac.go[v][c], -1) if ac.alive[ac.go[v][c]] else -1 for c in (0, 1)] for v in alive]
    root = pos[0]; S = len(alive)
    counts = ac.counts(K)
with open(f"{outdir}/{name}.aut", "w") as f:
    f.write(f"{S} {root}\n")
    for a, b in go: f.write(f"{a} {b}\n")
json.dump({"name": name, "spec": spec, "M": M, "K": K, "counts": [str(c) for c in counts]}, open(f"{outdir}/{name}.counts.json", "w"))
import math
print(name, spec, "states", S, "N(k) for k=100,200,...:", [f"{math.log2(counts[k-1]):.1f}" for k in range(100, K + 1, 100)])
