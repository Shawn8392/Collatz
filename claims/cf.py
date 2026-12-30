from decimal import Decimal, getcontext
getcontext().prec = 200
# log2(3) = ln3/ln2
ln3 = Decimal(3).ln()
ln2 = Decimal(2).ln()
x = ln3/ln2
print("log2 3 =", str(x)[:60])
# continued fraction
a = []
y = x
for i in range(40):
    ai = int(y)
    a.append(ai)
    frac = y - ai
    if frac == 0: break
    y = 1/frac
print("CF partial quotients:", a)
# convergents
p0, q0 = 1, 0
p1, q1 = a[0], 1
convs = [(p1, q1)]
for ai in a[1:]:
    p0, p1 = p1, ai*p1 + p0
    q0, q1 = q1, ai*q1 + q0
    convs.append((p1, q1))
K = 205632218873398596256
KL = 325919355854421968365
for i,(p,q) in enumerate(convs):
    if q == K or p == KL:
        print("match at index", i, p, q, "next partial quotient", a[i+1] if i+1 < len(a) else None)
for i,(p,q) in enumerate(convs[:40]):
    print(i, a[i], p, q)
