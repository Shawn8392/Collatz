# control_truth.py (agent "sweep"): why every control statement is TRUE, in checkable form.
# Statement: every T-orbit of n >= 1 reaches 1 or enters S mod 2^k.  A counterexample orbit has an infinite parity
# sequence avoiding F = {Tpar(r,k): r in S}; it eventually stays in one SCC of the de Bruijn graph of X_F.
#  (i)  SCC whose cycles all have negative mean log-growth (gmax < 0): the orbit eventually drops below a small
#       bound, and Collatz is verified there (Barina, 2^71) -> it reaches 1.
#  (ii) SCC that is a single cycle u (zero entropy): the parity sequence is eventually u^inf, so the orbit eventually
#       equals the rational 2-adic point r_u = c_u/(2^p - 3^a) of u.  If r_u < 0 or r_u is not a positive integer,
#       no positive integer does this; if r_u in {1,2} it is the trivial cycle (reaches 1).
#  (iii) SCC with positive entropy AND an expanding cycle: excluded (this is exactly h+ > 0).
# The script checks that every SCC of every control is of type (i) or (ii) and prints r_u for the type-(ii) cycles.
import sys, json, itertools
from fractions import Fraction
sys.path.insert(0, '/mnt/project-files/collatz/methods/deep/frontier')
sys.path.insert(0, '/mnt/project-files/collatz/methods/ai/sweep')
import hplus as H
from make_jobs import FAMILY

def scc_list(F, k):
    n, E = H.graph(F, k)
    comp, c = H.sccs(n, E)
    states = list(itertools.product((0, 1), repeat=k - 1))
    out = []
    for ci in range(c):
        nodes = [i for i in range(n) if comp[i] == ci]
        Ein = [(u, v, b) for u, v, b in E if comp[u] == ci and comp[v] == ci]
        if Ein:
            out.append((nodes, Ein, states))
    return out, H.analyse(n, E)

def cycle_word(nodes, Ein):
    # single cycle: follow edges
    succ = {u: (v, b) for u, v, b in Ein}
    start = nodes[0]; w = []; u = start
    while True:
        v, b = succ[u]; w.append(b); u = v
        if u == start: break
    return w

def r_of(word):
    # T^p(x) = (3^a x + c)/2^p along the parity word; fixed point r = c/(2^p - 3^a)
    A, C, P = 1, Fraction(0), 1   # x -> (A x + C)/P
    num_a, cst, den = Fraction(1), Fraction(0), 1
    a_mul, c_add = Fraction(1), Fraction(0)   # map x -> a_mul*x + c_add
    for b in word:
        if b: a_mul, c_add = a_mul * Fraction(3, 2), c_add * Fraction(3, 2) + Fraction(1, 2)
        else: a_mul, c_add = a_mul / 2, c_add / 2
    return c_add / (1 - a_mul)

if __name__ == '__main__':
    allok = True
    for sid, k, S, role, note in FAMILY:
        if role != 'control': continue
        F = set(H.Tpar(r, k) for r in S)
        sc, res = scc_list(F, k)
        desc = []; ok = True
        for (nodes, Ein, states), (size, h, gmax, hp) in zip(sc, [r for r in res]):
            if gmax < 0:
                desc.append('shrinking SCC(%d states, h=%.3f, gmax=%.3f)' % (size, h, gmax))
            elif len(Ein) == len(nodes):
                w = cycle_word(nodes, Ein); r = r_of(w)
                tag = 'trivial cycle' if r in (1, 2) else ('r<0' if r < 0 else 'r>0 NOT HANDLED')
                if tag == 'r>0 NOT HANDLED' and r.denominator == 1: ok = False
                desc.append('single cycle %s r_u=%s (%s)' % (''.join(map(str, w)), r, tag))
            else:
                ok = False; desc.append('POSITIVE-ENTROPY GROWING SCC')
        allok &= ok
        print('%-14s %s  %s' % (sid, 'TRUE' if ok else 'CHECK', '; '.join(desc)))
    print('all controls verified true by the SCC argument:', allok)
