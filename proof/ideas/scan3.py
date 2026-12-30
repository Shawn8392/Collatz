"""Fast scan of all candidates of one m with the verify_cycles3 chain (agent "m3-table"; exploration tool).

Does what verify_cycles3.main() does for one m (same candidates(), same chain(), same rule_out() for every
candidate not ruled out by the round-0 chain sum), but computes the round-0 values faster:
  * H = ceil(m / (eta_lo ln2_lo)) with exact integer arithmetic instead of Fractions;
  * X0 = bitlen(H^1024) << 54 from a float log2 of the top 64 bits of H, with the exact H**1024 whenever
    1024 log2 H lies within 1e-6 of an integer (so the value is exact);
  * chain(X0, m) and its sum memoized on X0.
Prints the checker's summary line for m plus the hardest candidates (largest round-0 sum/K).  It is NOT the
record: verify_cycles3.py is.  Its summary line is compared with the checker's logs (see REPORT_m3push.md).

usage: python3 scan3.py m [--m3] [--extra] [--top 20] [--dump FILE] [--stream]
       (--dump: JSON of the top candidates; --stream: candidates from a generator, for large m (memory);
        --qcut31: what-if ceiling() with QCUT = 10^31, for m >= 123 where the checker's ceiling() stops)"""
import json
import math
import sys
import time

ROOT = '/mnt/project-files/collatz/'
_argv = sys.argv
sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof')
import verify_cycles3 as v          # noqa: E402
sys.argv = _argv


def x0_of(H):
    """bitlen(H^1024) << (SC - 10), exactly."""
    b = H.bit_length()
    top = H >> (b - 64) if b > 64 else H
    t = 1024 * ((b - 64 if b > 64 else 0) + math.log2(top))
    fl = math.floor(t)
    if t - fl < 1e-6 or fl + 1 - t < 1e-6:
        return (H ** 1024).bit_length() << (v.SC - 10)
    return (fl + 1) << (v.SC - 10)


def candidates_iter(U, c):
    """verify_cycles3.candidates(U, c) as a generator (same enumeration, same filters and asserts; unsorted, and
    without the set(): the map (a, b) -> (K, P) is a bijection, so no candidate occurs twice). Used with --stream."""
    best = None
    for k in range(len(v.CONV) - 1):
        qk1, e1 = v.CONV[k + 1][1], max(abs(v.CONV[k + 1][2]), abs(v.CONV[k + 1][3]))
        work = (e1 * U + qk1 * c + 3) * (min(v.Fr(U, qk1), c / e1) + 3)
        if best is None or work < best[0]:
            best = (work, k)
    assert best[0] < 10**8
    k = best[1]
    pk, qk, ekl, ekh = v.CONV[k]
    pk1, qk1, e1l, e1h = v.CONV[k + 1]
    det = pk * qk1 - pk1 * qk
    vals = [(eta * qk1 - K * e) / det for eta in (v.Fr(0), c) for K in (1, U) for e in (e1l, e1h)]
    for a in range(min(vals).__floor__() - 1, max(vals).__ceil__() + 2):
        blo = -((a * qk - 1) // qk1)
        bhi = (U - 1 - a * qk) // qk1
        bs = [(t - a * ek) / e1 for t in (v.Fr(0), c) for ek in (ekl, ekh) for e1 in (e1l, e1h)]
        blo, bhi = max(blo, min(bs).__floor__() - 1), min(bhi, max(bs).__ceil__() + 1)
        for b in range(blo, bhi + 1):
            K, P = a * qk + b * qk1, a * pk + b * pk1
            if 1 <= K < U:
                eta_lo, eta_hi = P - K * v.D_HI, P - K * v.D_LO
                if eta_hi > 0 and eta_lo < c:
                    assert eta_lo > 0, (K, P)
                    yield (K, P, eta_lo)


def ceiling_q31(m):
    """WHAT-IF (not the checker): ceiling() with QCUT = 10^31 instead of 10^30 (Part 1 then holds for m <= 127).
    Same argument: e^73 > 2.5 10^31, so ln b' < 73 and max{log b' + 0.38, 10} < 73.38; ETA_MIN from the last
    convergent q_n <= 10^31 (q_n = 2.18e30, q_(n+1) = 3.53e31 > 10^31)."""
    Q = 10 ** 31
    assert v.Fr(11, 10) > v.LN2_HI + v.LN32_HI and v.LN2_LO > v.Fr(69, 100)
    assert v.Fr(2718281828, 10**9) ** 73 > v.Fr(25, 10) * Q
    l2inv = v.Fr(252, 10) * v.Fr(11, 10) * v.Fr(7338, 100) ** 2 / v.Fr(69, 100)
    rhs = (1 + v.log2_up(m) + l2inv) * v.GEOM[m]
    assert rhs < Q, m
    deriv = v.GEOM[m] * v.Fr(252, 10) * v.Fr(11, 10) * 2 * v.Fr(7338, 100) / (v.Fr(Q) * v.Fr(69, 100))
    assert deriv < 1
    n = max(i for i, cc in enumerate(v.CONV) if cc[1] <= Q)
    assert v.CONV[n + 1][1] > Q
    eta_min = min(abs(v.CONV[n][2]), abs(v.CONV[n][3]))
    hi = v.Fr(m) / (eta_min * v.LN2_LO)
    x0 = v.log2_up(-((-hi.numerator) // hi.denominator) + 1)
    U = x0 * v.GEOM[m]
    return -((-U.numerator) // U.denominator)


def main():
    m = int(sys.argv[1])
    if '--qcut31' in sys.argv:
        v.ceiling = ceiling_q31
        print("WHAT-IF: ceiling() with QCUT = 10^31 (not the checker's ceiling)", flush=True)
    top_n = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 20
    if '--extra' in sys.argv:
        v.load_table(extra=True)
    if '--m3' in sys.argv:
        v.load_m3()
    t0 = time.time()
    print(f"M(N) table: {len(v.MN)} grid points, N <= {v.MN[-1]}" +
          (f"; M_3(N) table: {len(v.M3N)} points, N = {v.M3N[0]}..{v.M3N[-1]}" if v.M3N else ""), flush=True)
    U = v.ceiling(m)
    c = v.Fr(m) / (v.LO * v.LN2_LO)
    cands = candidates_iter(U, c) if '--stream' in sys.argv else v.candidates(U, c)
    t1 = time.time()
    ncand = 0
    ln_n, ln_d = v.LN2_LO.numerator, v.LN2_LO.denominator
    memo = {}
    how, worst_sum, worst_n0, bad, again = {"sum": 0, "n0": 0}, v.Fr(0), v.Fr(0), [], 0
    hard, wf = [], 0.0
    for K, P, eta_lo in cands:
        ncand += 1
        en, ed = eta_lo.numerator, eta_lo.denominator
        num, den = m * ed * ln_d, en * ln_n                  # hi = m / (eta_lo ln2_lo) = num / den
        H = -((-num) // den)
        X0 = x0_of(H)
        if X0 not in memo:
            G = v.chain(X0, m)
            memo[X0] = sum(G)
        tot = memo[X0]
        ratio0 = tot / (K * v.ONE)
        hard.append((ratio0, K))
        if len(hard) > 4 * top_n:
            hard.sort(reverse=True)
            del hard[top_n:]
        if K * v.ONE >= tot:
            how["sum"] += 1
            if ratio0 >= wf * (1 - 1e-9):                    # exact comparison only near the running max
                worst_sum = max(worst_sum, v.Fr(tot, K * v.ONE))
                wf = float(worst_sum)
            continue
        r = v.rule_out(m, K, eta_lo)                          # the checker's own code from here on
        if r is None:
            bad.append(K)
            continue
        how[r[0]] += 1
        again += r[2] > 0
        if r[0] == "sum":
            worst_sum = max(worst_sum, r[1])
            wf = float(worst_sum)
        else:
            worst_n0 = max(worst_n0, r[1] / v.LO)
    print(f"m = {m:3d}: K < {float(U):.3e}, {ncand:6d} candidates: {how['sum']} by the chain sum "
          f"(largest sum/K {float(worst_sum):.3f}), {how['n0']} by the sharper least-member bound "
          f"(largest bound/2^71 {float(worst_n0):.3f}); {again} after lowering the bound for n_0"
          + (f"; NOT ruled out: {bad[:5]}" if bad else ""), flush=True)
    print(f"{'PASS' if not bad else 'FAIL'} (scan): m = {m} ({ncand} candidates; candidates() {t1 - t0:.0f} s, "
          f"total {time.time() - t0:.0f} s; {len(memo)} distinct X0)", flush=True)
    if bad:
        print(f"not ruled out ({len(bad)}): {bad}", flush=True)
    hard.sort(reverse=True)
    print(f"hardest {top_n} by round-0 sum/K:")
    out = []
    for ratio0, K in hard[:top_n]:
        P = -((-K * v.D_LO.numerator) // v.D_LO.denominator)
        eta_lo = P - K * v.D_HI
        en, ed = eta_lo.numerator, eta_lo.denominator
        H = -((-(m * ed * ln_d)) // (en * ln_n))
        x0 = x0_of(H) / 2 ** 64
        print(f"  K = {K}  x0 = {x0:.4f}  round-0 sum/K = {ratio0:.4f}", flush=True)
        out.append({"K": K, "x0": x0, "ratio0": ratio0})
    if '--dump' in sys.argv:
        with open(sys.argv[sys.argv.index('--dump') + 1], 'w') as f:
            json.dump({"m": m, "hardest": out, "not_ruled_out": bad}, f, indent=1)


if __name__ == '__main__':
    main()
