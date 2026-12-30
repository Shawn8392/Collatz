"""Exact rule_out of K = q_43 at one m on given tables (to compare m = 126..128). usage: q43check.py m m3table"""
import sys, os
sys.path.insert(0, '/mnt/project-files/collatz/proof')
import verify_cycles3_fast as f
v = f.v
m, t3 = int(sys.argv[1]), sys.argv[2]
v.EXTRA = '/mnt/project-files/collatz/two_rise_extra_m125.json'
v.M3TABLE = '/mnt/project-files/collatz/' + t3
v.load_table(extra=True); v.load_m3()
K = 205632218873398596256
cv = [c for c in v.CONV if c[1] == K][0]
P = cv[0]
eta_lo = P - K * v.D_HI
assert eta_lo > 0
r = v.rule_out(m, K, eta_lo)
print(f"m={m} table={t3} points={len(v.M3N)} max={v.M3N[-1]} P={P} -> {r[0]} {float(r[1]) if r[0]=='sum' else float(r[1]/v.LO):.6f} rounds={r[2]}")
