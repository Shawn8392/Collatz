from decimal import Decimal, getcontext
getcontext().prec = 100
ln2 = Decimal(2).ln(); ln3 = Decimal(3).ln()
for name, P, K in (("41", 123139092617126647266, 77692117359936589403),
                   ("42", 202780263237295321099, 127940101513462006853),
                   ("43", 325919355854421968365, 205632218873398596256)):
    Lam = P*ln2 - K*ln3
    s = "%.6e" % Lam
    extra = ""
    if Lam > 0:
        Ub = 2/Lam
        extra = " 2/Lam = %.4e, log2 = %.3f" % (Ub, float(Ub.ln()/ln2))
    print(name, "Lambda =", s, extra)
