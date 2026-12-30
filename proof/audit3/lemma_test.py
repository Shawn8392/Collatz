#!/usr/bin/env python3
"""Direct test of Lemmas 2-4 of REPORT.md (independent of the C engine), by enumerating every odd n < 2^N, N <= 16.

For each k0 <= N and each odd a < 2^s (s = max(N - k0, 1)), with the actual (l0, k1, l1, k2) of n = a 2^k0 - 1:
  Lemma 2: a == C mod 2^(Q+k2) and a != C mod 2^(Q+k2+1)   (exact third climb)
  Lemma 4: l0 >= s  ->  a == u_k0 mod 2^s;   l0 < s, L1 >= s  ->  a == A mod 2^s;   L1 < s, Q >= s  ->  a == D mod 2^s
  Lemma 3: Q < s  ->  k2 <= j(C) - Q, and a = C mod 2^s attains j(C) - Q
usage: python3 lemma_test.py [Nmax]
"""
import sys


def climbs(n):
    out, x = [], n
    for i in range(3):
        c = 0
        while x % 2:
            x = (3 * x + 1) // 2
            c += 1
        out.append(c)
        if i == 2:
            break
        f = 0
        while x % 2 == 0:
            x //= 2
            f += 1
        out.append(f)
    return out


def main():
    Nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    B = 400
    MOD = 1 << B
    inv3 = pow(3, -1, MOD)
    u = [pow(inv3, K, MOD) for K in range(3 * Nmax + 50)]
    counts = {"P0": 0, "P1": 0, "P2": 0, "MAIN": 0}
    for N in range(1, Nmax + 1):
        for k0 in range(1, N + 1):
            s = max(N - k0, 1)
            for a in range(1, 1 << s, 2):
                k0_, l0, k1, l1, k2 = climbs(a * 2**k0 - 1)
                assert k0_ == k0
                L1, K1, Q = l0 + k1, k0 + k1, l0 + k1 + l1
                A = u[k0] * (1 - 2**l0) % MOD
                D = (A + 2**L1 * u[K1]) % MOD
                C = (D - 2**Q * u[K1]) % MOD
                assert Q + k2 + 1 < B
                assert (a - C) % 2**(Q + k2) == 0 and (a - C) % 2**(Q + k2 + 1) != 0, (N, k0, a)
                m = 1 << s
                if l0 >= s:
                    assert a == u[k0] % m, (N, k0, a)
                    counts["P0"] += 1
                elif L1 >= s:
                    assert a == A % m, (N, k0, a)
                    counts["P1"] += 1
                elif Q >= s:
                    assert a == D % m, (N, k0, a)
                    counts["P2"] += 1
                else:
                    j = next(i for i in range(s, B) if (C >> i) & 1)
                    assert k2 <= j - Q, (N, k0, a)
                    c = C % m
                    t = climbs(c * 2**k0 - 1)
                    assert t[:4] == [k0, l0, k1, l1] and t[4] == j - Q, (N, k0, a)
                    counts["MAIN"] += 1
    print(f"Lemmas 2-4 hold for every odd n < 2^N, N = 1..{Nmax}; cases: {counts}")


if __name__ == "__main__":
    main()
