#!/usr/bin/env python3
"""audit: check a witness written by indepM -w DIR, straight from the definition (Python big integers).

For odd n write n + 1 = a 2^k (a odd): climb k, peak a 3^k - 1, fall l = v2(peak), N(n) = peak / 2^l.
The witness file gives N, M, k0, l, t, a.  We form n = a 2^k0 - 1 and check: n is odd, 0 < n < 2^N,
k(n) = k0, the fall is l, k(N(n)) = t, and k0 + t = M.  This proves M(N) >= M (the lower bound); the upper
bound is the exhaustive part of indepM.

Usage: python3 check_witness.py witness_N.txt [...]
"""
import sys


def v2(x):
    return (x & -x).bit_length() - 1


def check(path):
    d = {}
    with open(path) as f:
        for line in f:
            k, v = line.split()
            d[k] = v
    N, M, k0, l, t = (int(d[x]) for x in ("N", "M", "k0", "l", "t"))
    a = int(d["a"], 16)
    n = a * (1 << k0) - 1
    ok = a % 2 == 1 and 0 < n < (1 << N) and n % 2 == 1
    k = v2(n + 1)
    peak = (n + 1 >> k) * pow(3, k) - 1
    ll = v2(peak)
    n1 = peak >> ll
    k1 = v2(n1 + 1)
    ok = ok and k == k0 and ll == l and k1 == t and k + k1 == M and n1 % 2 == 1
    print(f"{path}: N={N} M={M} k0={k0} l={l} t={t} n has {n.bit_length()} bits: "
          f"k(n)={k} fall={ll} k(N(n))={k1} -> {'OK' if ok else 'FAIL'}")
    return ok


if __name__ == "__main__":
    res = [check(p) for p in sys.argv[1:]]
    print("ALL OK" if all(res) else "SOME FAILED")
    sys.exit(0 if all(res) else 1)
