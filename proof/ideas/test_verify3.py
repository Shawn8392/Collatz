"""Tests for proof/verify_cycles3.py --m3 (agent "m3-table").

Compares, for K = q43 and the given m, verify_cycles3's chain(), tail_sum() and rule_out() with chain_multi.py
(the prototype of REPORT.md section 1) on the same tables: M_2 = two_rise_table.json + two_rise_extra.json,
M_3 = two_rise3_table.json.  chain_multi is called with tabs {2: M_2, 3: M_3} and no joint pairs (plain form).
usage: python3 test_verify3.py [m1 m2]     (default 111..124)"""
import sys
from fractions import Fraction as Fr

ROOT = '/mnt/project-files/collatz/'
_argv = sys.argv
sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof')
sys.path.insert(0, ROOT + 'proof/ideas')
import verify_cycles3 as v3          # noqa: E402
import chain_multi as cm             # noqa: E402
sys.argv = _argv

v3.load_table(extra=True)
v3.load_m3()
m2 = cm.load_m2(extra_path=ROOT + 'two_rise_extra.json')
assert m2[0] == v3.MN and m2[1] == v3.MTAB
m3 = (list(v3.M3N), dict(v3.M3TAB))
tabs = {2: m2, 3: m3}
Q = cm.Q43
args = [int(a) for a in sys.argv[1:]]
m1, m2_ = (args + [111, 124])[:2] if len(args) >= 2 else (111, 124)
print(f"M_2: {len(v3.MN)} points, N <= {v3.MN[-1]}; M_3: {len(v3.M3N)} points, N = {v3.M3N[0]}..{v3.M3N[-1]}")
eta = cm.eta_lo_of(Q)
U_ok = True
for m in range(m1, m2_ + 1):
    # 1. chains from the round-0 x0 and from a few lower x0 (the Lemma 9 rounds go down to ~73)
    lam = eta * v3.LN2_LO
    hi = Fr(m) / lam
    H = -((-hi.numerator) // hi.denominator)
    X0s = [(H ** 1024).bit_length() << (v3.SC - 10)] + [x << 64 for x in (72, 73, 74, 75, 78)]
    for X0 in X0s:
        a, b = v3.chain(X0, m), cm.chain(X0, m, tabs)
        assert a == b, (m, X0)
        for J in range(1, m, 7):
            for y in (0, 71 << 64, a[J], a[J] + (5 << 64)):
                assert v3.tail_sum(y, J, m, a) == cm.tail_sum(y, J, m, a, tabs), (m, X0, J, y)
    # 2. the verdicts
    r3 = v3.rule_out(m, Q, eta)
    rc = cm.rule_out(m, Q, tabs)
    same = (r3 is None and rc[0].startswith('none')) or (r3 is not None and r3[0] == rc[0] and r3[2] == len(rc[2]) - 1
                                                         and (r3[0] != 'sum' or float(r3[1]) == rc[1]))
    U_ok &= same
    hist = ' -> '.join(f"{h['sumK']:.4f}" for h in rc[2])
    print(f"m = {m}: verify_cycles3 {('not ruled out' if r3 is None else (r3[0], float(r3[1]), r3[2]))}; "
          f"chain_multi {rc[0]} {rc[1]} (sum/K by round: {hist}) {'AGREE' if same else 'DISAGREE'}", flush=True)
print("chains and tail sums identical; verdicts " + ("all agree" if U_ok else "DISAGREE"))
sys.exit(0 if U_ok else 1)
