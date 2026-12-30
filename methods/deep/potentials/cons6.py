# Additive conserved quantities of x -> 3x in base 6, as a CA on finite configurations.
# phi: function of w consecutive digits, phi(0^w)=0. V(x)=sum over all windows of padded x.
import numpy as np, random, itertools, sys
def digits6(n):
    d=[]
    while n: d.append(n%6); n//=6
    return d  # little-endian
def counts(n,w,idx):
    d=digits6(n)
    pad=[0]*(w-1)+d+[0]*(w-1)
    v=np.zeros(len(idx))
    for i in range(len(pad)-w+1):
        t=tuple(pad[i:i+w])
        if any(t): v[idx[t]]+=1
    return v
def run(w,mult,N=4000,maxdig=14,seed=1):
    random.seed(seed)
    pats=[t for t in itertools.product(range(6),repeat=w) if any(t)]
    idx={t:i for i,t in enumerate(pats)}
    C=[];D=[]
    for _ in range(N):
        n=random.randrange(1,6**random.randint(1,maxdig))
        c=counts(n,w,idx); C.append(c); D.append(counts(mult(n),w,idx)-c)
    C=np.array(C);D=np.array(D)
    rC=np.linalg.matrix_rank(C); rD=np.linalg.matrix_rank(D)
    # nontrivial conserved = dim null(D) - dim null(C) = rC - rD
    return len(pats), rC, rD, rC-rD
for w in (1,2,3):
    print("x3   w=%d unknowns=%d rank(C)=%d rank(D)=%d nontrivial_conserved=%d"%((w,)+run(w,lambda n:3*n)))
for w in (1,2,3):
    print("x3/2 (even n only) skipped")
    break
