"""Checks for the extensions in complexity_theorem.md (24 Dec 2026).
(1) Subword complexity p(m)/m of Thue-Morse, period-doubling, Fibonacci: shows which words the complexity
    bound p(m) > 1.7095(m - C) can exclude by itself.
(2) Rational version: for x = u/v (v odd), numerators u_t evolve by U(u) = u/2 or (3u+v)/2. Check
    |u_t| + v <= (3/2)^t (|u| + v) and the pairwise bound lam < 1 + log2(|u|+v) + t2*log2(3/2)
    whenever u_t1 != u_t2 (lam = common future length).
(3) Sharpness of the log term: n = 2^k - 1 has lam(0,1) = k - 1.
"""
import math, random
L32 = math.log2(1.5)
def fib(n):
    a,b="0","01"
    while len(b)<n: a,b=b,b+a
    return b[:n]
def tm(n): return "".join(str(bin(i).count("1")%2) for i in range(n))
def pd(n):
    w=[0]
    while len(w)<n: w=[x for c in w for x in ((0,1) if c==0 else (0,0))]
    return "".join(map(str,w[:n]))
N=1<<17
for name,f in (("Thue-Morse",tm),("period-doubling",pd),("Fibonacci",fib)):
    s=f(N); out=[]
    for m in (16,32,64,128,256):
        out.append("m=%d: %.3f"%(m,len({s[i:i+m] for i in range(N-m)})/m))
    print("(1) %-16s p(m)/m  %s"%(name,"  ".join(out)))
# (2) rationals
random.seed(3); viol_g=0; viol_l=0; pairs=0; worst=-1e9
for trial in range(300):
    v=random.choice([3,5,7,9,11,13,17,19,23,25,27,29,31,35,45,61,63,65,127,129,255,257])
    u=random.choice([-1,1])*random.randrange(1,10**random.choice([2,4,8,16]))
    us=[u]
    for t in range(600):
        x=us[-1]; us.append(x//2 if x%2==0 else (3*x+v)//2)
    for t,x in enumerate(us):
        if abs(x)+v > (1.5**t)*(abs(u)+v)*(1+1e-12): viol_g+=1
    s=[x&1 for x in us]
    for t2 in range(1,500):
        for t1 in range(max(0,t2-200),t2):
            if us[t1]==us[t2]: continue
            lam=0
            while t2+lam<len(s)-1 and s[t1+lam]==s[t2+lam]: lam+=1
            if t2+lam>=len(s)-1: continue
            pairs+=1
            if (us[t1]-us[t2])%(1<<lam)!=0 or (us[t1]-us[t2])%(1<<(lam+1))==0: viol_l+=1
            worst=max(worst, lam-(1+math.log2(abs(u)+v)+t2*L32))
print("(2) rationals: growth violations %d; pairs %d with u_t1 != u_t2; v2(diff) != lam: %d; max(lam - bound) = %.2f (must be < 0)"%(viol_g,pairs,viol_l,worst))
# (3) sharpness
def T(x): return x//2 if x%2==0 else (3*x+1)//2
res=[]
for k in (10,50,200):
    n=2**k-1; xs=[n]
    for _ in range(3*k): xs.append(T(xs[-1]))
    s=[x&1 for x in xs]; lam=0
    while s[lam]==s[1+lam]: lam+=1
    res.append("k=%d: lam(0,1)=%d, bound log2(n+1)+0.585=%.3f"%(k,lam,math.log2(n+1)+L32))
print("(3) n = 2^k - 1:", "; ".join(res))
