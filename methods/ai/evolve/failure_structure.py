# failure_structure.py (agent "evolve", 24 Dec 2026)
# Where do the evolved target certificates fail?  (Part A, 101/100 G-map)
#  1. symbolic verifier at depth A = 60 for the symbolic-fragment programs: unresolved 2-adic classes, matched against
#     the backward G-orbit of the repelling fixed point u = 0 (x = -7, the -5 cycle), computed 2-adically;
#  2. adversarial chains c^{m0} d c^{m1} d ... (c = 101, d = 100) with every segment expanding (all m_i >= 9), realised by
#     integers: failures per segment for each program, and the exact rule "fails at the 100-step iff next run >= 9";
#  3. control: the same programs on chains whose segments are all contracting (m_i <= 8) -- expected: no failures.
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evo_lib import *

PROGS = [
    {'name': 'logv2_tight', 'comps': [{'L0': 1, 'v2_0_1_0': 0.0570}]},
    {'name': 'Lend', 'comps': [{'L0': 1, 'run_0': 'log2(9/8)'}, {'run_0': 1}]},
    {'name': 'record J=1', 'comps': [{'maxLend_1': 1}, {'argmaxLend_1': 1}, {'run_0': 1}]},
    {'name': 'record J=3', 'comps': [{'maxLend_3': 1}, {'argmaxLend_3': 1}, {'run_0': 1}]},
    {'name': 'L2 + v2 at P^2', 'comps': [{'L2': 1, 'v2_2_1_0': 0.058}]},
    {'name': '2-adic future/3-adic past', 'comps': [{'L0': 1, 'v2_0_1_0': 0.05, 'v3_0_1_0': -0.01}]},
]

def back_orbit_of_zero(depth, K):
    """2-adic backward G-orbit of 0 (mod 2^K): preimages y -> 8y/9 (101) and (8y-36)/3 (100)."""
    M = 1 << K; i9 = pow(9, -1, M); i3 = pow(3, -1, M)
    level = {0: ''}; allp = {0: ''}
    for d in range(depth):
        nxt = {}
        for y, path in level.items():
            a = (8 * y * i9) % M; b = ((8 * y - 36) * i3) % M
            if a not in allp: nxt[a] = '101' + path
            if b not in allp: nxt[b] = '100' + path
        level = nxt; allp.update(nxt)
    return allp

def chain_word(ms):
    w = []
    for m in ms: w += [1, 0, 1] * m + [1, 0, 0]
    return w

def realise(word, rng, extra=64):
    return residue_for_parity_word(word) + (rng.getrandbits(extra) << len(word))

if __name__ == "__main__":
    mp = MAPS['G']; rng = random.Random(5)
    out = []
    # 1. symbolic, deep
    bo = back_orbit_of_zero(4, 80)
    out.append("1. symbolic verifier, depth A = 60 (programs in the symbolic fragment)")
    for p in PROGS:
        if not sym_capable(p): continue
        r = sym_verify(p, mp, Amax=60, max_classes=50000)
        frac = r['proved'] / r['dom']
        cls = r['unresolved'] + [(a, b, 'failed') for a, b in r['failed']]
        tags = []
        for (res, A, why) in cls[:8]:
            hits = [path for z, path in bo.items() if (z - res) % (1 << A) == 0]
            tags.append(f"(u = {res} mod 2^{A}, {why}; near G-preimage of 0 via {hits[0] if hits else 'NONE'})")
        out.append(f"   {p['name']:28s} proved fraction {frac:.12f} (bits {(-math.log2(1-frac) if frac < 1 else 99):.1f}); "
                   f"{len(r['unresolved'])} unresolved, {len(r['failed'])} failed classes: " + "; ".join(tags[:4]))
    # 2./3. adversarial chains
    for label, lo, hi in (("expanding segments (all m_i in [9, 14])", 9, 14), ("contracting segments (all m_i in [0, 8])", 0, 8)):
        out.append(f"2. chains of 6 segments with {label}, 200 integers each")
        pts = []; seg_id = []
        for c in range(200):
            ms = [rng.randint(lo, hi) for _ in range(6)]
            n = realise(chain_word(ms) + [1, 0, 1] * 3, rng)
            u = n + 7; chain = [u]; sid = [0]
            s = 0
            for m in ms:
                for i in range(m + 1):
                    arr = np.array([chain[-1]], dtype=object)
                    if not mp.dom(arr)[0]: break
                    chain.append(int(mp.step(arr)[0])); sid.append(s if i < m else s + 1)
                s += 1
            pts.append(chain); seg_id.append(sid)
        allu = np.array([u for ch in pts for u in ch[:-1]], dtype=object)
        S = StepSet(mp, allu, label)
        for p in PROGS:
            dec = S.score(p)
            # map failures back to chains: count chains / segments with >= 1 failure
            fails_by_u = set(int(u) for u in S.U[~dec])
            seg_fail = 0; seg_tot = 0
            for ch in pts:
                for k in range(1, 6):   # interior segments
                    seg_tot += 1
                # a segment fails if any of its steps fails
                cur = 0
            nfail = int((~dec).sum())
            # rule check for Lend: failing steps are exactly 100-steps followed by a run >= 9
            U = S.U; V = S.V
            is100 = np.array([int(u) % 8 == 4 for u in U]); nxt_run = np.array([v2_int(int(v)) // 3 for v in V])
            rule = is100 & (nxt_run >= 9)
            agree = int(((~dec) == rule).sum())
            out.append(f"   {p['name']:28s} failing steps {nfail:5d} of {S.n} ({nfail / S.n:.4f}); "
                       f"steps matching rule '100-step into run >= 9': {int(rule.sum())}; agreement with rule {agree / S.n:.4f}")
    txt = "\n".join(out); print(txt)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "failure_structure.txt"), "w").write(txt + "\n")
