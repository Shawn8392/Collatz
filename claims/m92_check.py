# Checks on the claim-1 certificate line for m = 92 (numbers copied from the fetched page; no downloaded file is read)
from decimal import Decimal, getcontext
getcontext().prec = 80
ln2 = Decimal(2).ln(); ln3 = Decimal(3).ln(); d = ln3/ln2
K, P = 205632218873398596256, 325919355854421968365
m2, N, M, Ub, Pe, Q = 90, 117, 185, 22470003712282620694381, 4753, 64
Lam = P*ln2 - K*ln3
print("Lambda =", "%.10e" % Lam)
print("2/Lambda =", "%.10e" % (2/Lam), " Ub =", Ub, " Ub*Lambda =", "%.12f" % (Ub*Lam))
print("floor(delta*N) =", int(d*N), " (M =", M, ")")
print("log2(Ub+1) =", "%.6f" % float((Decimal(Ub+1)).ln()/ln2), " Pe/Q =", Pe/Q)
room = Lam - Decimal(1)/(2**N-1) - Decimal(m2-1)/(2**M-1)
print("room = Lambda - 1/(2^N-1) - (m2-1)/(2^M-1) =", "%.10e" % room, " 2/room = %.10e" % (2/room))
Kceil = 4255360454732984084104
print("Kceil/K =", "%.3f" % (Kceil/K), " log10 Kceil = %.3f" % float(Decimal(Kceil).log10()))
# Simons-de Weger ceiling for comparison
print("SdW ceiling m=92: %.4e" % (Decimal('1.4784')*92*d**92))
# root node: convergents 42 and 41
print("p42/q42, p41/q41 appear in root:", 202780263237295321099, 127940101513462006853, 123139092617126647266, 77692117359936589403)
