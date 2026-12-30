# certs.py (agent "baker", 24 Dec 2026): divergence half of test problem (b) with archimedean-2-adic features.
#  [A] candidate certificates (state-based: functions of u only) on (i) all steps from u <= N, (ii) integers forced along
#      periodic expanding words (A^m B)^S and random expanding words, (iii) the control Gb (A-runs <= 8, all segments contract).
#      Features: log2 u, unbounded v2/v3, bit length, run length, Lend, record over a horizon of J blocks, horizon = bitlen/3.
#  [B] the chaining construction: integer chains c_1, c_2, ... following (A^10 B)^S whose feature vectors agree at every
#      junction (end of c_i = start of c_{i+1}); the total step count grows geometrically, so any F(features) that decreases
#      by delta on all their steps is unbounded below.
#  [C] Baker inactivity: smallest near-return |Lambda_{k,n}| along forced expanding chains vs Rhin's lower bound.
import math, random, sys, time
L98 = math.log2(9 / 8)
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.append(s)

def v2(x):
    if x == 0: return 10 ** 6
    x = abs(x); return (x & -x).bit_length() - 1
def v3(x):
    if x == 0: return 10 ** 6
    x = abs(x); k = 0
    while x % 3 == 0: x //= 3; k += 1
    return k
def log2i(u): # log2 of a big int
    b = u.bit_length()
    if b < 1000: return math.log2(u)
    return b + math.log2(u >> (b - 60)) - 60

def G(u, runcap=None):
    if u % 8 == 0:
        if runcap is not None and v2(u) >= 3 * (runcap + 1): return None   # Gb: A-runs <= runcap
        return 9 * (u // 8)
    if u % 8 == 4: return (3 * u + 36) // 8
    return None

def chain(u, n, runcap=None):
    c = [u]
    for _ in range(n):
        u = G(u, runcap)
        if u is None: break
        c.append(u)
    return c

# ---------------- candidate certificates (lexicographic tuples, functions of u only)
def run(u): return v2(u) // 3
def Lend(u): return log2i(u) + L98 * run(u)
def cert_Lend(u, rc): return (Lend(u), run(u))
def cert_V23(u, rc): return (log2i(u) + 0.057 * v2(u) + 0.02 * v3(u),)
def cert_V23b(u, rc): return (log2i(u) + 0.057 * v2(u) - 0.02 * v3(u),)
def cert_bitlen(u, rc): return (u.bit_length() + L98 * run(u), run(u), log2i(u))   # bit length + top bits as tie-break
def _rec(c):
    vals = [log2i(x) for x in c]; M = max(vals)
    idx = max(i for i, v in enumerate(vals) if v >= M - 1e-12)      # last maximiser: drops by 1 per step
    return (M, idx)
def make_rec(J):
    def cert(u, rc): return _rec(chain(u, J, rc))
    return cert
def make_recH(fac):   # horizon = fac * bitlen/3 blocks (fac = 1: everything the low bits of u determine)
    def cert(u, rc): return _rec(chain(u, max(1, int(fac * u.bit_length()) // 3), rc))
    return cert

CERTS = [("Lend (evolve)", cert_Lend), ("log2u+.057v2-.02v3", cert_V23b),
         ("record J=3", make_rec(3)), ("record J=10", make_rec(10)), ("record J=30", make_rec(30)),
         ("record J=bitlen/6", make_recH(0.5)), ("record J=bitlen/3", make_recH(1.0)), ("record J=bitlen", make_recH(3.0))]

def lexdec(a, b, d=1e-9):
    for x, y in zip(a, b):
        if y < x - d: return True
        if abs(y - x) > d: return False
    return False

def failures_on_chain(c, cert, rc):
    f = [cert(u, rc) for u in c]
    return [i for i in range(len(c) - 1) if not lexdec(f[i], f[i + 1])]

# ---------------- integers forced along a block word
def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2
def residue_for_word(bits):
    r, x, P3 = 0, 0, 1
    for k, p in enumerate(bits):
        if (x & 1) != p: r += 1 << k; x += P3
        if p: x = (3 * x + 1) // 2; P3 *= 3
        else: x //= 2
    return r
def word_bits(blocks): return [b for c in blocks for b in ((1, 0, 1) if c == 'A' else (1, 0, 0))]
def forced_u(blocks, rng, extra=40, top=None, mod=None):
    """an integer u (= x+7) whose G-chain follows `blocks`; optional top bits and residue mod `mod` (coprime to 2)."""
    bits = word_bits(blocks); r = residue_for_word(bits); M2 = 1 << len(bits)
    x = r + M2 * rng.getrandbits(extra)
    if mod is not None:   # CRT: x = r mod 2^n and x + 7 = target mod `mod`
        tgt, Mo = mod
        t = ((tgt - 7 - r) * pow(M2, -1, Mo)) % Mo
        x = r + M2 * (t + Mo * rng.getrandbits(extra))
    return x + 7

def segs_word(ms): return "".join("A" * m + "B" for m in ms)

if __name__ == "__main__":
    rng = random.Random(11)
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 7
    # [A1] all steps from u <= N (steps with u, G(u) in the domain)
    P(f"[A1] all steps u -> G(u) with u, G(u) in dom, u <= {N:.0e}:")
    U = [u for u in range(4, N + 1, 4) if G(u) is not None and G(G(u)) is not None]
    for name, cert in CERTS:
        if False: Us = U
        else: Us = U
        t0 = time.time(); nf = 0; ex = []
        for u in Us:
            if not lexdec(cert(u, None), cert(G(u), None)):
                nf += 1
                if len(ex) < 3: ex.append(u)
        P(f"   {name:26s} steps {len(Us):>9,d}  failures {nf:>6d}  e.g. {ex}  ({time.time() - t0:.0f}s)")
    # [A2] forced chains: periodic expanding, random expanding, random contracting (Gb control)
    P("\n[A2] integers forced along words (failures counted on the forced part, excluding the last 2 blocks):")
    families = []
    for m in (9, 10, 12, 14):
        families.append((f"periodic (A^{m}B)^6", [segs_word([m] * 6) for _ in range(40)], None, True))
    families.append(("random expanding, 6 seg m in [9,14]", [segs_word([rng.randint(9, 14) for _ in range(6)]) for _ in range(100)], None, True))
    families.append(("random, 101-fraction 0.95, 80 blocks", ["".join('A' if rng.random() < 0.95 else 'B' for _ in range(80)) for _ in range(100)], None, False))
    families.append(("control Gb: 6 seg m in [0,8]", [segs_word([rng.randint(0, 8) for _ in range(6)]) for _ in range(100)], 8, False))
    for fam, words, rc, isseg in families:
        row = []
        for name, cert in CERTS:
            tot = 0; nseg = 0
            for w in words:
                u = forced_u(w + "AB", rng)       # 2 buffer blocks
                c = chain(u, len(w), rc)[: len(w) + 1]
                fl = [i for i in failures_on_chain(c, cert, rc) if i < len(w) - 1]
                tot += len(fl)
                if isseg: nseg += w.count('B') - 1
            row.append(f"{name}: {tot}" + (f" ({tot / nseg:.2f}/int.seg)" if isseg and nseg else ""))
        P(f"   {fam:38s} | " + " | ".join(row))
    open("/mnt/project-files/collatz/methods/ai/leads/baker/certs_A.txt", "w").write("\n".join(out) + "\n")
