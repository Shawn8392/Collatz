# bm_coefficients.py  (agent "series", deep dive, 23 Dec 2026)
# The Berg-Meinardus functional equation (Results Math. 25 (1994); as quoted in Lagarias's annotated
# bibliography arXiv math/0309224, item 20):
#        h(z^3) = h(z^6) + (1/(3z)) * sum_{j=0..2} w^j h(w^j z^2),     w = exp(2 pi i/3).
# Claim checked here: for h = sum_n eta_n z^n (n in Z, finitely many terms for the test),
#   L[h] := h(z^3) - h(z^6) - (1/(3z)) sum_j w^j h(w^j z^2)
# has coefficient of z^{3m} equal to eta_m - eta_{T(m)}  (T = 3x+1 map  x/2, (3x+1)/2),
# and no other monomials.  So the equation says EXACTLY "eta is constant on T-orbits" (coefficientwise),
# for positive indices (holomorphic in |z|<1) and for negative indices (holomorphic in |z|>1) separately.
# Substituting h(z) = H(1/z) turns the equation into the 3x-1 equation (T_{-1}(m) = -T(-m)).
import cmath, random

W = cmath.exp(2j * cmath.pi / 3)
def T(m):  return (3 * m + 1) // 2 if m % 2 else m // 2
def Tm(m): return (3 * m - 1) // 2 if m % 2 else m // 2      # 3x-1 map

def L_direct(eta, z):
    h = lambda u: sum(c * u**n for n, c in eta.items())
    return h(z**3) - h(z**6) - (1.0 / (3 * z)) * sum(W**j * h(W**j * z * z) for j in range(3))

def L_coeffs(eta):
    # exact Laurent coefficients: sum eta_n z^{3n} - sum eta_n z^{6n} - sum_{n = 2 mod 3} eta_n z^{2n-1}
    out = {}
    for n, c in eta.items():
        out[3 * n] = out.get(3 * n, 0) + c
        out[6 * n] = out.get(6 * n, 0) - c
        if n % 3 == 2:
            out[2 * n - 1] = out.get(2 * n - 1, 0) - c
    return {e: c for e, c in out.items() if c != 0}

random.seed(1)
# (i) the root-of-unity filter formula agrees with direct evaluation (random Laurent polynomial)
eta = {n: random.randint(-3, 3) for n in range(-6, 7)}
worst = 0.0
for _ in range(20):
    z = cmath.rect(random.uniform(0.85, 1.15), random.uniform(0, 6.283))
    lc = L_coeffs(eta)
    val = sum(c * z**e for e, c in lc.items())
    scale = sum(abs(c) * abs(z)**e for e, c in lc.items())
    worst = max(worst, abs(val - L_direct(eta, z)) / scale)
print("(i) max relative |filter formula - direct evaluation| over 20 random points: %.2e" % worst)

# (ii) coefficient of z^{3m} equals eta_m - eta_{T(m)}; no exponent outside 3Z appears
N = 3000
eta = {n: random.randint(-5, 5) for n in range(-N, N + 1)}
lc = L_coeffs(eta)
bad_exp = [e for e in lc if e % 3 != 0]
bad = 0; tested = 0
for m in range(-N // 3, N // 3 + 1):
    if m == 0: continue
    pred = eta[m] - eta[T(m)]
    tested += 1
    if lc.get(3 * m, 0) != pred: bad += 1
print("(ii) exponents not divisible by 3: %d;  coefficient z^{3m} == eta_m - eta_{T(m)} failed %d of %d (|m| <= %d)"
      % (len(bad_exp), bad, tested, N // 3))

# (iii) z/(1-z) solves it on |z|<1, and 1/(z-1) = sum_{n<0} z^n solves it on |z|>1 (constant on Z^- orbits)
f_in = lambda u: u / (1 - u)
f_out = lambda u: 1 / (u - 1)
def L_fun(h, z): return h(z**3) - h(z**6) - (1.0 / (3 * z)) * sum(W**j * h(W**j * z * z) for j in range(3))
e_in = max(abs(L_fun(f_in, cmath.rect(random.uniform(0.1, 0.9), random.uniform(0, 6.283)))) for _ in range(50))
e_out = max(abs(L_fun(f_out, cmath.rect(random.uniform(1.1, 3.0), random.uniform(0, 6.283)))) for _ in range(50))
print("(iii) max |L[z/(1-z)]| on |z|<1: %.2e ;  max |L[1/(z-1)]| on |z|>1: %.2e" % (e_in, e_out))

# (iv) outer solutions are 3x-1 objects: T(-m) = -T_{-1}(m) for all m
print("(iv) T(-m) == -T_{-1}(m) for 1<=m<=10^5:", all(T(-m) == -Tm(m) for m in range(1, 100001)))

# (v) inhomogeneous version: the backward-orbit generating function f_{1,m} (Bell-Lagarias) satisfies
#     L[f] = z^{3m} + (terms beyond the truncation), for m not on a cycle.
def backward_orbit(m, N):
    S = {m}; frontier = [m]
    while frontier:
        y = frontier.pop(); pre = [2 * y]
        if y % 3 == 2: pre.append((2 * y - 1) // 3)
        for p in pre:
            if 0 < p <= N and p not in S: S.add(p); frontier.append(p)
    return S
for m in (5, 16, 3, 7):
    N = 200000
    O = backward_orbit(m, N)
    eta = {n: 1 for n in O}
    lc = L_coeffs(eta)
    low = {e: c for e, c in lc.items() if e <= N}       # coefficients not affected by truncation
    print("(v) m=%2d: |O^-(m) cap [1,%d]| = %6d ; nonzero coefficients of L[f] up to z^%d: %s"
          % (m, N, len(O), N, sorted(low.items())[:5]))
