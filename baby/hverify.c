/* hverify.c -- exhaustive residue-class tree search for the Yolcu-Aaronson-Heule map
 *   H(m) = 3m/4 (m = 0 mod 4),  (9m+1)/8 (m = 7 mod 8),  bottom otherwise      (Conj. 4.14 <=> all H-orbits stop)
 * Usage: hverify X [mode]
 *   mode 0 (default): verify that every 1 <= m < 2^X stops or drops below m within its own orbit.
 *        Then all m < 2^X stop, by strong induction (H maps positive integers to positive integers).
 *        A node is a class m = r (mod 2^k); after s steps, H^s(2^k t + r) = 3^c3 2^kk t + d for all t >= 0.
 *        Class resolved: STOP if the next step is bottom for all t; DROP if 3^c3 2^kk < 2^k and d < r
 *        (r = 0: 3^c3 2^kk + d < 2^k, so all t >= 1 drop).  Unresolved classes at depth X: only member r < 2^X,
 *        checked directly.  Checks that the weights of all resolved classes add up to 2^X - 1.
 *   mode 1: full tree without drop pruning: exact distribution of l(m) = #defined steps (H^l(m) != bottom,
 *        H^(l+1)(m) = bottom) over 1 <= m < 2^X, and the maximum of l.
 * Compile: gcc -O2 -o hverify hverify.c -lm (__int128; X <= 112 in mode 0, X <= 80 in mode 1)
 *          clang -O2 -DWIDE -o hverify_w hverify.c -lm (192-bit _BitInt; X <= 150).  X=112: 112 s, X=124: 39 min (one core)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#ifdef WIDE                        /* clang -DWIDE: 192-bit integers, X <= 150 */
typedef unsigned _BitInt(192) u128;
#define LIMBITS 189
#define C3MAX 115
#define XMAX0 150
#else
typedef unsigned __int128 u128;
#define LIMBITS 126
#define C3MAX 76
#define XMAX0 112
#endif
static double todbl(u128 v) { double f = 1.0; while (v >> 60) { v >>= 1; f *= 2.0; } return (double)(uint64_t)v * f; }

static int X, MODE;
static u128 P3[C3MAX + 2];
static u128 cnt[400];          /* mode 0: weight of m with class-level sigma = s; mode 1: weight with l = s */
static u128 cnt_stop, cnt_drop, cnt_front;
static uint64_t nodes[160], unres[160], frontier;
static int rec_s = -1; static u128 rec_r;        /* record sigma (mode 0) / l (mode 1), smallest member */
static double lam_max = 0; static int lam_nC, lam_nE; static u128 lam_r; static int lam_k;
static const u128 LIM = ((u128)1) << LIMBITS;

static void u128str(u128 v, char *buf) {
    char t[64]; int i = 0;
    if (v == 0) { strcpy(buf, "0"); return; }
    while (v) { t[i++] = '0' + (int)(v % 10); v /= 10; }
    for (int j = 0; j < i; j++) buf[j] = t[i - 1 - j];
    buf[i] = 0;
}
static void record(int s, u128 r, u128 w) {
    cnt[s] += w;
    if (s > rec_s || (s == rec_s && r < rec_r)) { rec_s = s; rec_r = r; }
}
/* direct check of a single integer r whose orbit has reached value d after s steps */
static void direct(u128 r, u128 d, int s) {
    frontier++;
    for (;;) {
        if (MODE == 0 && d < r) { record(s, r, 1); cnt_front++; return; }
        unsigned res = (unsigned)(d & 7);
        if ((res & 3) == 0) d = (d >> 2) * 3;
        else if (res == 7) d = (d >> 3) * 9 + 8;
        else { record(MODE == 0 ? s + 1 : s, r, 1); cnt_front++; return; }
        s++;
        if (d > LIM) { fprintf(stderr, "overflow in direct check\n"); exit(2); }
    }
}
static int dropped(int k, u128 r, u128 d, int c3, int kk) {
    u128 A = P3[c3] << kk, M = ((u128)1) << k;
    if (r == 0) return A + d < M;
    return A < M && d < r;
}
static void dfs(int k, u128 r, u128 d, int c3, int kk, int s, int nC, int nE) {
    nodes[k]++;
    if (MODE == 0 && s > 0 && dropped(k, r, d, c3, kk)) {
        u128 w = (((u128)1) << (X - k)) - (r == 0); record(s, r, w); cnt_drop += w; return;
    }
    for (;;) {
        unsigned res = (unsigned)(d & 7);
        int step = 0;                                   /* 1 = C, 2 = E, -1 = stop, 0 = need more bits */
        if (kk >= 3) step = ((res & 3) == 0) ? 1 : (res == 7 ? 2 : -1);
        else if (kk == 2) step = ((res & 3) == 0) ? 1 : ((res & 3) == 3 ? 0 : -1);
        if (step == 0) break;
        if (step < 0) {
            u128 w = (((u128)1) << (X - k)) - (r == 0);
            record(MODE == 0 ? s + 1 : s, r, w); cnt_stop += w; return;
        }
        if (step == 1) { d = (d >> 2) * 3; c3 += 1; kk -= 2; nC++; }
        else           { d = (d >> 3) * 9 + 8; c3 += 2; kk -= 3; nE++; }
        s++;
        if (c3 > C3MAX || d > LIM) { fprintf(stderr, "overflow: k=%d c3=%d\n", k, c3); exit(2); }
        if (MODE == 0) {
            double lam = 1.0; for (int i = 0; i < nC; i++) lam *= 0.75; for (int i = 0; i < nE; i++) lam *= 1.125;
            if (lam > lam_max) { lam_max = lam; lam_nC = nC; lam_nE = nE; lam_r = r; lam_k = k; }
            if (dropped(k, r, d, c3, kk)) {
                u128 w = (((u128)1) << (X - k)) - (r == 0); record(s, r, w); cnt_drop += w; return;
            }
        }
    }
    unres[k]++;
    if (k == X) { if (r > 0) direct(r, d, s); return; }
    u128 A = P3[c3] << kk;
    dfs(k + 1, r, d, c3, kk + 1, s, nC, nE);
    dfs(k + 1, r + (((u128)1) << k), d + A, c3, kk + 1, s, nC, nE);
}
int main(int argc, char **argv) {
    X = argc > 1 ? atoi(argv[1]) : 40; MODE = argc > 2 ? atoi(argv[2]) : 0;
    if (X < 3 || X > (MODE ? 80 : XMAX0)) { fprintf(stderr, "X out of range\n"); return 1; }
    P3[0] = 1; for (int i = 1; i < C3MAX + 2; i++) P3[i] = P3[i - 1] * 3;
    clock_t t0 = clock();
    dfs(0, 0, 0, 0, 0, 0, 0, 0);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    char b1[64], b2[64];
    u128 tot = 0; for (int s = 0; s < 400; s++) tot += cnt[s];
    u128 want = (((u128)1) << X) - 1;
    uint64_t totn = 0; for (int k = 0; k <= X; k++) totn += nodes[k];
    printf("X=%d mode=%d  time=%.1fs  nodes=%llu  frontier(direct checks)=%llu\n", X, MODE, secs,
           (unsigned long long)totn, (unsigned long long)frontier);
    u128str(tot, b1); u128str(want, b2);
    printf("accounted m in [1,2^X): %s  (expected %s)  %s\n", b1, b2, tot == want ? "OK" : "MISMATCH");
    u128str(rec_r, b1);
    printf("record %s = %d, smallest member m = %s\n", MODE == 0 ? "class-level sigma" : "l (defined steps)", rec_s, b1);
    if (MODE == 0) {
        u128str(lam_r, b1);
        printf("max class growth (3/4)^c(9/8)^e = %.4f at c=%d,e=%d (class rep %s mod 2^%d)\n", lam_max, lam_nC, lam_nE, b1, lam_k);
    }
    printf("distribution (s: count, fraction):\n");
    for (int s = 0; s < 400; s++) if (cnt[s]) {
        u128str(cnt[s], b1);
        printf("  %3d: %s  %.6e\n", s, b1, todbl(cnt[s]) / todbl(want));
    }
    printf("unresolved classes per depth k (k: count, log2):\n");
    for (int k = 0; k <= X; k++) if (unres[k]) printf("  %3d: %llu %.3f\n", k, (unsigned long long)unres[k], __builtin_log2((double)unres[k]));
    return tot == want ? 0 : 3;
}
