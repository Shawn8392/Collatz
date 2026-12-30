# analyze.py: integer side vs the random model, record holders, and their digit words (b98dfs outputs search_*.json)
# Model (derived in b98_search.md, sec. 4): each admissible word w of length k is one class mod 8^k, its least
# representative r(w) uniform in [0, 8^k).  For k >= B/3:  E cnt[k] = N(k) 2^B / 8^k;  least x with chain >= k:
# Z_k = N(k) * least_k / 8^k ~ Exp(1) (median 0.693, mean log2 Z = -0.833).
import json, math, sys, statistics as st
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from kneading import tm
D = "/mnt/project-files/collatz/methods/ai/leads/b98/search/"
names = sys.argv[1:] or ["s0622", "s06246", "s0624692", "g5", "r5", "r4", "r3", "s16", "full", "A1", "A2", "A3", "A4", "A5", "A6"]
H = {"s0622": "0 (poly)", "s06246": "0 (poly)", "s0624692": "0 (poly)", "g5": "log2(gold)/32=0.02170", "r5": "1/32",
     "r4": "1/16", "r3": "1/8", "s16": "log2(9/8)=0.1699", "full": "1",
     **{f"A{K}": f"1/{2**K}" for K in range(1, 7)}}
SIG = {"s0622": "0.0622", "s06246": "0.06246", "s0624692": "0.0624692", "g5": "c*+1e-12", "r5": "sigma_5=c*+7.7e-10",
       "r4": "sigma_4=c*+2.7e-7", "r3": "sigma_3=0.0624780", "s16": "1/16", "full": "1/9",
       **{f"A{K}": f"A_{K} (TM blocks 2^{K})" for K in range(1, 7)}}
def word(x, cap=5000):
    w = []
    while x % 8 in (0, 7) and len(w) < cap:
        s = 1 if x % 8 == 7 else 0; w.append(s); x = (9 * x + s) // 8
    return w
def tm_blocks(w, n):
    L = 2 ** n; B0 = tm(L); B1 = [1 - c for c in B0]; best = None
    for p in range(L):
        j = p; seq = []
        while j + L <= len(w):
            blk = w[j:j + L]
            if blk == B0: seq.append(0)
            elif blk == B1: seq.append(1)
            else: break
            j += L
        cover = j - p
        if best is None or cover > best[0]: best = (cover, p, seq, len(w) - j)
    return best
out = []
def P(s): print(s); out.append(s)
P("| sigma | h (bits/step) | B (x < 2^B) | k0 = B/3 | nodes | max chain | model median of max | obs/exp at k0+1, k0+2, k0+3 | sum_{k>k0} obs/exp | Z median (k=10..max) | mean log2 Z |")
P("|---|---|---|---|---|---|---|---|---|---|---|")
summ = {}
for nm in names:
    try: d = json.load(open(f"{D}/search_{nm}.json"))
    except Exception: continue
    B = d["B"]; k0 = -(-B // 3); N = [int(v) for v in d["N"]]; cnt = d["cnt"]; K = d["K"]
    E = {k: N[k] * 2.0 ** (B - 3 * k) for k in range(k0 + 1, min(K, len(N) - 1) + 1)}
    md = d["maxdepth"]
    # model distribution of the max chain: P(max >= k) = 1 - exp(-E_k) (Poisson), median
    med = next((k for k in sorted(E) if E[k] < math.log(2)), None); med = (med - 1) if med else None
    ratios = [cnt[k] / E[k] for k in range(k0 + 1, k0 + 4) if E.get(k)]
    so = sum(cnt[k] for k in E if k <= md + 3); se = sum(E[k] for k in E if k <= md + 3)
    least = {int(k): int(v) for k, v in d["least"].items()}
    Z = [N[k] * least[k] / 8 ** k for k in range(10, md + 1) if k in least]
    lz = [math.log2(z) for z in Z]
    summ[nm] = dict(B=B, k0=k0, md=md, med=med, ratios=ratios, so=so, se=se, Z=Z)
    P(f"| {SIG[nm]} | {H[nm]} | {B} | {k0} | {d['nodes']:.2e} | {md} (k0+{md-k0}) | {med} | "
      f"{', '.join(f'{r:.4f}' for r in ratios)} | {so}/{se:.1f} = {so/se:.4f} | {st.median(Z):.3f} | {st.mean(lz):+.2f} |")
P("")
P("## per-depth detail beyond k0 (obs cnt / model E = N(k) 2^B / 8^k)")
for nm, s in summ.items():
    d = json.load(open(f"{D}/search_{nm}.json")); cnt = d["cnt"]; N = [int(v) for v in d["N"]]; B = d["B"]
    row = []
    for k in range(s["k0"] + 1, s["md"] + 3):
        e = N[k] * 2.0 ** (B - 3 * k) if k < len(N) else float("nan")
        row.append(f"{k}:{cnt[k]}/{e:.3g}")
    P(f"{nm}: " + "  ".join(row))
P("")
P("## record holders (deepest chains for 1 <= x < 2^B) and their words")
for nm, s in summ.items():
    d = json.load(open(f"{D}/search_{nm}.json"))
    for xs in d["deep"][:3]:
        x = int(xs); w = word(x)
        # chain length under the window = the DFS depth (word continues in D possibly beyond, but leaves L_sigma)
        md = d["maxdepth"]; ww = "".join(map(str, w[:md]))
        line = f"{nm}: x = {x} (log2 x = {math.log2(x):.2f}), window kept {md} steps, D-chain length {len(w)}; word[:{md}] = {ww}"
        if nm in ("r3", "r4", "r5", "g5") or nm.startswith("A"):
            n = {"r3": 3, "r4": 4, "r5": 5, "g5": 5}.get(nm) or int(nm[1:])
            cover, p, seq, rest = tm_blocks(w[:md], n)
            line += f"\n      TM-block decomposition (n={n}, block length {2**n}): transient prefix {p}, blocks {''.join(map(str, seq))} ({len(seq)} blocks), tail {rest}"
        P(line)
P("")
P("")
P("## hidden-constraint test (A_K and the full shift, where the branching is exact): given cnt[k] survivors at depth k >= k0,")
P("## cnt[k+1] ~ Bin(cnt[k], c_k/8), c_k = number of allowed next letters (2 at a block start, else 1); z = standardized residual")
for nm in [n for n in summ if n.startswith("A") or n == "full"]:
    d = json.load(open(f"{D}/search_{nm}.json")); cnt = d["cnt"]; s_ = summ[nm]
    Mb = 1 if nm == "full" else 2 ** int(nm[1:])
    zs = []
    for k in range(s_["k0"], s_["md"] + 1):
        c = 2 if k % Mb == 0 else 1; p_ = c / 8; n_ = cnt[k]
        if n_ == 0: break
        mu = n_ * p_; sd = math.sqrt(n_ * p_ * (1 - p_)); zs.append((k, cnt[k + 1], mu, (cnt[k + 1] - mu) / sd))
    chi2 = sum(z * z for _, _, _, z in zs)
    P(f"{nm}: " + "  ".join(f"{k}->{o}/{mu:.4g}(z={z:+.2f})" for k, o, mu, z in zs) + f"   chi2 = {chi2:.1f} on {len(zs)} dof")
P("")
P("## do integer chains in the TM-block language keep the window?  words of the A_K record holders and of the least x with")
P("## chain >= k (all k), run through the lower automaton F'_1600 of L_sigma at sigma = rho_K (accepted => word in L_sigma)")
from fractions import Fraction as Fr
from kneading import alpha_of
from lang import AC, patterns
def rho(K):
    z = Fr(8, 9); T = [bin(i).count("1") & 1 for i in range(2 ** K)]; Tb = [1 - c for c in T]; M = len(T)
    a = sum(Fr(c) * z ** k for k, c in enumerate(T)) / 9
    b = sum(Fr(c) * z ** k for k, c in enumerate(Tb)) / 9 / (1 - z ** M)
    return (a + z ** M * b) / 8
def run_len(ac, w):
    v = 0
    for i, c in enumerate(w):
        v = ac.go[v][c]
        if not ac.alive[v]: return i
    return len(w)
for nm in [n for n in summ if n.startswith("A") and int(n[1:]) >= 3]:
    K = int(nm[1:]); d = json.load(open(f"{D}/search_{nm}.json"))
    lo = AC(patterns(alpha_of(rho(K), 1605), 1600, lower=True))
    xs = [int(v) for v in d["deep"]] + [int(v) for v in d["least"].values()]
    res = []
    for x in xs:
        w = word(x, 1590)
        kA = 0   # A_K chain length of x: longest aligned prefix of tau^K words
        T = [bin(i).count("1") & 1 for i in range(2 ** K)]
        for i, c in enumerate(w):
            b = w[i - i % (2 ** K)] ^ T[0]
            if c != (T[i % (2 ** K)] ^ b): break
            kA = i + 1
        res.append((kA, run_len(lo, w[:kA])))
    ok = sum(1 for kA, kl in res if kl >= kA)
    P(f"{nm} (sigma = rho_{K} = {float(rho(K)):.13f}): {ok}/{len(res)} integer A_{K}-chains keep the window for their whole "
      f"A_{K} length (lengths up to {max(k for k, _ in res)})")
P("")
P("## sigma = 1/9 calibration: least x with L_phi(x) >= k vs ninebyeight q139.json (y = 2x - 5, T-depth 3k+1)")
try:
    q = json.load(open("/mnt/project-files/collatz/methods/ai/leads/ninebyeight/q139.json"))["minr"]
    d = json.load(open(f"{D}/search_full.json")); least = {int(k): int(v) for k, v in d["least"].items()}
    agree = [k for k in range(1, 46) if k in least and 3 * k + 1 < len(q) and q[3 * k + 1] > 0 and (q[3 * k + 1] + 5) // 2 == least[k]]
    dis = [k for k in range(1, 46) if k in least and 3 * k + 1 < len(q) and q[3 * k + 1] > 0 and (q[3 * k + 1] + 5) // 2 != least[k] and (q[3*k+1]+5)//2 < 2 ** d["B"]]
    P(f"agree for k in {agree[0]}..{agree[-1]} ({len(agree)} values); disagreements (with y-value < 2^B): {dis}")
except Exception as e:
    P(f"calibration failed: {e}")
open(f"{D}/analyze.txt", "w").write("\n".join(out) + "\n")
