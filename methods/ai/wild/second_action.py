# second_action.py  (agent "wild", 24 Dec 2026)
# Idea 1 (entropy rigidity): is there a "second action" on the 2-adic (or natural-extension) phase space of the
# Collatz map T(x) = x/2, (3x+1)/2 that commutes (or intertwines) with T and maps positive-integer orbits to
# positive-integer orbits?  Without one, a Rudolph-type theorem has nothing to act on.
#
# Fact used [ref: Lagarias 1985; Bernstein-Lagarias 1996]: the parity map Q: Z_2 -> {0,1}^N is a homeomorphism
# conjugating T to the one-sided shift.  [Curtis-Hedlund-Lyndon]: every continuous map of {0,1}^N commuting with
# the shift is a sliding block code Phi(w)_i = f(w_i..w_{i+r-1}).  So every continuous S: Z_2 -> Z_2 with S T = T S
# is S = Q^{-1} Phi Q.  We test, for every local rule f with window r <= 4 (65,536 rules at r = 4), whether S maps
# the positive integers 1..N into the positive integers.  (Q(x) for x < 2^71 is u (10)^inf, Barina 2025.)
# Also tested: (B) two-sided rules using m past symbols (maps of the natural extension; S(x_k) depends on the past),
# (C) intertwining block maps with S T = T^L S (L = 2, 3) and S T^L = T S (L = 2).
import sys, itertools, time
from functools import lru_cache

N_TEST = int(sys.argv[1]) if len(sys.argv) > 1 else 300

def parity_word(x):
    """parities of x, T x, ... until the orbit first hits 1 (the 1 itself not included)."""
    w = []
    while x != 1:
        w.append(x & 1)
        x = (3 * x + 1) // 2 if x & 1 else x // 2
    return w

WORDS = {x: parity_word(x) for x in range(1, 5 * N_TEST + 50)}
CYCLE_VALUE = {(1, 0): 1, (0, 1): 2, (0, 0): 0, (1, 1): -1}   # Q^{-1} of (ab)^inf  (period-2 / fixed points)

def qinv(prefix, tail_ab):
    """2-adic number with parity word prefix + (ab)^inf, returned as (num, e) meaning num / 3^e (exact)."""
    y_num, e = CYCLE_VALUE[tail_ab], 0
    for b in reversed(prefix):
        if b == 0:
            y_num = 2 * y_num
        else:                      # y <- (2y - 1)/3
            y_num = 2 * y_num - 3 ** e
            e += 1
    return y_num, e

def is_pos_int(num, e):
    p = 3 ** e
    return num % p == 0 and num // p >= 1

def apply_rule_one_sided(f, r, w):
    """Phi(w)_i = f(w_i..w_{i+r-1}) on w = u (10)^inf; returns (prefix, (a,b)) with Phi(w) = prefix (ab)^inf."""
    ext = w + [1, 0] * (r + 2)
    pre = [f[tuple(ext[i:i + r])] for i in range(len(w))]
    a = f[tuple(([1, 0] * (r + 2))[0:r])]
    b = f[tuple(([0, 1] * (r + 2))[0:r])]
    return pre, (a, b)

def rules(r):
    keys = list(itertools.product((0, 1), repeat=r))
    for bits in range(1 << (1 << r)):
        yield {k: (bits >> i) & 1 for i, k in enumerate(keys)}, bits

def test_one_sided(r, N):
    survivors = []
    for f, code in rules(r):
        ok = True
        for x in range(1, N + 1):
            pre, ab = apply_rule_one_sided(f, r, WORDS[x])
            num, e = qinv(pre, ab)
            if not is_pos_int(num, e):
                ok = False; break
        if ok: survivors.append(code)
    return survivors

def describe(code, r):
    keys = list(itertools.product((0, 1), repeat=r))
    f = {k: (code >> i) & 1 for i, k in enumerate(keys)}
    for j in range(r):
        if all(f[k] == k[j] for k in keys): return f"f = w_{j} (S = T^{j})"
    return "table " + "".join(str(f[k]) for k in keys)

def test_two_sided(m, r, N):
    """Phi(w)_i = f(w_{i-m}..w_{i+r-1}) (m past symbols). Apply to orbit points x_k (k >= m) of x = 1..N."""
    survivors = []
    win = m + r
    for f, code in rules(win):
        ok = True
        for x in range(1, N + 1):
            w = WORDS[x]
            for k in range(m, len(w)):
                past = w[k - m:k]; fut = w[k:]
                ext = past + fut + [1, 0] * (2 * win + 4 * m + 6)
                npre = len(fut) + 2 * m          # cover every window that straddles the end of w
                pre = [f[tuple(ext[i:i + win])] for i in range(npre)]
                a = f[tuple(([1, 0] * (win + 2))[0:win])]; b = f[tuple(([0, 1] * (win + 2))[0:win])]
                tail = (a, b) if m % 2 == 0 else (b, a)   # phase of (10)^inf at the first pure window
                num, e = qinv(pre, tail)
                if not is_pos_int(num, e):
                    ok = False; break
            if not ok: break
        if ok: survivors.append(code)
    return survivors

def describe2(code, m, r):
    win = m + r
    keys = list(itertools.product((0, 1), repeat=win))
    f = {k: (code >> i) & 1 for i, k in enumerate(keys)}
    for j in range(win):
        if all(f[k] == k[j] for k in keys): return f"f = w_(i{j - m:+d}) (S = T^{j - m})"
    return "table " + "".join(str(f[k]) for k in keys)

def test_block_up(L, r, N):
    """S T = T^L S: Phi(w)[L i : L i + L] = F(w_i..w_{i+r-1}) in {0,1}^L."""
    keys = list(itertools.product((0, 1), repeat=r))
    outs = list(itertools.product((0, 1), repeat=L))
    survivors = 0; total = 0; examples = []
    for choice in itertools.product(range(len(outs)), repeat=len(keys)):
        total += 1
        F = {k: outs[c] for k, c in zip(keys, choice)}
        tail10 = [1, 0] * (r + 4)
        A = F[tuple(tail10[0:r])]; B = F[tuple(tail10[1:r + 1])]
        per = list(A) + list(B)                       # image of (10)^inf has period 2L
        ok = True
        for x in range(1, N + 1):
            w = WORDS[x]; ext = w + tail10
            pre = []
            for i in range(len(w)): pre.extend(F[tuple(ext[i:i + r])])
            # Q^{-1}(pre + per^inf): periodic point of the period word per
            p = len(per); a_ = sum(per)
            c = 0; acc = 0
            for j, bit in enumerate(per):       # c_u = sum over odd positions of 3^(a - a_{<=j}) 2^j
                if bit: acc += 1; c += 3 ** (a_ - acc) * 2 ** j
            D = 2 ** p - 3 ** a_
            # periodic point r = c / D ; then apply inverse branches for pre
            num, den = c, D
            for b in reversed(pre):
                if b == 0: num = 2 * num
                else: num, den = 2 * num - den, 3 * den
            if den < 0: num, den = -num, -den
            if num % den != 0 or num // den < 1: ok = False; break
        if ok:
            survivors += 1
            if len(examples) < 4: examples.append({k: F[k] for k in keys})
    return total, survivors, examples

def test_block_down(L, r, N):
    """S T^L = T S: Phi(w)_i = f(w_{L i}..w_{L i + r - 1}), r >= L."""
    survivors = []
    for f, code in rules(r):
        ok = True
        for x in range(1, N + 1):
            w = WORDS[x]; n_out = (len(w) + L - 1) // L
            ext = w + [1, 0] * (r + 2 * L + 4)
            pre = [f[tuple(ext[L * i:L * i + r])] for i in range(n_out)]
            # tail: (10)^inf sampled every L steps from phase (len(w) + L*n_out - len(w)) ...
            start = L * n_out            # position in ext where the periodic sampling continues
            ph = (start - len(w)) % 2    # phase inside (10)^inf (0 -> starts with 1)
            seq = []
            for i in range(4):
                pos = start + L * i
                win = ext[pos:pos + r] if pos + r <= len(ext) else None
                seq.append(f[tuple(win)])
            if seq[0] != seq[2] or seq[1] != seq[3]:
                ok = False; break
            num, e = qinv(pre, (seq[0], seq[1]))
            if not is_pos_int(num, e): ok = False; break
        if ok: survivors.append(code)
    return survivors

if __name__ == "__main__":
    t0 = time.time()
    print(f"Second-action search: does S map {{1..N}} into the positive integers?  N = {N_TEST}")
    print("(A) one-sided rules (all continuous maps commuting with T, by Curtis-Hedlund-Lyndon + Lagarias):")
    for r in (1, 2, 3, 4):
        s = test_one_sided(r, N_TEST)
        print(f"  window r={r}: {1 << (1 << r):6d} rules, survivors {len(s)}: {[describe(c, r) for c in s]}")
    print("(B) two-sided rules with m past symbols (maps of the natural extension), window m + r <= 4:")
    for m, r in ((1, 1), (1, 2), (2, 1), (1, 3), (2, 2), (3, 1)):
        s = test_two_sided(m, r, min(N_TEST, 120))
        print(f"  m={m}, r={r}: {1 << (1 << (m + r)):6d} rules, survivors {len(s)}: "
              f"{[describe2(c, m, r) for c in s]}")
    print("(C) intertwining maps:")
    for L, r in ((2, 1), (2, 2), (3, 1)):
        tot, sv, ex = test_block_up(L, r, min(N_TEST, 120))
        print(f"  S T = T^{L} S, window {r}: {tot} block maps, survivors {sv} {ex[:2]}"
              f"  (constant block maps onto the cycle 1 <-> 2: S(x) = 1 or 2 for all x)")
    for L, r in ((2, 2), (2, 3), (2, 4)):
        s = test_block_down(L, r, min(N_TEST, 120))
        print(f"  S T^{L} = T S, window {r}: {1 << (1 << r)} rules, survivors {len(s)}: {[describe(c, r) for c in s]}")
    print(f"time {time.time() - t0:.1f}s")

def test_linear(rmax, N):
    """Affine F_2 rules f(w) = c + sum_{j in J} w_j (mod 2), window up to rmax: the 'algebraic' cellular automata
    for which Host-Maass-Martinez-type entropy rigidity theorems exist."""
    out = []
    for r in range(1, rmax + 1):
        cnt = 0; surv = []
        for J in range(1 << r):
            if not (J >> (r - 1)) & 1 and r > 1: continue      # last coordinate must be used (else smaller window)
            for c in (0, 1):
                cnt += 1
                keys = list(itertools.product((0, 1), repeat=r))
                f = {k: (c + sum(k[j] for j in range(r) if (J >> j) & 1)) & 1 for k in keys}
                ok = True
                for x in range(1, N + 1):
                    pre, ab = apply_rule_one_sided(f, r, WORDS[x])
                    num, e = qinv(pre, ab)
                    if not is_pos_int(num, e): ok = False; break
                if ok: surv.append((J, c))
        out.append((r, cnt, surv))
    return out

if __name__ == "__main__":
    print("(D) affine F_2 rules (algebraic CAs, e.g. w_i + w_{i+1}), windows 1..12, N = 300:")
    for r, cnt, surv in test_linear(12, N_TEST):
        print(f"  window {r:2d}: {cnt:5d} rules using w_(i+{r-1}), survivors {[(bin(J), c) for J, c in surv]}")
