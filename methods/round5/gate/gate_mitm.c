/* gate_mitm.c (agent "gate", round 5, 28 Dec 2026).
 * Exact meet-in-the-middle search for two-block languages of the phi-map, in particular A_3.
 *
 * x-form: phi(x) = (9x + s)/8 on D = 8Z u (8Z-1), s = [x = 7 mod 8].  A block of M letters acts as
 *     x  ->  (9^M x + c_beta) / 2^(3M)     (defined iff 9^M x + c_beta = 0 mod 2^(3M), i.e. x = rho_beta mod 2^(3M)).
 * For A_3: M = 8, c_T = (E - D)/2 = 13113800 (T_3 = 01101001), c_Tbar = (E + D)/2 = 13155705,
 *     E = 9^8 - 8^8 = 26269505, D = D_3 = 41905.  (Block integrality <=> letter-level integrality: see gate.md.)
 * A block word w of length J fixes x mod 2^(BITS J), BITS = 3M; r(w) = least nonnegative representative.
 * F^j(r + 2^(BITS j) t) = F^j(r) + 9^(M j) t  (F = block maps).
 *
 * MITM: w = w1 w2 (|w1| = J1, |w2| = J2).  x = r1 + 2^(BITS J1) s with
 *     s = (A(w2) - Bv(w1)) mod 2^(BITS J2),  A = r(w2) 9^(-M J1),  Bv = Y(w1) 9^(-M J1)  (mod 2^(BITS J2)),
 *     Y(w1) = F^(J1)(r1) mod 2^(BITS J2).
 * The search keeps 64-bit keys (top 64 bits of A, Bv); true s lies in [(Delta-1), (Delta+1)) * 2^(BITS J2 - 64),
 * Delta = keyA - keyB mod 2^64.  It outputs the KC pairs with the smallest Delta; gate_verify.py recomputes
 * every candidate exactly (Python big integers, independent code) and checks it by direct simulation.
 * Completeness: every pair with Delta <= THR is scanned (THR printed); the final list is exact up to the +-1
 * key-unit ambiguity, so the verifier reports only the first KC/2 exact values.
 *
 * usage: gate_mitm M c0 c1 J J1 KC nthreads
 *   (J2 = J - J1; J1 = 0 is brute force over all 2^J words.)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>
#include <time.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

#define MAXL 40
#define MAXJ 80

static int M, BITS, J, J1, J2, P1, P2, m2, L2, KC, NT;
static u64 MUL, MASKB, RHO[2];
static int64_t C[2];
static u64 P9[MAXJ + 1][MAXL];
static u64 INVB[MAXJ + 1];
static u64 INV[MAXL];

typedef struct { u64 key; u32 idx; u32 pad; } ent;
static ent *TAB; static u64 NTAB;
static u32 *START; static int BB;
static u64 THR;

static int limbs(int bits) { return (bits + 63) / 64; }

static void block_step(const u64 *y, u64 *ny, int j, int beta, int L, u64 *Tout) {
    u64 T = ((RHO[beta] - (y[0] & MASKB)) * INVB[j]) & MASKB;
    u64 z[MAXL], w[MAXL]; u128 carry = 0;
    for (int i = 0; i < L; i++) { u128 a = (u128)P9[j][i] * T + y[i] + carry; z[i] = (u64)a; carry = a >> 64; }
    u64 cadd = (u64)C[beta], ext = C[beta] < 0 ? ~0ULL : 0ULL;
    carry = 0;
    for (int i = 0; i < L; i++) { u128 a = (u128)z[i] * MUL + carry + (i == 0 ? cadd : ext); w[i] = (u64)a; carry = a >> 64; }
    for (int i = 0; i < L; i++) ny[i] = (w[i] >> BITS) | (i + 1 < L ? w[i + 1] << (64 - BITS) : 0);
    *Tout = T;
}
static void mulmod(const u64 *a, const u64 *b, u64 *out) {   /* mod 2^m2 */
    u64 res[MAXL]; memset(res, 0, sizeof(res));
    for (int i = 0; i < L2; i++) {
        u128 carry = 0;
        for (int k = 0; i + k < L2; k++) { u128 acc = (u128)a[i] * b[k] + res[i + k] + carry; res[i + k] = (u64)acc; carry = acc >> 64; }
    }
    if (m2 % 64) res[L2 - 1] &= (1ULL << (m2 % 64)) - 1;
    memcpy(out, res, sizeof(u64) * L2);
}
static u64 top64(const u64 *x) {
    int b = m2 - 64, li = b / 64, sh = b % 64;
    return sh ? ((x[li] >> sh) | (x[li + 1] << (64 - sh))) : x[li];
}
/* ---------------- suffix table ---------------- */
static void sdfs(int j, const u64 *y, u64 *r, u64 idx) {
    if (j == J2) {
        u64 A[MAXL], rr[MAXL]; memset(rr, 0, sizeof(rr)); memcpy(rr, r, sizeof(u64) * L2);
        mulmod(rr, INV, A);
        TAB[idx].key = top64(A); TAB[idx].idx = (u32)idx; TAB[idx].pad = 0;
        return;
    }
    int L = limbs(P2 - BITS * j);
    for (int beta = 0; beta < 2; beta++) {
        u64 ny[MAXL], T; block_step(y, ny, j, beta, L, &T);
        int b = BITS * j, li = b / 64, sh = b % 64;
        r[li] |= T << sh; if (sh + BITS > 64) r[li + 1] |= T >> (64 - sh);
        sdfs(j + 1, ny, r, idx | ((u64)beta << j));
        r[li] &= ~(MASKB << sh); if (sh + BITS > 64) r[li + 1] &= ~(MASKB >> (64 - sh));
    }
}
static void sort_table(void) {
    BB = J2 - 2; if (BB < 1) BB = 1; if (BB > 30) BB = 30;
    u64 nb = 1ULL << BB;
    START = calloc(nb + 1, sizeof(u32)); u32 *next = malloc(nb * sizeof(u32));
    for (u64 i = 0; i < NTAB; i++) START[(TAB[i].key >> (64 - BB)) + 1]++;
    for (u64 i = 0; i < nb; i++) START[i + 1] += START[i];
    for (u64 i = 0; i < nb; i++) next[i] = START[i];
    for (u64 i = 0; i < nb; i++) {
        while (next[i] < START[i + 1]) {
            ent e = TAB[next[i]]; u64 d = e.key >> (64 - BB);
            if (d == i) next[i]++;
            else { ent t = TAB[next[d]]; TAB[next[d]] = e; TAB[next[i]] = t; next[d]++; }
        }
    }
    free(next);
    for (u64 i = 0; i < nb; i++) {   /* insertion sort inside buckets */
        for (u32 p = START[i] + 1; p < START[i + 1]; p++) {
            ent e = TAB[p]; u32 q = p;
            while (q > START[i] && TAB[q - 1].key > e.key) { TAB[q] = TAB[q - 1]; q--; }
            TAB[q] = e;
        }
    }
}
/* ---------------- prefix search ---------------- */
typedef struct { u64 d; u64 w1; u32 w2; } cand;
typedef struct { int tid; cand *h; int n; u64 maxd; int maxi; u64 scanned; } tstate;

static void heap_add(tstate *s, u64 d, u64 w1, u32 w2) {
    if (s->n < KC) {
        s->h[s->n].d = d; s->h[s->n].w1 = w1; s->h[s->n].w2 = w2; s->n++;
        if (s->n == KC) { s->maxd = 0; for (int i = 0; i < KC; i++) if (s->h[i].d >= s->maxd) { s->maxd = s->h[i].d; s->maxi = i; } }
        return;
    }
    if (d >= s->maxd) return;
    s->h[s->maxi].d = d; s->h[s->maxi].w1 = w1; s->h[s->maxi].w2 = w2;
    s->maxd = 0; for (int i = 0; i < KC; i++) if (s->h[i].d >= s->maxd) { s->maxd = s->h[i].d; s->maxi = i; }
}
static void leaf(tstate *s, const u64 *y, u64 w1) {
    u64 Y[MAXL], Bv[MAXL]; memset(Y, 0, sizeof(Y)); memcpy(Y, y, sizeof(u64) * L2);
    if (m2 % 64) Y[L2 - 1] &= (1ULL << (m2 % 64)) - 1;
    mulmod(Y, INV, Bv);
    u64 kb = top64(Bv);
    u64 i = kb >> (64 - BB); u64 pos = START[i], end = START[i + 1];
    while (pos < end && TAB[pos].key < kb) pos++;
    u64 thr = (s->n == KC && s->maxd < THR) ? s->maxd : THR;
    for (u64 c = 0; c < NTAB; c++) {
        u64 p = pos + c; if (p >= NTAB) p -= NTAB;
        u64 d = TAB[p].key - kb;
        if (d > thr) break;
        s->scanned++;
        heap_add(s, d, w1, TAB[p].idx);
        thr = (s->n == KC && s->maxd < THR) ? s->maxd : THR;
    }
}
static void pdfs(tstate *s, int j, const u64 *y, u64 w1) {
    if (j == J1) { leaf(s, y, w1); return; }
    int L = limbs(P1 - BITS * j);
    for (int beta = 0; beta < 2; beta++) {
        if (j == 0 && NT == 2 && beta != s->tid) continue;
        u64 ny[MAXL], T; block_step(y, ny, j, beta, L, &T);
        pdfs(s, j + 1, ny, w1 | ((u64)beta << j));
    }
}
static void *thread_main(void *arg) {
    tstate *s = (tstate *)arg; u64 y[MAXL]; memset(y, 0, sizeof(y));
    if (J1 == 0) { if (s->tid == 0) leaf(s, y, 0); }
    else pdfs(s, 0, y, 0);
    return NULL;
}
static int cmpc(const void *a, const void *b) { const cand *x = a, *y = b; return x->d < y->d ? -1 : x->d > y->d; }

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: gate_mitm M c0 c1 J J1 KC nthreads\n"); return 1; }
    M = atoi(argv[1]); C[0] = atoll(argv[2]); C[1] = atoll(argv[3]); J = atoi(argv[4]); J1 = atoi(argv[5]);
    KC = atoi(argv[6]); NT = atoi(argv[7]); if (NT != 2) NT = 1;
    J2 = J - J1; BITS = 3 * M; if (BITS >= 64 || J > MAXJ) { fprintf(stderr, "bad params\n"); return 1; }
    MASKB = (1ULL << BITS) - 1; MUL = 1; for (int i = 0; i < M; i++) MUL *= 9;
    m2 = BITS * J2; L2 = limbs(m2); if (m2 < 64) { fprintf(stderr, "need BITS*J2 >= 64\n"); return 1; }
    P1 = BITS * J + 64; P2 = BITS * J2 + 64;
    if (limbs(P1) + 1 > MAXL) { fprintf(stderr, "too many limbs\n"); return 1; }
    clock_t t0 = clock(); time_t w0 = time(NULL);
    /* inverse of MUL mod 2^64 */
    u64 iv = 1; for (int k = 0; k < 7; k++) iv *= 2 - MUL * iv;
    if (iv * MUL != 1) { fprintf(stderr, "inverse failed\n"); return 1; }
    for (int b = 0; b < 2; b++) RHO[b] = ((u64)(-C[b]) * iv) & MASKB;
    u64 acc = 1; for (int j = 0; j <= J; j++) { INVB[j] = acc & MASKB; acc *= iv; }
    int LP = limbs(P1) + 1;
    memset(P9, 0, sizeof(P9)); P9[0][0] = 1;
    for (int j = 1; j <= J; j++) { u128 c = 0; for (int i = 0; i < LP; i++) { u128 a = (u128)P9[j - 1][i] * MUL + c; P9[j][i] = (u64)a; c = a >> 64; } }
    /* INV = MUL^(-J1) mod 2^m2 via Newton */
    u64 a[MAXL], x[MAXL], t1[MAXL], t2[MAXL]; memset(a, 0, sizeof(a)); memset(x, 0, sizeof(x));
    memcpy(a, P9[J1], sizeof(u64) * L2); if (m2 % 64) a[L2 - 1] &= (1ULL << (m2 % 64)) - 1;
    x[0] = 1;
    for (int it = 0; it < 14; it++) {   /* x <- x (2 - a x) */
        mulmod(a, x, t1);
        u64 two[MAXL]; memset(two, 0, sizeof(two)); two[0] = 2;
        u128 br = 0; for (int i = 0; i < L2; i++) { u128 d = (u128)two[i] - t1[i] - br; t2[i] = (u64)d; br = (d >> 64) ? 1 : 0; }
        if (m2 % 64) t2[L2 - 1] &= (1ULL << (m2 % 64)) - 1;
        mulmod(x, t2, x);
    }
    mulmod(a, x, t1); for (int i = 0; i < L2; i++) if (t1[i] != (i == 0)) { fprintf(stderr, "INV check failed\n"); return 1; }
    memcpy(INV, x, sizeof(u64) * L2);
    /* suffix table */
    NTAB = 1ULL << J2; TAB = malloc(NTAB * sizeof(ent)); if (!TAB) { fprintf(stderr, "malloc\n"); return 1; }
    { u64 y[MAXL], r[MAXL]; memset(y, 0, sizeof(y)); memset(r, 0, sizeof(r)); sdfs(0, y, r, 0); }
    double ts = (double)(clock() - t0) / CLOCKS_PER_SEC;
    sort_table();
    double tsort = (double)(clock() - t0) / CLOCKS_PER_SEC;
    /* threshold: expected spacing of all 2^J values in key space is 2^(64-J) */
    int e = 64 - J; if (e < 0) e = 0;
    long double thr = (long double)8 * KC * (long double)(1ULL << (e > 62 ? 62 : e));
    if (J1 == 0) thr = (long double)8 * KC * (long double)(1ULL << (e > 62 ? 62 : e));
    THR = thr > 9.2e18L ? (u64)9200000000000000000ULL : (u64)thr;
    tstate st[2]; pthread_t th[2];
    for (int t = 0; t < NT; t++) { st[t].tid = t; st[t].h = malloc(sizeof(cand) * KC); st[t].n = 0; st[t].maxd = 0; st[t].maxi = 0; st[t].scanned = 0; }
    if (NT == 2) { for (int t = 0; t < 2; t++) pthread_create(&th[t], NULL, thread_main, &st[t]); for (int t = 0; t < 2; t++) pthread_join(th[t], NULL); }
    else thread_main(&st[0]);
    cand *all = malloc(sizeof(cand) * 2 * KC); int n = 0; u64 scanned = 0;
    for (int t = 0; t < NT; t++) { memcpy(all + n, st[t].h, sizeof(cand) * st[t].n); n += st[t].n; scanned += st[t].scanned; }
    qsort(all, n, sizeof(cand), cmpc); if (n > KC) n = KC;
    printf("params M %d c0 %lld c1 %lld J %d J1 %d J2 %d BITS %d rho0 %llu rho1 %llu KC %d THR %llu found %d scanned %llu\n",
           M, (long long)C[0], (long long)C[1], J, J1, J2, BITS, (unsigned long long)RHO[0], (unsigned long long)RHO[1], KC,
           (unsigned long long)THR, n, (unsigned long long)scanned);
    printf("time suffix %.1f sort %.1f total_cpu %.1f wall %ld\n", ts, tsort - ts, (double)(clock() - t0) / CLOCKS_PER_SEC, (long)(time(NULL) - w0));
    for (int i = 0; i < n; i++) printf("cand %llu %llu %u\n", (unsigned long long)all[i].d, (unsigned long long)all[i].w1, all[i].w2);
    return 0;
}
