# m3_positivity.py  (agent "frontier", 24 Dec 2026)
# Question (dynamics.md M3, step (i), "positivity step"): can shadowing + bit budget show that a divergent orbit
# cannot shadow ONE expanding rational cycle for most of its time (i.e. that weak-* limits of its empirical
# measures have positive entropy)?
# Test word: W(eps) = c^{m_1} d c^{m_2} d ...,  c = 101 (the -5 cycle), d = 10000, where each c-run uses a fraction
# (1-eps) of the CURRENT bit budget: m_i = floor((1-eps) * l(t_i) / |c|), l(t) = l0 + sum_{s<t} g(w_s).
# The word is deterministic given (l0, eps): zero entropy.  We run the full Liouville test of liouville.py on it
# (all periods p <= P, all t) and report the fraction of time spent inside c-runs (-> 1 means the empirical measures
# converge to the cycle measure delta_c, a zero-entropy limit).  eps < 0 is the control: it over-spends the budget
# and must be caught.
import sys, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liouville import liouville_test, G1

def build(l0, eps, T, c=(1, 0, 1), d=(1, 0, 0, 0, 0)):
    w = []; l = float(l0); starts = []
    gc = sum(G1 if b else -1.0 for b in c); gd = sum(G1 if b else -1.0 for b in d)
    while len(w) < T:
        m = max(1, int(math.floor((1 - eps) * l / len(c))))
        starts.append((len(w), m, l))
        w.extend(list(c) * m); l += m * gc
        w.extend(d); l += gd
    return np.array(w[:T], dtype=np.int8), starts

if __name__ == "__main__":
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 60000
    print("prediction (frontier.md): for strictly increasing m_i the binding Liouville test is the 'two-run' alignment")
    print("  t = start of run i, p = |c^(m_(i+1)) d|:  needs r_i + r_(i+1) <~ l_i + 0.057 r_(i+1)  (r = 3m)  =>  passes iff eps >~ 1/2")
    for l0, epss in ((300, (0.5, 0.2, -0.05)), (2000, (0.4, 0.45, 0.55, 0.6, 0.7, 0.8))):
        for eps in epss:
            w, starts = build(l0, eps, T)
            g = np.where(w == 1, G1, -1.0); lT = l0 + g.sum()
            ms = [m for _, m, _ in starts]; dm = min(np.diff(ms)) if len(ms) > 1 else 0
            two = max(3 * ms[i] + 3 * ms[i + 1] - starts[i][2] for i in range(len(ms) - 2))
            inrun = sum(min(m * 3, T - s) for s, m, _ in starts) / T
            P = int(min(T // 2, (1 - min(eps, 0)) * lT + 40))
            nv, v = liouville_test(w, l0, P)
            print(f"l0={l0} eps={eps:+.2f}: T={T}, l_T={lT:.0f} bits, blocks={len(ms)}, min(m_(i+1)-m_i)={dm}, "
                  f"max_i(r_i+r_(i+1)-l_i)={two:+.0f}, time inside c-runs={inrun:.4f}; "
                  f"Liouville test, all t, p<={P}: {nv} violations {v[:2]}", flush=True)
