/* treecount.c (agent "wild"): idea 2.  "One bad orbit => many bad integers": count NEGATIVE integers m >= -N
   whose whole T-orbit stays inside a language L and ends in a negative cycle that itself lies in L.
   Modes: 'R' residue avoidance mod 2^k with C-trajectory semantics (forbid T-values in R and odd x with 3x+1 in R);
          'B' parity word = concatenation of the blocks 101 / 100 (test problem (b)), ending in (101)^inf at -7.
   Prints C(2^j) for j = 8..log2 N.  Usage: treecount R k r1 r2 ... N   |  treecount B N */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long ll;
static int k, nR, Rset[64]; static ll MOD;
static int inR(ll v) { ll r = ((v % MOD) + MOD) % MOD; for (int i = 0; i < nR; i++) if (r == Rset[i]) return 1; return 0; }
static int is_cycle(ll v) { /* negative cycles: -1; -5,-7,-10; -17 cycle */
    static const ll c[] = {-1, -5, -7, -10, -17, -25, -37, -55, -82, -41, -61, -91, -136, -68, -34};
    for (int i = 0; i < 15; i++) if (v == c[i]) return 1; return 0; }
static ll T(ll x) { return (x & 1) ? (3 * x + 1) / 2 : x / 2; }   /* x negative: (3x+1) even when x odd; /2 exact */
/* residue mode: does the orbit of x (until it enters a cycle, then one full extra cycle) avoid R? */
static int ok_R(ll x) {
    int incycle = 0, extra = 0;
    for (int steps = 0; steps < 100000; steps++) {
        if (inR(x)) return 0;
        if (x & 1) { if (inR(3 * x + 1)) return 0; }
        if (is_cycle(x)) { incycle = 1; }
        if (incycle && ++extra > 12) return 1;   /* a full cycle (length <= 11) checked */
        x = T(x);
    }
    return -1;
}
/* block mode: word must be a concatenation of 101 / 100 blocks; accept when we reach -7 at a block boundary
   (from -7 the word is (101)^inf). */
static int ok_B(ll x) {
    for (int steps = 0; steps < 100000; steps += 3) {
        if (x == -7) return 1;
        int b0 = x & 1; ll y = T(x); int b1 = y & 1; ll z = T(y); int b2 = z & 1; ll u = T(z);
        if (!(b0 == 1 && b1 == 0)) return 0;          /* both blocks start with 10 */
        (void)b2; x = u;
    }
    return -1;
}
int main(int argc, char **argv) {
    char mode = argv[1][0]; ll N; int a = 2;
    if (mode == 'R') { k = atoi(argv[2]); MOD = 1LL << k; nR = argc - 4; for (int i = 0; i < nR; i++) Rset[i] = atoi(argv[3 + i]); N = atoll(argv[argc - 1]); }
    else { N = atoll(argv[2]); }
    ll cnt = 0, unres = 0; ll nextp = 256; int j = 8;
    for (ll m = 1; m <= N; m++) {
        int r = (mode == 'R') ? ok_R(-m) : ok_B(-m);
        if (r == 1) cnt++; else if (r < 0) unres++;
        if (m == nextp) { printf("C(2^%d) = %lld\n", j, cnt); nextp <<= 1; j++; fflush(stdout); }
    }
    printf("total %lld, unresolved %lld\n", cnt, unres);
    return 0;
}
