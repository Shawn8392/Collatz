/* Fast exact M_3(N) (and the joint pairs) — same lemma as mr_exact.c, with the last loop (over l1) replaced,
   for l1 >= 1 with s - P1 - l1 >= 0 and s >= 64, by a lookup in a 16-bit index of u_{K1}:
   bits [s, s+16) of C2 = high half of the window at p = s-64 = Dh - Xh + f (mod 2^64), f in {-2,-1,0,1}
   (Xh = bits [pi, pi+64) of u_{K1}, pi = s - P1 - l1), so a zero run of >= 16 bits at s forces
   key(pi) = bits [pi, pi+16) of u_{K1} in {Dh + f mod 2^16}.  A config can raise the max b or the joint value
   W = max_S (delta-1) pairs[S] - S only if its total > thr(S) = min(b, T(S)), T(S) = (W + S)/(delta-1),
   i.e. only if its zero run z = j - s exceeds thr(S) - (k0 + s) + l0 + l1.  l1 whose requirement is below 16
   bits, the special l1, s < 64 and P1 >= s are evaluated directly (exact, as in mr_exact.c).
   Loops are ordered by K1 = k0 + k1 so that one index (for u_{K1}) is live at a time.
   usage: mr3_fast N...   output like mr_exact (pairs only for configurations above the thresholds:
   every S not listed, or listed with a smaller value, has (delta-1) maxK(S) - S <= W).  */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
typedef uint64_t u64;
typedef unsigned __int128 u128;
static int L, B, KMAX, NN;
static u64 **U;
static long fallbacks, triples, evals;
static int best;
#define SMAXP 8192
static int pairs[SMAXP];
static double Wbest;              /* max (delta-1) total - S found so far (double: only used for pruning, with slack) */
static const double DM1 = 0.5849625007211562;
struct term { long e; int K; int sgn; };
static struct term TM[8]; static int nt, npos, nneg;
static u64 *tmpC;
static int bestcfg[8];
static void die(const char *m) { fprintf(stderr, "FATAL: %s\n", m); exit(2); }
static void make_u(void) {
    U = malloc(sizeof(u64 *) * (KMAX + 1));
    for (int K = 0; K <= KMAX; K++) U[K] = calloc(L, sizeof(u64));
    U[0][0] = 1;
    const u64 INV3 = 0xAAAAAAAAAAAAAAABULL;
    for (int K = 1; K <= KMAX; K++) {
        u64 c = 0;
        for (int i = 0; i < L; i++) {
            u64 xi = U[K - 1][i], v = xi - c, b = xi < c, yi = v * INV3;
            u128 t = (u128)yi * 3; c = (u64)(t >> 64) + b; U[K][i] = yi;
        }
    }
}
static inline u128 get128(const u64 *u, long p) {
    if (p >= 0) {
        long q = p >> 6; int r = p & 63;
        u64 a = q < L ? u[q] : 0, b = q + 1 < L ? u[q + 1] : 0, c = q + 2 < L ? u[q + 2] : 0, lo, hi;
        if (r == 0) { lo = a; hi = b; } else { lo = (a >> r) | (b << (64 - r)); hi = (b >> r) | (c << (64 - r)); }
        return ((u128)hi << 64) | lo;
    }
    long m = -p; if (m >= 128) return 0;
    return (((u128)u[1] << 64) | u[0]) << m;
}
static long jbit_exact(long s) {
    fallbacks++;
    memset(tmpC, 0, sizeof(u64) * L);
    for (int t = 0; t < nt; t++) {
        long e = TM[t].e; const u64 *u = U[TM[t].K]; long q = e >> 6; int r = e & 63;
        u64 cb = 0;
        for (long i = q; i < L; i++) {
            long src = i - q;
            u64 w = (r == 0) ? u[src] : ((u[src] << r) | (src > 0 ? u[src - 1] >> (64 - r) : 0));
            if (TM[t].sgn > 0) { u128 sm = (u128)tmpC[i] + w + cb; tmpC[i] = (u64)sm; cb = (u64)(sm >> 64); }
            else { u128 d = (u128)tmpC[i] - w - cb; tmpC[i] = (u64)d; cb = (u64)((d >> 64) & 1); }
        }
    }
    long q = s >> 6; int r = s & 63;
    u64 first = tmpC[q] >> r;
    if (first) return s + __builtin_ctzll(first);
    for (long i = q + 1; i < L; i++)
        if (tmpC[i]) { long j = 64 * i + __builtin_ctzll(tmpC[i]); if (j > B - 256) die("precision"); return j; }
    die("precision"); return -1;
}
static inline long jbit_w(u128 W, long s, long p) {
    if (p > 0) { u64 lo = (u64)W; if (lo < (u64)nneg || lo > (u64)0 - (u64)npos) return jbit_exact(s); }
    u64 hi = (u64)(W >> (s - p));
    if (hi) return s + __builtin_ctzll(hi);
    return jbit_exact(s);
}
static inline void push(long e, int K, int sgn) { if (K > KMAX) die("K > KMAX"); TM[nt].e = e; TM[nt].K = K; TM[nt].sgn = sgn; nt++; if (sgn > 0) npos++; else nneg++; }
static inline void pop(void) { nt--; if (TM[nt].sgn > 0) npos--; else nneg--; }
static inline long thr(int S) {        /* a total <= thr(S) can raise neither best nor Wbest */
    double T = (Wbest + S) / DM1 - 1e-6;   /* total > T needed to raise W; use floor with slack (safe: smaller thr) */
    long t = (long)T; if (t > best) t = best;
    return t - 1;                       /* one unit of extra slack */
}
static inline void record(long tot, int S, int k0, int l0, int k1, int l1, long k2) {
    evals++;
    if (S < SMAXP && tot > pairs[S]) pairs[S] = (int)tot;
    if (tot > best) { best = (int)tot; bestcfg[0] = k0; bestcfg[1] = l0; bestcfg[2] = k1; bestcfg[3] = l1; bestcfg[4] = (int)k2; }
    double w = DM1 * tot - S; if (w > Wbest) Wbest = w;
}
/* evaluate one l1 for the triple whose D1-terms are on the stack (window WD at p); returns nothing */
static inline void eval_l1(long l1, long P1, int K1, int k0, int l0, int k1, long s, long p, u128 WD) {
    push(P1 + l1, K1, -1);
    u128 W = WD - get128(U[K1], p - P1 - l1);
    long j = jbit_w(W, s, p);
    long k2 = j - P1 - l1;
    if (k2 >= 1) record(K1 + k2, l0 + (int)l1, k0, l0, k1, (int)l1, k2);
    pop();
}
/* per-k0 level-0 data */
static int **L0s, **KM1, *nL0;
static int *idx_start, *idx_pos;   /* index of u_{K1}: positions pi in [0, PIMAX) grouped by 16-bit key */
static int PIMAX;
static void build_index(int K1) {
    static int cnt[65537];
    memset(cnt, 0, sizeof(cnt));
    for (int pi = 0; pi < PIMAX; pi++) { u64 key = (u64)get128(U[K1], pi) & 0xFFFF; cnt[key + 1]++; }
    for (int v = 0; v < 65536; v++) cnt[v + 1] += cnt[v];
    memcpy(idx_start, cnt, sizeof(int) * 65537);
    for (int pi = 0; pi < PIMAX; pi++) { u64 key = (u64)get128(U[K1], pi) & 0xFFFF; idx_pos[cnt[key]++] = pi; }
}
static void triple(int k0, int l0, int k1, int use_index, int restrict_l1) {
    long s = NN - k0 > 1 ? NN - k0 : 1, p = s >= 64 ? s - 64 : 0;
    long P1 = l0 + k1; int K1 = k0 + k1;
    triples++;
    nt = npos = nneg = 0;
    push(0, k0, +1); push(l0, k0, -1); push(P1, K1, +1);
    u128 WD = get128(U[k0], p) - get128(U[k0], p - l0) + get128(U[K1], p - P1);
    long lmax = s - P1 > 0 ? s - P1 : 0;
    if (restrict_l1) { if (lmax >= 1) eval_l1(1, P1, K1, k0, l0, k1, s, p, WD); return; }
    long jD = jbit_w(WD, s, p);
    if (jD - P1 > lmax) eval_l1(jD - P1, P1, K1, k0, l0, k1, s, p, WD);       /* special l1 */
    if (lmax == 0) return;
    long base = k0 + s;
    if (!use_index || p == 0) { for (long l1 = 1; l1 <= lmax; l1++) eval_l1(l1, P1, K1, k0, l0, k1, s, p, WD); return; }
    /* direct for l1 whose zero-run requirement is < 16 bits */
    long l1d = 0;
    for (long l1 = 1; l1 <= lmax; l1++) {
        long need = thr(l0 + (int)l1) - base + l0 + l1 + 1;   /* z >= need is necessary */
        if (need >= 16) break;
        l1d = l1;
        eval_l1(l1, P1, K1, k0, l0, k1, s, p, WD);
    }
    if (l1d >= lmax) return;
    /* note: need(l1) is nondecreasing in l1 (thr(S) + l1 grows), so all l1 > l1d need >= 16 zero bits */
    u64 Dh = (u64)(WD >> 64);
    long pimax = s - P1 - (l1d + 1);              /* pi = s - P1 - l1 for l1 in (l1d, lmax] -> pi in [0, pimax] */
    if (pimax >= PIMAX) die("PIMAX");
    for (int f = -2; f <= 1; f++) {
        u64 key = (Dh + (u64)(int64_t)f) & 0xFFFF;
        for (int i = idx_start[key]; i < idx_start[key + 1]; i++) {
            int pi = idx_pos[i];
            if (pi > pimax) break;
            eval_l1(s - P1 - pi, P1, K1, k0, l0, k1, s, p, WD);
        }
    }
}
int main(int argc, char **argv) {
    int force_slow = getenv("SLOW") != NULL;
    /* split (agent m127): NPART processes, PART = 0..NPART-1; this one does only the K1 with K1 % NPART == PART
       in the full pass (the level-0 lists and the pre-pass are done by every part). M3 = max over the parts. */
    int npart = getenv("NPART") ? atoi(getenv("NPART")) : 1, part = getenv("PART") ? atoi(getenv("PART")) : 0;
    if (npart < 1 || part < 0 || part >= npart) die("bad PART/NPART");
    for (int ai = 1; ai < argc; ai++) {
        NN = atoi(argv[ai]);
        KMAX = (int)(NN * 5.1) + 8;
        B = ((int)(2 * NN * (1.585 + 2.513 + 3.985) + 600) / 64 + 1) * 64; L = B / 64;
        make_u(); tmpC = malloc(sizeof(u64) * L);
        best = 0; Wbest = 0; fallbacks = triples = evals = 0; memset(pairs, 0, sizeof(pairs));
        clock_t c0 = clock();
        /* level 0 for every k0: the (l0, kmax1) list */
        L0s = malloc(sizeof(int *) * (NN + 1)); KM1 = malloc(sizeof(int *) * (NN + 1)); nL0 = calloc(NN + 1, sizeof(int));
        for (int k0 = 1; k0 <= NN; k0++) {
            long s = NN - k0 > 1 ? NN - k0 : 1, p = s >= 64 ? s - 64 : 0;
            L0s[k0] = malloc(sizeof(int) * (s + 2)); KM1[k0] = malloc(sizeof(int) * (s + 2));
            nt = npos = nneg = 0; push(0, k0, +1);
            u128 W0 = get128(U[k0], p);
            long jD = jbit_w(W0, s, p);
            for (long l0 = 1; ; l0++) {
                if (l0 > s) { if (jD <= s) break; l0 = jD; }
                push(l0, k0, -1);
                long j1 = jbit_w(W0 - get128(U[k0], p - l0), s, p);
                pop();
                if (j1 - l0 >= 1) { L0s[k0][nL0[k0]] = (int)l0; KM1[k0][nL0[k0]] = (int)(j1 - l0); nL0[k0]++; }
                if (l0 >= jD && l0 > s) break;
            }
        }
        /* pre-pass: l0 = l1 = 1 (sets good thresholds), then the full pass ordered by K1 */
        for (int k0 = 1; k0 <= NN; k0++)
            if (nL0[k0] && L0s[k0][0] == 1)
                for (int k1 = 1; k1 <= KM1[k0][0]; k1++) triple(k0, 1, k1, 0, 1);
        PIMAX = NN + 2;
        idx_start = malloc(sizeof(int) * 65537); idx_pos = malloc(sizeof(int) * PIMAX);
        int K1max = 0;
        for (int k0 = 1; k0 <= NN; k0++) for (int i = 0; i < nL0[k0]; i++) if (k0 + KM1[k0][i] > K1max) K1max = k0 + KM1[k0][i];
        if (K1max > KMAX) die("K1max");
        for (int K1 = 2; K1 <= K1max; K1++) {
            if (K1 % npart != part) continue;
            int built = 0;
            for (int k0 = K1 - 1 < NN ? K1 - 1 : NN; k0 >= 1; k0--) {
                int k1 = K1 - k0;
                for (int i = 0; i < nL0[k0]; i++) {
                    if (KM1[k0][i] < k1) continue;
                    if (!built && !force_slow) { build_index(K1); built = 1; }
                    triple(k0, L0s[k0][i], k1, !force_slow, 0);
                }
            }
        }
        double sec = (double)(clock() - c0) / CLOCKS_PER_SEC;
        printf("N %d M3 %d excess %d pairs", NN, best, best - NN);
        for (int S = 0; S < SMAXP; S++) if (pairs[S]) printf(" %d:%d", S, pairs[S]);
        printf(" argmax %d %d %d %d %d", bestcfg[0], bestcfg[1], bestcfg[2], bestcfg[3], bestcfg[4]);
        printf(" W %.4f triples %ld evals %ld fallbacks %ld sec %.2f\n", Wbest, triples, evals, fallbacks, sec);
        fflush(stdout);
        for (int K = 0; K <= KMAX; K++) free(U[K]);
        free(U); free(tmpC);
        for (int k0 = 1; k0 <= NN; k0++) { free(L0s[k0]); free(KM1[k0]); }
        free(L0s); free(KM1); free(nL0); free(idx_start); free(idx_pos);
    }
    return 0;
}
