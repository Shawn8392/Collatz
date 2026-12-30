import Collatz.TwoClimbs

/-!
# Three climbs in a row: `M3 N` (Lemma 6′ of the notes)

`M3 N` is the largest `k₀ + k₁ + k₂` over odd `n < 2^N`, where `k₀`, `k₁`, `k₂` are the climbs of
`n`, `nextMin n` and `nextMin (nextMin n)`. The proof uses tabulated upper bounds for it
(`table3` in `Table3.lean`, part of input (C) in `Main.lean`). The values were computed by
`proof/ideas/mr3_fast.c` (Lemma 7′, residues) and reproduced by the separately written
`proof/audit3/indepM3.c`.
-/

namespace Collatz

/-- `M3 N`: the largest sum of three consecutive climbs over odd `n < 2^N` (brute force). -/
def M3 (N : ℕ) : ℕ :=
  ((Finset.range (2 ^ N)).filter (fun n => n % 2 = 1)).sup
    (fun n => climb n + climb (nextMin n) + climb (nextMin (nextMin n)))

/-- Lemma 6′, integer core: for odd `n < 2^N`, `k(n) + k(N(n)) + k(N(N(n))) ≤ M3 N`. -/
theorem climb_add_add_le_M3 {N n : ℕ} (hn : n % 2 = 1) (hlt : n < 2 ^ N) :
    climb n + climb (nextMin n) + climb (nextMin (nextMin n)) ≤ M3 N := by
  unfold M3
  exact Finset.le_sup (f := fun n => climb n + climb (nextMin n) + climb (nextMin (nextMin n)))
    (Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hlt, hn⟩)

/-- `M3` is monotone (any odd `n < 2^N` is also `< 2^(N+1)`). -/
theorem M3_mono : Monotone M3 := by
  intro a b hab
  unfold M3
  apply Finset.sup_mono
  intro n hn
  simp only [Finset.mem_filter, Finset.mem_range] at hn ⊢
  exact ⟨lt_of_lt_of_le hn.1 (Nat.pow_le_pow_right (by norm_num) hab), hn.2⟩

set_option trustEvalAsAxioms true in
/-- Two small values by brute force; both engines give the same. -/
theorem M3_values : M3 12 = 21 ∧ M3 16 = 22 := by
  native_decide

end Collatz
