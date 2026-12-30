# Bernstein-Lagarias 3x+1 conjugacy map mod 2^n: Phi(x) = -sum_j 3^{-(j+1)} 2^{d_j}, x = sum_j 2^{d_j}.
from math import gcd
def phi_mod(n):
    M = 1 << n
    inv3 = pow(3, -1, M)
    pw = [pow(inv3, j+1, M) for j in range(n+1)]
    out = [0]*M
    for x in range(M):
        s = 0; j = 0; d = 0; y = x
        while y:
            if y & 1:
                s += pw[j] << d; j += 1
            y >>= 1; d += 1
        out[x] = (-s) % M
    return out
def lcm(a,b): return a*b//gcd(a,b)
for n in range(4, 17):
    p = phi_mod(n); M = 1 << n
    assert sorted(p) == list(range(M)), "not a permutation"
    seen = [False]*M; order = 1; ncyc = 0
    for s in range(M):
        if not seen[s]:
            L = 0; x = s
            while not seen[x]:
                seen[x] = True; x = p[x]; L += 1
            order = lcm(order, L); ncyc += 1
    odd_fixed = sum(1 for x in range(1, M, 2) if p[x] == x)
    print(f"n={n:2d}: permutation ok, order={order} (2^(n-4)={2**(n-4) if n>=4 else None}), cycles={ncyc}, odd fixed points={odd_fixed}")
# sanity: T(Phi(x)) == Phi(S(x)) mod 2^(n-1)
n = 12; M = 1 << n; p = phi_mod(n)
def T(x): return (3*x+1)//2 if x % 2 else x//2
def S(x): return (x-1)//2 if x % 2 else x//2
bad = sum(1 for x in range(M) if T(p[x]) % (M>>1) != p[S(x) % M] % (M>>1))
print("conjugacy check mismatches (mod 2^(n-1)), n=12:", bad)
