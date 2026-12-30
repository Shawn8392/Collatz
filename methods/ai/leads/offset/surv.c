/* surv.c (agent "offset", 24 Dec 2026)
 * Exhaustive enumeration of every 1 <= n < 2^m whose first m T_c-parities are admissible (Terras: these are exactly the
 * least residues r(u) of the admissible words u of length m), then each n is followed along its REAL orbit until it
 * leaves the language (or reaches depth D).  T_c(x) = x/2 (x even), (3x+c)/2 (x odd).  x = T^k(r) is kept exactly (256 bit).
 * usage: surv <lang> <c> <m> <D> <tmax> <split_depth> <split_id> <nsplit>
 *   lang: b {101,100}; c {101,1000}; e {110,101}; a: T avoids {1,4,7,13} mod 16 (test (a)); y: T avoids {5,7} mod 8 (YAH 4.14);
 *         p: planted control = {101,100} plus, in the forced regime only (k >= m), a kill with probability 1/7 at each block
 *            start, pseudo-random in (n, k): a hidden constraint invisible to N_k; it must show up as a survival factor 6/7 per
 *            forced block, i.e. a growing deficit (a slope change).
 * output lines:
 *   N k log2N_k                       admissible word counts (transfer matrix over the automaton)
 *   H b tau count                     #n of bit length b whose first non-admissible step is tau (tau = D: survived to D)
 *   P n tau                           every n with n*N_tau/2^tau < tmax (fine hole profiles)
 *   F name j key surv died            forced-regime feature tables (block languages b, e, p; n of bit length exactly m, m = 0 mod 3)
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
typedef struct { u128 lo, hi; } u256;
static inline u256 add256(u256 a, u256 b) { u256 c; c.lo = a.lo + b.lo; c.hi = a.hi + b.hi + (c.lo < a.lo); return c; }
static inline u256 shr1(u256 a) { u256 c; c.lo = (a.lo >> 1) | (a.hi << 127); c.hi = a.hi >> 1; return c; }
static inline u256 shl1(u256 a) { u256 c; c.hi = (a.hi << 1) | (a.lo >> 127); c.lo = a.lo << 1; return c; }
static int CC = 1;
static inline u256 tstep(u256 x) { /* x odd: (3x+c)/2 ; x even: x/2 */
    if (x.lo & 1) { u256 t = add256(x, shl1(x)); u256 cc = {(u128)CC, 0}; t = add256(t, cc); return shr1(t); }
    return shr1(x);
}
static char lang; static int m, D; static long double ltmax; static u256 P3[400]; static long double L2N[1200];
static unsigned forb = 0; static int win = 0; static int PA = 5, PB = 4;
static inline uint64_t mix64(uint64_t z) { z += 0x9e3779b97f4a7c15ULL; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static int64_t step(int64_t s, int k, int p) {
    switch (lang) {
    case 'P': { int ph = k % 3; int q = (int)((s << 1) | p);       /* s = bits of the current block so far */
        if (ph == 0) return ((PA >> 2) == p || (PB >> 2) == p) ? p : -1;
        if (ph == 1) return ((PA >> 1) == q || (PB >> 1) == q) ? q : -1;
        return (PA == q || PB == q) ? 0 : -1; }
    case 'r': { /* random language: at each block start two 3-bit patterns chosen by a hash of the whole prefix */
        int ph = k % 3; uint64_t h = (uint64_t)s >> 4; int q = (int)(((s & 3) << 1) | p);
        int A = (int)(h & 7), B = (int)((A + 1 + (int)((h >> 3) % 7)) & 7);
        if (ph == 0) { if ((A >> 2) != p && (B >> 2) != p) return -1; return (int64_t)((h << 4) | (uint64_t)p); }
        if (ph == 1) { if ((A >> 1) != q && (B >> 1) != q) return -1; return (int64_t)((h << 4) | (uint64_t)q); }
        if (A != q && B != q) return -1;
        return (int64_t)((mix64(h * 8 + (uint64_t)q + 1) >> 6) << 4); }   /* keep the state positive (62 bits) */
    case 'b': case 'p': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return p == 0 ? 0 : -1; return 0; }
    case 'e': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return p; return p == 1 - s ? 0 : -1; }
    case 'c': { if (s == 0) return p == 1 ? 1 : -1; if (s == 1) return p == 0 ? 2 : -1; if (s == 2) return p == 1 ? 0 : 3;
                if (s == 3) return p == 0 ? 0 : -1; return -1; }
    default: { int w = (int)((s << 1) | p); int mask = (1 << win) - 1;
        if (k >= win - 1 && ((forb >> (w & mask)) & 1)) return -1;
        return w & ((1 << (win - 1)) - 1); }
    }
}
static int tpar_word(int r, int k) { int w = 0; long long n = r; for (int i = 0; i < k; i++) { w = (w << 1) | (int)(n & 1); n = (n & 1) ? (3 * n + 1) / 2 : n / 2; } return w; }
static u128 mod_u256(u256 x, unsigned M) { u128 t = (u128)1 << 64; u128 r128 = (t % M) * (t % M) % M; return ((x.hi % M) * r128 + x.lo % M) % M; }
static long double ld256(u256 x) { return (long double)x.hi * 3.4028236692093846346e38L + (long double)x.lo; }
static inline int blen(u128 n) { uint64_t hi = (uint64_t)(n >> 64), lo = (uint64_t)n; if (hi) return 128 - __builtin_clzll(hi); if (lo) return 64 - __builtin_clzll(lo); return 0; }
/* tables */
#define MAXD 1100
static long long H[130][MAXD + 1]; static long long CNTD[MAXD + 1];
#define JM 40
static long long FJ[JM][2], F27[JM][27][2], FN3[3][2], FRUN[2][16][2], FSIZE[64][2], FX4[JM][4], FFREE27[27][2];
static long long FSIZEJ[4][64][2];
#define KM 400
static long long ST[KM][48][2], SX27[24][27][2], SN9[24][9][2], SRUN[24][2][8][2], SX9N9[24][9][9][2];
static FILE *out;
/* walk: (k, r, x, a, s, run info). last: type of last completed block (b/e/p), run: its run length */
static inline int pkill(u128 r, int k) {   /* planted hidden constraint: pseudo-random in (n, k), rate 1/7 per forced block start */
    uint64_t h = mix64((uint64_t)r ^ mix64((uint64_t)(r >> 64) + 0x51ULL) ^ ((uint64_t)k * 0x9E3779B97F4A7C15ULL));
    return (h % 7) == 3;
}
static void follow(int k, u128 r, u256 x, int a, int64_t s, int last, int run, int pblock) {
    /* forced regime: r is the integer n itself (k >= m). Follow the real orbit. */
    int b = blen(r);
    int nb = (b == m) && (m % 3 == 0);
    for (;;) {
        int blockstart = (lang == 'b' || lang == 'e' || lang == 'p' || lang == 'P' || lang == 'r') && (k % 3 == 0);
        long double lt = 99;
        if (blockstart && b + L2N[k] - k < 15) lt = log2l((long double)r) + L2N[k] - k;
        if (blockstart && (nb || lt < 14) && k >= m && k + 3 <= D) {
            /* does it survive the next block? look ahead on a copy */
            int j = (k - m) / 3; if (j >= JM) j = JM - 1;
            int savenb = nb;
            u256 y = x; int64_t ss = s; int ok = 1;
            for (int i = 0; i < 3; i++) { int p = (int)(y.lo & 1); int64_t ns = step(ss, k + i, p);
                if (lang == 'p' && i == 0 && pkill(r, k)) ns = -1;
                if (ns < 0) { ok = 0; break; } ss = ns; y = tstep(y); }
            unsigned x27 = (unsigned)mod_u256(x, 27);
            if (savenb) {
            FJ[j][ok]++;
            F27[j][x27][ok]++;
            FN3[(unsigned)(r % 3)][ok]++;
            if (last >= 0) { int rr = run > 15 ? 15 : run; FRUN[last][rr][ok]++; }
            long double lx = log2l(ld256(x)) - a * log2l(3.0L);
            int bin = (int)floorl(4.0L * lx) + 48; if (bin < 0) bin = 0; if (bin > 63) bin = 63;
            FSIZE[bin][ok]++; { int jj = j < 3 ? j : 3; FSIZEJ[jj][bin][ok]++; }
            FX4[j][(unsigned)(x.lo & 3)]++;
            }
            if (lt < 14 && k < KM) {
                int tb = (int)floorl(2.0L * lt) + 8; if (tb < 0) tb = 0;
                ST[k][tb][ok]++;
                int tc = (int)floorl(lt) + 4; if (tc < 0) tc = 0;
                SX27[tc][x27][ok]++; SN9[tc][(unsigned)(r % 9)][ok]++;
                SX9N9[tc][(unsigned)(r % 9)][x27 % 9][ok]++;
                if (last >= 0) SRUN[tc][last][run > 7 ? 7 : run][ok]++;
            }
        }
        if (k == D) break;
        int p = (int)(x.lo & 1);
        int64_t ns = step(s, k, p);
        if (lang == 'p' && k % 3 == 0 && pkill(r, k)) ns = -1;
        if (ns < 0) break;
        if ((lang == 'b' || lang == 'e' || lang == 'p' || lang == 'P') && k % 3 == 2) {
            int typ = (lang == 'e') ? (p) : p; /* b,p: third bit 1 = 101, 0 = 100; e: third bit 1 = 101, 0 = 110 */
            if (typ == last) run++; else { last = typ; run = 1; }
        }
        s = ns; if (p) a++; x = tstep(x); k++;
    }
    H[b][k]++;
    long double lz = log2l((long double)r) + L2N[k] - k;
    if (lz < ltmax) { char buf[64]; int i = 63; buf[i] = 0; u128 v = r; while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
        fprintf(out, "P %s %d\n", buf + i, k); }
}
static void death(int k, u128 nr) {
    /* all n = nr + 2^(k+1) q < 2^m have tau = k; only nr itself can have a small z for k >= 27 */
    if (nr > 0) { int bl = blen(nr); H[bl][k]++;
        if (bl - 1 + L2N[k] - k < ltmax) { long double lz = log2l((long double)nr) + L2N[k] - k;
        if (lz < ltmax) { char buf[64]; int i = 63; buf[i] = 0; u128 v = nr; while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
            fprintf(out, "P %s %d\n", buf + i, k); } } }
    CNTD[k]++;   /* the other members nr + 2^(k+1) q, q >= 1, are expanded into H at the end */
}
static void dfs(int k, u128 r, u256 x, int a, int64_t s, int last, int run) {
    if (k == m) { if (r == 0) return; follow(k, r, x, a, s, last, run, 0); return; }
    /* free regime (k < m): both residues r and r + 2^k are < 2^m. A prefix that dies here gives no n with an admissible m-prefix. */
    for (int t = 0; t < 2; t++) {
        u128 nr = r; u256 nx = x;
        if (t) { nr = r + (((u128)1) << k); nx = add256(x, P3[a]); }
        int p = (int)(nx.lo & 1);
        int64_t ns = step(s, k, p);
        if (ns < 0) { death(k, nr); continue; }
        /* free-regime control: at block start k = m-3 the next block survives with rate exactly 1/4 for every x mod 27 */
        int nlast = last, nrun = run;
        if ((lang == 'b' || lang == 'e' || lang == 'p' || lang == 'P') && k % 3 == 2) { if (p == last) nrun++; else { nlast = p; nrun = 1; } }
        dfs(k + 1, nr, tstep(nx), a + p, ns, nlast, nrun);
    }
}
static long long split_idx = 0; static int split_depth, split_id, nsplit;
static void walk(int k, u128 r, u256 x, int a, int64_t s, int last, int run) {
    if (k == split_depth || k == m) { if ((split_idx++ % nsplit) == split_id) dfs(k, r, x, a, s, last, run); return; }
    for (int t = 0; t < 2; t++) {
        u128 nr = r; u256 nx = x;
        if (t) { nr = r + (((u128)1) << k); nx = add256(x, P3[a]); }
        int p = (int)(nx.lo & 1);
        int64_t ns = step(s, k, p);
        if (ns < 0) { if (split_id == 0) death(k, nr); continue; }
        int nlast = last, nrun = run;
        if ((lang == 'b' || lang == 'e' || lang == 'p' || lang == 'P') && k % 3 == 2) { if (p == last) nrun++; else { nlast = p; nrun = 1; } }
        walk(k + 1, nr, tstep(nx), a + p, ns, nlast, nrun);
    }
}
int main(int argc, char **argv) {
    lang = argv[1][0]; CC = atoi(argv[2]); m = atoi(argv[3]); D = atoi(argv[4]); ltmax = log2l(atof(argv[5]));
    split_depth = atoi(argv[6]); split_id = atoi(argv[7]); nsplit = atoi(argv[8]);
    if (argc > 10) { PA = atoi(argv[9]); PB = atoi(argv[10]); }
    if (m > 126 || D > MAXD) { fprintf(stderr, "bad m/D\n"); return 1; }
    out = stdout;
    P3[0].lo = 1; P3[0].hi = 0; for (int i = 1; i < 400; i++) P3[i] = add256(P3[i - 1], shl1(P3[i - 1]));
    if (lang == 'a') { win = 4; int R[] = {1, 4, 7, 13}; for (int i = 0; i < 4; i++) forb |= 1u << tpar_word(R[i], 4); }
    if (lang == 'y') { win = 3; int R[] = {5, 7}; for (int i = 0; i < 2; i++) forb |= 1u << tpar_word(R[i], 3); }
    /* word counts N_k (the planted control 'p' uses the plain {101,100} counts on purpose) */
    if (lang == 'r') { for (int k = 0; k <= MAXD; k++) L2N[k] = k / 3; } else
    { long double v[16] = {0}, nv[16]; v[0] = 1; L2N[0] = 0;
      for (int k = 0; k < MAXD; k++) { memset(nv, 0, sizeof nv); long double tot = 0;
        for (int s = 0; s < 16; s++) if (v[s] > 0) for (int p = 0; p < 2; p++) { int ns = step(s, k, p); if (ns >= 0) nv[ns] += v[s]; }
        for (int s = 0; s < 16; s++) tot += nv[s];
        for (int s = 0; s < 16; s++) v[s] = nv[s] / tot;   /* normalise to avoid overflow, keep log */
        L2N[k + 1] = L2N[k] + log2l(tot); } }
    if (split_id == 0) for (int k = 0; k <= D; k++) printf("N %d %.6Lf\n", k, L2N[k]);
    u256 x0 = {0, 0};
    walk(0, 0, x0, 0, lang == 'r' ? (int64_t)(((uint64_t)mix64((uint64_t)PA)) >> 6 << 4) : 0, -1, 0);
    for (int k = 0; k <= D; k++) if (CNTD[k]) for (int B = k + 2; B <= m; B++) H[B][k] += CNTD[k] << (B - k - 2);
    for (int b = 0; b < 130; b++) for (int k = 0; k <= D; k++) if (H[b][k]) printf("H %d %d %lld\n", b, k, H[b][k]);
    for (int j = 0; j < JM; j++) if (FJ[j][0] + FJ[j][1]) printf("F J %d 0 %lld %lld\n", j, FJ[j][1], FJ[j][0]);
    for (int j = 0; j < JM; j++) for (int q = 0; q < 27; q++) if (F27[j][q][0] + F27[j][q][1]) printf("F X27 %d %d %lld %lld\n", j, q, F27[j][q][1], F27[j][q][0]);
    for (int q = 0; q < 3; q++) printf("F N3 0 %d %lld %lld\n", q, FN3[q][1], FN3[q][0]);
    for (int t = 0; t < 2; t++) for (int q = 0; q < 16; q++) if (FRUN[t][q][0] + FRUN[t][q][1]) printf("F RUN%d 0 %d %lld %lld\n", t, q, FRUN[t][q][1], FRUN[t][q][0]);
    for (int q = 0; q < 64; q++) if (FSIZE[q][0] + FSIZE[q][1]) printf("F SIZE 0 %d %lld %lld\n", q - 48, FSIZE[q][1], FSIZE[q][0]);
    for (int jj = 0; jj < 4; jj++) for (int q = 0; q < 64; q++) if (FSIZEJ[jj][q][0] + FSIZEJ[jj][q][1]) printf("F SIZEJ %d %d %lld %lld\n", jj, q - 48, FSIZEJ[jj][q][1], FSIZEJ[jj][q][0]);
    for (int j = 0; j < JM; j++) if (FX4[j][0] + FX4[j][1] + FX4[j][2] + FX4[j][3]) printf("F X4 %d 0 %lld %lld %lld %lld\n", j, FX4[j][0], FX4[j][1], FX4[j][2], FX4[j][3]);
    for (int k = 0; k < KM; k++) for (int q = 0; q < 48; q++) if (ST[k][q][0] + ST[k][q][1]) printf("S T %d %d %lld %lld\n", k, q - 8, ST[k][q][1], ST[k][q][0]);
    for (int t = 0; t < 24; t++) for (int q = 0; q < 27; q++) if (SX27[t][q][0] + SX27[t][q][1]) printf("S X27 %d %d %lld %lld\n", t - 4, q, SX27[t][q][1], SX27[t][q][0]);
    for (int t = 0; t < 24; t++) for (int q = 0; q < 9; q++) if (SN9[t][q][0] + SN9[t][q][1]) printf("S N9 %d %d %lld %lld\n", t - 4, q, SN9[t][q][1], SN9[t][q][0]);
    for (int t = 0; t < 24; t++) for (int q = 0; q < 9; q++) for (int u = 0; u < 9; u++) if (SX9N9[t][q][u][0] + SX9N9[t][q][u][1]) printf("S N9X9 %d %d %lld %lld\n", t - 4, q * 9 + u, SX9N9[t][q][u][1], SX9N9[t][q][u][0]);
    for (int t = 0; t < 24; t++) for (int l = 0; l < 2; l++) for (int q = 0; q < 8; q++) if (SRUN[t][l][q][0] + SRUN[t][l][q][1]) printf("S RUN%d %d %d %lld %lld\n", l, t - 4, q, SRUN[t][l][q][1], SRUN[t][l][q][0]);
    return 0;
}
