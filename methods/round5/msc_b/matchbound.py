# C1 kill test: match heights and derivation lengths of a mixed binary/ternary Collatz SRS (YAH-style).
# String ">w<": value starts at 1 (leading bit), binary digit b: v=2v+b, q-ary digit d: v=qv+d.
# Rules (all lhs of length 2): f< -> <, t< -> c<  (odd step), swaps b d -> d' b' with q*b+d = 2*d'+b',
# begin rules >d -> > binary(q+d without leading 1). Normal form "><" (value 1).
# Match heights: rhs symbols get 1 + min(lhs heights).  Strategy: leftmost redex.
import sys, random, math
def make_rules(q, c):
    R = {}
    R[('f','<')] = ('<',)
    R[('t','<')] = (str(c),'<')
    for b in (0,1):
        for d in range(q):
            v = q*b + d; d2, b2 = v//2, v%2
            R[('ft'[b], str(d))] = (str(d2), 'ft'[b2])
    for d in range(q):
        v = q + d; bits = bin(v)[3:]   # drop leading '1'
        R[('>', str(d))] = tuple(['>'] + ['ft'[int(x)] for x in bits])
    return R
def value(s, q):
    v = 1
    for ch in s[1:-1]:
        if ch in 'ft': v = 2*v + (ch == 't')
        else: v = q*v + int(ch)
    return v
def run(word, q, c, stopset=None, cap=10**7):
    R = make_rules(q, c)
    s = ['>'] + list(word) + ['<']; h = [0]*len(s)
    steps = 0; maxh = 0
    while steps < cap:
        if stopset is not None and all(ch in 'ft' for ch in s[1:-1]) and len(s) > 2:
            v = value(s, q)
            if v % 16 in stopset: return steps, maxh, 'stopS'
        if s == ['>','<']: return steps, maxh, 'nf'
        for i in range(len(s)-1):
            key = (s[i], s[i+1])
            if key in R:
                rhs = R[key]; nh = 1 + min(h[i], h[i+1])
                s[i:i+2] = list(rhs); h[i:i+2] = [nh]*len(rhs)
                if nh > maxh: maxh = nh
                steps += 1; break
        else:
            return steps, maxh, 'stuck'
    return steps, maxh, 'cap'
out = []
def P(*a):
    line = ' '.join(str(x) for x in a); print(line); out.append(line)
P('# C1 match-bound test. columns: system, input, length L, derivation steps, max match height, end')
random.seed(1)
# calibration that must succeed: halving SRS {f<-><, t<-><} (match-bounded, height 1)
def run_half(word):
    s = ['>'] + list(word) + ['<']; h=[0]*len(s); steps=0; maxh=0
    while True:
        if len(s) >= 2 and s[-2] in 'ft':
            nh = 1 + min(h[-2], h[-1]); s[-2:] = ['<']; h[-2:] = [nh]; steps += 1; maxh = max(maxh, nh)
        else: return steps, maxh, 'nf'
for L in (8, 16, 32, 64, 128):
    w = ''.join(random.choice('ft') for _ in range(L))
    P('halving', 'random', L, *run_half(w))
res = {}
for name, q, c, stop in (('3n+1', 3, 2, None), ('3n+1|stop at {1,7,9} mod 16 (control)', 3, 2, {1,7,9})):
    for kind in ('ones', 'random'):
        for L in (8, 16, 32, 64, 128):
            w = 't'*L if kind == 'ones' else ''.join(random.choice('ft') for _ in range(L))
            r = run(w, q, c, stop)
            res[(name, kind, L)] = r
            P(name, kind, L, *r)
# must fail: 5n+1 from 13 (cycle) and from 7 (divergent-looking)
for n in (13, 7):
    w = bin(n)[3:].replace('0','f').replace('1','t')
    P('5n+1', 'n=%d' % n, len(w), *run(w, 5, 3, None, cap=200000))
# growth exponents
for name in ('3n+1', '3n+1|stop at {1,7,9} mod 16 (control)'):
    for kind in ('ones', 'random'):
        a = res[(name, kind, 32)]; b = res[(name, kind, 128)]
        if a[0] > 0 and b[0] > 0:
            P('slope', name, kind, 'steps exponent %.2f' % (math.log(b[0]/a[0])/math.log(4)), 'height %d -> %d' % (a[1], b[1]))
open(sys.argv[1], 'w').write('\n'.join(out) + '\n')
