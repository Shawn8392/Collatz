# Max total length of the first k consecutive climbs (runs of odd T-steps) over odd n < 2^N, brute force.
import sys
def climbs(n, k):
    out = []; x = n
    while len(out) < k:
        c = 0
        while x & 1:
            x = (3*x + 1) >> 1; c += 1
        out.append(c)
        while x and not x & 1:
            x >>= 1
        if x == 1 and len(out) < k:
            # orbit reached 1: the trivial cycle continues with climbs of length 1
            pass
    return out
for N in range(8, 23):
    best = {2: 0, 3: 0, 4: 0, 5: 0}
    for n in range(3, 1 << N, 2):
        cs = climbs(n, 5)
        s = 0
        for j in range(5):
            s += cs[j]
            if j >= 1 and s > best[j+1]:
                best[j+1] = s
    print(N, " ".join("k=%d: %d (+%d)" % (k, best[k], best[k]-N) for k in (2, 3, 4, 5)), flush=True)
