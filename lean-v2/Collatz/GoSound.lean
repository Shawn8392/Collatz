import Collatz.Delta

/-!
# Soundness of the chain computations (Lemmas 3, 6, 6′, 8 in integer form)

`ChainHyp xs` packages what the cycle gives about `xs j = x(n_j)`: Lemma 3 (one step) and
Lemmas 6, 6′ at the table points. From it, every value computed by `CheckCore.go` is an upper
bound in units of `2^-64`.
-/

open CheckCore Finset

set_option maxRecDepth 100000

namespace Collatz.Sound

/-- What the chain computation uses about the sequence `xs j = x(n_j)`. -/
structure ChainHyp (xs : ℕ → ℝ) : Prop where
  nonneg : ∀ j, 0 ≤ xs j
  one : ∀ j, xs (j + 1) ≤ δ * xs j - 1 + ε
  two : ∀ j N v, (N, v) ∈ tableM → xs j ≤ N → xs (j + 2) ≤ xs j + (δ - 1) * v - 2 + 2 * ε
  three : ∀ j N v, (N, v) ∈ tableM3 → xs j ≤ N → xs (j + 3) ≤ xs j + (δ - 1) * v - 3 + 3 * ε

theorem ONE_eq : ((CheckCore.ONE : ℤ) : ℝ) = 2 ^ 64 := by norm_num [CheckCore.ONE]
theorem EPS_eq : ((CheckCore.EPS : ℤ) : ℝ) = 2 ^ 4 := by norm_num [CheckCore.EPS]
theorem eps_eq : ε = (2 : ℝ) ^ 4 / 2 ^ 64 := by unfold ε; norm_num

theorem ceilDiv_ge (a d : ℤ) (hd : 0 < d) : (a : ℝ) / d ≤ (ceilDiv a d : ℝ) := by
  unfold ceilDiv
  have h := Int.ediv_mul_le (-a) (ne_of_gt hd)
  have hd' : (0 : ℝ) < d := by exact_mod_cast hd
  rw [div_le_iff₀ hd']
  have : ((-a / d : ℤ) : ℝ) * d ≤ -a := by exact_mod_cast h
  push_cast; linarith

theorem DH_ge : δ * 2 ^ 128 ≤ (DH : ℝ) := by
  have h1 : DHI * ((2 ^ 128 : ℕ) : ℚ) ≤ ((DH : ℤ) : ℚ) := Rat.le_ceil
  have h2 : ((DHI * ((2 ^ 128 : ℕ) : ℚ) : ℚ) : ℝ) ≤ (((DH : ℤ) : ℚ) : ℝ) := Rat.cast_le.mpr h1
  rw [Rat.cast_mul, Rat.cast_natCast, Rat.cast_intCast] at h2
  have e : ((2 ^ 128 : ℕ) : ℝ) = 2 ^ 128 := by norm_num
  rw [e] at h2
  have := delta_mem.2
  have hp : (0 : ℝ) ≤ 2 ^ 128 := by positivity
  calc δ * 2 ^ 128 ≤ (DHI : ℝ) * 2 ^ 128 := mul_le_mul_of_nonneg_right this hp
    _ ≤ _ := h2

theorem one_lt_DLO : (1 : ℝ) < DLO := by
  have := dlo_check.2.2.2.1; exact_mod_cast this

theorem delta_pos : 0 < δ := lt_of_lt_of_le (lt_trans zero_lt_one one_lt_DLO) delta_mem.1

theorem two128 : (((2 : ℤ) ^ 128 : ℤ) : ℝ) = 2 ^ 128 := by push_cast; ring
theorem two64 : (((2 : ℤ) ^ 64 : ℤ) : ℝ) = 2 ^ 64 := by push_cast; ring

variable {xs : ℕ → ℝ}

theorem g_nonneg {x : ℝ} {g : ℤ} (hx : 0 ≤ x) (hg : x ≤ g / 2 ^ 64) : (0 : ℝ) ≤ g := by
  have h64 : (0:ℝ) < 2 ^ 64 := by positivity
  have := (le_div_iff₀ h64).mp (le_trans hx hg)
  linarith

theorem step1_sound (H : ChainHyp xs) {j : ℕ} {g : ℤ} (hg : xs j ≤ g / 2 ^ 64) :
    xs (j + 1) ≤ (step1 g : ℝ) / 2 ^ 64 := by
  have h1 := H.one j
  have hg0 := g_nonneg (H.nonneg j) hg
  have hc := ceilDiv_ge (DH * g) ((2 : ℤ) ^ 128) (pow_pos (by norm_num) _)
  rw [two128, Int.cast_mul] at hc
  have hδ := DH_ge
  have hdp := delta_pos
  set C := (ceilDiv (DH * g) ((2 : ℤ) ^ 128) : ℝ) with hC
  have key : (step1 g : ℝ) = C - 2 ^ 64 + 2 ^ 4 := by
    unfold step1; rw [hC]; push_cast [ONE, EPS]; ring
  rw [key]
  rw [eps_eq] at h1
  have e1 : δ * xs j ≤ δ * ((g : ℝ) / 2 ^ 64) := mul_le_mul_of_nonneg_left hg hdp.le
  have e2 : δ * (g : ℝ) ≤ (DH : ℝ) * g / 2 ^ 128 := by
    rw [le_div_iff₀ (by positivity)]; nlinarith
  have e3 : δ * ((g : ℝ) / 2 ^ 64) ≤ C / 2 ^ 64 := by
    rw [mul_div_assoc']
    exact div_le_div_of_nonneg_right (le_trans e2 hc) (by positivity)
  have : (C - 2 ^ 64 + 2 ^ 4) / 2 ^ 64 = C / 2 ^ 64 - 1 + 2 ^ 4 / 2 ^ 64 := by ring
  rw [this]
  linarith

theorem lookup_sound {t : Array (ℕ × ℕ)} {N : ℕ} {p : ℕ × ℕ} (h : lookup t N = some p) :
    p ∈ t.toList ∧ N ≤ p.1 := by
  unfold lookup at h
  simp only at h
  split at h
  · rename_i q hq
    split at h
    · cases h
      refine ⟨?_, by assumption⟩
      have := Array.mem_of_getElem? hq
      exact Array.mem_toList_iff.mpr this
    · cases h
  · cases h

theorem ceilUnits_ge {g : ℤ} : (g : ℝ) / 2 ^ 64 ≤ (ceilUnits g : ℝ) := by
  unfold ceilUnits
  have h := ceilDiv_ge g ONE (by norm_num [ONE])
  rw [ONE_eq] at h
  refine le_trans h ?_
  have h2 : ((ceilDiv g ONE : ℤ) : ℝ) ≤ (((ceilDiv g ONE).toNat : ℤ) : ℝ) := by
    exact_mod_cast Int.self_le_toNat _
  rw [Int.cast_natCast] at h2
  exact h2

/-- `(δ - 1) v ≤ ceilDiv ((DH - 2^128) v, 2^64) / 2^64`. -/
theorem dm1_bound (v : ℕ) :
    (δ - 1) * v ≤ (ceilDiv ((DH - 2 ^ 128) * v) ONE : ℝ) / 2 ^ 64 := by
  have hc := ceilDiv_ge ((DH - 2 ^ 128) * v) ONE (by norm_num [ONE])
  rw [ONE_eq] at hc
  have hδ := DH_ge
  have hv : (0 : ℝ) ≤ v := by positivity
  refine le_trans ?_ (div_le_div_of_nonneg_right hc (by positivity))
  have e : (((DH - 2 ^ 128) * (v : ℤ) : ℤ) : ℝ) = ((DH : ℝ) - 2 ^ 128) * v := by push_cast; ring
  rw [e, div_div, le_div_iff₀ (by positivity)]
  have : (δ - 1) * 2 ^ 128 ≤ (DH : ℝ) - 2 ^ 128 := by linarith
  have := mul_le_mul_of_nonneg_right this hv
  nlinarith

theorem step2_sound (H : ChainHyp xs) {j : ℕ} {g v : ℤ} (hg : xs j ≤ g / 2 ^ 64)
    (hv : step2 g = some v) : xs (j + 2) ≤ (v : ℝ) / 2 ^ 64 := by
  unfold step2 at hv
  split at hv
  · rename_i p hp
    cases hv
    obtain ⟨hmem, hN⟩ := lookup_sound hp
    have hmem' : (p.1, p.2) ∈ tableM := by simpa [tabM] using hmem
    have hxN : xs j ≤ (p.1 : ℝ) := le_trans hg (le_trans ceilUnits_ge (by exact_mod_cast hN))
    have h2 := H.two j p.1 p.2 hmem' hxN
    have hd := dm1_bound p.2
    rw [eps_eq] at h2
    set C := (ceilDiv ((DH - 2 ^ 128) * p.2) ONE : ℝ) with hC
    have key : ((g + ceilDiv ((DH - 2 ^ 128) * p.2) ONE - 2 * ONE + 2 * EPS : ℤ) : ℝ) =
        (g : ℝ) + C - 2 * 2 ^ 64 + 2 * 2 ^ 4 := by
      rw [hC]; push_cast [ONE, EPS]; ring
    rw [key]
    have : ((g : ℝ) + C - 2 * 2 ^ 64 + 2 * 2 ^ 4) / 2 ^ 64 =
        (g : ℝ) / 2 ^ 64 + C / 2 ^ 64 - 2 + 2 * (2 ^ 4 / 2 ^ 64) := by
      ring
    rw [this]
    linarith
  · cases hv

theorem step3_sound (H : ChainHyp xs) {j : ℕ} {g v : ℤ} (hg : xs j ≤ g / 2 ^ 64)
    (hv : step3 g = some v) : xs (j + 3) ≤ (v : ℝ) / 2 ^ 64 := by
  unfold step3 at hv
  split at hv
  · rename_i p hp
    cases hv
    obtain ⟨hmem, hN⟩ := lookup_sound hp
    have hmem' : (p.1, p.2) ∈ tableM3 := by simpa [tabM3] using hmem
    have hxN : xs j ≤ (p.1 : ℝ) := le_trans hg (le_trans ceilUnits_ge (by exact_mod_cast hN))
    have h2 := H.three j p.1 p.2 hmem' hxN
    have hd := dm1_bound p.2
    rw [eps_eq] at h2
    set C := (ceilDiv ((DH - 2 ^ 128) * p.2) ONE : ℝ) with hC
    have key : ((g + ceilDiv ((DH - 2 ^ 128) * p.2) ONE - 3 * ONE + 3 * EPS : ℤ) : ℝ) =
        (g : ℝ) + C - 3 * 2 ^ 64 + 3 * 2 ^ 4 := by
      rw [hC]; push_cast [ONE, EPS]; ring
    rw [key]
    have : ((g : ℝ) + C - 3 * 2 ^ 64 + 3 * 2 ^ 4) / 2 ^ 64 =
        (g : ℝ) / 2 ^ 64 + C / 2 ^ 64 - 3 + 3 * (2 ^ 4 / 2 ^ 64) := by
      ring
    rw [this]
    linarith
  · cases hv

/-- Hypotheses on the three previous chain values, for position `j`. -/
def Good (xs : ℕ → ℝ) (j : ℕ) (p3 p2 : Option ℤ) (p1 : ℤ) : Prop :=
  xs j ≤ p1 / 2 ^ 64 ∧ (∀ v, p2 = some v → 1 ≤ j ∧ xs (j - 1) ≤ v / 2 ^ 64) ∧
    (∀ v, p3 = some v → 2 ≤ j ∧ xs (j - 2) ≤ v / 2 ^ 64)

theorem omin_ge {x : ℝ} {a : ℤ} {b : Option ℤ} (ha : x ≤ a / 2 ^ 64)
    (hb : ∀ v, b = some v → x ≤ v / 2 ^ 64) : x ≤ (omin a b : ℝ) / 2 ^ 64 := by
  cases b with
  | none => simpa [omin] using ha
  | some v =>
    simp only [omin]
    rcases min_choice a v with h | h <;> rw [h]
    · exact ha
    · exact hb v rfl

theorem nextVal_sound (H : ChainHyp xs) {j : ℕ} {p3 p2 : Option ℤ} {p1 : ℤ}
    (hG : Good xs j p3 p2 p1) : xs (j + 1) ≤ (nextVal p3 p2 p1 : ℝ) / 2 ^ 64 := by
  obtain ⟨h1, h2, h3⟩ := hG
  unfold nextVal
  apply omin_ge
  · apply omin_ge (step1_sound H h1)
    intro v hv
    cases hp : p2 with
    | none => simp [hp] at hv
    | some w =>
      rw [hp] at hv
      obtain ⟨hj, hw⟩ := h2 w hp
      have := step2_sound H hw hv
      have e : j - 1 + 2 = j + 1 := by omega
      rwa [e] at this
  · intro v hv
    cases hp : p3 with
    | none => simp [hp] at hv
    | some w =>
      rw [hp] at hv
      obtain ⟨hj, hw⟩ := h3 w hp
      have := step3_sound H hw hv
      have e : j - 2 + 3 = j + 1 := by omega
      rwa [e] at this

theorem go_length (p3 p2 : Option ℤ) (p1 : ℤ) (k : ℕ) : (go p3 p2 p1 k).length = k := by
  induction k generalizing p3 p2 p1 with
  | zero => rfl
  | succ k ih => simp [go, ih]

/-- Every value of `go` bounds the corresponding `xs`. -/
theorem go_sound (H : ChainHyp xs) (k : ℕ) : ∀ {j : ℕ} {p3 p2 : Option ℤ} {p1 : ℤ},
    Good xs j p3 p2 p1 → ∀ i < k, xs (j + 1 + i) ≤ ((go p3 p2 p1 k).getD i 0 : ℝ) / 2 ^ 64 := by
  induction k with
  | zero => intro _ _ _ _ _ i hi; omega
  | succ k ih =>
    intro j p3 p2 p1 hG i hi
    have hv := nextVal_sound H hG
    have hG' : Good xs (j + 1) p2 (some p1) (nextVal p3 p2 p1) := by
      refine ⟨hv, ?_, ?_⟩
      · intro v hv'; cases hv'; exact ⟨by omega, by simpa using hG.1⟩
      · intro v hv'
        obtain ⟨hj, hw⟩ := hG.2.1 v hv'
        exact ⟨by omega, by simpa using hw⟩
    rcases i with _ | i
    · simpa [go] using hv
    · have := ih hG' i (by omega)
      simp only [go, List.getD_cons_succ]
      have e : j + 1 + (i + 1) = j + 1 + 1 + i := by ring
      rw [e]; exact this

theorem list_sum_eq (l : List ℤ) : (l.sum : ℝ) = ∑ i ∈ range l.length, (l.getD i 0 : ℝ) := by
  induction l with
  | nil => simp
  | cons a l ih =>
    rw [List.length_cons, Finset.sum_range_succ', List.sum_cons, Int.cast_add, ih]
    simp [add_comm]

/-- The sum form: `Σ_{i<k} xs (j+1+i) ≤ (go …).sum / 2^64`. -/
theorem go_sum_sound (H : ChainHyp xs) (k : ℕ) {j : ℕ} {p3 p2 : Option ℤ} {p1 : ℤ}
    (hG : Good xs j p3 p2 p1) :
    ∑ i ∈ range k, xs (j + 1 + i) ≤ ((go p3 p2 p1 k).sum : ℝ) / 2 ^ 64 := by
  rw [list_sum_eq, go_length, Finset.sum_div]
  exact Finset.sum_le_sum (fun i hi => go_sound H k hG i (Finset.mem_range.mp hi))

end Collatz.Sound
