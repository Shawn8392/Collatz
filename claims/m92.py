from decimal import Decimal, getcontext
getcontext().prec = 120
d = Decimal(3).ln()/Decimal(2).ln()
ln2 = Decimal(2).ln()
K = 205632218873398596256
P = 325919355854421968365
L = P - K
gap = Decimal(P)/Decimal(K) - d   # (K+L)/K - delta
print("(K+L)/K - delta =", "%.6e" % gap)
Lam = (Decimal(P)*ln2 - Decimal(K)*Decimal(3).ln())
print("Lambda = (K+L)ln2 - K ln3 =", "%.6e" % Lam)
# Corollary 17: gap < (1/(3 K ln2)) * (97/54) * m / X0  => X0 < (97/54) m /(3 K ln2 gap)
for m in (91, 92, 101):
    X0max = Decimal(97)/Decimal(54)*m/(3*K*ln2*gap)
    print("m=%d: Cor17 requires X0 < %.4e  (log2 = %.3f)" % (m, X0max, float(X0max.ln()/ln2)))
X071 = Decimal(2)**71
print("2^71 = %.4e" % X071)
# Simons-de Weger ceiling
for m in (91, 92, 95, 101, 122, 126, 169, 170):
    c = Decimal("1.4784")*m*d**m
    print("m=%d ceiling 1.4784 m delta^m = %.4e" % (m, c))
