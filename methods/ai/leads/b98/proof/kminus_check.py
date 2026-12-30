# kminus_check.py (agent b98proof): is the left kneading sequence k_- = itin(4^-) of the Lorenz map
# T(u) = 9u/8 (u <= 4), 9u/8 - 1 (u > 4) below alpha_2 = tau^2(01^inf) = 0110 1001^inf ?  If so, for every sigma < 1/16
# every real-side word is eventually periodic or eventually a tau^2-word (Lemma R^2 applies), so A_2 => Q(sigma) there.
from fractions import Fraction as Fr
def itin(u, n):
    out = []
    for _ in range(n):
        if u > 4: out.append(1); u = Fr(9, 8) * u - 1
        else: out.append(0); u = Fr(9, 8) * u
    return out
def tau(y):
    o = []
    for c in y: o += [c, 1 - c]
    return o
a2 = tau(tau([0] + [1] * 60))[:200]
for eps_exp in (80, 120):
    km = itin(4 - Fr(1, 10 ** eps_exp), 200)
    j = next((i for i in range(200) if km[i] != a2[i]), None)
    print(f"eps = 1e-{eps_exp}: k_- (first 40) = {''.join(map(str, km[:40]))}")
    print(f"              alpha_2 (first 40) = {''.join(map(str, a2[:40]))}")
    print(f"   first difference at index {j}: k_-[j] = {km[j] if j is not None else None}, alpha_2[j] = "
          f"{a2[j] if j is not None else None}  ->  k_- {'<' if j is not None and km[j] < a2[j] else '>='} alpha_2")
