/* fastM3B.c -- exact M_3(N) with a K1-outer loop order: the second engine of the m = 128 push.  Written
 * separately from fastM3.c (no shared code); the mathematics is the same (see the header of fastM3.c):
 *   u_K = 3^-K in Z_2, C = u_k0 - 2^l0 u_k0 + 2^L1 u_K1 - 2^Q u_K1 (K1 = k0+k1, L1 = l0+k1, Q = L1+l1), s = N-k0,
 *   z = zero run of C from bit s; (k0,l0,k1,l1) is realised by an odd a < 2^s iff Q+1 <= s or z >= Q+1-s,
 *   and then the best total is N - t + z (t = l0 + l1), reached by a = C mod 2^s.
 *   V(k,h) = bits [N-k-h, N-k-h+32) of u_k; bits [s,s+32) of C = V(k0,0) - V(k0,l0) + V(K1,l0) - V(K1,t) + e,
 *   e in {-2,-1,0,1}.
 * Loop: for each K1 (threads take K1 = 2, 3, ...), a table (bitmap of the low r bits, smeared over the four e,
 * plus chained buckets) of G(t) = V(K1,t), t = 2 .. N-K1+31, and one entry G = 0 that stands for every
 * t >= N-K1+32 (there the window of 2^Q u_K1 at s is 0).  Then for each k0 < K1 and l0 = 1 .. N+32-K1
 * (L1 <= s+32; l0 <= s+32 follows from k0 < K1): P = V(k0,0) - V(k0,l0) + V(K1,l0) is looked up; an entry with
 * t >= l0+1 and (P - G) mod 2^m in {0,1,2,-1}, m = min(32, T+1-N+t), is decided by computing C in full.
 * For the G = 0 entry, D = C + 2^Q u_K1 is computed in full and t = N - K1 + z(D) (if z(D) >= 32) is decided.
 * Other ranges (the rest of the configurations with total > T >= N+1):
 *   L1 >= s+33 needs z(A) >= 33, A = u_k0 - 2^l0 u_k0 (a = A mod 2^s forced): every (k0, l0 <= s+32) is tested;
 *   l0 >= s+33 needs z(u_k0) >= 33 (a = u_k0 mod 2^s forced): every k0 is tested; k0 = N: n = 2^N - 1.
 * Forced a and records are evaluated by stepping the Collatz map T(x) = x/2, (3x+1)/2 on multi-word integers.
 *
 * usage: fastM3B [-j threads] [-r bits] [-T t0 | -E e0] N      (totals > T0 = N + e0, default e0 = 20)
 * output: M3 N=.. M=.. E=.. k0=.. l0=.. k1=.. l1=.. k2=.. a=<hex> sec=.. <stats>   or NOTFOUND (exit 3)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <pthread.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef unsigned __int128 u128;

static int N, KM, NW, WBITS;             /* u_k for k <= KM, NW words each (WBITS bits), 2 zero words below */
static u64 *ARR;
static int T0, R = 22, NT = 1;
static volatile int best;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static int bk[5]; static u64 *ba; static int ban;
static int nextK = 2;
static long c_full, c_rep, c_unreal, c_forced, c_rec;

static void fatal(const char *s) { fprintf(stderr, "FATAL: %s\n", s); exit(2); }
static inline const u64 *uk(int k) { return ARR + (size_t)k * (NW + 3) + 2; }

static inline u64 rd64(const u64 *u, long p) {     /* bits [p, p+64) of u; zero below bit 0 */
    if (p <= -128) return 0;
    long j = p >> 6; int i = (int)(p & 63);
    u128 X = ((u128)u[j + 1] << 64) | u[j];
    return (u64)(X >> i);
}
static inline u32 Vw(int k, int h) { return (u32)rd64(uk(k), (long)N - k - h); }

/* x = sum of +-(u_k << sh) mod 2^WBITS for the given terms */
static void combine(u64 *x, int nterm, const int *k, const int *sh, const int *sg) {
    __int128 cy = 0;
    for (int w = 0; w < NW; w++) {
        __int128 v = cy;
        for (int q = 0; q < nterm; q++) {
            u64 b = rd64(uk(k[q]), 64L * w - sh[q]);
            v += sg[q] > 0 ? (__int128)(u128)b : -(__int128)(u128)b;
        }
        x[w] = (u64)v;
        cy = v >> 64;
    }
}
static int zrun(const u64 *x, int s) {
    int p = s;
    while (p < WBITS && !((x[p >> 6] >> (p & 63)) & 1)) p++;
    if (p >= WBITS - 64) fatal("zero run reaches the working precision");
    return p - s;
}

/* stepping the map on a little-endian word array (capacity cap words) */
typedef struct { u64 *d; int n, cap; } num;
static void nfit(num *x, int n) { if (n > x->cap) { x->d = realloc(x->d, 8 * (size_t)n); memset(x->d + x->cap, 0, 8 * (size_t)(n - x->cap)); x->cap = n; } if (n > x->n) x->n = n; }
static int nodd(const num *x) { return (int)(x->d[0] & 1); }
static void nhalf(num *x) { for (int i = 0; i < x->n; i++) x->d[i] = (x->d[i] >> 1) | (i + 1 < x->n ? x->d[i + 1] << 63 : 0); }
static void n3p1h(num *x) {                       /* x = (3x + 1) / 2 for odd x */
    if (x->d[x->n - 1] >> 61) nfit(x, x->n + 1);
    u64 c = 1;                                    /* + 1 */
    for (int i = 0; i < x->n; i++) { u128 v = (u128)x->d[i] * 3 + c; x->d[i] = (u64)v; c = (u64)(v >> 64); }
    if (c) fatal("n3p1h overflow");
    nhalf(x);
}
static int nbits(const num *x) { for (int i = x->n - 1; i >= 0; i--) if (x->d[i]) return 64 * i + 64 - __builtin_clzll(x->d[i]); return 0; }

/* n = a 2^k0 - 1; returns climbs/falls k0 l0 k1 l1 k2 by stepping; bit length of n in *bl */
static void steps(const u64 *a, int an, int k0, int out[5], int *bl) {
    num x = {0, 0, 0};
    int q = k0 >> 6, r = k0 & 63;
    nfit(&x, an + q + 2);
    for (int i = 0; i < an; i++) {                /* x = a << k0 */
        x.d[i + q] |= a[i] << r;
        if (r) x.d[i + q + 1] |= a[i] >> (64 - r);
    }
    for (int i = 0; i < x.n; i++) if (x.d[i]--) break;   /* - 1 */
    *bl = nbits(&x);
    if (!nodd(&x)) fatal("steps: even");
    for (int j = 0; j < 3; j++) {
        int c = 0; while (nodd(&x)) { n3p1h(&x); c++; }
        out[2 * j] = c;
        if (j == 2) break;
        int f = 0; while (!nodd(&x)) { nhalf(&x); f++; if (f > 10 * WBITS) fatal("steps: zero"); }
        out[2 * j + 1] = f;
    }
    free(x.d);
}

static void take(int k0, int l0, int k1, int l1, int k2, const u64 *a, int an) {
    int o[5], bl;
    steps(a, an, k0, o, &bl);
    if (bl > N) fatal("record: n >= 2^N");
    if (o[0] != k0 || o[1] != l0 || o[2] != k1 || o[3] != l1 || o[4] != k2) fatal("record: stepping disagrees");
    int tot = k0 + k1 + k2;
    pthread_mutex_lock(&lock);
    if (tot > best) {
        best = tot; c_rec++;
        bk[0] = k0; bk[1] = l0; bk[2] = k1; bk[3] = l1; bk[4] = k2;
        free(ba); ba = malloc(8 * (size_t)an); memcpy(ba, a, 8 * (size_t)an); ban = an;
    }
    pthread_mutex_unlock(&lock);
}
static void forced(const u64 *x, int k0) {      /* a = x mod 2^s */
    int s = N - k0, an = (s + 63) / 64;
    u64 *a = calloc(an, 8); memcpy(a, x, 8 * (size_t)an);
    if (s & 63) a[an - 1] &= (1ULL << (s & 63)) - 1;
    int o[5], bl;
    steps(a, an, k0, o, &bl);
    __atomic_fetch_add(&c_forced, 1, __ATOMIC_RELAXED);
    if (bl > N || o[0] != k0) fatal("forced");
    if (o[0] + o[2] + o[4] > best) take(o[0], o[1], o[2], o[3], o[4], a, an);
    free(a);
}

static void decide(int k0, int l0, int K1, int t) {
    int s = N - k0, k1 = K1 - k0, l1 = t - l0, L1 = l0 + k1, Q = L1 + l1;
    if (k1 < 1 || l1 < 1) return;
    __atomic_fetch_add(&c_full, 1, __ATOMIC_RELAXED);
    int kk[4] = {k0, k0, K1, K1}, sh[4] = {0, l0, L1, Q}, sg[4] = {1, -1, 1, -1};
    u64 *x = malloc(8 * (size_t)NW);
    combine(x, 4, kk, sh, sg);
    int z = zrun(x, s);
    if (Q + 1 > s && z < Q + 1 - s) { __atomic_fetch_add(&c_unreal, 1, __ATOMIC_RELAXED); free(x); return; }
    int tot = N - t + z;
    if (tot > best) {
        int an = (s + 63) / 64;
        u64 *a = calloc(an, 8); memcpy(a, x, 8 * (size_t)an);
        if (s & 63) a[an - 1] &= (1ULL << (s & 63)) - 1;
        take(k0, l0, k1, l1, tot - K1, a, an);
        free(a);
    }
    free(x);
}
static void decide_rep(int k0, int l0, int K1) {
    int s = N - k0, k1 = K1 - k0, L1 = l0 + k1;
    __atomic_fetch_add(&c_rep, 1, __ATOMIC_RELAXED);
    int kk[3] = {k0, k0, K1}, sh[3] = {0, l0, L1}, sg[3] = {1, -1, 1};
    u64 *x = malloc(8 * (size_t)NW);
    combine(x, 3, kk, sh, sg);
    int zD = zrun(x, s);
    free(x);
    if (zD >= 32 && N - K1 + zD >= l0 + 1) decide(k0, l0, K1, N - K1 + zD);
}

static long cnt_probe[64], cnt_hit[64], cnt_cand[64];

static void *run(void *arg) {
    int id = (int)(long)arg;
    const u32 MASK = (1u << R) - 1;
    size_t bw = ((size_t)1 << R) / 64 + 1;
    u64 *bm = malloc(8 * bw);
    int HB = 4; while ((1 << HB) < 2 * (N + 64)) HB++;
    int *head = malloc(sizeof(int) * (1u << HB));
    int cap = N + 64;
    int *nxt = malloc(sizeof(int) * cap), *tt = malloc(sizeof(int) * cap);
    u32 *gg = malloc(sizeof(u32) * cap);
    long np = 0, nh = 0, nc = 0;
    for (;;) {
        int K1 = __atomic_fetch_add(&nextK, 1, __ATOMIC_RELAXED);
        if (K1 > N + 31) break;
        memset(bm, 0, 8 * bw);
        memset(head, 0xff, sizeof(int) * (1u << HB));
        int ne = 0;
        /* entries: G(t) for t = 2 .. N-K1+31, and the G = 0 entry (t = -1) for every t >= N-K1+32 */
        for (int t = 2; t <= N - K1 + 32; t++) {
            u32 g = (t <= N - K1 + 31) ? Vw(K1, t) : 0;
            int tv = (t <= N - K1 + 31) ? t : -1;
            gg[ne] = g; tt[ne] = tv;
            u32 key = g & MASK, h = (key * 0x9E3779B1u) >> (32 - HB);
            nxt[ne] = head[h]; head[h] = ne; ne++;
            for (int d = -1; d <= 2; d++) { u32 bb = (g + (u32)d) & MASK; bm[bb >> 6] |= 1ULL << (bb & 63); }
        }
        if (N - K1 + 32 < 2) {                    /* no t in the table: only the G = 0 entry */
            gg[ne] = 0; tt[ne] = -1;
            u32 h = 0;
            nxt[ne] = head[h]; head[h] = ne; ne++;
            for (int d = -1; d <= 2; d++) { u32 bb = ((u32)d) & MASK; bm[bb >> 6] |= 1ULL << (bb & 63); }
        }
        int lmax = N + 32 - K1;
        for (int k0 = 1; k0 < K1 && k0 <= N - 1; k0++) {
            const u32 v0 = Vw(k0, 0);
            const u64 *ua = uk(k0), *ub = uk(K1);
            for (int l0 = 1; l0 <= lmax; l0++) {
                u32 P = v0 - (u32)rd64(ua, (long)N - k0 - l0) + (u32)rd64(ub, (long)N - K1 - l0);
                u32 y = P & MASK;
                np++;
                if (__builtin_expect(!((bm[y >> 6] >> (y & 63)) & 1), 1)) continue;
                nh++;
                for (int d = -1; d <= 2; d++) {          /* G = P - d */
                    u32 key = (y - (u32)d) & MASK, h = (key * 0x9E3779B1u) >> (32 - HB);
                    for (int e = head[h]; e >= 0; e = nxt[e]) {
                        if ((gg[e] & MASK) != key) continue;
                        int t = tt[e];
                        u32 lm = 0xFFFFFFFFu;
                        if (t >= 0) {
                            if (t < l0 + 1) continue;
                            int need = best + 1 - N + t;
                            if (need < 32) lm = (1u << need) - 1;
                        }
                        u32 S = (P - gg[e]) & lm;
                        if (!(S == 0 || S == 1 || S == 2 || S == lm)) continue;
                        nc++;
                        if (t < 0) decide_rep(k0, l0, K1); else decide(k0, l0, K1, t);
                    }
                }
            }
        }
    }
    cnt_probe[id] = np; cnt_hit[id] = nh; cnt_cand[id] = nc;
    free(bm); free(head); free(nxt); free(tt); free(gg);
    return 0;
}

int main(int argc, char **argv) {
    int e0 = 20, haveT = 0, i;
    for (i = 1; i < argc - 1; i++) {
        if (!strcmp(argv[i], "-j")) NT = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-r")) R = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-T")) { T0 = atoi(argv[++i]); haveT = 1; }
        else if (!strcmp(argv[i], "-E")) e0 = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-s")) ++i;    /* accepted for a common command line; no self-test here */
        else break;
    }
    if (i != argc - 1) fatal("usage: fastM3B [-j threads] [-r bits] [-T t0 | -E e0] N");
    N = atoi(argv[i]);
    if (N < 8 || N > 200000 || NT < 1 || NT > 64) fatal("bad arguments");
    if (!haveT) T0 = N + e0;
    if (T0 < N) fatal("T0 < N");
    if (R > T0 + 3 - N) R = T0 + 3 - N;
    if (R > 30) R = 30;
    if (R < 1) R = 1;
    struct timespec a0, a1; clock_gettime(CLOCK_MONOTONIC, &a0);
    KM = N + 33; NW = (N + 320 + 63) / 64; WBITS = 64 * NW;
    ARR = calloc((size_t)(KM + 1) * (NW + 3), 8);
    if (!ARR) fatal("memory");
    ((u64 *)uk(0))[0] = 1;
    for (int k = 1; k <= KM; k++) {                 /* u_k = u_{k-1} / 3: bit-serial-free word division, then 3 u_k == u_{k-1} */
        const u64 *x = uk(k - 1); u64 *y = (u64 *)uk(k);
        u64 b = 0;
        for (int w = 0; w < NW; w++) {
            u64 v = x[w] - b; u64 under = x[w] < b;
            y[w] = v * 0xAAAAAAAAAAAAAAABULL;
            b = (u64)(((u128)y[w] * 3) >> 64) + under;
        }
        u128 c = 0;
        for (int w = 0; w < NW; w++) { c += (u128)y[w] * 3; if ((u64)c != x[w]) fatal("u_k"); c >>= 64; }
    }
    best = T0;
    { u64 one = 1; int o[5], bl; steps(&one, 1, N, o, &bl); if (o[0] + o[2] + o[4] > best) take(o[0], o[1], o[2], o[3], o[4], &one, 1); }
    for (int k0 = 1; k0 <= N - 1; k0++) {          /* l0 >= s+33 (z(u_k0) >= 33), and L1 >= s+33 (z(A) >= 33) */
        int s = N - k0;
        if (Vw(k0, 0) == 0) {
            const u64 *u = uk(k0);
            if (zrun(u, s) >= 32) forced(u, k0);
        }
        for (int l0 = 1; l0 <= s + 32; l0++) {
            u32 F = Vw(k0, 0) - Vw(k0, l0);
            if (F == 0 || F == 1) {
                int kk[2] = {k0, k0}, sh[2] = {0, l0}, sg[2] = {1, -1};
                u64 *x = malloc(8 * (size_t)NW);
                combine(x, 2, kk, sh, sg);
                if (zrun(x, s) >= 32) forced(x, k0);
                free(x);
            }
        }
    }
    pthread_t th[64];
    for (int t = 0; t < NT; t++) pthread_create(&th[t], 0, run, (void *)(long)t);
    for (int t = 0; t < NT; t++) pthread_join(th[t], 0);
    clock_gettime(CLOCK_MONOTONIC, &a1);
    double sec = (a1.tv_sec - a0.tv_sec) + 1e-9 * (a1.tv_nsec - a0.tv_nsec);
    long np = 0, nh = 0, nc = 0;
    for (int t = 0; t < NT; t++) { np += cnt_probe[t]; nh += cnt_hit[t]; nc += cnt_cand[t]; }
    if (best <= T0 || !ba) { printf("NOTFOUND N=%d T0=%d sec=%.2f probes=%ld\n", N, T0, sec, np); return 3; }
    printf("M3 N=%d M=%d E=%d k0=%d l0=%d k1=%d l1=%d k2=%d a=", N, best, best - N, bk[0], bk[1], bk[2], bk[3], bk[4]);
    int top = ban - 1; while (top > 0 && !ba[top]) top--;
    printf("%llx", (unsigned long long)ba[top]);
    for (int w = top - 1; w >= 0; w--) printf("%016llx", (unsigned long long)ba[w]);
    printf(" sec=%.2f threads=%d r=%d T0=%d probes=%ld bmhit=%ld cand=%ld full=%ld unreal=%ld rep=%ld forced=%ld records=%ld\n",
           sec, NT, R, T0, np, nh, nc, c_full, c_unreal, c_rep, c_forced, c_rec);
    return 0;
}
