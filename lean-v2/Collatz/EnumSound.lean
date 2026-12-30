import Collatz.RoundSound

/-!
# Soundness of the candidate enumeration (Lemma 10)
-/

open CheckCore Finset

set_option maxRecDepth 100000

attribute [local irreducible] CheckCore.tabM CheckCore.tabM3 CheckCore.tableM CheckCore.tableM3
  CheckCore.DLO CheckCore.DHI CheckCore.LN2LO CheckCore.DH

namespace Collatz.Sound

/-- The test made at one lattice point. -/
def testAt (M : Memo) (m U : ℕ) (c : ℚ) (p q p' q' a b : ℤ) : Bool :=
  if 1 ≤ a * q + b * q' ∧ a * q + b * q' < U then
    if 0 < (a * p + b * p') * 2 ^ 300 - (a * q + b * q') * dloN ∧
        ((a * p + b * p') * 2 ^ 300 - (a * q + b * q') * dhiN) * c.den < c.num * 2 ^ 300 then
      fastRule M (a * q + b * q').toNat ((a * p + b * p') * 2 ^ 300 - (a * q + b * q') * dhiN) ||
        ruleOut m (a * q + b * q').toNat
          (((a * p + b * p') * 2 ^ 300 - (a * q + b * q') * dhiN : ℤ) / 2 ^ 300 : ℚ)
    else true
  else true

theorem scanB_sound (M : Memo) (m U : ℕ) (c : ℚ) (p q p' q' a : ℤ) :
    ∀ (n : ℕ) (b : ℤ), scanB M m U c p q p' q' a b n = true →
      ∀ b', b ≤ b' → b' < b + n → testAt M m U c p q p' q' a b' = true := by
  intro n
  induction n with
  | zero => intro b _ b' h1 h2; push_cast at h2; omega
  | succ n ih =>
    intro b h b' h1 h2
    rw [scanB, Bool.and_eq_true] at h
    rcases eq_or_lt_of_le h1 with e | lt
    · subst e
      have := h.1
      unfold testAt
      simpa using this
    · exact ih (b + 1) h.2 b' (by omega) (by push_cast at h2 ⊢; omega)

theorem scanA_sound (M : Memo) (m U : ℕ) (c : ℚ) (p q p' q' : ℤ) :
    ∀ (n : ℕ) (a : ℤ), scanA M m U c p q p' q' a n = true →
      ∀ a', a ≤ a' → a' < a + n →
        (U - 1 - a' * q) / q' < ceilDiv (1 - a' * q) q' ∨
        scanB M m U c p q p' q' a' (ceilDiv (1 - a' * q) q')
          ((U - 1 - a' * q) / q' - ceilDiv (1 - a' * q) q' + 1).toNat = true := by
  intro n
  induction n with
  | zero => intro a _ a' h1 h2; push_cast at h2; omega
  | succ n ih =>
    intro a h a' h1 h2
    rw [scanA, Bool.and_eq_true, Bool.or_eq_true] at h
    rcases eq_or_lt_of_le h1 with e | lt
    · subst e
      rcases h.1 with h' | h'
      · left; exact of_decide_eq_true h'
      · right; exact h'
    · exact ih (a + 1) h.2 a' (by omega) (by push_cast at h2 ⊢; omega)

/-- The lattice point `(a, b)` of a pair `(K, P)` in the basis `(p, q), (p', q')`. -/
theorem basis_repr {p q p' q' K P : ℤ} (hdet : p * q' - p' * q = 1 ∨ p * q' - p' * q = -1) :
    let d := p * q' - p' * q
    let a := d * (P * q' - K * p')
    let b := d * (K * p - P * q)
    a * q + b * q' = K ∧ a * p + b * p' = P := by
  intro d a b
  have hd : d * d = 1 := by rcases hdet with h | h <;> simp [d, h]
  constructor
  · have : a * q + b * q' = d * (K * (p * q' - p' * q)) := by simp only [a, b]; ring
    rw [this]; show d * (K * d) = K; rw [show d * (K * d) = K * (d * d) by ring, hd, mul_one]
  · have : a * p + b * p' = d * (P * (p * q' - p' * q)) := by simp only [a, b]; ring
    rw [this]; show d * (P * d) = P; rw [show d * (P * d) = P * (d * d) by ring, hd, mul_one]

set_option trustEvalAsAxioms true in
theorem dN_eq : (dloN : ℚ) = DLO * 2 ^ 300 ∧ (dhiN : ℚ) = DHI * 2 ^ 300 := by native_decide

theorem eAbsHi_ge (p' q' : ℤ) (hq : 0 ≤ q') : |(p' : ℝ) - q' * δ| ≤ (eAbsHi p' q' : ℝ) := by
  obtain ⟨h1, h2⟩ := delta_mem
  have lo : ((eLo p' q' : ℚ) : ℝ) ≤ (p' : ℝ) - q' * δ := by
    unfold eLo; push_cast; have : (q' : ℝ) * δ ≤ q' * DHI := mul_le_mul_of_nonneg_left h2 (by exact_mod_cast hq)
    linarith
  have hi : (p' : ℝ) - q' * δ ≤ ((eHi p' q' : ℚ) : ℝ) := by
    unfold eHi; push_cast; have : (q' : ℝ) * DLO ≤ q' * δ := mul_le_mul_of_nonneg_left h1 (by exact_mod_cast hq)
    linarith
  unfold eAbsHi rabs
  have hmax : ∀ x y : ℚ, ((max x y : ℚ) : ℝ) = max (x : ℝ) (y : ℝ) := fun x y => by
    rcases le_total x y with h | h
    · rw [max_eq_right h, max_eq_right (by exact_mod_cast h)]
    · rw [max_eq_left h, max_eq_left (by exact_mod_cast h)]
  rw [hmax]
  have ha : ∀ z : ℚ, |(z : ℝ)| = (((if z < 0 then -z else z) : ℚ) : ℝ) := by
    intro z; split_ifs with hz
    · rw [abs_of_neg (by exact_mod_cast hz)]; push_cast; ring
    · rw [abs_of_nonneg (by exact_mod_cast (not_lt.mp hz))]
  rw [← ha, ← ha, abs_le]
  constructor
  · have := neg_abs_le ((eLo p' q' : ℚ) : ℝ)
    have := le_max_left |((eLo p' q' : ℚ) : ℝ)| |((eHi p' q' : ℚ) : ℝ)|
    linarith
  · have := le_abs_self ((eHi p' q' : ℚ) : ℝ)
    have := le_max_right |((eLo p' q' : ℚ) : ℝ)| |((eHi p' q' : ℚ) : ℝ)|
    linarith

theorem ceilDiv_le_of_mul {x d b : ℤ} (hd : 0 < d) (h : x ≤ b * d) : ceilDiv x d ≤ b := by
  unfold ceilDiv
  have : -b ≤ (-x) / d := by
    rw [Int.le_ediv_iff_mul_le hd]; linarith
  omega

/-- Lemma 10: if the cycle's `(K, P)` satisfies the candidate conditions, the checker's
parts for `m` cannot all pass. -/
theorem checkPart_contra (D : CycData) (P : ℤ) {parts : ℕ} (hparts : 0 < parts)
    (hΛ : D.Λ = ((P : ℝ) - D.K * δ) * Real.log 2) (hη0 : 0 < (P : ℝ) - D.K * δ)
    (hηc : (P : ℝ) - D.K * δ < (crat D.m : ℝ)) (hK1 : 1 ≤ D.K) (hKU : D.K < ceilU D.m)
    (hall : ∀ r < parts, checkPart D.m parts r = true) : False := by
  set m := D.m
  set U := ceilU m
  set c := crat m
  set k := bestPair U c
  set A := convs.getD k (0, 0)
  set Bp := convs.getD (k + 1) (0, 0)
  set B := aBound U c Bp.1 Bp.2
  set len := (2 * B + 1).toNat
  set w := partWidth len parts
  have h0 := hall 0 hparts
  unfold checkPart at h0
  simp only [Bool.and_eq_true] at h0
  obtain ⟨⟨⟨-, -⟩, hpair⟩, -⟩ := h0
  unfold pairOK at hpair
  simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at hpair
  obtain ⟨⟨⟨hq, hq'⟩, hdet⟩, -⟩ := hpair
  -- the lattice point
  set d := A.1 * Bp.2 - Bp.1 * A.2
  set a := d * (P * Bp.2 - D.K * Bp.1)
  set b := d * (D.K * A.1 - P * A.2)
  obtain ⟨hKab, hPab⟩ := basis_repr (K := D.K) (P := P) hdet
  -- |a| < B
  have hd1 : |(d : ℝ)| = 1 := by rcases hdet with h | h <;> simp [d, h]
  have hη := hη0
  set η := (P : ℝ) - D.K * δ
  have hrep : (P * Bp.2 - D.K * Bp.1 : ℝ) = η * Bp.2 - D.K * ((Bp.1 : ℝ) - Bp.2 * δ) := by
    simp only [η]; ring
  have he' := eAbsHi_ge Bp.1 Bp.2 hq'.le
  have hKr : (D.K : ℝ) < U := by exact_mod_cast hKU
  have hq'r : (0 : ℝ) < Bp.2 := by exact_mod_cast hq'
  have habs : |(a : ℝ)| < (U : ℝ) * (eAbsHi Bp.1 Bp.2 : ℝ) + (c : ℝ) * Bp.2 := by
    have : (a : ℝ) = d * ((P : ℝ) * Bp.2 - D.K * Bp.1) := by simp only [a]; push_cast; ring
    rw [this, abs_mul, hd1, one_mul, hrep]
    calc |η * Bp.2 - D.K * ((Bp.1 : ℝ) - Bp.2 * δ)| ≤ |η * Bp.2| + |D.K * ((Bp.1 : ℝ) - Bp.2 * δ)| :=
          abs_sub _ _
      _ = η * Bp.2 + D.K * |(Bp.1 : ℝ) - Bp.2 * δ| := by
          rw [abs_of_pos (mul_pos hη hq'r), abs_mul, abs_of_nonneg (by positivity)]
      _ < c * Bp.2 + U * (eAbsHi Bp.1 Bp.2 : ℝ) := by
          have h1 : η * Bp.2 < c * Bp.2 := mul_lt_mul_of_pos_right hηc hq'r
          have h2 : (D.K : ℝ) * |(Bp.1 : ℝ) - Bp.2 * δ| ≤ U * (eAbsHi Bp.1 Bp.2 : ℝ) := by
            have hU0 : (0 : ℝ) ≤ U := by positivity
            have hE0 : (0 : ℝ) ≤ (eAbsHi Bp.1 Bp.2 : ℝ) := le_trans (abs_nonneg _) he'
            calc (D.K : ℝ) * |(Bp.1 : ℝ) - Bp.2 * δ| ≤ U * |(Bp.1 : ℝ) - Bp.2 * δ| :=
                  mul_le_mul_of_nonneg_right hKr.le (abs_nonneg _)
              _ ≤ U * (eAbsHi Bp.1 Bp.2 : ℝ) := mul_le_mul_of_nonneg_left he' hU0
          linarith
      _ = _ := by ring
  have hB : |a| < B := by
    have h1 : ((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2 : ℚ) ≤ (Rat.ceil ((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2) : ℚ) :=
      Rat.le_ceil
    have h2 : (((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2 : ℚ) : ℝ) ≤
        (((Rat.ceil ((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2) : ℤ) : ℚ) : ℝ) := by exact_mod_cast h1
    push_cast at h2
    have : (|a| : ℝ) < (Rat.ceil ((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2) : ℝ) + 1 := by
      push_cast at habs ⊢; linarith
    have : |a| < Rat.ceil ((U : ℚ) * eAbsHi Bp.1 Bp.2 + c * Bp.2) + 1 := by exact_mod_cast this
    simpa [B, aBound] using this
  -- the part containing `a`
  have hw : 0 < w := by
    simp only [w, partWidth]; apply Nat.div_pos _ hparts
    have : 1 ≤ len := by simp only [len]; have := abs_nonneg a; omega
    omega
  have hlenw : len ≤ parts * w := by
    simp only [w, partWidth]
    have := Nat.div_add_mod (len + parts - 1) parts
    have := Nat.mod_lt (len + parts - 1) hparts
    omega
  have haB : 0 ≤ a + B := by have := neg_abs_le a; omega
  have hq'B : 0 < Bp.2 := hq'
  obtain ⟨N, hN⟩ : ∃ N : ℕ, (N : ℤ) = a + B := ⟨(a + B).toNat, Int.toNat_of_nonneg haB⟩
  have hNlen : N < len := by
    have : (len : ℤ) = 2 * B + 1 := Int.toNat_of_nonneg (by have := abs_nonneg a; omega)
    have := le_abs_self a
    omega
  obtain ⟨r, hr_def⟩ : ∃ r, r = N / w := ⟨_, rfl⟩
  have hr : r < parts := by
    rw [hr_def]; exact Nat.div_lt_of_lt_mul (lt_of_lt_of_le hNlen (by rw [Nat.mul_comm]; exact hlenw))
  have hrw1 : r * w ≤ N := by rw [hr_def]; exact Nat.div_mul_le_self _ _
  have hrw2 : N < r * w + w := by rw [hr_def]; exact Nat.lt_div_mul_add hw
  have hpart := hall r hr
  unfold checkPart at hpart
  simp only [Bool.and_eq_true] at hpart
  have hscan : scanA (memoFor m) m U c A.1 A.2 Bp.1 Bp.2 (-B + ((r * w : ℕ) : ℤ)) w = true := hpart.2
  have hsA := scanA_sound _ _ _ _ _ _ _ _ w _ hscan a (by push_cast at hN ⊢; omega)
    (by push_cast at hN ⊢; omega)
  -- `b` lies in the scanned range
  have hKab' : a * A.2 + b * Bp.2 = D.K := hKab
  have hPab' : a * A.1 + b * Bp.1 = P := hPab
  have hbLo : ceilDiv (1 - a * A.2) Bp.2 ≤ b := ceilDiv_le_of_mul hq'B (by
    have : (1 : ℤ) ≤ D.K := by exact_mod_cast hK1
    linarith)
  have hbHi : b ≤ (U - 1 - a * A.2) / Bp.2 := by
    rw [Int.le_ediv_iff_mul_le hq'B]
    have : (D.K : ℤ) < U := by exact_mod_cast hKU
    linarith
  rcases hsA with hbad | hsB
  · omega
  have ht := scanB_sound _ _ _ _ _ _ _ _ _ _ _ hsB b hbLo (by
    have := Int.toNat_of_nonneg (show (0:ℤ) ≤ (U - 1 - a * A.2) / Bp.2 - ceilDiv (1 - a * A.2) Bp.2 + 1 by omega)
    omega)
  -- the test at `(a, b)` must have called the rule-outs
  unfold testAt at ht
  rw [hKab', hPab'] at ht
  obtain ⟨hd1', hd2'⟩ := dN_eq
  have hK0 : (0 : ℝ) ≤ D.K := by positivity
  obtain ⟨hδ1, hδ2⟩ := delta_mem
  have hlo_le : ((((P * 2 ^ 300 - (D.K : ℤ) * dhiN : ℤ) : ℚ) / 2 ^ 300 : ℚ) : ℝ) ≤ η := by
    have hh : ((dhiN : ℤ) : ℝ) = (DHI : ℝ) * 2 ^ 300 := by
      have := congrArg (fun q : ℚ => (q : ℝ)) hd2'; push_cast at this; exact this
    push_cast; rw [hh]
    have : (D.K : ℝ) * δ ≤ D.K * DHI := mul_le_mul_of_nonneg_left hδ2 hK0
    have e : ((P : ℝ) * 2 ^ 300 - D.K * (DHI * 2 ^ 300)) / 2 ^ 300 = P - D.K * DHI := by field_simp
    rw [e]; simp only [η]; linarith
  have hhi_pos : 0 < P * 2 ^ 300 - (D.K : ℤ) * dloN := by
    have hh : ((dloN : ℤ) : ℝ) = (DLO : ℝ) * 2 ^ 300 := by
      have := congrArg (fun q : ℚ => (q : ℝ)) hd1'; push_cast at this; exact this
    have h3 : (0 : ℝ) < (P : ℝ) * 2 ^ 300 - D.K * ((dloN : ℤ) : ℝ) := by
      rw [hh]
      have : (D.K : ℝ) * DLO ≤ D.K * δ := mul_le_mul_of_nonneg_left hδ1 hK0
      have h4 : (0 : ℝ) < P - D.K * DLO := by simp only [η] at hη; linarith
      have e : (P : ℝ) * 2 ^ 300 - D.K * (DLO * 2 ^ 300) = 2 ^ 300 * (P - D.K * DLO) := by ring
      rw [e]; exact mul_pos (by positivity) h4
    have : ((P * 2 ^ 300 - (D.K : ℤ) * dloN : ℤ) : ℝ) > 0 := by push_cast; exact h3
    exact_mod_cast this
  have hlo_c : (P * 2 ^ 300 - (D.K : ℤ) * dhiN) * c.den < c.num * 2 ^ 300 := by
    have h4 : ((((P * 2 ^ 300 - (D.K : ℤ) * dhiN : ℤ) : ℚ) / 2 ^ 300 : ℚ) : ℝ) < (c : ℝ) :=
      lt_of_le_of_lt hlo_le hηc
    have h5 : (((P * 2 ^ 300 - (D.K : ℤ) * dhiN : ℤ) : ℚ) / 2 ^ 300 : ℚ) < c := by exact_mod_cast h4
    have hden : (0 : ℚ) < c.den := by exact_mod_cast c.den_pos
    rw [div_lt_iff₀ (by positivity)] at h5
    have : (c : ℚ) = c.num / c.den := (Rat.num_div_den c).symm
    rw [this, div_mul_eq_mul_div, lt_div_iff₀ hden] at h5
    exact_mod_cast h5
  rw [if_pos ⟨by exact_mod_cast hK1, by exact_mod_cast hKU⟩, if_pos ⟨hhi_pos, hlo_c⟩, Bool.or_eq_true] at ht
  set e := P * 2 ^ 300 - (D.K : ℤ) * dhiN
  have hlam : ((((e : ℚ) / 2 ^ 300 : ℚ) * LN2LO : ℚ) : ℝ) ≤ D.Λ := by
    obtain ⟨hl, -, -, hl0⟩ := log_two_gt_LN2LO
    rw [hΛ]
    push_cast at hlo_le ⊢
    rcases le_or_gt 0 ((e : ℝ) / 2 ^ 300) with h | h
    · calc (e : ℝ) / 2 ^ 300 * (LN2LO : ℝ) ≤ η * LN2LO := mul_le_mul_of_nonneg_right hlo_le hl0.le
        _ ≤ η * Real.log 2 := mul_le_mul_of_nonneg_left hl hη.le
    · have : (e : ℝ) / 2 ^ 300 * (LN2LO : ℝ) < 0 := mul_neg_of_neg_of_pos h hl0
      have : 0 < η * Real.log 2 := mul_pos hη (Real.log_pos (by norm_num))
      linarith
  have hKn : ((D.K : ℤ)).toNat = D.K := Int.toNat_natCast _
  rw [hKn] at ht
  rcases ht with ht | ht
  · exact fastRule_sound D (lo := 71 * 1024) (by simpa using hlam) ht
  · exact ruleOut_sound D hlam ht

end Collatz.Sound
