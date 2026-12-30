"""Lemma 9 with the best split (agent "math", experiment; not in the checker).
verify_cycles.rule_out (and chain_multi.rule_out) bound 1/n_J by 1/n_0 when the target tf <= 71 (set A) and by
1/(2^tf - 1) otherwise (sum E), then use n_0 < (1 + |A|)/(Lambda - E).  Since n_J >= n_0 for every J, any J may be moved
from E to A; the bound is valid for every split.  When some tf is just above 71, E can reach Lambda ('E >= Lambda'), and
moving the largest E-terms into A then helps.  Here every prefix of the E-terms (sorted, largest first) is tried and the
smallest bound is kept.  Same chain, targets and rounds as chain_multi.rule_out otherwise.
usage: python3 lemma9_split.py m_min m_max [--modes=base,plain,joint]"""
import sys
from fractions import Fraction as Fr
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm
import eval_q43 as ev
v = cm.v


def rule_out_split(m, K, tabs, joint=None, rounds_max=20):
    eta_lo = cm.eta_lo_of(K)
    lam = eta_lo * v.LN2_LO
    hi = Fr(m) / lam
    hist = []
    for rounds in range(rounds_max):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (cm.SC - 10)
        G = cm.chain(X0, m, tabs, joint)
        tot = sum(G)
        hist.append(dict(round=rounds, x0=X0 / 2**64, sumK=tot / (K * cm.ONE)))
        if K * cm.ONE >= tot:
            return "sum", hist
        A, terms, S = 0, [], 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * cm.ONE - S
            tf = num // (v.GEOM[m - J] * cm.ONE) if num > 0 else 0
            tf = max(tf, cm.target(K, S, J, m, G, tabs, joint))
            if tf <= 71:
                A += 1
            else:
                terms.append(Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095))
        terms.sort(reverse=True)
        E = sum(terms, Fr(0))
        best, moved = None, 0
        for t in range(len(terms) + 1):          # move the t largest E-terms into A
            if t:
                E -= terms[t - 1]
            if lam > E:
                b = (1 + A + t) / (lam - E)
                if best is None or b < best:
                    best, moved = b, t
        if best is None:
            return "none(E>=Lambda)", hist
        hist[-1].update(n0_over_2_71=float(best / 2**71), moved=moved, A=A)
        if best <= v.LO:
            return "n0", hist
        if best >= hi:
            return "none(stuck)", hist
        hi = best
    return "none(rounds)", hist


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    m_min, m_max = int(args[0]), int(args[1])
    modes = ['base', 'plain', 'joint']
    for a in sys.argv:
        if a.startswith('--modes='):
            modes = a[8:].split(',')
    m2 = cm.load_m2(extra_path=ev.SNAP)
    m3, J = ev.load_m3()
    print(f"Lemma 9 with the best split; M_2 snapshot ({len(m2[0])} pts), M_3 {len(m3[0])} pts", flush=True)
    for m in range(m_min, m_max + 1):
        row = []
        for mode in modes:
            tabs = {2: m2} if mode == 'base' else {2: m2, 3: m3}
            verdict, hist = rule_out_split(m, cm.Q43, tabs, joint=J if mode == 'joint' else None)
            h = hist[-1]
            extra = f", n0 < {h['n0_over_2_71']:.3g} 2^71, moved {h['moved']}" if 'n0_over_2_71' in h else ""
            row.append(f"{mode}: {verdict:<15s} sum/K {hist[0]['sumK']:8.4f} -> {h['sumK']:8.4f} ({len(hist)} rd{extra})")
        print(f"m = {m}: " + " | ".join(row), flush=True)
