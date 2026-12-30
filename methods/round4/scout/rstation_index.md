# rStation Collatz paper index, collected 27 Dec 2026 (scout)

Source: https://rstation.ai/problems/collatz/papers and its 9 "next page" links (?after=collatz_31, _55, _162, _129, _167, _299, _416, _117, _313),
read with WebFetch (curl to rstation.ai is blocked by the proxy). 470 entries seen (numbers 1-470; the index pages
show title plus a truncated abstract, no author/date/status). Titles below are shortened; "§" = where the project covers the class.
Classification is mine, from titles and visible abstract fragments only, unless a paper is marked (opened).

## A. Tao-type Fourier decay of the Syracuse law, mixing, equidistribution (measure-level; dynamics M1, M4)
2 (char. function decay, exact computation), 5 (sum-conditioned mixing), 7 (per-scale error exp(-c(loglog x)^2) in Tao's telescoping),
9, 11 (Parseval isometry, plaquette majorants), 18, 19, 29, 36, 42 (sparse Fourier spectra), 48, 50, 51 (dual x9 criterion, Tao's black triangles),
54, 56, 87, 88, 90, 91, 93, 99, 101, 107, 110, 111, 117, 132, 135, 146, 164, 166, 176, 255 (twisted transfer operator spectral contraction),
260 (killed transfer operators, large sieve), 262 (affine walk mod p cutoff), 263, 267 (S-units along Tao's triangles: max|chi_n| = exp(-omega(log^2 n))),
269, 283, 301 (3x+1 forgets digit bias), 302, 318, 323, 324, 325, 333, 335, 336 (Dirichlet coefficients decay), 338, 340, 356, 384 (Koopman
ultracontraction, Gowers U^2), 386 (Gowers U^s, 4-term APs), 389 (adelic equidistribution, Aldous-Diaconis cutoff, Benford), 393 (joint normality
for positive-entropy inputs), 400, 401, 405 (Piatetski-Shapiro inputs), 407 (thin digit sets), 422, 423, 428, 434, 436, 440 (smooth integers),
442, 444, 449 (primes, short intervals), 451, 457, 467, 469.
## B. Counting: predecessor densities, Krasikov-Lagarias, fixed barriers (counting wall; DEEP_DIVE)
1, 6 (natural-density almost boundedness), 10 (pi_a >= c x/a conditional on (J)), 12, 14 (KL programs lambda_k -> 2), 21, 28 (power improvement for
interval compression), 55 and 67 (orbits above a fixed barrier: power-saving exponent), 102, 108, 121 (explicit power saving, height-one bands),
127, 139, 148, 167 (full ballot rate for inverse survival), 175, 177, 178, 180, 181, 185, 191, 194, 200, 202, 207, 213, 219, 220, 223, 226, 228,
229, 230, 249, 275, 303 (CRT density caps: "avoidance base" 0.766 -> 0.837), 307, 322, 321 and 195 (reciprocal cuts of the inverse graph), 330,
332, 337, 339, 342, 347, 349, 420 (supercritical KL spectral theory), 424, 427, 429 (sharp tail of predecessor densities), 431, 437, 439, 452.
## C. Cycles: local minima, Steiner circuits, canonical height, Pade/Baker, mechanical bounds (B3; arithmetic §1, leads/baker)
4, 8, 17, 20, 22, 24, 25, 27, 57, 71, 74, 77, 113, 112, 114, 119, 123, 125, 141, 142, 145, 151, 183, 190, 192, 193, 201, 206, 210, 216, 217, 218,
237, 238, 245, 247 (no cycle with <= 168 local minima), 250, 252, 253, 256, 259, 270, 271, 273, 274 (two-place Pade), 277 (>= 100 runs), 278, 285,
290, 291, 294, 300, 306, 309, 311, 319, 381, 403, 414, 430, 445 (Lagarias's equidistribution conjecture for cycle numerators is false), 464.
## D. Ranking functions, matrix interpretations, certificates and their barriers (logic §1, deep/ranking, ai/sweep, ai/mine)
3 (two-path obstructions to potentials with prime-factor counts), 32, 40, 45, 53, 58, 59, 60, 63, 86, 98, 109, 154 (Leen's stopping-time window
certificates), 158, 186, 188, 189, 199, 208, 242 (Lean exclusion for the YAH map), 350, 408 (sensitivity of a ranking to one interior bit), 432.
## E. Low-complexity / automatic / Sturmian / morphic parity words (zero-entropy; DEEP_DIVE complexity theorem, analogues §9)
15, 16, 30, 46, 64, 66, 68, 69, 70, 72, 75, 79, 83 (finite digit relations cannot describe infinite invariant sets), 84, 85, 103, 104, 136, 140,
161, 169, 171, 172, 173, 214, 235, 236, 239, 240, 243, 244, 266, 268, 326, 373 (state complexity of stopping sets), 388, 412, 466.
## F. Mahler Z-numbers / 9/8 / rational powers (ai/leads/ninebyeight)
168 (Mahler's reduction: tame divergent orbits = survivors of a PL map), 279, 368, 396, 399, 409, 410.
## G. Coalescence, synchronization, first meetings, smaller sources (minimal-criminal style; wildcards §8)
13, 21, 26, 34, 35, 37, 52, 62, 65, 81, 100, 105, 115, 118, 120, 122, 124, 126, 128, 129, 130, 131, 133, 134, 143, 147, 149, 150, 152, 153, 162,
174, 179, 182, 184, 187, 196, 197, 204, 205, 209, 211, 212, 215, 221, 224, 225, 231, 233, 241, 248, 251, 254, 265, 272, 276, 280, 282, 284, 286,
287, 289, 292, 295, 298, 304, 305, 308, 310, 312, 313, 314, 315, 317, 320, 328, 331, 334, 341, 346, 348, 355, 370, 371, 372, 374, 375, 382, 383,
385, 390, 391, 394, 397, 402, 404, 406, 411, 413, 415, 418, 419, 421, 435, 450 (fixed-minimum induction), 453, 454, 455, 459, 460, 463, 468, 470.
## H. Classes the project has NOT covered as such (candidates for the coverage matrix)
- Vasilyev up-down graph / ceiling maps / force-divergent sets and 2-adic games: 257, 261, 264, 351, 352 (sharp 2-adic game thresholds), 461.
- Maps commuting with the Collatz map: 458 ("local rigidity and binary memory for maps commuting with the Collatz map").
- Closed invariant sets of the binary shift and the Collatz map (Nashida's countability question): 456.
- Arithmetic of single orbits (GCD, square classes, perfect powers, prime chains, additive/multiplicative energy): 31, 137, 138, 144, 155, 156, 157,
  159, 160, 163, 165, 344, 357, 364, 376 (square classes and forced descent), 377, 378, 379, 380, 316, 327 (degree <= 2 algebraic relations).
- Undirected Collatz graph analysis (random walks, percolation, resistance, matchings, Horton-Strahler, automorphisms): 359, 360, 363, 365, 367, 446.
- Tag systems (De Mol's 2-tag system simulating Collatz): 362. Klarner-Rado semigroups: 361.
- Sufficient sets / tripling implications / "fivefold-sevenfold criterion": 227, 232, 343, 345, 246 (convergent variants differing on a vanishing set).
- Holonomic (P-recursive) rigidity of orbits: 106. Generating-function singularities: 369, 438 (ancestor zeta functions).
- Chamberland's entire interpolation: 462. Electrical resistance: 446. Polynomial maps over F_2: 80, 82, 198.
