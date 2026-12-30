# count_words.py: exact number N_k of admissible parity words of length k for the Part B problems (transfer matrix).
import itertools
def T(n): return (3*n+1)//2 if n & 1 else n//2
def tpar(n, k):
    w = []
    for _ in range(k): w.append(n & 1); n = T(n)
    return tuple(w)
def counts(prob, K):
    if prob == 'b': return [2 ** (k // 3) for k in range(K + 1)]
    if prob == 'o': return [1] * (K + 1)
    if prob == 'f': return [2 ** k for k in range(K + 1)]
    if prob == 'c':  # blocks 101, 1000: count prefixes of concatenations
        # states: 0 start, 1 after '1', 2 after '10', 3 after '100'
        trans = {0: [(1, 1)], 1: [(0, 2)], 2: [(1, 0), (0, 3)], 3: [(0, 0)]}
        v = {0: 1}; out = [1]
        for k in range(K):
            nv = {}
            for s, c in v.items():
                for p, t in trans[s]: nv[t] = nv.get(t, 0) + c
            v = nv; out.append(sum(v.values()))
        return out
    if prob == 'd':
        trans = {0: [(1, 0), (0, 1)], 1: [(0, 0)]}
        v = {0: 1}; out = [1]
        for k in range(K):
            nv = {}
            for s, c in v.items():
                for p, t in trans[s]: nv[t] = nv.get(t, 0) + c
            v = nv; out.append(sum(v.values()))
        return out
    if prob in 'agyh':
        if prob == 'a': win, F = 4, {tpar(r, 4) for r in (1, 4, 7, 13)}
        if prob == 'g': win, F = 2, {(1, 1)}
        if prob == 'y': win, F = 3, {(1, 1, 0)}
        if prob == 'h': win, F = 4, {w for w in itertools.product((0, 1), repeat=4) if (w[0], w[1]) == (1, 1) or (w[1], w[2]) == (1, 1) or (w[2], w[3]) == (1, 1) or w == (1, 0, 1, 0)}
        out = []
        for k in range(min(K, win - 1) + 1): out.append(2 ** k)   # incomplete windows are free
        v = {w: 1 for w in itertools.product((0, 1), repeat=win - 1)}
        for k in range(win - 1, K):
            nv = {}
            for s, c in v.items():
                for p in (0, 1):
                    w = s + (p,)
                    if w in F: continue
                    nv[w[1:]] = nv.get(w[1:], 0) + c
            v = nv; out.append(sum(v.values()))
        return out[:K + 1]
if __name__ == "__main__":
    import math
    for p in "abcdo":
        c = counts(p, 300)
        print(p, [c[k] for k in (10, 50, 100)], "growth/step at 300:", round(math.log2(c[300]) / 300, 4))
