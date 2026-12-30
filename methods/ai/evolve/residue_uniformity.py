# residue_uniformity.py: are the least residues r(w) of admissible words uniform in [0, 2^k)?
# Exact enumeration for problem (b) (m blocks), (c) and the full shift; counts of residues below t*2^k vs N*t.
import itertools, math, random, sys
def res(word):
    r, x, a, P = 0, 0, 0, 1
    for k, p in enumerate(word):
        if (x & 1) != p: r += 1 << k; x += P
        if p: x = (3 * x + 1) // 2; P *= 3
        else: x //= 2
    return r
def words_b(m):
    for bits in itertools.product((1, 0), repeat=m):
        w = []
        for b in bits: w += [1, 0, b]
        yield w
def words_c(k):  # prefixes of length k of concatenations of 101 and 1000
    out = []
    def rec(w):
        if len(w) >= k: out.append(w[:k]); return
        rec(w + [1, 0, 1]); rec(w + [1, 0, 0, 0])
    rec([]); return [list(x) for x in set(tuple(w) for w in out)]
def report(label, R, k):
    N = len(R); M = 1 << k
    xs = sorted(r / M for r in R)
    print(f"{label}: N = {N}, k = {k}")
    for t in (2.0 ** -12, 2.0 ** -10, 2.0 ** -8, 2.0 ** -6, 2.0 ** -4, 0.25, 0.5):
        c = sum(1 for x in xs if x < t)
        print(f"   residues below {t:.6f}*2^k: {c:6d}   (uniform: {N*t:8.1f})")
    hist = [0] * 8
    for x in xs: hist[min(7, int(x * 8))] += 1
    print("   octile histogram:", hist)
    # nearest-neighbour spacing statistics (scaled): Poisson -> mean of log2(spacing*N) = -0.83
    sp = [(xs[i + 1] - xs[i]) * N for i in range(len(xs) - 1)]
    sp = [s for s in sp if s > 0]
    print(f"   mean log2(scaled spacing) = {sum(math.log2(s) for s in sp)/len(sp):+.3f} (Poisson: -0.833); min scaled = {xs[0]*N:.3f}")
if __name__ == "__main__":
    for m in (12, 16, 18):
        R = [res(w) for w in words_b(m)]
        report(f"(b) 101/100, {m} blocks", R, 3 * m)
    for k in (40, 52):
        W = words_c(k); R = [res(w) for w in W]
        report(f"(c) 101/1000, length {k}", R, k)
    rng = random.Random(1)
    W = [[rng.randint(0, 1) for _ in range(48)] for _ in range(65536)]
    report("random words (control for the estimator), length 48", [res(w) for w in W], 48)
