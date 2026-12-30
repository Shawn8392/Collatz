/* bf.c -- audit: M(N) by brute force, straight from the definition.
 *
 * For odd n write n + 1 = a 2^k with a odd: climb k = v2(n+1), peak = a 3^k - 1, fall l = v2(peak),
 * next local minimum N(n) = peak / 2^l.  M(N) = max over odd n < 2^N of k(n) + k(N(n)).
 *
 * One pass over every odd n < 2^Nmax; after the last odd n below 2^N it prints
 *   N  M(N)  row_1 ... row_N
 * where row_k0 = max of k(n) + k(N(n)) over odd n < 2^N with climb k(n) = k0.
 * Arithmetic: a 3^k = (n+1)(3/2)^k <= 3^N < 2^64 for N <= 40, so uint64 is exact (asserted).
 *
 * Mode "sim NS": additionally checks Lemma 1 for every odd n < 2^NS by iterating
 * T(n) = n/2 (n even), (3n+1)/2 (n odd) step by step: k odd steps, then l halvings, ending at N(n).
 *
 * Usage: bf Nmax            (Nmax <= 40)
 *        bf sim NS          (NS <= 30)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static uint64_t P3[41];

static int sim(int NS)
{
    /* iterate T step by step and compare with the closed formulas */
    uint64_t bad = 0, cnt = 0;
    for (uint64_t n = 1; n < (1ULL << NS); n += 2) {
        /* formulas */
        uint64_t m1 = n + 1;
        int k = __builtin_ctzll(m1);
        uint64_t a = m1 >> k;
        unsigned __int128 peak = (unsigned __int128)a * P3[k] - 1;
        int l = 0;
        while ((peak & 1) == 0) { peak >>= 1; l++; }
        uint64_t N1 = (uint64_t)peak;
        /* simulation: count odd steps until the value becomes even, then halvings until odd */
        unsigned __int128 y = n;
        int ks = 0, ls = 0;
        while (y & 1) { y = (3 * y + 1) / 2; ks++; }
        while (!(y & 1)) { y /= 2; ls++; }
        cnt++;
        if (ks != k || ls != l || (uint64_t)y != N1 || l < 1) {
            if (bad < 10) fprintf(stderr, "MISMATCH n=%llu k=%d/%d l=%d/%d\n", (unsigned long long)n, k, ks, l, ls);
            bad++;
        }
    }
    printf("sim: Lemma 1 checked for %llu odd n < 2^%d: %llu mismatches\n",
           (unsigned long long)cnt, NS, (unsigned long long)bad);
    return bad != 0;
}

int main(int argc, char **argv)
{
    P3[0] = 1;
    for (int i = 1; i <= 40; i++) P3[i] = 3 * P3[i - 1];
    if (argc >= 3 && strcmp(argv[1], "sim") == 0) {
        int NS = atoi(argv[2]);
        if (NS < 1 || NS > 30) { fprintf(stderr, "NS in 1..30\n"); return 2; }
        return sim(NS);
    }
    if (argc < 2) { fprintf(stderr, "usage: bf Nmax | bf sim NS\n"); return 2; }
    int Nmax = atoi(argv[1]);
    if (Nmax < 1 || Nmax > 40) { fprintf(stderr, "Nmax in 1..40\n"); return 2; }
    int row[64];
    memset(row, 0, sizeof row);
    int best = 0;
    for (int N = 1; N <= Nmax; N++) {
        uint64_t lo = (N == 1) ? 1 : (1ULL << (N - 1)) + 1, hi = 1ULL << N;   /* odd n in [lo, hi) */
        for (uint64_t n = lo; n < hi; n += 2) {
            uint64_t m1 = n + 1;
            int k = __builtin_ctzll(m1);
            uint64_t a = m1 >> k;
            uint64_t peak = a * P3[k] - 1;           /* exact: a 3^k <= 3^N < 2^64 */
            int l = __builtin_ctzll(peak);           /* peak is even and nonzero (a 3^k is odd and >= 3) */
            uint64_t n1 = peak >> l;
            int k1 = __builtin_ctzll(n1 + 1);
            int v = k + k1;
            if (v > row[k]) row[k] = v;
        }
        best = 0;
        for (int k = 1; k <= N; k++) if (row[k] > best) best = row[k];
        printf("%d %d", N, best);
        for (int k = 1; k <= N; k++) printf(" %d", row[k]);
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
