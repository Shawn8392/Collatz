"""Checks for the complexity theorem (lead, 24 Dec 2026).
(1) Lemma B on real orbits: if parities agree on [t1,t1+lam) and [t2,t2+lam) then x_t1 = x_t2 mod 2^lam,
    and the repetition bound lam < log2(n+1) + t2*log2(3/2) (positive integers).
(2) Repetition rate c(T) = max_{t1<t2<=T} lam(t1,t2)/t2 for Fibonacci (Sturmian), Thue-Morse, period-doubling,
    compared with log2(3/2) = 0.58496: c > 0.585 at large scales means the word is excluded.
"""
import math, random
L32 = math.log2(1.5)
def T(x): return x//2 if x%2==0 else (3*x+1)//2
def lcp(s,i,j,cap):
    k=0
    while i+k<len(s) and j+k<len(s) and s[i+k]==s[j+k] and k<cap: k+=1
    return k
# (1) Lemma B on orbits of random large n (before they reach 1, so values are distinct)
random.seed(7); viol=0; pairs=0; worst=-1e9
for trial in range(12):
    n=random.getrandbits(random.choice([64,128,256]))|1
    xs=[n]; 
    while xs[-1]!=1 and len(xs)<4000: xs.append(T(xs[-1]))
    s=[x&1 for x in xs]
    N=len(xs)-1
    for t2 in range(1,N):
        for t1 in range(max(0,t2-400),t2):
            lam=lcp(s,t1,t2,N)
            if t2+lam>=N: continue   # only complete comparisons inside the orbit
            pairs+=1
            if (xs[t1]-xs[t2])%(2**lam)!=0: viol+=1
            worst=max(worst, lam-(math.log2(n+1)+t2*L32))
print("(1) pairs checked:",pairs," congruence violations:",viol," max(lam - bound) =",round(worst,2),"(must be < 0)")
# (2) repetition rates of classic zero-entropy words
def fib(n):
    a,b="0","01"
    while len(b)<n: a,b=b,b+a
    return [int(c) for c in b[:n]]
def tm(n): return [bin(i).count("1")%2 for i in range(n)]
def pd(n):
    w=[0]
    while len(w)<n: w=[x for c in w for x in ((0,1) if c==0 else (0,0))]
    return w[:n]
for name,f in (("Fibonacci (Sturmian)",fib),("Thue-Morse",tm),("period-doubling",pd)):
    s=f(9000); best={}
    for T2 in (256,1024,4096):
        c=0
        for t2 in range(1,T2):
            for t1 in range(0,t2):
                lam=lcp(s,t1,t2,len(s))
                if lam/t2>c: c=lam/t2
        best[T2]=round(c,3)
    print("(2) %-22s max lam/t2 for t2 < 256, 1024, 4096: %s   (excluded if > %.3f)"%(name,best,L32))
