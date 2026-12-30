import Collatz.Bridge
import Run.All

/-!
# Main theorem: no cycle with at most 129 local minima

Inputs, as in the notes (§1):
* (B) `BarinaVerified`: every `0 < n < 2^71` reaches 1 (Barina 2025).
* (L) `LaurentBound`: Laurent's 2008 lower bound for `|b2 log 3 - b1 log 2|`.
* (C) `TableCorrect` and `Table3Correct`: every point of `table` is an upper bound for `M`,
  and every point of `table3` one for `M3`.

The proof of `main` combines Lemmas 4, 5, 8, 9 and 10 of the notes. The finite check of
`proof/verify_cycles3.py` is ported to core Lean as `CheckCore.checkPart` (integers and rationals
only), proved sound in `GoSound`, `RoundSound`, `EnumSound` and `LemmaFive`, and run with
`native_decide` for every `m ≤ 129` in the `Run` library (229 files, one part each).
-/

namespace Collatz

/-- The trivial cycle is excluded by `Cycle.avoids_one`: for the shortcut map it is `1 → 2 → 1`. -/
example : T 1 = 2 ∧ T 2 = 1 := by decide

/-- **Main theorem.** Under (B), (L) and (C), every `T`-cycle other than `1 → 2 → 1`
has at least 130 local minima. -/
theorem main (hB : BarinaVerified) (hL : LaurentBound) (hC : TableCorrect)
    (hC3 : Table3Correct) (c : Cycle) : 130 ≤ c.numMinima := by
  by_contra hlt
  push_neg at hlt
  set D := Sound.toData c hB hC hC3 with hD
  have hm1 : 1 ≤ c.numMinima := c.numMinima_pos
  have hall := CheckCore.Run.all_runs c.numMinima hm1 (by omega)
  have hpp : 0 < CheckCore.Run.partsOf c.numMinima := by
    unfold CheckCore.Run.partsOf; split_ifs <;> norm_num
  have h0 := hall 0 hpp
  have hlc : CheckCore.laurentOK c.numMinima = true ∧ CheckCore.ceilOK c.numMinima = true := by
    unfold CheckCore.checkPart at h0
    simp only [Bool.and_eq_true] at h0
    exact ⟨h0.1.1.1, h0.1.1.2⟩
  set P : ℤ := ((c.K + c.L : ℕ) : ℤ) with hPdef
  have hΛ : D.Λ = ((P : ℝ) - D.K * δ) * Real.log 2 := Sound.Λ_eq_eta c
  obtain ⟨hl2, -, -, hl0⟩ := log_two_gt_LN2LO
  have hlog : (0 : ℝ) < Real.log 2 := by positivity
  have hΛpos : 0 < D.Λ := D.hΛpos
  have hη0 : 0 < (P : ℝ) - D.K * δ := by
    rw [hΛ] at hΛpos; exact pos_of_mul_pos_left hΛpos hlog.le
  have hK1 : 1 ≤ D.K := Sound.K_pos c
  have hP : 0 < P := by
    have : 1 ≤ c.K := hK1
    rw [hPdef]; omega
  have hηc : (P : ℝ) - D.K * δ < (CheckCore.crat D.m : ℝ) := by
    have hLt : D.Λ < D.m / (D.n 0 : ℝ) := c.Λ_lt'
    have hn0 : (0 : ℝ) < D.n 0 := by exact_mod_cast D.n_pos 0
    have hLO : ((CheckCore.LO : ℕ) : ℝ) ≤ D.n 0 := by exact_mod_cast D.hLO
    have hLOp : (0 : ℝ) < ((CheckCore.LO : ℕ) : ℝ) := by
      have : 0 < CheckCore.LO := by unfold CheckCore.LO; norm_num
      exact_mod_cast this
    have e : (CheckCore.crat D.m : ℝ) =
        (D.m : ℝ) / (((CheckCore.LO : ℕ) : ℝ) * ((CheckCore.LN2LO : ℚ) : ℝ)) := by
      unfold CheckCore.crat; push_cast; rfl
    rw [e, lt_div_iff₀ (mul_pos hLOp hl0)]
    rw [lt_div_iff₀ hn0, hΛ] at hLt
    set η := (P : ℝ) - D.K * δ
    calc η * (((CheckCore.LO : ℕ) : ℝ) * ((CheckCore.LN2LO : ℚ) : ℝ))
        ≤ η * ((D.n 0 : ℝ) * Real.log 2) := by
          apply mul_le_mul_of_nonneg_left _ hη0.le
          exact mul_le_mul hLO hl2 hl0.le hn0.le
      _ = η * Real.log 2 * D.n 0 := by ring
      _ < D.m := hLt
  exact Sound.checkPart_contra D P hpp hΛ hη0 hηc hK1
    (Sound.K_lt_ceilU D P hL hP hΛ hη0 hηc hK1 hlc.1 hlc.2) hall

/-- Corollary in Hercher's terms: there is no Collatz `m`-cycle with `m ≤ 129`. -/
theorem no_small_cycle (hB : BarinaVerified) (hL : LaurentBound) (hC : TableCorrect)
    (hC3 : Table3Correct) (c : Cycle) : ¬ c.numMinima ≤ 129 := by
  have := main hB hL hC hC3 c
  omega

end Collatz
