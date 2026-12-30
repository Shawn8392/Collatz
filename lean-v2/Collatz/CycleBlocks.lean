import Collatz.CycleLeast

namespace Collatz

/-- Inside one block of odd `n`: positions `i < climb n` are odd. -/
theorem iterate_odd_of_lt_climb {n i : ℕ} (hi : i < climb n) : T^[i] n % 2 = 1 := by
  have h := iterate_climb n i hi.le
  have : climb n - i = (climb n - i - 1) + 1 := by omega
  rw [this, pow_succ] at h
  obtain ⟨X, hX⟩ : 2 ∣ T^[i] n + 1 := ⟨oddPart n * 3 ^ i * 2 ^ (climb n - i - 1), by rw [h]; ring⟩
  omega

/-- Positions `climb n + j` with `j < fall n` are even. -/
theorem iterate_even_of_fall {n j : ℕ} (hj : j < fall n) :
    T^[climb n + j] n % 2 = 0 := by
  have h := iterate_fall n j hj.le
  obtain ⟨d, hd⟩ : 2 ^ (j + 1) ∣ peak n := (Nat.pow_dvd_pow 2 hj).trans (pow_fall_dvd n)
  have hpos : 0 < 2 ^ j := by positivity
  have : T^[climb n + j] n = 2 * d := by
    apply Nat.eq_of_mul_eq_mul_right hpos
    rw [h, hd, pow_succ]; ring
  omega

namespace Cycle
variable (c : Cycle)

/-- Index of the smallest member, which is a local minimum. -/
noncomputable def i0 : ℕ := Classical.choose c.least_is_minimum'

theorem i0_spec : c.i0 < c.period ∧ c.mem c.i0 = c.least ∧
    c.mem c.i0 % 2 = 1 ∧ c.mem (c.i0 + c.period - 1) % 2 = 0 :=
  Classical.choose_spec c.least_is_minimum'

/-- The orbit read from the smallest member. -/
noncomputable def s (t : ℕ) : ℕ := c.mem (c.i0 + t)

theorem s_add (t r : ℕ) : c.s (t + r) = T^[r] (c.s t) := by
  unfold s mem
  rw [← Function.iterate_add_apply]; congr 1; ring

theorem s_add_period (t : ℕ) : c.s (t + c.period) = c.s t := by
  unfold s; rw [← Nat.add_assoc, c.mem_add_period]

theorem s_zero : c.s 0 = c.least := by unfold s; simpa using c.i0_spec.2.1

/-- Start positions of the blocks. -/
noncomputable def tau : ℕ → ℕ
  | 0 => 0
  | j + 1 => tau j + climb (c.s (tau j)) + fall (c.s (tau j))

theorem least_odd : c.least % 2 = 1 := by rw [← c.s_zero]; unfold s; simpa using c.i0_spec.2.2.1

theorem s_tau (j : ℕ) : c.s (c.tau j) = c.minimum j ∧ c.minimum j % 2 = 1 := by
  induction j with
  | zero => exact ⟨c.s_zero, by simpa [minimum] using c.least_odd⟩
  | succ j ih =>
    have e : c.s (c.tau (j + 1)) = nextMin (c.s (c.tau j)) := by
      show c.s (c.tau j + climb (c.s (c.tau j)) + fall (c.s (c.tau j))) = _
      rw [Nat.add_assoc, c.s_add, iterate_block]
    have hm : c.minimum (j + 1) = nextMin (c.minimum j) := by
      unfold minimum; rw [Function.iterate_succ_apply']
    rw [e, hm, ih.1]
    exact ⟨rfl, nextMin_odd ih.2⟩

theorem s_tau_odd (j : ℕ) : c.s (c.tau j) % 2 = 1 := by rw [(c.s_tau j).1]; exact (c.s_tau j).2

theorem climb_pos_tau (j : ℕ) : 1 ≤ climb (c.s (c.tau j)) :=
  odd_iff_climb_pos.mp (c.s_tau_odd j)

theorem fall_pos_tau (j : ℕ) : 1 ≤ fall (c.s (c.tau j)) :=
  one_le_fall (c.s_tau_odd j)

theorem tau_succ (j : ℕ) : c.tau (j + 1) = c.tau j + climb (c.s (c.tau j)) + fall (c.s (c.tau j)) := rfl

theorem tau_lt_succ (j : ℕ) : c.tau j + 2 ≤ c.tau (j + 1) := by
  have := c.climb_pos_tau j; have := c.fall_pos_tau j; rw [c.tau_succ]; omega

theorem tau_strictMono : StrictMono c.tau :=
  strictMono_nat_of_lt_succ (fun j => by have := c.tau_lt_succ j; omega)

theorem le_tau (j : ℕ) : j ≤ c.tau j := c.tau_strictMono.le_apply

/-- Parity inside block `j`. -/
theorem s_odd_iff_in_block {j t : ℕ} (h1 : c.tau j ≤ t) (h2 : t < c.tau (j + 1)) :
    c.s t % 2 = 1 ↔ t < c.tau j + climb (c.s (c.tau j)) := by
  have hn : c.s (c.tau j) % 2 = 1 := by rw [(c.s_tau j).1]; exact (c.s_tau j).2
  rw [c.tau_succ] at h2
  constructor
  · intro ht
    by_contra hc
    have e : t = c.tau j + (climb (c.s (c.tau j)) + (t - c.tau j - climb (c.s (c.tau j)))) := by
      omega
    rw [e, c.s_add, iterate_even_of_fall (by omega)] at ht
    omega
  · intro ht
    have e : t = c.tau j + (t - c.tau j) := by omega
    rw [e, c.s_add]
    exact iterate_odd_of_lt_climb (by omega)

/-- `t` is the start of a block (cyclic predecessor read with period). -/
def IsMinPos (t : ℕ) : Prop := c.s t % 2 = 1 ∧ c.s (t + c.period - 1) % 2 = 0

theorem s_pred {t : ℕ} (ht : 1 ≤ t) : c.s (t + c.period - 1) = c.s (t - 1) := by
  have : t + c.period - 1 = (t - 1) + c.period := by omega
  rw [this, c.s_add_period]

theorem minPos_iff_in_block {j t : ℕ} (h1 : c.tau j ≤ t) (h2 : t < c.tau (j + 1)) :
    c.IsMinPos t ↔ t = c.tau j := by
  constructor
  · rintro ⟨ho, he⟩
    by_contra hne
    have ht1 : c.tau j < t := lt_of_le_of_ne h1 (Ne.symm hne)
    have hk := (c.s_odd_iff_in_block h1 h2).mp ho
    rw [c.s_pred (by omega)] at he
    have := (c.s_odd_iff_in_block (j := j) (t := t - 1) (by omega) (by omega)).mpr (by omega)
    omega
  · rintro rfl
    refine ⟨c.s_tau_odd j, ?_⟩
    rcases j with _ | j
    · have : c.s (c.tau 0 + c.period - 1) = c.mem (c.i0 + c.period - 1) := by
        show c.mem (c.i0 + (0 + c.period - 1)) = _
        congr 1; have := c.period_pos; omega
      rw [this]; exact c.i0_spec.2.2.2
    · rw [c.s_pred (by have := c.tau_lt_succ j; omega)]
      have hb := c.s_odd_iff_in_block (j := j) (t := c.tau (j + 1) - 1)
        (by have := c.tau_lt_succ j; omega) (by have := c.tau_lt_succ j; omega)
      have := c.fall_pos_tau j
      have := c.tau_succ j
      have : ¬ c.s (c.tau (j + 1) - 1) % 2 = 1 := fun h => by have := hb.mp h; omega
      omega

end Cycle
end Collatz
