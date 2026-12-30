# pboost.py (agent "evolve", 24 Dec 2026) -- PatternBoost-style heuristic search for small starts of long
# {101,100} words (problem (b)), compared with the exact branch-and-bound (dfs2) and with plain random restarts.
#   local search: re-optimise the last t blocks exactly (2^t suffixes) + single block flips (first-improvement)
#   generative model: order-k Markov model over block symbols, trained on the best words found so far
# usage: python3 pboost.py <M blocks> <rounds> <samples per round> <seed> [--nomodel]
import sys, math, random, time

def step_block(state, blk):
    """apply one block (1 = '101', 0 = '100') to (k, r, x, P): least residue r mod 2^k, x = T^k(r), P = 3^a."""
    k, r, x, P = state
    for p in ((1, 0, 1) if blk else (1, 0, 0)):
        if (x & 1) != p: r += 1 << k; x += P
        if p: x = (3 * x + 1) >> 1; P *= 3
        else: x >>= 1
        k += 1
    return (k, r, x, P)

def residue(blocks):
    st = (0, 0, 0, 1)
    for b in blocks: st = step_block(st, b)
    return st[1]

def best_suffix(state, t):
    """exact min residue over all 2^t block suffixes from state; returns (r, suffix)."""
    best = [None, None]
    def rec(st, d, suf):
        if best[0] is not None and st[1] >= best[0]: return       # residues only grow along a branch
        if d == t:
            best[0], best[1] = st[1], list(suf); return
        for b in (1, 0):
            suf.append(b); rec(step_block(st, b), d + 1, suf); suf.pop()
    rec(state, 0, [])
    return best[0], best[1]

def local_search(blocks, t, rng, evals, max_rounds=3):
    M = len(blocks)
    def full(bl):
        st = (0, 0, 0, 1)
        for b in bl[:M - t]: st = step_block(st, b)
        r, suf = best_suffix(st, t); evals[0] += 2 ** t // 4 + M
        return r, bl[:M - t] + suf
    r, blocks = full(blocks)
    for _ in range(max_rounds):
        improved = False
        for i in rng.sample(range(M - t), M - t):
            nb = list(blocks); nb[i] ^= 1
            r2, nb = full(nb)
            if r2 < r: r, blocks, improved = r2, nb, True
        if not improved: break
    return r, blocks

class Markov:
    def __init__(self, k): self.k = k; self.c = {}
    def fit(self, words):
        self.c = {}
        for w in words:
            for i in range(len(w)):
                ctx = tuple(w[max(0, i - self.k):i]); self.c.setdefault(ctx, [1, 1])[w[i]] += 1
    def sample(self, M, rng):
        w = []
        for i in range(M):
            ctx = tuple(w[max(0, i - self.k):i]); a, b = self.c.get(ctx, [1, 1])
            w.append(1 if rng.random() < b / (a + b) else 0)
        return w

def run(M, rounds, samples, seed, use_model=True, t=10, top=40, k=4):
    rng = random.Random(seed); evals = [0]; pool = []
    model = Markov(k)
    t0 = time.time()
    hist = []
    for rd in range(rounds):
        for _ in range(samples):
            w = model.sample(M, rng) if (use_model and pool) else [rng.randint(0, 1) for _ in range(M)]
            r, w = local_search(w, t, rng, evals)
            pool.append((r, w))
        pool = sorted({tuple(w): (r, w) for r, w in pool}.values())[:top]
        if use_model: model.fit([w for r, w in pool])
        hist.append(round(math.log2(pool[0][0]), 2))
    return pool[0][0], pool[0][1], hist, evals[0], time.time() - t0

if __name__ == "__main__":
    M, rounds, samples, seed = map(int, sys.argv[1:5])
    use_model = '--nomodel' not in sys.argv
    r, w, hist, ev, dt = run(M, rounds, samples, seed, use_model)
    f101 = sum(w) / len(w)
    print(f"M={M} blocks (L={3*M}) model={use_model}: best log2 n = {math.log2(r):.2f}  per-round best {hist}  "
          f"residue evals ~{ev}  {dt:.0f}s  101-fraction {f101:.2f}")
