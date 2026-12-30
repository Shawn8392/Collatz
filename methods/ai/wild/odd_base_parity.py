# odd_base_parity.py (agent "wild") -- idea 5 / idea 3 by-product.
# Fact [proved, elementary]: for odd b, b^i = 1 (mod 2), so n mod 2 = s_b(n) mod 2 (digit sum parity); more
# generally n mod 2^k = sum_i d_i (b^i mod 2^k).  So in base 3 the Collatz parity of x is the ternary Thue-Morse
# bit of x, and x's low ternary digits are the 3-adic record of the past: "parity = Thue-Morse of your own history".
# Test: can standard learners recover n mod 2 (the first Collatz step) from ALL digits of n in base b?
# Even bases: last digit suffices.  Odd bases: a parity function over all digits (hard for trees and SGD).
import math, sys, time
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score

rng = np.random.default_rng(5); NS = 60_000
n = rng.integers(1 << 28, 1 << 29, size=NS, dtype=np.int64)
y = n & 1
def digits(v, b):
    d = int(math.ceil(29 / math.log2(b))) + 1
    out = np.zeros((len(v), d), np.int64); w = v.copy()
    for i in range(d): out[:, i] = w % b; w //= b
    return out
tr = slice(0, 48_000); te = slice(48_000, NS)
t0 = time.time()
print("target n mod 2 from ALL base-b digits of n in [2^28, 2^29); held-out accuracy (chance 0.5)")
for b in (2, 6, 10, 3, 9, 17, 11):
    F = digits(n, b)
    chk = bool(np.all((F.sum(1) % 2 == y) if b % 2 else (F[:, 0] % 2 == y)))
    gb = HistGradientBoostingClassifier(max_iter=120, max_leaf_nodes=31, random_state=0).fit(F[tr], y[tr])
    mlp = MLPClassifier(hidden_layer_sizes=(128, 128), max_iter=40, random_state=0, early_stopping=True).fit(F[tr] / b, y[tr])
    print(f"  base {b:2d} ({F.shape[1]} digits): identity {'n mod 2 = digit-sum mod 2' if b % 2 else 'n mod 2 = last digit mod 2'}"
          f" holds: {chk};  GB acc {accuracy_score(y[te], gb.predict(F[te])):.3f};  MLP acc {accuracy_score(y[te], mlp.predict(F[te] / b)):.3f}")
# same learners, fed the digit-sum parity as one extra feature: trivially learnable -> the difficulty is the
# representation, not the Collatz content
F = digits(n, 3); F2 = np.hstack([F, (F.sum(1) % 2)[:, None]])
gb = HistGradientBoostingClassifier(max_iter=50, random_state=0).fit(F2[tr], y[tr])
print(f"  base 3 + digit-sum-parity feature: GB acc {accuracy_score(y[te], gb.predict(F2[te])):.3f}")
print(f"time {time.time() - t0:.1f}s")

# --- idea 3 leftovers (bases2 / extra runs timed out under load): power-of-2 bases and "bits + trits" on test (a)
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score
def survive16(v, bad16=(4, 7, 13), cap=40):
    x = v.copy(); alive = np.ones(len(v), bool); cnt = np.zeros(len(v), np.int64)
    for _ in range(cap):
        odd = (x & 1) == 1
        c_bad = np.isin(x % 16, bad16) | (odd & np.isin((3 * x + 1) % 16, bad16)) | (x == 1)
        alive &= ~c_bad; cnt += alive
        x = np.where(odd, (3 * x + 1) // 2, x // 2)
    return cnt
Ya = survive16(n)
def dig(v, b, d):
    out = np.zeros((len(v), d), np.int64); w = v.copy()
    for i in range(d): out[:, i] = w % b; w //= b
    return out
def r2(F):
    m = HistGradientBoostingRegressor(max_iter=120, learning_rate=0.15, max_leaf_nodes=63, random_state=0).fit(F[tr], Ya[tr])
    return r2_score(Ya[te], m.predict(F[te]))
print("test (a) survival Ya, held-out R^2 (NS = 60k; calibration curve at 150k: 8 bits .843, 10 bits .919, 12 bits .954)")
for b, d in ((4, 4), (4, 5), (8, 4), (16, 3), (32, 2)):
    print(f"  base {b:2d}, lowest {d} digits = {d * int(math.log2(b))} bits: R2 {r2(dig(n, b, d)):.4f}")
for k in (4, 8):
    F1 = dig(n, 2, k); F2 = np.hstack([F1, dig(n, 3, 10)])
    print(f"  {k} bits alone: R2 {r2(F1):.4f};  {k} bits + lowest 10 trits of n: R2 {r2(F2):.4f}  (known structure predicts no gain)")
print(f"time {time.time() - t0:.1f}s")
