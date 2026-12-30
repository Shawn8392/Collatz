# setup_check.py (agent "evolve", 24 Dec 2026)
# 1. Confirms the reduction of test problem (b) "no T-orbit has a parity word in {101,100}^N" to the G-map
#       u -> 9u/8 (8 | u),  u -> (3u+36)/8 (u = 4 mod 8),  stop otherwise,   with u = x + 7.
# 2. Computes topological entropy h_top and h+ of the shifts used in Part B (imports deep/frontier/hplus.py).
import sys, random, math, itertools
sys.path.insert(0, "/mnt/project-files/collatz/methods/deep/frontier/")
from hplus import forbidden, graph, analyse

def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2

def G(u):
    if u % 8 == 0: return 9 * u // 8
    if u % 8 == 4: return (3 * u + 36) // 8
    return None

def blocks_of(x, nblocks):
    out = []
    for _ in range(nblocks):
        w = []
        for _ in range(3):
            w.append(x & 1); x = T(x)
        out.append(tuple(w))
    return out

def check(xs, nb=40):
    bad = 0; tot = 0
    for x in xs:
        bl = blocks_of(x, nb)
        u = x + 7; y = x
        for b in bl:
            tot += 1
            g = G(u)
            if b in ((1, 0, 1), (1, 0, 0)):
                for _ in range(3): y = T(y)
                if g is None or g != y + 7: bad += 1; break
                u = g
            else:
                if g is not None: bad += 1
                break
    return tot, bad

if __name__ == "__main__":
    rng = random.Random(1)
    t1, b1 = check(range(1, 200001))
    # random integers forced to follow long {101,100} words: build x from a random block word (2-adic digit construction)
    xs = []
    for _ in range(3000):
        word = []
        for _ in range(rng.randint(5, 60)): word += rng.choice([[1, 0, 1], [1, 0, 0]])
        n = 0
        for k, b in enumerate(word):
            for cand in (n, n + (1 << k)):
                y = cand
                for _ in range(k): y = T(y)
                if (y & 1) == b: n = cand; break
        xs.append(n + (rng.getrandbits(40) << len(word)))
    t2, b2 = check(xs, nb=70)
    print(f"G-map reduction: all x in [1, 2e5]: {t1} block comparisons, mismatches {b1}")
    print(f"G-map reduction: 3000 random x forced along random {{101,100}}-words (5..60 blocks): {t2} comparisons, mismatches {b2}")
    print(f"u = 4 is the only positive u in dom(G) with x = u - 7 <= 0; G(4) = {G(4)}, and G(6) = {G(6)} (chain stops).")
    print(f"fixed points: 9u/8 = u only at u = 0 (x = -7, the -5 cycle, word (101)^inf); (3u+36)/8 = u at u = 36/5 (x = 1/5, word (100)^inf)")
    # entropies
    print("\nEntropies (bits per T-step), hplus.py conventions:")
    def rep(label, Fwords, k):
        n, E = graph(Fwords, k); res = analyse(n, E)
        htop = max([r[1] for r in res], default=0.0)
        hp = [r[3] for r in res if r[3] is not None]
        print(f"  {label:45s} h_top = {htop:.4f}  h+ = {max(hp) if hp else None}  SCCs(size,h,gmax) = {[(a, round(b,4), round(c,4)) for a,b,c,_ in res]}")
        return htop
    rep("(a) C avoids {4,7,13} mod 16 (T avoids {1,4,7,13})", forbidden([4, 7, 13], 4), 4)
    # (b) {101,100}^N as an SFT on 3-bit-aligned? It is a renewal system; h_top = 1/3 exactly (2 blocks of length 3)
    print("  (b) {101,100}^N: renewal system with two blocks of length 3 -> h_top = log2(2)/3 = 0.3333; h+ = 0.1638 (ladder.txt)")
    rep("control: T avoids 3 mod 8 (YAH Thm 4.10)", forbidden([3], 3), 3)
    rep("control: T avoids 3 mod 4 (golden mean, no 11)", forbidden([3], 2), 2)
    rep("control: T avoids {1,5} mod 8 (proved)", forbidden([1, 5], 3), 3)
