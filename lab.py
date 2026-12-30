"""Collatz test lab, idea 1: trajectories as binary strings.

Run:  python3 lab.py
Each check prints PASS or FAIL plus what it found. Pure Python 3, no packages.

Conventions
  C(n) = n/2 if n even, 3n+1 if n odd          (the usual map)
  T(n) = n/2 if n even, (3n+1)/2 if n odd      (shortcut: merges the forced "1 then 0")
  C-string of n: 0 for each halving, 1 for each 3n+1 step, until n reaches 1.
  T-string of n: bit i = parity of T^i(n).
"""

import random
from math import gcd


def C(n):
    return n // 2 if n % 2 == 0 else 3 * n + 1


def T(n):
    return n // 2 if n % 2 == 0 else (3 * n + 1) // 2


def c_string(n, max_steps=10**6):
    """C-string of n up to the first time it hits 1 (None if it does not within max_steps)."""
    bits = []
    for _ in range(max_steps):
        if n == 1:
            return "".join(bits)
        bits.append("0" if n % 2 == 0 else "1")
        n = C(n)
    return None


def t_bits(n, k):
    """First k bits of the T-string of n (works for any integer, including negatives)."""
    bits = []
    for _ in range(k):
        bits.append("1" if n % 2 else "0")
        n = T(n)
    return "".join(bits)


def affine_form(v):
    """For a T-string prefix v of length k with a ones: T^k(n) = (3^a * n + c) / 2^k. Returns (a, c)."""
    a, c = 0, 0
    for j, b in enumerate(v):
        if b == "1":
            c = 3 * c + 2**j
            a += 1
    return a, c


def find_cycle(f, n, max_steps=10**4, bound=10**60):
    """Iterate f from n. Return ('cycle', members) or ('escaped', step) if |value| passes bound."""
    seen = {}
    for step in range(max_steps):
        if n in seen:
            start = n
            cyc = [start]
            m = f(start)
            while m != start:
                cyc.append(m)
                m = f(m)
            return "cycle", cyc
        if abs(n) > bound:
            return "escaped", step
        seen[n] = step
        n = f(n)
    return "undecided", max_steps


def report(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"\n       {detail}" if detail else ""))


def main():
    random.seed(1)

    # 1. Restart lemma: string(n) = first k bits + string(C^k(n)).
    ok = True
    for n in range(2, 20001):
        s = c_string(n)
        k = random.randrange(len(s) + 1)
        m = n
        for _ in range(k):
            m = C(m)
        ok &= s == s[:k] + c_string(m)
    report("Restart lemma holds for n = 2..20,000", ok)

    # 2. Board lemma "3n+1 is odd for odd n": test it.
    evens = all((3 * n + 1) % 2 == 0 for n in range(1, 200001, 2))
    report("3n+1 is EVEN for every odd n up to 200,000 (so the board lemma 'odd' is a typo)", evens,
           "Consequence: in a C-string every 1 is followed by 0; the shortcut T merges each '10'.")

    # 3. Terras/Everett: first k T-bits <-> n mod 2^k is a bijection.
    ok = True
    for k in range(1, 21):
        strings = {t_bits(r, k) for r in range(2**k)}
        ok &= len(strings) == 2**k
    per = all(t_bits(r, 12) == t_bits(r + 2**12 * random.randrange(1, 10**6), 12) for r in range(4096))
    report("Every k-bit string is the T-prefix of exactly one class mod 2^k (k = 1..20)", ok and per)

    # 4. Affine formula T^k(n) = (3^a n + c_v)/2^k.
    ok = True
    for _ in range(5000):
        n, k = random.randrange(1, 10**12), random.randrange(1, 60)
        v = t_bits(n, k)
        a, c = affine_form(v)
        m = n
        for _ in range(k):
            m = T(m)
        ok &= (3**a * n + c) == m * 2**k
    report("T^k(n) = (3^a n + c_v) / 2^k for 5,000 random (n, k)", ok)

    # 5. "0s outnumber 1s" is not enough: n = 2^k - 1.
    ok = True
    for k in range(1, 61):
        n = 2**k - 1
        m = n
        for _ in range(k):
            m = T(m)
        ok &= t_bits(n, k) == "1" * k and m == 3**k - 1
    report("n = 2^k - 1 starts with k ones under T and reaches 3^k - 1 (k = 1..60)", ok,
           "As a C-string that prefix is '10' repeated k times: 0s equal 1s, yet the value grows about 1.5^k times.")

    # 6. gcd(n, 3n+1) = 1: an odd step keeps none of n's prime factors.
    report("gcd(n, 3n+1) = 1 for n = 1..200,000", all(gcd(n, 3 * n + 1) == 1 for n in range(1, 200001)))

    # 7. Trap test A: the same rules on negative integers.
    cycles = {}
    for n in range(-1, -100001, -1):
        kind, cyc = find_cycle(C, n)
        if kind == "cycle":
            cycles[max(cyc)] = cyc
    lines = [f"cycle through {key}: length {len(c)}" for key, c in sorted(cycles.items(), reverse=True)]
    report("Negative starts -1..-100,000 all fall into one of exactly 3 cycles",
           sorted(cycles) == [-17, -5, -1], "; ".join(lines))
    report("T-string of -1 is 111...1 (from (3n+1)/2 = n => n = -1, as on the board)", t_bits(-1, 50) == "1" * 50)

    # 8. Trap test B: 5n+1 with the same encoding.
    def F5(n):
        return n // 2 if n % 2 == 0 else 5 * n + 1

    found, escaped = {}, []
    for n in range(1, 101):
        kind, info = find_cycle(F5, n)
        if kind == "cycle":
            found[min(info)] = info
        elif kind == "escaped":
            escaped.append(n)
    report("5n+1 has several cycles and runaway orbits for starts 1..100",
           len(found) >= 3 and 7 in escaped,
           f"cycles (by smallest member): {sorted(found)}; starts passing 10^60: {escaped[:12]}...")

    # 9. Terras density: share of k-bit T-strings whose coefficient 3^a/2^j stays above 1 for all j <= k.
    def still_up_fraction(k):
        amin = [0] * (k + 1)  # smallest a with 3^a > 2^j
        for j in range(1, k + 1):
            a = amin[j - 1]
            while 3**a <= 2**j:
                a += 1
            amin[j] = a
        counts = {0: 1}
        for j in range(1, k + 1):
            nxt = {}
            for a, cnt in counts.items():
                for b in (0, 1):
                    if a + b >= amin[j]:
                        nxt[a + b] = nxt.get(a + b, 0) + cnt
            counts = nxt
        return sum(counts.values()) / 2**k

    table = {k: still_up_fraction(k) for k in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000)}

    # Cross-check against real integers: share of n in [2^24, 2^24 + 2^20) whose T-orbit stays >= n for k steps.
    def empirical(k, lo=2**24, count=2**20):
        up = 0
        for n in range(lo, lo + count):
            m, stayed = n, True
            for _ in range(k):
                m = T(m)
                if m < n:
                    stayed = False
                    break
            up += stayed
        return up / count

    emp = {k: empirical(k) for k in (5, 10, 20)}
    ok = all(abs(emp[k] - table[k]) < 0.002 for k in emp)
    report("Counting strings predicts the share of integers not yet below their start",
           ok, "k -> exact share of strings: " + ", ".join(f"{k}: {v:.6g}" for k, v in table.items())
           + "\n       integers near 2^24: " + ", ".join(f"{k}: {v:.6g}" for k, v in emp.items()))

    # 10. Hoeffding bound used in the Terras proof: share <= exp(-2k(theta - 1/2)^2), theta = log_3 2.
    from math import exp, log
    theta = log(2) / log(3)
    rate = 2 * (theta - 0.5) ** 2
    report(f"Terras proof bound: share <= exp(-{rate:.4f} k) for every k in the table",
           all(v <= exp(-rate * k) for k, v in table.items()))

    # 11. Stopping time sigma(n) (first j with T^j(n) < n) vs coefficient stopping time tau(n)
    #     (first j with 3^(ones so far) < 2^j). Proof lemma: sigma >= tau. Terras's conjecture: sigma = tau.
    def sigma_tau(n):
        m, a, j, tau = n, 0, 0, None
        while True:
            a += m % 2
            m = T(m)
            j += 1
            if tau is None and 3**a < 2**j:
                tau = j
            if m < n:
                return j, tau

    pairs = [sigma_tau(n) for n in range(2, 10**6 + 1)]
    report("sigma(n) >= tau(n) for n = 2..1,000,000 (proof lemma)", all(s >= t for s, t in pairs))
    report("sigma(n) = tau(n) for n = 2..1,000,000 (Terras's open conjecture, checked here)",
           all(s == t for s, t in pairs))

    # 12. A 'paradoxical' stretch (Rozier & Terracol): coefficient below 1, value not below the start.
    v = t_bits(7, 8)
    m = 7
    for _ in range(8):
        m = T(m)
    report("7 runs 8 T-steps with 5 odd steps (3^5/2^8 = 243/256 < 1) yet ends at 8 > 7",
           v.count("1") == 5 and m == 8)


if __name__ == "__main__":
    main()
