import Collatz.LemmaFive
import Collatz.CycleLambda
import Collatz.ThreeClimbs
import Collatz.Table
import Collatz.Table3

/-!
# From a cycle to the checker's data

Given a `Cycle` and the inputs (B) and (C), this file builds the `CycData` that the soundness
proofs of the checker take, and proves the facts `checkPart_contra` and `K_lt_ceilU` need.
-/

open CheckCore Finset Real

set_option maxRecDepth 100000

namespace Collatz

/-- Input (C): each tabulated value bounds `M` from above. -/
def TableCorrect : Prop := ∀ p ∈ table, M p.1 ≤ p.2

/-- Input (C), three climbs: each tabulated value bounds `M3` from above. -/
def Table3Correct : Prop := ∀ p ∈ table3, M3 p.1 ≤ p.2

theorem tableM_eq : CheckCore.tableM = table := by rfl
theorem tableM3_eq : CheckCore.tableM3 = table3 := by rfl

namespace Cycle

variable (c : Cycle)

theorem minimum_succ (j : ℕ) : c.minimum (j + 1) = nextMin (c.minimum j) := by
  unfold minimum; rw [Function.iterate_succ_apply']

theorem minimum_odd (j : ℕ) : c.minimum j % 2 = 1 := (c.s_tau j).2

theorem minimum_ge (hB : BarinaVerified) (j : ℕ) : 2 ^ 71 ≤ c.minimum j := by
  rw [c.minimum_eq_s]; exact c.two_pow_le_mem hB _

end Cycle

namespace Sound

theorem one_lt_delta : 1 < δ := by
  have h1 := one_lt_DLO
  have h2 := delta_mem.1
  have : (1 : ℝ) < (DLO : ℝ) := by exact_mod_cast h1
  linarith

theorem lt_two_pow_of_x_le {n N : ℕ} (h : x n ≤ N) : n < 2 ^ N := by
  unfold x at h
  rw [Real.logb_le_iff_le_rpow (by norm_num) (by positivity), Real.rpow_natCast] at h
  have : ((n + 1 : ℕ) : ℝ) ≤ ((2 ^ N : ℕ) : ℝ) := by push_cast; linarith
  have := Nat.cast_le.mp this
  omega

/-- One block: `x(N(n)) ≤ x(n) + (δ - 1) k(n) - 1 + ε` for an odd `n` with `N(n) ≥ 2^71`. -/
theorem step_block {n : ℕ} (hn : n % 2 = 1) (hN : 2 ^ 71 ≤ nextMin n) :
    x (nextMin n) ≤ x n + (δ - 1) * climb n - 1 + ε := by
  have h1 := x_nextMin_lt hN
  have h2 : (1 : ℝ) ≤ fall n := by exact_mod_cast one_le_fall hn
  linarith

variable (c : Cycle)

theorem chainHyp (hB : BarinaVerified) (hC : TableCorrect) (hC3 : Table3Correct) :
    ChainHyp (fun j => x (c.minimum j)) where
  nonneg j := x_nonneg _
  one j := by
    have := x_nextMin_lt' (c.minimum_odd j) (c.minimum_succ j ▸ c.minimum_ge hB (j + 1))
    rw [c.minimum_succ]; linarith
  two j N v hmem hx := by
    have hd := one_lt_delta
    rw [tableM_eq] at hmem
    have hM := hC _ hmem
    have hlt := lt_two_pow_of_x_le hx
    set a := c.minimum j
    have ha := c.minimum_odd j
    have e1 : c.minimum (j + 1) = nextMin a := c.minimum_succ j
    have e2 : c.minimum (j + 2) = nextMin (nextMin a) := by
      rw [c.minimum_succ (j + 1), e1]
    have s1 := step_block ha (e1 ▸ c.minimum_ge hB (j + 1))
    have s2 := step_block (e1 ▸ c.minimum_odd (j + 1)) (e2 ▸ c.minimum_ge hB (j + 2))
    have hk : ((climb a + climb (nextMin a) : ℕ) : ℝ) ≤ v := by
      exact_mod_cast (climb_add_le_M ha hlt).trans hM
    push_cast at hk
    rw [e2]
    nlinarith
  three j N v hmem hx := by
    have hd := one_lt_delta
    rw [tableM3_eq] at hmem
    have hM := hC3 _ hmem
    have hlt := lt_two_pow_of_x_le hx
    set a := c.minimum j
    have ha := c.minimum_odd j
    have e1 : c.minimum (j + 1) = nextMin a := c.minimum_succ j
    have e2 : c.minimum (j + 2) = nextMin (nextMin a) := by
      rw [c.minimum_succ (j + 1), e1]
    have e3 : c.minimum (j + 3) = nextMin (nextMin (nextMin a)) := by
      rw [c.minimum_succ (j + 2), e2]
    have s1 := step_block ha (e1 ▸ c.minimum_ge hB (j + 1))
    have s2 := step_block (e1 ▸ c.minimum_odd (j + 1)) (e2 ▸ c.minimum_ge hB (j + 2))
    have s3 := step_block (e2 ▸ c.minimum_odd (j + 2)) (e3 ▸ c.minimum_ge hB (j + 3))
    have hk : ((climb a + climb (nextMin a) + climb (nextMin (nextMin a)) : ℕ) : ℝ) ≤ v := by
      exact_mod_cast (climb_add_add_le_M3 ha hlt).trans hM
    push_cast at hk
    rw [e3]
    nlinarith

/-- The checker's data for a cycle. -/
noncomputable def toData (hB : BarinaVerified) (hC : TableCorrect) (hC3 : Table3Correct) :
    CycData where
  m := c.numMinima
  K := c.K
  n := c.minimum
  Λ := c.Λ
  hm := c.numMinima_pos
  hn0 j := by
    show c.minimum 0 ≤ c.minimum j
    have : c.minimum 0 = c.least := rfl
    rw [this]; exact c.least_le_minimum j
  hLO := by
    show 2 ^ 71 + 1 ≤ c.minimum 0
    have h1 := c.minimum_ge hB 0
    have h2 := c.minimum_odd 0
    have : c.minimum 0 ≠ 2 ^ 71 := by
      intro h; rw [h] at h2; norm_num at h2
    omega
  hK := by
    rw [c.K_eq_sum_climb']; push_cast
    exact Finset.sum_le_sum (fun j _ => climb_le_x _)
  hΛ := c.Λ_lt_sum
  hΛpos := c.Λ_pos'
  chain := chainHyp c hB hC hC3

theorem Λ_eq_eta : c.Λ = (((c.K + c.L : ℕ) : ℤ) - c.K * δ) * Real.log 2 := by
  unfold Cycle.Λ δ
  rw [Real.logb]
  have : Real.log 2 ≠ 0 := by positivity
  push_cast
  field_simp

theorem K_pos : 1 ≤ c.K := by
  rw [c.K_eq_sum_climb']
  have h := c.numMinima_pos
  calc 1 ≤ climb (c.minimum 0) := by rw [c.minimum_eq_s]; exact c.climb_pos_tau 0
    _ ≤ _ := Finset.single_le_sum (f := fun j => climb (c.minimum j)) (fun _ _ => Nat.zero_le _)
        (Finset.mem_range.mpr h)

end Sound

end Collatz
