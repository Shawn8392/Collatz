# ml_probe.py (agent "wild") -- idea 3: can small models learn anything about the test problems beyond the known
# residue structure (survival for t steps is decided by n mod 2^(t+O(1)), Terras)?
# Data: n uniform in [2^28, 2^29).  Targets (all implied-by-Collatz test problems, C-trajectory convention):
#   Ya = steps the T-orbit survives avoiding {4,7,13} mod 16 (test a), capped at 40
#   Yb = number of leading complete blocks 101/100 in the parity word (test b), capped at 12
#   Yc = steps surviving while avoiding {5,7} mod 8 (YAH 4.14), capped at 40
#   Yp = the last 3 parities BEFORE x = T^30(n), predicted from x (the "past side")
# Features: the lowest d digits of n (or x) in base b, d = round(22 / log2 b) (about 22 bits of information each).
# Prediction (known structure): the skill for a future target depends only on the 2-adic content v2(b)*d of the
# features; for the past target only on the 3-adic content v3(b)*d.  Calibration: base-2 curve with 0..22 bits.
import math, sys, time
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, accuracy_score

rng = np.random.default_rng(7)
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 150_000
PART = sys.argv[1] if len(sys.argv) > 1 else 'all'
n = rng.integers(1 << 28, 1 << 29, size=NS, dtype=np.int64)

def survive(n, bad16=None, bad8=None, cap=40):
    x = n.copy(); alive = np.ones(len(n), bool); cnt = np.zeros(len(n), np.int64)
    for _ in range(cap):
        odd = (x & 1) == 1
        c_bad = np.zeros(len(n), bool)
        if bad16 is not None:
            c_bad |= np.isin(x % 16, bad16) | (odd & np.isin((3 * x + 1) % 16, bad16))
        if bad8 is not None:
            c_bad |= np.isin(x % 8, bad8) | (odd & np.isin((3 * x + 1) % 8, bad8))
        c_bad |= (x == 1)
        alive &= ~c_bad
        cnt += alive
        x = np.where(odd, (3 * x + 1) // 2, x // 2)
    return cnt

def blocks(n, cap=12):
    x = n.copy(); alive = np.ones(len(n), bool); cnt = np.zeros(len(n), np.int64)
    for _ in range(cap):
        b0 = x & 1; x = np.where(b0 == 1, (3 * x + 1) // 2, x // 2)
        b1 = x & 1; x = np.where(b1 == 1, (3 * x + 1) // 2, x // 2)
        x = np.where((x & 1) == 1, (3 * x + 1) // 2, x // 2)
        alive &= (b0 == 1) & (b1 == 0)
        cnt += alive
    return cnt

t0 = time.time()
Ya = survive(n, bad16=[4, 7, 13]); Yc = survive(n, bad8=[5, 7]); Yb = blocks(n)
# past target: run 30 steps, record the last 3 parities
x = n.copy(); par = []
for _ in range(30):
    par.append(x & 1); x = np.where((x & 1) == 1, (3 * x + 1) // 2, x // 2)
Yp = par[-1] * 4 + par[-2] * 2 + par[-3]
X30 = x
print(f"data: {NS} n in [2^28, 2^29); mean Ya {Ya.mean():.2f}, Yb {Yb.mean():.2f}, Yc {Yc.mean():.2f}; "
      f"P(Yp=k) = {np.round(np.bincount(Yp, minlength=8) / NS, 3).tolist()} ({time.time() - t0:.1f}s)")

def digits(v, b, d):
    out = np.zeros((len(v), d), np.int64); w = v.copy()
    for i in range(d): out[:, i] = w % b; w //= b
    return out

def v_p(b, p):
    e = 0
    while b % p == 0: b //= p; e += 1
    return e

tr = slice(0, int(0.8 * NS)); te = slice(int(0.8 * NS), NS)
def fit_reg(F, y):
    m = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.15, max_leaf_nodes=63, random_state=0)
    m.fit(F[tr], y[tr]); return r2_score(y[te], m.predict(F[te]))
def fit_clf(F, y):
    m = HistGradientBoostingClassifier(max_iter=120, learning_rate=0.15, max_leaf_nodes=63, random_state=0)
    m.fit(F[tr], y[tr]); return accuracy_score(y[te], m.predict(F[te]))

print("CALIBRATION (base 2, d lowest bits; R^2 on held-out data):")
calib = {}
for d in ((0, 2, 4, 6, 8, 10, 12, 16, 22) if PART in ("calib", "all") else ()):
    F = digits(n, 2, d) if d else np.zeros((NS, 1))
    calib[d] = (fit_reg(F, Ya), fit_reg(F, Yb), fit_reg(F, Yc))
    print(f"  d={d:2d} bits: R2(Ya) {calib[d][0]:.4f}  R2(Yb) {calib[d][1]:.4f}  R2(Yc) {calib[d][2]:.4f}")
print("PROBE across bases (features: lowest d digits, d = round(22/log2 b)); prediction = base-2 curve at the 2-adic content")
bases = {'bases1': (3, 5, 7, 9, 27, 6, 10), 'bases2': (12, 24, 4, 8, 16, 32), 'all': (3, 5, 7, 9, 27, 6, 10, 12, 24, 4, 8, 16, 32)}.get(PART, ())
print(f"  {'b':>3s} {'d':>3s} {'2-adic bits':>11s} {'R2 Ya':>8s} {'R2 Yb':>8s} {'R2 Yc':>8s} | {'acc past':>8s} {'3-adic trits':>12s}")
accp = {}
for b in bases:
    d = max(1, round(22 / math.log2(b))); e2 = v_p(b, 2) * d; e3 = v_p(b, 3) * d
    F = digits(n, b, d)
    ra, rb, rc = fit_reg(F, Ya), fit_reg(F, Yb), fit_reg(F, Yc)
    ap = fit_clf(digits(X30, b, d), Yp); accp[b] = ap
    print(f"  {b:3d} {d:3d} {e2:11d} {ra:8.4f} {rb:8.4f} {rc:8.4f} | {ap:8.4f} {e3:12d}")
if PART in ("extra", "all"):
  F = digits(X30, 2, 22); print(f"  past target from 22 bits of x (base 2): acc {fit_clf(F, Yp):.4f}; majority baseline "
                             f"{np.bincount(Yp[te]).max() / len(Yp[te]):.4f}")
# neural check: small MLP on base-2 bits and base-3 trits
for b, d in (((2, 22), (3, 14)) if PART in ("extra", "all") else ()):
    F = digits(n, b, d).astype(float)
    m = MLPRegressor(hidden_layer_sizes=(128, 128), max_iter=60, random_state=0, early_stopping=True)
    m.fit(F[tr], Ya[tr].astype(float))
    print(f"  MLP (128,128) on base {b}, {d} digits: R2(Ya) {r2_score(Ya[te], m.predict(F[te])):.4f}")
# joint features: does adding base-3 digits to k bits help beyond k bits?
for k in ((4, 8) if PART in ("extra", "all") else ()):
    F1 = digits(n, 2, k); F2 = np.hstack([F1, digits(n, 3, 10)])
    print(f"  {k} bits alone: R2(Ya) {fit_reg(F1, Ya):.4f};  {k} bits + 10 trits: R2(Ya) {fit_reg(F2, Ya):.4f}")
print(f"time {time.time() - t0:.1f}s")
