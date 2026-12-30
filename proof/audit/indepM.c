/* indepM.c -- audit: an independent exact engine for M(N) (Lemma 7 of notes/proof_cycles.md).
 *
 * M(N) = max over odd n < 2^N of k(n) + k(N(n))   (k = climb = v2(n+1), N(n) = next local minimum).
 * Lemma 7: with u = 3^(-k0) (2-adic), s = max(N - k0, 1), r_l = u (1 - 2^l) and j = the lowest 1-bit of r_l
 * at or above bit s, the pair (k0, l) contributes k0 + t with t = j - l whenever t >= 1, and M(N) is the
 * largest contribution over 1 <= k0 <= N, l >= 1.
 *
 * Structure (deliberately unlike fast_two_rise_max in blocker_search.py):
 *  - k0 runs UPWARD 1, 2, ..., N; u = 3^(-k0) mod 2^BV is obtained from 3^(-(k0-1)) by exact 2-adic division
 *    by 3 (word-wise Hensel division with the inverse 0xAAAAAAAAAAAAAAAB), with BV = 64 ceil((1.6N + 256)/64).
 *    Every read of u is guarded: touching a bit >= BV aborts ("precision").  3 u_new == u_old is re-checked in
 *    full at k0 = 1, 2, every 4096th k0 and k0 = N.
 *  - l > s.  Bits s..l-1 of r_l equal those of u, and r_l >> l = (u >> l) - u (no borrow at bit l).  t >= 1
 *    forces bits s..l of r_l to be 0: bits s..l-1 of u are 0 and bit l of u is 1, i.e. l = j_u, the lowest
 *    1-bit of u at or above s (only if j_u > s).  Then t = v2((u >> j_u) - u), evaluated exactly.
 *  - l <= s.  With p = s - l:  r_l >> s = (u >> s) - (u >> p) - beta_l, where beta_l in {0,1} is the borrow
 *    out of the low s bits, beta_l = [u mod 2^s < (u mod 2^p) 2^l].  The contribution is base + v - l with
 *    base = k0 + s and v = v2(r_l >> s).
 *      * l <= 126: exact (beta by a top-down comparison of the low parts, then v word by word).
 *      * 127 <= l <= s: a contribution >= N + 1 needs v >= l + 1 >= 128 (base = N here, as s >= 127 means
 *        k0 < N), hence  (u >> p) == A - beta (mod 2^128)  with A = bits s..s+127 of u.  The aligned 64-bit
 *        word u[q], q = ceil(p/64), o = 64q - p in [0,63], is then bits o..o+63 of A or of A - 1.  All 128 such
 *        keys go into a 2^16-bit hash bitmap; every aligned word u[q] (q <= ceil((s-127)/64)) is looked up and
 *        every (q, o) match is evaluated exactly.  Every l not flagged contributes at most N.
 *    Since M(N) >= N + 1 (n = 2^N - 1), nothing at most N can be the maximum; the result is asserted >= N + 1.
 *  - A witness (k0, l, t, a) of the maximum is kept; a = r_l mod 2^(l+t) must be odd and < 2^s, and
 *    n = a 2^k0 - 1 then attains k(n) + k(N(n)) = M(N) (checked independently by check_witness.py).
 *
 * Usage: indepM [-rows] [-exact] [-w DIR] N1 N2 ...
 *   -rows   also print the per-k0 maxima ("ROW N k0 value"; exact whenever value >= N + 1, or with -exact)
 *   -exact  evaluate every l <= s exactly (slow; for testing the filter)
 *   -w DIR  write the witness a (hex) to DIR/witness_N.txt
 * Output per N:  "M N value k0 l t seconds"
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;

static u64 *U, *UOLD;        /* u = 3^(-k0) mod 2^BV in WV words (+2 zero padding words) */
static long WV, BV;
static u64 BM[1024];         /* 2^16-bit hash bitmap */
static int opt_rows = 0, opt_exact = 0;
static const char *wdir = NULL;

#define LEX 126              /* l <= LEX evaluated exactly; l >= LEX + 1 = 127 through the 128-bit filter */
#define HMUL 0x9E3779B97F4A7C15ULL

static void die(const char *msg, long a, long b)
{
    fprintf(stderr, "FATAL: %s (%ld, %ld)\n", msg, a, b);
    fflush(stdout);
    exit(3);
}

/* bits [pos, pos + 64) of u, zero at negative positions; aborts if any bit >= BV would be read */
static inline u64 getbits(long pos)
{
    if (pos >= 0) {
        if (pos + 64 > BV) die("precision: read beyond the valid bits", pos, BV);
        long w = pos >> 6;
        int sh = (int)(pos & 63);
        if (sh == 0) return U[w];
        return (U[w] >> sh) | (U[w + 1] << (64 - sh));
    }
    if (pos <= -64) return 0;
    return U[0] << (-pos);
}

/* u <- u / 3 (mod 2^BV), exact 2-adic division */
static void div3(void)
{
    u64 b = 0;
    for (long i = 0; i < WV; i++) {
        u64 x = U[i];
        u64 d = x - b;
        u64 under = x < b;
        u64 q = d * 0xAAAAAAAAAAAAAAABULL;                 /* 3 q == d (mod 2^64) */
        u64 h = (u64)(q > 0x5555555555555555ULL) + (u64)(q > 0xAAAAAAAAAAAAAAAAULL);  /* floor(3q / 2^64) */
        U[i] = q;
        b = h + under;                                      /* 3q = x - b_in + 2^64 (h + under) */
    }
}

/* check 3 U == UOLD (mod 2^BV) */
static void check_div(long k0)
{
    u64 c = 0;
    for (long i = 0; i < WV; i++) {
        unsigned __int128 y = (unsigned __int128)U[i] * 3 + c;
        if ((u64)y != UOLD[i]) die("division check failed at k0", k0, i);
        c = (u64)(y >> 64);
    }
}

static long lowest_one_at_or_above(long s)
{
    long w = s >> 6;
    if (w >= WV) die("precision: s beyond the valid bits", s, BV);
    u64 x = U[w] & (~0ULL << (s & 63));
    while (x == 0) {
        w++;
        if (w >= WV) die("precision: no 1-bit of u at or above s", s, BV);
        x = U[w];
    }
    return (w << 6) + __builtin_ctzll(x);
}

/* v2((u >> l) - u), l >= 1 */
static long eval_high(long l)
{
    u64 br = 0;
    for (long i = 0;; i++) {
        u64 a = getbits(l + 64 * i), b = U[i];
        u64 d = a - b - br;
        br = (u64)(a < b) | ((u64)(a == b) & br);
        if (d) return 64 * i + __builtin_ctzll(d);
    }
}

/* v = v2(r_l >> s) for 1 <= l <= s, r_l = u - (u << l) */
static long eval_low(long s, long l)
{
    long p = s - l;
    u64 beta = 0;
    for (long top = s; top > 0; top -= 64) {               /* compare u mod 2^s with (u mod 2^p) << l */
        u64 X = getbits(top - 64), Y = getbits(top - 64 - l);
        if (X != Y) { beta = X < Y; break; }
    }
    u64 br = beta;
    for (long i = 0;; i++) {
        u64 a = getbits(s + 64 * i), b = getbits(p + 64 * i);
        u64 d = a - b - br;
        br = (u64)(a < b) | ((u64)(a == b) & br);
        if (d) return 64 * i + __builtin_ctzll(d);
    }
}

/* witness: a = r_l mod 2^j, j = l + t; returns the number of words, fills A */
static long make_witness(long l, long j, u64 *A)
{
    long nw = (j + 63) >> 6;
    u64 br = 0;
    for (long i = 0; i < nw; i++) {
        u64 x = U[i], y = getbits(64 * i - l);             /* word i of u << l */
        u64 d = x - y - br;
        br = (u64)(x < y) | ((u64)(x == y) & br);
        A[i] = d;
    }
    if (j & 63) A[nw - 1] &= (~0ULL) >> (64 - (j & 63));
    return nw;
}

static double now(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

static int compute(long N)
{
    double t0 = now();
    BV = 64 * ((long)((1.6 * N + 256) / 64) + 1);
    WV = BV / 64;
    U = calloc(WV + 2, 8);
    UOLD = calloc(WV + 2, 8);
    u64 *WIT = calloc(WV + 2, 8);
    long *row = calloc(N + 1, sizeof(long));
    if (!U || !UOLD || !WIT || !row) die("out of memory", N, 0);
    U[0] = 1;                                               /* 3^0 */
    long best = 0, wk = 0, wl = 0, wt = 0, wnw = 0, wsv = 0;
    long nflag = 0, nexact = 0;
    u64 keyA[64], keyB[64];
    for (long k0 = 1; k0 <= N; k0++) {
        int chk = (k0 <= 2 || (k0 & 4095) == 0 || k0 == N);
        if (chk) memcpy(UOLD, U, WV * 8);
        div3();
        if (chk) check_div(k0);
        long s = (N - k0 > 1) ? N - k0 : 1;
        long base = k0 + s;
        long bk = 0, bl = 0, bt = 0;
        /* l > s: only l = j_u */
        long ju = lowest_one_at_or_above(s);
        if (ju > s) {
            if (ju > N + k0 + 2) die("j_u above the feasible range", k0, ju);
            long t = eval_high(ju);
            if (t < 1) die("t < 1 for l = j_u", k0, ju);
            if (k0 + t > bk) { bk = k0 + t; bl = ju; bt = t; }
        }
        /* l <= s, exactly */
        long lx = opt_exact ? s : (s < LEX ? s : LEX);
        for (long l = 1; l <= lx; l++) {
            long v = eval_low(s, l);
            long t = s + v - l;
            nexact++;
            if (t >= 1 && k0 + t > bk) { bk = k0 + t; bl = l; bt = t; }
        }
        /* 127 <= l <= s, through the filter */
        if (!opt_exact && s > LEX) {
            u64 a0 = getbits(s), a1 = getbits(s + 64);
            u64 b0 = a0 - 1, b1 = a1 - (a0 == 0);          /* A - 1 (mod 2^128) */
            for (int o = 0; o < 64; o++) {
                keyA[o] = o ? (a0 >> o) | (a1 << (64 - o)) : a0;
                keyB[o] = o ? (b0 >> o) | (b1 << (64 - o)) : b0;
                u64 h1 = (keyA[o] * HMUL) >> 48, h2 = (keyB[o] * HMUL) >> 48;
                BM[h1 >> 6] |= 1ULL << (h1 & 63);
                BM[h2 >> 6] |= 1ULL << (h2 & 63);
            }
            long pmax = s - (LEX + 1);
            long qmax = (pmax + 63) >> 6;
            for (long q = 0; q <= qmax; q++) {
                u64 w = U[q];
                u64 h = (w * HMUL) >> 48;
                if (!((BM[h >> 6] >> (h & 63)) & 1)) continue;
                u64 mask = 0;
                for (int o = 0; o < 64; o++)
                    if (keyA[o] == w || keyB[o] == w) mask |= 1ULL << o;
                while (mask) {
                    int o = __builtin_ctzll(mask);
                    mask &= mask - 1;
                    long p = 64 * q - o;
                    if (p < 0 || p > pmax) continue;
                    long l = s - p;
                    long v = eval_low(s, l);
                    long t = s + v - l;
                    nflag++;
                    if (t >= 1 && k0 + t > bk) { bk = k0 + t; bl = l; bt = t; }
                }
            }
            for (int o = 0; o < 64; o++) {
                u64 h1 = (keyA[o] * HMUL) >> 48, h2 = (keyB[o] * HMUL) >> 48;
                BM[h1 >> 6] &= ~(1ULL << (h1 & 63));
                BM[h2 >> 6] &= ~(1ULL << (h2 & 63));
            }
        }
        (void)base;
        row[k0] = bk;
        if (bk > best) {
            best = bk; wk = k0; wl = bl; wt = bt; wsv = s;
            wnw = make_witness(bl, bl + bt, WIT);
            /* a must be odd and < 2^s */
            if (!(WIT[0] & 1)) die("witness a is even", k0, bl);
            for (long i = 0; i < wnw; i++) {
                u64 hi = (64 * i >= s) ? ~0ULL : ((s - 64 * i >= 64) ? 0 : (~0ULL << (s - 64 * i)));
                if (WIT[i] & hi) die("witness a >= 2^s", k0, bl);
            }
        }
    }
    if (best < N + 1) die("result below N + 1", N, best);
    double dt = now() - t0;
    printf("M %ld %ld %ld %ld %ld %.1f  (exact evals %ld, flagged %ld, BV %ld)\n",
           N, best, wk, wl, wt, dt, nexact, nflag, BV);
    if (opt_rows)
        for (long k0 = 1; k0 <= N; k0++) printf("ROW %ld %ld %ld\n", N, k0, row[k0]);
    if (wdir) {
        char path[4096];
        snprintf(path, sizeof path, "%s/witness_%ld.txt", wdir, N);
        FILE *f = fopen(path, "w");
        if (!f) die("cannot write witness", N, 0);
        fprintf(f, "N %ld\nM %ld\nk0 %ld\nl %ld\nt %ld\ns %ld\na ", N, best, wk, wl, wt, wsv);
        long top = wnw - 1;
        while (top > 0 && WIT[top] == 0) top--;
        fprintf(f, "%llx", (unsigned long long)WIT[top]);
        for (long i = top - 1; i >= 0; i--) fprintf(f, "%016llx", (unsigned long long)WIT[i]);
        fprintf(f, "\n");
        fclose(f);
    }
    fflush(stdout);
    free(U); free(UOLD); free(WIT); free(row);
    return 0;
}

int main(int argc, char **argv)
{
    int any = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-rows")) { opt_rows = 1; continue; }
        if (!strcmp(argv[i], "-exact")) { opt_exact = 1; continue; }
        if (!strcmp(argv[i], "-w") && i + 1 < argc) { wdir = argv[++i]; continue; }
        long N = atol(argv[i]);
        if (N < 1 || N > 100000000) { fprintf(stderr, "bad N %s\n", argv[i]); return 2; }
        compute(N);
        any = 1;
    }
    if (!any) { fprintf(stderr, "usage: indepM [-rows] [-exact] [-w DIR] N1 N2 ...\n"); return 2; }
    return 0;
}
