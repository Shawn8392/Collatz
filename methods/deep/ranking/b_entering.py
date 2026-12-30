# Constraint B of ranking.md, numerically.
# (1) entering points r_w = T_w^{-1}(-1) have 3-adic denominators; MSB-first, the low bits of n = r_w (mod 2^K)
#     are the (eventually periodic) real binary expansion of a fraction with denominator 3^a: check l-block equidistribution.
# (2) for random positive f: per-bit growth along that periodic block, log rho(M_pi)/P, versus
#     lambda (Lyapunov exponent, Monte Carlo), log gamma = log(rho(M0+M1)/2), log rho(M1).
#     B says: a ranking needs log rho_*(M1) <= log rho(M_pi)/P (-> lambda); A says log rho_* >= log2(3) log gamma.
import numpy as np, math, itertools
from fractions import Fraction
rng = np.random.default_rng(7)

def T_inv_word(x, w):
    # apply inverse branches along word w (list of parities, w[0] = first forward step): returns r with T^|w|(r) = x
    for s in reversed(w):
        x = 2 * x if s == 0 else (2 * x - 1) / 3
    return x

def twoadic_bits(q, K):
    # first K binary digits (LSB first) of the 2-adic expansion of rational q with odd denominator
    num, den = q.numerator, q.denominator
    bits = []
    for _ in range(K):
        b = (num * pow(den, -1, 2)) % 2   # q mod 2
        bits.append(b)
        q = (q - b) / 2
        num, den = q.numerator, q.denominator
    return bits

def check_forward(r, w):
    x = r
    for s in w:
        par = (x.numerator * pow(x.denominator, -1, 2)) % 2
        assert par == s, 'parity mismatch'
        x = x / 2 if s == 0 else (3 * x + 1) / 2
    return x

print('(1) entering points r_w = T_w^{-1}(-1), w = (1,0)^j  [odd,even alternating]')
for j in (1, 2, 3, 4, 5, 6, 7):
    w = [1, 0] * j
    r = T_inv_word(Fraction(-1), w)
    assert check_forward(r, w) == -1
    den = r.denominator
    a = round(math.log(den, 3))
    P = 2 * 3 ** (a - 1) if a >= 1 else 1
    bits = twoadic_bits(r, 60 + 3 * P)
    per = bits[60:60 + P]            # one period of the eventually periodic part (LSB-first)
    msb = per[::-1]                  # as read MSB-first
    out = []
    for l in (1, 2, 3, 4):
        if 2 ** l > 3 ** a: break
        cnt = {}
        for i in range(P):
            blk = tuple(msb[(i + t) % P] for t in range(l))
            cnt[blk] = cnt.get(blk, 0) + 1
        freqs = [c / P for c in cnt.values()]
        out.append('l=%d: %d blocks seen, freq range [%.4f, %.4f] (uniform %.4f)' % (l, len(cnt), min(freqs), max(freqs), 2 ** -l))
    print('  j=%d r=%s  denominator 3^%d, period %d; %s' % (j, r, a, P, '; '.join(out)))

print('\n(2) random strictly positive 3x3 integer f: growth along the period block of r_w vs lambda, log gamma, log rho(M1)')
def lyap(M0, M1, n=200000):
    x = np.ones(3) / 3; s = 0.0
    bits = rng.integers(0, 2, n)
    for b in bits:
        x = (M1 if b else M0).T @ x
        nx = x.sum(); s += math.log(nx); x /= nx
    return s / n
for trial in range(4):
    M0 = rng.integers(1, 4, (3, 3)).astype(float); M1 = rng.integers(1, 4, (3, 3)).astype(float)
    lam = lyap(M0, M1)
    lg = math.log(max(abs(np.linalg.eigvals(M0 + M1))) / 2)
    l1 = math.log(max(abs(np.linalg.eigvals(M1))))
    row = []
    for j in (2, 3, 4, 5, 6):
        w = [1, 0] * j
        r = T_inv_word(Fraction(-1), w)
        a = round(math.log(r.denominator, 3)); P = 2 * 3 ** (a - 1)
        bits = twoadic_bits(r, 60 + P)[60:60 + P][::-1]
        Mp = np.eye(3); lsum = 0.0
        for b in bits:
            Mp = Mp @ (M1 if b else M0); nm = Mp.sum(); lsum += math.log(nm); Mp /= nm
        rho = max(abs(np.linalg.eigvals(Mp)))
        row.append('a=%d:%.4f' % (a, (lsum + math.log(rho)) / P))
    print('  trial %d: lambda=%.4f  log gamma=%.4f  log rho(M1)=%.4f  log2(3)*log gamma=%.4f | per-bit growth along r_w period: %s' % (
        trial, lam, lg, l1, math.log2(3) * lg, ' '.join(row)))
