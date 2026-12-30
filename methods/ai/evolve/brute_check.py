# brute_check.py: validates dfs.c against direct enumeration of n = 1 .. 2^L for small L (all problems).
import subprocess, sys
def T(x): return (3*x+1)//2 if x & 1 else x//2
def tpar(n, k):
    w = []
    for _ in range(k): w.append(n & 1); n = T(n)
    return w
F16 = {tuple(tpar(r, 4)) for r in (1, 4, 7, 13)}
def adm(prob, w):
    L = len(w)
    if prob == 'a': return all(tuple(w[i:i+4]) not in F16 for i in range(L - 3))
    if prob == 'g': return all(not (w[i] == 1 and w[i+1] == 1) for i in range(L - 1))
    if prob == 'y': return all(tuple(w[i:i+3]) != (1, 1, 0) for i in range(L - 2))
    if prob == 'o': return all(b == 1 for b in w)
    if prob == 'f': return True
    if prob == 'b': return all(w[i] == (1 if i % 3 == 0 else 0) for i in range(L) if i % 3 != 2)
    if prob == 'c':  # blocks 101, 1000
        i = 0
        while i < L:
            if w[i:i+3] == [1, 0, 1][:L-i]: 
                if L - i < 3 or w[i:i+3] == [1,0,1]: i += 3; continue
            if w[i:i+4] == [1, 0, 0, 0][:L-i]: i += 4; continue
            return False
        return True
    if prob == 'd':  # blocks 1, 00
        i = 0
        while i < L:
            if w[i] == 1: i += 1; continue
            if w[i:i+2] == [0, 0][:L-i]: i += 2; continue
            return False
        return True
bad = 0
for prob in "abgyofcd":
    for L in range(4, 19):
        sols = [n for n in range(1, 2**L + 1) if adm(prob, tpar(n, L))]
        out = subprocess.run(["./dfs", prob, str(L), "200", "3"], capture_output=True, text=True).stdout.split("\n")
        best = [int(v) for v in out[1].split()[1:]]
        ok = best == sols[:len(best)] if sols else best == []
        if not ok: bad += 1; print("MISMATCH", prob, L, best, sols[:3])
    print(prob, "checked L=4..18", "last sols", sols[:3])
print("mismatches:", bad)
