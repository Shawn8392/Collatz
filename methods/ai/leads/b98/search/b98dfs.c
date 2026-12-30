/* b98dfs.c (agent b98search, 24 Dec 2026): exact 2-adic tree search for integer chains of the phi-problem with a
 * real-side window.  phi(x) = ceil(9x/8) on D = 8Z u (8Z-1); s_k = e(x_k) = [x_k = 7 mod 8]; the chain keeps the
 * sigma-window for n steps iff x_0..x_{n-1} in D and s_0..s_{n-1} is in L_sigma (automaton file from export_aut.py).
 * Node at depth k = admissible word w = s_0..s_{k-1}; r = least nonnegative x_0 in the class of w (mod 8^k),
 * y = phi^k(r) exactly.  Child s: t0 = (-s - y) mod 8, r' = r + t0 8^k, y' = (9 y + t0 9^(k+1) + s) / 8.
 * Bound: x_0 < 2^B (so r' < 2^B iff t0 = 0 or 3k + bitlen(t0) <= B); the class 0 mod 8^k has a positive
 * representative < 2^B iff 3k < B.  Beyond depth B/3 every class holds at most one x < 2^B and the chain is forced.
 * Negative x: x -> -1-x maps D to D, commutes with phi on D and complements the word; L_sigma is complement-closed,
 * so x in [-2^B, -2] behaves exactly like -1-x in [1, 2^B - 1].
 * usage: b98dfs <aut file> <B bits> <K max depth> <split_depth> <split_id> <nsplit>
 * output: nodes, cnt[k] (= #x in [0,2^B) whose chain keeps the window >= k steps, for k >= B/3), minr[k], deepest x.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
#define MAXL 96
#define MAXK 2000
static int S, root, (*go)[2];
static int B, K, LIM;
static uint64_t P9[MAXK + 2][MAXL];
static long long cnt[MAXK + 2];
static uint64_t minr[MAXK + 2][MAXL]; static int has_min[MAXK + 2];
static int maxdepth = -1; static uint64_t deep[16][MAXL]; static int ndeep = 0;
static long long nodes = 0;
static int split_depth, split_id, nsplit; static long long split_idx = 0;

static int cmp_r(const uint64_t *a, const uint64_t *b) {
    for (int i = LIM - 1; i >= 0; i--) { if (a[i] != b[i]) return a[i] < b[i] ? -1 : 1; }
    return 0;
}
static void record(int k, const uint64_t *r, int rzero) {
    cnt[k]++;
    if (!rzero) {
        if (!has_min[k] || cmp_r(r, minr[k]) < 0) { memcpy(minr[k], r, sizeof(uint64_t) * LIM); has_min[k] = 1; }
        if (k > maxdepth) { maxdepth = k; ndeep = 0; }
        if (k == maxdepth && ndeep < 16) { memcpy(deep[ndeep], r, sizeof(uint64_t) * LIM); ndeep++; }
    }
}
/* y' = (9 y + t0 * 9^(k+1) + s) >> 3 */
static inline void stepy(const uint64_t *y, uint64_t *ny, int k, int t0, int s) {
    u128 carry = (u128)s; uint64_t tmp[MAXL];
    const uint64_t *p = P9[k + 1];
    for (int i = 0; i < LIM; i++) {
        u128 acc = (u128)y[i] * 9u + (u128)p[i] * (unsigned)t0 + carry;
        tmp[i] = (uint64_t)acc; carry = acc >> 64;
    }
    for (int i = 0; i < LIM - 1; i++) ny[i] = (tmp[i] >> 3) | (tmp[i + 1] << 61);
    ny[LIM - 1] = tmp[LIM - 1] >> 3;
}
static void dfs(int k, int q, uint64_t *r, int rzero, const uint64_t *y, int walking) {
    if (walking && k == split_depth) {
        if ((split_idx++ % nsplit) != split_id) return;
        walking = 0;
    }
    if (!walking) { nodes++; record(k, r, rzero); }
    else if (split_id == 0) { nodes++; record(k, r, rzero); }
    if (k >= K) return;
    for (int s = 0; s < 2; s++) {
        int q2 = go[q][s]; if (q2 < 0) continue;
        int t0 = (int)((8 - ((y[0] + (uint64_t)s) & 7)) & 7);
        int rz2 = rzero && (t0 == 0);
        if (t0) { int bl = t0 >= 4 ? 3 : (t0 >= 2 ? 2 : 1); if (3 * k + bl > B) continue; }
        if (rz2 && 3 * (k + 1) >= B) continue;           /* class 0 mod 8^(k+1): no positive x < 2^B */
        uint64_t ny[MAXL]; stepy(y, ny, k, t0, s);
        if (t0) {   /* set bits [3k, 3k+3) of r */
            int b = 3 * k, li = b >> 6, sh = b & 63;
            r[li] |= ((uint64_t)t0) << sh;
            if (sh > 61 && li + 1 < LIM) r[li + 1] |= ((uint64_t)t0) >> (64 - sh);
            dfs(k + 1, q2, r, rz2, ny, walking);
            r[li] &= ~(((uint64_t)7) << sh);
            if (sh > 61 && li + 1 < LIM) r[li + 1] &= ~(((uint64_t)7) >> (64 - sh));
        } else dfs(k + 1, q2, r, rz2, ny, walking);
    }
}
static void print_hex(FILE *f, const uint64_t *a) {
    int i = LIM - 1; while (i > 0 && a[i] == 0) i--;
    fprintf(f, "%llx", (unsigned long long)a[i]);
    for (i--; i >= 0; i--) fprintf(f, "%016llx", (unsigned long long)a[i]);
}
int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "r"); if (!f) { perror("aut"); return 1; }
    if (fscanf(f, "%d %d", &S, &root) != 2) return 1;
    go = malloc(sizeof(int[2]) * S);
    for (int i = 0; i < S; i++) if (fscanf(f, "%d %d", &go[i][0], &go[i][1]) != 2) return 1;
    fclose(f);
    B = atoi(argv[2]); K = atoi(argv[3]); split_depth = atoi(argv[4]); split_id = atoi(argv[5]); nsplit = atoi(argv[6]);
    if (K > MAXK) K = MAXK;
    /* limbs: y < (9/8)^K 2^B; 9^(K+1) has 3.17(K+1) bits; we need y exact and P9[k+1] only to LIM limbs (mod 2^(64 LIM)) */
    double ybits = B + 0.17 * K + 8;
    LIM = (int)(ybits / 64) + 2; if (LIM > MAXL) { fprintf(stderr, "LIM %d too big\n", LIM); return 1; }
    memset(P9, 0, sizeof(P9)); P9[0][0] = 1;
    for (int k = 1; k <= K + 1; k++) { u128 c = 0; for (int i = 0; i < LIM; i++) { u128 a = (u128)P9[k - 1][i] * 9u + c; P9[k][i] = (uint64_t)a; c = a >> 64; } }
    uint64_t r[MAXL], y[MAXL]; memset(r, 0, sizeof(r)); memset(y, 0, sizeof(y));
    dfs(0, root, r, 1, y, split_depth > 0);
    printf("nodes %lld B %d K %d LIM %d maxdepth %d\n", nodes, B, K, LIM, maxdepth);
    printf("cnt"); for (int k = 0; k <= K; k++) printf(" %lld", cnt[k]); printf("\n");
    for (int k = 0; k <= K; k++) if (has_min[k]) { printf("minr %d ", k); print_hex(stdout, minr[k]); printf("\n"); }
    for (int i = 0; i < ndeep; i++) { printf("deep %d ", maxdepth); print_hex(stdout, deep[i]); printf("\n"); }
    return 0;
}
