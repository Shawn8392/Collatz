# chain.py (agent "baker", 24 Dec 2026)
#  [B] chaining construction behind the impossibility theorem: integer chains c_1, c_2, ... following (A^10 B)^(S_i+3),
#      where the feature vector Phi at the junction point of c_i (start of period S_i+1) equals Phi at the start of c_{i+1}.
#      Phi = bit length, top 16 bits, u mod 2^30, u mod 3^6*5*7*11*13, v2 and v3 of u, u+12, 5u-36, all at G^j(u), j = 0..3.
#      If F(Phi(u)) decreased by delta on every step of every c_i, then F(Phi(start c_1)) >= F(Phi(junction c_k)) + delta*steps,
#      with steps -> infinity: F is unbounded below. So every such F has failures on these chains.
#  [C] Baker inactivity on forced expanding chains: smallest |Lambda| = |de log 3 - 3 dn log 2| over all pairs of positions,
#      against Rhin's lower bound exp(-13.3(0.46057 + log K)) (Simons-de Weger Lemma 12).
#  [D] cycle half for the toy (T avoiding {1,7,13} mod 16), YAH 4.14 (T avoiding {5,7} mod 8) and (a) ({1,4,7,13} mod 16):
#      SCCs of the parity SFT, their period and the range of odd-step densities; does log_3 2 lie inside?
import math, random, sys
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/baker/")
sys.path.insert(1, "/mnt/project-files/collatz/methods/deep/frontier/")
from certs import G, v2, v3, chain, residue_for_word, word_bits, log2i
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.append(s)

def Phi(u):
    feats = []
    x = u
    for j in range(4):
        if x is None: feats.append(None); continue
        feats += [v2(x), v2(x + 12), v2(5 * x - 36), v3(x), v3(x + 12), v3(5 * x - 36), x % (1 << 30), x % (3 ** 6 * 5005)]
        x = G(x)
    b = u.bit_length()
    return (b, u >> (b - 16)) + tuple(feats)

def blocks_of_chain(c):
    return "".join('A' if c[i + 1] * 8 == 9 * c[i] else 'B' for i in range(len(c) - 1))

w = "A" * 10 + "B"; Lw = len(w)
Mo = 3 ** 6 * 5005
def build(target_u, S):
    """integer u with Phi-relevant data of target_u (bit length, top 16 bits, residue mod Mo) following w^(S+3)."""
    word = w * (S + 3); bits = word_bits(word); n = len(bits)
    r = residue_for_word(bits)                       # x = r mod 2^n, u = x + 7
    b = target_u.bit_length(); top = target_u >> (b - 16)
    lo, hi = top << (b - 16), (top + 1) << (b - 16)   # u in [lo, hi)
    t0 = ((target_u - 7 - r) * pow(1 << n, -1, Mo)) % Mo
    tmin = -(-(lo - 7 - r) // (1 << n))
    t = tmin + ((t0 - tmin) % Mo)
    u = r + (t << n) + 7
    assert lo <= u < hi, "not enough free bits"
    return u

def maxS(bitlen): return (bitlen - 16 - 24 - 4) // (3 * Lw) - 3
rng = random.Random(5)
# chain 1: arbitrary start of bit length 330
ell = 330; S = maxS(ell)
word = w * (S + 3); bits = word_bits(word)
u0 = residue_for_word(bits) + ((rng.getrandbits(ell - len(bits)) | (1 << (ell - len(bits) - 1))) << len(bits)) + 7
total = 0; okall = True
P(f"[B] chaining with w = A^10 B (growth {10 * math.log2(9 / 8) + math.log2(3 / 8):.3f} bits per period of {Lw} blocks):")
P("    i  bitlen(start)  S_i  steps_i  cumulative  follows w^(S+3)  Phi(junction_i) == Phi(start_{i+1})")
start = u0
for i in range(1, 41):
    c = chain(start, (S + 3) * Lw)
    follows = blocks_of_chain(c[: (S + 3) * Lw + 1]) == w * (S + 3) and len(c) == (S + 3) * Lw + 1
    J = c[S * Lw]                                    # junction: start of period S+1 (3 periods of buffer remain)
    total += S * Lw
    S2 = maxS(J.bit_length())
    nxt = build(J, S2)
    match = Phi(nxt) == Phi(J)
    okall &= follows and match
    if i <= 5 or i % 5 == 0:
        P(f"   {i:2d}  {start.bit_length():12d}  {S:4d}  {S * Lw:7d}  {total:10d}  {str(follows):15s}  {match}")
    start, S = nxt, S2
P(f"   all 40 junctions matched and all chains followed their words: {okall}; total forced steps {total}"
  f" (grows without bound: every chain adds >= 55 steps, and S_i grows with the bit length)")

# [C] Baker inactivity
def forced_chain(blocks, extra=40):
    bits = word_bits(blocks); x = residue_for_word(bits) + (rng.getrandbits(extra) << len(bits)); return chain(x + 7, len(blocks))
worst = []
for trial in range(50):
    ms = [rng.randint(9, 14) for _ in range(6)]
    blocks = "".join("A" * m + "B" for m in ms)
    c = forced_chain(blocks + "AB")[: len(blocks) + 1]
    e = [0]
    for ch in blocks: e.append(e[-1] + (2 if ch == 'A' else 1))
    best = (9.0, None)
    for k in range(len(c)):
        for n in range(k + 1, len(c)):
            lam = (e[n] - e[k]) * math.log(3) - 3 * (n - k) * math.log(2)
            if abs(lam) < best[0]: best = (abs(lam), (n - k, e[n] - e[k]))
    K = best[1][1]
    rhin = math.exp(-13.3 * (0.46057 + math.log(max(K, 2))))
    worst.append((best[0], best[1], rhin))
mn = min(worst)
P(f"\n[C] 50 forced chains with 6 expanding segments (m in [9,14], ~70 blocks): smallest near-return |Lambda| over all pairs"
  f" = {mn[0]:.3e} at (dn, de) = {mn[1]}; Rhin's bound there = {mn[2]:.1e}; ratio >= {min(a / r for a, _, r in worst):.1e}")

# [D] SFT cycle structure
from hplus import forbidden, graph, sccs
def scc_info(R, k, label):
    F = forbidden(R, k); n, E = graph(F, k)
    comp, cc = sccs(n, E)
    rows = []
    for ci in range(cc):
        nodes = [v for v in range(n) if comp[v] == ci]
        Ec = [(a, b, bit) for a, b, bit in E if comp[a] == ci and comp[b] == ci]
        if not Ec: continue
        loc = {v: j for j, v in enumerate(nodes)}; m = len(nodes)
        # period: gcd over edges of level(a)+1-level(b), BFS levels
        adj = {}
        for a, b, bit in Ec: adj.setdefault(a, []).append(b)
        lev = {nodes[0]: 0}; q = [nodes[0]]
        while q:
            a = q.pop()
            for b in adj.get(a, []):
                if b not in lev: lev[b] = lev[a] + 1; q.append(b)
        g = 0
        for a, b, bit in Ec: g = math.gcd(g, lev[a] + 1 - lev[b])
        # min / max mean of the odd indicator (Karp)
        def karp(sign):
            INF = float('inf'); D = [[INF] * m for _ in range(m + 1)]; D[0] = [0.0] * m
            for kk in range(1, m + 1):
                for a, b, bit in Ec:
                    val = D[kk - 1][loc[a]] + sign * bit
                    if val < D[kk][loc[b]]: D[kk][loc[b]] = val
            best = INF
            for v in range(m):
                if D[m][v] == INF: continue
                best = min(best, max((D[m][v] - D[kk][v]) / (m - kk) for kk in range(m) if D[kk][v] < INF))
            return sign * best
        dmin = karp(+1); dmax = karp(-1)   # karp(-1) already returns the max density
        rows.append((m, len(Ec), g, dmin, dmax))
    P(f"   {label:40s}: SCCs (nodes, edges, period, min odd-density, max odd-density) = "
      + ", ".join(f"({a},{b},{c},{d:.4f},{e:.4f})" for a, b, c, d, e in rows))
P("\n[D] parity-SFTs (window = k bits); a nontrivial cycle needs odd-density K/N just below log_3 2 = 0.63093:")
scc_info([1, 7, 13], 4, "toy: T avoids {1,7,13} mod 16")
scc_info([5, 7], 3, "YAH 4.14: T avoids {5,7} mod 8")
scc_info([1, 4, 7, 13], 4, "(a): T avoids {1,4,7,13} mod 16")
open("/mnt/project-files/collatz/methods/note/checks/rerun_chain.txt", "w").write("\n".join(out) + "\n")
