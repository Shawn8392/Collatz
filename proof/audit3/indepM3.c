/* indepM3.c -- independent exact engine for M_3(N) (agent "m3-check", proof/audit3/).
 *
 *   M_3(N) = max over odd n < 2^N of k0 + k1 + k2,
 *   k_i = climb of n_i (n_0 = n, n_{i+1} = next local minimum), climb k = v2(n + 1).
 *
 * Written from the mathematics only (no code shared with proof/ideas/ or the M_2 engines).
 * Derivation (proved in REPORT.md of this folder):
 *   n + 1 = a 2^k0, a odd; n < 2^N  <=>  a < 2^s, s = max(N - k0, 1)   (k0 <= N).
 *   u_K = 3^-K in Z_2.  A = u_k0 (1 - 2^l0),  D = A + 2^L1 u_K1,  C = D - 2^Q u_K1,
 *   L1 = l0 + k1, K1 = k0 + k1, Q = L1 + l1.
 *   Lemma: an odd 2-adic a has fall l0, climb k1, fall l1 (all exact) and next climb >= k2
 *          iff  a == C (mod 2^(Q + k2)).
 * Partition of the odd a < 2^s, for fixed k0 (every a lies in at least one part):
 *   P0  fall l0 >= s                      : a = u_k0 mod 2^s                       (1 number)
 *   P1  l0 <= s-1, L1 >= s                : a = A mod 2^s                          (1 per l0)
 *   P2  L1 <= s-1, Q >= s                 : a = D mod 2^s                          (1 per (l0,k1))
 *   MAIN Q <= s-1 (config (l0,k1,l1))     : best a = C mod 2^s, total = k0 + s + z - l0 - l1,
 *                                           z = number of 0 bits of C from bit s up.
 * Search: T = best verified total so far.  A MAIN config can beat T only if z >= need = T+1-K1-pi,
 * pi = s - Q (need does not depend on l0).  Per block (k0,k1) the 32 exact bits Dh = bits [s,s+32) of D
 * are hashed over l0 (kappa = min(KEYBITS, T+3-N) <= need low bits); then for every pi the 32 bits
 * ku = bits [pi,pi+32) of u_K1 are probed with ku + b, b in {0,1} (the borrow from below s), since
 * bits [s,s+32) of C = Dh - ku - b.  Every hit passing the exact min(need,32)-bit test, every P0, and
 * every P1/P2 whose window test cannot exclude total > T, is evaluated by SIMULATING the integer
 * n = a 2^k0 - 1 with big integers (the simulated climbs/falls must match the configuration, else FATAL).
 * Windows: 57-bit unaligned reads at bit p-25; the 32 bits above the 25-bit guard are exact unless the
 * guard is 0 or all-ones (or 1 for 4 terms); those cases are recomputed exactly.
 *
 * usage: indepM3 [-t R] N1 [N2 ...]      (-t R: R random self-test configurations per N, default 3000)
 * output per N:  M3 N=.. M=.. E=.. k0=.. l0=.. k1=.. l1=.. k2=.. a=<hex> sec=.. <stats>
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef unsigned __int128 u128;

#ifndef GB
#define GB 25                       /* guard bits below the 32-bit window (variants: -DGB=..., 1..25) */
#endif
#define GM ((1u << GB) - 1)
#ifndef KEYBITS
#define KEYBITS 20                  /* hash key width cap (variants: -DKEYBITS=..., 1..32) */
#endif
#ifndef HB
#define HB 13                       /* hash index bits (variants: -DHB=..., 1..16) */
#endif
#define HM ((1u << HB) - 1)

static int N, KMAX, UW, ROW;
static u64 *UT;                    /* row K: [0] = 0 (bits -64..-1), [1..UW] = u_K mod 2^(64 UW), 2 zero words */
static int T;                      /* best total found so far, always attained by a simulated n */
static int T_after_p0, T_after_pre;
static int Wit[5];
static u64 *Wa; static int Wan;
static u64 *abuf, *simbuf, *xbuf;
static int simcap, abcap;
static long st_blocks, st_delem, st_probe, st_hits, st_cand, st_sim, st_slowD, st_p1slow, st_p2slow;
static long st_p1cand, st_p2cand, st_selftest, st_wrongb, st_exactrej;
static unsigned short *head, *nxt;
static u32 *Darr;

static void die(const char *m) { fprintf(stderr, "FATAL: %s (N=%d)\n", m, N); fflush(stderr); exit(2); }

static inline u64 *urow(int K) { return UT + (size_t)K * ROW; }

/* bits [p, p+57) of u_K (low 57 bits of the result are exact), for p >= -64, p + 64 <= 64 UW */
static inline u64 win57(int K, int p) {
    const unsigned char *b = (const unsigned char *)urow(K);
    int q = p + 64;
    u64 v;
    memcpy(&v, b + (q >> 3), 8);
    return v >> (q & 7);
}

/* bits [p, p+64) of u_K, any p (bits below 0 are 0); dies if beyond the stored precision */
static u64 get64(int K, long p) {
    if (p <= -64) return 0;
    if (p + 64 > 64L * UW) die("precision (get64)");
    const u64 *r = urow(K) + 1;
    long w = p >> 6;               /* floor */
    int sh = (int)(p & 63);
    u64 lo = r[w] >> sh;
    u64 hi = sh ? (r[w + 1] << (64 - sh)) : 0;
    return lo | hi;
}

static void make_u(void) {
    free(UT);
    UT = calloc((size_t)(KMAX + 1) * ROW, sizeof(u64));
    if (!UT) die("alloc");
    urow(0)[1] = 1;
    const u64 inv3 = 0xAAAAAAAAAAAAAAABULL;
    if (inv3 * 3 != 1) die("inv3");
    for (int K = 1; K <= KMAX; K++) {
        const u64 *x = urow(K - 1) + 1;
        u64 *y = urow(K) + 1;
        u64 c = 0;                 /* invariant: 3*(y_0..y_{i-1}) = (x_0..x_{i-1}) + c 2^(64 i) */
        for (int i = 0; i < UW; i++) {
            u64 yi = (x[i] - c) * inv3;
            u128 t = (u128)yi * 3 + c;
            if ((u64)t != x[i]) die("division by 3");
            y[i] = yi;
            c = (u64)(t >> 64);
        }
    }
    /* independent check: 3^K u_K == 1 mod 2^(64 UW) for a spread of K (multiplication, not division) */
    u64 *z = malloc(UW * 8);
    for (int K = 0; K <= KMAX; K += (K < 50 ? 1 : 1 + KMAX / 37)) {
        memcpy(z, urow(K) + 1, UW * 8);
        int k = K;
        while (k > 0) {
            int st = k >= 40 ? 40 : k;
            u64 m = 1;
            for (int i = 0; i < st; i++) m *= 3;
            u64 c = 0;
            for (int i = 0; i < UW; i++) { u128 t = (u128)z[i] * m + c; z[i] = (u64)t; c = (u64)(t >> 64); }
            k -= st;
        }
        if (z[0] != 1) die("3^K u_K != 1");
        for (int i = 1; i < UW; i++) if (z[i]) die("3^K u_K != 1 (high)");
    }
    free(z);
}

/* ------------------------------------------------------------ big integers for simulation */
typedef struct { u64 *w; int n; } bn;
static void bn_norm(bn *x) { while (x->n > 0 && x->w[x->n - 1] == 0) x->n--; }
static void bn_mul_small(bn *x, u64 m) {
    u64 c = 0;
    for (int i = 0; i < x->n; i++) { u128 t = (u128)x->w[i] * m + c; x->w[i] = (u64)t; c = (u64)(t >> 64); }
    if (c) { if (x->n >= simcap) die("simulation capacity"); x->w[x->n++] = c; }
}
static void bn_mul_pow3(bn *x, int k) {
    const u64 P40 = 12157665459056928801ULL;   /* 3^40 */
    while (k >= 40) { bn_mul_small(x, P40); k -= 40; }
    u64 m = 1;
    while (k-- > 0) m *= 3;
    if (m != 1) bn_mul_small(x, m);
}
static void bn_add1(bn *x) {
    for (int i = 0;; i++) {
        if (i == x->n) { if (x->n >= simcap) die("simulation capacity"); x->w[x->n++] = 1; return; }
        if (++x->w[i] != 0) return;
    }
}
static void bn_sub1(bn *x) {       /* x >= 1 */
    if (x->n == 0) die("sub1 of 0");
    for (int i = 0; i < x->n; i++) if (x->w[i]-- != 0) break;
    bn_norm(x);
}
static int bn_v2(const bn *x) {
    for (int i = 0; i < x->n; i++) if (x->w[i]) return 64 * i + __builtin_ctzll(x->w[i]);
    die("v2 of 0");
    return -1;
}
static void bn_shr(bn *x, int l) {
    int ws = l >> 6, bs = l & 63;
    if (ws >= x->n) { x->n = 0; return; }
    int m = x->n - ws;
    for (int i = 0; i < m; i++) {
        u64 lo = x->w[i + ws] >> bs;
        u64 hi = (bs && i + ws + 1 < x->n) ? (x->w[i + ws + 1] << (64 - bs)) : 0;
        x->w[i] = lo | hi;
    }
    x->n = m;
    bn_norm(x);
}

/* n = a 2^k0 - 1 (a odd, an words): out = k0, l0, k1, l1, k2 by iterating the definition */
static void simulate(const u64 *a, int an, int k0, int out[5]) {
    bn x = { simbuf, an };
    memcpy(simbuf, a, an * 8);
    bn_norm(&x);
    if (x.n == 0 || !(x.w[0] & 1)) die("simulate: a not odd");
    int k = k0;
    for (int i = 0;; i++) {
        out[2 * i] = k;
        if (i == 2) break;
        bn_mul_pow3(&x, k);        /* a 3^k */
        bn_sub1(&x);               /* peak */
        int l = bn_v2(&x);
        out[2 * i + 1] = l;
        bn_shr(&x, l);             /* next local minimum */
        bn_add1(&x);
        k = bn_v2(&x);
        bn_shr(&x, k);             /* odd part of n+1 */
    }
    st_sim++;
}

/* acc[0..ws) = sum sgn * (u_K << sh) mod 2^(64 ws) */
struct term { int K; long sh; int sgn; };
static void combo(const struct term *tm, int nt, int ws, u64 *acc) {
    if (ws > abcap) die("combo capacity");
    memset(acc, 0, ws * 8);
    for (int i = 0; i < nt; i++) {
        if (tm[i].K > KMAX) die("K > KMAX");
        if (tm[i].sgn > 0) {
            u64 c = 0;
            for (int j = 0; j < ws; j++) {
                u128 s = (u128)acc[j] + get64(tm[i].K, 64L * j - tm[i].sh) + c;
                acc[j] = (u64)s; c = (u64)(s >> 64);
            }
        } else {
            u64 b = 0;
            for (int j = 0; j < ws; j++) {
                u128 s = (u128)acc[j] - get64(tm[i].K, 64L * j - tm[i].sh) - b;
                acc[j] = (u64)s; b = (u64)(s >> 64) ? 1 : 0;
            }
        }
    }
}

static int build_terms(struct term *tm, int kind, int k0, int l0, int k1, int l1) {
    /* kind 0: u_k0; 1: A; 2: D; 3: C */
    int nt = 0;
    tm[nt++] = (struct term){ k0, 0, +1 };
    if (kind >= 1) tm[nt++] = (struct term){ k0, l0, -1 };
    if (kind >= 2) tm[nt++] = (struct term){ k0 + k1, l0 + k1, +1 };
    if (kind >= 3) tm[nt++] = (struct term){ k0 + k1, l0 + k1 + l1, -1 };
    return nt;
}

/* exact bits [s, s+32) of D (slow path for an ambiguous guard) */
static u32 exact_D_bits(int k0, int s, int l0, int k1) {
    struct term tm[4];
    int nt = build_terms(tm, 2, k0, l0, k1, 0);
    int ws = (s + 32 + 63) / 64 + 1;
    combo(tm, nt, ws, xbuf);
    int w = s >> 6, b = s & 63;
    u64 v = xbuf[w] >> b;
    if (b) v |= xbuf[w + 1] << (64 - b);
    return (u32)v;
}

/* exact zero run of X (kind) from bit s, capped at cap (cap is limited by the stored precision) */
static int exact_zrun(int kind, int k0, int s, int l0, int k1, int l1, int cap) {
    struct term tm[4];
    int nt = build_terms(tm, kind, k0, l0, k1, l1);
    long lim = 64L * UW - 128 - s;
    if (cap > lim) cap = (int)lim;
    int ws = (s + cap + 63) / 64 + 1;
    combo(tm, nt, ws, xbuf);
    for (int z = 0; z < cap; z++) {
        int p = s + z;
        if ((xbuf[p >> 6] >> (p & 63)) & 1) return z;
    }
    return cap;
}

/* simulate the pinned number a = X mod 2^s (X given by kind); check expectations; update T */
static int eval_pinned(int kind, int k0, int s, int l0, int k1, int l1, const int expect[5], int out[5]) {
    struct term tm[4];
    int nt = build_terms(tm, kind, k0, l0, k1, l1);
    int ws = (s + 63) / 64;
    combo(tm, nt, ws, abuf);
    if (s & 63) abuf[ws - 1] &= (1ULL << (s & 63)) - 1;
    simulate(abuf, ws, k0, out);
    for (int i = 0; i < 5; i++)
        if (expect[i] >= 0 && expect[i] != out[i]) {
            fprintf(stderr, "kind %d k0 %d s %d l0 %d k1 %d l1 %d: expected %d %d %d %d %d got %d %d %d %d %d\n",
                    kind, k0, s, l0, k1, l1, expect[0], expect[1], expect[2], expect[3], expect[4],
                    out[0], out[1], out[2], out[3], out[4]);
            die("simulation disagrees with the residue derivation");
        }
    int tot = out[0] + out[2] + out[4];
    if (tot > T) {
        T = tot;
        memcpy(Wit, out, sizeof Wit);
        memcpy(Wa, abuf, ws * 8);
        Wan = ws;
    }
    return tot;
}

static inline u32 lowmask(int m) { return m >= 32 ? 0xFFFFFFFFu : ((1u << m) - 1); }

/* window value of bits [s,s+32) of C for a MAIN config; returns 1 if exact */
static int main_window(int k0, int s, int l0, int k1, int l1, u32 *Ch) {
    int K1 = k0 + k1, L1 = l0 + k1, Q = L1 + l1;
    u64 S = win57(k0, s - GB) - win57(k0, s - l0 - GB) + win57(K1, s - L1 - GB) - win57(K1, s - Q - GB);
    u32 g = (u32)S & GM;
    if (g == 0 || g == 1 || g == GM) return 0;
    *Ch = (u32)(S >> GB);
    return 1;
}

/* ------------------------------------------------------------ P1: a = A mod 2^s, per (k0, l0) */
static void do_P1(int k0, int s, int l0, u64 W0) {
    int ex[5] = { k0, l0, -1, -1, -1 };
    int out[5];
    u64 S = W0 - win57(k0, s - l0 - GB);
    u32 g = (u32)S & GM;
    if (g == 0 || g == GM) { st_p1slow++; eval_pinned(1, k0, s, l0, 0, 0, ex, out); return; }
    u32 Ah = (u32)(S >> GB);
    if (Ah == 0) { st_p1slow++; eval_pinned(1, k0, s, l0, 0, 0, ex, out); return; }
    int zA = __builtin_ctz(Ah);
    int k1 = s + zA - l0, K1 = k0 + k1;
    if (K1 > KMAX) die("P1: K1 > KMAX");
    u32 uK1 = (u32)win57(K1, 0);
    int avail = 32 - zA;
    u32 v = ((Ah >> zA) + uK1) & lowmask(avail);
    if (v == 0) { st_p1slow++; eval_pinned(1, k0, s, l0, 0, 0, ex, out); return; }
    int l1 = __builtin_ctz(v);
    int avail2 = avail - l1;
    u32 t = ((v >> l1) - uK1) & lowmask(avail2);
    if (t == 0) { st_p1slow++; eval_pinned(1, k0, s, l0, 0, 0, ex, out); return; }
    int k2 = __builtin_ctz(t);
    if (K1 + k2 > T) {
        int ex2[5] = { k0, l0, k1, l1, k2 };
        st_p1cand++;
        eval_pinned(1, k0, s, l0, 0, 0, ex2, out);
    }
}

/* ------------------------------------------------------------ one block (k0, k1): P2 and MAIN */
static void do_block(int k0, int s, int k1, u64 W0) {
    int K1 = k0 + k1;
    int Lmax = s - 1 - k1;         /* P2: l0 = 1..Lmax  (L1 <= s-1) */
    int Imax = s - 2 - k1;         /* MAIN: l0 = 1..Imax, pi = 1..Imax */
    int kap = T + 3 - N;
    if (kap > KEYBITS) kap = KEYBITS;
    if (kap < 1) die("kappa < 1");
    u32 kmask = lowmask(kap);
    u32 uK1 = (u32)win57(K1, 0);
    int out[5];
    st_blocks++;
    for (int l0 = 1; l0 <= Lmax; l0++) {
        int r2 = s - l0 - k1;
        u64 S = W0 - win57(k0, s - l0 - GB) + win57(K1, r2 - GB);
        u32 g = (u32)S & GM;
        u32 Dh;
        if (g == 0 || g == GM) { Dh = exact_D_bits(k0, s, l0, k1); st_slowD++; }
        else Dh = (u32)(S >> GB);
        /* P2: a = D mod 2^s; l1 = j(D) - L1, k2 = v2((D >> j(D)) - u_K1); total = K1 + k2 */
        if (Dh == 0) {
            int ex[5] = { k0, l0, k1, -1, -1 };
            st_p2slow++;
            eval_pinned(2, k0, s, l0, k1, 0, ex, out);
        } else {
            int zD = __builtin_ctz(Dh);
            int avail = 32 - zD;
            u32 t = ((Dh >> zD) - uK1) & lowmask(avail);
            if (t == 0) {
                int ex[5] = { k0, l0, k1, s + zD - l0 - k1, -1 };
                st_p2slow++;
                eval_pinned(2, k0, s, l0, k1, 0, ex, out);
            } else if (K1 + __builtin_ctz(t) > T) {
                int ex[5] = { k0, l0, k1, s + zD - l0 - k1, __builtin_ctz(t) };
                st_p2cand++;
                eval_pinned(2, k0, s, l0, k1, 0, ex, out);
            }
        }
        if (l0 <= Imax) {
            Darr[l0] = Dh;
            u32 h = Dh & kmask & HM;
            nxt[l0] = head[h];
            head[h] = (unsigned short)l0;
        }
    }
    st_delem += Lmax;
    for (int pi = 1; pi <= Imax; pi++) {
        u32 ku = (u32)win57(K1, pi);
        for (u32 b = 0; b < 2; b++) {
            u32 key = (ku + b) & kmask;
            for (int l0 = head[key & HM]; l0; l0 = nxt[l0]) {
                if ((Darr[l0] ^ key) & kmask) continue;
                st_hits++;
                int l1 = s - pi - k1 - l0;
                if (l1 < 1) continue;
                int need = T + 1 - K1 - pi;
                u32 diff = Darr[l0] - ku - b;
                if (diff & lowmask(need)) continue;
                /* exact 4-term window of C at s: removes the wrong-borrow hits without simulation */
                u32 Ch;
                if (main_window(k0, s, l0, k1, l1, &Ch) && Ch != 0) {
                    int z = __builtin_ctz(Ch);
                    if (k0 + s + z - l0 - l1 <= T) { st_wrongb++; continue; }
                    int ex[5] = { k0, l0, k1, l1, s - (l0 + k1 + l1) + z };
                    st_cand++;
                    eval_pinned(3, k0, s, l0, k1, l1, ex, out);
                } else {
                    /* ambiguous window (typically exact cancellation for small K): exact bits decide */
                    int z = exact_zrun(3, k0, s, l0, k1, l1, need);
                    if (z < need) { st_exactrej++; continue; }
                    int ex[5] = { k0, l0, k1, l1, -1 };
                    st_cand++;
                    eval_pinned(3, k0, s, l0, k1, l1, ex, out);
                }
            }
        }
    }
    st_probe += Imax > 0 ? Imax : 0;
    for (int l0 = 1; l0 <= Imax; l0++) head[Darr[l0] & kmask & HM] = 0;
}

/* ------------------------------------------------------------ random self-test of every fast formula */
static u64 rng_state = 0x9E3779B97F4A7C15ULL;
static u64 rnd(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }
static int rint_(int lo, int hi) { return lo + (int)(rnd() % (u64)(hi - lo + 1)); }

static void selftest(int R) {
    int out[5];
    int saveT = T, sw[5]; memcpy(sw, Wit, sizeof sw);
    if (N < 6) return;
    for (int r = 0; r < R; r++) {
        int kind = r % 4;
        int k0 = rint_(1, N - 2), s = N - k0;
        if (kind == 0) {           /* MAIN window vs simulation */
            if (s < 4) continue;
            int k1 = rint_(1, s - 3), l0 = rint_(1, s - 2 - k1), l1 = rint_(1, s - 1 - l0 - k1);
            u32 Ch;
            if (!main_window(k0, s, l0, k1, l1, &Ch) || Ch == 0) continue;
            int z = __builtin_ctz(Ch), Q = l0 + k1 + l1;
            u32 De = exact_D_bits(k0, s, l0, k1), ku = (u32)win57(k0 + k1, s - Q);
            if (Ch != De - ku && Ch != De - ku - 1) die("selftest: C window != D - u - borrow");
            int ex[5] = { k0, l0, k1, l1, s - Q + z };
            eval_pinned(3, k0, s, l0, k1, l1, ex, out);
        } else if (kind == 1) {    /* D bits: fast vs exact, and P2 prediction */
            if (s < 3) continue;
            int k1 = rint_(1, s - 2), l0 = rint_(1, s - 1 - k1), K1 = k0 + k1;
            u64 S = win57(k0, s - GB) - win57(k0, s - l0 - GB) + win57(K1, s - l0 - k1 - GB);
            u32 g = (u32)S & GM;
            u32 De = exact_D_bits(k0, s, l0, k1);
            if (!(g == 0 || g == GM) && (u32)(S >> GB) != De) die("selftest: D window");
            if (De == 0) continue;
            int zD = __builtin_ctz(De);
            u32 t = ((De >> zD) - (u32)win57(K1, 0)) & lowmask(32 - zD);
            if (t == 0) continue;
            int ex[5] = { k0, l0, k1, s + zD - l0 - k1, __builtin_ctz(t) };
            eval_pinned(2, k0, s, l0, k1, 0, ex, out);
        } else if (kind == 2) {    /* P1 prediction */
            if (s < 2) continue;
            int l0 = rint_(1, s - 1);
            u64 S = win57(k0, s - GB) - win57(k0, s - l0 - GB);
            u32 g = (u32)S & GM, Ah = (u32)(S >> GB);
            if (g == 0 || g == GM || Ah == 0) continue;
            int zA = __builtin_ctz(Ah), k1 = s + zA - l0, K1 = k0 + k1;
            u32 uK1 = (u32)win57(K1, 0);
            u32 v = ((Ah >> zA) + uK1) & lowmask(32 - zA);
            if (v == 0) continue;
            int l1 = __builtin_ctz(v);
            u32 t = ((v >> l1) - uK1) & lowmask(32 - zA - l1);
            if (t == 0) continue;
            int ex[5] = { k0, l0, k1, l1, __builtin_ctz(t) };
            eval_pinned(1, k0, s, l0, 0, 0, ex, out);
        } else {                   /* P0 fall: l0 = first 1-bit of u_k0 at or above s */
            u64 w = get64(k0, s);
            if (w == 0) continue;
            int ex[5] = { k0, s + __builtin_ctzll(w), -1, -1, -1 };
            eval_pinned(0, k0, s, 0, 0, 0, ex, out);
        }
        st_selftest++;
    }
    /* the self-test numbers are genuine n < 2^N, but keep T/witness bookkeeping as before for clarity */
    if (T > saveT) { /* keep: still a valid witness */ }
    (void)sw;
}

static void compute(int Nn, int R) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    N = Nn;
    KMAX = N + 64;
    UW = (N + 256) / 64 + 2;
    ROW = UW + 3;
    make_u();
    simcap = (3 * N + 512) / 64 + 8;
    abcap = UW + 4;
    free(simbuf); free(abuf); free(xbuf); free(Wa);
    simbuf = calloc(simcap, 8); abuf = calloc(abcap, 8); xbuf = calloc(abcap, 8); Wa = calloc(abcap, 8);
    free(head); free(nxt); free(Darr);
    head = calloc(1u << HB, sizeof *head);
    nxt = calloc(N + 8, sizeof *nxt);
    Darr = calloc(N + 8, sizeof *Darr);
    if (N + 8 > 65535) die("N too large for 16-bit chains");
    st_blocks = st_delem = st_probe = st_hits = st_cand = st_sim = st_slowD = st_p1slow = st_p2slow = 0;
    st_p1cand = st_p2cand = st_selftest = st_wrongb = st_exactrej = 0;
    T = 0;
    int out[5];
    /* P0 for every k0 (also gives T >= N + 2 from n = 2^N - 1) */
    for (int k0 = 1; k0 <= N; k0++) {
        int s = N - k0 >= 1 ? N - k0 : 1;
        int ex[5] = { k0, -1, -1, -1, -1 };
        eval_pinned(0, k0, s, 0, 0, 0, ex, out);
    }
    T_after_p0 = T;
    selftest(R);
    /* quick pre-pass: MAIN configs with l0, l1 <= 3, to start with a good T (variant -DNO_PREPASS skips it, so the
       main search itself must find the maximum; used to exercise the hash path at large N) */
#ifndef NO_PREPASS
    {
        int bk0 = 0, bl0 = 0, bk1 = 0, bl1 = 0, best = -1, bexact = 0;
        for (int k0 = 1; k0 <= N - 4; k0++) {
            int s = N - k0;
            for (int k1 = 1; k1 <= s - 3; k1++)
                for (int l0 = 1; l0 <= 3; l0++)
                    for (int l1 = 1; l1 <= 3; l1++) {
                        if (l0 + k1 + l1 > s - 1) continue;
                        u32 Ch;
                        if (!main_window(k0, s, l0, k1, l1, &Ch)) continue;
                        int z = Ch ? __builtin_ctz(Ch) : 32;
                        int est = N + z - l0 - l1;
                        if (est > best) { best = est; bk0 = k0; bl0 = l0; bk1 = k1; bl1 = l1; bexact = Ch != 0; }
                    }
        }
        if (best > 0) {
            int s = N - bk0;
            int ex[5] = { bk0, bl0, bk1, bl1, -1 };
            int tot = eval_pinned(3, bk0, s, bl0, bk1, bl1, ex, out);
            if (bexact && tot != best) die("pre-pass window total != simulation");
            if (tot < best) die("pre-pass: simulation below window estimate");
        }
    }
#endif
    T_after_pre = T;
    for (int k0 = 1; k0 <= N - 2; k0++) {
        int s = N - k0;
        u64 W0 = win57(k0, s - GB);
        for (int l0 = 1; l0 <= s - 1; l0++) do_P1(k0, s, l0, W0);
        for (int k1 = 1; k1 <= s - 2; k1++) do_block(k0, s, k1, W0);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double sec = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    /* witness a in hex */
    printf("M3 N=%d M=%d E=%d k0=%d l0=%d k1=%d l1=%d k2=%d a=", N, T, T - N, Wit[0], Wit[1], Wit[2], Wit[3], Wit[4]);
    int top = Wan - 1;
    while (top > 0 && Wa[top] == 0) top--;
    printf("%llx", (unsigned long long)Wa[top]);
    for (int i = top - 1; i >= 0; i--) printf("%016llx", (unsigned long long)Wa[i]);
    printf(" sec=%.2f blocks=%ld delem=%ld probes=%ld hits=%ld cand=%ld sims=%ld slowD=%ld p1slow=%ld p2slow=%ld"
           " p1cand=%ld p2cand=%ld selftest=%ld wrongb=%ld exactrej=%ld T0=%d T1=%d\n",
           sec, st_blocks, st_delem, st_probe, st_hits, st_cand, st_sim, st_slowD, st_p1slow, st_p2slow,
           st_p1cand, st_p2cand, st_selftest, st_wrongb, st_exactrej, T_after_p0, T_after_pre);
    fflush(stdout);
}

int main(int argc, char **argv) {
    int R = 3000, i = 1;
    if (argc > 2 && strcmp(argv[1], "-t") == 0) { R = atoi(argv[2]); i = 3; }
    if (i >= argc) { fprintf(stderr, "usage: %s [-t R] N1 [N2 ...]\n", argv[0]); return 1; }
    for (; i < argc; i++) {
        int n = atoi(argv[i]);
        if (n < 1 || n > 60000) { fprintf(stderr, "bad N %s\n", argv[i]); return 1; }
        compute(n, R);
    }
    return 0;
}
