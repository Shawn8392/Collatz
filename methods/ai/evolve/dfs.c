/* dfs.c (agent "evolve", 24 Dec 2026)
 * Exact smallest positive start n whose T-parity word of length L is admissible for a test problem.
 * Branch and bound over parity words: n mod 2^k (the least residue r_k of the prefix) is a lower bound for n and is
 * nondecreasing along every branch.  At depth k we keep r = least residue, x = T^k(r) mod 2^256 (correct mod 2^(256-k)),
 * a = number of odd steps, so that n = r + 2^k q gives T^k(n) = x + 3^a q: the parity of q's low bit picks the next parity.
 * One DFS to depth L with bound B gives the exact minimum at EVERY depth k <= L (all prefixes with r_k < B are visited).
 * usage: dfs <problem> <L> <log2 initial bound (float)> <K smallest to keep> [split_bits split_id nsplit]
 * problems: a = T avoids {1,4,7,13} mod 16 (C avoids {4,7,13});  b = blocks {101,100};  g = no 11 (T avoids 3 mod 4);
 *           y = no 110 (T avoids 3 mod 8, YAH Thm 4.10);  o = all ones;  f = full shift;  c = {101,1000} (j=3 figure-eight)
 *           d = {1, 00} (the -1 figure-eight X(c=1,d=00), h+ = 0.694)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
typedef struct { u128 lo, hi; } u256;
static inline u256 add256(u256 a, u256 b) { u256 c; c.lo = a.lo + b.lo; c.hi = a.hi + b.hi + (c.lo < a.lo); return c; }
static inline u256 shr1(u256 a) { u256 c; c.lo = (a.lo >> 1) | (a.hi << 127); c.hi = a.hi >> 1; return c; }
static inline u256 shl1(u256 a) { u256 c; c.hi = (a.hi << 1) | (a.lo >> 127); c.lo = a.lo << 1; return c; }
static inline u256 mul3p1(u256 a) { u256 t = add256(a, shl1(a)); u256 one = {1, 0}; return add256(t, one); }

static char prob; static int L, K; static u128 B; static u256 pow3[300];
static u128 best[64]; static int nbest = 0;        /* K smallest residues at depth L (sorted) */
static u128 minr[300]; static long long cnt[300];  /* min residue reached at depth k, nodes visited at depth k */
static unsigned forb = 0;  static int win = 0;     /* forbidden window mask, window length */
static long long nodes = 0;

static void put_best(u128 r) {
    if (r == 0) return;                       /* n = 0 is not positive; 2^L is never competitive here */
    int i = nbest;
    if (nbest < K) nbest++; else if (r >= best[K - 1]) return; else i = K - 1;
    while (i > 0 && best[i - 1] > r) { best[i] = best[i - 1]; i--; }
    best[i] = r;
    if (nbest == K && best[K - 1] < B) B = best[K - 1];
}
/* returns new automaton state or -1 if parity p is not allowed at depth k from state s */
static inline int step(int s, int k, int p) {
    switch (prob) {
    case 'b': { int ph = k % 3; if (ph == 0) return p == 1 ? 0 : -1; if (ph == 1) return p == 0 ? 0 : -1; return 0; }
    case 'c': { /* blocks 101 and 1000: state = position code. 0: block start; 1: after '1'; 2: after '10'; 3: after '100' */
        if (s == 0) return p == 1 ? 1 : -1;
        if (s == 1) return p == 0 ? 2 : -1;
        if (s == 2) return p == 1 ? 0 : 3;       /* 101 done -> start, or 100 -> need another 0 */
        if (s == 3) return p == 0 ? 0 : -1; return -1; }
    case 'd': { /* blocks 1 and 00: state 0 = block start, 1 = after first 0 */
        if (s == 0) return p == 1 ? 0 : 1;
        return p == 0 ? 0 : -1; }
    case 'o': return p == 1 ? 0 : -1;
    case 'f': return 0;
    default: { /* sliding-window SFT; s = last (win-1) bits */
        int w = (s << 1) | p; int mask = (1 << win) - 1;
        if (k >= win - 1 && ((forb >> (w & mask)) & 1)) return -1;
        return w & ((1 << (win - 1)) - 1); }
    }
}
static void dfs(int k, u128 r, u256 x, int a, int s) {
    nodes++; cnt[k]++;
    if (r < minr[k]) minr[k] = r;
    if (k == L) { put_best(r); return; }
    int p0 = (int)(x.lo & 1);
    for (int t = 0; t < 2; t++) {
        int p = p0 ^ t;
        int ns = step(s, k, p); if (ns < 0) continue;
        u128 nr = r; u256 nx = x;
        if (t) { if (k >= 127) continue; nr = r + (((u128)1) << k); if (nr >= B) continue; nx = add256(x, pow3[a]); }
        else if (nr >= B) continue;
        if (p) dfs(k + 1, nr, shr1(mul3p1(nx)), a + 1, ns);
        else dfs(k + 1, nr, shr1(nx), a, ns);
    }
}
static void print128(u128 v) { char buf[64]; int i = 63; buf[i] = 0; if (v == 0) { printf("0"); return; }
    while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; } printf("%s", buf + i); }
static int tpar_word(int r, int k) { int w = 0; long long n = r; for (int i = 0; i < k; i++) { w = (w << 1) | (int)(n & 1); n = (n & 1) ? (3 * n + 1) / 2 : n / 2; } return w; }
int main(int argc, char **argv) {
    prob = argv[1][0]; L = atoi(argv[2]); double lb = atof(argv[3]); K = atoi(argv[4]);
    int split_bits = argc > 5 ? atoi(argv[5]) : 0, split_id = argc > 6 ? atoi(argv[6]) : 0, nsplit = argc > 7 ? atoi(argv[7]) : 1;
    if (lb >= 127.0) B = ~(u128)0; else B = (u128)powl(2.0L, (long double)lb);
    pow3[0].lo = 1; pow3[0].hi = 0; for (int i = 1; i < 300; i++) pow3[i] = add256(pow3[i - 1], shl1(pow3[i - 1]));
    int R16[] = {1, 4, 7, 13};
    if (prob == 'a') { win = 4; for (int i = 0; i < 4; i++) forb |= 1u << tpar_word(R16[i], 4); }
    if (prob == 'g') { win = 2; forb = 1u << 3; }              /* window 11 */
    if (prob == 'y') { win = 3; forb = 1u << 6; }              /* window 110 */
    for (int k = 0; k <= L; k++) { minr[k] = ~(u128)0; cnt[k] = 0; }
    /* enumerate prefixes of length split_bits by brute force over residues, then DFS from those assigned to us */
    if (split_bits == 0) { u256 x0 = {0, 0}; dfs(0, 0, x0, 0, 0); }
    else {
        /* walk the tree to depth split_bits without pruning (cheap), handing subtrees out round-robin */
        long long idx = 0;
        struct fr { int k; u128 r; u256 x; int a, s; } st[4096]; int sp = 0;
        u256 x0 = {0, 0}; st[sp++] = (struct fr){0, 0, x0, 0, 0};
        while (sp) {
            struct fr f = st[--sp];
            if (f.k == split_bits) { if ((idx++ % nsplit) == split_id) dfs(f.k, f.r, f.x, f.a, f.s); continue; }
            nodes++; cnt[f.k]++; if (f.r < minr[f.k]) minr[f.k] = f.r;   /* shallow nodes: counted by every split (harmless) */
            int p0 = (int)(f.x.lo & 1);
            for (int t = 1; t >= 0; t--) {
                int p = p0 ^ t; int ns = step(f.s, f.k, p); if (ns < 0) continue;
                u128 nr = f.r; u256 nx = f.x;
                if (t) { nr = f.r + (((u128)1) << f.k); nx = add256(f.x, pow3[f.a]); }
                if (nr >= B) continue;
                if (p) st[sp++] = (struct fr){f.k + 1, nr, shr1(mul3p1(nx)), f.a + 1, ns};
                else st[sp++] = (struct fr){f.k + 1, nr, shr1(nx), f.a, ns};
            }
        }
    }
    printf("problem %c L %d nodes %lld nbest %d\n", prob, L, nodes, nbest);
    printf("best"); for (int i = 0; i < nbest; i++) { printf(" "); print128(best[i]); } printf("\n");
    printf("minr"); for (int k = 0; k <= L; k++) { printf(" "); if (minr[k] == ~(u128)0) printf("-1"); else print128(minr[k]); } printf("\n");
    printf("cnt"); for (int k = 0; k <= L; k++) printf(" %lld", cnt[k]); printf("\n");
    return 0;
}
