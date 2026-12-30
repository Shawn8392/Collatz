/* fastM3.c -- exact M_3(N) with an l0-outer loop order (m = 128 push).  Written from the mathematics; it shares
 * no code with proof/ideas/mr3_fast.c or proof/audit3/indepM3.c.
 *
 * For odd n: climb k = v2(n + 1); with n + 1 = a 2^k the climb ends at 3^k a - 1, the fall is l = v2(3^k a - 1)
 * and the next local minimum is (3^k a - 1) / 2^l.  M_3(N) = max over odd n < 2^N of k0 + k1 + k2 (n = n_0 and
 * the next two local minima).
 *
 * Lemma (audit3/REPORT.md).  u_K = 3^-K in Z_2.  For odd a, n = a 2^k0 - 1 has fall l0, climb k1, fall l1 (all
 * exact) and next climb >= k2 iff a == C (mod 2^(Q + k2)), where K1 = k0 + k1, L1 = l0 + k1, Q = L1 + l1 and
 *     C = u_k0 - 2^l0 u_k0 + 2^L1 u_K1 - 2^Q u_K1.
 * For k0 <= N - 1: n < 2^N iff a < 2^s, s = N - k0.  (k0 = N leaves only n = 2^N - 1, simulated.)
 * Let z = number of consecutive 0 bits of C from bit s.  Configuration c = (k0, l0, k1, l1) is realised by an
 * odd a < 2^s iff Q + 1 <= s or z >= Q + 1 - s, and then the best a is C mod 2^s with total
 *     k0 + k1 + k2 = K1 + (s - Q) + z = N - t + z,      t = l0 + l1.
 * So M_3(N) = max(total(2^N - 1), max over realised c of N - t + z).
 *
 * Windows.  V(k, h) = bits [N - k - h, N - k - h + 32) of u_k (bits below 0 are 0).  Bits [s, s + 32) of the four
 * terms of C are V(k0,0), V(k0,l0), V(K1,l0), V(K1,t), so bits [s, s+32) of C are S + e (mod 2^32) with
 *     S = F(k0) + V(K1,l0) - V(K1,t),  F(k0) = V(k0,0) - V(k0,l0),  e in {-2,-1,0,1}  (borrows from below s).
 * A configuration has total > T only if z >= need = T + 1 - N + t, hence only if S mod 2^m is in {0,1,2,-1},
 * m = min(need, 32).
 *
 * Search, for totals > T (T starts at T0 and rises to each verified record):
 *   l0 outer (threads take l0 = 1, 2, ... from a counter).  For K1 = 2, 3, ...: insert F(K1 - 1) (k0 = K1 - 1)
 *   into a table, then probe every t with y = V(K1,t) - V(K1,l0) (mod 2^r) in a bitmap of the low r bits of
 *   F - j, j in {-1,0,1,2}; a set bit sends the probe to the table (keys F mod 2^r in {y-1, .., y+2}), where the
 *   m-bit test above is applied; survivors are decided exactly (exact_check).
 * Ranges (each realised configuration with total > T >= N + 1 is reached):
 *   R1  l0 <= s + 32, L1 <= s + 32, Q <= s + 31: the probes t = l0+1 .. N-K1+31 (window position p = N-K1-t >= -31).
 *   R2  Q >= s + 32 (l0, L1 <= s + 32): realised only if z(D) = Q - s >= 32, D = C + 2^Q u_K1 (bits of D and C
 *       agree below Q); then bits [s, s+32) of C are 0 and the probe with V(K1,t) = 0 (p = -32) finds it; that
 *       probe computes z(D) exactly and checks t = N - K1 + z(D).
 *   R3  L1 >= s + 33: realised only if A = u_k0 - 2^l0 u_k0 has z(A) = L1 - s >= 33; then a = A mod 2^s is forced
 *       and is simulated (tested when F(k0) is inserted: bits [s,s+32) of A are F + e', e' in {-1,0}).
 *   R4  l0 >= s + 33: realised only if z(u_k0) >= 33; a = u_k0 mod 2^s is forced and simulated.
 *   R5  k0 = N: n = 2^N - 1 simulated.
 * Every record is re-simulated with multi-word integers (climbs and falls must equal the configuration, else FATAL).
 *
 * usage: fastM3 [-j threads] [-r bits] [-E e0 | -T t0] [-s selftests] N
 *   searches totals > T0 = N + e0 (default e0 = 20); prints
 *   M3 N=.. M=.. E=.. k0=.. l0=.. k1=.. l1=.. k2=.. a=<hex> sec=.. <stats>
 *   or "NOTFOUND N=.. T0=.." (exit status 3) if no total exceeds T0 (then M_3(N) <= T0).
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

static int N, KMAX, LW, WB;          /* LW words per u_k (WB = 64 LW bits), 2 zero words below bit 0 */
static u64 *UBUF;                    /* (KMAX + 1) * (LW + 3) words */
static int T0, RB = 22, NTH = 1, NSELF = 2000;
static volatile int Tbest;           /* best verified total (or T0) */
static pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
static int bestcfg[5];               /* k0 l0 k1 l1 k2 of the record */
static u64 *besta; static int bestaw;
static int next_l0 = 1;

static void die(const char *m) { fprintf(stderr, "FATAL: %s\n", m); exit(2); }
static inline const u64 *UK(int k) { return UBUF + (size_t)k * (LW + 3) + 2; }

/* bits [p, p + 64) of u (bits below 0 are 0); p >= -128 needs no test, p + 64 <= WB */
static inline u64 win64(const u64 *u, long p) {
    if (p < -128) return 0;
    long j = p >> 6; int i = (int)(p & 63);
    return (u[j] >> i) | ((u[j + 1] << 1) << (63 - i));
}
static inline u32 V(int k, int h) { return (u32)win64(UK(k), (long)N - k - h); }

/* ---------- multi-word integers for the exact path ---------- */
typedef struct { u64 *w; int n; } big;      /* little-endian, n words, value < 2^(64 n) */
static void bfree(big *b) { free(b->w); b->w = 0; b->n = 0; }
static int bbitlen(const big *b) {
    for (int i = b->n - 1; i >= 0; i--) if (b->w[i]) return 64 * i + 64 - __builtin_clzll(b->w[i]);
    return 0;
}
static int bctz(const big *b) {
    for (int i = 0; i < b->n; i++) if (b->w[i]) return 64 * i + __builtin_ctzll(b->w[i]);
    return -1;
}
static void bshr(big *b, int k) {               /* b >>= k */
    int q = k >> 6, r = k & 63;
    for (int i = 0; i < b->n; i++) {
        u64 lo = (i + q < b->n) ? b->w[i + q] : 0, hi = (i + q + 1 < b->n) ? b->w[i + q + 1] : 0;
        b->w[i] = r ? (lo >> r) | (hi << (64 - r)) : lo;
    }
}
static void bgrow(big *b, int n) {
    if (n <= b->n) return;
    b->w = realloc(b->w, sizeof(u64) * n); memset(b->w + b->n, 0, sizeof(u64) * (n - b->n)); b->n = n;
}
static void bshl(big *b, int k) {               /* b <<= k (grows) */
    int q = k >> 6, r = k & 63, n0 = b->n;
    bgrow(b, n0 + q + 1);
    for (int i = b->n - 1; i >= 0; i--) {
        u64 lo = (i - q >= 0 && i - q < n0) ? b->w[i - q] : 0, lo2 = (i - q - 1 >= 0 && i - q - 1 < n0) ? b->w[i - q - 1] : 0;
        b->w[i] = r ? (lo << r) | (lo2 >> (64 - r)) : lo;
    }
}
static void badd1(big *b) { for (int i = 0; i < b->n; i++) if (++b->w[i]) return; bgrow(b, b->n + 1); b->w[b->n - 1] = 1; }
static void bsub1(big *b) { for (int i = 0; i < b->n; i++) if (b->w[i]--) return; die("bsub1 underflow"); }
static void bmul(big *b, u64 m) {
    u64 c = 0;
    for (int i = 0; i < b->n; i++) { u128 t = (u128)b->w[i] * m + c; b->w[i] = (u64)t; c = (u64)(t >> 64); }
    if (c) { bgrow(b, b->n + 1); b->w[b->n - 1] = c; }
}
static void bmulpow3(big *b, int k) {           /* b *= 3^k */
    const u64 P40 = 12157665459056928801ULL;    /* 3^40 */
    while (k >= 40) { bmul(b, P40); k -= 40; }
    u64 m = 1; while (k--) m *= 3;
    if (m > 1) bmul(b, m);
}

/* climbs and falls of n = a 2^k0 - 1 by the definition (with the climb shortcut 3^k (n+1)/2^k - 1):
   out = k0', l0', k1', l1', k2'; also returns bit length of n */
static int simulate(const u64 *aw, int an, int k0, int out[5]) {
    big x = {0, 0}; bgrow(&x, an + 1); memcpy(x.w, aw, sizeof(u64) * an);
    bshl(&x, k0); bsub1(&x);                    /* n */
    int bl = bbitlen(&x);
    if (!(x.w[0] & 1)) die("simulate: n even");
    for (int i = 0; i < 3; i++) {
        badd1(&x); int k = bctz(&x); bshr(&x, k); /* x = a_i */
        out[2 * i] = k;
        bmulpow3(&x, k); bsub1(&x);             /* 3^k a - 1 */
        if (i == 2) break;
        int l = bctz(&x); if (l <= 0) die("simulate: fall");
        bshr(&x, l); out[2 * i + 1] = l;
    }
    bfree(&x);
    return bl;
}

/* full W-bit value of C (or D when withQ = 0) into c[0..LW) */
static void fullC(int k0, int l0, int K1, int L1, int Q, int withQ, u64 *c) {
    const u64 *a = UK(k0), *b = UK(K1);
    for (int i = 0; i < LW; i++) {
        /* word i of each shifted term: bits [64i - sh, 64i - sh + 64) */
        c[i] = 0;
    }
    /* do it with a borrow/carry chain over u128 */
    __int128 carry = 0;
    for (int i = 0; i < LW; i++) {
        long p = 64L * i;
        __int128 v = (__int128)(u128)win64(a, p) - (__int128)(u128)win64(a, p - l0) + (__int128)(u128)win64(b, p - L1);
        if (withQ) v -= (__int128)(u128)win64(b, p - Q);
        v += carry;
        c[i] = (u64)v;
        carry = v >> 64;                        /* arithmetic shift: floor division */
    }
}
static int zfrom(const u64 *c, int s) {         /* zero run from bit s (or -1 if it reaches the top) */
    for (int p = s; p < WB; p++) if ((c[p >> 6] >> (p & 63)) & 1) return p - s;
    return -1;
}

static long st_deep, st_rep, st_exact, st_fallback, st_records, st_realfail;

static void record(int total, int k0, int l0, int k1, int l1, int k2, const u64 *aw, int an) {
    int out[5];
    int bl = simulate(aw, an, k0, out);
    if (bl > N) die("record: n >= 2^N");
    if (out[0] != k0 || out[1] != l0 || out[2] != k1 || out[3] != l1 || out[4] != k2) {
        fprintf(stderr, "cfg %d %d %d %d %d sim %d %d %d %d %d\n", k0, l0, k1, l1, k2, out[0], out[1], out[2], out[3], out[4]);
        die("record: simulation differs from the configuration");
    }
    pthread_mutex_lock(&mtx);
    if (total > Tbest) {
        Tbest = total; st_records++;
        bestcfg[0] = k0; bestcfg[1] = l0; bestcfg[2] = k1; bestcfg[3] = l1; bestcfg[4] = k2;
        free(besta); besta = malloc(sizeof(u64) * an); memcpy(besta, aw, sizeof(u64) * an); bestaw = an;
    }
    pthread_mutex_unlock(&mtx);
}

/* a forced (R3, R4, R5 and checks): simulate, record if better */
static void sim_forced(const u64 *aw, int an, int k0) {
    int out[5];
    int bl = simulate(aw, an, k0, out);
    if (bl > N) die("sim_forced: n >= 2^N");
    if (out[0] != k0) die("sim_forced: k0");
    int total = out[0] + out[2] + out[4];
    __atomic_fetch_add(&st_deep, 1, __ATOMIC_RELAXED);
    if (total > Tbest) record(total, out[0], out[1], out[2], out[3], out[4], aw, an);
}

/* decide configuration (k0, l0, K1, t) exactly */
static void exact_check(int k0, int l0, int K1, int t) {
    int s = N - k0, k1 = K1 - k0, l1 = t - l0, L1 = l0 + k1, Q = L1 + l1;
    if (k1 < 1 || l1 < 1) return;
    __atomic_fetch_add(&st_exact, 1, __ATOMIC_RELAXED);
    const u64 *a = UK(k0), *b = UK(K1);
    long p = (long)s - 64;
    u128 w1 = ((u128)win64(a, p + 64) << 64) | win64(a, p);
    u128 w2 = ((u128)win64(a, p + 64 - l0) << 64) | win64(a, p - l0);
    u128 w3 = ((u128)win64(b, p + 64 - L1) << 64) | win64(b, p - L1);
    u128 w4 = ((u128)win64(b, p + 64 - Q) << 64) | win64(b, p - Q);
    u128 sum = w1 - w2 + w3 - w4;
    u64 lo = (u64)sum, hi = (u64)(sum >> 64);
    int z;
    if (lo < 2 || lo > ~0ULL - 1 || hi == 0) {
        __atomic_fetch_add(&st_fallback, 1, __ATOMIC_RELAXED);
        u64 *c = malloc(sizeof(u64) * LW);
        fullC(k0, l0, K1, L1, Q, 1, c);
        z = zfrom(c, s);
        free(c);
        if (z < 0 || s + z > WB - 70) die("zero run beyond the working precision");
    } else z = __builtin_ctzll(hi);
    if (Q + 1 > s && z < Q + 1 - s) { __atomic_fetch_add(&st_realfail, 1, __ATOMIC_RELAXED); return; }
    int total = N - t + z;
    if (total <= Tbest) return;
    u64 *c = malloc(sizeof(u64) * LW);
    fullC(k0, l0, K1, L1, Q, 1, c);
    int z2 = zfrom(c, s);
    if (z2 != z) die("exact_check: window and full value disagree");
    int an = (s + 63) / 64;
    u64 *aw = calloc(an, sizeof(u64));
    for (int i = 0; i < an; i++) aw[i] = c[i];
    if (s & 63) aw[an - 1] &= (1ULL << (s & 63)) - 1;
    record(total, k0, l0, k1, l1, total - K1, aw, an);
    free(aw); free(c);
}

/* R2: the probe with V(K1,t) = 0 hit: z(D) exactly, then t = N - K1 + z(D) */
static void rep_check(int k0, int l0, int K1) {
    int s = N - k0, k1 = K1 - k0, L1 = l0 + k1;
    __atomic_fetch_add(&st_rep, 1, __ATOMIC_RELAXED);
    u64 *c = malloc(sizeof(u64) * LW);
    fullC(k0, l0, K1, L1, 0, 0, c);
    int zD = zfrom(c, s);
    free(c);
    if (zD < 0 || s + zD > WB - 70) die("rep: zero run beyond the working precision");
    if (zD < 32) return;                        /* then Q = s + zD <= s + 31: an R1 probe */
    int t = N - K1 + zD;
    if (t >= l0 + 1) exact_check(k0, l0, K1, t);
}

/* R3: A = u_k0 - 2^l0 u_k0 with >= 32 zero bits at s: if z(A) >= 32, a = A mod 2^s is forced for L1 >= s + 32 */
static void deepA_check(int k0, int l0) {
    int s = N - k0;
    u64 *c = malloc(sizeof(u64) * LW);
    const u64 *a = UK(k0);
    __int128 carry = 0;
    for (int i = 0; i < LW; i++) {
        long p = 64L * i;
        __int128 v = (__int128)(u128)win64(a, p) - (__int128)(u128)win64(a, p - l0) + carry;
        c[i] = (u64)v; carry = v >> 64;
    }
    int zA = zfrom(c, s);
    if (zA < 0 || s + zA > WB - 70) die("deepA: zero run beyond the working precision");
    if (zA >= 32) {
        int an = (s + 63) / 64; u64 *aw = calloc(an, sizeof(u64));
        for (int i = 0; i < an; i++) aw[i] = c[i];
        if (s & 63) aw[an - 1] &= (1ULL << (s & 63)) - 1;
        sim_forced(aw, an, k0); free(aw);
    }
    free(c);
}

typedef struct { u32 f; int k0; } ent;
static long st_probes[64], st_bmhit[64], st_cand[64];

/* a bitmap hit at y = x - c: table keys F mod 2^r in {y-1, .., y+2}; the m-bit test; exact decision */
static int secondary(const ent *H, int HB, u32 MASK, u32 x, u32 y, u32 c, int l0, int K1, int t, int rep) {
    u32 HM = (1u << HB) - 1, lm = 0xFFFFFFFFu;
    if (!rep) { int need = Tbest + 1 - N + t; if (need < 32) lm = (1u << need) - 1; }
    int nc = 0;
    for (int d = -1; d <= 2; d++) {
        u32 key = (y + (u32)d) & MASK, h = (key * 2654435761u) >> (32 - HB);
        for (; H[h].k0; h = (h + 1) & HM) {
            if ((H[h].f & MASK) != key) continue;
            u32 S = (H[h].f + c - x) & lm;
            if (S == 0 || S == 1 || S == 2 || S == lm) {
                nc++;
                if (rep) rep_check(H[h].k0, l0, K1); else exact_check(H[h].k0, l0, K1, t);
            }
        }
    }
    return nc;
}

static void *worker(void *arg) {
    int id = (int)(long)arg;
    const u32 MASK = (RB >= 32) ? 0xFFFFFFFFu : ((1u << RB) - 1);
    size_t bmw = ((size_t)1 << RB) / 64 + 1;
    u64 *bm = malloc(sizeof(u64) * bmw);
    int HB = 4; while ((1 << HB) < 3 * (N + 64)) HB++;
    u32 HM = (1u << HB) - 1;
    ent *H = malloc(sizeof(ent) * (1u << HB));
    long probes = 0, bmhit = 0, cand = 0;
    for (;;) {
        int l0 = __atomic_fetch_add(&next_l0, 1, __ATOMIC_RELAXED);
        if (l0 > N + 31) break;
        memset(bm, 0, sizeof(u64) * bmw);
        memset(H, 0, sizeof(ent) * (1u << HB));
        int KTOP = N + 32 - l0;                  /* L1 <= s + 32 */
        for (int K1 = 2; K1 <= KTOP && K1 <= KMAX; K1++) {
            int k0 = K1 - 1;
            if (k0 <= N - 1 && k0 + l0 <= N + 32) {
                u32 F = V(k0, 0) - V(k0, l0);
                u32 key = F & MASK, h = (key * 2654435761u) >> (32 - HB);
                while (H[h].k0) h = (h + 1) & HM;
                H[h].f = F; H[h].k0 = k0;
                for (int j = -1; j <= 2; j++) { u32 y = (F - (u32)j) & MASK; bm[y >> 6] |= 1ULL << (y & 63); }
                if (F == 0 || F == 1) deepA_check(k0, l0);
            }
            const u32 c = V(K1, l0);
            const u64 *u = UK(K1);
            long phi = (long)N - K1 - l0 - 1;        /* p for t = l0 + 1; p = -31 is t = N - K1 + 31 */
            if (phi >= -31) {
                long pa = -31, pb = phi;
                for (long jw = pa >> 6; jw <= (pb >> 6); jw++) {
                    const u64 w0 = u[jw], w1 = u[jw + 1];
                    int ia = (jw == (pa >> 6)) ? (int)(pa & 63) : 0;
                    int ib = (jw == (pb >> 6)) ? (int)(pb & 63) : 63;
                    for (int i = ia; i <= ib; i++) {
                        u32 x = (u32)((w0 >> i) | ((w1 << 1) << (63 - i)));
                        u32 y = (x - c) & MASK;
                        if (__builtin_expect((bm[y >> 6] >> (y & 63)) & 1, 0)) {
                            bmhit++;
                            cand += secondary(H, HB, MASK, x, y, c, l0, K1, (int)((long)N - K1 - (64 * jw + i)), 0);
                        }
                    }
                }
                probes += pb - pa + 1;
            }
            {   /* R2 probe: V(K1,t) = 0, i.e. every t >= N - K1 + 32 */
                u32 y = (0u - c) & MASK;
                probes++;
                if ((bm[y >> 6] >> (y & 63)) & 1) { bmhit++; cand += secondary(H, HB, MASK, 0, y, c, l0, K1, 0, 1); }
            }
        }
    }
    st_probes[id] = probes; st_bmhit[id] = bmhit; st_cand[id] = cand;
    free(bm); free(H);
    return 0;
}

static u64 rng = 88172645463325252ULL;
static u64 xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

/* random configurations: the window identity and the realisation statement, checked by simulation */
static void selftest(void) {
    int bad = 0;
    for (int it = 0; it < NSELF; it++) {
        int k0 = 1 + xr() % (N - 1), s = N - k0;
        int l0 = 1 + xr() % (s + 40 < 60 ? s + 40 : 60), k1 = 1 + xr() % 60, l1 = 1 + xr() % 60;
        if (it % 3 == 0) { k1 = 1 + xr() % (s + 40); }
        int K1 = k0 + k1; if (K1 > KMAX) continue;
        int L1 = l0 + k1, Q = L1 + l1, t = l0 + l1;
        u64 *c = malloc(sizeof(u64) * LW);
        fullC(k0, l0, K1, L1, Q, 1, c);
        /* window identity */
        u32 cw = (u32)win64(c + 0, s);
        u32 S = V(k0, 0) - V(k0, l0) + V(K1, l0) - V(K1, t);
        u32 e = cw - S;
        if (!(e == 0 || e == 1 || e == 0xFFFFFFFFu || e == 0xFFFFFFFEu)) { bad++; fprintf(stderr, "window identity fails\n"); }
        int z = zfrom(c, s);
        int an = (s + 63) / 64; u64 *aw = calloc(an, sizeof(u64));
        for (int i = 0; i < an; i++) aw[i] = c[i];
        if (s & 63) aw[an - 1] &= (1ULL << (s & 63)) - 1;
        int out[5]; simulate(aw, an, k0, out);
        int realised = (Q + 1 <= s) || (z >= Q + 1 - s);
        int simok = out[0] == k0 && out[1] == l0 && out[2] == k1 && out[3] == l1;
        if (realised != simok) { bad++; fprintf(stderr, "realisation fails %d %d %d %d\n", k0, l0, k1, l1); }
        if (realised && out[4] != (s - Q) + z) { bad++; fprintf(stderr, "k2 fails\n"); }
        if (realised && out[0] + out[2] + out[4] != N - t + z) { bad++; fprintf(stderr, "total fails\n"); }
        free(aw); free(c);
    }
    if (bad) die("selftest");
}

int main(int argc, char **argv) {
    int e0 = 20, haveT = 0;
    int i = 1;
    for (; i < argc - 1; i++) {
        if (!strcmp(argv[i], "-j")) NTH = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-r")) RB = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-E")) e0 = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-T")) { T0 = atoi(argv[++i]); haveT = 1; }
        else if (!strcmp(argv[i], "-s")) NSELF = atoi(argv[++i]);
        else break;
    }
    if (i != argc - 1) die("usage: fastM3 [-j threads] [-r bits] [-E e0 | -T t0] [-s selftests] N");
    N = atoi(argv[i]);
    if (N < 8 || N > 200000 || NTH < 1 || NTH > 64) die("bad N or threads");
    if (!haveT) T0 = N + e0;
    if (T0 < N) die("T0 must be >= N");
    if (RB > T0 + 3 - N) RB = T0 + 3 - N;     /* need >= T0 + 3 - N >= RB for every probe */
    if (RB > 30) RB = 30;
    if (RB < 1) RB = 1;
    struct timespec ts0, ts1; clock_gettime(CLOCK_MONOTONIC, &ts0);
    KMAX = N + 33;
    WB = N + 320; LW = (WB + 63) / 64; WB = 64 * LW;
    UBUF = calloc((size_t)(KMAX + 1) * (LW + 3), sizeof(u64));
    if (!UBUF) die("memory");
    /* u_0 = 1, u_{k+1} = u_k / 3 in Z_2 (mod 2^WB); then check 3 u_{k+1} == u_k word by word */
    ((u64 *)UK(0))[0] = 1;
    const u64 INV3 = 0xAAAAAAAAAAAAAAABULL;
    for (int k = 0; k < KMAX; k++) {
        const u64 *x = UK(k); u64 *y = (u64 *)UK(k + 1);
        u64 borrow = 0;                          /* y = x / 3: y_i = (x_i - borrow) * INV3, borrow = high word of 3 y_i (+ underflow) */
        for (int w = 0; w < LW; w++) {
            u64 xi = x[w], v = xi - borrow, under = xi < borrow;
            u64 yi = v * INV3;
            u128 t3 = (u128)yi * 3;
            borrow = (u64)(t3 >> 64) + under;
            y[w] = yi;
        }
        u64 c = 0;                               /* check: 3 y == x mod 2^WB */
        for (int w = 0; w < LW; w++) { u128 t3 = (u128)y[w] * 3 + c; if ((u64)t3 != x[w]) die("u_k check"); c = (u64)(t3 >> 64); }
    }
    if (NSELF) selftest();
    Tbest = T0;
    /* R5: n = 2^N - 1 (a = 1, k0 = N) */
    { u64 one = 1; sim_forced(&one, 1, N); }
    /* R4: z(u_k0) >= 32 at s */
    for (int k0 = 1; k0 <= N - 1; k0++) if (V(k0, 0) == 0) {
        int s = N - k0; const u64 *a = UK(k0);
        int z = 0; while (s + z < WB - 70 && !((a[(s + z) >> 6] >> ((s + z) & 63)) & 1)) z++;
        if (s + z >= WB - 70) die("R4 precision");
        if (z >= 32) {
            int an = (s + 63) / 64; u64 *aw = calloc(an, sizeof(u64));
            for (int w = 0; w < an; w++) aw[w] = a[w];
            if (s & 63) aw[an - 1] &= (1ULL << (s & 63)) - 1;
            sim_forced(aw, an, k0); free(aw);
        }
    }
    pthread_t th[64];
    for (int t = 0; t < NTH; t++) pthread_create(&th[t], 0, worker, (void *)(long)t);
    for (int t = 0; t < NTH; t++) pthread_join(th[t], 0);
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    double sec = (ts1.tv_sec - ts0.tv_sec) + 1e-9 * (ts1.tv_nsec - ts0.tv_nsec);
    long probes = 0, bmhit = 0, cand = 0;
    for (int t = 0; t < NTH; t++) { probes += st_probes[t]; bmhit += st_bmhit[t]; cand += st_cand[t]; }
    if (Tbest <= T0 || !besta) {
        printf("NOTFOUND N=%d T0=%d sec=%.2f probes=%ld\n", N, T0, sec, probes);
        return 3;
    }
    printf("M3 N=%d M=%d E=%d k0=%d l0=%d k1=%d l1=%d k2=%d a=", N, Tbest, Tbest - N,
           bestcfg[0], bestcfg[1], bestcfg[2], bestcfg[3], bestcfg[4]);
    int top = bestaw - 1; while (top > 0 && !besta[top]) top--;
    printf("%llx", (unsigned long long)besta[top]);
    for (int w = top - 1; w >= 0; w--) printf("%016llx", (unsigned long long)besta[w]);
    printf(" sec=%.2f threads=%d r=%d T0=%d probes=%ld bmhit=%ld cand=%ld exact=%ld fallback=%ld realfail=%ld rep=%ld deep=%ld records=%ld selftest=%d\n",
           sec, NTH, RB, T0, probes, bmhit, cand, st_exact, st_fallback, st_realfail, st_rep, st_deep, st_records, NSELF);
    return 0;
}
