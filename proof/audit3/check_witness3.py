#!/usr/bin/env python3
"""Witness checker for M_3 (agent m3-check).  Independent of the C engines: it iterates the Collatz map itself.

For odd x the climb is the number of steps x -> (3x+1)/2 taken while x is odd; the following fall is the number
of halvings x -> x/2 while x is even; the result is the next local minimum.

check(N, M, w) with w = (k0, l0, k1, l1, k2, a) verifies: n = a*2^k0 - 1 is odd, 1 <= n < 2^N, the climbs of n,
N(n), N(N(n)) are k0, k1, k2, the falls in between are l0, l1, and k0 + k1 + k2 == M.  This proves M_3(N) >= M.

usage: check_witness3.py N M k0 l0 k1 l1 k2 a_hex      (exit status 0 iff the witness is valid)
"""
import sys


def climbs(n, r=3):
    """Iterate the definition: return [k0, l0, k1, l1, ..., k_{r-1}] for odd n >= 1."""
    out, x = [], n
    for i in range(r):
        if x % 2 == 0 or x < 1:
            raise ValueError("not a positive odd number")
        c = 0
        while x % 2 == 1:
            x = (3 * x + 1) // 2
            c += 1
        out.append(c)
        if i == r - 1:
            break
        f = 0
        while x % 2 == 0:
            x //= 2
            f += 1
        out.append(f)
    return out


def check(N, M, w):
    k0, l0, k1, l1, k2, a = w
    n = a * 2**k0 - 1
    if not (n % 2 == 1 and 1 <= n < 2**N):
        return False
    return climbs(n) == [k0, l0, k1, l1, k2] and k0 + k1 + k2 == M


def _selftest():
    # brute force over all odd n < 2^12 against a direct per-step iteration of the Collatz map
    def coll(x):
        return (3 * x + 1) // 2 if x % 2 else x // 2
    for n in range(1, 1 << 12, 2):
        ks, x = [], n
        for _ in range(3):
            c = 0
            while x % 2:
                x, c = coll(x), c + 1
            ks.append(c)
            while x % 2 == 0:
                x = coll(x)
        c3 = climbs(n)
        assert [c3[0], c3[2], c3[4]] == ks, n
    assert climbs(1) == [1, 1, 1, 1, 1]


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        _selftest()
        print("selftest ok")
        sys.exit(0)
    N, M, k0, l0, k1, l1, k2 = map(int, sys.argv[1:8])
    a = int(sys.argv[8], 16)
    ok = check(N, M, (k0, l0, k1, l1, k2, a))
    print("witness", "OK" if ok else "BAD")
    sys.exit(0 if ok else 1)
