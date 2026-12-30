import Collatz.TwoClimbs

/-!
# Cycles of `T`, local minima, and Lemmas 4, 5, 8 and 9

A `Cycle` is a periodic `T`-orbit through a positive `start` that never meets `1`
(so it is not the trivial cycle `1 → 2 → 1`). `numMinima` counts its local minima: odd members
whose predecessor is even. The statements follow `notes/proof_cycles.md`, §2–§5.

Status: draft, not yet compiled. Every `sorry` is a lemma proved on paper in the notes.
-/

namespace Collatz

/-- Input (B), Barina 2025: every `0 < n < 2^71` reaches 1. -/
def BarinaVerified : Prop := ∀ n, 0 < n → n < 2 ^ 71 → ∃ i, T^[i] n = 1

/-- Input (L), Laurent 2008, Cor. 2 with `(m, C2) = (10, 25.2)`, for `α1 = 2`, `α2 = 3`:
`log |b2 log 3 - b1 log 2| > -25.2 log 3 (max (log b' + 0.38) 10)^2`, `b' = b1 / log 3 + b2`. -/
def LaurentBound : Prop :=
  ∀ b1 b2 : ℕ, 0 < b1 → 0 < b2 →
    -25.2 * Real.log 3 * (max (Real.log ((b1 : ℝ) / Real.log 3 + b2) + 0.38) 10) ^ 2 <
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

/-- §2: the smallest member is a local minimum. -/
theorem least_is_minimum : ∃ i < c.period, c.mem i = c.least ∧
    c.mem i % 2 = 1 ∧ c.mem (i + c.period - 1) % 2 = 0 := by
  sorry -- an even member `y` has `T y < y`; an odd predecessor `y` gives `T y > y`

/-- Lemma 4: the cycle equation. -/
theorem Λ_eq : c.Λ = ∑ i ∈ (Finset.range c.period).filter (fun i => c.mem i % 2 = 1),
    Real.log (1 + 1 / (3 * (c.mem i : ℝ))) := by
  sorry -- the product of `T y / y` around the cycle is 1

/-- Lemma 4: `0 < Λ`. -/
theorem Λ_pos : 0 < c.Λ := by
  sorry -- each term of `Λ_eq` is positive and the sum is nonempty

/-- Lemma 4: `Λ < m / n₀`. -/
theorem Λ_lt : c.Λ < c.numMinima / (c.least : ℝ) := by
  sorry -- group the odd members by block; block `j` contributes less than `1 / n_j`

/-- Lemma 4(b): for `m ≤ 129`, `K + L = ⌈K δ⌉` (the cycle sits just above a multiple of `δ`). -/
theorem K_add_L_eq_ceil (hB : BarinaVerified) (hm : c.numMinima ≤ 129) :
    ((c.K + c.L : ℕ) : ℤ) = ⌈(c.K : ℝ) * δ⌉ := by
  sorry -- `0 < Λ / ln 2 = (K + L) - K δ < 129 / 2^71 < 1`

/-- Lemma 5(i): `K < 10^32` for `m ≤ 129`, from (L) (the notes give `K < 10^30` for `m ≤ 122` and `K < 10^31` for `m ≤ 127`). -/
theorem K_lt (hB : BarinaVerified) (hL : LaurentBound) (hm : c.numMinima ≤ 129) :
    c.K < 10 ^ 32 := by
  sorry -- `K < f(K)` fails for `K ≥ 10^32`, see the notes, Lemma 5

/-- The local minima `n_0, n_1, …` in cyclic order, starting at the smallest member. -/
def minimum (j : ℕ) : ℕ := nextMin^[j] c.least

/-- §2: the blocks starting at `n_0, …, n_{m-1}` tile one period, so `n_m = n_0` and
`K` is the sum of the climbs. -/
theorem minimum_period : c.minimum c.numMinima = c.least := by
  sorry

theorem K_eq_sum_climb : c.K = ∑ j ∈ Finset.range c.numMinima, climb (c.minimum j) := by
  sorry

theorem minimum_is_mem (j : ℕ) : ∃ i, c.mem i = c.minimum j := by
  sorry -- `iterate_block`: `n_{j+1} = T^[k_j + l_j] n_j`

/-- Lemma 6 (two climbs): for any integer `N ≥ x(n_j)`,
`x(n_{j+2}) < x(n_j) + (δ - 1) M(N) - 2 + 2ε`. -/
theorem two_climbs (hB : BarinaVerified) (j N : ℕ) (hN : x (c.minimum j) ≤ N) :
    x (c.minimum (j + 2)) < x (c.minimum j) + (δ - 1) * (M N : ℝ) - 2 + 2 * ε := by
  sorry -- `x_nextMin_lt` twice, `one_le_fall` twice, `climb_add_le_M` (`n_j < 2^N`)

/-- Lemma 8 (chain). `g 0 ≥ x(n_0)`, and each `g (j+1)` is at least one of the two bounds
(one step by Lemma 3, or two steps by Lemma 6 at a table point `Npt (j-1) ≥ g (j-1)`).
Then `x(n_j) ≤ g j` for all `j`, and `K < Σ_{j<m} g j`. -/
theorem chain (hB : BarinaVerified) (hm : 2 ≤ c.numMinima) (g : ℕ → ℝ) (Npt : ℕ → ℕ)
    (h0 : x c.least ≤ g 0) (hN : ∀ j, g j ≤ Npt j)
    (h1 : ∀ j, δ * g j - 1 + ε ≤ g (j + 1) ∨
      (1 ≤ j ∧ g (j - 1) + (δ - 1) * (M (Npt (j - 1)) : ℝ) - 2 + 2 * ε ≤ g (j + 1))) :
    (∀ j, x (c.minimum j) ≤ g j) ∧
      (c.K : ℝ) < ∑ j ∈ Finset.range c.numMinima, g j := by
  sorry -- induction on `j` with `x_nextMin_lt'` and `two_climbs`; then `climb_le_x`

/-- Lemma 9 (targets): with `g` as in `chain`, `t_J ≤ x(n_J)` for `J < m`, where
`t_J = (K - Σ_{j<J} g j) / (1 + δ + … + δ^(m-J-1))`. (The notes state `<`; `≤` is all we use.) -/
theorem target_le (hB : BarinaVerified) (g : ℕ → ℝ) (hg : ∀ j, x (c.minimum j) ≤ g j)
    (J : ℕ) (hJ : J < c.numMinima) :
    ((c.K : ℝ) - ∑ j ∈ Finset.range J, g j) / ∑ i ∈ Finset.range (c.numMinima - J), δ ^ i ≤
      x (c.minimum J) := by
  sorry -- `K_eq_sum_climb`, `climb_le_x`, and `x(n_{J+i}) < δ^i x(n_J)`

/-- Lemma 9 (smallest member): if `t J ≤ x(n_J)` for `J ∈ [1, m)`, `A ⊆ [1, m)` contains every
`J` with `t J < 1`, and `E = Σ_{J ∉ A} 1 / (2^⌊t J⌋ - 1) < Λ`, then
`n_0 < (1 + |A|) / (Λ - E)`. The checker uses `A = {J : t J < 72}`. -/
theorem least_lt (hB : BarinaVerified) (t : ℕ → ℝ)
    (ht : ∀ J, 1 ≤ J → J < c.numMinima → t J ≤ x (c.minimum J))
    (A : Finset ℕ) (hA : A ⊆ Finset.Ico 1 c.numMinima)
    (hA' : ∀ J ∈ Finset.Ico 1 c.numMinima, J ∉ A → 1 ≤ t J)
    (hE : ∑ J ∈ Finset.Ico 1 c.numMinima \ A, 1 / ((2 : ℝ) ^ ⌊t J⌋₊ - 1) < c.Λ) :
    (c.least : ℝ) < (1 + A.card) /
      (c.Λ - ∑ J ∈ Finset.Ico 1 c.numMinima \ A, 1 / ((2 : ℝ) ^ ⌊t J⌋₊ - 1)) := by
  sorry -- Lemma 4 with `1/n_J ≤ 1/n_0` on `A` and `1/n_J < 1/(2^⌊t_J⌋ - 1)` off `A`

end Cycle

end Collatz
