# No Collatz cycle has fewer than 130 local minima

Computer-assisted proof, Dec 25, 2026. Not yet refereed. Same text as the ledger tab "Proof: at least 130 minima".

**Theorem.** Suppose every positive integer below 2^71 reaches 1 under the Collatz map (verified by Barina, 2025). Then every Collatz cycle other than 1 → 4 → 2 → 1 has at least 130 local minima.

The proof uses two published results, twelve short lemmas proved here, tables of two quantities M(N) and M\_3(N), and an exact computer check that runs in about 10 hours on one core. It does not use Hercher’s Theorems 16 to 21 or the Simons–de Weger bounds, and it re-proves Hercher’s result for 91 or fewer minima on the way. Computer-assisted and not yet refereed.

## 1. Setting and what the proof rests on

We use the shortcut map T(n) = n/2 for even n and T(n) = (3n + 1)/2 for odd n. Skipping the even number 3n + 1 after each odd n turns a Collatz cycle into a T-cycle with the same odd members, and the trivial cycle becomes 1 → 2 → 1. A local minimum of a cycle is a member smaller than the members just before and just after it. An m-cycle is a T-cycle with exactly m local minima; equivalently, its parity sequence has m maximal runs of odd steps. This is the notion used by Steiner, Simons–de Weger and Hercher.

**Theorem (precise form).** If (B) holds, every T-cycle other than {1, 2} has at least 130 local minima.

| Input | Statement used | Source |
| --- | --- | --- |
| (B) | Every n < 2^71 reaches 1, so every member of a nontrivial cycle is at least 2^71. | [Barina, J. Supercomputing 81 (2025), art. 810](https://link.springer.com/article/10.1007/s11227-025-07337-0) |
| (L) | For positive integers b1, b2: log\|b2 log 3 − b1 log 2\| > −25.2 · log 3 · (max{log b′ + 0.38, 10})², with b′ = b1/log 3 + b2. | Laurent, Acta Arith. 133 (2008) 325–348, Cor. 2 with (m, C2) = (10, 25.2), for α1 = 2, α2 = 3, H1 = 1, H2 = log 3 ([statement as quoted here](https://arxiv.org/pdf/2604.18991), Prop. 6.1) |
| (CF) | If p\_n/q\_n is a convergent of an irrational θ and 1 ≤ q < q\_(n+1), then \|qθ − p\| ≥ \|q\_n θ − p\_n\| for every integer p. | Khinchin, Continued Fractions, Theorems 16 and 17 |
| (C) | The tables of M(N) and M\_3(N), and the exact checker verify\_cycles3.py with its fast driver. | This project, Sections 4 and 7 |

Logs are natural unless written log2. Write δ = log2 3 ≈ 1.58496 and x(n) = log2(n + 1).

## 2. Blocks, local minima and the smallest member

For odd n write n + 1 = a·2^k with a odd. The number k ≥ 1 is the climb of n.

**Lemma 1 (one block).** For 0 ≤ j ≤ k, T^j(n) = 3^j·a·2^(k−j) − 1. These numbers are odd for j < k, and T^k(n) = a·3^k − 1 is even. Let l = v2(a·3^k − 1) ≥ 1 (the fall) and N(n) = (a·3^k − 1)/2^l. The next l steps halve, and T^(k+l)(n) = N(n) is odd.

*Proof.* If y + 1 = 3^j·a·2^(k−j) with j < k, then y is odd and T(y) + 1 = (3y + 3)/2 = 3^(j+1)·a·2^(k−j−1). At j = k, a·3^k is odd, so y = a·3^k − 1 is even; it is halved l times and is then odd. ∎

Let C be a T-cycle other than {1, 2}, with K odd and L even members. A member n is a local minimum exactly when n is odd and its predecessor is even. Indeed, an even n has T(n) < n; an odd predecessor y would give n = (3y + 1)/2 > y; and an even predecessor 2n and the successor (3n + 1)/2 both exceed n. By Lemma 1 the cycle splits into blocks, one starting at each local minimum: a climb of k odd steps, then a fall of l even steps that ends at the next local minimum.

The smallest member n\_0 of C is a local minimum: it is odd (else T(n\_0) < n\_0), and its predecessor is even (else n\_0 = (3y + 1)/2 > y). Put n\_j = N^j(n\_0). Then n\_0, …, n\_(m−1) are the local minima in cyclic order, and n\_m = n\_0. With k\_j and l\_j the climb and fall of n\_j, K = k\_0 + … + k\_(m−1) and L = l\_0 + … + l\_(m−1). By (B) every member is at least 2^71, and n\_0 is odd, so n\_j ≥ n\_0 ≥ 2^71 + 1 for every j.

## 3. Four lemmas on one cycle

**Lemma 2 (climb).** k ≤ x(n). *Proof.* n + 1 = a·2^k ≥ 2^k. ∎

**Lemma 3 (one step).** For odd n,

```latex
x(N(n)) < x(n) + (\delta - 1)\,k - l + \varepsilon_n, \qquad \varepsilon_n = \log_2\!\bigl(1 + 1/N(n)\bigr),
```

and hence x(N(n)) < δ·x(n) − 1 + ε\_n.

*Proof.* N(n) < a·3^k/2^l, so log2 N(n) < log2 a + kδ − l = x(n) + (δ − 1)k − l, because x(n) = log2 a + k. Add ε\_n = x(N(n)) − log2 N(n). The second form uses k ≤ x(n) and l ≥ 1. ∎

In C every N(n\_j) = n\_(j+1) exceeds 2^71, so ε\_n < 1/(2^71 ln 2) < 2^−70. We use the larger ε = 2^−60.

**Lemma 4 (cycle equation and the smallest member).** Let Λ = (K + L) ln 2 − K ln 3. Then

```latex
0 < \Lambda = \sum_{y \in C,\ y\ \mathrm{odd}} \ln\!\Bigl(1 + \frac{1}{3y}\Bigr) < \sum_{j=0}^{m-1} \frac{1}{n_j} \le \frac{m}{n_0}.
```

*Proof.* Around the cycle the product of T(y)/y is 1. It equals 1/2 for even y and (3/2)(1 + 1/(3y)) for odd y, so 2^(K+L) = 3^K · ∏(1 + 1/(3y)). Take logs and use ln(1 + u) < u. The odd members of block j are T^i(n\_j) = (3/2)^i (n\_j + 1) − 1 ≥ (3/2)^i n\_j for i < k\_j (Lemma 1), so they contribute less than (1/(3n\_j)) Σ\_i (2/3)^i < 1/n\_j. ∎

*Consequences.* (a) n\_0 < m/Λ. (b) If m ≤ 129, then Λ < 129/2^71 < ln 2, so 0 < (K + L) − Kδ = Λ/ln 2 < 1. Hence K + L = ⌈Kδ⌉, and η := ⌈Kδ⌉ − Kδ = Λ/ln 2 satisfies 0 < η < c(m) := m/((2^71 + 1) ln 2).

**Lemma 5 (size of K).** In an m-cycle with m ≤ 129, let Q = 10^30 if m ≤ 122, Q = 10^31 if 123 ≤ m ≤ 127 and Q = 10^32 if 128 ≤ m ≤ 129. Then (i) K < Q; (ii) K < U(m) := log2(m/(η\_min ln 2) + 1) · (1 + δ + … + δ^(m−1)), where η\_min = |q\_n δ − p\_n| for the last convergent p\_n/q\_n of δ with q\_n ≤ Q: about 4.54 · 10^−31 for Q = 10^30, 2.76 · 10^−32 for Q = 10^31 (q\_n ≈ 2.18 · 10^30) and 3.35 · 10^−33 for Q = 10^32 (q\_n ≈ 7.27 · 10^31).

*Proof.* Lemmas 2 and 3 give x(n\_j) < δ^j x(n\_0), so

```latex
K = \sum_j k_j \le \sum_j x(n_j) < x(n_0)\,\bigl(1 + \delta + \dots + \delta^{m-1}\bigr). \qquad (*)
```

(i) Apply (L) with b1 = K + L ≤ Kδ + 1 and b2 = K. Then b′ ≤ 2.5K, and for K ≥ Q, ln(1/Λ) < 25.2 · ln 3 · (ln(2.5K) + 0.38)². By (a), x(n\_0) < log2(2m/Λ) = 1 + log2 m + ln(1/Λ)/ln 2. Put this into (∗): K < f(K) := (1 + log2 m + 25.2 · ln 3 · (ln(2.5K) + 0.38)²/ln 2) · (1 + δ + … + δ^(m−1)). For m ≤ 122, f(10^30) < 8.6 · 10^29 and f′(K) < 0.025 for all K ≥ 10^30; for 123 ≤ m ≤ 127, f(10^31) < 9.2 · 10^30 and f′(K) < 0.026 for all K ≥ 10^31; for 128 ≤ m ≤ 129, f(10^32) < 2.5 · 10^31 and f′(K) < 0.007 for all K ≥ 10^32 (with 10^31 it fails at m = 128: f(10^31) ≈ 1.44 · 10^31). So f(K) < K for every K ≥ Q: a contradiction.

(ii) For 1 ≤ K < Q < q\_(n+1), (CF) gives η ≥ η\_min. By (a), x(n\_0) < log2(m/(η\_min ln 2) + 1); put this into (∗). ∎

For example U(81) ≈ 2.9 · 10^18, U(110) ≈ 1.9 · 10^24, U(115) ≈ 1.9 · 10^25, U(122) ≈ 4.7 · 10^26, U(124) ≈ 1.2 · 10^27, U(127) ≈ 4.9 · 10^27, U(128) ≈ 7.9 · 10^27 and U(129) ≈ 1.3 · 10^28.

## 4. Two and three climbs in a row: the tables M(N) and M\_3(N)

**Lemma 6 (two climbs).** For N ≥ 1 let M(N) be the largest value of k(n) + k(N(n)) over odd n < 2^N, where k(·) is the climb. In C, for every j and every integer N ≥ x(n\_j),

```latex
x(n_{j+2}) < x(n_j) + (\delta - 1)\,M(N) - 2 + 2\varepsilon .
```

*Proof.* Add Lemma 3 for n\_j and n\_(j+1), use l\_j, l\_(j+1) ≥ 1, and note n\_j < 2^x(n\_j) ≤ 2^N, so k\_j + k\_(j+1) ≤ M(N). ∎

Lemma 2 alone allows k\_j + k\_(j+1) up to about (1 + δ)·x(n\_j). The table shows M(N) − N between 2 and 24 for every tabulated N: a long climb from n\_j makes n\_j ≡ −1 modulo a high power of 2, which fixes the low bits of n\_(j+1). So two steps grow x by about a factor δ, not δ².

**Lemma 7 (computing M(N)).** Fix N, a climb k0 ≤ N, a fall l ≥ 1 and t ≥ 1, and let s = max(N − k0, 1). Let r be the 2-adic integer (1 − 2^l)·3^(−k0). Some odd n < 2^N has climb k0, fall l and k(N(n)) ≥ t if and only if r mod 2^(l+t) < 2^s. Hence

```latex
M(N) = \max\bigl\{\, k_0 + j(k_0, l) - l \;:\; 1 \le k_0 \le N,\ 1 \le l \le N + k_0 + 2,\ j(k_0, l) - l \ge 1 \,\bigr\},
```

where j(k0, l) is the position of the lowest 1-bit of r at or above bit s.

*Proof.* Odd n < 2^N with climb k0 means n = a·2^k0 − 1 with a odd and a < 2^s (a = 1 when k0 = N). With p = a·3^k0 − 1, the statement “v2(p) = l and N(n) + 1 = p/2^l + 1 ≡ 0 mod 2^t” holds if and only if p + 2^l ≡ 0 (mod 2^(l+t)): for t ≥ 1 this congruence forces p ≡ 2^l (mod 2^(l+1)), that is v2(p) = l. The congruence says a ≡ r (mod 2^(l+t)). An a < 2^s with this residue exists if and only if r mod 2^(l+t) < 2^s, that is, bits s to l + t − 1 of r are all 0, that is, l + t ≤ j(k0, l). Such an a is odd because r is odd. Finally l ≤ log2(a·3^k0) < s + δk0 ≤ N + k0 + 2. ∎

**How the table was computed (input C).**

- 355 grid points with N ≤ 4,000: directly by Lemma 7 (two\_rise\_max in blocker\_search.py, about N³ bit operations). It equals brute force over all odd n < 2^N for N ≤ 16.
- 966 grid points with 4,000 < N ≤ 131,072 (spacing at most 0.625%), plus the 9 points N = 192,994, 200,346, 305,896, 317,549, 495,960, 503,312, 771,027, 786,087 and 797,738: by fast\_two\_rise\_max, the same formula with about N² word operations. For each k0 it reads windows of 32 to 160 bits of u = 3^(−k0) mod 2^(4N+10) and evaluates exactly only the l whose value could reach N − 1. For every other l the window proves the value is at most N − 2, while M(N) ≥ N + 1 always (take n = 2^N − 1).
- 60 points from N = 131,776 to 8,354,550, placed where the chain asked for them (39 of them for the chain of K = q\_43: 26, all below 3.1 million, at m = 124 and 13 at m = 125): by fastM.c (proof/fastM/), a C program for the same formula. It keeps u in 64-bit words, evaluates exactly every l whose value could reach N + 15, finds the large l that need this by a hash lookup of aligned words, and certifies the result when the maximum found is at least N + 15 (all 60 are). It needs 9 s for the 9 points up to 797,738 together, and about 5.5 minutes on 2 threads at N = 8.35 million.
- Cross-checks: the fast Python routine equals the direct method at all 355 points N ≤ 4,000, at N = 4,016, 4,512, 6,016, 8,000 and 9,024, and climb by climb for 48 values of N. fastM.c reproduces the 966 grid values above 4,000, the 9 points above 131,072, and the direct method at 35 values of N up to 4,000. A second engine written separately, indepM.c (proof/audit/: k0 upward by exact division by 3, exact for l ≤ 126, a different filter for larger l), reproduces all 1,321 grid values and all 69 extra points. For each extra point it outputs an n attaining the maximum, and a separate script confirms each one from the definition. Brute force over every odd n < 2^N agrees for N ≤ 40. The table is nondecreasing, as M must be.

**Lemma 6′ (three climbs).** For N ≥ 1 let M\_3(N) be the largest value of k(n) + k(N(n)) + k(N(N(n))) over odd n < 2^N. In C, for every j and every integer N ≥ x(n\_j),

```latex
x(n_{j+3}) < x(n_j) + (\delta - 1)\,M_3(N) - 3 + 3\varepsilon .
```

*Proof.* Add Lemma 3 for n\_j, n\_(j+1) and n\_(j+2), use l ≥ 1 for the three falls, and note n\_j < 2^N, so k\_j + k\_(j+1) + k\_(j+2) ≤ M\_3(N). ∎

The M\_3 table shows M\_3(N) − N between 8 and 26 for every tabulated N. So three steps also grow x by only about a factor δ, where Lemmas 3 and 6 allow δ².

**Lemma 7′ (computing M\_3(N)).** Fix N, a climb k0 ≤ N, falls l0, l1 ≥ 1 and a climb k1 ≥ 1. Let s = max(N − k0, 1), u\_K = 3^(−K) as a 2-adic integer, Q = l0 + k1 + l1 and

```latex
C = u_{k_0}\,(1 - 2^{l_0}) + 2^{l_0 + k_1}\, u_{k_0 + k_1}\,(1 - 2^{l_1}) .
```

For odd a and t ≥ 1, n = a·2^k0 − 1 has fall l0, second climb k1, second fall l1 and third climb at least t if and only if a ≡ C (mod 2^(Q+t)). So when Q < s, the largest third climb over odd a < 2^s with these k0, l0, k1, l1 is j − Q, where j is the position of the lowest 1-bit of C at or above bit s. When l0 ≥ s, l0 + k1 ≥ s or Q ≥ s, the congruence modulo 2^s leaves a single a, which is checked directly.

*Proof.* As in Lemma 7, “fall l0 and second climb at least k1” means a ≡ u\_k0·(1 − 2^l0) (mod 2^(l0+k1)), and then N(n) + 1 = a\_1·2^k1 with a\_1 = 3^k0·(a − u\_k0·(1 − 2^l0))/2^(l0+k1). Applied to N(n), “second climb exactly k1, fall l1 and third climb at least t” means a\_1 ≡ u\_k1·(1 − 2^l1) (mod 2^(l1+t)), which already makes a\_1 odd. Multiplying by 2^(l0+k1)·u\_k0 gives a ≡ C (mod 2^(Q+t)). An a < 2^s has only zero bits from bit s up, so the congruence fails when Q + t > j, and a = C mod 2^s attains t = j − Q. ∎

**How the M\_3 table was computed (input C).**

- 461 points with 70 ≤ N ≤ 34,172: 447 up to 3,490 (spacing about 1%, plus 113 earlier points) and fourteen placed where the chain of K = q\_43 asked for them (N = 5,398, 5,449, 5,541 and 8,570 for m = 126; 8,647, 8,792 and 13,589 for m = 127; 13,715, 13,946 and 21,552 for m = 128; 21,553, 21,748, 22,117 and 34,172 for m = 129). The first 454 are by mr3\_fast.c (proof/ideas/), which implements Lemma 7′ with 128-bit windows of u\_K and evaluates exactly whenever a window cannot decide. N = 2,200 takes about a minute, N = 3,490 about 4 minutes, N = 5,400 about 21 minutes, N = 8,570 about 81 minutes and N = 13,589 about 5.5 hours on one core. At N = 13,589 it ran in three parts at once: each part takes the sums k0 + k1 in one residue class mod 3, and the largest of the three maxima is M\_3.
- Cross-checks: a second engine written separately, indepM3.c (proof/audit3/: hashing of windows over l0 for each pair (k0, k1), an exact fallback, and every candidate settled by iterating the actual integer), reproduces all 454 values. For each one it outputs an n attaining the maximum, and a separate script confirms that n from the definition. Both engines agree with brute force over all odd n < 2^32 and with a simple exact search, mr\_exact.c, at every N ≤ 300; indepM3 also agrees with brute force up to 2^37. The table is nondecreasing.
- The seven points for m = 128 and 129, M\_3(13,715) = 13,739, M\_3(13,946) = 13,974, M\_3(21,552) = 21,579, M\_3(21,553) = 21,579, M\_3(21,748) = 21,777, M\_3(22,117) = 22,143 and M\_3(34,172) = 34,200, are by two faster engines written for them, fastM3.c and fastM3B.c (proof/m128/). Both use Lemma 7′ in one form: the configuration (k0, l0, k1, l1) is realised by an odd a < 2^s if and only if Q < s or C has at least Q + 1 − s zero bits from bit s, and then its best total is N − (l0 + l1) + (that number of zero bits). fastM3 takes l0 in the outer loop and adds each k0 to a table of 32-bit windows as k0 + k1 grows, so each (l0, k0 + k1, l1) costs one lookup, about N³/6 lookups in all; fastM3B takes k0 + k1 in the outer loop and tabulates over l1. Every lookup hit is decided exactly, and every record is re-run on the actual integer. Before use, each engine reproduced all 454 earlier values with witnesses confirmed by the same separate script, and brute force for every N ≤ 32; the two share no code. On 3 cores fastM3 takes 4.4 minutes at N = 13,589 (indepM3 took about 3 hours) and 21 minutes at N = 21,552; fastM3B takes about 2.4 times as long on the same cores (22 minutes at N = 21,552 on 4 cores). For the four points for m = 129, on 4 cores, fastM3 takes 12 to 17 minutes near N = 22,000 and 47 minutes at N = 34,172, and fastM3B 26 to 28 minutes and 2 hours 21 minutes. At all seven new points the two engines give the same value, and every witness is confirmed (A\_N.txt and B\_N.txt in runs/m128/ and runs/m129/). The witnesses are the same too, except at N = 21,748, where the two engines split the same starting value into climbs in two ways with the same total.

## 5. The chain bound and a sharper bound for the smallest member

**Lemma 8 (chain).** Let X ≥ x(n\_0). Put g\_0 = X and, for 1 ≤ j < m,

```latex
g_j = \min\Bigl(\delta\, g_{j-1} - 1 + \varepsilon,\;\; g_{j-2} + (\delta - 1)\,M(N_{j-2}) - 2 + 2\varepsilon,\;\; g_{j-3} + (\delta - 1)\,M_3(N'_{j-3}) - 3 + 3\varepsilon\Bigr),
```

where the second term is used for j ≥ 2 when the table has a point at or above ⌈g\_(j−2)⌉, and N\_(j−2) is the smallest such point; likewise the third term is used for j ≥ 3 when the M\_3 table has a point at or above ⌈g\_(j−3)⌉, and N′\_(j−3) is the smallest such point. Then x(n\_j) < g\_j for 1 ≤ j < m, and K < g\_0 + g\_1 + … + g\_(m−1).

*Proof.* By induction on j: x(n\_j) < δ·x(n\_(j−1)) − 1 + ε < δ·g\_(j−1) − 1 + ε by Lemma 3, and x(n\_j) < x(n\_(j−2)) + (δ − 1)·M(N\_(j−2)) − 2 + 2ε < g\_(j−2) + (δ − 1)·M(N\_(j−2)) − 2 + 2ε by Lemma 6, which applies because N\_(j−2) ≥ g\_(j−2) > x(n\_(j−2)); the third term bounds x(n\_j) in the same way by Lemma 6′. Then K = Σ k\_j ≤ Σ x(n\_j) < Σ g\_j by Lemma 2. ∎

**Lemma 9 (targets, and the smallest member again).** Let g\_j be as in Lemma 8 and S\_J = g\_0 + … + g\_(J−1) for 1 ≤ J < m. For y ≥ 0, restart the chain at n\_J: put h\_(J−2) = g\_(J−2), h\_(J−1) = g\_(J−1), h\_J = y, and define h\_j for J < j < m by the recursion of Lemma 8 with h in place of g. Let

```latex
F_J(y) = h_J + h_{J+1} + \dots + h_{m-1} .
```

Let t\_J be the largest integer y with 0 ≤ y ≤ 200 and F\_J(y) < K − S\_J (t\_J = 0 if there is none). Then x(n\_J) > t\_J. Let A be the set of J in \[1, m) with t\_J ≤ 71, and E the sum of 1/(2^t\_J − 1) over the J not in A. If Λ > E, then n\_0 < (1 + |A|)/(Λ − E).

*Proof.* Each h\_j is a nondecreasing function of y, since min, addition, multiplication by δ and N ↦ M(N) and N ↦ M\_3(N) are nondecreasing (once a lookup passes the last point of its table, that term drops out, which only raises h\_j). If x(n\_J) ≤ y, the proof of Lemma 8 started at n\_J gives x(n\_j) ≤ h\_j for J ≤ j < m, so by Lemma 2, K = Σ\_(j\<J) k\_j + Σ\_(j≥J) k\_j ≤ S\_J + F\_J(y). Hence F\_J(t\_J) < K − S\_J forces x(n\_J) > t\_J, that is n\_J + 1 > 2^t\_J, and 1/n\_J < 1/(2^t\_J − 1). In Lemma 4, bound 1/n\_J by 1/n\_0 for J in A and by 1/(2^t\_J − 1) otherwise: Λ < (1 + |A|)/n\_0 + E. ∎

Lemma 9 does the job of Hercher’s Theorem 21: only a few n\_J can be small. With only the extra table points up to N = 797,738, restarting the chain at n\_J is what settles m = 109 and 110. With the cruder bound x(n\_(J+i)) < δ^i x(n\_J) in place of F\_J, the case K = 27,444,133,206,411,171,953 at m = 109 stays open (n\_0 < 2^71.006); the restarted chain gives |A| = 3 and n\_0 < 0.18·2^71.

## 6. Proof of the theorem

Suppose C is an m-cycle with m ≤ 129. By Lemma 4(b) and Lemma 5, its K is an integer with 1 ≤ K < U(m) and 0 < ⌈Kδ⌉ − Kδ < c(m). Call these the candidates for m.

**Lemma 10 (listing the candidates).** Let p\_k/q\_k and p\_(k+1)/q\_(k+1) be consecutive convergents of δ, and e\_i = p\_i − q\_i δ. Every integer pair (P, K) equals a·(p\_k, q\_k) + b·(p\_(k+1), q\_(k+1)) for unique integers a and b, since the determinant is ±1, and then P − Kδ = a·e\_k + b·e\_(k+1). The conditions 1 ≤ K < U and 0 < P − Kδ < c confine (a, b) to a parallelogram, and the checker tests every lattice point of a box around it, with k chosen to keep the box small. ∎

For each candidate, take X = log2(m/Λ + 1) ≥ x(n\_0) (Lemma 4(a)) and compute g\_0, …, g\_(m−1). The checker finds one of two contradictions:

1. Chain sum: K ≥ g\_0 + … + g\_(m−1), against Lemma 8.
2. Smallest member: Lemma 9 gives n\_0 < 2^71 + 1, against (B).

If neither holds at first, Lemma 9 still lowers the bound for n\_0, and the checker repeats both tests with the new X. With the tables of Section 4 (for m ≤ 128 without the four points added for m = 129), three candidates for m ≤ 129 need this: K = q\_43 at m = 127, 128 and 129, which one round settles by the chain sum (0.588·K, 0.932·K and 0.932·K).

| m | Ceiling U(m) for K | Candidates | Ruled out by chain sum | Ruled out by smallest member | Largest sum / K | Largest n\_0 bound / 2^71 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 to 81 | at most 2.9e18 | 0 | – | – | – | – |
| 82 to 85 | 4.6e18 to 1.8e19 | 1 each | all | 0 | 0.000 | – |
| 86 to 90 | 2.9e19 to 1.9e20 | 26 | all | 0 | 0.000 | – |
| 91 | 2.9e20 | 18 | 18 | 0 | 0.000 | – |
| 92 | 4.6e20 | 27 | 27 | 0 | 0.000 | – |
| 93 | 7.4e20 | 43 | 43 | 0 | 0.000 | – |
| 94 | 1.2e21 | 68 | 68 | 0 | 0.000 | – |
| 95 | 1.9e21 | 108 | 108 | 0 | 0.000 | – |
| 96 | 2.9e21 | 174 | 174 | 0 | 0.000 | – |
| 97 | 4.7e21 | 278 | 278 | 0 | 0.000 | – |
| 98 | 7.4e21 | 442 | 442 | 0 | 0.000 | – |
| 99 | 1.2e22 | 716 | 716 | 0 | 0.000 | – |
| 100 | 1.9e22 | 1,139 | 1,139 | 0 | 0.000 | – |
| 101 | 2.9e22 | 1,820 | 1,820 | 0 | 0.000 | – |
| 102 | 4.7e22 | 2,905 | 2,905 | 0 | 0.000 | – |
| 103 | 7.4e22 | 4,649 | 4,649 | 0 | 0.000 | – |
| 104 | 1.2e23 | 7,440 | 7,440 | 0 | 0.001 | – |
| 105 | 1.9e23 | 11,907 | 11,907 | 0 | 0.001 | – |
| 106 | 2.9e23 | 19,056 | 19,056 | 0 | 0.002 | – |
| 107 | 4.7e23 | 30,489 | 30,489 | 0 | 0.003 | – |
| 108 | 7.4e23 | 48,780 | 48,780 | 0 | 0.004 | – |
| 109 | 1.2e24 | 78,038 | 78,038 | 0 | 0.007 | – |
| 110 | 1.9e24 | 124,817 | 124,817 | 0 | 0.010 | – |
| 111 | 2.9e24 | 199,655 | 199,655 | 0 | 0.016 | – |
| 112 | 4.7e24 | 319,332 | 319,332 | 0 | 0.026 | – |
| 113 | 7.4e24 | 510,695 | 510,695 | 0 | 0.041 | – |
| 114 | 1.2e25 | 816,695 | 816,695 | 0 | 0.065 | – |
| 115 | 1.9e25 | 1,305,931 | 1,305,931 | 0 | 0.104 | – |
| 116 | 2.9e25 | 2,088,077 | 2,088,077 | 0 | 0.164 | – |
| 117 | 4.7e25 | 3,338,427 | 3,338,427 | 0 | 0.261 | – |
| 118 | 7.4e25 | 5,337,127 | 5,337,127 | 0 | 0.413 | – |
| 119 | 1.2e26 | 8,531,745 | 8,531,745 | 0 | 0.655 | – |
| 120 | 1.9e26 | 13,637,735 | 13,637,734 | 1 | 0.175 | 0.016 |
| 121 | 2.9e26 | 21,797,784 | 21,797,783 | 1 | 0.278 | 0.047 |
| 122 | 4.7e26 | 34,837,975 | 34,837,974 | 1 | 0.441 | 0.079 |
| 123 | 7.7e26 | 57,752,518 | 57,752,517 | 1 | 0.698 | 0.110 |
| 124 | 1.2e27 | 92,289,391 | 92,289,389 | 2 | 0.947 | 0.141 |
| 125 | 1.9e27 | 147,470,246 | 147,470,243 | 3 | 0.877 | 0.173 |
| 126 | 3.1e27 | 235,629,259 | 235,629,254 | 5 | 0.982 | 0.209 |
| 127 | 4.9e27 | 376,463,530 | 376,463,521 | 9 | 0.912 | 0.293 |
| 128 | 7.9e27 | 617,729,094 | 617,729,078 | 16 | 0.932 | 0.377 |
| 129 | 1.3e28 | 986,826,694 | 986,826,678 | 16 | 0.932 | 0.377 |

In all there are 2,607,214,854 candidates, and every one is ruled out: 2,607,214,799 by the chain sum and 55 by the smallest member. The tightest cases are a chain sum of 0.982·K at m = 126 and a smallest-member bound of 0.377·2^71 at m = 129. So no m-cycle with m ≤ 129 exists. ∎

## 7. What the computer checks

verify\_cycles.py (about 310 lines, Python standard library only) checks everything except inputs (B) and (L) and the table values. verify\_cycles3.py is the same program with the three-step term of Lemma 8 added (34 lines). verify\_cycles3\_fast.py (about 200 lines) runs it faster and in little memory: it lists the same candidates without storing them, does each candidate’s first round in integers (the same H, X and chain, with the chain sum stored for each X), hands every candidate not settled there to the checker’s own code, and uses Q = 10^31 in Lemma 5 for 123 ≤ m ≤ 127 and Q = 10^32 for m = 128 and 129 (for each m the least power of 10 from 10^30 up for which Lemma 5(i) holds). It uses integers and fractions throughout, and every rounding goes in the safe direction.

- ln 2 = 2 atanh(1/3) and ln(3/2) = 2 atanh(1/5), to 1,400 bits with explicit remainder bounds; δ enclosed to 400 bits (width 4 · 10^−121).
- Continued fraction of δ: partial quotients are kept only while both ends of the enclosure agree (125 convergents, q up to 6.2 · 10^59). Each consecutive pair is checked to have determinant ±1 and to lie on opposite sides of δ.
- Lemma 5’s inequalities in exact rational arithmetic, and Lemma 10’s enumeration exactly.
- Lemmas 8 and 9 in integer arithmetic in units of 2^−64, rounded up. log2 of an integer H is bounded by bitlength(H^1024)/1024. In Lemma 9 it finds each t\_J by bisection over the integers y ≤ 200, with F\_J(y) rounded up, and takes the larger of t\_J and the cruder ⌊(K − S\_J)/(1 + δ + … + δ^(m−J−1))⌋, which is also a lower bound for x(n\_J).

To rerun: `python3 proof/verify_cycles3_fast.py 128 1 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m128.json` prints PASS after about 6 hours on one core, and python3 proof/verify\_cycles3\_fast.py 129 129 --extratable=two\_rise\_extra\_m125.json --m3table=two\_rise3\_table\_m129.json prints PASS for m = 129 in under 5 hours. We ran it in parts on 4 cores with proof/m128/verify\_part.py, which runs the driver’s own code on the lattice points with b ≡ P (mod n) of its candidate loop (on m = 119, four parts add up exactly to the single run: runs/m128/parttest/). m ≤ 121 took 696 s (plain driver), m = 122 470 s, m = 123 718 s, m = 124 1,234 s in two parts, m = 125 1,846 s in two parts, m = 126 2,947 s and m = 127 4,631 s in four parts each, and m = 128 8,225 s in four parts: 20,767 s of CPU in all, 54 minutes on 4 cores for m ≤ 127 and 35 minutes for m = 128 (logs: runs/m128/final128\_m1-121.log, runs/m128/final128\_m122\_0of1.log to final128\_m127\_3of4.log and runs/m128/rec128\_p0.log to rec128\_p3.log, with a summary of each part in runs/m128/verify\_part\_m\*.json). m = 129 took 16,597 s in eight parts with proof/m129/verify\_part.py, 69 minutes on 4 cores (runs/m129/rec129\_p0of8.log to rec129\_p7of8.log, summaries in runs/m129/verify\_part\_m129\_\*of8.json). The rows for m ≤ 128 are from the runs on the m = 128 tables, which are part of the m = 129 tables (the four new points all lie above N = 21,552). The table above is from these runs (proof/m129/gen\_table129.py). For every m from 92 to 127, its row has the same count by the smallest member, the same largest sum / K and the same largest bound as the row of m − 1 on the m = 127 tables (m = 128 has one candidate more by the smallest member than m = 127 had there): the three new points are about δ times the three points placed for m = 127 (21,552/13,589 ≈ 1.586), so the chain at m on the new tables follows the chain at m − 1 on the old ones. Likewise the four points for m = 129 are about δ times points placed before (21,553/13,589, 21,748/13,715, 22,117/13,946 and 34,172/21,552 are all about 1.586), and m = 129 repeats m = 128 in those three columns (16, 0.932 and 0.377). The smaller tables of the earlier records also pass for the m they were made for: m ≤ 124 with two\_rise\_extra\_m124.json and two\_rise3\_table\_447.json (runs/verify\_cycles3\_fast\_final\_m1-121.log, \_final\_m122.log, \_final\_m123.log and runs/verify\_cycles3\_fast\_m124.log), m = 125 with two\_rise\_extra\_m125.json and two\_rise3\_table\_447.json (runs/verify\_cycles3\_fast\_m125.log), m = 126 with two\_rise\_extra\_m125.json and two\_rise3\_table\_m126.json (runs/verify\_cycles3\_fast\_m126.log), and m = 127 with two\_rise\_extra\_m125.json and two\_rise3\_table\_m127.json (runs/verify\_cycles3\_fast\_m127.log, and m ≤ 126 on the same tables in runs/verify\_cycles3\_fast\_final127\_m1-124.log, \_final127\_m125.log and \_final127\_m126.log). Wherever the original checkers ran on the same tables, the fast driver prints the same lines: verify\_cycles.py for every m ≤ 115 (runs/verify\_cycles3\_fast\_m1-115\_nom3.log against the logs of the earlier record) and verify\_cycles3.py for m = 116 to 119 (runs/verify\_cycles3\_m116.log to runs/verify\_cycles3\_m119.log, about 3 hours in all). A separate review of the fast driver and of the ceiling with Q = 10^31 found no defect (proof/audit3/REVIEW\_fast.md); m = 128 and 129 run the same code with Q = 10^32. With the 1,321 grid values only and no M\_3, the checker passes for m ≤ 107 and then fails only for K = 205,632,218,873,398,596,256 at m = 108 and 109.

## 8. Comparison with earlier work, limits and next steps

The result extends Hercher’s m ≤ 91 to m ≤ 129 with a shorter list of inputs.

- Hercher (2023) proved m ≤ 91 from his Theorems 16 to 21 and the Simons–de Weger bounds, which rest on Rhin’s 1987 bound. Here Laurent’s bound replaces Rhin’s, Lemma 9 replaces Theorem 21, and the new ingredients are Lemmas 6 and 6′.
- Our earlier route (Hercher’s survivors plus a 2-adic tree search, blocker\_search.py) reached m ≤ 105 and agrees with this one.
- Weakest links: the M(N) and M\_3(N) values come from our own code, although for each table two separately written engines agree on every point (Section 4). Nobody outside this project has reviewed the checkers or the engines, and the work is not refereed.
- Next for this method: at m = 130, K = q\_43 will again need a far M\_3 point, about δ times 34,172, so near N = 54,200, and three more near N = 34,200 to 35,100. fastM3’s time grows like N³, so the far point takes it about 3 hours on 4 cores and fastM3B about 3 times as long; with the record run, m = 130 needs roughly a day on 4 cores, and each further m about 4 times more. From m = 133, Lemma 5 needs Q = 10^33.
- Each further m multiplies the number of candidates by about 1.6. The fast driver needs about 2.3 hours of CPU at m = 128 and 4.6 hours at m = 129; split four and eight ways (verify\_part.py in proof/m128/ and proof/m129/, every fourth or eighth lattice point per part) it took 35 and 69 minutes on 4 cores.
- The Lean work of Section 9 would replace trust in our code with a machine-checked proof.

## 9. Lean formalization: what is drafted so far

A Lean 4 project in lean/ states the main theorem and compiles (Lean 4.38.0-rc2, Mathlib of Dec 23, 2026): 39 lemmas are proved and 15, the main theorem among them, are still marked sorry. To build it: `lake exe cache get`, then `lake build` (about 15 s).

| File | What it holds | Proved | Open |
| --- | --- | --- | --- |
| Basic.lean | T, v2, climb, odd part, peak, fall, N(n), x, δ, ε; Lemma 2 | 15 | 0 |
| Block.lean | Lemma 1 (the climb and fall formulas, the block ends at N(n)); N(n) is odd; Lemma 3 in integer and log form | 10 | 0 |
| TwoClimbs.lean | M(N) by brute force and by Lemma 7’s residues; they agree for N ≤ 12; the integer core of Lemma 6 | 4 | 1: Lemma 7 for all N |
| Table.lean | The 1,390 table points; M(16) = 19 by brute force; Lemma 7 reproduces the table for N ≤ 40 | 2 | 0 |
| ThreeClimbs.lean | M\_3(N) by brute force; the integer core of Lemma 6′; M\_3 is monotone; M\_3(12) = 21 and M\_3(16) = 22 | 3 | 0 |
| Table3.lean | The 461 M\_3 table points | 0 | 0 |
| Cycle.lean | Inputs (B) and (L) as hypotheses; cycles, K, L, local minima, n\_0, Λ; every member is at least 2^71 under (B); K + L is the period; Lemmas 4, 5, 6, 8 and 9 stated | 4 | 13 |
| Main.lean | Input (C) for both tables as hypotheses; the main theorem, at least 130 local minima, and its corollary | 1 | 1: the main theorem |

The five checks by evaluation (native\_decide) trust Lean’s compiler as well as its kernel. What remains, in order:

1. The 13 open lemmas of Cycle.lean, each a short proof in Sections 2 to 5. The longest are Lemma 4 (the product around the cycle) and Lemma 5(i) (the numbers in Laurent’s bound).
2. Port verify\_cycles3.py to Lean as a yes/no function, prove that a yes rules out every m-cycle, and evaluate it for m ≤ 129. This replaces Lemma 10 and Section 7.
3. Input (C): prove Lemmas 7 and 7′ for all N and evaluate them fast enough to certify both tables (M up to N = 8,354,550 and M\_3 up to N = 34,172). Until then (C) stays a hypothesis, like (B) and (L), which are published results.

## Sources

- D. Barina, [Improved verification limit for the convergence of the Collatz conjecture](https://link.springer.com/article/10.1007/s11227-025-07337-0), J. Supercomputing 81 (2025), art. 810.
- M. Laurent, Linear forms in two logarithms and interpolation determinants II, Acta Arith. 133 (2008) 325–348, Corollary 2; the statement used is as quoted in [arXiv 2604.18991](https://arxiv.org/pdf/2604.18991), Proposition 6.1.
- C. Hercher, [There are no Collatz m-cycles with m ≤ 91](https://cs.uwaterloo.ca/journals/JIS/VOL26/Hercher/hercher5.pdf), J. Integer Sequences 26 (2023), Art. 23.3.5.
- J. Simons and B. de Weger, [Theoretical and computational bounds for m-cycles of the 3n+1 problem](https://research.tue.nl/en/publications/theoretical-and-computational-bounds-for-m-cycles-of-the-3n1-prob/), Acta Arith. 117 (2005) 51–70.
- A. Ya. Khinchin, Continued Fractions, Theorems 16 and 17 (best approximation).
- Lab files: proof/verify\_cycles.py, proof/verify\_cycles3.py, proof/verify\_cycles3\_fast.py, two\_rise\_table.json, two\_rise\_extra.json (frozen as two\_rise\_extra\_m125.json), two\_rise3\_table.json (frozen as two\_rise3\_table\_m129.json), blocker\_search.py (two\_rise\_max and fast\_two\_rise\_max), runs/verify\_cycles\_m1-110\_extra.log, proof/fastM/ (fastM.c, REPORT.md, REPORT\_m125.md), proof/audit/ (indepM.c, the brute force bf.c, the review tests), proof/ideas/ (three-climb study, mr3\_fast.c, REPORT\_m3push.md), proof/audit3/ (indepM3.c and the reviews of both checkers), proof/m126/ to proof/m129/ (REPORT\_m126.md to REPORT\_m129.md, the split engine mr3\_fast\_part.c, the new engines fastM3.c and fastM3B.c, the split checker verify\_part.py, and the scripts that placed and checked the fourteen new M\_3 points), the logs for m ≤ 129 and the cross-checks in runs/, notes/proof\_cycles.md (this tab as text), lean/ (the Lean 4 draft, Section 9).
