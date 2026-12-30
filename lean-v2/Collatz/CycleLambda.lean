import Collatz.CycleSums

open Finset

namespace Collatz
namespace Cycle
variable (c : Cycle)

/-- `ℓ y = log (1 + 1/(3y))`. -/
noncomputable def ell (y : ℕ) : ℝ := Real.log (1 + 1 / (3 * (y : ℝ)))

theorem log_T_sub (y : ℕ) (hy : 0 < y) :
    Real.log (T y : ℝ) - Real.log (y : ℝ) =
      if y % 2 = 1 then Real.log 3 - Real.log 2 + ell y else - Real.log 2 := by
  have hy' : (0 : ℝ) < y := by exact_mod_cast hy
  split_ifs with h
  · have e : ((T y : ℕ) : ℝ) = (3 * (y : ℝ) + 1) / 2 := by
      rw [T_of_odd h]
      have : (3 * y + 1) % 2 = 0 := by omega
      rw [Nat.cast_div (Nat.dvd_of_mod_eq_zero this) (by norm_num)]
      push_cast <;> ring
    have e2 : (3 * (y : ℝ) + 1) / 2 = (y : ℝ) * (3 / 2) * (1 + 1 / (3 * (y : ℝ))) := by
      field_simp
    rw [e, e2, Real.log_mul (by positivity) (by positivity), Real.log_mul (by positivity)
      (by positivity), Real.log_div (by norm_num) (by norm_num)]
    unfold ell; ring
  · have h0 : y % 2 = 0 := by omega
    have e : ((T y : ℕ) : ℝ) = (y : ℝ) / 2 := by
      rw [T_of_even h0, Nat.cast_div (Nat.dvd_of_mod_eq_zero h0) (by norm_num)]; push_cast; ring
    rw [e, Real.log_div (by positivity) (by norm_num)]; ring

/-- Lemma 4, the cycle equation. -/
theorem Λ_eq' : c.Λ = ∑ i ∈ (range c.period).filter (fun i => c.mem i % 2 = 1), ell (c.mem i) := by
  have htel : ∑ i ∈ range c.period, (Real.log (c.mem (i + 1) : ℝ) - Real.log (c.mem i : ℝ)) = 0 := by
    rw [Finset.sum_range_sub (fun i => Real.log (c.mem i : ℝ))]
    unfold mem; rw [c.periodic]; simp
  simp_rw [c.mem_succ] at htel
  rw [Finset.sum_congr rfl (fun i _ => log_T_sub (c.mem i) (c.mem_pos i)), Finset.sum_ite,
    Finset.sum_add_distrib, Finset.sum_const, Finset.sum_const] at htel
  unfold Λ K L
  have e : (range c.period).filter (fun i => ¬ c.mem i % 2 = 1) =
      (range c.period).filter (fun i => c.mem i % 2 = 0) := Finset.filter_congr (fun i _ => by omega)
  rw [e] at htel
  push_cast
  simp only [nsmul_eq_mul] at htel
  linarith

/-- In block `j`, member `i` is at least `(3/2)^i n_j`. -/
theorem block_member_ge (n i : ℕ) (hi : i ≤ climb n) :
    (3 : ℝ) ^ i * n ≤ 2 ^ i * (T^[i] n : ℝ) := by
  have h := iterate_climb n i hi
  have h2 := succ_eq_oddPart_mul n
  have hk : climb n = (climb n - i) + i := by omega
  have key : (T^[i] n + 1) * 2 ^ i = (n + 1) * 3 ^ i := by
    rw [h, h2, hk, pow_add]; simp only [Nat.add_sub_cancel]; ring
  have key' : ((T^[i] n : ℝ) + 1) * 2 ^ i = ((n : ℝ) + 1) * 3 ^ i := by exact_mod_cast key
  have h23 : (2 : ℝ) ^ i ≤ 3 ^ i := pow_le_pow_left₀ (by norm_num) (by norm_num) i
  nlinarith

theorem ell_lt (y : ℕ) (hy : 0 < y) : ell y < 1 / (3 * (y : ℝ)) := by
  have hy' : (0 : ℝ) < y := by exact_mod_cast hy
  have := Real.log_lt_sub_one_of_pos (x := 1 + 1 / (3 * (y : ℝ))) (by positivity)
    (by have : 0 < 1 / (3 * (y : ℝ)) := by positivity
        linarith)
  unfold ell; linarith

theorem block_sum_lt (n : ℕ) (hn : 0 < n) :
    ∑ i ∈ range (climb n), ell (T^[i] n) < 1 / (n : ℝ) := by
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have step : ∀ i ∈ range (climb n), ell (T^[i] n) ≤ (2 / 3 : ℝ) ^ i * (1 / (3 * (n : ℝ))) := by
    intro i hi
    have hi' := Finset.mem_range.mp hi
    have hpos : 0 < T^[i] n := iterate_T_pos hn i
    have hp' : (0 : ℝ) < T^[i] n := by exact_mod_cast hpos
    have hge := block_member_ge n i hi'.le
    refine (ell_lt _ hpos).le.trans ?_
    rw [div_pow, show (2:ℝ) ^ i / 3 ^ i * (1 / (3 * n)) = 2 ^ i / (3 ^ i * (3 * n)) by
      field_simp, div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith [pow_pos (show (0:ℝ) < 2 by norm_num) i]
  refine (Finset.sum_le_sum step).trans_lt ?_
  rw [← Finset.sum_mul, geom_sum_eq (by norm_num)]
  have : (0 : ℝ) < (2 / 3) ^ climb n := by positivity
  have e : ((2 / 3 : ℝ) ^ climb n - 1) / (2 / 3 - 1) * (1 / (3 * (n : ℝ))) =
      (1 - (2 / 3 : ℝ) ^ climb n) * (1 / (n : ℝ)) := by field_simp; ring
  rw [e]
  have : 0 < 1 / (n : ℝ) := by positivity
  nlinarith

theorem minimum_eq_s (j : ℕ) : c.minimum j = c.s (c.tau j) := (c.s_tau j).1.symm

theorem minimum_pos (j : ℕ) : 0 < c.minimum j := by rw [c.minimum_eq_s]; exact c.mem_pos _

theorem least_le_minimum (j : ℕ) : c.least ≤ c.minimum j := by
  rw [c.minimum_eq_s]; exact c.least_le _

theorem numMinima_pos : 0 < c.numMinima := by
  by_contra h
  have h0 : c.numMinima = 0 := by omega
  have := c.tau_numMinima
  rw [h0] at this
  have := c.period_pos
  simp [tau] at *; omega

/-- Lemma 4, sharp form: `Λ < Σ_j 1/n_j`. -/
theorem Λ_lt_sum : c.Λ < ∑ j ∈ range c.numMinima, 1 / (c.minimum j : ℝ) := by
  classical
  rw [c.Λ_eq', Finset.sum_filter]
  let Q : ℕ → ℝ := fun i => if c.mem i % 2 = 1 then ell (c.mem i) else 0
  have hQ : ∀ i, Q (i + c.period) = Q i := by intro i; simp only [Q]; rw [c.mem_add_period]
  show ∑ i ∈ range c.period, Q i < _
  rw [← sum_shift Q c.period hQ c.i0]
  show ∑ t ∈ range c.period, (if c.s t % 2 = 1 then ell (c.s t) else 0) < _
  rw [← c.tau_numMinima, c.sum_range_tau]
  apply Finset.sum_lt_sum_of_nonempty ⟨0, Finset.mem_range.mpr c.numMinima_pos⟩
  intro j _
  rw [c.block_sum_odd (fun t => ell (c.s t))]
  simp_rw [c.s_add]
  rw [c.minimum_eq_s]
  exact block_sum_lt _ (c.mem_pos _)

theorem Λ_pos' : 0 < c.Λ := by
  classical
  rw [c.Λ_eq']
  apply Finset.sum_pos
  · intro i hi
    have := c.mem_pos i
    unfold ell
    apply Real.log_pos
    have : (0 : ℝ) < 1 / (3 * (c.mem i : ℝ)) := by positivity
    linarith
  · exact ⟨c.i0, Finset.mem_filter.mpr ⟨Finset.mem_range.mpr c.i0_spec.1, c.i0_spec.2.2.1⟩⟩

theorem Λ_lt' : c.Λ < c.numMinima / (c.least : ℝ) := by
  refine c.Λ_lt_sum.trans_le ?_
  have hl : (0 : ℝ) < c.least := by exact_mod_cast c.least_pos
  calc ∑ j ∈ range c.numMinima, 1 / (c.minimum j : ℝ)
      ≤ ∑ j ∈ range c.numMinima, 1 / (c.least : ℝ) := by
        apply Finset.sum_le_sum; intro j _
        apply one_div_le_one_div_of_le hl; exact_mod_cast c.least_le_minimum j
    _ = c.numMinima / (c.least : ℝ) := by
        rw [Finset.sum_const, Finset.card_range, nsmul_eq_mul]; ring

end Cycle
end Collatz
