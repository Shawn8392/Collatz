/* fastM.c -- exact M(N) = max over odd n < 2^N of k(n) + k(N(n)), for several N in one pass.
 *
 * It computes exactly what blocker_search.two_rise_max(N) computes (residue method, Lemma 7):
 *   for k0 = 1..N:  s = max(N - k0, 1),  u = 3^(-k0) (a 2-adic integer),  r_l = u (1 - 2^l)  (l = 1..N+k0+2),
 *   j(k0, l) = position of the lowest 1-bit of r_l at or above s,  t = j - l (counted when t >= 1),
 *   M(N) = max of k0 + t.
 * two_rise_max uses u mod 2^B with B = 2N + 2k0 + 10, where j < B always holds (it raises otherwise); j is a
 * property of the 2-adic integer r_l, so any method that finds the lowest 1-bit at or above s gives the same j.
 *
 * Here u = 3^(-k0) mod 2^P (P = 64 PL >= Nmax + 2048) is kept in 64-bit limbs and updated by u <- 3u going down
 * in k0 (u_(k0-1) = 3 u_(k0); the low P bits of 3u depend only on the low P bits of u). The starting value
 * 3^(-khi) mod 2^P is computed by exact 2-adic division of 1 by 3^40, 3^40, ..., 3^(khi mod 40).
 * For each (N, k0) the l are split up (W = 64 (GS + 1) bits, LS = W - 1 - E, E = the excess threshold):
 *   (A) l > s:  r_l = u (mod 2^l), so t >= 1 needs bits s..l-1 of u to be 0 and (since u is odd) bit l of u to
 *       be 1: only l = ju counts (ju = lowest 1-bit of u at or above s; none if ju = s; and only if
 *       ju <= N + k0 + 2, the l range of two_rise_max), with t = v2((u >> ju) - u).  [exact]
 *   (B) s < S0 (k0 near N, including k0 = N where s = 1): every l <= s exactly.
 *   (C) s >= S0 and l <= LS: k0 + t = N + (j - s) - l >= N + E needs bits s..s+l+E-1 of r_l to be 0; bits
 *       s..s+F-1 (F = min(l + E, 64)) of r_l are U_F(s) - U_F(s-l) - beta (mod 2^F), beta in {0,1} the borrow
 *       from below s, so this needs (U_64(s) - U_64(s-l)) mod 2^F in {0, 1}. Those l are evaluated exactly:
 *       beta from the 64-bit windows below s (if they are equal: exact routine), then j from the 256-bit
 *       window U(s) - U(s-l) - beta (if it is 0: exact routine).
 *   (D) s >= S0 and LS < l <= s: k0 + t >= N + E needs bits s..s+W-1 of r_l to be 0, i.e.
 *       U_W(s-l) = V0 or V1, V0 = U_W(s), V1 = V0 - 1 (mod 2^W). Such a window at p = s - l contains the
 *       aligned limb q = GS ceil(p / (64 GS)), which equals bits r..r+63 of V0 or V1 (r = 64q - p in
 *       [0, 64 GS)). All 2 * 64 GS such keys go into a hash set; the limbs u[q], q = 0, GS, 2GS, ..., are
 *       looked up, and every hit is checked (whole W-bit window) and evaluated exactly.
 *   Every (k0, l) that is not evaluated exactly has k0 + t <= N + E - 1. So if the best exactly evaluated
 *   value is >= N + E, it is M(N) ("certified"); otherwise rerun with -E (best - N) (M(N) >= N + 1 always,
 *   from n = 2^N - 1, so E = 1 always certifies).
 * Exact routine: r_l limb by limb with borrows from limb 0, mod 2^P. If no 1-bit below P (never seen), u is
 * recomputed with B = 2N + 2k0 + 266 bits (more than two_rise_max uses) and the evaluation is repeated there.
 *
 * Usage: fastM [-E e] [-g GS] [-S S0] [-j threads] [-x] [-r rowsfile] [-k klo:khi] N1 N2 ...
 *   -x   exact mode: every l of every k0 by the exact routine (slow, O(N^3); for tests)
 *   -r   write the per-k0 maxima of the first N to a file (exact where >= N + E)
 *   -k   only k0 in [klo, khi] (partial maxima, for tests / splitting)
 * Output: one line per N:  "N M excess certified" plus statistics on stderr.
 */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <time.h>
#include <x86intrin.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

#define CHECK(c, ...) do { if (!(c)) { fprintf(stderr, "CHECK failed %s:%d: %s: ", __FILE__, __LINE__, #c); \
    fprintf(stderr, __VA_ARGS__); fputc('\n', stderr); abort(); } } while (0)

#define MAXNN 512
#define PAD 16                 /* zero limbs after the PL valid limbs: window reads never leave the buffer */
#define MAXWL 9                /* W_LIMBS = GS + 1 <= MAXWL */

static int nN;
static long Ns[MAXNN];
static int E_TH = 15, GS = 4, NTHREADS = 1, EXACT = 0;
static long S0 = -1, S0_ARG = -1, PL, KLO = 1, KHI = -1;
static int WL, LS;             /* window limbs, small-l limit */
static u64 FMASK[600];
static const char *ROWS = NULL;

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

/* bits [p, p + 64) of u (p >= 0; the caller keeps p + 64 <= 64 (pl + PAD)) */
static inline u64 get64(const u64 *u, long p) {
    long i = p >> 6; int r = (int)(p & 63);
    if (r == 0) return u[i];
    return (u[i] >> r) | (u[i + 1] << (64 - r));
}

/* ---------------------------------------------------------------- 2-adic arithmetic */
static u64 inv64(u64 d) {                  /* d odd: d^-1 mod 2^64 (Newton) */
    u64 x = d;                              /* correct to 3 bits */
    for (int i = 0; i < 6; i++) x *= 2 - d * x;
    CHECK(x * d == 1, "inverse");
    return x;
}

/* x <- x / d^cnt (exact 2-adic division, mod 2^(64 n)), cnt divisions fused in one pass (they overlap in
   the pipeline: division j only waits for its own borrow and for division j-1 on the same limb) */
static void divexact_multi(u64 *x, long n, u64 d, int cnt) {
    u64 dinv = inv64(d), c[16] = {0};
    CHECK(cnt >= 1 && cnt <= 16, "cnt");
    for (long i = 0; i < n; i++) {
        u64 v = x[i];
        for (int j = 0; j < cnt; j++) {
            u64 y = v - c[j], b1 = v < c[j];
            u64 q = y * dinv;                  /* q d = y (mod 2^64) */
            c[j] = (u64)(((u128)q * d) >> 64) + b1;
            v = q;
        }
        x[i] = v;
    }
}

static void pow3inv(u64 *u, long pl, long k) {   /* u = 3^(-k) mod 2^(64 pl) */
    const u64 D40 = 12157665459056928801ULL;      /* 3^40 */
    memset(u, 0, (size_t)(pl + PAD) * 8);
    u[0] = 1;
    while (k >= 40 * 8) { divexact_multi(u, pl, D40, 8); k -= 320; }
    while (k >= 40) { divexact_multi(u, pl, D40, 1); k -= 40; }
    if (k > 0) { u64 d = 1; for (long i = 0; i < k; i++) d *= 3; divexact_multi(u, pl, d, 1); }
}

static void mul3_scalar(u64 *u, long n) {    /* u <- 3u mod 2^(64 n), as u + 2u */
    u64 prev = 0; unsigned char cf = 0;
    for (long i = 0; i < n; i++) {
        unsigned long long o; u64 x = u[i];
        cf = _addcarry_u64(cf, x, (x << 1) | (prev >> 63), &o);
        u[i] = o; prev = x;
    }
}

#ifdef __AVX512F__
/* the same with AVX-512, 8 limbs per step: S = x + 2x lane by lane, G = lanes that overflowed, P = lanes equal
   to 2^64 - 1 (G & P = 0); the carries into the 8 lanes are C = ((G << 1) + P + cin) ^ P (bits 0..7) and the
   carry out is bit 8 (checked for all G, P, cin by selftest) */
static void mul3(u64 *u, long n) {
    __m512i prevv = _mm512_setzero_si512();
    const __m512i one = _mm512_set1_epi64(1), ones = _mm512_set1_epi64(-1);
    unsigned cin = 0;
    long i = 0;
    for (; i + 8 <= n; i += 8) {
        __m512i x = _mm512_loadu_si512((const void *)(u + i));
        __m512i xp = _mm512_alignr_epi64(x, prevv, 7);              /* lanes: prev[7], x0..x6 */
        __m512i y = _mm512_or_si512(_mm512_slli_epi64(x, 1), _mm512_srli_epi64(xp, 63));
        __m512i sv = _mm512_add_epi64(x, y);
        unsigned g = _mm512_cmplt_epu64_mask(sv, x);
        unsigned p = _mm512_cmpeq_epu64_mask(sv, ones);
        unsigned c = (g << 1) + p + cin;
        cin = c >> 8;
        sv = _mm512_mask_add_epi64(sv, (__mmask8)((c ^ p) & 0xFF), sv, one);
        _mm512_storeu_si512((void *)(u + i), sv);
        prevv = x;
    }
    u64 tmp[8]; _mm512_storeu_si512((void *)tmp, prevv);
    u64 prev = tmp[7];                                             /* 0 if the loop did not run */
    unsigned char cf = (unsigned char)cin;
    for (; i < n; i++) {
        unsigned long long o; u64 x = u[i];
        cf = _addcarry_u64(cf, x, (x << 1) | (prev >> 63), &o);
        u[i] = o; prev = x;
    }
}
#else
#define mul3 mul3_scalar
#endif

static void selftest(void) {
    for (unsigned g = 0; g < 256; g++) for (unsigned p = 0; p < 256; p++) if (!(g & p)) for (unsigned cin = 0; cin < 2; cin++) {
        unsigned c = cin, C = 0;
        for (int b = 0; b < 8; b++) { C |= c << b; c = ((g >> b) & 1) | (((p >> b) & 1) & c); }
        unsigned f = (g << 1) + p + cin;
        CHECK(((f ^ p) & 0xFF) == C && (f >> 8) == c, "carry mask formula g=%u p=%u cin=%u", g, p, cin);
    }
    u64 rs = 88172645463325252ULL;
    for (int trial = 0; trial < 300; trial++) {
        long n = 1 + trial % 97 + (trial % 7) * 64;
        u64 a[600], b[600];
        for (long i = 0; i < n; i++) {
            rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
            int k = (int)(rs % 6);
            a[i] = k == 0 ? ~0ULL : k == 1 ? 0 : k == 2 ? 0x5555555555555555ULL : k == 3 ? 0xAAAAAAAAAAAAAAAAULL : rs * 0x9E3779B97F4A7C15ULL;
            b[i] = a[i];
        }
        for (int rep = 0; rep < 4; rep++) { mul3_scalar(a, n); mul3(b, n); }
        CHECK(!memcmp(a, b, n * 8), "mul3 selftest n=%ld", n);
        /* divexact undoes multiplication: (3^4 a) / 81 = a */
        u64 c[600]; memcpy(c, a, n * 8);
        for (int rep = 0; rep < 4; rep++) mul3_scalar(c, n);
        divexact_multi(c, n, 81, 1);
        CHECK(!memcmp(a, c, n * 8), "divexact selftest n=%ld", n);
    }
    for (long k = 0; k < 1000; k += 37) {           /* 3^k * 3^(-k) = 1 mod 2^512 */
        u64 v[8 + PAD];
        pow3inv(v, 8, k);
        CHECK(v[0] & 1, "pow3inv odd");
        for (long i = 0; i < k; i++) mul3(v, 8);
        int ok = v[0] == 1;
        for (int i = 1; i < 8; i++) ok &= v[i] == 0;
        CHECK(ok, "pow3inv selftest k=%ld", k);
    }
}

/* ---------------------------------------------------------------- exact evaluations (return -1: precision) */
/* lowest 1-bit at or above s of r = u - (u << l) mod 2^(64 pl) */
static long j_of(const u64 *u, long pl, long s, long l) {
    u64 borrow = 0;
    long i0 = s >> 6;
    for (long i = 0; i < pl; i++) {
        long q = 64 * i - l;
        u64 sh = q >= 0 ? get64(u, q) : (q > -64 ? u[0] << (-q) : 0);
        u64 x = u[i];
        u64 r = x - sh - borrow;
        borrow = (x < sh) | ((x - sh) < borrow);
        if (i >= i0) {
            u64 rm = (i == i0) ? r & (~0ULL << (s & 63)) : r;
            if (rm) return 64 * i + __builtin_ctzll(rm);
        }
    }
    return -1;
}

static long ju_of(const u64 *u, long pl, long s) {   /* lowest 1-bit of u at or above s */
    for (long i = s >> 6; i < pl; i++) {
        u64 w = (i == (s >> 6)) ? u[i] & (~0ULL << (s & 63)) : u[i];
        if (w) return 64 * i + __builtin_ctzll(w);
    }
    return -1;
}

static long v2diff(const u64 *u, long pl, long j) {  /* v2((u >> j) - u), known mod 2^(64 pl - j) */
    long P = 64 * pl; u64 borrow = 0;
    for (long i = 0; j + 64 * i < P; i++) {
        u64 a = get64(u, j + 64 * i), b = u[i];
        u64 d = a - b - borrow;
        borrow = (a < b) | ((a - b) < borrow);
        long valid = P - (j + 64 * i);
        if (valid < 64) d &= (1ULL << valid) - 1;
        if (d) return 64 * i + __builtin_ctzll(d);
    }
    return -1;
}

static long n_hp = 0;                     /* high-precision recomputations (atomic add) */
static u64 *hp_u(long N, long k0, long *plh) {
    long B = 2 * N + 2 * k0 + 10 + 256;
    *plh = B / 64 + 1;
    u64 *uh = calloc((size_t)(*plh + PAD), 8);
    CHECK(uh, "calloc");
    pow3inv(uh, *plh, k0);
    __atomic_fetch_add(&n_hp, 1, __ATOMIC_RELAXED);
    fprintf(stderr, "note: high-precision recomputation at N = %ld, k0 = %ld\n", N, k0);
    return uh;
}

/* T(k0) = 2 3^(k0-1), the order of 2 mod 3^k0 (2 is a primitive root mod every 3^k); 0 if k0 > 40
   (then T > 2 3^39 > 8e18 exceeds every l) */
static u64 ord2(long k0) {
    if (k0 < 1 || k0 > 40) return 0;
    u64 T = 2; for (long i = 1; i < k0; i++) T *= 3;
    return T;
}

static long n_rule = 0;                   /* evaluations done by the periodicity rule */
/* k0 + t for l <= s (t = j - l), or 0 if t < 1.
   Periodicity rule: if T(k0) | l, then 3^k0 | 2^l - 1 and r_l = -C with C = (2^l - 1)/3^k0 an integer,
   0 <= C - 1 < 2^l <= 2^s; -C = ~(C - 1) 2-adically, so bit s of r_l is 1 and j = s exactly. */
static long val_l(const u64 *u, long pl, long N, long k0, long s, long l) {
    CHECK(l >= 1 && l <= s, "val_l range");
    u64 T = ord2(k0);
    if (T && (u64)l % T == 0) {
        __atomic_fetch_add(&n_rule, 1, __ATOMIC_RELAXED);
        long t = s - l;
        return t >= 1 ? k0 + t : 0;
    }
    long j = j_of(u, pl, s, l);
    if (j < 0) {
        long plh; u64 *uh = hp_u(N, k0, &plh);
        j = j_of(uh, plh, s, l);
        free(uh);
        CHECK(j >= 0, "precision even at B bits: N=%ld k0=%ld l=%ld", N, k0, l);
    }
    long t = j - l;
    return t >= 1 ? k0 + t : 0;
}

/* case (A): l > s; returns k0 + t or 0 */
static long caseA_gen(const u64 *u, long pl, long N, long k0, long s, int *fail) {
    *fail = 0;
    long ju = ju_of(u, pl, s);
    if (ju < 0) { *fail = 1; return 0; }
    if (ju == s || ju > N + k0 + 2) return 0;
    long t = v2diff(u, pl, ju);
    if (t < 0) { *fail = 1; return 0; }
    CHECK(t >= 1, "caseA t");
    return k0 + t;
}

static long caseA(const u64 *u, long pl, long N, long k0, long s) {
    /* fast path: ju within the first 64 bits above s and the low limb of (u >> ju) - u nonzero */
    u64 w = get64(u, s);
    if (w && s + 128 <= 64 * pl) {
        long ju = s + __builtin_ctzll(w);
        if (ju == s || ju > N + k0 + 2) return 0;
        u64 d = get64(u, ju) - u[0];
        if (d) { long t = __builtin_ctzll(d); CHECK(t >= 1, "caseA fast t"); return k0 + t; }
    }
    int fail;
    long v = caseA_gen(u, pl, N, k0, s, &fail);
    if (fail) {
        long plh; u64 *uh = hp_u(N, k0, &plh);
        v = caseA_gen(uh, plh, N, k0, s, &fail);
        free(uh);
        CHECK(!fail, "caseA precision even at B bits: N=%ld k0=%ld", N, k0);
    }
    return v;
}

/* case (C): window evaluation of one l <= LS (s >= S0 > LS + 64) */
static long small_eval(const u64 *u, long pl, long N, long k0, long s, long l, long *nexact) {
    u64 X = get64(u, s - 64), Y = get64(u, s - 64 - l);
    if (X != Y) {
        u64 borrow = X < Y;
        for (int i = 0; i < 4; i++) {
            u64 a = get64(u, s + 64 * i), b = get64(u, s - l + 64 * i);
            u64 r = a - b - borrow;
            borrow = (a < b) | ((a - b) < borrow);
            if (r) {
                long t = (s + 64 * i + __builtin_ctzll(r)) - l;
                return t >= 1 ? k0 + t : 0;
            }
        }
    }
    (*nexact)++;
    return val_l(u, pl, N, k0, s, l);
}

/* ---------------------------------------------------------------- scan keys: flat list + bitmap filter */
/* key i: a 64-bit value; info i = n << 12 | bmask << 10 | r  (bmask bit b: the key is bits r..r+63 of V_b) */
typedef struct {
    int bmb;
    u64 *key; uint32_t *info; long nk, cap;
    u64 *bm;
} KeySet;

static void ks_init(KeySet *ks, long maxkeys) {
    ks->bmb = 16; while ((1L << ks->bmb) < 512 * maxkeys && ks->bmb < 24) ks->bmb++;
    ks->cap = maxkeys + 8;
    ks->key = aligned_alloc(64, (size_t)((ks->cap + 7) / 8 * 8) * 8);
    ks->info = calloc(ks->cap, 4);
    ks->bm = calloc((1L << ks->bmb) / 64, 8);
    ks->nk = 0;
    CHECK(ks->key && ks->info && ks->bm, "alloc");
}

static inline void ks_add(KeySet *ks, u64 k, int n, int bmask, int r) {
    CHECK(ks->nk < ks->cap, "key capacity");
    ks->key[ks->nk] = k; ks->info[ks->nk] = ((uint32_t)n << 12) | ((uint32_t)bmask << 10) | (uint32_t)r;
    ks->nk++;
    u64 bi = k >> (64 - ks->bmb);
    ks->bm[bi >> 6] |= 1ULL << (bi & 63);
}

static void ks_clear(KeySet *ks) {
    for (long i = 0; i < ks->nk; i++) { u64 bi = ks->key[i] >> (64 - ks->bmb); ks->bm[bi >> 6] = 0; }
    ks->nk = 0;
}

/* ---------------------------------------------------------------- one thread: k0 in [klo, khi] */
typedef struct {
    long klo, khi;
    long best[MAXNN];
    long *rows;                           /* rows[k0] for N index 0 (or NULL) */
    long nwin, nexact, nkeyhit, nscanhit, nprobe, nbm;
    double secs, init_secs;
} Job;

/* a key match at limb q: check the whole W-bit window at p = 64 q - r against V_b and evaluate l = s - p */
static void scan_hit(Job *jb, const u64 *u, const KeySet *ks, long i, long q, long k0, const long *s_of,
                     const long *pmax, long *bk, u64 (*V)[2][MAXWL]) {
    jb->nkeyhit++;
    uint32_t inf = ks->info[i];
    int n = inf >> 12, bmask = (inf >> 10) & 3, r = inf & 1023;
    long p = 64 * q - r;
    if (p < 0 || p > pmax[n]) return;
    for (int b = 0; b < 2; b++) {
        if (!(bmask >> b & 1)) continue;
        int eq = 1;
        for (int j = 0; j < WL && eq; j++) eq = get64(u, p + 64 * j) == V[n][b][j];
        if (eq) {
            jb->nscanhit++;
            long v = val_l(u, PL, Ns[n], k0, s_of[n], s_of[n] - p);
            if (v > bk[n]) bk[n] = v;
            return;                       /* V0 != V1, so at most one matches */
        }
    }
}

static void *run_job(void *arg) {
    Job *jb = arg;
    double t0 = now();
    u64 *u = aligned_alloc(64, (size_t)((PL + PAD + 7) / 8 * 8) * 8);
    CHECK(u, "alloc u");
    pow3inv(u, PL, jb->khi);
    jb->init_secs = now() - t0;
    KeySet ks; ks_init(&ks, 2L * 64 * GS * nN + 16);
    static __thread u64 V[MAXNN][2][MAXWL];
    long s_of[MAXNN], pmax[MAXNN], bk[MAXNN];
    for (int n = 0; n < nN; n++) jb->best[n] = 0;
    for (long k0 = jb->khi; k0 >= jb->klo; k0--) {
        if (k0 < jb->khi) mul3(u, PL);          /* u = 3^(-k0) mod 2^(64 PL) */
        long qlim = -1;
        for (int n = 0; n < nN; n++) {
            long N = Ns[n];
            bk[n] = 0; pmax[n] = -1;
            if (k0 > N) continue;
            long s = N - k0 > 1 ? N - k0 : 1;
            s_of[n] = s;
            long b = caseA(u, PL, N, k0, s);
            if (EXACT || s < S0) {
                for (long l = 1; l <= s; l++) { long v = val_l(u, PL, N, k0, s, l); if (v > b) b = v; }
                jb->nexact += s;
            } else {
                u64 A = get64(u, s);
                for (long l = 1; l <= LS; l++) {
                    u64 d = A - get64(u, s - l);
                    if ((d & FMASK[l]) <= 1) {
                        jb->nwin++;
                        long v = small_eval(u, PL, N, k0, s, l, &jb->nexact);
                        if (v > b) b = v;
                    }
                }
                /* keys for case (D): bits r..r+63 of V0 and of V1 (one entry when they are equal) */
                for (int i = 0; i < WL; i++) V[n][0][i] = get64(u, s + 64 * i);
                u64 br = 1;
                for (int i = 0; i < WL; i++) { V[n][1][i] = V[n][0][i] - br; br = br && V[n][0][i] == 0; }
                for (int r = 0; r < 64 * GS; r++) {
                    int i = r >> 6, sh = r & 63;
                    u64 k0v = sh ? (V[n][0][i] >> sh) | (V[n][0][i + 1] << (64 - sh)) : V[n][0][i];
                    u64 k1v = sh ? (V[n][1][i] >> sh) | (V[n][1][i + 1] << (64 - sh)) : V[n][1][i];
                    if (k0v == k1v) ks_add(&ks, k0v, n, 3, r);
                    else { ks_add(&ks, k0v, n, 1, r); ks_add(&ks, k1v, n, 2, r); }
                }
                pmax[n] = s - LS - 1;
                CHECK(pmax[n] >= 0, "pmax");
                long q = GS * ((pmax[n] + 64L * GS - 1) / (64L * GS));
                CHECK(64 * q + 64 * WL <= 64 * PL, "scan range");
                if (q > qlim) qlim = q;
            }
            bk[n] = b;
        }
        if (ks.nk) {
            const u64 *bm = ks.bm; const int sb = 64 - ks.bmb;
            for (long q = 0; q <= qlim; q += GS) {
                u64 w = u[q], bi = w >> sb;
                if ((bm[bi >> 6] >> (bi & 63)) & 1) {
                    jb->nbm++;
                    long i = 0;
#ifdef __AVX512F__
                    __m512i wv = _mm512_set1_epi64((long long)w);
                    for (; i + 8 <= ks.nk; i += 8) {
                        __mmask8 m = _mm512_cmpeq_epu64_mask(_mm512_load_si512((const void *)(ks.key + i)), wv);
                        while (m) { int bit = __builtin_ctz(m); m &= m - 1; scan_hit(jb, u, &ks, i + bit, q, k0, s_of, pmax, bk, V); }
                    }
#endif
                    for (; i < ks.nk; i++) if (ks.key[i] == w) scan_hit(jb, u, &ks, i, q, k0, s_of, pmax, bk, V);
                }
            }
            jb->nprobe += qlim / GS + 1;
            ks_clear(&ks);
        }
        for (int n = 0; n < nN; n++) if (bk[n] > jb->best[n]) jb->best[n] = bk[n];
        if (jb->rows && k0 <= Ns[0]) jb->rows[k0] = bk[0];
    }
    free(u);
    jb->secs = now() - t0;
    return NULL;
}

static int cmp_long(const void *a, const void *b) { long x = *(const long *)a, y = *(const long *)b; return (x > y) - (x < y); }

/* one pass over k0 in [KLO, KHI] for the N in Ns[0..nN) with threshold e; fills best[] */
static double run_pass(int e, long *best, long *rows, int verbose) {
    E_TH = e;
    WL = GS + 1;
    LS = 64 * WL - 1 - E_TH;
    S0 = S0_ARG < 0 ? 512 : S0_ARG;
    if (S0 < LS + 128) S0 = LS + 128;              /* small_eval reads U_64(s - 64 - l) for l <= LS */
    CHECK(LS >= 1 && LS < 600, "LS");
    for (long l = 1; l <= LS; l++) FMASK[l] = (l + E_TH >= 64) ? ~0ULL : ((1ULL << (l + E_TH)) - 1);
    long Nmax = Ns[nN - 1];
    PL = (Nmax + 2048) / 64 + 1;
    long klo = KLO, khi = KHI < 0 || KHI > Nmax ? Nmax : KHI;
    CHECK(klo >= 1 && klo <= khi, "k range");
    /* split [klo, khi] into NTHREADS ranges of about equal work: per k0, the update (PL limbs) plus the scan
       (about (N - k0) / (64 GS) probes, each costing roughly 2 limb updates) */
    Job *jobs = calloc(NTHREADS, sizeof(Job));
    CHECK(jobs, "alloc jobs");
    {
        double tot = 0;
        for (long k = klo; k <= khi; k++) { double w = PL; for (int n = 0; n < nN; n++) if (Ns[n] >= k) w += 2.0 * (Ns[n] - k) / (64.0 * GS); tot += w; }
        double acc = 0; int t = 0; long start = klo;
        for (long k = klo; k <= khi && t < NTHREADS - 1; k++) {
            double w = PL; for (int n = 0; n < nN; n++) if (Ns[n] >= k) w += 2.0 * (Ns[n] - k) / (64.0 * GS);
            acc += w;
            if (acc >= tot * (t + 1) / NTHREADS) { jobs[t].klo = start; jobs[t].khi = k; start = k + 1; t++; }
        }
        for (; t < NTHREADS; t++) { jobs[t].klo = start; jobs[t].khi = khi; start = khi + 1; }
    }
    for (int t = 0; t < NTHREADS; t++) jobs[t].rows = rows;
    double t0 = now();
    pthread_t th[64];
    for (int t = 0; t < NTHREADS; t++) {
        if (jobs[t].klo > jobs[t].khi) continue;
        CHECK(pthread_create(&th[t], NULL, run_job, &jobs[t]) == 0, "pthread_create");
    }
    for (int t = 0; t < NTHREADS; t++) if (jobs[t].klo <= jobs[t].khi) pthread_join(th[t], NULL);
    double secs = now() - t0;
    for (int n = 0; n < nN; n++) best[n] = 0;
    for (int t = 0; t < NTHREADS; t++) {
        if (jobs[t].klo > jobs[t].khi) continue;
        for (int n = 0; n < nN; n++) if (jobs[t].best[n] > best[n]) best[n] = jobs[t].best[n];
        if (verbose)
            fprintf(stderr, "thread %d: k0 in [%ld, %ld]: %.1f s (init %.1f s); window evals %ld, exact %ld, bitmap hits %ld, "
                    "key hits %ld, scan hits %ld, probes %ld\n", t, jobs[t].klo, jobs[t].khi, jobs[t].secs, jobs[t].init_secs,
                    jobs[t].nwin, jobs[t].nexact, jobs[t].nbm, jobs[t].nkeyhit, jobs[t].nscanhit, jobs[t].nprobe);
    }
    if (verbose)
        fprintf(stderr, "pass: E=%d GS=%d W=%d LS=%d S0=%ld PL=%ld threads=%d exact=%d, %d N up to %ld: %.2f s; "
                "hp recomputations %ld; periodicity rule %ld\n", E_TH, GS, 64 * WL, LS, S0, PL, NTHREADS, EXACT, nN, Nmax,
                secs, n_hp, n_rule);
    free(jobs);
    return secs;
}

int main(int argc, char **argv) {
    selftest();
    int i = 1, e0 = 15;
    for (; i < argc && argv[i][0] == '-'; i++) {
        if (!strcmp(argv[i], "-E")) e0 = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-g")) GS = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-S")) S0_ARG = atol(argv[++i]);
        else if (!strcmp(argv[i], "-j")) NTHREADS = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-x")) EXACT = 1;
        else if (!strcmp(argv[i], "-r")) ROWS = argv[++i];
        else if (!strcmp(argv[i], "-k")) { CHECK(sscanf(argv[++i], "%ld:%ld", &KLO, &KHI) == 2, "-k"); }
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    static long all[MAXNN], res[MAXNN], ex[MAXNN], eused[MAXNN];
    static double tsec[MAXNN];
    int nall = 0;
    for (; i < argc; i++) { CHECK(nall < MAXNN, "too many N"); all[nall++] = atol(argv[i]); }
    CHECK(nall >= 1, "no N given");
    qsort(all, nall, sizeof(long), cmp_long);
    for (int n = 0; n < nall; n++) CHECK(all[n] >= 2 && (n == 0 || all[n] > all[n - 1]), "N values must be distinct and >= 2");
    CHECK(GS >= 1 && GS + 1 <= MAXWL, "GS");
    CHECK(e0 >= 1 && e0 <= 60, "E");
    CHECK(NTHREADS >= 1 && NTHREADS <= 64, "threads");
    int partial = KLO != 1 || (KHI >= 0 && KHI < all[nall - 1]);
    long *rows = NULL;
    if (ROWS) rows = calloc(all[0] + 1, sizeof(long));
    /* pass 1 with e0; then the uncertified N again with e = min(best - N) (each such pass certifies them all) */
    nN = nall; memcpy(Ns, all, sizeof(long) * nall);
    int e = e0;
    for (int pass = 1; nN > 0; pass++) {
        long best[MAXNN];
        double secs = run_pass(e, best, pass == 1 ? rows : NULL, 1);
        int nn = 0, emin = 60;
        for (int n = 0; n < nN; n++) {
            int idx = 0; while (all[idx] != Ns[n]) idx++;
            res[idx] = best[n]; eused[idx] = e; tsec[idx] += secs;
            int cert = EXACT || best[n] >= Ns[n] + e || Ns[n] - 1 < S0;   /* N - 1 < S0: every k0 in case (B) */
            ex[idx] = cert;
            if (!cert && !partial) { Ns[nn++] = Ns[n]; if (best[n] - Ns[n] < emin) emin = (int)(best[n] - Ns[n]); }
        }
        if (partial || nn == 0) break;
        CHECK(emin >= 1 && emin < e, "rerun threshold %d (pass %d)", emin, pass);
        fprintf(stderr, "%d N not certified with E = %d: rerun with E = %d\n", nn, e, emin);
        nN = nn; e = emin;
    }
    for (int n = 0; n < nall; n++)
        printf("%ld %ld %ld %s E=%ld %.2fs\n", all[n], res[n], res[n] - all[n],
               partial ? "partial" : ex[n] ? "certified" : "UNCERTIFIED", eused[n], tsec[n]);
    if (ROWS) {
        FILE *f = fopen(ROWS, "w"); CHECK(f, "rows file");
        for (long k = 1; k <= all[0]; k++) fprintf(f, "%ld\n", rows[k]);
        fclose(f);
    }
    return 0;
}
