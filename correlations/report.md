# Collatz stopping times: a battery of correlation tests against the random-walk model

**Run.** `python3 correlations.py 100000000` (all sections). N = 10^8, took 191 s, peak memory 5.6 GB, needs numpy ≥ 2.0. The raw output is in `run_N100000000.txt`. Unless stated otherwise, numbers come from the window [5·10^7, 10^8), using odd n except in H4, H5, H9 and E2. σ(n) is the number of C-steps (n/2 or 3n+1) needed to reach 1. "Size-adjusted" means the residual of σ after regressing it on ln n inside the window. I also ran N = 10^6 and 10^7 during development. They gave the same verdicts, except where noted under H7 and E2.

**Model, stated before measuring.** Each T-step (n/2 or (3n+1)/2) is odd with probability ½, independently of the others. So ln x follows a random walk with drift MU = ½ ln(3/4) = −0.1438 and step variance (ln 3/2)² = 0.3017. One exact input is also used: the Terras bijection, which says the first k parities of n correspond one-to-one with n mod 2^k. Every prediction follows from these, either as a closed form or by simulating the same walk from the same starting values.

**How results are reported.** All intervals are 95%. Each one is the larger of the classical interval and a batch interval from 50 contiguous blocks of n. The noise floor is the same statistic after 3 shuffles, or the nearest equivalent where nothing can be shuffled (see the script's docstring).

## Summary

| Test | Prediction | Measured (95% CI) | Noise floor | Verdict |
|---|---|---|---|---|
| H1 trailing ones t(n) | +6.23 C-steps per one | +6.23 ± 0.07 | 0.02 | real but explained by an exact 2-adic fact (size = model) |
| H2 binary weight | +1.52 C/bit; 0 after controlling early odd steps | +1.52 ± 0.14; partial +0.02 ± 0.02 (low bits), −0.00 ± 0.16 (high bits) | 0.01 | real but explained by an exact 2-adic fact |
| H3 n mod 3, mod 9 | all class means equal | spread 0.05 / 0.08 C-steps; χ² 0.0 (2 df) / 0.2 (8 df) | 0.06 / 0.22 | no effect |
| H4 σ(n) = σ(n+1) | 0.065 if the two values were independent; every equality is a class merge | 0.517; all 25.8 M equalities are merges | unrelated pairs 0.048 | real but explained by an exact 2-adic fact |
| H5a slope of the mean vs ln n | 10.43 C-steps | 10.31 ± 0.24 | 0.02 | matches the random-walk model |
| H5b slope of the variance vs ln n | 269.7 C-steps² | 253 ± 14 (6 % low) | 8.8 | matches the random-walk model (borderline) |
| H6 Benford's law (leading digits) | model frequencies (≤ 0.99 pt from Benford) | largest gap to model 0.06 pt (CI ± 0.19) | 0.01 pt | matches the random-walk model |
| H7 parity memory (late steps) | P(odd) = ½; lag-1, lag-2 differences 0 | 0.5008 ± 0.0029; +0.0007 ± 0.0058; +0.0021 ± 0.0058 | 0.0001 | matches the random-walk model |
| H8 max excursion vs σ | r = 0.331 (simulated) | r = 0.349 ± 0.002 | 0.0004 | deviates from the model (unexplained), small |
| H9 variance explained by n mod 2^k | 38.79 C-steps² per bit | 38.66 ± 1.07; R²(20) = 0.171 (pred. 0.172) | R² 0.021 | real but explained by an exact 2-adic fact (size = model) |
| E1 skewness / excess kurtosis | 1.01 / 1.68 | 0.66 ± 0.02 / 0.58 ± 0.06 | 0.001 | deviates from the model (unexplained) |
| E2 Cov(σ(n), σ(n+d)) | (v2(d) − 1) × 38.8 | d=1: 1844 ± 16 (pred. −38.8); d=2^20: 740 ± 19 (737); d=999,999: −42 ± 8 (−38.8) | 1.1 | real but explained by an exact 2-adic fact (see the 2^k+1 note) |
| Cross-ref: Ω(n), number of prime factors (`prime_factors.py`, earlier run, not repeated) | no effect (by the Chinese remainder theorem, odd factors are unrelated to n mod 2^k) | no link found | shuffled | no effect |

## What each result means

**H1.** An odd n with t trailing ones makes exactly t odd T-steps and then an even one; I checked this on 2,000 random n. The measured cost per trailing one equals the model's prediction to 0.1 %: 6.23 C-steps, or 3.82 T-steps. This is the positive control, and it passes.

**H2.** Numbers with more 1-bits do take longer, by +1.52 C-steps per bit. That is exactly 12.457 (the model's cost of one extra early odd step) times the arithmetic slope of "odd steps among the first 27" on popcount. Once the odd-step count is in the regression, popcount adds nothing (+0.02 ± 0.02 and −0.00 ± 0.16). The odd-step coefficient itself comes out at 12.40 ± 0.17, against 12.457 predicted. So binary weight matters only through the parity vector.

**H3.** Every class mean is within noise of every other, and the spread between classes is below the shuffled spread. n mod 9 carries no information about stopping time, as the Chinese remainder theorem argument predicts.

**H4.** Neighbours have equal σ 52 % of the time, against 6.5 % if their values were independent. Every one of the 25.8 M equalities was checked: in each case the two trajectories meet in lockstep with equal odd counts, so the whole residue class mod 2^j\* merges. Classes mod 2^20 account for 78 % of the equalities. The merge step j\* has median 6, 90th percentile 49 and maximum 268. The draft's side prediction, that pairs not merged by step 20 sit at chance, is wrong: they are equal 19.2 % of the time, against 4.8 % for unrelated pairs. Neighbours stay arithmetically close and keep merging later. This is still the same exact mechanism.

**H5.** The mean slope matches the model: 10.31 ± 0.24 measured, 10.43 predicted. The variance slope is 6 % below the model: 253 ± 14 in C-steps (95 ± 5 in T-steps, against 101.4). That is just outside the CI around the asymptotic value, and just inside once the simulated model's own ±4 is added. In every dyadic window the variance is 10–14 % below the simulated model. The ratio creeps toward 1 as n grows, from 0.86 at 2^13 to 0.90 at 2^25. At this precision I cannot tell whether the remaining gap in the slope is real, so treat it as borderline rather than as a deviation.

**H6.** Because log10 3 ≈ ½, the second Fourier mode of log10 x mod 1 shrinks only by a factor 0.990 per step. Starting values confined to [N/2, N) therefore leave a visible transient: the model itself predicts that leading digit 1 appears 31.09 % of the time, not Benford's 30.10 %. The data reproduce this, at 31.03 ± 0.19 %. The largest gap between data and model over all nine digits is 0.06 points. Both agree, and both differ from Benford in the same way.

**H7.** Over the first 15 steps the parities are exactly fair (0.50000 ± 0.00026), which the Terras bijection guarantees by arithmetic. Beyond that range (k ≥ 30) the parities still look like fair, memoryless coins:

- Late steps: P(odd) = 0.5008 ± 0.0029.
- Each distinct late value counted once: P(odd) = 0.50009 ± 0.00045 and lag-1 −0.0009 ± 0.0009.
- The variance of the odd count over 16 late steps is 0.989 ± 0.016 of the binomial value, against 0.997 for the model.

One caution: 38 M late visits fall on only 4.8 M distinct values, because trajectories share their later stretches. At N = 10^6, a CI that ignored this sharing made noise look like a deviation (P(odd) = 0.4948). The shared-value CI fixes that.

**H8.** The size of the excursions is exactly as the model predicts: mean ln(max/n) is 1.921 in both, and the standard deviation is 0.993 against 0.991. Their correlation with σ, however, is about 5 % stronger than the model's: 0.349 against 0.331. One plausible but untested reading is that σ has less variance coming from the late part of the trajectory (H5b, E1), so the excursion, which is decided early, explains more of it.

**H9.** Each binary digit of n explains 38.66 ± 1.07 C-steps² of variance, against 38.79 predicted. For k up to 20, R² grows linearly with the expected slope, reaching 0.171 against 0.172 predicted. This is the Terras bijection combined with the model's step costs, and it holds to within 1 %.

**E1.** The real distribution of stopping times is far less skewed than a first-passage time of the walk. Skewness is 0.66 against 1.01, and excess kurtosis 0.58 against 1.68. Its upper tail is thinner: the 99.9 % point is 4.09 standard deviations against 4.61. Across dyadic windows from 2^12 to 2^25, the gap in skewness shrinks from 1.01 to 0.35. That shrinkage is close to (ln n)^(−3/2), which is what a fixed difference in the third cumulant would produce, for example from how trajectories end. For the time to first fall below 10^4 the gap is smaller but not zero: skewness 1.25 ± 0.04 against 1.40. I have not identified the mechanism.

**E2.** Pairs that share their first v2(d) parities behave as the model predicts once d is large: at d = 2^16, 3·2^16 and 2^20 the measured covariance is 573, 566 and 740, against 582, 582 and 737. An unrelated odd d (999,999) also matches: −42 ± 8 against −38.8. For d ≤ 1,024 the covariance is far above the model (1844 at d = 1), because of the exact merges seen in H4, and this excess fades as d grows.

Odd shifts of the form d = 2^k+1 carry an excess: +75 for k = 16 and +145 for k = 20. Part of it comes from an exact coincidence. For even n, one T-step takes n+d to 3m+2, where m = n/2 + 2^(k−1); 3m+2 then merges with m whenever m ≡ 2 mod 4. So on about 1/8 of all n, σ(n+d) inherits the parity overlap between n/2 and m. This route alone gives roughly (k−2)·38.8/8: 68 for k = 16 and 87 for k = 20. That covers k = 16 but not all of k = 20.

## Limits

These are statistics over n < 10^8, all of which were already known to reach 1. Nothing here proves or disproves anything about the conjecture. "Matches" means no deviation at this precision, not that the model is true. The batch CIs absorb dependence between nearby n, but not the dependence created by the later stretches of trajectory that nearly all paths share (there is one Collatz tree). Only H7 corrects for this. The CIs for H5, H8, E1 and E2, which depend on late steps, may therefore be too narrow, which is why H5b and H8 are called borderline or small. The predictions are asymptotic. Finite-size versions come from simulating the walk, and the walk does not know that real trajectories end exactly at 1 by halving down from a power of 2. E1 suggests this ending matters for the shape of the distribution. H2 uses one arithmetic input computed from n alone, the slope of the odd-step count on popcount. About 20 statistics were tested, so a single marginal 95 % miss is expected by chance. That applies to H5b and H8, but not to E1, whose gap is far too large.
