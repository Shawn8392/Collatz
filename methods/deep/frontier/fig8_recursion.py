# fig8_recursion.py  (agent "frontier", 24 Dec 2026)
# Exact reformulation of the smallest test statements S_j: "no positive integer has a T-parity sequence in the
# figure-eight shift X_j = {c, d}^N, c = 101 (the -5 cycle, periodic point r = -7), d = 1 0^j (j >= 2)".
# Claim (proved in frontier.md): if n's parity sequence is c^{m_0} d c^{m_1} d ..., put t_i = start of the i-th c-run,
# V_i = (T^{t_i}(n) + 7) / 2^{3 m_i}.  Then every V_i is a positive integer and
#        2^{j+1+3 m_(i+1)} V_(i+1) = 3^{2 m_i + 1} V_i + E_j ,   E_j = 7 * 2^{j+1} - 20 .
# So S_j <=> this exponential recursion has no infinite positive-integer solution (integrality encodes the parities).
import random

def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2

def realize(word, extra_bits, rng):
    """random positive integer whose first len(word) T-parities are `word` (greedy 2-adic digit construction)"""
    n = 0
    for k, b in enumerate(word):
        for cand in (n, n + (1 << k)):
            x = cand
            for _ in range(k): x = T(x)
            if (x & 1) == b: n = cand; break
    return n + (rng.getrandbits(extra_bits) << len(word))

if __name__ == "__main__":
    rng = random.Random(7)
    for j in (2, 3, 5, 24):
        E = 7 * 2 ** (j + 1) - 20; c, d = [1, 0, 1], [1] + [0] * j
        checked = bad = 0
        for trial in range(300):
            ms = [rng.randint(0, 12) for _ in range(8)]
            word = []
            for m in ms: word += c * m + d
            word += c * rng.randint(0, 12) + d        # one more block so the last V is complete
            n = realize(word, 64, rng)
            x, t, V = n, 0, []
            for m in ms + [None]:
                if m is None: break
                V.append((x + 7, m))                   # (T^{t_i} n + 7, m_i)
                for _ in range(3 * m + j + 1): x = T(x)
            for i in range(len(V) - 1):
                (A, m), (B, m1) = V[i], V[i + 1]
                assert A % 2 ** (3 * m) == 0 and B % 2 ** (3 * m1) == 0
                Vi, Vi1 = A // 2 ** (3 * m), B // 2 ** (3 * m1)
                checked += 1
                if 2 ** (j + 1 + 3 * m1) * Vi1 != 3 ** (2 * m + 1) * Vi + E or Vi <= 0: bad += 1
        print(f"j={j:2d}: E_j = {E}; identity 2^(j+1+3m') V' = 3^(2m+1) V + E_j checked on {checked} consecutive "
              f"block pairs of random integers (300 integers, 64 free high bits): failures = {bad}")
