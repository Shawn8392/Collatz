# brute.py: brute-force check of surv.c (all n < 2^m, real orbits) for small m, several languages and c.
import subprocess, sys, itertools
def T(n, c): return (3*n+c)//2 if n & 1 else n//2
def tpar(r, k):
    w = []
    for _ in range(k): w.append(r & 1); r = T(r, 1)
    return tuple(w)
def make(lang):
    if lang == 'P':   # pair language with patterns 6 = 110 and 3 = 011 (checked against an explicit block test)
        A, B = 6, 3
        def st(s, k, p):
            q = (s << 1) | p
            if k % 3 == 0: return p if (A >> 2) == p or (B >> 2) == p else -1
            if k % 3 == 1: return q if (A >> 1) == q or (B >> 1) == q else -1
            return 0 if q in (A, B) else -1
        return st
    if lang == 'b': return lambda s, k, p: (0 if p == 1 else -1) if k % 3 == 0 else ((0 if p == 0 else -1) if k % 3 == 1 else 0)
    if lang == 'e':
        def st(s, k, p):
            if k % 3 == 0: return 0 if p == 1 else -1
            if k % 3 == 1: return p
            return 0 if p == 1 - s else -1
        return st
    if lang == 'c':
        def st(s, k, p):
            if s == 0: return 1 if p == 1 else -1
            if s == 1: return 2 if p == 0 else -1
            if s == 2: return 0 if p == 1 else 3
            return 0 if p == 0 else -1
        return st
    if lang in 'ay':
        win, R = (4, (1, 4, 7, 13)) if lang == 'a' else (3, (5, 7))
        F = {tpar(r, win) for r in R}
        def st(s, k, p):
            w = s + (p,)
            if k >= win - 1 and w[-win:] in F: return -1
            return w[-(win - 1):]
        return st
def tau(n, lang, c, D):
    st = make(lang); s = () if lang in 'ay' else 0
    if lang in 'ay': s = (0,) * ((4 if lang == 'a' else 3) - 1)
    x = n
    for k in range(D):
        p = x & 1; ns = st(s, k, p)
        if ns == -1: return k
        s = ns; x = T(x, c)
    return D
bad = 0
for lang, c, m, D in [('P', 1, 12, 40), ('b', 1, 12, 40), ('b', 7, 12, 40), ('e', 1, 12, 40), ('c', 1, 13, 40), ('a', 1, 10, 30), ('y', 1, 10, 30), ('b', 5, 9, 30)]:
    out = subprocess.run(['./surv', lang, str(c), str(m), str(D), '1e9', '4', '0', '1'] + (['6', '3'] if lang == 'P' else []), capture_output=True, text=True).stdout.split('\n')
    H = {}
    for l in out:
        if l.startswith('H '):
            _, b, t, cnt = l.split(); H[(int(b), int(t))] = int(cnt)
    Hb = {}
    for n in range(1, 2 ** m):
        t = tau(n, lang, c, D)
        Hb[(n.bit_length(), t)] = Hb.get((n.bit_length(), t), 0) + 1
    ok = H == Hb; bad += not ok
    print(lang, c, m, D, 'match' if ok else 'MISMATCH', sum(H.values()), sum(Hb.values()))
print('mismatches:', bad)
