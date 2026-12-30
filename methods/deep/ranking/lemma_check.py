# Numerical test of the "Missing Lemma" (polynomial regime) on PERMUTATION automata, where block statistics do not
# obviously suffice.  pi_a = period block of the binary expansion of c/3^a:  d_i = [ (c*2^i mod 3^a) > 3^a/2 ],
# period P = 2*3^(a-1) (2 is a primitive root mod 3^a).
# (1) A_{m,j}: state = (#ones read so far) mod m; f counts the ZEROS read in state j  (non-local statistic; the
#     holonomy of pi_a is +3^(a-1) mod m, trivial for m = 3, 9 and a large).  Average slope S = 1/(2m).
# (2) random permutation automata (sigma_0, sigma_1 on m states, transitive group): f counts reading letter 0 in state 0.
#     Average slope on uniform random input S = 1/(2m).
# The lemma predicts slope(pi_a^infty)/S -> 1 as a grows.  (A first version counted ONES in state j, which is trivially
# exact -- the k-th one is always read in state k mod m -- and was discarded.)
import random, math
def digits(c, a):
    q = 3 ** a; r = c % q; P = 2 * 3 ** (a - 1); out = []
    for _ in range(P):
        out.append(1 if 2 * r > q else 0); r = (2 * r) % q
    return out
def slope_perm(d, s0, s1, m, count_state=0, count_letter=0):
    # run along d^infty from state 0 until the state at period boundaries repeats; return slope of the count
    seen = {}; s = 0; total = 0; steps = 0; per = 0
    while s not in seen:
        seen[s] = (total, steps)
        for x in d:
            if x == count_letter and s == count_state: total += 1
            s = (s1 if x else s0)[s]
        steps += len(d)
    t0, st0 = seen[s]
    return (total - t0) / (steps - st0)
def transitive(s0, s1, m):
    reach = {0}; stack = [0]
    while stack:
        u = stack.pop()
        for v in (s0[u], s1[u]):
            if v not in reach: reach.add(v); stack.append(v)
    return len(reach) == m
random.seed(1)
autos = []
for m in (2, 3, 4, 5, 6):
    while True:
        s0 = list(range(m)); s1 = list(range(m)); random.shuffle(s0); random.shuffle(s1)
        if transitive(s0, s1, m): break
    autos.append((m, s0, s1))
print('slope / S along pi_a^infinity  (1.0000 = lemma holds exactly)')
print('a   P       | zeros-in-state-0 of ones-count mod m: m=2 3 4 6 9      | random permutation automata m=2..6')
for a in range(2, 13):
    for c in (1, 2):
        d = digits(c, a); P = len(d); row1 = []
        for m in (2, 3, 4, 6, 9):
            s1 = [(i + 1) % m for i in range(m)]; s0 = list(range(m))
            row1.append(slope_perm(d, s0, s1, m, 0, 0) * 2 * m)
        row2 = [slope_perm(d, s0, s1, m, 0, 0) * 2 * m for (m, s0, s1) in autos]
        print('%-3d %-7d | %s | %s  (c=%d)' % (a, P, ' '.join('%.4f' % t for t in row1), ' '.join('%.4f' % t for t in row2), c))
print('random automata used:', autos)
