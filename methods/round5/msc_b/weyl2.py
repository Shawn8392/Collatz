# O1 kill test: Weyl sequences for the Koopman operator U g = g o T on l^2(N, n^{-s}).
# A divergent grand orbit E would give exact eigenfunctions g = lam^h (h(Tn) = h(n)+1) for all lam in an open
# annulus A; the semi-Fredholm nullity argument needs A outside sigma_ess.  Here: approximate eigenvectors
# g = lam^h on a finite segment n_0..n_L plus its backward trees to depth D;
#   r = ||(U - lam) g|| / ||g||  (end error at n_L, boundary error at depth D+1).  r -> 0  =>  lam in sigma_ess.
import sys, math, random
def mk(q, c, S=None):
    def T(n): return n//2 if n % 2 == 0 else (q*n + c)//2
    def adm(n): return S is None or (n % 16) not in S
    def pre(m):
        out = [2*m]
        if (2*m - c) % q == 0:
            p = (2*m - c)//q
            if p > 0 and p % 2 == 1: out.append(p)
        return [p for p in out if adm(p)]
    return T, pre, adm
def weyl(T, pre, adm, n0, L, D, s, lam_abs):
    seg = [n0]
    for _ in range(L): seg.append(T(seg[-1]))
    assert all(adm(x) for x in seg)
    segset = set(seg)
    ls = math.log(n0); l2 = 2*math.log(lam_abs)
    w = lambda n, h: math.exp(l2*h - s*(math.log(n) - ls))
    norm = 0.0; bnd = 0.0; nodes = 0
    for k, m in enumerate(seg):
        norm += w(m, k); nodes += 1
        level = [p for p in pre(m) if p not in segset]
        for d in range(1, D+2):
            if d == D+1:
                bnd += sum(w(p, k-d+1) for p in level)   # (U-lam)g(p) = g(Tp), |g(Tp)| = lam^{h(parent)}
                break
            norm += sum(w(p, k-d) for p in level); nodes += len(level)
            nxt = []
            for p in level: nxt.extend(pre(p))
            level = nxt
    end = w(seg[-1], L+1)          # (U-lam)g(n_L) = -lam * lam^L
    return math.sqrt((end + bnd)/norm), math.sqrt(end/norm), math.sqrt(bnd/norm), nodes

import sys
out = []
def P(*a):
    line = ' '.join(str(x) for x in a); print(line, flush=True); out.append(line)
P('# weyl2: deeper backward trees, short segment (L=20), s=1.4878; |lam| in the would-be annulus A (sqrt(lambda_3)=0.983)')
for name, sys_, n0 in (('3n+1', mk(3, 1), 2**64 - 1), ('3n-1', mk(3, -1), 2**64 + 1), ('CONTROL P({1,7,9})', mk(3, 1, {1, 7, 9}), 2**64 - 1)):
    T, pre, adm = sys_
    for lam_abs in (0.99, 1.0):
        for D in (20, 26, 30):
            r, re, rb, nodes = weyl(T, pre, adm, n0, 20, D, 1.4878, lam_abs)
            P('%s |lam|=%.2f L=20 D=%d r=%.4f (end %.1e, boundary %.4f) nodes=%d' % (name, lam_abs, D, r, re, rb, nodes))
open(sys.argv[1], 'w').write('\n'.join(out) + '\n')
