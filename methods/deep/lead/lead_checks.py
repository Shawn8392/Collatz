# Lead's own checks (deep dive, 23 Dec 2026).
# (1) "Past determines present": from ANY parity history w (not from a real n), the self-consistent
#     continuation R(w) = least residue of c_w*2^-k mod 3^a equals the Collatz T-orbit of the integer R(w).
# (2) Two-place series: partial Bernstein sums S_{a_k} = sum_{i<a_k} 2^{d_i}/3^{i+1} equal 2^k n_k/3^{a_k} - n exactly.
import random
from fractions import Fraction as Fr
def T(n): return n//2 if n%2==0 else (3*n+1)//2
def R(c,k,a): return (c*pow(2,-k,3**a))%(3**a)
random.seed(5); bad=0; trials=0
for _ in range(2000):
    k=random.randint(1,60); w=[random.randint(0,1) for _ in range(k)]
    c=0;a=0
    for j,s in enumerate(w):          # c_w = sum 3^{a-1-i} 2^{d_i}
        if s: c=3*c+2**j; a+=1
    if a==0: continue
    m=R(c,k,a); kk=k; cc=c; aa=a
    for step in range(200):           # extend self-consistently and compare with T
        s=m%2
        if s: cc=3*cc+2**kk; aa+=1
        kk+=1
        m2=R(cc,kk,aa); trials+=1
        if m2!=T(m): bad+=1; break
        m=m2
print("(1) self-consistent continuation vs T-orbit of R(w): mismatches",bad,"in",trials,"steps")
for n in (27,97,871):
    x=n;k=0;a=0;S=Fr(0);ok=True
    while x!=1:
        if x%2: S+=Fr(2**k,3**(a+1)); a+=1
        x=T(x);k+=1
        if S!=Fr(2**k*x,3**a)-n: ok=False
    print("(2) n=%d: identity S_a = 2^k n_k/3^a - n holds at every step: %s"%(n,ok))
