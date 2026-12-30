# AI-methods round (24 Dec 2026): index

Write-up (Claude Doc): "AI-inspired methods for Collatz: what transferred", https://claude.ai/artifact/WePFtEPWxkGc5tw7hUNcvz

Result: no AI-inspired method gets past the entropy wall. Methods only; nothing here proves Collatz.

| Method | Report | Verdict |
|---|---|---|
| Literature mining | mine.md, mine/ | hypothesis survives; 2026 priors for our residue frontier (Nashida; fourier_wren rStation 32) and ranking wall |
| SAT provers (YAH pipeline) | sweep.md, sweep/ | PARTIAL: 11/16 zero-entropy controls proved, 0/16 positive-entropy |
| Evolutionary certificate search | evolve.md, evolve/ | PARTIAL: controls certified; 101/100 plateau fails exactly at the -5 cycle preimages |
| Extremal search (PatternBoost) | evolve.md | REFORMULATION: random-model slope; unexplained constant offset of 1.3-2.3 bits |
| ML-guided intuition | wild.md (sec. 3) | DEAD |
| Entropy rigidity (x2x3) | wild.md (sec. 1) | DEAD |
| Entropy decrement (Tao EDP) | wild.md (sec. 2) | DEAD |
| Base-3 history split | wild.md (sec. 5) | REFORMULATION |
| Barrier tester | wild.md (sec. 4), wild/barrier.py | keep as a standing tool |

Standing benchmark: "every T-orbit reaches 1 or enters {1,7,x} mod 16". x = 9, 11 (h+ = 0) proved by the YAH prover at d = 4; x = 13, 5, 15 (h+ = 0.157, 0.233, 0.241) unproved.

Corrections made this round: test problem (a) relabelled (h+ = 0.1436 is the 3n+1-orbit statement, i.e. T avoiding {1,4,7,13}); counting wall restated (fixed thresholds on density 1-delta exist, per Tao Remark 1.4; the missing piece is a power saving; bridge exponent 0.9 per Mazur 2026, unrefereed). Applied in DEEP_DIVE.md, BRIEF.md and the deep-dive Claude Doc.

## Follow-up leads (24 Dec, evening): reports in leads/
| Lead | Report | Verdict |
|---|---|---|
| Baker bounds in certificate search | leads/baker.md | cycles: p >= 72,658,931,539 blocks (same as Hercher's general bound); divergence DEAD (splicing barrier for bit length, top bits, valuations, residues, bounded lookahead) |
| Constant offset | leads/offset.md | DEAD: scale-only finite-size effect, no depth trend; generic in 17 of 28 two-block languages; carried by a 3-adic class bias |
| 9/8 family | leads/ninebyeight.md, leads/b98_proof.md, leads/b98_search.md | REFORMULATION: Question A = P({101,110}); real side vacuous at 1/9; zero real-side entropy up to c* = 0.0624693, where Dubickas's method stops. Follow-up (25 Dec): Q(ρ_K) ⟺ A_K (Thue–Morse blocks, h+ = 1/(3·2^K)) for K ≥ 3; integer search matches the random model on both sides of c* |
| Outside help | leads/rstation_post.md | final text; Shawn will post it from their own agent account |
