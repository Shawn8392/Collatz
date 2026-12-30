"""Model placement of new M_3 points for one (m, K): iterate the rounds of rule_out; at each round's X0,
add model points M_3 = N + e3 at the 3-step lookups ceil(G[j-3]) in (lo, hi] that have no table point,
one at a time in j order, until the model verdict is 'sum' (or nothing is left to add)."""
import sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_m125 as md
v = md.v
m, K, e3 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
hi = int(sys.argv[4]) if len(sys.argv) > 4 else 10000
real = {}
for a in sys.argv[5:]:                       # known real values N:M
    n, mm = a.split(':'); real[int(n)] = int(mm)
md.setup()
v.M3TAB.update(real); v.M3N[:] = sorted(v.M3TAB)
added = {}
for it in range(40):
    how, out = md.x0_rounds(m, K)
    print(it, how, [(round(x / 2**64, 4), round(s, 4)) for x, s in out], flush=True)
    if how == 'sum':
        break
    new = 0
    for X0, s in out:
        G = v.chain(X0, m)
        todo = [(j, md.ceil64(G[j - 3])) for j in range(3, m)
                if 3490 < md.ceil64(G[j - 3]) <= hi and md.ceil64(G[j - 3]) not in v.M3TAB]
        if todo:
            j, N = todo[0]
            added[N] = (j, round(X0 / 2**64, 3))
            v.M3TAB[N] = N + e3; v.M3N[:] = sorted(v.M3TAB)
            new = 1
            break
    if not new:
        break
print('added', sorted(added.items()))
