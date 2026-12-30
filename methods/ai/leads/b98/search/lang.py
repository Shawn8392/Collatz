# lang.py (agent b98search): the real-side language L_sigma as an automaton, from the kneading sequence alpha(sigma).
# X_alpha = { s : for all n, sigma^n s not in (alpha, alpha-bar) lexicographically }.
# Upper approximation X_{F_M} (forbid the words alpha[0:k]1 for alpha_k = 0, and complements, k < M): contains X_alpha.
# Lower approximation X_{F'_M} = X_{F_M} minus additionally the words alpha[0:M], alpha-bar[0:M]: contained in X_alpha.
# Both are M-step SFTs; we build the Aho-Corasick automaton, trim it to states with an infinite future, and count.
import sys
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from collections import deque
import numpy as np
from kneading import alpha_of, tm, theta, pi_val

def patterns(alpha, M, lower=False):
    P = []
    ab = [1 - c for c in alpha]
    for k in range(1, M):          # k >= 1: only words starting with 0 = alpha_0 are bounded by alpha
        if alpha[k] == 0:
            P.append(tuple(alpha[:k]) + (1,))
            P.append(tuple(ab[:k]) + (0,))
    if lower:
        P.append(tuple(alpha[:M])); P.append(tuple(ab[:M]))
    return P

class AC:
    def __init__(self, pats):
        self.ch = [[-1, -1]]; self.term = [False]
        for p in pats:
            v = 0
            for c in p:
                if self.ch[v][c] < 0:
                    self.ch[v][c] = len(self.ch); self.ch.append([-1, -1]); self.term.append(False)
                v = self.ch[v][c]
            self.term[v] = True
        n = len(self.ch); self.fail = [0] * n; self.go = [[0, 0] for _ in range(n)]
        self.bad = self.term[:]
        q = deque()
        for c in (0, 1):
            u = self.ch[0][c]
            if u >= 0: self.fail[u] = 0; self.go[0][c] = u; q.append(u)
            else: self.go[0][c] = 0
        while q:
            v = q.popleft()
            self.bad[v] = self.bad[v] or self.bad[self.fail[v]]
            for c in (0, 1):
                u = self.ch[v][c]
                if u >= 0:
                    self.fail[u] = self.go[self.fail[v]][c]; self.go[v][c] = u; q.append(u)
                else:
                    self.go[v][c] = self.go[self.fail[v]][c]
        # trim: keep non-bad states with an infinite future
        alive = [not b for b in self.bad]
        changed = True
        while changed:
            changed = False
            for v in range(n):
                if alive[v] and not any(alive[self.go[v][c]] for c in (0, 1)):
                    alive[v] = False; changed = True
        self.alive = alive

    def counts(self, N):
        """number of words of length 1..N readable from the root along alive states (= prefixes of the SFT)."""
        n = len(self.ch); idx = [v for v in range(n) if self.alive[v]]
        cur = {0: 1} if self.alive[0] else {}
        out = []
        for _ in range(N):
            nxt = {}
            for v, c in cur.items():
                for b in (0, 1):
                    u = self.go[v][b]
                    if self.alive[u]: nxt[u] = nxt.get(u, 0) + c
            cur = nxt; out.append(sum(cur.values()))
        return out

    def entropy(self, iters=20000, tol=1e-13):
        """log2 spectral radius of the alive graph, by power iteration on A + I (aperiodic), Collatz-Wielandt check."""
        n = len(self.ch); idx = [v for v in range(n) if self.alive[v]]
        pos = {v: i for i, v in enumerate(idx)}
        src, dst = [], []
        for v in idx:
            for b in (0, 1):
                u = self.go[v][b]
                if self.alive[u]: src.append(pos[v]); dst.append(pos[u])
        src = np.array(src); dst = np.array(dst); m = len(idx)
        x = np.ones(m); lam = None
        for it in range(iters):
            y = x.copy(); np.add.at(y, dst, x[src])
            s = y.sum(); y /= s
            lam_new = s / x.sum()
            if lam is not None and abs(lam_new - lam) < tol * lam and it > 200: lam = lam_new; x = y; break
            lam = lam_new; x = y
        return np.log2(max(lam - 1.0, 1e-300)), m, it

def lang_entropy(alpha, M):
    up = AC(patterns(alpha, M)).entropy(); lo = AC(patterns(alpha, M, lower=True)).entropy()
    return lo[0], up[0], up[1]
