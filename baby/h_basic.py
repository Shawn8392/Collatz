# Basic checks for the Yolcu-Aaronson-Heule partial map H (arXiv 2105.14697 v3, eq. (10), Prop. 4.15):
#   H(m) = 3m/4 if m = 0 (mod 4);  (9m+1)/8 if m = 7 (mod 8);  None (= bottom, "stop") otherwise.
# Conj. 4.14  <=>  every H-orbit of a positive integer reaches bottom.
# Run:  python3 h_basic.py
import math, random

def H(m):
    if m % 4 == 0: return 3 * m // 4
    if m % 8 == 7: return (9 * m + 1) // 8
    return None

def G(n):  # YAH's G on odd n = 1 (mod 8), n != 1
    if n % 32 == 1: return (3 * n + 1) // 4
    if n % 64 == 57: return (9 * n + 7) // 8
    return None

def collatz_next_1mod8(n):
    """Follow C(n) = n/2, 3n+1 from odd n = 1 (mod 8) to the next odd element = 1 (mod 8).
    Return it, or None if an element = 5 or 7 (mod 8) is met first."""
    x = n
    while True:
        x = 3 * x + 1 if x % 2 else x // 2
        if x % 8 in (5, 7): return None
        if x % 8 == 1: return x

def check_equivalence(N=200000):
    # (a) G is exactly "first return to class 1 mod 8 of the C-trajectory, avoiding 5,7 mod 8"
    for n in range(9, 8 * N, 8):
        assert G(n) == collatz_next_1mod8(n), n
    # (b) conjugacy n = 8m+1:  G(8m+1) = 8 H(m) + 1
    for m in range(1, N):
        g, h = G(8 * m + 1), H(m)
        assert (g is None and h is None) or g == 8 * h + 1, m
    # (c) T-parity words: C-step = '10', E-step = '101' (T(n) = n/2, (3n+1)/2), from n = 8m+1
    def Tword(n, k):
        w = ''
        for _ in range(k):
            w += str(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
        return w, n
    for m in range(1, N):
        h = H(m)
        if h is None: continue
        k = 2 if m % 4 == 0 else 3
        w, n2 = Tword(8 * m + 1, k)
        assert w == ('10' if k == 2 else '101') and n2 == 8 * h + 1
    print(f"equivalence checks passed (m < {N})")

def check_runs(trials=20000):
    rnd = random.Random(1)
    for _ in range(trials):
        j = rnd.randint(1, 12); a = rnd.randrange(1, 10**12)
        while a % 8 == 0: a = rnd.randrange(1, 10**12)
        m = 8**j * a - 1; steps = 0
        while m % 8 == 7: m = H(m); steps += 1
        assert steps == j and m == 9**j * a - 1
        i = rnd.randint(1, 12); b = rnd.randrange(1, 10**12)
        while b % 4 == 0: b = rnd.randrange(1, 10**12)
        m = 4**i * b; steps = 0
        while m % 4 == 0: m = H(m); steps += 1
        assert steps == i and m == 3**i * b
        # after a maximal C-run: next step is E iff b = 7*3^i (mod 8); after maximal E-run: C iff a = 1 (mod 4)
        assert (H(3**i * b) is not None) == (b % 8 == (7 * pow(3, i, 8)) % 8)
        assert (H(9**j * a - 1) is not None) == (a % 4 == 1)
    print("run lemmas passed")

def brute_stats(N=2 * 10**6):
    maxtau, arg = 0, None; dist = {}
    maxsig, args = 0, None
    for m in range(1, N):
        x, t, sig = m, 0, None
        while x is not None:
            x = H(x); t += 1
            if sig is None and (x is None or x < m): sig = t
        tau = t  # number of steps until bottom (H^tau(m) = bottom)
        dist[tau] = dist.get(tau, 0) + 1
        if tau > maxtau: maxtau, arg = tau, m
        if sig > maxsig: maxsig, args = sig, m
    print(f"m < {N}: max tau (steps to bottom) = {maxtau} at m = {arg}; max sigma (stop or drop) = {maxsig} at m = {args}")
    print("  tau distribution:", dict(sorted(dist.items())))

def entropy():
    a, b = math.log(4 / 3), math.log(9 / 8)
    pstar = a / (a + b)                      # minimal E-frequency for non-shrinking orbits
    Hb = lambda p: -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    # plastic constant rho: rho^3 = rho + 1  <=>  x^2 + x^3 = 1 with x = 1/rho
    x = 0.75
    for _ in range(100): x -= (x**2 + x**3 - 1) / (2 * x + 3 * x**2)
    print(f"ratio ln(4/3)/ln(9/8) = {a/b:.6f};  E-frequency p* = {pstar:.6f}")
    print(f"entropy of all non-stopping itineraries = log2(rho) = {-math.log2(x):.6f} bits per T-step (= per bit of m)")
    print(f"  (max-entropy measure has P(E) = x^3 = {x**3:.4f} < p*)")
    print(f"h+ = H(p*)/(2+p*) = {Hb(pstar):.6f}/{2+pstar:.6f} = {Hb(pstar)/(2+pstar):.6f} bits per T-step; "
          f"= {Hb(pstar):.6f} bits per H-step")
    print(f"all-E growth per T-step: log2(9/8)/3 = {math.log2(9/8)/3:.6f}")

if __name__ == "__main__":
    check_equivalence(); check_runs(); entropy(); brute_stats()
