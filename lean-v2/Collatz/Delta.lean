import Collatz.Basic
import CheckCore

open Finset Real

namespace Collatz

/-- `log 2 = Σ (1/2)^(i+1)/(i+1)`, partial sum to 330 terms. -/
def S2 : ℚ := ∑ i ∈ range 330, (1/2 : ℚ) ^ (i + 1) / (i + 1)
def E2 : ℚ := (1/2) ^ 330
/-- `log (3/2) = Σ (1/3)^(i+1)/(i+1)`, partial sum to 210 terms. -/
def S3 : ℚ := ∑ i ∈ range 210, (1/3 : ℚ) ^ (i + 1) / (i + 1)
def E3 : ℚ := (1/3) ^ 210 / 2

theorem log_two_mem : ((S2 - E2 : ℚ) : ℝ) ≤ log 2 ∧ log 2 ≤ ((S2 + E2 : ℚ) : ℝ) := by
  have h := abs_log_sub_add_sum_range_le (x := (1/2 : ℝ)) (by norm_num [abs_of_pos]) 330
  have e : log (1 - (1/2 : ℝ)) = - log 2 := by
    rw [show (1 : ℝ) - 1/2 = 2⁻¹ by norm_num, Real.log_inv]
  rw [e, abs_of_pos (by norm_num : (0:ℝ) < 1/2), abs_le] at h
  have : (1/2 : ℝ) ^ (330 + 1) / (1 - 1/2) = (1/2) ^ 330 := by
    have g : ∀ n : ℕ, (1/2 : ℝ) ^ (n + 1) / (1 - 1/2) = (1/2) ^ n := fun n => by rw [pow_succ]; ring
    exact g 330
  rw [this] at h
  unfold S2 E2; push_cast
  constructor <;> linarith [h.1, h.2]

theorem log_three_halves_mem :
    ((S3 - E3 : ℚ) : ℝ) ≤ log (3/2) ∧ log (3/2) ≤ ((S3 + E3 : ℚ) : ℝ) := by
  have h := abs_log_sub_add_sum_range_le (x := (1/3 : ℝ)) (by norm_num [abs_of_pos]) 210
  have e : log (1 - (1/3 : ℝ)) = - log (3/2) := by
    rw [show (1 : ℝ) - 1/3 = (3/2)⁻¹ by norm_num, Real.log_inv]
  rw [e, abs_of_pos (by norm_num : (0:ℝ) < 1/3), abs_le] at h
  have : (1/3 : ℝ) ^ (210 + 1) / (1 - 1/3) = (1/3) ^ 210 / 2 := by
    have g : ∀ n : ℕ, (1/3 : ℝ) ^ (n + 1) / (1 - 1/3) = (1/3) ^ n / 2 := fun n => by rw [pow_succ]; ring
    exact g 210
  rw [this] at h
  unfold S3 E3; push_cast
  constructor <;> linarith [h.1, h.2]

open CheckCore in
set_option trustEvalAsAxioms true in
theorem dlo_check : (DLO - 1) * (S2 + E2) ≤ S3 - E3 ∧ S3 + E3 ≤ (DHI - 1) * (S2 - E2) ∧
    0 < S2 - E2 ∧ 1 < DLO ∧ 1 < DHI := by native_decide

set_option trustEvalAsAxioms true in
theorem consts_check : CheckCore.LN2LO ≤ S2 - E2 ∧ S2 + E2 ≤ CheckCore.L2HI ∧ S3 + E3 ≤ CheckCore.L32HI ∧
    0 < CheckCore.LN2LO := by native_decide

theorem log_two_gt_LN2LO : (CheckCore.LN2LO : ℝ) ≤ log 2 ∧ log 2 ≤ CheckCore.L2HI ∧
    log (3/2) ≤ CheckCore.L32HI ∧ (0 : ℝ) < CheckCore.LN2LO := by
  obtain ⟨c1, c2, c3, c4⟩ := consts_check
  refine ⟨le_trans (by exact_mod_cast c1) log_two_mem.1, le_trans log_two_mem.2 (by exact_mod_cast c2),
    le_trans log_three_halves_mem.2 (by exact_mod_cast c3), by exact_mod_cast c4⟩

theorem log3_eq : log 3 = log 2 + log (3/2) := by
  rw [← Real.log_mul (by norm_num) (by norm_num)]; norm_num

open CheckCore in
theorem delta_mem : (DLO : ℝ) ≤ δ ∧ δ ≤ (DHI : ℝ) := by
  obtain ⟨c1, c2, c3, c4, c5⟩ := dlo_check
  have c5' : (1 : ℝ) < DHI := by exact_mod_cast c5
  have c1' : ((DLO : ℝ) - 1) * ((S2 + E2 : ℚ) : ℝ) ≤ ((S3 - E3 : ℚ) : ℝ) := by exact_mod_cast c1
  have c2' : ((S3 + E3 : ℚ) : ℝ) ≤ ((DHI : ℝ) - 1) * ((S2 - E2 : ℚ) : ℝ) := by exact_mod_cast c2
  have c3' : (0 : ℝ) < ((S2 - E2 : ℚ) : ℝ) := by exact_mod_cast c3
  have c4' : (1 : ℝ) < DLO := by exact_mod_cast c4
  obtain ⟨l1, l2⟩ := log_two_mem
  obtain ⟨m1, m2⟩ := log_three_halves_mem
  have hl2 : 0 < log 2 := by linarith
  unfold δ Real.logb
  rw [log3_eq, le_div_iff₀ hl2, div_le_iff₀ hl2]
  constructor
  · nlinarith [mul_le_mul_of_nonneg_left l2 (by linarith : (0:ℝ) ≤ DLO - 1)]
  · nlinarith [mul_le_mul_of_nonneg_left l1 (by linarith : (0:ℝ) ≤ DHI - 1)]

end Collatz
