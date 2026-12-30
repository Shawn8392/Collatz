/* Self-test of the u_K = 3^(-K) mod 2^B tables (agent "math"): includes an engine's source unchanged (main renamed) and
   checks U[0] = 1 and 3 U[K] = U[K-1] (mod 2^B) for every K <= KMAX, limb by limb, with the engine's own KMAX and B.
   Together these give U[K] = 3^(-K) mod 2^B for all K <= KMAX (induction).
   build:  gcc -O2 -DSRC='"mr3_fast.c"' -DFAST3 -o test_u3 test_u.c -lm      usage: test_u3 N...
           gcc -O2 -DSRC='"mr_exact.c"' -o test_ue test_u.c -lm              usage: test_ue r N...   (same for mr_fast.c) */
#define main engine_main
#include SRC
#undef main
int main(int argc, char **argv) {
    int ai = 1;
#ifndef FAST3
    R = atoi(argv[ai++]);
#endif
    for (; ai < argc; ai++) {
        NN = atoi(argv[ai]);
#ifdef FAST3
        KMAX = (int)(NN * 5.1) + 8;
        B = ((int)(2 * NN * (1.585 + 2.513 + 3.985) + 600) / 64 + 1) * 64; L = B / 64;
#else
        const double D = 1.5849625007211562;
        double geo = 0, dp = 1;
        for (int i = 0; i < R; i++) { geo += dp; dp *= D; }
        KMAX = (int)(NN * geo) + 4;
        double pb = 0; dp = D;
        for (int i = 1; i <= R; i++) { pb += 2 * NN * dp + 4; dp *= D; }
        B = (((int)pb + 512) / 64 + 1) * 64; L = B / 64;
#endif
        make_u();
        long bad = 0;
        int ok0 = U[0][0] == 1;
        for (int i = 1; i < L; i++) ok0 &= U[0][i] == 0;
        for (int K = 1; K <= KMAX; K++) {
            u64 c = 0;
            for (int i = 0; i < L; i++) {
                u128 t = (u128)U[K][i] * 3 + c;
                if ((u64)t != U[K - 1][i]) { bad++; break; }
                c = (u64)(t >> 64);
            }
        }
        printf("%s N %d: B %d bits, KMAX %d: U[0] = 1 %s, 3 U[K] = U[K-1] mod 2^B fails for %ld of %d K\n",
               SRC, NN, B, KMAX, ok0 ? "ok" : "BAD", bad, KMAX);
        for (int K = 0; K <= KMAX; K++) free(U[K]);
        free(U);
    }
    return 0;
}
