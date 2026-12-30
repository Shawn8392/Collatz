# Lean 4: no Collatz cycle with at most 129 local minima

A Lean 4 + Mathlib proof of the theorem of `../notes/proof_cycles.md`:

> Assume (B), (L) and (C) below. Then every cycle of the shortcut map `T` other than `1 → 2 → 1`
> has at least 130 local minima.

The main theorem is `Collatz.main` in `Collatz/Main.lean`; `Collatz.no_small_cycle` restates it as
"no `m`-cycle with `m ≤ 129`". There is no `sorry` and no `axiom` in the project.

## The statement and what it rests on

```lean
theorem main (hB : BarinaVerified) (hL : LaurentBound) (hC : TableCorrect)
    (hC3 : Table3Correct) (c : Cycle) : 130 ≤ c.numMinima
```

* `Cycle` (`Collatz/Cycle.lean`): `T^[period] start = start`, `0 < period`, `0 < start`, and the
  orbit never meets 1. `numMinima` counts the odd members whose predecessor is even, over that period.
  (Over a multiple of the least period it counts more, so the bound holds for the least period too.)
* The three inputs are hypotheses of `main`, not axioms:
  * (B) `BarinaVerified`: every `0 < n < 2^71` reaches 1. Published computation: D. Bařina,
    J. Supercomputing 2025 (verified below `2075 · 2^60 ≈ 2^71.02`).
  * (L) `LaurentBound`: Laurent, Acta Arith. 133 (2008), Corollary 2 with `m = 10`, `C2 = 25.2`,
    specialised to `α1 = 2`, `α2 = 3` (`D = 1`, `log A1 = 1`, `log A2 = log 3`), stated with `≥` as
    in the source.
  * (C) `TableCorrect`, `Table3Correct`: each of the 1,390 points of `table` bounds `M N` (largest
    `k(n) + k(N(n))` over odd `n < 2^N`) and each of the 461 points of `table3` bounds `M3 N`. These
    are this project's own computations (each value reproduced by two independently written programs),
    not published results.
* Trust: the finite check (Lemma 10's enumeration for every `m ≤ 129`, and a few constants) is run
  with `native_decide`, so the proof trusts the Lean compiler and the compiled `CheckCore` code in
  addition to the kernel. `#print axioms Collatz.no_small_cycle` lists `propext`,
  `Classical.choice`, `Quot.sound`, and 234 axioms that `native_decide` adds, one per evaluation
  (`…._native.native_decide.ax_1_1`): the 229 parts in `Run/` and five constant checks (`consts_check`,
  `dlo_check`, `consts2`, `dN_eq`, `ln2N_eq`). There is no `sorryAx`.

## Build

```
elan toolchain install leanprover/lean4:v4.38.0-rc2
lake exe cache get        # Mathlib's prebuilt files
lake build                # the proof; the Run library (229 native_decide files) dominates
```

The `Run` library splits the check into 229 files (`Run/M<m>P<r>.lean`, one part of the candidate range
of one `m`), so `lake` runs them in parallel. On 4 cores, after Mathlib's cache, the `Run` library
took 1 hour 27 minutes (5.8 CPU hours: `m ≤ 117` 10 minutes, `m = 128` 1.3 hours, `m = 129` 2.0 hours, with
its 8 heaviest parts about 14 minutes each). The rest of the proof builds in about 1.5 minutes.

`lake exe ccheck conds` checks the Lemma 5 conditions for `m = 1..129`, and `lake exe ccheck m parts r`
runs one part of the check outside the proof (same code).

## Files

| File | Content |
|---|---|
| `Collatz/Basic.lean`, `Block.lean` | `T`, climbs, falls, `nextMin`, `x = log2(n+1)`, `δ`, `ε`; Lemmas 1–3 |
| `Collatz/TwoClimbs.lean`, `ThreeClimbs.lean` | `M`, `M3` (brute-force definitions) and Lemma 6/6′ integer cores |
| `Collatz/Table.lean`, `Table3.lean` | the table points of input (C) |
| `Collatz/Cycle.lean` | inputs (B) and (L); `Cycle`, `K`, `L`, `numMinima`, `least`, `Λ`, `minimum` |
| `Collatz/CycleLeast.lean`, `CycleBlocks.lean`, `CycleSums.lean` | the least member is a local minimum; blocks tile a period; `K = Σ climbs` |
| `Collatz/CycleLambda.lean` | Lemma 4: `Λ = Σ log(1 + 1/(3y))` over odd members, `0 < Λ < Σ_j 1/n_j` |
| `Collatz/Delta.lean` | certified bounds for `log 2`, `log(3/2)` and `δ = log2 3` (width `2^-300`) |
| `CheckCore/Check.lean`, `Tables.lean` | the checker (core Lean only, compiled): chain, targets, rounds, Lemma 5 ceiling, Lemma 10 scan |
| `Collatz/GoSound.lean` | soundness of the chain (Lemmas 6, 6′, 8) |
| `Collatz/RoundSound.lean` | soundness of targets, the smallest-member bound and the rounds (Lemma 9) |
| `Collatz/EnumSound.lean` | soundness of the candidate scan on the convergent lattice (Lemma 10) |
| `Collatz/LemmaFive.lean` | Lemma 5: `K < Q(m)` from (L), then `K < U(m)` |
| `Collatz/Bridge.lean` | input (C); from a `Cycle` to the checker's data |
| `Run/*.lean` | the `native_decide` runs; `Run/All.lean` collects them |
| `Collatz/Main.lean` | `main`, `no_small_cycle` |

`M = Mres` (Lemma 7, the residue method behind the tables) is checked by evaluation for `N ≤ 12` only.
Proving input (C) in Lean would need Lemma 7, its three-climb version, and certified evaluations up to
`N = 8,354,550`, far beyond what `native_decide` can do here.
