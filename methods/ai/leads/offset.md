# Lead "offset": the constant 3x+1 excess in the {101,100} minimal starts (agent "offset")

*24 Dec 2026. Scripts and outputs: /mnt/project-files/collatz/methods/ai/leads/offset/. Tags: [proved], [checked] (saved
script), [ref], [pre], [mem]. Methods only. Nothing here bears on a proof of Collatz.*

## Verdict
**DEAD.** It is a constant, finite-size effect and cannot change an exponent. The per-block survival deficit depends only on
the scale t = n·N_k/2^k of the ~10^3 smallest residues at each depth and shows no depth trend: at t ~ 2^12–2^14 the survival is
0.995 ± 0.003 of random, while a planted hidden 1/7-per-block constraint is caught at 0.860 ± 0.009 (expected 0.857). The
effect is generic arithmetic: it appears with either sign in many two-block languages and vanishes for hash-random languages.
I located its carrier, a 3-adic class bias of the small survivors, but did not derive the constant.

## What was tried
- **Exact enumeration** [checked: surv.c; brute_check.txt matches brute force in 8 language/c settings and is split-consistent].
  - Every 1 ≤ n < 2^m is classified: those with an admissible m-prefix are generated from the Terras tree, and each is followed
    along its real orbit (256-bit exact) until it leaves the language.
  - Deaths inside the free part are recorded as well, so the survival time τ(n) is known for all n < 2^m (m = 90 in the main
    run, plus runs at m = 48 to 84).
  - Derived quantities: the hole profile C_k(t) = #{n : τ(n) ≥ k, n·N_k/2^k < t} at every depth; Z_k, the t of the least n; and
    the per-block survival s(t, k) of the integers at scale t and depth k (random model 1/4).
- **Trend test** [checked: trend.py, trend.txt]. s(t, k) is compared across depth windows from 48 to 140 at fixed t. A trend
  would mean a hidden constraint, which needs a deficit at every scale.
  - Planted calibration ('p'): {101,100} plus a pseudo-random kill of rate 1/7 at each forced block start. It is invisible to
    N_k and must give 4s = 6/7.
- **Mechanism** [checked: analyze2.py, resbias.py].
  - Forced-regime survival by forced-block index j, by x = T^k(n) mod 27, n mod 9, trailing-run length and x/3^a.
  - The density, among survivors at small t, of the 3-adic "preimage classes". A block β can be prepended to n only if
    n ≡ c_β/8 mod 3^{a_β}: 2 mod 9 for 101 and 2 mod 3 for 100.
- **Controls** [checked: controls_m72.txt, windows_and_planted.txt].
  - All 28 pairs {A,B} of 3-bit blocks (3x+1).
  - 8 hash-random languages (two blocks per prefix chosen by a hash, same N_k).
  - {101,1000}; {110,101}; 3x+c for c = 1 to 37.
  - Test (a) at m = 46; YAH 4.14 at m = 40.

## Results table
| Quantity | Value | Reading |
|---|---|---|
| 4s, forced blocks j = 0..6 for n of bit length 90 (forced_blocks_b90.txt) | 1.0000, 1.0000, 1.0000, 0.9998, 0.9990, 0.9971, 0.9997 (n = 5.4e8 … 1.3e5) | In the high-part-empty regime the history bit is fair: no deficit until t is small |
| 4s by scale, depths 48–126 (trend.txt) | log2 t in [2,4): 0.69; [4,6): 0.82; [6,8): 0.92; [8,10): 0.965; [10,12): 0.979; [12,14): 0.995 ± 0.003 | The deficit is a function of t only |
| Depth slope of 4s at fixed t (per 100 steps) | 2^12–2^14: −0.018 ± 0.016; 2^10–2^12: +0.03 ± 0.03; 2^8–2^10: +0.03 ± 0.06; 2^6–2^8: −0.23 ± 0.11; 2^4–2^6: −0.07 ± 0.22 | No trend (one bin at 2σ) |
| Planted hidden constraint (expected 0.857) | 4s = 0.860 ± 0.009 at t ~ 2^12–2^14; 0.867, 0.816 at 2^10–2^12 | A constant-rate constraint is caught at once; {101,100} has none at large t |
| Hole profile, m = 90, depths 30–130 | C(t)/t = 0.08 (t = 1), 0.36 (4), 0.65 (16), 0.83 (64), 0.91 (256), 0.94 (512); Z median 2.81 | Same effect evolve saw (2.43) |
| Z median by depth window (correlated depths) | 1.88 [30,60), 2.54 [60,90), 2.33 [90,105), 4.12 [105,130) | Last window: 9 depths, not significant; evolve's slope 0.6636 < 2/3 to L = 150 also shows no growth |
| Preimage class 2 mod 9 (101) among survivors, m = 90 / m = 72 runs | 0/37 (t < 4); 0.53 ± 0.14 / 0.63 ± 0.17 (t in [4,16)); 0.89 / 0.90 ([16,64)); 0.97 ([256,1024)) | Carrier of the hole: small survivors lack 101-preimages |
| The same in other languages (resbias.txt) | {100,110}: class 4 mod 9 at 1.40 ± 0.35 and 1.33 ± 0.21 (excess language); {001,010}: 1.34 ± 0.20 (excess); {010,100}: 1.29 ± 0.19 (excess); {001,100}: 0.68 ± 0.30 (hole) | The sign of the class bias matches the sign of the hole in all 5 cases |
| x mod 27, run lengths, x/3^a, n mod 3 | x mod 27 = 20 after 101 and 11 after 100, so it only encodes the last block; the other features give 0.250 in the bulk; n mod 3 at t < 4: 0.54/0.32/0.14 (n = 37) | No feature beyond the preimage classes |
| 28 two-block languages (Z median, depths 45–102) | 9 holes (Z ≥ 2, up to 5.55 for {000,010}); {101,100} = 2.33, 8th; 8 excesses (Z ≤ 0.7, down to 0.28 for {100,110}); {010,101} contains the 1–2 cycle (Z = 0) | Generic, either sign; {100,110} has the same growth factors as {100,101} but the opposite effect |
| Hash-random languages (8 seeds) | Z median 0.46–1.17 (mean 0.81); 4s/1 = 0.96–1.12 at small t | No hole without arithmetic structure: the estimator is clean |
| {101,1000}; {110,101} | Z 0.79 (C(4)/4 = 1.04); Z 1.13 (C(4)/4 = 1.01) | No hole (consistent with evolve's 0.52 for {101,1000}) |
| 3x+c, {101,100} | Z 2.33 (c = 1), 1.24 (7), 0.59 (11), 0.69 (13), 1.20 (17), 1.08 (19), 0.87 (23), 1.72 (29), 0.71 (31); c = 5, 25, 35: real cycle (100)^∞; c = 37: real cycle (101100)^∞ (Z = 0) | 3x+c residues are c·(3x+1 residues) mod 2^k [proved: n ↦ n/c conjugates T_c to T on Z_2], so c probes small positive rationals with denominator c |
| Test (a) (T avoiding {1,4,7,13} mod 16), m = 46, depths 30–70 | Z median 3.65; C(16)/16 = 0.39 | Also a hole, of the same kind |
| YAH 4.14 (T avoiding {5,7} mod 8), m = 40 | Z = 0 | The trivial cycle 1 → 2 avoids {5,7} mod 8, so the statistic is dominated by atoms (it needs the cycle removed; not done) |

## What it would take
- **To matter for pointwise questions**, the deficit would have to persist at large scale: 4s = 1 − ε at every t would shift the
  slope of log2 M_L by about 0.16ε. The data bound ε to ≲ 0.005–0.01 (1–2σ) at t ~ 2^13–2^17 and ≲ 0.002 at t ≥ 2^21 (forced blocks j ≤ 4 at bit length 90). The scale-only structure
  makes the hole stationary once about 5 forced blocks exist (k ≳ 60), so the offset stays a constant factor.
- **To finish the explanation**, one would need the joint law of (n mod 3^s, t) for the smallest survivors.
  - The backward recursion is an identity [proved]. n survives k+3 steps iff T^3(n) survives k steps and is of the right class.
    It gives ρ_{k+3}(t) = ½ρ_k^{(2 mod 9)}(4.5t) + ½ρ_k^{(2 mod 3)}(1.5t), where ρ^{(class)} is the class density relative to
    uniform.
  - With uniform classes, a stationary profile 1 − g(t) needs g(t) = (g(4.5t) + g(1.5t))/2. Among solutions of the form t^λ
    with Re λ ≤ 0, only constants solve it, and g(∞) = 0 then gives g = 0 [proved, for this class of solutions only].
  - So the hole is equivalent to the class bias, but the class bias itself is unexplained. I found no formula or heuristic that
    predicts the constant or its sign per language or per c. This is the open part.
- Not done for lack of budget: YAH 4.14 with the trivial cycle removed; m ≥ 96 for depths beyond 140.

## Sources
- Internal, all opened:
  - ai/BRIEF.md; ai/AI_ROUND.md;
  - ai/evolve.md Part B, and evolve/dfs2.c, run_dfs.py, count_words.py, partb_analyze.py, residue_uniformity.txt,
    hole_vs_c.txt, b135/b144/b150.json, hole_*.txt;
  - ai/wild.md §5 (parity = history bit ⊕ high-part bit).
- Terras's theorem (the first m parities of n mod 2^m are a bijection) and the 2-adic conjugacy n ↦ n/c between 3x+c and 3x+1
  [mem; both re-verified numerically here through the brute-force match].
