"""review_fast: per-candidate check of the fast round 0 of verify_cycles3_fast.run_m, and of its "m = ..." line.

usage: python3 -I -B review_fast_round0.py m N_first N_slices [extra.json|-] [m3.json|-] [--all]
For the sample (the first N_first candidates of candidates_iter, plus every candidate of N_slices random values of the
lattice coordinate a, plus K = q_43 when it is a candidate), run_m is run on exactly that sample with x0_fast,
verify_cycles3.chain and verify_cycles3.rule_out instrumented.  For every candidate, independently:
  H = ceil(Fraction(m) / (eta_lo * LN2_LO)) (math.ceil), X0 = bitlen(H**1024) << 54, tot = sum(chain(X0, m)),
  round 0 rules it out iff K 2^64 >= tot;
and verify_cycles3.rule_out itself must return ('sum', Fraction(tot, K 2^64), 0) exactly for those.  The reference
"m = ..." line is computed as verify_cycles3.main does (rule_out on every candidate of the sample, sorted).
Each sampled candidate is re-certified with a separate 130-digit Decimal value of log2 3.
--all: the sample is the whole candidate set (verify_cycles3.candidates(U, c), the checker's own list)."""
import contextlib
import io
import math
import random
import sys
import time
from decimal import Decimal as D, getcontext
sys.path.insert(0, "/mnt/project-files/collatz/proof/")
import verify_cycles3_fast as f
v = f.v
Fr = v.Fr
ROOT = "/mnt/project-files/collatz/"
t0 = time.time()
args = [a for a in sys.argv[1:] if not a.startswith("--")]
m, n_first, n_slices = int(args[0]), int(args[1]), int(args[2])
extra = args[3] if len(args) > 3 else "-"
m3 = args[4] if len(args) > 4 else "-"
if extra != "-":
    v.EXTRA = ROOT + extra
    v.load_table(extra=True)
if m3 != "-":
    v.M3TABLE = ROOT + m3
    v.load_m3()
print(f"m = {m}: extra {extra}, m3 {m3}; M points {len(v.MN)}, M_3 points {len(v.M3N)}", flush=True)
getcontext().prec = 130
DEL = D(3).ln() / D(2).ln()

U, e = f.ceiling(m)
c = Fr(m) / (v.LO * v.LN2_LO)


def slices(U, c, a_values):
    """the generator's inner loop for the given values of a (same k, same filters)"""
    best = None
    for k in range(len(v.CONV) - 1):
        qk1, e1 = v.CONV[k + 1][1], max(abs(v.CONV[k + 1][2]), abs(v.CONV[k + 1][3]))
        work = (e1 * U + qk1 * c + 3) * (min(Fr(U, qk1), c / e1) + 3)
        if best is None or work < best[0]:
            best = (work, k)
    k = best[1]
    pk, qk, ekl, ekh = v.CONV[k]
    pk1, qk1, e1l, e1h = v.CONV[k + 1]
    det = pk * qk1 - pk1 * qk
    vals = [(eta * qk1 - K * e) / det for eta in (Fr(0), c) for K in (1, U) for e in (e1l, e1h)]
    arange = (min(vals).__floor__() - 1, max(vals).__ceil__() + 2)
    if a_values is None:
        return arange
    out = []
    for a in a_values:
        blo = max(-((a * qk - 1) // qk1), min((t - a * ek) / e1 for t in (Fr(0), c) for ek in (ekl, ekh) for e1 in (e1l, e1h)).__floor__() - 1)
        bhi = min((U - 1 - a * qk) // qk1, max((t - a * ek) / e1 for t in (Fr(0), c) for ek in (ekl, ekh) for e1 in (e1l, e1h)).__ceil__() + 1)
        for b in range(blo, bhi + 1):
            K, P = a * qk + b * qk1, a * pk + b * pk1
            if 1 <= K < U and P - K * v.D_LO > 0 and P - K * v.D_HI < c:
                out.append((K, P, P - K * v.D_HI))
    return out


if "--all" in sys.argv:
    sample = v.candidates(U, c)
    gen = list(f.candidates_iter(U, c))
    assert len(gen) == len(set(gen)) and sorted(gen) == sample, "candidates_iter != candidates"
    print(f"  candidates_iter == verify_cycles3.candidates ({len(sample)} candidates)", flush=True)
    sample = gen
else:
    it = f.candidates_iter(U, c)
    sample = [next(it) for _ in range(n_first)]
    a0, a1 = slices(U, c, None)
    rng = random.Random(1000 + m)
    avals = sorted(rng.sample(range(a0, a1), n_slices))
    extra_c = slices(U, c, avals)
    q43 = v.CONV[43]
    have = {t[0] for t in sample}
    extra_c += [t for t in slices(U, c, [0]) if t[0] == q43[1]]
    sample += [t for t in extra_c if t[0] not in have]
    print(f"  U = {U:.4e} (QCUT 10^{e}), a in [{a0}, {a1}); sample: first {n_first} of the generator + "
          f"{len(sample) - n_first} from a = {avals} (+ q43 if a candidate)", flush=True)
Ks = [t[0] for t in sample]
assert len(set(Ks)) == len(Ks)
# re-certify every sampled candidate with the Decimal delta
cdec = D(c.numerator) / D(c.denominator)
for K, P, eta_lo in sample:
    eta = P - K * DEL
    assert 1 <= K < U and 0 < eta < cdec and P == math.ceil(K * DEL), K
    assert eta_lo <= Fr(str(eta)) * (1 + Fr(1, 10**50)) and abs(float(eta_lo) / float(eta) - 1) < 1e-12

# instrumented run_m
rec_x0, rec_chain, rec_ro = [], {}, []
orig_x0, orig_chain, orig_ro = f.x0_fast, v.chain, v.rule_out


def x0_spy(H):
    X = orig_x0(H)
    rec_x0.append((H, X))
    return X


def chain_spy(X0, mm):
    G = orig_chain(X0, mm)
    rec_chain.setdefault(X0, []).append(sum(G))
    return G


def ro_spy(mm, K, eta_lo):
    rec_ro.append(K)
    return orig_ro(mm, K, eta_lo)


f.x0_fast, v.chain, v.rule_out, f.candidates_iter = x0_spy, chain_spy, ro_spy, (lambda U_, c_: iter(sample))
buf = io.StringIO()
t1 = time.time()
with contextlib.redirect_stdout(buf):
    res = f.run_m(m, m)
t_fast = time.time() - t1
f.x0_fast, v.chain, v.rule_out = orig_x0, orig_chain, orig_ro
fast_line = [ln for ln in buf.getvalue().splitlines() if "candidates" in ln]
assert len(rec_x0) == len(sample)
ro_set = set(rec_ro)

# independent round 0, and rule_out itself
n_fail, n_mis, t1 = 0, 0, time.time()
for (K, P, eta_lo), (Hf, Xf) in zip(sample, rec_x0):
    H = math.ceil(Fr(m) / (eta_lo * v.LN2_LO))
    X0 = (H ** 1024).bit_length() << (v.SC - 10)
    tot = sum(orig_chain(X0, m))
    ok0 = K * (1 << 64) >= tot
    assert H == Hf and X0 == Xf, (K, H, Hf, X0, Xf)
    assert set(rec_chain[Xf]) == {tot}, K                      # the memoized sum is this sum
    assert ok0 == (K not in ro_set), K
    n_fail += not ok0
t_dir = time.time() - t1
# reference line as in verify_cycles3.main, rule_out on every candidate (sorted)
how, worst_sum, worst_n0, bad, again = {"sum": 0, "n0": 0}, Fr(0), Fr(0), [], 0
t1 = time.time()
for K, P, eta_lo in sorted(sample):
    r = v.rule_out(m, K, eta_lo)
    if K not in ro_set:                                          # fast round 0 ruled it out: rule_out must agree exactly
        H = math.ceil(Fr(m) / (eta_lo * v.LN2_LO))
        tot = sum(orig_chain((H ** 1024).bit_length() << 54, m))
        assert r == ("sum", Fr(tot, K << 64), 0), (K, r)
    else:
        assert r is None or r[0] == "n0" or r[2] > 0, (K, r)
    if r is None:
        bad.append(K)
        continue
    how[r[0]] += 1
    again += r[2] > 0
    if r[0] == "sum":
        worst_sum = max(worst_sum, r[1])
    else:
        worst_n0 = max(worst_n0, r[1] / v.LO)
t_ref = time.time() - t1
ref_line = (f"m = {m:3d}: K < {float(U):.3e}, {len(sample):6d} candidates: {how['sum']} by the chain sum "
            f"(largest sum/K {float(worst_sum):.3f}), {how['n0']} by the sharper least-member bound "
            f"(largest bound/2^71 {float(worst_n0):.3f}); {again} after lowering the bound for n_0"
            + (f"; NOT ruled out: {bad[:5]}" if bad else ""))
print(f"  {len(sample)} candidates: H, X0 and the memoized chain sum equal the direct values for all; round 0 fails "
      f"for {n_fail} (exactly the K passed to rule_out: {len(ro_set)}); {len(res and rec_chain)} distinct X0", flush=True)
print("  fast: " + fast_line[0])
print("  ref : " + ref_line)
assert fast_line == [ref_line]
assert res["max_sum_over_K"] == float(worst_sum) and res["max_bound_over_2^71"] == float(worst_n0) and res["not_ruled_out"] == bad
q = v.CONV[43][1]
if q in Ks:
    print(f"  q43 in the sample: fast round 0 {'fails' if q in ro_set else 'rules it out'}; rule_out -> "
          f"{v.rule_out(m, q, [t for t in sample if t[0] == q][0][2])}")
print(f"  PASS ({time.time() - t0:.0f} s: fast run_m {t_fast:.1f} s, direct round 0 {t_dir:.1f} s, reference {t_ref:.1f} s)")
