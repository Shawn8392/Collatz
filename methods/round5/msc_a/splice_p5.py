# Test 1 (MSC 11): potentials with valuations at auxiliary primes p>=5 (the gap left open in note R2).
# Lemma: for p not dividing 6 both branches x/2, (3x+1)/2 are p-adic isometries, so p-adic data can be
# fixed by CRT at every restart without touching the 2-adic future or the 3-adic past.
# Explicit splice on test problem (b) (parity word in {101,100}^N), word w = A^10 B, features incl. v5, v7.
import sys, math
out=[]
def P(*a):
    s=' '.join(str(x) for x in a); out.append(s); print(s)
def T(n): return n//2 if n%2==0 else (3*n+1)//2
def v(p,x):
    if x==0: return 10**9
    c=0
    while x%p==0: x//=p; c+=1
    return c
A='101'; B='100'; w=A*10+B; per=len(w); b=w.count('1')
# affine map of w: T^per(x) = (3^b x + c)/2^per
a_,c_,d_=1,0,1
for ch in w:
    if ch=='1': a_,c_,d_=3*a_,3*c_+d_,2*d_
    else: d_=2*d_
assert a_==3**b and d_==2**per
cw=c_; Dn=2**per-3**b
P(f"w=A^10 B, period {per}, ones {b}, growth 3^b/2^p = {3**b/2**per:.4f}; c_w={cw}; 2^p-3^b={Dn}; r=c_w/(2^p-3^b) (negative rational)")
P(f"gcd(2^p-3^b, 5*7*11*13) = {math.gcd(Dn,5*7*11*13)}  (if 1, junction maps mod p^t have fixed points; see report)")
def r_mod(E): return (cw*pow(Dn,-1,2**E))%(2**E)
J=6                       # lookahead (T-steps) of the features
AB=[(1,0),(1,12),(5,-36),(1,1),(2,1),(1,5),(1,7)]
primes=[2,3,5,7]
e2=40; f3=6; Mprime=5**4*7**4*11*13
K=16
def feats(u, full=True):
    L=u.bit_length(); top=u>>(L-K)
    seq=[u]
    for j in range(J): seq.append(T(seq[-1]))
    res=[(x % (2**e2*3**f3*Mprime)) for x in seq]
    val=[tuple(v(p,a*x+bb) for p in primes for (a,bb) in AB) for x in seq]
    return (L,top,tuple(res),tuple(val)) if full else (tuple(res),tuple(val))
def follows(u,nper):
    x=u
    for k in range(nper):
        for ch in w:
            if x%2!=int(ch): return False
            x=T(x)
    return True
def run_periods(u,nper):
    x=u
    for k in range(nper):
        for ch in w: x=T(x)
    return x
N=20; R=20; t3=40; t5=30; t7=30
mu=3**t3*5**t5*7**t7*11*13
P(f"chains: N={N} periods crossed, R={R} periods kept; mu=3^{t3}*5^{t5}*7^{t7}*11*13 ({mu.bit_length()} bits); feature lookahead J={J}; K={K} top bits")
# start: y1 = r mod 2^{(N+R)per} + 2^{(N+R)per}*m, with m random large so that bit length ~ 3000
import random; random.seed(1)
E=(N+R)*per
y=r_mod(E)+(2**E)*random.getrandbits(1700)
junction_vals=[]; ok=0; steps=0; minbits=10**9; prev_bits=y.bit_length()
log=[]
for k in range(40):
    assert follows(y,N+R), "chain start does not follow w"
    e=run_periods(y,N); steps+=N*per
    # restart: y' = e - delta, delta = e - r (mod 2^{(N+R)per}), delta = 0 (mod mu)
    E2=(N+R)*per; m2=2**E2
    target=(e-r_mod(E2))%m2
    delta=(target*mu*pow(mu,-1,m2))%(m2*mu)   # delta = 0 mod mu, = target mod 2^E2
    assert delta%mu==0 and delta%m2==target
    y2=e-delta
    assert y2>0 and y2%m2==r_mod(E2)
    fe=feats(e); fy=feats(y2)
    same=(fe==fy)
    ok+=same
    junction_vals.append(fe[3][0])
    log.append(f"junction {k:2d}: bits {e.bit_length()} -> restart bits {y2.bit_length()}, features equal: {same}; "
               f"v5,v7 at u: {[fe[3][0][i] for i in range(2*len(AB),4*len(AB))]}")
    minbits=min(minbits,y2.bit_length())
    y=y2
for s in log[:3]+log[-2:]: P(s)
P(f"RESULT: {ok}/40 junctions with identical feature vectors (bit length, top {K} bits, T^j u mod 2^{e2}3^{f3}5^4 7^4 11 13, "
  f"and v2,v3,v5,v7 of a T^j u + b for {len(AB)} pairs (a,b), j<={J}); forced steps {steps}; min restart bit length {minbits}")
vals5=set(); vals7=set()
for jv in junction_vals:
    vals5.update(jv[2*len(AB):3*len(AB)]); vals7.update(jv[3*len(AB):4*len(AB)])
P(f"values of v5 at junctions: {sorted(vals5)}; v7: {sorted(vals7)}  (finite set Omega as required by form (ii))")
# isometry check
import random as rr
bad=0
for p in [5,7,11,13]:
    for _ in range(2000):
        x=rr.getrandbits(80); y_=x+p**rr.randint(1,6)*rr.getrandbits(20)*2**12
        # same first 12 parities by construction (y_ = x mod 2^12): compare p-adic distance after 12 steps
        X,Y=x,y_
        for j in range(12): X,Y=T(X),T(Y)
        if v(p,X-Y)!=v(p,x-y_): bad+=1
P(f"isometry check: v_p(T^12 x - T^12 y) == v_p(x-y) for p in 5,7,11,13 when x = y mod 2^12: violations {bad}/8000")
# calibration (control must be untouched): P({1,7,9}) mod 16 bad graph SCCs
import itertools
def blk(n):
    bb=[];x=n
    for j in range(4): bb.append(x%2); x=T(x)
    return ''.join(map(str,bb))
for S,name in [((1,7,9),'control P({1,7,9})'),((1,7,11),'control P({1,7,11})'),((1,7,13),'toy P({1,7,13})'),((1,4,7,13),'test (a) T-form {1,4,7,13}')]:
    F=set(blk(s) for s in S)
    V=[''.join(t) for t in itertools.product('01',repeat=3)]
    E=[(x[:3],x[1:]) for x in (''.join(t) for t in itertools.product('01',repeat=4)) if x not in F]
    adj={u:[b_ for a,b_ in E if a==u] for u in V}
    # SCCs via simple reachability
    reach={u:set() for u in V}
    for u in V:
        st=[u]; 
        while st:
            x=st.pop()
            for y_ in adj[x]:
                if y_ not in reach[u]: reach[u].add(y_); st.append(y_)
    sccs=[]; seen=set()
    for u in V:
        if u in seen: continue
        comp={x for x in V if x in reach[u] and u in reach[x]} | ({u} if u in reach[u] else set())
        if not comp: seen.add(u); continue
        seen|=comp; sccs.append(comp)
    desc=[]
    for comp in sccs:
        ne=sum(1 for a,b_ in E if a in comp and b_ in comp)
        desc.append((sorted(comp),ne,len(comp)))
    # expanding cycles: enumerate simple cycles in each SCC with mean drift > 0
    info=[]
    for comp,ne,nv in desc:
        single = (ne==nv)
        # mean drift of cycles: check by brute force simple cycles up to length 8
        exp=False
        for Lc in range(1,9):
            for cyc in itertools.product(sorted(comp),repeat=Lc):
                if all((cyc[i],cyc[(i+1)%Lc]) in E for i in range(Lc)):
                    ones=sum(1 for x in cyc if x[0]=='1')
                    if ones*math.log2(3)-Lc>0: exp=True; break
            if exp: break
        info.append(f"SCC size {nv}, edges {ne}, {'single cycle' if single else 'NOT a single cycle'}, expanding cycle: {exp}")
    P(f"{name}: forbidden {sorted(F)}; " + ' | '.join(info))
# negative side: does the machine find real infinite admissible orbits (no junction needed)?
negs={}
for n0 in [-1,-5,-17]:
    x=n0; word=''
    for j in range(66): word+=str(x%2); x=T(x)
    negs[n0]=word
P("negative-side cycle words (66 steps):", {k:v_[:24] for k,v_ in negs.items()})
def in_b(word):
    # is some rotation of the periodic word a concatenation of 101/100 blocks?
    for s in range(3):
        ww=word[s:s+60]
        if all(ww[i:i+3] in ('101','100') for i in range(0,60,3)): return True
    return False
P("negative cycles whose words lie in {101,100}^N (test (b) false on the negative side):", [k for k,v_ in negs.items() if in_b(v_)])
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
