import Collatz.Basic

/-!
# One block: climb, peak, fall (Lemmas 1 and 3)

For odd `n` with `n + 1 = a * 2 ^ k` (`a` odd), the orbit climbs for `k` steps,
`T^[i] n + 1 = a * 3 ^ i * 2 ^ (k - i)`, reaches the even peak `a * 3 ^ k - 1`,
then halves `l = fall n` times and lands on the odd `nextMin n`.

Status: draft, not yet compiled.
-/

namespace Collatz

/-- Lemma 1, climb part: `T^[i] n + 1 = a * 3 ^ i * 2 ^ (k - i)` for `i ≤ k`. -/
theorem iterate_climb (n : ℕ) :
    ∀ i ≤ climb n, T^[i] n + 1 = oddPart n * 3 ^ i * 2 ^ (climb n - i) := by
  intro i
  induction i with
  | zero => intro _; simpa using succ_eq_oddPart_mul n
  | succ i ih =>
    intro hi
    have h := ih (by omega)
    obtain ⟨c, hc⟩ : ∃ c, c = oddPart n * 3 ^ i * 2 ^ (climb n - (i + 1)) := ⟨_, rfl⟩
    have hk : climb n - i = (climb n - (i + 1)) + 1 := by omega
    have h2 : T^[i] n + 1 = 2 * c := by
      rw [h, hk, pow_succ, hc]; ring
    have hodd : T^[i] n % 2 = 1 := by omega
    have h3 : oddPart n * 3 ^ (i + 1) * 2 ^ (climb n - (i + 1)) = 3 * c := by
      rw [hc, pow_succ]; ring
    rw [Function.iterate_succ_apply', T_of_odd hodd, h3]
    omega

/-- The peak is reached after `k` steps. -/
theorem iterate_climb_eq_peak (n : ℕ) : T^[climb n] n = peak n := by
  have h := iterate_climb n (climb n) le_rfl
  have h' := peak_add_one n
  simp only [Nat.sub_self, pow_zero, mul_one] at h
  omega

/-- For odd `n` the peak is positive. -/
theorem peak_pos {n : ℕ} (hn : n % 2 = 1) : 0 < peak n := by
  have hk : 0 < climb n := odd_iff_climb_pos.mp hn
  have hp := peak_add_one n
  have h1 := oddPart_pos n
  have h2 : 3 ≤ 3 ^ climb n := by
    calc 3 = 3 ^ 1 := by norm_num
      _ ≤ 3 ^ climb n := Nat.pow_le_pow_right (by norm_num) hk
  have : 3 ≤ oddPart n * 3 ^ climb n := by nlinarith
  omega

/-- For odd `n` the peak is even, so the fall is at least 1. -/
theorem one_le_fall {n : ℕ} (hn : n % 2 = 1) : 1 ≤ fall n := by
  have h3 : (oddPart n * 3 ^ climb n) % 2 = 1 := by
    rw [Nat.mul_mod, oddPart_odd, Nat.pow_mod]; norm_num
  have hp := peak_add_one n
  have hpos := peak_pos hn
  unfold fall
  rw [v2_eq]
  exact one_le_multiplicity_of_dvd (by omega) (Nat.dvd_of_mod_eq_zero (by omega))

/-- Lemma 1, fall part: halving `j ≤ l` times from the peak. -/
theorem iterate_fall (n : ℕ) :
    ∀ j ≤ fall n, T^[climb n + j] n * 2 ^ j = peak n := by
  intro j
  induction j with
  | zero => intro _; simpa using iterate_climb_eq_peak n
  | succ j ih =>
    intro hj
    have h := ih (by omega)
    obtain ⟨d, hd⟩ : 2 ^ (j + 1) ∣ peak n := (Nat.pow_dvd_pow 2 hj).trans (pow_fall_dvd n)
    have hpos : 0 < 2 ^ j := by positivity
    have hy : T^[climb n + j] n = 2 * d := by
      apply Nat.eq_of_mul_eq_mul_right hpos
      rw [h, hd, pow_succ]; ring
    rw [← Nat.add_assoc, Function.iterate_succ_apply', hy, T_of_even (by omega),
      Nat.mul_div_cancel_left d (by norm_num : 0 < 2), hd]
    ring

/-- Lemma 1: the block ends at the next local minimum. -/
theorem iterate_block (n : ℕ) : T^[climb n + fall n] n = nextMin n := by
  have h := iterate_fall n (fall n) le_rfl
  have h' := nextMin_mul n
  have hp : 0 < 2 ^ fall n := by positivity
  exact Nat.eq_of_mul_eq_mul_right hp (h.trans h'.symm)

/-- The next local minimum is odd (for positive peak). -/
theorem nextMin_odd {n : ℕ} (hn : n % 2 = 1) : nextMin n % 2 = 1 := by
  have hp := peak_pos hn
  have h1 := nextMin_mul n
  have h2 : ¬ 2 ^ (fall n + 1) ∣ peak n := by
    unfold fall
    rw [v2_eq]
    exact pow_succ_multiplicity_not_dvd (by omega)
  by_contra h
  obtain ⟨c, hc⟩ : 2 ∣ nextMin n := Nat.dvd_of_mod_eq_zero (by omega)
  exact h2 ⟨c, by rw [← h1, hc, pow_succ]; ring⟩

/-- Lemma 3, exact integer form: `N(n) * 2^l * 2^k < (n + 1) * 3^k`. -/
theorem nextMin_bound (n : ℕ) :
    nextMin n * 2 ^ fall n * 2 ^ climb n < (n + 1) * 3 ^ climb n := by
  rw [nextMin_mul, succ_eq_oddPart_mul n]
  have h := peak_add_one n
  have hp : 0 < 2 ^ climb n := by positivity
  calc peak n * 2 ^ climb n < (peak n + 1) * 2 ^ climb n :=
        mul_lt_mul_of_pos_right (Nat.lt_succ_self _) hp
    _ = oddPart n * 2 ^ climb n * 3 ^ climb n := by rw [h]; ring

/-- Lemma 3, logarithmic form, valid once the next minimum is at least `2^71`:
`x(N(n)) < x(n) + (δ - 1) k - l + ε`. -/
theorem x_nextMin_lt {n : ℕ} (hN : 2 ^ 71 ≤ nextMin n) :
    x (nextMin n) < x n + (δ - 1) * climb n - fall n + ε := by
  have hb : ((nextMin n : ℕ) : ℝ) * 2 ^ fall n * 2 ^ climb n < ((n : ℝ) + 1) * 3 ^ climb n := by
    exact_mod_cast nextMin_bound n
  have hN' : (2 : ℝ) ^ 71 ≤ (nextMin n : ℝ) := by exact_mod_cast hN
  unfold x
  set N : ℝ := (nextMin n : ℝ) with hNdef
  set k := climb n
  set l := fall n
  set A : ℝ := (n : ℝ) + 1 with hA
  have hApos : 0 < A := by positivity
  have h2 : (0 : ℝ) < 2 := by norm_num
  have hQ : N < A * (3 / 2) ^ k / 2 ^ l := by
    rw [lt_div_iff₀ (by positivity), div_pow, mul_div_assoc', lt_div_iff₀ (by positivity)]
    exact hb
  have h1 : N + 1 ≤ N * (1 + 2 ^ (-71 : ℤ)) := by
    have e : (2 : ℝ) ^ (-71 : ℤ) = 1 / 2 ^ 71 := by norm_num
    rw [e, mul_add, mul_one, mul_one_div, add_le_add_iff_left, le_div_iff₀ (by positivity),
      one_mul]
    exact hN'
  have hε : (1 : ℝ) + 2 ^ (-71 : ℤ) ≤ (2 : ℝ) ^ ε := by
    rw [Real.rpow_def_of_pos h2]
    have e1 := Real.add_one_le_exp (Real.log 2 * ε)
    have e2 : (2 : ℝ) ^ (-71 : ℤ) ≤ Real.log 2 * ε := by
      have := Real.log_two_gt_d9
      unfold ε
      norm_num
      linarith
    linarith
  have hlt : N + 1 < A * (3 / 2) ^ k / 2 ^ l * 2 ^ ε := by
    have hQpos : 0 < A * (3 / 2) ^ k / 2 ^ l := by positivity
    calc N + 1 ≤ N * (1 + 2 ^ (-71 : ℤ)) := h1
      _ < (A * (3 / 2) ^ k / 2 ^ l) * (1 + 2 ^ (-71 : ℤ)) :=
          mul_lt_mul_of_pos_right hQ (by positivity)
      _ ≤ (A * (3 / 2) ^ k / 2 ^ l) * 2 ^ ε := mul_le_mul_of_nonneg_left hε hQpos.le
  rw [Real.logb_lt_iff_lt_rpow (by norm_num) (by positivity)]
  have e1 : (2 : ℝ) ^ (Real.logb 2 A) = A := Real.rpow_logb h2 (by norm_num) hApos
  have e2 : (2 : ℝ) ^ ((δ - 1) * (k : ℝ)) = (3 / 2) ^ k := by
    rw [Real.rpow_mul h2.le, Real.rpow_sub h2, Real.rpow_one]
    unfold δ
    rw [Real.rpow_logb h2 (by norm_num) (by norm_num), Real.rpow_natCast]
  have e3 : (2 : ℝ) ^ ((l : ℝ)) = 2 ^ l := Real.rpow_natCast 2 l
  rw [Real.rpow_add h2, Real.rpow_sub h2, Real.rpow_add h2, e1, e2, e3]
  exact hlt

/-- Corollary of Lemmas 2 and 3: `x(N(n)) < δ x(n) - 1 + ε`. -/
theorem x_nextMin_lt' {n : ℕ} (hn : n % 2 = 1) (hN : 2 ^ 71 ≤ nextMin n) :
    x (nextMin n) < δ * x n - 1 + ε := by
  have h1 := x_nextMin_lt hN
  have h2 := climb_le_x n
  have h3 : (1 : ℝ) ≤ fall n := by exact_mod_cast one_le_fall hn
  have hδ : 1 < δ := by
    unfold δ
    rw [Real.lt_logb_iff_rpow_lt (by norm_num) (by norm_num)]
    norm_num
  nlinarith

end Collatz
