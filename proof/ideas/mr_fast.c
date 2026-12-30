/* mr_fast.c: as mr_exact.c, but the last loop (over l_{r-2}) uses a 12-bit index of u_K and thresholds:
   a configuration matters only if total > thr(S) = min(best, T(S)) - 1, T(S) = (W + S)/(delta-1), where
   W = max (delta-1) total - S so far; this needs a zero run z = j - s >= need(l) at bit s, and for need >= 12
   (s >= 64) the low 12 bits of the window's high half Dh - Xh + f (f in {-2..1}) must vanish, so
   key(pi) = bits [pi, pi+12) of u_K must equal Dh + f (mod 2^12), pi = s - P - l.  A pre-pass with every
   l = 1 sets the thresholds.  Outputs M_r and the pairs above the thresholds (enough for M_r and W).

   Exact M_r(N) = max over odd n < 2^N of k_0 + ... + k_{r-1} (r consecutive climbs), by the residue DFS of
   mr_residue.py (generalised Lemma 7), with 128-bit windows and an exact big-number fallback.

   C_r = sum_{t<=r-2} 2^{P_t} u_{K_t} (1 - 2^{l_t}),  u_K = 3^{-K} (2-adic), s = max(N - k0, 1);
   an odd n < 2^N with these climbs/falls exists iff C_r mod 2^{P_{r-1}} < 2^s; best last climb
   = j - P_{r-2} - l_{r-2}, j = lowest 1-bit of C_r at or above s.  l_t ranges over 1..max(s-P_t,0) and
   the single value j(C_t + 2^{P_t} u_{K_t}, s) - P_t (any other l_t makes the next climb 0).

   Window: bits [p, p+128) of C (p = max(s-64,0)) = sum of +-(bits of each shifted u) + carry c,
   c in [-nneg, npos-1]; bits s.. are certain iff low64 in [nneg, 2^64 - npos]; otherwise, or if the
   64 bits from s are all 0, the exact fallback recomputes C mod 2^B.

   usage: mr_exact r N1 [N2 ...]     prints  N M_r(N) M_r-N  pairs(S:maxK ...)  argmax(k0 l0 k1 ... a)  stats */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef uint64_t u64;
typedef unsigned __int128 u128;

static int L, B, KMAX, R, NN;
static u64 **U;
static long fallbacks, nodes, leaves;
static int best;
#define SMAXP 4096
static int pairs[SMAXP];
struct term { long e; int K; int sgn; };
static struct term TM[256];
static int nt, npos, nneg;
static int cfg[256], ncfg, bestcfg[256], nbest;
static u64 *tmpC;
static double Wbest; static const double DM1 = 0.5849625007211562; static int PREPASS;
static int **IDXS, **IDXP; static int PIMAX; static long lookups, hits;
#define KB 12
#define KN (1 << KB)

static void die(const char *m) { fprintf(stderr, "FATAL: %s\n", m); exit(2); }

static void make_u(void) {
    U = malloc(sizeof(u64 *) * (KMAX + 1));
    for (int K = 0; K <= KMAX; K++) U[K] = calloc(L, sizeof(u64));
    U[0][0] = 1;
    const u64 INV3 = 0xAAAAAAAAAAAAAAABULL;
    for (int K = 1; K <= KMAX; K++) {          /* U[K] = U[K-1] / 3 (2-adic, mod 2^B) */
        u64 c = 0;
        for (int i = 0; i < L; i++) {
            u64 xi = U[K - 1][i];
            u64 v = xi - c, b = xi < c;
            u64 yi = v * INV3;
            u128 t = (u128)yi * 3;
            c = (u64)(t >> 64) + b;
            U[K][i] = yi;
        }
    }
}

static inline u128 get128(const u64 *u, long p) {
    if (p >= 0) {
        long q = p >> 6; int r = p & 63;
        u64 a = q < L ? u[q] : 0, b = q + 1 < L ? u[q + 1] : 0, c = q + 2 < L ? u[q + 2] : 0;
        u64 lo, hi;
        if (r == 0) { lo = a; hi = b; }
        else { lo = (a >> r) | (b << (64 - r)); hi = (b >> r) | (c << (64 - r)); }
        return ((u128)hi << 64) | lo;
    } else {
        long m = -p;
        if (m >= 128) return 0;
        u128 w = ((u128)u[1] << 64) | u[0];
        return w << m;
    }
}

static inline int ctz128(u128 x) {
    u64 lo = (u64)x;
    if (lo) return __builtin_ctzll(lo);
    u64 hi = (u64)(x >> 64);
    if (hi) return 64 + __builtin_ctzll(hi);
    return 128;
}

/* exact: C = sum of terms mod 2^B; lowest 1-bit at or above s */
static long jbit_exact(long s) {
    fallbacks++;
    memset(tmpC, 0, sizeof(u64) * L);
    for (int t = 0; t < nt; t++) {
        long e = TM[t].e; const u64 *u = U[TM[t].K];
        long q = e >> 6; int r = e & 63;
        if (TM[t].sgn > 0) {
            u64 carry = 0;
            for (long i = q; i < L; i++) {
                long src = i - q;
                u64 w = (r == 0) ? u[src] : ((u[src] << r) | (src > 0 ? u[src - 1] >> (64 - r) : 0));
                u128 sum = (u128)tmpC[i] + w + carry;
                tmpC[i] = (u64)sum; carry = (u64)(sum >> 64);
            }
        } else {
            u64 borrow = 0;
            for (long i = q; i < L; i++) {
                long src = i - q;
                u64 w = (r == 0) ? u[src] : ((u[src] << r) | (src > 0 ? u[src - 1] >> (64 - r) : 0));
                u128 d = (u128)tmpC[i] - w - borrow;
                tmpC[i] = (u64)d; borrow = (u64)((d >> 64) & 1);
            }
        }
    }
    long q = s >> 6; int r = s & 63;
    u64 first = tmpC[q] >> r;
    if (r && first) return s + __builtin_ctzll(first);
    if (!r && first) return s + __builtin_ctzll(first);
    for (long i = q + 1; i < L; i++)
        if (tmpC[i]) { long j = 64 * i + __builtin_ctzll(tmpC[i]); if (j > B - 256) die("precision"); return j; }
    die("precision (C = 0 mod 2^B above s)");
    return -1;
}

/* j for the current term list, given its window W at base p */
static int FORCE_EXACT = 0;
static inline long jbit_w(u128 W, long s, long p) {
    if (FORCE_EXACT) return jbit_exact(s);
    if (p > 0) {
        u64 lo = (u64)W;
        if (lo < (u64)nneg || lo > (u64)0 - (u64)npos) return jbit_exact(s);
    }
    u64 hi = (u64)(W >> (s - p));
    if (hi) return s + __builtin_ctzll(hi);
    return jbit_exact(s);
}

static inline void push(long e, int K, int sgn) {
    if (K > KMAX) die("K > KMAX");
    TM[nt].e = e; TM[nt].K = K; TM[nt].sgn = sgn; nt++;
    if (sgn > 0) npos++; else nneg++;
}
static inline void pop(void) { nt--; if (TM[nt].sgn > 0) npos--; else nneg--; }

static inline long thr(int S) {
    double T = (Wbest + S) / DM1 - 1e-6;
    long t = (long)T; if (t > best) t = best;
    return t - 1;
}
static void build_index(int K) {
    int *cnt = calloc(KN + 1, sizeof(int));
    int *pos = malloc(sizeof(int) * PIMAX);
    for (int pi = 0; pi < PIMAX; pi++) cnt[((u64)get128(U[K], pi) & (KN - 1)) + 1]++;
    for (int v = 0; v < KN; v++) cnt[v + 1] += cnt[v];
    int *st = malloc(sizeof(int) * (KN + 1)); memcpy(st, cnt, sizeof(int) * (KN + 1));
    for (int pi = 0; pi < PIMAX; pi++) { int key = (u64)get128(U[K], pi) & (KN - 1); pos[cnt[key]++] = pi; }
    free(cnt); IDXS[K] = st; IDXP[K] = pos;
}
static inline void leaf(long l, long P, int K, int SL, long s, long p, u128 WD) {
    push(P + l, K, -1);
    u128 W = WD - get128(U[K], p - P - l);
    long j = jbit_w(W, s, p);
    long kmax = j - P - l;
    if (kmax >= 1) {
        leaves++;
        long tot = K + kmax; int S = SL + (int)l;
        if (S < SMAXP && tot > pairs[S]) pairs[S] = (int)tot;
        double w = DM1 * tot - S; if (w > Wbest) Wbest = w;
        if (tot > best) { best = (int)tot; cfg[ncfg] = (int)l; memcpy(bestcfg, cfg, sizeof(int) * (ncfg + 1)); bestcfg[ncfg + 1] = (int)kmax; nbest = ncfg + 2; }
    }
    pop();
}
static void dfs(int t, long P, int K, int SL, long s, long p, u128 WC) {
    nodes++;
    push(P, K, +1);
    u128 WD = WC + get128(U[K], p - P);
    long jD = jbit_w(WD, s, p);
    long lmax = s - P > 0 ? s - P : 0;
    long lspec = jD - P > lmax ? jD - P : -1;
    if (PREPASS) { lspec = -1; if (lmax > 1) lmax = 1; }
    if (t == R - 2 && !PREPASS) {
        if (lspec > 0) leaf(lspec, P, K, SL, s, p, WD);
        long base = cfg[0] + s, ld = 0;
        for (long l = 1; l <= lmax; l++) {
            long need = thr(SL + (int)l) - base + SL + l + 1;
            if (p > 0 && need >= KB) break;
            ld = l; leaf(l, P, K, SL, s, p, WD);
        }
        if (ld < lmax) {
            if (!IDXS[K]) build_index(K);
            u64 Dh = (u64)(WD >> 64);
            long pimax = s - P - (ld + 1);
            if (pimax >= PIMAX) die("PIMAX");
            for (int f = -2; f <= 1; f++) {
                int key = (int)((Dh + (u64)(int64_t)f) & (KN - 1));
                lookups++;
                for (int i = IDXS[K][key]; i < IDXS[K][key + 1]; i++) {
                    int pi = IDXP[K][i];
                    if (pi > pimax) break;
                    hits++;
                    leaf(s - P - pi, P, K, SL, s, p, WD);
                }
            }
        }
        pop();
        return;
    }
    for (long l = 1; ; l++) {
        if (l > lmax) { if (lspec < 0) break; l = lspec; lspec = -1; }
        push(P + l, K, -1);
        u128 W = WD - get128(U[K], p - P - l);
        long j = jbit_w(W, s, p);
        long kmax = j - P - l;
        if (kmax >= 1) {
            cfg[ncfg++] = (int)l;
            if (t == R - 2) {
                leaves++;
                long tot = K + kmax;
                int S = SL + (int)l;
                if (S < SMAXP && tot > pairs[S]) pairs[S] = (int)tot;
                if (tot > best) {
                    best = (int)tot;
                    memcpy(bestcfg, cfg, sizeof(int) * ncfg);
                    bestcfg[ncfg] = (int)kmax; nbest = ncfg + 1;
                }
            } else {
                for (long k = 1; k <= kmax; k++) {
                    cfg[ncfg++] = (int)k;
                    dfs(t + 1, P + l + k, K + (int)k, SL + (int)l, s, p, W);
                    ncfg--;
                }
            }
            ncfg--;
        }
        pop();
    }
    pop();
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: mr_exact r N...\n"); return 1; }
    R = atoi(argv[1]);
    if (getenv("FORCE_EXACT")) FORCE_EXACT = 1;
    const double D = 1.5849625007211562;
    for (int ai = 2; ai < argc; ai++) {
        NN = atoi(argv[ai]);
        double geo = 0, dp = 1;
        for (int i = 0; i < R; i++) { geo += dp; dp *= D; }
        KMAX = (int)(NN * geo) + 4;
        double pb = 0; dp = D;
        for (int i = 1; i <= R; i++) { pb += 2 * NN * dp + 4; dp *= D; }
        B = (((int)pb + 512) / 64 + 1) * 64; L = B / 64;
        make_u();
        tmpC = malloc(sizeof(u64) * L);
        best = 0; Wbest = 0; fallbacks = nodes = leaves = lookups = hits = 0; memset(pairs, 0, sizeof(pairs));
        PIMAX = NN + 2;
        IDXS = calloc(KMAX + 1, sizeof(int *)); IDXP = calloc(KMAX + 1, sizeof(int *));
        clock_t c0 = clock();
        for (PREPASS = 1; PREPASS >= 0; PREPASS--)
        for (int k0 = 1; k0 <= NN; k0++) {
            long s = NN - k0 > 1 ? NN - k0 : 1;
            long p = s >= 64 ? s - 64 : 0;
            nt = npos = nneg = 0; ncfg = 0;
            cfg[ncfg++] = k0;
            dfs(0, 0, k0, 0, s, p, 0);
        }
        double sec = (double)(clock() - c0) / CLOCKS_PER_SEC;
        printf("N %d M%d %d excess %d pairs", NN, R, best, best - NN);
        for (int S = 0; S < SMAXP; S++) if (pairs[S]) printf(" %d:%d", S, pairs[S]);
        printf(" argmax");
        for (int i = 0; i < nbest; i++) printf(" %d", bestcfg[i]);
        printf(" W %.4f nodes %ld leaves %ld lookups %ld hits %ld fallbacks %ld sec %.2f\n", Wbest, nodes, leaves, lookups, hits, fallbacks, sec);
        fflush(stdout);
        for (int K = 0; K <= KMAX; K++) { free(U[K]); if (IDXS[K]) { free(IDXS[K]); free(IDXP[K]); } }
        free(IDXS); free(IDXP);
        free(U); free(tmpC);
    }
    return 0;
}
