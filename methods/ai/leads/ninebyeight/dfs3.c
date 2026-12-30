/* dfs3.c = dfs2.c (agent "evolve") + problems q,r,u (agent ninebyeight);, 24 Dec 2026) -- width-specialised version of dfs.c (same algorithm, same output format).
 * x = T^k(r) is only needed mod 2^(L-k): use 256-bit limbs while L-k > 128, then u128, then u64.
 * usage: dfs2 <problem> <L> <log2 bound> <K> [split_depth split_id nsplit]   (see dfs.c for problems)
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef unsigned __int128 u128;
typedef struct { u128 lo, hi; } u256;
static inline u256 add256(u256 a, u256 b) { u256 c; c.lo = a.lo + b.lo; c.hi = a.hi + b.hi + (c.lo < a.lo); return c; }
static inline u256 shr1(u256 a) { u256 c; c.lo = (a.lo >> 1) | (a.hi << 127); c.hi = a.hi >> 1; return c; }
static inline u256 shl1(u256 a) { u256 c; c.hi = (a.hi << 1) | (a.lo >> 127); c.lo = a.lo << 1; return c; }
static inline u256 mul3p1(u256 a) { u256 t = add256(a, shl1(a)); u256 one = {1, 0}; return add256(t, one); }
static char prob; static int L, K; static u128 B; static u256 P3w[300]; static u128 P3d[300]; static uint64_t P3s[300];
static u128 best[256]; static int nbest = 0; static u128 minr[300]; static long long cnt[300];
static unsigned forb = 0; static int win = 0;
static void put_best(u128 r) {
    if (r == 0) return;
    int i = nbest;
    if (nbest < K) nbest++; else if (r >= best[K - 1]) return; else i = K - 1;
    while (i > 0 && best[i - 1] > r) { best[i] = best[i - 1]; i--; }
    best[i] = r;
    if (nbest == K && best[K - 1] < B) B = best[K - 1];
}
static inline int step(int s, int k, int p) {
    switch (prob) {
    case 'b': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return p == 0 ? 0 : -1; return 0; }
    /* added by agent ninebyeight: aligned 3-block languages.  q = {101,110} (El Jaouhari Question A), r = {100,110},
       u = {100,101,110}.  state after phase 1 = 1 + (phase-1 bit). */
    case 'q': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return 1 + p;
                if (s == 1) return p == 1 ? 0 : -1; return p == 0 ? 0 : -1; }
    case 'r': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return 1 + p; return p == 0 ? 0 : -1; }
    case 'u': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return 1 + p;
                if (s == 2) return p == 0 ? 0 : -1; return 0; }
    case 'c': { if (s == 0) return p == 1 ? 1 : -1; if (s == 1) return p == 0 ? 2 : -1; if (s == 2) return p == 1 ? 0 : 3;
                if (s == 3) return p == 0 ? 0 : -1; return -1; }
    case 'd': { if (s == 0) return p == 1 ? 0 : 1; return p == 0 ? 0 : -1; }
    case 'o': return p == 1 ? 0 : -1;
    case 'f': return 0;
    default: { int w = (s << 1) | p; int mask = (1 << win) - 1;
        if (k >= win - 1 && ((forb >> (w & mask)) & 1)) return -1;
        return w & ((1 << (win - 1)) - 1); }
    }
}
#define VISIT(k, r) do { cnt[k]++; if ((r) < minr[k] && (r) > 0) minr[k] = (r); } while (0)
static void dfs1(int k, u128 r, uint64_t x, int a, int s) {
    VISIT(k, r);
    if (k == L) { put_best(r); return; }
    int p0 = (int)(x & 1);
    for (int t = 0; t < 2; t++) {
        int p = p0 ^ t; int ns = step(s, k, p); if (ns < 0) continue;
        u128 nr = r; uint64_t nx = x;
        if (t) { if (k >= 127) continue; nr = r + (((u128)1) << k); nx = x + P3s[a]; }
        if (nr >= B) continue;
        if (p) dfs1(k + 1, nr, (3 * nx + 1) >> 1, a + 1, ns); else dfs1(k + 1, nr, nx >> 1, a, ns);
    }
}
static void dfs2(int k, u128 r, u128 x, int a, int s) {
    if (L - k <= 64) { dfs1(k, r, (uint64_t)x, a, s); return; }
    VISIT(k, r);
    if (k == L) { put_best(r); return; }
    int p0 = (int)(x & 1);
    for (int t = 0; t < 2; t++) {
        int p = p0 ^ t; int ns = step(s, k, p); if (ns < 0) continue;
        u128 nr = r; u128 nx = x;
        if (t) { if (k >= 127) continue; nr = r + (((u128)1) << k); nx = x + P3d[a]; }
        if (nr >= B) continue;
        if (p) dfs2(k + 1, nr, (3 * nx + 1) >> 1, a + 1, ns); else dfs2(k + 1, nr, nx >> 1, a, ns);
    }
}
static void dfsw(int k, u128 r, u256 x, int a, int s) {
    if (L - k <= 128) { dfs2(k, r, x.lo, a, s); return; }
    VISIT(k, r);
    if (k == L) { put_best(r); return; }
    int p0 = (int)(x.lo & 1);
    for (int t = 0; t < 2; t++) {
        int p = p0 ^ t; int ns = step(s, k, p); if (ns < 0) continue;
        u128 nr = r; u256 nx = x;
        if (t) { if (k >= 127) continue; nr = r + (((u128)1) << k); nx = add256(x, P3w[a]); }
        if (nr >= B) continue;
        if (p) dfsw(k + 1, nr, shr1(mul3p1(nx)), a + 1, ns); else dfsw(k + 1, nr, shr1(nx), a, ns);
    }
}
/* explicit walk to split depth, handing out subtrees round-robin */
static long long split_idx = 0; static int split_depth, split_id, nsplit;
static void walk(int k, u128 r, u256 x, int a, int s) {
    if (k == split_depth || k == L) { if ((split_idx++ % nsplit) == split_id) dfsw(k, r, x, a, s); return; }
    if (split_id == 0) VISIT(k, r);
    int p0 = (int)(x.lo & 1);
    for (int t = 0; t < 2; t++) {
        int p = p0 ^ t; int ns = step(s, k, p); if (ns < 0) continue;
        u128 nr = r; u256 nx = x;
        if (t) { nr = r + (((u128)1) << k); nx = add256(x, P3w[a]); }
        if (nr >= B) continue;
        if (p) walk(k + 1, nr, shr1(mul3p1(nx)), a + 1, ns); else walk(k + 1, nr, shr1(nx), a, ns);
    }
}
static void print128(u128 v) { char buf[64]; int i = 63; buf[i] = 0; if (v == 0) { printf("0"); return; }
    while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; } printf("%s", buf + i); }
static int tpar_word(int r, int k) { int w = 0; long long n = r; for (int i = 0; i < k; i++) { w = (w << 1) | (int)(n & 1); n = (n & 1) ? (3 * n + 1) / 2 : n / 2; } return w; }
int main(int argc, char **argv) {
    prob = argv[1][0]; L = atoi(argv[2]); double lb = atof(argv[3]); K = atoi(argv[4]);
    split_depth = argc > 5 ? atoi(argv[5]) : 0; split_id = argc > 6 ? atoi(argv[6]) : 0; nsplit = argc > 7 ? atoi(argv[7]) : 1;
    if (lb >= 127.0) B = ~(u128)0; else B = (u128)powl(2.0L, (long double)lb);
    P3w[0].lo = 1; P3w[0].hi = 0; for (int i = 1; i < 300; i++) P3w[i] = add256(P3w[i - 1], shl1(P3w[i - 1]));
    for (int i = 0; i < 300; i++) { P3d[i] = P3w[i].lo; P3s[i] = (uint64_t)P3w[i].lo; }
    int R16[] = {1, 4, 7, 13};
    if (prob == 'a') { win = 4; for (int i = 0; i < 4; i++) forb |= 1u << tpar_word(R16[i], 4); }
    if (prob == 'g') { win = 2; forb = 1u << 3; }
    if (prob == 'y') { win = 3; forb = 1u << 6; }
    if (prob == 'h') { win = 4; forb = (1u << 3) | (1u << 7) | (1u << 11) | (1u << 15) | (1u << 12) | (1u << 13) | (1u << 14) | (1u << 10); }
    for (int k = 0; k <= L; k++) { minr[k] = ~(u128)0; cnt[k] = 0; }
    u256 x0 = {0, 0};
    walk(0, 0, x0, 0, 0);
    long long nodes = 0; for (int k = 0; k <= L; k++) nodes += cnt[k];
    printf("problem %c L %d nodes %lld nbest %d\n", prob, L, nodes, nbest);
    printf("best"); for (int i = 0; i < nbest; i++) { printf(" "); print128(best[i]); } printf("\n");
    printf("minr"); for (int k = 0; k <= L; k++) { printf(" "); if (minr[k] == ~(u128)0) printf("-1"); else print128(minr[k]); } printf("\n");
    printf("cnt"); for (int k = 0; k <= L; k++) printf(" %lld", cnt[k]); printf("\n");
    return 0;
}
