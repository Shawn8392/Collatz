import Collatz.TwoClimbs

/-!
# Cycles of `T`, local minima, and Lemmas 4, 5, 8 and 9

A `Cycle` is a periodic `T`-orbit through a positive `start` that never meets `1`
(so it is not the trivial cycle `1 → 2 → 1`). `numMinima` counts its local minima: odd members
whose predecessor is even. The statements follow `notes/proof_cycles.md`, §2–§5.

The lemmas about cycles are proved in `CycleLeast`, `CycleBlocks`, `CycleSums` and `CycleLambda`.
-/

namespace Collatz

/-- Input (B), Barina 2025: every `0 < n < 2^71` reaches 1. -/
def BarinaVerified : Prop := ∀ n, 0 < n → n < 2 ^ 71 → ∃ i, T^[i] n = 1

/-- Input (L), Laurent 2008, Cor. 2 with `m = 10` (`C2 = 25.2`), for `α1 = 2`, `α2 = 3`, `D = 1`,
`log A1 = 1`, `log A2 = log 3`: `log |b2 log 3 - b1 log 2| ≥ -25.2 log 3 (max (log b' + 0.38) 10)^2`,
`b' = b1 / log 3 + b2`. Laurent's general form is
`log |Λ| ≥ -25.2 D^4 (max {log b' + 0.38, 10/D, 1})^2 log A1 log A2`. -/
def LaurentBound : Prop :=
  ∀ b1 b2 : ℕ, 0 < b1 → 0 < b2 →
    -25.2 * Real.log 3 * (max (Real.log ((b1 : ℝ) / Real.log 3 + b2) + 0.38) 10) ^ 2 ≤
      Real.log |(b2 : ℝ) * Real.log 3 - b1 * Real.log 2|

/-- A periodic orbit of `T` through `start` that never meets `1`. -/
structure Cycle where
  start : ℕ
  period : ℕ
  period_pos : 0 < period
  periodic : T^[period] start = start
  start_pos : 0 < start
  avoids_one : ∀ i, T^[i] start ≠ 1

namespace Cycle

variable (c : Cycle)

/-- The `i`-th member `T^[i] start`. -/
def mem (i : ℕ) : ℕ := T^[i] c.start

/-- `K`: odd members in one period. -/
def K : ℕ := ((Finset.range c.period).filter (fun i => c.mem i % 2 = 1)).card

/-- `L`: even members in one period. -/
def L : ℕ := ((Finset.range c.period).filter (fun i => c.mem i % 2 = 0)).card

/-- Local minima: odd members whose predecessor is even. -/
def numMinima : ℕ :=
  ((Finset.range c.period).filter
    (fun i => c.mem i % 2 = 1 ∧ c.mem (i + c.period - 1) % 2 = 0)).card

/-- The smallest member `n₀`. -/
def least : ℕ :=
  (Finset.range c.period).inf' ⟨0, Finset.mem_range.mpr c.period_pos⟩ c.mem

/-- `Λ = (K + L) ln 2 - K ln 3`. -/
noncomputable def Λ : ℝ := ((c.K + c.L : ℕ) : ℝ) * Real.log 2 - (c.K : ℝ) * Real.log 3

theorem mem_add_period (i : ℕ) : c.mem (i + c.period) = c.mem i := by
  unfold mem
  rw [Function.iterate_add_apply, c.periodic]

theorem mem_pos (i : ℕ) : 0 < c.mem i := iterate_T_pos c.start_pos i

/-- Under (B) every member is at least `2^71`. -/
theorem two_pow_le_mem (hB : BarinaVerified) (i : ℕ) : 2 ^ 71 ≤ c.mem i := by
  by_contra h
  obtain ⟨j, hj⟩ := hB (c.mem i) (c.mem_pos i) (not_le.mp h)
  apply c.avoids_one (j + i)
  unfold mem at hj
  rwa [Function.iterate_add_apply]

theorem K_add_L : c.K + c.L = c.period := by
  have h := Finset.card_filter_add_card_filter_not (s := Finset.range c.period)
    (fun i => c.mem i % 2 = 1)
  rw [Finset.card_range] at h
  have e : (Finset.range c.period).filter (fun i => c.mem i % 2 = 0) =
      (Finset.range c.period).filter (fun i => ¬ c.mem i % 2 = 1) :=
    Finset.filter_congr (fun i _ => by omega)
  unfold K L
  rw [e]
  exact h

/-- The local minima `n_0, n_1, …` in cyclic order, starting at the smallest member. -/
def minimum (j : ℕ) : ℕ := nextMin^[j] c.least

end Cycle

end Collatz
