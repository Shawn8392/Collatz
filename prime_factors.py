"""Idea 2 test: does the number of prime factors of n predict how long its Collatz string is?

Run:  python3 prime_factors.py [N]      (default N = 10,000,000; needs numpy; about a minute)

"String length" = total stopping time: the number of C-steps (n/2 or 3n+1) until n reaches 1.
Omega(n) = prime factors counted with repetition (12 = 2*2*3 -> 3); omega(n) = distinct primes (12 -> 2).

Two traps this test avoids:
  * Size. Bigger numbers have longer strings (about 6.95 * ln n steps on average) and, slowly,
    more prime factors. Mixing sizes creates a fake correlation, so we compare numbers of similar
    size and also remove the size trend with a fitted a + b*ln(n).
  * Evenness. For even n the string is "0" + the string of n/2, and n has one more factor of 2.
    That link is trivial, so we use odd n only.
"""

import sys

import numpy as np


def total_stopping_times(N):
    """steps[n] = number of C-steps from n to 1, for 1 <= n <= N (steps[0] unused)."""
    steps = np.zeros(N + 1, dtype=np.int32)
    lo = 2
    while lo <= N:
        hi = min(2 * lo, N + 1)  # block [lo, hi): run each start until it falls below lo
        start = np.arange(lo, hi, dtype=np.int64)
        cur = start.copy()
        cnt = np.zeros(len(start), dtype=np.int32)
        idx = np.arange(len(start))
        while len(idx):
            c = cur[idx]
            odd = (c & 1).astype(bool)
            c = np.where(odd, 3 * c + 1, c >> 1)
            cur[idx] = c
            cnt[idx] += 1
            idx = idx[c >= lo]
        steps[lo:hi] = cnt + steps[cur]
        lo = hi
    return steps


def prime_factor_counts(N):
    """Omega[n] (with repetition) and omega[n] (distinct) for 0 <= n <= N."""
    is_p = np.ones(N + 1, dtype=bool)
    is_p[:2] = False
    for p in range(2, int(N**0.5) + 1):
        if is_p[p]:
            is_p[p * p :: p] = False
    Omega = np.zeros(N + 1, dtype=np.int8)
    omega = np.zeros(N + 1, dtype=np.int8)
    for p in np.flatnonzero(is_p):
        p = int(p)
        omega[p::p] += 1
        q = p
        while q <= N:
            Omega[q::q] += 1
            q *= p
    return Omega, omega


def ranks(x):
    r = np.empty(len(x))
    order = np.argsort(x, kind="stable")
    r[order] = np.arange(len(x))
    # average ties
    _, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=r)
    return (sums / counts)[inv]


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10**7
    steps = total_stopping_times(N)
    Omega, omega = prime_factor_counts(N)

    # sanity checks against known values
    assert steps[27] == 111 and steps[97] == 118 and steps[871] == 178
    assert Omega[12] == 3 and omega[12] == 2 and Omega[1024] == 10 and Omega[9699690] == 8

    n = np.arange(N + 1)
    odd = (n % 2 == 1) & (n >= 3)

    # A. All odd n up to N, no size control (shows the size trap).
    s_all, O_all = steps[odd].astype(float), Omega[odd].astype(float)
    print(f"A. odd n in [3, {N:,}], no size control: Pearson r(Omega, steps) = {corr(O_all, s_all):+.4f}")

    # B. Odd n in the top window [N/2, N): similar size.
    win = odd & (n >= N // 2)
    s, O, w, ln = steps[win].astype(float), Omega[win].astype(float), omega[win].astype(float), np.log(n[win])
    b, a = np.polyfit(ln, s, 1)
    resid = s - (a + b * ln)
    m = len(s)
    print(f"B. odd n in [{N//2:,}, {N:,}): {m:,} numbers, mean steps {s.mean():.2f}")
    print(f"   Pearson r(Omega, steps)          = {corr(O, s):+.5f}")
    print(f"   Pearson r(Omega, size-adjusted)  = {corr(O, resid):+.5f}")
    print(f"   Spearman r(Omega, size-adjusted) = {corr(ranks(O), ranks(resid)):+.5f}")
    print(f"   Pearson r(omega, size-adjusted)  = {corr(w, resid):+.5f}")
    rng = np.random.default_rng(0)
    null = [corr(rng.permutation(O), resid) for _ in range(20)]
    print(f"   noise level (Omega shuffled, 20 runs): |r| up to {max(abs(x) for x in null):.5f}; "
          f"1/sqrt(count) = {1/np.sqrt(m):.5f}")

    # C. Mean string length by number of prime factors, same window.
    print("   Omega  count       mean steps  std err  mean size-adjusted")
    rows = []
    for k in range(1, 9):
        sel = (O == k) if k < 8 else (O >= 8)
        if sel.sum() == 0:
            continue
        se = s[sel].std() / np.sqrt(sel.sum())
        label = f"{k}" if k < 8 else ">=8"
        rows.append((label, int(sel.sum()), s[sel].mean(), se, resid[sel].mean()))
        print(f"   {label:>5}  {sel.sum():>9,}  {s[sel].mean():10.2f}  {se:7.3f}  {resid[sel].mean():+8.3f}")

    # D. Primes vs. everything else: the extreme case of "few prime factors".
    pr = O == 1
    diff = s[pr].mean() - s[~pr].mean()
    se = np.sqrt(s[pr].var() / pr.sum() + s[~pr].var() / (~pr).sum())
    print(f"D. primes minus non-primes, mean steps: {diff:+.3f} (std err {se:.3f})")
    return rows


if __name__ == "__main__":
    main()
