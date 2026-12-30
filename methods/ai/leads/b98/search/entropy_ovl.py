# entropy_ovl.py (agent b98search): h(sigma) in BOTH regimes (deterministic sigma <= 1/16, overlap sigma > 1/16) via
# Ulam's method for the constant-slope open system u -> 9u/8 - s on [0,8], s = 0 allowed on [0,a], s = 1 on [8-a,8],
# a = 64 sigma (both allowed on [8-a,a] when a > 4).  For constant slope beta = 9/8:
#   h = log2(9/8) + log2 lambda,  lambda = leading eigenvalue of the (multiplicity-counting) transfer operator
# (escape-rate formula; lambda = 1 at sigma = 1/16, lambda = 16/9 at sigma = 1/9).  Ulam matrix on G cells:
#   P[i,j] = sum_s |{u in cell_i cap C_s : 9u/8 - s in cell_j}| / |cell|.
# [pre] for the formula in the overlap regime; CALIBRATED below against the exact kneading-automaton values.
import sys, math, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigs
def h_ulam(sig, G):
    a = 64.0 * sig; eps = 8.0 / G; i = np.arange(G, dtype=np.float64)
    lo = i * eps; hi = (i + 1) * eps
    rows = []; cols = []; vals = []
    for s in (0, 1):
        if s == 0: l = lo; r = np.minimum(hi, a)
        else: l = np.maximum(lo, 8 - a); r = hi
        idx = np.nonzero(r > l)[0]; l = l[idx]; r = r[idx]
        L = 9 * l / 8 - s; R = 9 * r / 8 - s
        j0 = np.clip(np.floor(L / eps).astype(np.int64), 0, G - 1)
        for d in range(4):
            jj = j0 + d
            ov = np.minimum(R, (jj + 1) * eps) - np.maximum(L, jj * eps)
            ok = (ov > 0) & (jj < G)
            rows.append(idx[ok]); cols.append(jj[ok]); vals.append(ov[ok] / (9 / 8) / eps)
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(G, G))
    v = eigs(A.T.tocsr(), k=1, which="LR", return_eigenvectors=False, tol=1e-12, maxiter=500000)
    lam = max(abs(x) for x in v)
    return math.log2(9 / 8) + math.log2(lam)
if __name__ == "__main__":
    out = []
    def P(s): print(s, flush=True); out.append(s)
    mode = sys.argv[1] if len(sys.argv) > 1 else "calib"
    cstar = 0.0624692535712157
    if mode == "calib":
        calib = [("sigma_3", 0.06247801508202581, 0.125), ("1/16", 0.0625, math.log2(9 / 8)), ("c*+3e-6", cstar + 3e-6, 0.08678024),
                 ("0.06249", 0.06249, 0.15325203), ("sigma_4", 0.062469520764038, 0.0625)]
        P("## Ulam calibration (exact value from the kneading automaton, entropy_grid.txt)")
        for G in (2 ** 14, 2 ** 16, 2 ** 18):
            for nm, sg, ex in calib:
                t = time.time(); h = h_ulam(sg, G)
                P(f"G=2^{int(math.log2(G))}: {nm:8s} sigma={sg:.12f}: Ulam h = {h:.6f}  exact {ex:.6f}  diff {h-ex:+.2e}  ({time.time()-t:.1f}s)")
        open("/mnt/project-files/collatz/methods/ai/leads/b98/search/entropy_ovl_calib.txt", "w").write("\n".join(out) + "\n")
    if mode == "grid":
        s2, s1 = 0.06260715092842239, 0.06463326071169208
        pts = [("1/16", 0.0625)] + [(f"{x:.6f}", x) for x in (0.062505, 0.06251, 0.06252, 0.06253, 0.06254, 0.06255, 0.06256,
               0.06257, 0.06258, 0.06259, 0.0626)] + [("sigma_2", s2), ("0.06261", 0.06261), ("0.0627", 0.0627), ("0.063", 0.063),
               ("sigma_1", s1), ("0.07", 0.07), ("0.08", 0.08), ("1/9", 1 / 9)]
        P("## h(sigma) by Ulam's method, G = 2^17 and 2^18 (calibrated error <= 4e-4 bits in the deterministic regime)")
        P("| sigma | a = 64 sigma | h (G=2^17) | h (G=2^18) | note |")
        P("|---|---|---|---|---|")
        for nm, sg in pts:
            h1 = h_ulam(sg, 2 ** 17); h2 = h_ulam(sg, 2 ** 18)
            note = {"sigma_2": "tau^2 full shift inside: h >= 1/4", "sigma_1": "tau^1 full shift inside: h >= 1/2",
                    "1/9": "full shift: h = 1", "1/16": "exact log2(9/8) = 0.169925"}.get(nm, "")
            P(f"| {nm} ({sg:.10f}) | {64*sg:.6f} | {h1:.5f} | {h2:.5f} | {note} |")
        open("/mnt/project-files/collatz/methods/ai/leads/b98/search/entropy_ovl.txt", "w").write("\n".join(out) + "\n")
