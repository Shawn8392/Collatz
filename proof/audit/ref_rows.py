#!/usr/bin/env python3
"""audit: reference per-climb maxima of M(N) straight from the statement of Lemma 7 (slow, exact).

row(N, k0) = max over 1 <= l <= N + k0 + 2 of k0 + t, t = j - l >= 1, where j = lowest 1-bit at or above
s = max(N - k0, 1) of r_l = (1 - 2^l) 3^(-k0) (2-adic, taken mod 2^B with B = 2N + 2k0 + 64).
Compares with the rows printed by `indepM -rows` (filter mode: equal whenever the reference is >= N + 1,
otherwise <= N; -exact mode: equal always) and with blocker_search.two_rise_max(N).

Usage: python3 ref_rows.py INDEPM_ROWS_FILE [--exact] [--two-rise-max]
"""
import sys
from collections import defaultdict


def v2(x):
    return (x & -x).bit_length() - 1


def ref_rows(N):
    out = {}
    for k0 in range(1, N + 1):
        s = max(N - k0, 1)
        B = 2 * N + 2 * k0 + 64
        mod = 1 << B
        u = pow(3, -k0, mod)
        best = 0
        for l in range(1, N + k0 + 3):
            r = (u * (1 - (1 << l))) % mod
            z = r >> s
            assert z != 0, "precision"
            t = s + v2(z) - l
            if t >= 1 and k0 + t > best:
                best = k0 + t
        out[k0] = best
    return out


def main():
    path = sys.argv[1]
    exact = "--exact" in sys.argv
    eng, engM = defaultdict(dict), {}
    with open(path) as f:
        for line in f:
            w = line.split()
            if w and w[0] == "ROW":
                eng[int(w[1])][int(w[2])] = int(w[3])
            elif w and w[0] == "M":
                engM[int(w[1])] = int(w[2])
    bad = 0
    trm = None
    if "--two-rise-max" in sys.argv:
        sys.path.insert(0, "/mnt/project-files/collatz")
        from blocker_search import two_rise_max as trm
    for N in sorted(engM):
        ref = ref_rows(N)
        refM = max(ref.values())
        rowsbad = 0
        for k0 in range(1, N + 1):
            e, r = eng[N][k0], ref[k0]
            if exact or r >= N + 1:
                rowsbad += e != r
            else:
                rowsbad += not (e <= N)
        msg = f"N={N}: ref M={refM} engine M={engM[N]} rows mismatching={rowsbad}"
        if trm is not None:
            tm = trm(N)
            msg += f" two_rise_max={tm}"
            bad += tm != refM
        bad += (refM != engM[N]) + rowsbad
        print(msg, flush=True)
    print("ALL AGREE" if bad == 0 else f"DISAGREEMENTS: {bad}")
    return bad == 0


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
