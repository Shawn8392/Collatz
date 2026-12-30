"""Fast driver for the cycle checker verify_cycles3.py: the same lemmas, the same candidates, the same chain and the
same rule-out, with a faster round 0, no candidate list in memory, and a ceiling that also covers m >= 123.

For each m, the candidates (K, P, eta_lo) of verify_cycles3.candidates(U, c) are produced by the same lattice loop,
as a generator (no list and no sort; (a, b) -> (K, P) is a bijection, so no candidate occurs twice).  Round 0 of
verify_cycles3.rule_out is evaluated with integers only:
  * H = ceil(m / (eta_lo ln2_lo)) by exact integer division (rule_out gets the same H from Fractions);
  * X0 = bitlen(H^1024) << 54 (rule_out's X0, i.e. log2_up with k = 10) from integer bounds
    lo 2^s <= H^1024 <= hi 2^s, obtained by ten squarings with floor / ceiling truncation to W bits;
    if bitlen(lo) + s != bitlen(hi) + s the exact H**1024 is used, so X0 is always exact;
  * sum(chain(X0, m)) is memoized on X0 (chain depends only on X0, m and the tables).
A candidate with K 2^64 >= that sum is ruled out by the chain sum (Lemma 8), as in round 0 of rule_out.  Every
other candidate is passed to verify_cycles3.rule_out unchanged.  The statistics are exact (integer cross-
multiplication), so each printed "m = ..." line is the line verify_cycles3.py prints with the same tables.

Ceiling.  Part 1 of verify_cycles3.ceiling (by (L), no m-cycle has K >= QCUT) uses QCUT = 10^30, which works for
m <= 122.  ceiling_q(m, e) is the same argument with QCUT = 10^e: L is the least integer with
2.718281828^L > 2.5 10^e, so ln b' < L for K <= 10^e and log2(1/Lambda) < 25.2 * 1.1 * (L + 0.38)^2 / 0.69 there;
the bound K < (1 + log2 m + that) GEOM[m] fails at K = 10^e and, its derivative being below 1, for all larger K.
Part 2 takes ETA_MIN from the last convergent q_n <= 10^e (best approximation, q_(n+1) > 10^e).  For e = 30
(L = 70) this is verify_cycles3.ceiling (asserted).  Each m uses the least e >= 30 for which Part 1 holds.

Usage:  python3 verify_cycles3_fast.py m_max [m_min] [--extra] [--m3] [--extratable=PATH] [--m3table=PATH] [--summary]
        (--extratable / --m3table: use these files instead of two_rise_extra.json / two_rise3_table.json)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_cycles3 as v  # noqa: E402

Fr = v.Fr
W = 192                             # working bits in x0_fast


def ceil_div(a, b):
    return -((-a) // b)


def x0_fast(H):
    """bitlen(H^1024) << (SC - 10) for an integer H >= 1, exactly (rule_out's X0)."""
    lo = hi = H
    s = 0
    for _ in range(10):             # invariant: lo 2^s <= H^(2^i) <= hi 2^s
        lo, hi, s = lo * lo, hi * hi, 2 * s
        t = hi.bit_length() - W
        if t > 0:
            lo, hi, s = lo >> t, -((-hi) >> t), s + t
    a = lo.bit_length() + s         # bitlen is nondecreasing and bitlen(y 2^s) = bitlen(y) + s for y >= 1
    if lo == 0 or a != hi.bit_length() + s:
        x0_fast.fallbacks += 1
        a = (H ** 1024).bit_length()
    return a << (v.SC - 10)


x0_fast.fallbacks = 0


def ceiling_q(m, e):
    """An integer U with K < U for every m-cycle, from Part 1 with QCUT = 10^e and Part 2; None if Part 1 fails."""
    Q = 10 ** e
    assert Fr(11, 10) > v.LN2_HI + v.LN32_HI and v.LN2_LO > Fr(69, 100)
    L = 1
    while not Fr(2718281828, 10**9) ** L > Fr(25, 10) * Q:      # e > 2.718281828, so ln(2.5 10^e) < L
        L += 1
    LL = L + Fr(38, 100)
    l2inv = Fr(252, 10) * Fr(11, 10) * LL ** 2 / Fr(69, 100)
    rhs = (1 + v.log2_up(m) + l2inv) * v.GEOM[m]
    if not rhs < Q:
        return None
    deriv = v.GEOM[m] * Fr(252, 10) * Fr(11, 10) * 2 * LL / (Fr(Q) * Fr(69, 100))
    assert deriv < 1
    n = max(i for i, cv in enumerate(v.CONV) if cv[1] <= Q)
    assert v.CONV[n + 1][1] > Q
    eta_min = min(abs(v.CONV[n][2]), abs(v.CONV[n][3]))      # eta(K) >= eta_min for 1 <= K < 10^e
    hi = Fr(m) / (eta_min * v.LN2_LO)
    x0 = v.log2_up(ceil_div(hi.numerator, hi.denominator) + 1)
    U = x0 * v.GEOM[m]
    return ceil_div(U.numerator, U.denominator)


def ceiling(m):
    for e in range(30, 40):
        U = ceiling_q(m, e)
        if U is not None:
            if e == 30:
                assert U == v.ceiling(m), m
            return U, e
    raise AssertionError(f"no ceiling for m = {m}")


def candidates_iter(U, c):
    """verify_cycles3.candidates(U, c) as a generator: the same loop, filters and asserts (the work cap is 10^10
    instead of 10^8; it only guards the running time), unsorted and without set()."""
    best = None
    for k in range(len(v.CONV) - 1):
        qk1, e1 = v.CONV[k + 1][1], max(abs(v.CONV[k + 1][2]), abs(v.CONV[k + 1][3]))
        work = (e1 * U + qk1 * c + 3) * (min(Fr(U, qk1), c / e1) + 3)
        if best is None or work < best[0]:
            best = (work, k)
    assert best[0] < 10**10
    k = best[1]
    pk, qk, ekl, ekh = v.CONV[k]
    pk1, qk1, e1l, e1h = v.CONV[k + 1]
    det = pk * qk1 - pk1 * qk
    vals = [(eta * qk1 - K * e) / det for eta in (Fr(0), c) for K in (1, U) for e in (e1l, e1h)]
    for a in range(min(vals).__floor__() - 1, max(vals).__ceil__() + 2):
        blo = -((a * qk - 1) // qk1)
        bhi = (U - 1 - a * qk) // qk1
        bs = [(t - a * ek) / e1 for t in (Fr(0), c) for ek in (ekl, ekh) for e1 in (e1l, e1h)]
        blo, bhi = max(blo, min(bs).__floor__() - 1), min(bhi, max(bs).__ceil__() + 1)
        for b in range(blo, bhi + 1):
            K, P = a * qk + b * qk1, a * pk + b * pk1
            if 1 <= K < U:
                eta_lo, eta_hi = P - K * v.D_HI, P - K * v.D_LO
                if eta_hi > 0 and eta_lo < c:
                    assert eta_lo > 0, (K, P)
                    yield K, P, eta_lo


def run_m(m, m_max):
    U, e = ceiling(m)
    c = Fr(m) / (v.LO * v.LN2_LO)                          # eta < m/(n_0 ln 2) <= c
    ln_n, ln_d = v.LN2_LO.numerator, v.LN2_LO.denominator
    memo = {}
    ncand, how, bad, again = 0, {"sum": 0, "n0": 0}, [], 0
    ws_n, ws_d = 0, 1                                      # largest sum/K = ws_n / ws_d
    worst_n0 = Fr(0)
    for K, P, eta_lo in candidates_iter(U, c):
        ncand += 1
        H = ceil_div(m * eta_lo.denominator * ln_d, eta_lo.numerator * ln_n)   # ceil(m / (eta_lo ln2_lo))
        X0 = x0_fast(H)
        tot = memo.get(X0)
        if tot is None:
            tot = memo[X0] = sum(v.chain(X0, m))
        if K * v.ONE >= tot:                               # round 0 of rule_out: ruled out by the chain sum
            how["sum"] += 1
            if tot * ws_d > ws_n * K * v.ONE:
                ws_n, ws_d = tot, K * v.ONE
            continue
        r = v.rule_out(m, K, eta_lo)                       # the checker's own code from here on
        if r is None:
            bad.append(K)
            continue
        how[r[0]] += 1
        again += r[2] > 0
        if r[0] == "sum":
            if r[1].numerator * ws_d > ws_n * r[1].denominator:
                ws_n, ws_d = r[1].numerator, r[1].denominator
        else:
            worst_n0 = max(worst_n0, r[1] / v.LO)
    bad.sort()
    worst_sum = Fr(ws_n, ws_d)
    if e != 30:
        print(f"m = {m:3d}: Part 1 of the ceiling with QCUT = 10^{e} (no m-cycle has K >= 10^{e})", flush=True)
    if ncand:
        print(f"m = {m:3d}: K < {float(U):.3e}, {ncand:6d} candidates: {how['sum']} by the chain sum "
              f"(largest sum/K {float(worst_sum):.3f}), {how['n0']} by the sharper least-member bound "
              f"(largest bound/2^71 {float(worst_n0):.3f}); {again} after lowering the bound for n_0"
              + (f"; NOT ruled out: {bad[:5]}" if bad else ""), flush=True)
    elif m in (1, m_max) or m % 20 == 0:
        print(f"m = {m:3d}: K < {float(U):.3e}, no candidates", flush=True)
    return {"m": m, "U": U, "qcut_exp": e, "candidates": ncand, "chain_sum": how["sum"],
            "smallest_member": how["n0"], "after_lowering": again, "max_sum_over_K": float(worst_sum),
            "max_bound_over_2^71": float(worst_n0), "not_ruled_out": bad, "distinct_X0": len(memo)}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    m_max = int(args[0]) if args else 105
    m_min = int(args[1]) if len(args) > 1 else 1
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if "extratable" in opts:
        v.EXTRA = os.path.abspath(opts["extratable"])
    if "m3table" in opts:
        v.M3TABLE = os.path.abspath(opts["m3table"])
    if "--extra" in sys.argv or "extratable" in opts:
        v.load_table(extra=True)
    if "--m3" in sys.argv or "m3table" in opts:
        v.load_m3()
    t0 = time.time()
    print(f"verify_cycles3_fast.py (fast driver for verify_cycles3.py); extra table: "
          f"{os.path.basename(v.EXTRA) if len(v.MN) > 1321 else 'none'}; M_3 table: "
          f"{os.path.basename(v.M3TABLE) if v.M3N else 'none'}")
    print(f"delta in [{float(v.D_LO):.17f}, {float(v.D_HI):.17f}] (width {float(v.D_HI - v.D_LO):.1e}); "
          f"{len(v.CONV)} convergents, q up to {float(v.CONV[-1][1]):.2e}; eta(K) >= {float(v.ETA_MIN):.4e} for K < 10^30")
    print(f"M(N) table: {len(v.MN)} grid points, N <= {v.MN[-1]}")
    if v.M3N:
        print(f"M_3(N) table: {len(v.M3N)} points, N = {v.M3N[0]}..{v.M3N[-1]}")
    summary = [run_m(m, m_max) for m in range(m_min, m_max + 1)]
    total = sum(s["candidates"] for s in summary)
    ok_all = not any(s["not_ruled_out"] for s in summary)
    print(f"{'PASS' if ok_all else 'FAIL'}: every m in [{m_min}, {m_max}] ruled out ({total} candidates; "
          f"{time.time() - t0:.0f} s; {x0_fast.fallbacks} exact H**1024 fallbacks)")
    if "--summary" in sys.argv:
        path = os.path.join(HERE, "..", "runs", f"verify_cycles3_fast_summary_m{m_min}-{m_max}.json")
        with open(path + ".tmp", "w") as f:
            json.dump(summary, f, indent=1)
        os.replace(path + ".tmp", path)
    return ok_all


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
