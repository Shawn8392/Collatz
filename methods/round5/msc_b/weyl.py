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
out = []
def P(*a):
    line = ' '.join(str(x) for x in a); print(line, flush=True); out.append(line)
lam3 = lambda s: 2**-s*(1+3**(s-1)); lam5 = lambda s: 2**-s*(1+5**(s-1))
P('# averaged one-step predecessor weight lambda_q(s) = E[(Tn/n)^(s-1)] = 2^-s (1 + q^(s-1))')
for s in (0.5, 0.8266, 1.0, 1.4878, 2.0, 2.5):
    P('s=%.4f  lambda_3=%.4f  lambda_5=%.4f' % (s, lam3(s), lam5(s)))
K = 64
cases = [
  ('3n+1, growing segment n0=2^64-1', mk(3, 1), 2**K - 1, 1.4878),
  ('3n-1 (negative side), n0=2^64+1', mk(3, -1), 2**K + 1, 1.4878),
  ('CONTROL P({1,7,9}) mod 16 (killed system), n0=2^64-1', mk(3, 1, {1, 7, 9}), 2**K - 1, 1.4878),
  ('MUST FAIL 5n+1, n0=2^64+7 (typical, grows)', mk(5, 1), 2**K + 7, 0.8266),
]
random.seed(5)
for name, (T, pre, adm), n0, s in cases:
    P('##', name, ' s=%.4f' % s)
    for lam_abs in (1.0, 1.2):
        for L, D in ((10, 6), (30, 12), (59, 18), (59, 24)):
            if name.startswith('MUST'):
                L = min(L, 59)
            r, re, rb, nodes = weyl(T, pre, adm, n0, L, D, s, lam_abs)
            P('|lam|=%.2f L=%d D=%d  r=%.4f  (end %.2e, boundary %.4f)  nodes=%d' % (lam_abs, L, D, r, re, rb, nodes))
# typical (shrinking) segment for 3n+1: Weyl construction fails at |lam|=1 (forward weights grow)
T, pre, adm = mk(3, 1)
n0 = random.getrandbits(64) | (1 << 63)
seg = [n0]
for _ in range(59): seg.append(T(seg[-1]))
P('## 3n+1, typical segment n0=%d (log2 n_59/n_0 = %.1f)' % (n0, math.log2(seg[-1]/n0)))
for L, D in ((30, 12), (59, 18)):
    r, re, rb, nodes = weyl(T, pre, adm, n0, L, D, 1.4878, 1.0)
    P('|lam|=1.00 L=%d D=%d  r=%.4f  (end %.2e, boundary %.4f)' % (L, D, r, re, rb))
open(sys.argv[1], 'w').write('\n'.join(out) + '\n')
