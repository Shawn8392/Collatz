import Collatz.Cycle

namespace Collatz.Cycle
variable (c : Cycle)

theorem mem_add_mul_period (i q : ℕ) : c.mem (i + q * c.period) = c.mem i := by
  induction q with
  | zero => simp
  | succ q ih =>
    rw [Nat.succ_mul, ← Nat.add_assoc, c.mem_add_period, ih]

theorem mem_mod (i : ℕ) : c.mem (i % c.period) = c.mem i := by
  conv_rhs => rw [← Nat.mod_add_div i c.period, Nat.mul_comm]
  rw [c.mem_add_mul_period]

theorem mem_succ (i : ℕ) : c.mem (i + 1) = T (c.mem i) := by
  unfold mem; rw [Function.iterate_succ_apply']

theorem least_le (j : ℕ) : c.least ≤ c.mem j := by
  rw [← c.mem_mod]
  exact Finset.inf'_le _ (Finset.mem_range.mpr (Nat.mod_lt _ c.period_pos))

theorem exists_least : ∃ i < c.period, c.mem i = c.least := by
  obtain ⟨i, hi, h⟩ := Finset.exists_mem_eq_inf' (s := Finset.range c.period)
    ⟨0, Finset.mem_range.mpr c.period_pos⟩ c.mem
  exact ⟨i, Finset.mem_range.mp hi, h.symm⟩

theorem least_pos : 0 < c.least := by
  obtain ⟨i, -, h⟩ := c.exists_least; rw [← h]; exact c.mem_pos i

theorem least_is_minimum' : ∃ i < c.period, c.mem i = c.least ∧
    c.mem i % 2 = 1 ∧ c.mem (i + c.period - 1) % 2 = 0 := by
  obtain ⟨i, hi, h⟩ := c.exists_least
  refine ⟨i, hi, h, ?_, ?_⟩
  · by_contra hodd
    have he : c.mem i % 2 = 0 := by omega
    have h1 := c.least_le (i + 1)
    rw [c.mem_succ, T_of_even he, ← h] at h1
    have := c.mem_pos i
    omega
  · by_contra hodd
    have ho : c.mem (i + c.period - 1) % 2 = 1 := by omega
    have h1 := c.least_le (i + c.period - 1)
    have e : i + c.period - 1 + 1 = i + c.period := by have := c.period_pos; omega
    have h2 := c.mem_succ (i + c.period - 1)
    rw [e] at h2
    rw [c.mem_add_period, T_of_odd ho, h] at h2
    omega

end Collatz.Cycle
