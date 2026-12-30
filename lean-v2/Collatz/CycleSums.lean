import Collatz.CycleBlocks

open Finset

namespace Collatz

theorem sum_shift {M : Type*} [AddCancelCommMonoid M] (g : ℕ → M) (p : ℕ)
    (hg : ∀ i, g (i + p) = g i) (a : ℕ) :
    ∑ t ∈ range p, g (a + t) = ∑ t ∈ range p, g t := by
  induction a with
  | zero => simp
  | succ a ih =>
    have h1 := Finset.sum_range_succ' (fun t => g (a + t)) p
    have h2 := Finset.sum_range_succ (fun t => g (a + t)) p
    simp only [Nat.add_zero] at h1 h2
    rw [h1, hg] at h2
    rw [← ih]
    have h3 : ∑ t ∈ range p, g (a + 1 + t) = ∑ t ∈ range p, g (a + (t + 1)) := by
      apply Finset.sum_congr rfl; intro t _; congr 1; ring
    rw [h3]
    exact add_right_cancel h2

namespace Cycle
variable (c : Cycle)

noncomputable instance (t : ℕ) : Decidable (c.IsMinPos t) := inferInstanceAs (Decidable (_ ∧ _))

theorem sum_range_tau {M : Type*} [AddCommMonoid M] (F : ℕ → M) (J : ℕ) :
    ∑ t ∈ range (c.tau J), F t = ∑ j ∈ range J, ∑ t ∈ Ico (c.tau j) (c.tau (j + 1)), F t := by
  induction J with
  | zero => simp [tau]
  | succ J ih =>
    rw [Finset.sum_range_succ, ← ih, Finset.range_eq_Ico, Finset.range_eq_Ico,
      Finset.sum_Ico_consecutive _ (Nat.zero_le _) (c.tau_strictMono (Nat.lt_succ_self J)).le]

theorem block_sum_min {M : Type*} [AddCommMonoid M] (f : ℕ → M) (j : ℕ) :
    ∑ t ∈ Ico (c.tau j) (c.tau (j + 1)), (if c.IsMinPos t then f t else 0) = f (c.tau j) := by
  rw [Finset.sum_ite, Finset.sum_const_zero, add_zero]
  have : (Ico (c.tau j) (c.tau (j + 1))).filter c.IsMinPos = {c.tau j} := by
    ext t
    simp only [Finset.mem_filter, Finset.mem_Ico, Finset.mem_singleton]
    constructor
    · rintro ⟨⟨h1, h2⟩, h⟩; exact (c.minPos_iff_in_block h1 h2).mp h
    · rintro rfl
      exact ⟨⟨le_rfl, c.tau_strictMono (Nat.lt_succ_self j)⟩,
        (c.minPos_iff_in_block le_rfl (c.tau_strictMono (Nat.lt_succ_self j))).mpr rfl⟩
  rw [this, Finset.sum_singleton]

theorem block_sum_odd {M : Type*} [AddCommMonoid M] (g : ℕ → M) (j : ℕ) :
    ∑ t ∈ Ico (c.tau j) (c.tau (j + 1)), (if c.s t % 2 = 1 then g t else 0) =
      ∑ i ∈ range (climb (c.s (c.tau j))), g (c.tau j + i) := by
  rw [Finset.sum_ite, Finset.sum_const_zero, add_zero]
  have : (Ico (c.tau j) (c.tau (j + 1))).filter (fun t => c.s t % 2 = 1) =
      Ico (c.tau j) (c.tau j + climb (c.s (c.tau j))) := by
    ext t
    simp only [Finset.mem_filter, Finset.mem_Ico]
    have := c.tau_succ j
    constructor
    · rintro ⟨⟨h1, h2⟩, h⟩; exact ⟨h1, (c.s_odd_iff_in_block h1 h2).mp h⟩
    · rintro ⟨h1, h2⟩
      have h3 : t < c.tau (j + 1) := by omega
      exact ⟨⟨h1, h3⟩, (c.s_odd_iff_in_block h1 h3).mpr h2⟩
  rw [this, Finset.sum_Ico_eq_sum_range]
  simp

theorem s_period : c.s c.period = c.least := by
  rw [← Nat.zero_add c.period, c.s_add_period, c.s_zero]

theorem minPos_period : c.IsMinPos c.period := by
  have h0 : c.IsMinPos 0 := (c.minPos_iff_in_block (j := 0) le_rfl
    (c.tau_strictMono (Nat.zero_lt_one))).mpr rfl
  obtain ⟨h1, h2⟩ := h0
  refine ⟨by rw [← Nat.zero_add c.period, c.s_add_period]; exact h1, ?_⟩
  have : c.period + c.period - 1 = (0 + c.period - 1) + c.period := by have := c.period_pos; omega
  rw [this, c.s_add_period]; exact h2

theorem minPos_eq_tau {t : ℕ} (ht : c.IsMinPos t) : ∃ j, c.tau j = t := by
  have hex : ∃ j, t < c.tau (j + 1) := ⟨t, by have := c.le_tau (t + 1); omega⟩
  classical
  let J := Nat.find hex
  have hJ : t < c.tau (J + 1) := Nat.find_spec hex
  have hJ' : c.tau J ≤ t := by
    rcases hJn : J with _ | J'
    · simp [tau]
    · have := Nat.find_min hex (show J' < J by omega)
      omega
  exact ⟨J, ((c.minPos_iff_in_block hJ' hJ).mp ht).symm⟩

/-- `numMinima` counted from the smallest member. -/
theorem numMinima_eq : c.numMinima = #((range c.period).filter c.IsMinPos) := by
  classical
  unfold numMinima
  rw [Finset.card_filter, Finset.card_filter]
  let Q : ℕ → ℕ := fun i => if c.mem i % 2 = 1 ∧ c.mem (i + c.period - 1) % 2 = 0 then 1 else 0
  have hQ : ∀ i, Q (i + c.period) = Q i := by
    intro i
    simp only [Q]
    have : i + c.period + c.period - 1 = (i + c.period - 1) + c.period := by
      have := c.period_pos; omega
    rw [c.mem_add_period, this, c.mem_add_period]
  rw [← sum_shift Q c.period hQ c.i0]
  apply Finset.sum_congr rfl
  intro t _
  simp only [Q, IsMinPos, s]
  have : c.i0 + t + c.period - 1 = c.i0 + (t + c.period - 1) := by have := c.period_pos; omega
  rw [this]
  congr

theorem tau_numMinima : c.tau c.numMinima = c.period := by
  classical
  obtain ⟨r, hr⟩ := c.minPos_eq_tau c.minPos_period
  have hcount : #((range (c.tau r)).filter c.IsMinPos) = r := by
    rw [Finset.card_filter, c.sum_range_tau]
    simp_rw [c.block_sum_min (fun _ => (1 : ℕ))]
    simp
  rw [c.numMinima_eq, ← hr, hcount, hr]

theorem minimum_period' : c.minimum c.numMinima = c.least := by
  rw [← (c.s_tau _).1, c.tau_numMinima, c.s_period]

theorem K_eq_sum_climb' : c.K = ∑ j ∈ range c.numMinima, climb (c.minimum j) := by
  classical
  unfold K
  rw [Finset.card_filter]
  let Q : ℕ → ℕ := fun i => if c.mem i % 2 = 1 then 1 else 0
  have hQ : ∀ i, Q (i + c.period) = Q i := by intro i; simp only [Q]; rw [c.mem_add_period]
  rw [← sum_shift Q c.period hQ c.i0]
  show ∑ t ∈ range c.period, (if c.s t % 2 = 1 then 1 else 0) = _
  rw [← c.tau_numMinima, c.sum_range_tau]
  apply Finset.sum_congr rfl
  intro j _
  rw [c.block_sum_odd (fun _ => (1 : ℕ)), (c.s_tau j).1]
  simp

end Cycle
end Collatz
