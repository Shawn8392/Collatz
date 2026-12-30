# brute_check.py: validate b98dfs (2-adic tree + automaton) against brute force over all x in [1, 2^B) with the
# EXACT real-side test (rational interval propagation in u = 8f coordinates + EXT extension steps), both signs.
import sys, subprocess
from fractions import Fraction as Fr
from functools import lru_cache
B = int(sys.argv[1]); EXT = 40
cases = [("s0622", Fr("0.0622")), ("r3", Fr("0.06247801508202581")), ("s16", Fr(1, 16))]
def admissible_len(word, a):
    # longest admissible prefix of word (prefix must extend to an infinite admissible sequence)
    lo, hi = Fr(0), Fr(8); b = Fr(9, 8); best = 0
    @lru_cache(maxsize=None)
    def surv(L, R, m):
        if m == 0: return True
        if L <= a and surv(b * L, b * min(R, a), m - 1): return True
        if R >= 8 - a and surv(b * max(L, 8 - a) - 1, b * R - 1, m - 1): return True
        return False
    for i, s in enumerate(word):
        if s == 0:
            if lo > a: break
            lo, hi = b * lo, b * min(hi, a)
        else:
            if hi < 8 - a: break
            lo, hi = b * max(lo, 8 - a) - 1, b * hi - 1
        if not surv(lo, hi, EXT): break
        best = i + 1
    return best
def chain_word(x, cap=40):
    w = []
    while x % 8 in (0, 7) and len(w) < cap:
        s = 1 if x % 8 == 7 else 0; w.append(s); x = (9 * x + s) // 8
    return w
out = []
for name, sg in cases:
    a = 64 * sg
    n = {}
    for x in range(1, 2 ** B):
        n[x] = admissible_len(tuple(chain_word(x)), a)
    # negative side via direct computation, checks the reflection claim
    neg_ok = all(admissible_len(tuple(chain_word(-1 - x)), a) == n[x] for x in range(1, 2 ** min(B, 14)))
    K = max(n.values())
    k0 = -(-B // 3)
    bc = [sum(1 for v in n.values() if v >= k) for k in range(K + 2)]
    bm = [min((x for x, v in n.items() if v >= k), default=None) for k in range(K + 2)]
    o = subprocess.run(["/tmp/b98/b98dfs", f"/tmp/b98/{name}.aut", str(B), "60", "0", "0", "1"], capture_output=True, text=True).stdout.split("\n")
    dc = [int(v) for v in o[1].split()[1:]]
    dm = {}
    for line in o[2:]:
        if line.startswith("minr"):
            _, k, h = line.split(); dm[int(k)] = int(h, 16)
    ok_cnt = all(bc[k] == dc[k] for k in range(k0, K + 2))
    ok_min = all(bm[k] == (min(dm.get(k, 10**99), 8 ** k) if 8 ** k < 2 ** B else dm.get(k)) for k in range(1, K + 2))
    line = (f"{name} (sigma={float(sg):.12f}) B={B}: brute max chain {K}; cnt[k] for k>={k0}: brute {bc[k0:K+2]} dfs {dc[k0:K+2]} "
            f"-> {'MATCH' if ok_cnt else 'MISMATCH'}; least x per k: {'MATCH' if ok_min else 'MISMATCH'}; "
            f"reflection L(-1-x) = L(x) for x < 2^{min(B,14)}: {neg_ok}")
    print(line, flush=True); out.append(line)
open(f"/mnt/project-files/collatz/methods/ai/leads/b98/search/brute_check.txt", "w").write("\n".join(out) + "\n")
