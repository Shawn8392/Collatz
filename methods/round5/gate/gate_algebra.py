# gate_algebra.py (agent "gate", round 5): exact checks of the algebraic facts F1-F7 and the controls in gate.md.
from math import gcd, log2
from fractions import Fraction as Fr
import random
lam, mu = 9 ** 8, 8 ** 8
E = lam - mu
def tm(n): return bin(n).count("1") & 1
T = [tm(i) for i in range(8)]
# block constants in N-form: N -> (9N + eps)/8, eps = 2s - 1
def cN(word):
    c = 0
    for s in word: c = 9 * c + (2 * s - 1) * 8 ** 0 if False else c
    # direct composition
    a, b = Fr(1), Fr(0)   # N -> a N + b
    for s in word: a, b = a * Fr(9, 8), b * Fr(9, 8) + Fr(2 * s - 1, 8)
    return a, b
aT, bT = cN(T); aTb, bTb = cN([1 - t for t in T])
D = int(-bT * mu)
print("D_3 =", D, " = 5*17^2*29:", D == 5 * 17 ** 2 * 29, "; Tbar constant =", int(bTb * mu))
print("E = 9^8-8^8 =", E, "= 5*17*29*10657:", E == 5 * 17 * 29 * 10657, "; gcd(D,E) =", gcd(D, E))
# x-form constants
print("x-form c_T = (E-D)/2 =", (E - D) // 2, " c_Tbar = (E+D)/2 =", (E + D) // 2)
# commutator
a = lambda N: (lam * N - D) / Fr(mu); b = lambda N: (lam * N + D) / Fr(mu)
for N in (Fr(0), Fr(7), Fr(-3, 5)):
    print("ab-ba at", N, "=", a(b(N)) - b(a(N)), "; 2D(lam-mu)/mu^2 =", Fr(2 * D * (lam - mu), mu ** 2))
# F3: attractor bound and periodic points
print("D/E =", D / E)
# F2: predecessor uniqueness: 2^24 N = +-D mod 3^16 cannot hold for both signs
print("2D mod 3^16 != 0:", (2 * D) % 3 ** 16 != 0, "; 2D mod 2^24 != 0:", (2 * D) % 2 ** 24 != 0)
# F5 invariants on genuine orbits: build integers following J blocks, check N_j = N_0 mod 2465 and mod-E monovariant
def least_x(blocks):   # x-form least residue
    BITS, MUL, mod = 24, lam, 1 << 24
    c = [(E - D) // 2, (E + D) // 2]
    inv = pow(MUL, -1, mod); rho = [(-c[k] * inv) % mod for k in (0, 1)]
    x, Y = 0, 0
    for j, k in enumerate(blocks):
        t = ((rho[k] - Y) * pow(inv, j, mod)) % mod
        x += t << (24 * j); Y += MUL ** j * t
        Y = (MUL * Y + c[k]) >> 24
    return x
random.seed(1)
ok_inv, ok_mono = True, True
inv8 = pow(mu, -1, E)
for trial in range(200):
    J = random.randint(2, 12); blocks = [random.randint(0, 1) for _ in range(J)]
    x = least_x(blocks) + random.randint(0, 50) * 2 ** (24 * J)
    N = 2 * x + 1; N0 = N; S = 0
    for k in blocks:
        eps = 1 if k else -1          # T_3 -> -D, Tbar_3 -> +D
        num = lam * N + eps * D
        assert num % mu == 0
        N = num // mu; S += eps
        ok_inv &= (N - N0) % 2465 == 0
        ok_mono &= (N - N0 - S * D * inv8) % E == 0
print("N_j = N_0 mod 2465 on 200 orbit segments:", ok_inv, "; mod-E monovariant:", ok_mono)
Lam289 = lam * pow(mu, -1, 289) % 289
print("order of Lambda mod 289:", next(k for k in range(1, 300) if pow(Lam289, k, 289) == 1))
# control C1: A_3 maps on (1/10657)Z: fixed points +-17/10657
v = 10657
print("C1: (9^8*17 - 10657*D)/8^8 =", Fr(lam * 17 - v * D, mu), "; x-form fixed points",
      Fr(17, v) / 1, "-> x =", (Fr(17, v) - 1) / 2, "and", (Fr(-17, v) - 1) / 2)
# control C2: blocks 0^8, 1^8: N-constants -+E, fixed points +-1
print("C2: (9^8*1 - E)/8^8 =", Fr(lam - E, mu))
# F7: window bound 2^24 * (1 + Lambda) * delta < 2^23 for delta < 0.14
L = lam / mu
print("Lambda =", L, "; max delta for F7 =", 0.5 / (1 + L), "; 1/p =", 1 / lam, "; interval 2*0.14/2^24 =", 0.28 / 2 ** 24)
# pure problem P_8 window vs FLP
print("pure problem window 2/E vs 1/9^8 ratio:", (2 / E) / (1 / lam))
# -17 cycle word
y, w = -17, []
for _ in range(11):
    w.append(y & 1); y = (3 * y + 1) // 2 if y & 1 else y // 2
print("-17 cycle word:", "".join(map(str, w)), "returns:", y == -17, "; 3^7 > 2^11:", 3 ** 7 > 2 ** 11)
# E1 for the TM phi-word: integer following the first L letters of t needs log2 x >= 1.098 L - 3;
# compare with the least x following the TM prefix (computed exactly)
t = [tm(i) for i in range(4000)]
def least_letters(word):
    r, v, Lk = 0, 0, 0
    for s in word:
        tgt = 7 if s else 0; d = (tgt - v) % 8
        r += d << (3 * Lk); u = v + 9 ** Lk * d; v = (9 * u + s) // 8; Lk += 1
    return r
for k in (4, 6, 8):
    Lw = 5 * 2 ** k
    x = least_letters(t[:Lw])
    print(f"TM prefix L={Lw}: least x has log2 = {log2(x):.1f} (random 3L = {3*Lw}); E1 floor 1.098L-3 = {1.098*Lw-3:.1f}")
