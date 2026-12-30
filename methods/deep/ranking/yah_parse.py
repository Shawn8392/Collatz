# Parse the published proof logs of Yolcu-Aaronson-Heule (github.com/emreyolcu/rewriting-collatz, proofs/*.log)
# and analyse every stage's interpretation restricted to canonical binary strings  / x_1..x_k .
# Alphabet (README): a=f (binary 0), b=t (binary 1), c='/' (leading 1), d='.' (end), e,f,g = ternary 0,1,2.
# Usage: python3 -I yah_parse.py <dir with *.log>
import sys, os, re, itertools
import numpy as np
from fractions import Fraction

NEG = None  # arctic -infinity

def parse_matrix_block(lines, d, arctic):
    # lines: d lines; each line has a matrix group and a vector group delimited by one of / | \ [ ]
    M = []; v = []
    for ln in lines:
        body = ln.split(':', 1)[1] if ln.lstrip().startswith('[') and ':' in ln[:6] else ln
        pos = [i for i, ch in enumerate(body) if ch in '/|\\[]']
        if len(pos) < 4:
            raise ValueError('bad line: %r' % ln)
        a, b, c2, e = pos[0], pos[1], pos[2], pos[3]
        content = body[a+1:b]
        w = (len(content) + 1) // d - 1
        row = []
        for j in range(d):
            tok = content[j*(w+1): j*(w+1)+w].strip()
            row.append((NEG if arctic else 0) if tok in ('', '-') else int(tok))
        M.append(row)
        tok = body[c2+1:e].strip()
        v.append((NEG if arctic else 0) if tok in ('', '-') else int(tok))
    return M, v

def parse_log(path):
    L = open(path).read().split('\n')
    stages = []
    i = 0
    header_rev = L[0].startswith('Rewriting system (reversed)')
    while i < len(L):
        m = re.match(r'(Natural|Arctic|Tropical): dimension (\d+)', L[i])
        if m:
            kind = m.group(1); d = int(m.group(2)); arctic = kind != 'Natural'
            interp = {}
            j = i + 1
            while j < len(L) and not L[j].startswith('[a]'):
                j += 1
            for sym in 'abcdefg':
                while j < len(L) and not L[j].startswith('[%s]:' % sym):
                    j += 1
                if j >= len(L): break
                block = L[j:j+d]
                interp[sym] = parse_matrix_block(block, d, arctic)
                j += d
            # removed rules
            k = j
            while k < len(L) and not L[k].startswith('Relatively'):
                k += 1
            removed = []
            k += 1
            while k < len(L) and L[k].startswith('  '):
                removed.append(L[k].strip()); k += 1
            stages.append(dict(kind=kind, d=d, interp=interp, removed=removed))
            i = k
        else:
            i += 1
    return header_rev, stages

def homog(M, v):
    d = len(M)
    D = np.zeros((d+1, d+1), dtype=object)
    for r in range(d):
        for c in range(d):
            D[r, c] = M[r][c]
        D[r, d] = v[r]
    D[d, d] = 1
    return D

def mprod(A, B):
    return np.dot(A, B)

def specrad(A):
    return max(abs(np.linalg.eigvals(np.array(A, dtype=float))))

def natural_binary_series(st, rev):
    I = st['interp']
    D = {s: homog(*I[s]) for s in I}
    dd = st['d']
    e1 = np.zeros(dd+1, dtype=object); e1[0] = 1
    ez = np.zeros(dd+1, dtype=object); ez[dd] = 1
    # canonical string (original orientation): c x_1 ... x_k d   (x_1 = MSB after the leading 1)
    # logs of reversed systems interpret the reversed string: d x_k ... x_1 c
    def F(bits):  # bits = MSB-first digits after the leading 1
        syms = ['c'] + ['b' if t else 'a' for t in bits] + ['d']
        if rev: syms = syms[::-1]
        vec = ez.copy()
        for s in reversed(syms):
            vec = D[s].dot(vec)
        return vec[0]
    return F, D

def analyse(path):
    rev, stages = parse_log(path)
    out = []
    for si, st in enumerate(stages):
        if st['kind'] != 'Natural':
            out.append('  stage %d: %s dim %d (max-plus: values grow at most linearly in length); removes %s' % (si+1, st['kind'], st['d'], st['removed']))
            continue
        F, D = natural_binary_series(st, rev)
        Sab = D['a'] + D['b']
        rho_sum = specrad(Sab); rho_a = specrad(D['a']); rho_b = specrad(D['b'])
        # exact sums over all k-bit strings
        sums = []
        for k in range(0, 13):
            s = 0
            for bits in itertools.product((0, 1), repeat=k):
                s += F(bits)
            sums.append(s)
        mx = [max(F(bits) for bits in itertools.product((0, 1), repeat=k)) for k in range(0, 13)]
        ones = [F((1,)*k) for k in range(0, 25, 4)]
        zeros = [F((0,)*k) for k in range(0, 25, 4)]
        out.append('  stage %d: natural dim %d removes %s\n     rho(D_0+D_1)=%.4f rho(D_0)=%.4f rho(D_1)=%.4f\n     sum_k F (k=0..12): %s\n     max_k F: %s\n     F(1^k),k=0,4..24: %s   F(0^k): %s' % (
            si+1, st['d'], st['removed'], rho_sum, rho_a, rho_b, sums, mx, ones, zeros))
    return rev, out

if __name__ == '__main__':
    dr = sys.argv[1]
    for fn in sorted(os.listdir(dr)):
        if not fn.endswith('.log'): continue
        try:
            rev, out = analyse(os.path.join(dr, fn))
        except Exception as ex:
            print(fn, 'PARSE ERROR', ex); continue
        print('== %s (reversed=%s)' % (fn, rev))
        for o in out: print(o)
