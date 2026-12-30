# evo_lib.py (agent "evolve", 24 Dec 2026)
# Library for Part A: evolutionary search for ranking certificates of partial maps on positive integers.
#   maps (target G-map of the 101/100 problem, controls), feature vocabulary, numeric evaluator (all steps from
#   u <= N plus a "deep" set of long chains), and a symbolic verifier on 2-adic residue classes.
# A program is {"name":..., "comps":[{feature: coef, ...}, ...]}; f(u) = tuple of components (lexicographic order).
# Feature names (j = lookahead depth, P^j(u); j <= 3 inside f, so f never iterates the map more than 3 times):
#   L{j}            log2 P^j(u)                (0 if the chain stops before P^j(u) exists)
#   v2_{j}_{a}_{b}  v2(a*P^j(u) + b)           (a odd; 64 if a*P^j(u)+b = 0)
#   v3_{j}_{a}_{b}  v3(a*P^j(u) + b)
#   run_{j}         floor(v2(P^j(u))/3)        (length of the coming 101-run of the G-map)
#   m_{j}_{mod}_{r} [P^j(u) = r mod mod]
#   ds_{j}_{base}   digit sum of P^j(u) in base 2, 3 or 6;  nd_{j}_{base} number of digits
#   def_{j}         [P^j(u) in the domain]  (chain continues)
#   one             1
import math, random
import numpy as np

# ------------------------------------------------------------------ maps
def T_int(n): return (3 * n + 1) // 2 if n & 1 else n // 2

def v2_int(x):
    if x == 0: return 64
    x = abs(x); return (x & -x).bit_length() - 1

def v3_int(x):
    if x == 0: return 64
    k = 0; x = abs(x)
    while x % 3 == 0: x //= 3; k += 1
    return k

class Map:
    """partial map on positive integers; dom(u) -> bool array, step(u) -> array (only meaningful on dom)."""
    def __init__(self, name, kind, dom, step, a0, d, branches, desc):
        self.name, self.kind, self.dom, self.step, self.a0, self.d, self.branches, self.desc = name, kind, dom, step, a0, d, branches, desc

def _arr(u): return u

def G_dom(u): return (u > 0) & ((u % 8 == 0) | (u % 8 == 4))
def G_step(u): return np.where(u % 8 == 0, 9 * (u // 8), (3 * u + 36) // 8)

def v2_vec(x):
    """v2 for int64 or object arrays (x > 0)."""
    if x.dtype == object:
        return np.array([v2_int(int(t)) for t in x], dtype=np.int64)
    x = x.astype(np.int64)
    out = np.zeros(x.shape, dtype=np.int64)
    z = x == 0
    y = np.where(z, 1, np.abs(x))
    low = y & (-y)
    out = np.round(np.log2(low.astype(np.float64))).astype(np.int64)
    out[z] = 64
    return out

def v3_vec(x):
    if x.dtype == object:
        return np.array([v3_int(int(t)) for t in x], dtype=np.int64)
    x = np.abs(x.astype(np.int64)); out = np.zeros(x.shape, dtype=np.int64)
    z = x == 0; y = np.where(z, 1, x)
    for _ in range(45):
        m = (y % 3 == 0)
        if not m.any(): break
        out += m; y = np.where(m, y // 3, y)
    out[z] = 64
    return out

def Gb_dom(u):   # bounded-run control: 101-branch only while v2(u) < 27 (runs of length <= 8)
    return (u > 0) & ((u % 8 == 4) | ((u % 8 == 0) & (v2_vec(u) < 27)))

def T_step(n): return np.where(n % 2 == 1, (3 * n + 1) // 2, n // 2)

def make_T_avoid(R, k, name, desc):
    R = set(R); M = 1 << k
    def dom(n): return (n >= 2) & ~np.isin(n % M, list(R)) if n.dtype != object else np.array([(int(t) >= 2) and (int(t) % M not in R) for t in n])
    return Map(name, 'T', dom, T_step, k, 1, None, desc)

def F_step(n):   # Farkas variant (YAH 4.2): A (n-1)/3 if n=1 mod 3; H n/2 if n=0,2 mod 6; B (3n+1)/2 if n=3,5 mod 6
    return np.where(n % 3 == 1, (n - 1) // 3, np.where(n % 2 == 0, n // 2, (3 * n + 1) // 2))
def F_dom(n): return n >= 1

MAPS = {
    'G':    Map('G', 'G', G_dom, G_step, 3, 3, None, "target (b): u->9u/8 (8|u), (3u+36)/8 (u=4 mod 8); h+ = 0.164"),
    'G101': Map('G101', 'G', lambda u: (u > 0) & (u % 8 == 0), lambda u: 9 * (u // 8), 3, 3, None, "control: only the 101 branch (zero entropy)"),
    'G100': Map('G100', 'G', lambda u: (u > 0) & (u % 8 == 4), lambda u: (3 * u + 36) // 8, 3, 3, None, "control: only the 100 branch (zero entropy)"),
    'Gb':   Map('Gb', 'G', Gb_dom, G_step, 3, 3, None, "control: G with 101-runs <= 8 (no growing cycle, h_top > 0)"),
    'Ty3':  make_T_avoid([3], 3, 'Ty3', "control: T avoiding 3 mod 8 (YAH Thm 4.10; h+ = 0, h_top = 0.694)"),
    'T15':  make_T_avoid([1, 5], 3, 'T15', "control: T avoiding {1,5} mod 8 (YAH, proved; h_top = 0)"),
    'Ta':   make_T_avoid([1, 4, 7, 13], 4, 'Ta', "target (a): T avoiding {1,4,7,13} mod 16 (h+ = 0.144)"),
    'F':    Map('F', 'F', F_dom, F_step, None, None, None, "hard control: Farkas variant (YAH Thm 4.2; ergodic h+ = 0, needs 3-adic info)"),
}

# ------------------------------------------------------------------ numeric features
def _log2_arr(x):
    if x.dtype == object: return np.array([math.log2(int(t)) if int(t) > 0 else 0.0 for t in x])
    return np.log2(np.maximum(x, 1).astype(np.float64))

def digit_sum(x, base):
    if x.dtype == object:
        out = []
        for t in x:
            t = int(t); s = 0
            while t: s += t % base; t //= base
            out.append(s)
        return np.array(out, dtype=np.float64)
    y = x.astype(np.int64).copy(); s = np.zeros(x.shape, dtype=np.float64)
    while (y > 0).any(): s += y % base; y //= base
    return s

def ndigits(x, base):
    if x.dtype == object:
        out = []
        for t in x:
            t = int(t); c = 0
            while t: c += 1; t //= base
            out.append(c)
        return np.array(out, dtype=np.float64)
    y = x.astype(np.int64).copy(); c = np.zeros(x.shape, dtype=np.float64)
    while (y > 0).any(): c += (y > 0); y //= base
    return c

class PointSet:
    """points X (array) with lookahead orbits P^j(X), j <= 4, and a feature cache."""
    def __init__(self, mp, X, maxj=4):
        self.mp, self.X = mp, X
        self.orb = [X]; self.ok = [np.ones(X.shape, dtype=bool)]   # ok[j]: P^j defined (P^0..P^{j-1} in dom)
        cur = X; ok = self.ok[0]
        for j in range(1, maxj + 1):
            ind = ok & mp.dom(cur)
            safe = np.where(ind, cur, 8 if cur.dtype != object else 8)
            if cur.dtype == object: safe = np.array([int(s) for s in safe], dtype=object)
            nxt = mp.step(safe)
            nxt = np.where(ind, nxt, 1)
            if cur.dtype == object: nxt = np.array([int(s) for s in nxt], dtype=object)
            self.orb.append(nxt); self.ok.append(ind); cur = nxt; ok = ind
        self.cache = {}
    def feat(self, name):
        if name in self.cache: return self.cache[name]
        if '*' in name:
            g, f = name.split('*', 1)
            v = self.feat(g) * self.feat(f); self.cache[name] = v; return v
        p = name.split('_')
        if name == 'one': v = np.ones(self.X.shape)
        elif p[0] == 'Lend':        # log2 of the value at the end of the 101-run that is current at P^j(u)
            j = int(p[1]); v = np.where(self.ok[j], self.feat(f'L{j}') + math.log2(9 / 8) * self.feat(f'run_{j}'), -1e9)
        elif p[0] == 'maxLend':     # max_{i <= J} Lend_i : best value seen within the horizon (iterates the map <= J times)
            J = int(p[1]); v = self.feat('Lend_0')
            for i in range(1, J + 1): v = np.maximum(v, self.feat(f'Lend_{i}'))
        elif p[0] == 'argmaxLend':  # index of the first maximiser of Lend_i, i <= J
            J = int(p[1]); best = self.feat('Lend_0'); idx = np.zeros(self.X.shape)
            for i in range(1, J + 1):
                li = self.feat(f'Lend_{i}'); better = li > best + 1e-12
                idx = np.where(better, i, idx); best = np.maximum(best, li)
            v = idx
        elif p[0] == 'v6':          # min(v2, v3) of P^j(u): trailing zeros in base 6
            j = int(p[1]); v = np.minimum(self.feat(f'v2_{j}_1_0'), self.feat(f'v3_{j}_1_0'))
        elif p[0] == 'Ls':
            j, a, b = int(p[1]), int(p[2]), int(p[3])
            x = self.orb[j]; y = a * x + b
            v = np.where(self.ok[j], _log2_arr(y), 0.0)
        elif p[0][0] == 'L' and len(p) == 1:
            j = int(p[0][1:]); v = np.where(self.ok[j], _log2_arr(self.orb[j]), 0.0)
        elif p[0] in ('v2', 'v3'):
            j, a, b = int(p[1]), int(p[2]), int(p[3])
            x = self.orb[j]
            y = a * x + b
            v = (v2_vec(y) if p[0] == 'v2' else v3_vec(y)).astype(np.float64)
            v = np.where(self.ok[j], v, 0.0)
        elif p[0] == 'run':
            j = int(p[1]); v = np.where(self.ok[j], np.floor(v2_vec(self.orb[j]) / 3.0), 0.0)
        elif p[0] in ('m', 'gate'):
            j, mod, r = int(p[1]), int(p[2]), int(p[3])
            x = self.orb[j]
            v = np.where(self.ok[j], (x % mod == r).astype(np.float64), 0.0)
        elif p[0] == 'ds':
            j, base = int(p[1]), int(p[2]); v = np.where(self.ok[j], digit_sum(self.orb[j], base), 0.0)
        elif p[0] == 'nd':
            j, base = int(p[1]), int(p[2]); v = np.where(self.ok[j], ndigits(self.orb[j], base), 0.0)
        elif p[0] == 'def':
            j = int(p[1]); v = self.ok[j + 1].astype(np.float64)
        else:
            raise ValueError(name)
        v = np.asarray(v, dtype=np.float64)
        self.cache[name] = v
        return v

def coef(w):
    if isinstance(w, str): return float(eval(w, {'log2': math.log2, 'log': math.log, 'sqrt': math.sqrt}))
    return float(w)

def norm_prog(prog):
    return {'name': prog.get('name', ''), 'comps': [{f: coef(w) for f, w in c.items()} for c in prog['comps']]}

def eval_prog(prog, ps):
    comps = []
    for c in prog['comps']:
        tot = np.zeros(ps.X.shape)
        for f, w in c.items(): tot = tot + coef(w) * ps.feat(f)
        comps.append(tot)
    return comps

def lex_decrease(FX, FY, delta=1e-6, eps=1e-9):
    dec = np.zeros(FX[0].shape, dtype=bool); und = np.ones(FX[0].shape, dtype=bool)
    for a, b in zip(FX, FY):
        d = b - a
        dec |= und & (d < -delta)
        und &= np.abs(d) <= eps
    return dec

class StepSet:
    """steps u -> P(u) with u in dom and P(u) in dom: features at u (ps0) and at P(u) (ps1)."""
    def __init__(self, mp, U, label):
        self.mp, self.label = mp, label
        keep = mp.dom(U)
        U = U[keep]
        V = mp.step(U)
        if U.dtype == object: V = np.array([int(s) for s in V], dtype=object)
        k2 = mp.dom(V)
        self.U, self.V = U[k2], V[k2]
        self.ps0, self.ps1 = PointSet(mp, self.U), PointSet(mp, self.V)
        self.n = len(self.U)
    def score(self, prog, delta=1e-6):
        FX, FY = eval_prog(prog, self.ps0), eval_prog(prog, self.ps1)
        dec = lex_decrease(FX, FY, delta)
        return dec

def small_steps(mp, N):
    U = np.arange(1, N + 1, dtype=np.int64)
    return StepSet(mp, U, f"all u <= {N}")

# ------------------------------------------------------------------ deep sets: long chains
def residue_for_parity_word(word):
    """least residue n mod 2^len(word) whose T-parity word is `word`."""
    r, x, a, P = 0, 0, 0, 1
    for k, p in enumerate(word):
        if (x & 1) != p: r += 1 << k; x += P
        if p: x = (3 * x + 1) // 2; P *= 3
        else: x //= 2
    return r

def deep_steps(mp, nchains, M, rng, p101=None, extra_bits=48):
    """points on long chains: random admissible itineraries of M map-steps, realised by integers."""
    pts = []
    for c in range(nchains):
        if mp.kind == 'G':
            p = p101 if p101 is not None else rng.choice([0.5, 0.9, 0.95])
            blocks = []
            for i in range(M):
                b = [1, 0, 1] if rng.random() < p else [1, 0, 0]
                blocks += b
            if mp.name == 'G101': blocks = [1, 0, 1] * M
            if mp.name == 'G100': blocks = [1, 0, 0] * M
            if mp.name == 'Gb':   # runs <= 8
                blocks = []; run = 0
                for i in range(M):
                    if run < 8 and rng.random() < (p if p else 0.9): blocks += [1, 0, 1]; run += 1
                    else: blocks += [1, 0, 0]; run = 0
            n = residue_for_parity_word(blocks) + (rng.getrandbits(extra_bits) << len(blocks))
            u = n + 7
            chain = [u]
            for _ in range(M - 1):
                arr = np.array([u], dtype=object)
                if not mp.dom(arr)[0]: break
                u = int(mp.step(arr)[0]); chain.append(u)
            pts += chain
        elif mp.kind == 'T':
            # random admissible word for the window SFT: sample bit by bit, rejecting forbidden windows
            k = mp.a0; Mk = 1 << k
            word = []
            # forbidden k-windows from the class set
            R = [r for r in range(Mk) if not mp.dom(np.array([r + Mk], dtype=np.int64))[0]]
            F = set()
            for r in R:
                w = []; t = r
                for _ in range(k): w.append(t & 1); t = T_int(t)
                F.add(tuple(w))
            tries = 0
            while len(word) < M and tries < 50 * M:
                tries += 1
                b = 1 if rng.random() < (p101 if p101 is not None else 0.5) else 0
                cand = word + [b]
                if len(cand) >= k and tuple(cand[-k:]) in F:
                    cand = word + [1 - b]
                    if len(cand) >= k and tuple(cand[-k:]) in F: break
                word = cand
            n = residue_for_parity_word(word + [0] * 0) + (rng.getrandbits(extra_bits) << len(word))
            chain = [n]
            for _ in range(len(word) - k):
                arr = np.array([n], dtype=object)
                if not mp.dom(arr)[0]: break
                n = int(mp.step(arr)[0]); chain.append(n)
            pts += chain
        else:   # Farkas: random large integers and their orbits
            n = rng.getrandbits(extra_bits + 3 * M) | 1
            chain = [n]
            for _ in range(M):
                n = int(F_step(np.array([n], dtype=object))[0])
                if n == 0: break
                chain.append(n)
            pts += chain
    U = np.array(pts, dtype=object)
    return StepSet(mp, U, f"deep: {nchains} chains x {M}")

# ------------------------------------------------------------------ symbolic verifier (2-adic classes)
SYMBOLIC_OK = ('L', 'v2', 'run', 'm', 'one')

def _feat_ok(f):
    if '*' in f:
        g, f2 = f.split('*', 1); return _feat_ok(g) and _feat_ok(f2)
    h = f.split('_')[0]
    if not (h in ('v2', 'run', 'm', 'gate', 'one', 'Ls') or (h[0] == 'L' and h[1:].isdigit())): return False
    if h in ('m', 'gate') and (int(f.split('_')[2]) & (int(f.split('_')[2]) - 1)) != 0: return False
    return True

def sym_capable(prog):
    return all(_feat_ok(f) for c in prog['comps'] for f in c)

def _jof(f):
    if '*' in f: return max(_jof(x) for x in f.split('*'))
    if f == 'one': return 0
    h = f.split('_')[0]
    if h[0] == 'L' and h[1:].isdigit(): return int(h[1:])
    return int(f.split('_')[1])

KBIG = 400   # precision for 2-adic points

def affine_orbit(mp, r, A, jmax):
    """on the class u = r mod 2^A: list of (status, p, q, e) for P^j(u) = (p*u + q)/2^e, j = 0..jmax.
    status: 'ok' (defined and branch info known), 'stop' (chain stopped before), 'undet' (not enough bits)."""
    out = [('ok', 1, 0, 0)]
    p, q, e = 1, 0, 0
    status = 'ok'
    for j in range(1, jmax + 1):
        if status != 'ok': out.append((status, 0, 0, 0)); continue
        bits = A - e                       # P^{j-1}(u) is known mod 2^bits (p odd)
        if bits < mp.a0: status = 'undet'; out.append((status, 0, 0, 0)); continue
        x = ((p * r + q) >> e) % (1 << mp.a0) if e == 0 else (((p * r + q) // (1 << e)) % (1 << mp.a0))
        xr = (p * r + q) // (1 << e)       # representative value of P^{j-1} at u = r (exact rational? integer since r in class)
        # domain test needs the residue of P^{j-1}(u) mod 2^a0 (and for Gb, the v2 bound)
        xv = np.array([xr if xr > 0 else xr + (1 << 60)], dtype=object)
        indom = bool(mp.dom(np.array([int(xr % (1 << mp.a0)) + (1 << mp.a0) * 8], dtype=object))[0])
        if mp.name == 'Gb' and xr % 8 == 0:
            t_ = (p * r + q) % (1 << A)                       # P^{j-1}(u) * 2^e mod 2^A
            vv = (v2_int(t_) if t_ != 0 else A) - e           # v2(P^{j-1}(u)) if < bits, else >= bits
            if vv >= bits and bits < 27: status = 'undet'; out.append((status, 0, 0, 0)); continue
            indom = vv < 27
        if not indom: status = 'stop'; out.append((status, 0, 0, 0)); continue
        if mp.kind == 'G':
            if xr % 8 == 0: p, q, e = 9 * p, 9 * q, e + 3
            else: p, q, e = 3 * p, 3 * q + 36 * (1 << e), e + 3
        else:  # T
            if xr % 2 == 1: p, q, e = 3 * p, 3 * q + (1 << e), e + 1
            else: p, q, e = p, q, e + 1
        out.append(('ok', p, q, e))
    return out

def sym_feature(f, orb, r, A):
    """symbolic value of feature f at shift s (orb = affine orbit starting at the point whose feature is wanted).
    returns ('c', value) | ('log', p, q, e) | ('fv2', z, const) | ('frun', z, const) | ('undet',)"""
    if '*' in f:
        g, f2 = f.split('*', 1)
        sg = sym_feature(g, orb, r, A)
        if sg[0] != 'c': return ('undet',)
        if sg[1] == 0.0: return ('c', 0.0)
        return sym_feature(f2, orb, r, A)
    p_ = f.split('_')
    if f == 'one': return ('c', 1.0)
    h = p_[0]
    if h == 'Ls':
        j, a, b = int(p_[1]), int(p_[2]), int(p_[3])
        st, p, q, e = orb[j]
        if st == 'stop': return ('c', 0.0)
        if st == 'undet': return ('undet',)
        return ('log', a * p, a * q + b * (1 << e), e)
    if h[0] == 'L':
        j = int(h[1:]); st, p, q, e = orb[j]
        if st == 'stop': return ('c', 0.0)
        if st == 'undet': return ('undet',)
        return ('log', p, q, e)
    if h in ('v2', 'run'):
        if h == 'v2': j, a, b = int(p_[1]), int(p_[2]), int(p_[3])
        else: j, a, b = int(p_[1]), 1, 0
        st, p, q, e = orb[j]
        if st == 'stop': return ('c', 0.0)
        if st == 'undet': return ('undet',)
        # a*P^j(u) + b = (a p u + a q + b 2^e)/2^e ; v2 = v2(u + c/(a p)) - e  with c = a q + b 2^e
        c = a * q + b * (1 << e); ap = a * p
        M = 1 << KBIG
        z = (-c * pow(ap, -1, M)) % M          # 2-adic point: u = z makes it vanish
        t = (r - z) % (1 << A)
        if t != 0:
            v = v2_int(t) - e
            return ('c', float(v if h == 'v2' else math.floor(v / 3)))
        return ('fv2' if h == 'v2' else 'frun', z, A - e)
    if h in ('m', 'gate'):
        j, mod, rr = int(p_[1]), int(p_[2]), int(p_[3])
        st, p, q, e = orb[j]
        if st == 'stop': return ('c', 0.0)
        if st == 'undet': return ('undet',)
        kbits = mod.bit_length() - 1
        if A - e < kbits: return ('undet',)
        val = ((p * r + q) >> e) % mod
        return ('c', 1.0 if val == rr else 0.0)
    return ('undet',)

def _log_terms_bound(terms, umin):
    """terms: list of (coef, p, q, e) meaning coef*log2((p u + q)/2^e). Upper and lower bound over u >= umin."""
    lead = sum(c for c, p, q, e in terms)
    hi = lo = 0.0
    for c, p, q, e in terms:
        # log2(p u + q) - e = log2(u) + log2(p + q/u) - e ; t = 1/u in (0, 1/umin]
        g0 = math.log2(p); g1 = math.log2(p + q / umin) if p + q / umin > 0 else -1e9
        a, b = min(g0, g1), max(g0, g1)
        if c >= 0: hi += c * (b - e); lo += c * (a - e)
        else: hi += c * (a - e); lo += c * (b - e)
    if abs(lead) < 1e-12: return lo, hi, True
    if lead > 0: return lo + lead * math.log2(umin), float('inf'), False
    return float('-inf'), hi + lead * math.log2(umin), False

def sym_delta(comp, mp, r, A, umin):
    """bounds on comp(P(u)) - comp(u) over the class. returns (lo, hi) or None if undetermined."""
    jneed = max(_jof(f) for f in comp)
    orb = affine_orbit(mp, r, A, jneed + 1)
    if orb[1][0] != 'ok': return None
    shifted = orb[1:]                                 # orbit of P(u), expressed in u
    logs, const, fr = [], 0.0, {}
    for f, w in comp.items():
        for sign, ob in ((+1, shifted), (-1, orb)):
            s = sym_feature(f, ob + [('undet', 0, 0, 0)] * 2, r, A)
            if s[0] == 'undet': return None
            if s[0] == 'c': const += sign * w * s[1]
            elif s[0] == 'log': logs.append((sign * w, s[1], s[2], s[3]))
            else:
                key = s[1]
                fr.setdefault(key, []).append((sign * w, s[0], s[2]))
    lo, hi, _ = _log_terms_bound(logs, umin)
    lo += const; hi += const
    # free valuation variables V >= 0 at each 2-adic point z
    for key, lst in fr.items():
        kappa = sum(w for w, kind, c0 in lst if kind == 'fv2') + sum(w / 3.0 for w, kind, c0 in lst if kind == 'frun')
        if kappa > 1e-12: return (lo, float('inf'))
        vals = []
        for V in range(0, 6):
            vals.append(sum(w * ((c0 + V) if kind == 'fv2' else math.floor((c0 + V) / 3.0)) for w, kind, c0 in lst))
        if kappa < -1e-12: lo2 = float('-inf')
        else: lo2 = min(vals)
        hi += max(vals[:3]) if kappa < -1e-12 else max(vals); lo = lo + lo2 if lo2 != float('-inf') else float('-inf')
    return (lo, hi)

def sym_verify(prog, mp, Amax=30, U0=1 << 16, delta=1e-6, max_classes=200000):
    """prove comp-wise lexicographic decrease on every class u = r mod 2^A (u >= U0), refining undetermined classes.
    returns dict(proved_measure, unresolved=[(r, A, reason)], failed=[...])"""
    a0 = mp.a0
    stack = [(r, a0) for r in range(1 << a0)]
    proved = 0.0; dom_meas = 0.0; unresolved = []; failed = []; nclass = 0
    while stack:
        r, A = stack.pop(); nclass += 1
        if nclass > max_classes: unresolved.append((r, A, 'budget')); continue
        meas = 2.0 ** (-A)
        # domain membership of the class
        if mp.kind == 'G' or mp.kind == 'T':
            o = affine_orbit(mp, r, A, 1)
            if o[1][0] == 'stop': continue
            if o[1][0] == 'undet':
                if A >= Amax: unresolved.append((r, A, 'dom')); dom_meas += meas; continue
                stack += [(r, A + 1), (r + (1 << A), A + 1)]; continue
            # is P(u) in the domain on the whole class?
            o2 = affine_orbit(mp, r, A, 2)
            if o2[2][0] == 'stop': continue     # P(u) leaves the domain: chain stops, no condition
            if o2[2][0] == 'undet':
                if A >= Amax: unresolved.append((r, A, 'next')); dom_meas += meas; continue
                stack += [(r, A + 1), (r + (1 << A), A + 1)]; continue
        dom_meas += meas
        umin = max(U0, r if r > 0 else (1 << A))
        decided = False
        for comp in prog['comps']:
            bd = sym_delta({f: coef(w) for f, w in comp.items()}, mp, r, A, umin)
            if bd is None: break
            lo, hi = bd
            if hi < -delta: proved += meas; decided = True; break
            if lo > 1e-12: failed.append((r, A)); decided = True; break
            if abs(lo) <= 1e-12 and abs(hi) <= 1e-12: continue      # exactly constant zero: next component
            break
        if decided: continue
        if A >= Amax: unresolved.append((r, A, 'undecided')); continue
        dom_meas -= meas
        stack += [(r, A + 1), (r + (1 << A), A + 1)]
    return {'proved': proved, 'dom': dom_meas, 'unresolved': unresolved, 'failed': failed, 'nclass': nclass}
