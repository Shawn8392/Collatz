# Test 3 (MSC 18/19/20/22): invariants of the Cantor-set action (Z2,T) cannot see the drift.
# (i) parity-vector map mod 2^k is a bijection for T_{q,r}: n/2 or (qn+r)/2, q,r odd -> (Z2,T) conjugate to the full 2-shift.
# (ii) the bad SFT of a residue statement is a set of parity words; the SAME SFT is a true control for 3n+1
#      and contains a nontrivial integer cycle of 5n+1. Its Bowen-Franks group / zeta / h_top are therefore
#      identical for a true and a false statement. Only the drift-weighted h+ differs.
import numpy as np, itertools, math, sys

def snf_diag(M):
    A=[list(map(int,row)) for row in M]; n=len(A); m=len(A[0]); diag=[]
    r=0
    for c in range(m):
        if r>=n: break
        # bring gcd to pivot by repeated reductions
        while True:
            piv=None
            for i in range(r,n):
                for j in range(c,m):
                    if A[i][j]!=0 and (piv is None or abs(A[i][j])<abs(A[piv[0]][piv[1]])): piv=(i,j)
            if piv is None: return diag+[0]*(min(n,m)-len(diag))
            i,j=piv; A[r],A[i]=A[i],A[r]
            for row in A: row[c],row[j]=row[j],row[c]
            p=A[r][c]; done=True
            for i in range(r+1,n):
                q=A[i][c]//p
                for j in range(c,m): A[i][j]-=q*A[r][j]
                if A[i][c]!=0: done=False
            for j in range(c+1,m):
                q=A[r][j]//p
                for i in range(r,n): A[i][j]-=q*A[i][c]
                if A[r][j]!=0: done=False
            if done:
                bad=False
                for i in range(r+1,n):
                    for j in range(c+1,m):
                        if A[i][j]%p!=0:
                            for jj in range(c,m): A[r][jj]+=A[i][jj]
                            bad=True;break
                    if bad: break
                if not bad: break
        diag.append(abs(A[r][c])); r+=1
    return diag+[0]*(min(n,m)-len(diag))
out=[]
def P(*a):
    s=' '.join(str(x) for x in a); out.append(s); print(s)
def Tq(n,q,r): return n//2 if n%2==0 else (q*n+r)//2
def parvec(q,r,k):
    n=np.arange(2**k,dtype=object)
    x=n.copy(); code=np.zeros(2**k,dtype=np.int64)
    for j in range(k):
        b=np.array([int(v)%2 for v in x],dtype=np.int64)
        code|= b<<j
        x=np.array([Tq(int(v),q,r) for v in x],dtype=object)
    return code
P("(i) parity-vector map mod 2^k bijective?")
for (q,r) in [(3,1),(3,-1),(5,1),(7,1)]:
    res=[]
    for k in range(1,15):
        c=parvec(q,r,k); res.append(len(set(c.tolist()))==2**k)
    P(f"  T(n)=n/2 or ({q}n{r:+d})/2: k=1..14 bijective: {all(res)}")
# (ii) SFT of P(S) mod 16 for 3n+1, as forbidden 4-parity-blocks
def block(n,q,r,k=4):
    b=[];x=n
    for j in range(k): b.append(x%2); x=Tq(x,q,r)
    return tuple(b)
def cycle_word(n,q,r):
    w=[];x=n;seen=[]
    while True:
        w.append(x%2); seen.append(x); x=Tq(x,q,r)
        if x==n: return w,seen
def in_sft(word,F):
    L=len(word); ww=word*((4//L)+2)
    return all(tuple(ww[i:i+4]) not in F for i in range(L))
def graph(F):
    V=[v for v in itertools.product([0,1],repeat=3)]
    idx={v:i for i,v in enumerate(V)}
    A=np.zeros((8,8),dtype=np.int64)
    for b in itertools.product([0,1],repeat=4):
        if b not in F: A[idx[b[:3]],idx[b[1:]]]+=1
    return A,V
def maxcyclemean(A,V,wodd,weven):
    # Karp on graph with edge weight by first letter of the 4-block... use weight of letter b[0] (the step taken)
    n=len(V); INF=-1e18
    W={}
    for i in range(n):
        for j in range(n):
            if A[i,j]: W[(i,j)]= wodd if V[i][0]==1 else weven
    best=INF
    for s in range(n):
        D=[[INF]*n for _ in range(n+1)]; D[0][s]=0
        for k in range(1,n+1):
            for (i,j),w in W.items():
                if D[k-1][i]>INF/2: D[k][j]=max(D[k][j],D[k-1][i]+w)
        for v in range(n):
            if D[n][v]>INF/2:
                m=min(((D[n][v]-D[k][v])/(n-k)) for k in range(n) if D[k][v]>INF/2) if any(D[k][v]>INF/2 for k in range(n)) else None
                if m is not None: best=max(best,m)
    return best
controls=[(1,7,9),(1,7,11),(1,5,9,13),(3,11),(3,5,11),(7,9),(7,11),(1,3,7),(5,7,9),(5,7,11)]
c13,_=cycle_word(13,5,1); c17,_=cycle_word(17,5,1)
P("(ii) 5n+1 cycle words: 13-cycle",''.join(map(str,c13)),"17-cycle",''.join(map(str,c17)))
for S in controls:
    F=set(block(s,3,1) for s in S)
    hits=[nm for nm,w in [('13-cycle',c13),('17-cycle',c17)] if in_sft(w,F)]
    A,V=graph(F)
    ev=max(abs(np.linalg.eigvals(A.astype(float))))
    d=snf_diag((np.eye(8,dtype=np.int64)-A).tolist())
    bf=[x for x in d if x!=1]
    m3=maxcyclemean(A,V,math.log2(1.5),-1.0); m5=maxcyclemean(A,V,math.log2(2.5),-1.0)
    Sp=sorted(s for s in range(16) if block(s,5,1) in F)
    P(f"  S={S} (3n+1 control): forbidden blocks {sorted(''.join(map(str,b)) for b in F)}; 5n+1 residues S'={Sp}; "
      f"5n+1 cycles inside SFT: {hits}; h_top={math.log2(ev):.4f}; BF=Z^8/(I-A): diag {bf}; "
      f"max cycle mean 3n+1={m3:+.4f}, 5n+1={m5:+.4f} bits/step")
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
