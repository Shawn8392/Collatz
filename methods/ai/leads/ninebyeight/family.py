# family.py (agent "ninebyeight", 24 Dec 2026)
# Task 1: the aligned 3-block family.  S is a subset of {100,101,110,111}; the statement P(S) says: no positive integer
# has a T-parity word in S^N with blocks aligned at positions 0,3,6,... (T(n)=n/2, (3n+1)/2).  Block b <-> odd residue
# mod 8 (the first 3 T-parities of x fix x mod 8): 101<->1, 110<->3, 100<->5, 111<->7, and T^3 on that class is
# x -> (3^a x + c_b)/8.  So P(S) = "the G-map x -> T^3(x) never keeps x in R(S) mod 8 forever".
# h_top = log2|S|/3 (free concatenation of fixed-length blocks, injective coding).  h+ = sup of entropy of ergodic
# measures with mean growth >= 0; the constraint depends only on block frequencies, so the optimum is Bernoulli on
# blocks:  h+ = min_{t>=0} log2( sum_b 2^{t g_b} ) / 3,  g_b = a_b log2 3 - 3 (log2 of the block's growth factor).
# Cross-check: the independent solver wild/barrier.py (maxent on the right-resolving block graph, growth constraint).
import itertools, math, sys
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/wild/")
import barrier
from fractions import Fraction

BL = {"100": 5, "101": 1, "110": 3, "111": 7}
def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return "".join(map(str, w))
for b, r in BL.items():
    assert Tpar(r, 3) == b and Tpar(r + 8 * 77, 3) == b
def gb(b): return b.count("1") * math.log2(3) - 3
def affine(b):   # T^3 on the class: x -> (3^a x + c)/8 ; fixed point c/(8-3^a)
    a = b.count("1"); r = BL[b]; x = r
    for _ in range(3): x = (3 * x + 1) // 2 if x & 1 else x // 2
    c = 8 * x - 3 ** a * r
    return a, c, Fraction(c, 8 - 3 ** a)
def hplus_closed(S):
    g = [gb(b) for b in S]
    if max(g) < 0: return None
    if sum(g) / len(g) >= 0: return math.log2(len(S)) / 3, 0.0
    lo, hi = 0.0, 60.0
    f = lambda t: math.log2(sum(2 ** (t * x) for x in g))
    for _ in range(300):
        a = lo + (hi - lo) * 0.381966; b2 = lo + (hi - lo) * 0.618034
        if f(a) < f(b2): hi = b2
        else: lo = a
    return f(0.5 * (lo + hi)) / 3, 0.5 * (lo + hi)
def hplus_barrier(S):
    G = barrier.blocks_graph([tuple(int(c) for c in b) for b in S])
    gfeat = [lambda bit, key: barrier.G1 if bit else -1.0]
    res = barrier.maxent(G, gfeat, [0.0])
    ok = [r for r in res if r["feasible"]]
    htop = max(r["htop"] for r in res)
    return htop, (max(r["h_star"] for r in ok) if ok else None)

print("blocks: residue mod 8, T^3 map, growth factor, fixed point of the single block")
for b in ["100", "101", "110", "111"]:
    a, c, fp = affine(b)
    print(f"  {b}: x = {BL[b]} mod 8 -> (3^{a} x + {c})/8, factor 3^{a}/8 = {3**a/8:.4f}, fixed point {fp}")
print()
print(f"{'S':22s} {'R mod 8':10s} {'h_top':>6s} {'h+ (closed)':>11s} {'h+ (barrier)':>12s} {'htop(barrier)':>13s}  status")
rows = []
for k in range(1, 5):
    for S in itertools.combinations(["100", "101", "110", "111"], k):
        hp = hplus_closed(S); htb, hpb = hplus_barrier(S)
        htop = math.log2(len(S)) / 3
        if len(S) == 1:
            st = "trivial (single block: x+c/(3^a-8) multiplied by 3^a/8 each block; fixed point not a positive integer)"
        elif hp is None:
            st = "trivial (all blocks shrink)"
        else:
            st = "open (h+ > 0)"
        tag = {("100", "101"): "  <- test problem (b)", ("101", "110"): "  <- El Jaouhari Question A (exactly; see sec. 1)",
               ("100", "101", "110"): "  <- smallest common generalization of (b) and Q"}.get(S, "")
        R = sorted(BL[b] for b in S)
        hps = "none" if hp is None else f"{hp[0]:.4f}"
        hpbs = "none" if hpb is None else f"{hpb:.4f}"
        print(f"{'{'+','.join(S)+'}':22s} {str(R):10s} {htop:6.4f} {hps:>11s} {hpbs:>12s} {htb/3 if False else htb:13.4f}  {st}{tag}")
print()
print("note: barrier's h_top/h* are per T-step on the block graph; closed form divides block entropy by 3.")
