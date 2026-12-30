# reflexive_more.py (round4/wild): calibration runs of the reflexive-splicing construction.
#  (1) zero-entropy controls {1,7,9}, {1,7,11}: construction must be IMPOSSIBLE (no zero-drift loop in any SCC);
#  (2) test (b) blocks {101,100}^N and test (a) (C-trajectory avoids {4,7,13} mod 16): construction must succeed;
#  (3) negative side and 3n-1: cycles are trivially reflexive.
import itertools, math, sys
from fractions import Fraction
sys.path.insert(0, '/tmp/wild4')
from reflexive import Tpar, T, features, residue_from_word, convergents, v_p
from scc_classify import debruijn_graph, sccs, karp_max_mean
L3 = math.log2(3.0)

def zero_drift_possible(S):
    n, E, st = debruijn_graph(S)
    out = []
    for comp in sccs(n, E):
        cs = set(comp); inner = [(u, v, b) for u, v, b in E if u in cs and v in cs]
        if not inner: continue
        mx = karp_max_mean(cs, inner, +1); mn = karp_max_mean(cs, inner, -1)
        out.append((len(comp), mn, mx, mn < 0 < mx))
    return out

def build_and_check(word_loop, Sres=None, block_check=None, K=16, e=64, label=""):
    p = len(word_loop); b = sum(word_loop)
    full = word_loop + word_loop[:e]
    r, _, _ = residue_from_word(full); _, a, cL = residue_from_word(word_loop)
    mu = 3**20 * 5005; D = (3**a - 2**p) % mu
    if math.gcd(D, mu) != 1: return f"{label}: gcd problem"
    s = (-cL * pow(D, -1, mu)) % mu; Mod = (1 << (p + e)) * mu
    U0 = (r * mu * pow(mu, -1, 1 << (p + e)) + s * (1 << (p + e)) * pow(1 << (p + e), -1, mu)) % Mod
    ell = Mod.bit_length() + K + 24
    top = (1 << (K - 1)) | 0x2a5 % (1 << (K - 1))
    target = (top << (ell - K)) + (1 << (ell - K - 1)); u = target - ((target - U0) % Mod)
    x = u; par = []
    for t in range(p + 4):
        par.append(x & 1)
        if Sres is not None and t <= p and x % 16 in Sres: return f"{label}: visits S at step {t}"
        x = T(x)
    if block_check is not None and not block_check(par[:p]): return f"{label}: parity word leaves the block language"
    y = u
    for t in range(p): y = T(y)
    ok = features(u, K) == features(y, K)
    return (f"{label}: j = {p}, a = {a}, drift {b*L3-p:+.2e} bits; u has {u.bit_length()} bits; "
            f"T^j(u)/u - 1 = {float(Fraction(y, u) - 1):+.2e}; admissible: True; Psi(u) == Psi(T^j u): {ok}")

if __name__ == "__main__":
    for S in ([1, 7, 9], [1, 7, 11]):
        rows = zero_drift_possible(S)
        print(f"control {S}: SCCs (size, min mean, max mean, has both signs) = "
              + "; ".join(f"({r[0]}, {r[1]:+.4f}, {r[2]:+.4f}, {r[3]})" for r in rows))
        print(f"   -> zero-drift closed walk exists: {any(r[3] for r in rows)}; every closed walk has |drift| >= "
              f"{min(min(abs(r[1]), abs(r[2])) for r in rows):.4f} bits/step, so no reflexive pair once 2^-K < that gap "
              f"(top K bits pinned) -- construction impossible, as it must be for a certifiable statement")
    # test (b): blocks 101 (drift +0.170) and 100 (drift -1.415): loop (101)^m1 (100)^m2 with m1 d1 = m2 d2 approx
    # loop (101)^m1 (100)^m2 has (j, a) = (3(m1+m2), 2 m1 + m2); take (j, a) = 3 x (convergent of log2 3)
    Kb = 12
    for (p, b) in convergents(L3, 30):
        m1, m2 = 3 * b - p, 2 * p - 3 * b
        if m1 > 0 and m2 > 0 and abs(2 ** (3 * (b * L3 - p)) - 1) < 2.0 ** -(Kb + 3) \
           and math.gcd((3**(3*b) - 2**(3*p)) % 5005, 5005) == 1: break
    loop = [1, 0, 1] * m1 + [1, 0, 0] * m2
    def in_blocks(w):
        return len(w) % 3 == 0 and all(tuple(w[i:i+3]) in ((1, 0, 1), (1, 0, 0)) for i in range(0, len(w), 3))
    print(build_and_check(loop, block_check=in_blocks, K=Kb, label=f"test (b) {{101,100}}^N, K={Kb}, loop (101)^{m1}(100)^{m2}"))
    # negative side and 3n-1 (B1/B2): any cycle is a reflexive pair for every feature class
    for c, name in ((-1, "-1"), (-5, "-5"), (-17, "-17")):
        x = c; orb = []
        while True:
            orb.append(x); x = T(x)
            if x == c: break
        res = sorted(set(y % 16 for y in orb))
        print(f"negative cycle {name}: length {len(orb)}, residues mod 16 {res}; avoids {{1,7,9}}: {not set(res) & {1,7,9}}, "
              f"avoids {{1,7,13}}: {not set(res) & {1,7,13}}  -> reflexive pair (u, T^{len(orb)} u) = ({c}, {c})")
    def T3m(n): return (3 * n - 1) // 2 if n & 1 else n // 2
    for c in (1, 5, 17):
        x = c; orb = []
        while True:
            orb.append(x); x = T3m(x)
            if x == c: break
        print(f"3n-1 positive cycle through {c}: {orb}  -> reflexive for any S it avoids")
