# akaut.py (agent b98search): automaton of the A_K language (b98proof): words that are prefixes of tau^K(y), y in {0,1}^N,
# aligned at position 0 (concatenations of Thue-Morse blocks T_K, Tbar_K of length M = 2^K).  Writes <name>.aut and
# <name>.counts.json (N(k) = 2^ceil(k/M)) for b98dfs.c / run_search.py.   usage: python3 akaut.py <K> <outdir> <Kmax>
import sys, json
K, outdir, Kmax = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
M = 2 ** K
T = [bin(i).count("1") & 1 for i in range(M)]
# state 0 = block boundary; state 1 + 2(i-1) + b = inside block b (b=0: T_K, b=1: Tbar_K), next letter index i (1 <= i < M)
S = 1 + 2 * (M - 1)
go = [[-1, -1] for _ in range(S)]
def st(i, b): return 0 if i == M else 1 + 2 * (i - 1) + b
for c in (0, 1):
    b = c ^ T[0]; go[0][c] = st(1, b)
for i in range(1, M):
    for b in (0, 1):
        c = T[i] ^ b; go[st(i, b)][c] = st(i + 1, b)
name = f"A{K}"
with open(f"{outdir}/{name}.aut", "w") as f:
    f.write(f"{S} 0\n")
    for a, b2 in go: f.write(f"{a} {b2}\n")
counts = [2 ** (-(-k // M)) for k in range(1, Kmax + 1)]
json.dump({"name": name, "spec": f"A_K K={K}", "M": M, "K": Kmax, "counts": [str(c) for c in counts]},
          open(f"{outdir}/{name}.counts.json", "w"))
print(name, "states", S)
