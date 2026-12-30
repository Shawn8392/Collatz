# partb_analyze.py (agent "evolve"): exact minimal starts vs the random (uniform-residue) model.
# random model: the N_k admissible words have "independent uniform" least residues in [0, 2^k), so
#   E log2(min) = k - log2 N_k - gamma/ln2   (gamma/ln 2 = 0.8327), sd = pi/(ln2 sqrt 6) = 1.85 bits.
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count_words import counts
G = 0.5772156649 / math.log(2)
def load(fn):
    if fn.endswith('.json'):
        d = json.load(open(fn)); return d['prob'], d['L'], d['minr'], d['best'], d.get('nodes')
    lines = open(fn).read().split("\n")
    h = lines[0].split(); prob, L = h[1], int(h[3])
    best = [int(v) for v in lines[1].split()[1:]]; minr = [int(v) for v in lines[2].split()[1:]]
    return prob, L, minr, best, int(h[5])
def T(x): return (3*x+1)//2 if x & 1 else x//2
def word(n, k):
    w = []
    for _ in range(k): w.append(n & 1); n = T(n)
    return ''.join(map(str, w)), n
if __name__ == "__main__":
    files = sys.argv[1:]
    for fn in files:
        prob, L, minr, best, nodes = load(fn)
        N = counts(prob, L)
        print(f"\n=== {fn}: problem {prob}, L = {L}, nodes = {nodes}")
        rows = []; prev = None; stair = []
        for k in range(8, L + 1):
            m = minr[k]
            if m <= 0: continue
            pred = k - math.log2(N[k]) - G
            rows.append((k, math.log2(m), pred, math.log2(m) - pred))
            if m != prev: stair.append((k, m)); prev = m
        step = max(1, len(rows) // 16)
        for k, lm, pr, rs in rows[::step] + [rows[-1]]:
            print(f"  k={k:3d}  log2 min = {lm:7.2f}   random model = {pr:7.2f}   residual = {rs:+.2f}")
        # residual statistics over distinct minimisers (one sample per stair step) and over k >= 40
        res40 = [r[3] for r in rows if r[0] >= 40]
        print(f"  residual mean over k >= 40: {sum(res40)/len(res40):+.2f} (n = {len(res40)}, strongly correlated);  "
              f"distinct minimisers along k: {len(stair)}")
        # slope fit log2 min ~ a + s k for k >= 40
        xs = [r[0] for r in rows if r[0] >= 40]; ys = [r[1] for r in rows if r[0] >= 40]
        if len(xs) > 2:
            mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
            s = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
            print(f"  fitted slope of log2 min for k >= 40: {s:.4f}  (random model slope = 1 - h_top = {1 - math.log2(N[L])/L:.4f})")
        print(f"  K smallest at L = {L} (log2): {[round(math.log2(b), 2) for b in best]}")
        if best:
            n = best[0]; w, end = word(n, L)
            print(f"  minimiser n = {n}\n    binary = {bin(n)}\n    word   = {w}\n    log2 T^L(n) = {math.log2(end):.2f}, odd steps = {w.count('1')}")
