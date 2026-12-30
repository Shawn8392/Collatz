/* Exact M_r(N) = max over odd n < 2^N of k_0 + ... + k_{r-1} (r consecutive climbs), by the residue DFS of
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

static void dfs(int t, long P, int K, int SL, long s, long p, u128 WC) {
    nodes++;
    push(P, K, +1);
    u128 WD = WC + get128(U[K], p - P);
    long jD = jbit_w(WD, s, p);
    long lmax = s - P > 0 ? s - P : 0;
    long lspec = jD - P > lmax ? jD - P : -1;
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
        best = 0; fallbacks = nodes = leaves = 0; memset(pairs, 0, sizeof(pairs));
        clock_t c0 = clock();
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
        printf(" nodes %ld leaves %ld fallbacks %ld sec %.2f\n", nodes, leaves, fallbacks, sec);
        fflush(stdout);
        for (int K = 0; K <= KMAX; K++) free(U[K]);
        free(U); free(tmpC);
    }
    return 0;
}
