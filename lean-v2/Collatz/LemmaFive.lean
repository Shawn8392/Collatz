import Collatz.EnumSound
import Collatz.Cycle

/-!
# Lemma 5: the ceiling `K < U(m)` (Laurent's bound and the convergents of `δ`)
-/

open CheckCore Finset Real

set_option maxRecDepth 100000

attribute [local irreducible] CheckCore.tabM CheckCore.tabM3 CheckCore.tableM CheckCore.tableM3
  CheckCore.DLO CheckCore.DHI CheckCore.LN2LO CheckCore.DH

namespace Collatz.Sound

set_option trustEvalAsAxioms true in
theorem consts2 : (69 : ℚ) / 100 ≤ LN2LO ∧ LN2LO ≤ L2HI ∧ DHI ≤ DHI64 := by native_decide

theorem xs_le_geom (D : CycData) : ∀ j, x (D.n j) ≤ δ ^ j * x (D.n 0) := by
  intro j
  induction j with
  | zero => simp
  | succ j ih =>
    have h1 := D.chain.one j
    have hε : ε ≤ 1 := by unfold ε; norm_num
    have hd := delta_pos
    calc x (D.n (j + 1)) ≤ δ * x (D.n j) := by linarith
      _ ≤ δ * (δ ^ j * x (D.n 0)) := mul_le_mul_of_nonneg_left ih hd.le
      _ = δ ^ (j + 1) * x (D.n 0) := by ring

theorem geomHi_cast (m : ℕ) : ((geomHi m : ℚ) : ℝ) = ∑ j ∈ range m, ((DHI64 : ℚ) : ℝ) ^ j := by
  unfold geomHi
  induction m with
  | zero => simp
  | succ m ih =>
    rw [List.range_succ, List.map_append, List.sum_append, Rat.cast_add, ih, Finset.sum_range_succ]
    simp

theorem delta_le_DHI64 : δ ≤ ((DHI64 : ℚ) : ℝ) := by
  have := consts2.2.2
  exact le_trans delta_mem.2 (by exact_mod_cast this)

theorem K_le_geom (D : CycData) : (D.K : ℝ) ≤ x (D.n 0) * ((geomHi D.m : ℚ) : ℝ) := by
  refine le_trans D.hK ?_
  rw [geomHi_cast, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro j _
  have hx0 := x_nonneg (D.n 0)
  calc x (D.n j) ≤ δ ^ j * x (D.n 0) := xs_le_geom D j
    _ ≤ ((DHI64 : ℚ) : ℝ) ^ j * x (D.n 0) :=
        mul_le_mul_of_nonneg_right (pow_le_pow_left₀ delta_pos.le delta_le_DHI64 j) hx0
    _ = _ := by ring

theorem geomHi_pos (m : ℕ) (hm : 1 ≤ m) : (0 : ℝ) < ((geomHi m : ℚ) : ℝ) := by
  rw [geomHi_cast]
  have h0 : (0 : ℝ) < ((DHI64 : ℚ) : ℝ) := lt_of_lt_of_le delta_pos delta_le_DHI64
  apply Finset.sum_pos (fun j _ => pow_pos h0 j) ⟨0, Finset.mem_range.mpr hm⟩

/-- The basis argument: for `1 ≤ K < q'` the error `|P - Kδ|` is at least `|q δ - p|`. -/
theorem eta_ge {p q p' q' K P : ℤ} (hdet : p * q' - p' * q = 1 ∨ p * q' - p' * q = -1)
    (hq : 0 < q) (hK1 : 1 ≤ K) (hKq : K < q')
    (hsign : ((p : ℝ) - q * δ) * ((p' : ℝ) - q' * δ) < 0) (hη : 0 < (P : ℝ) - K * δ) :
    |(p : ℝ) - q * δ| ≤ (P : ℝ) - K * δ := by
  obtain ⟨hK, hP⟩ := basis_repr (K := K) (P := P) hdet
  set d := p * q' - p' * q
  set a := d * (P * q' - K * p')
  set b := d * (K * p - P * q)
  set e := (p : ℝ) - q * δ
  set e' := (p' : ℝ) - q' * δ
  have hrep : (P : ℝ) - K * δ = a * e + b * e' := by
    have hK' : (K : ℝ) = a * q + b * q' := by exact_mod_cast hK.symm
    have hP' : (P : ℝ) = a * p + b * p' := by exact_mod_cast hP.symm
    rw [hK', hP']; simp only [e, e']; ring
  rw [hrep] at hη ⊢
  rcases lt_trichotomy b 0 with hb | hb | hb
  · rcases lt_trichotomy a 0 with ha | ha | ha
    · exfalso; have : a * q + b * q' < 0 := by nlinarith
      omega
    · exfalso; rw [ha] at hK
      have : (0 : ℤ) * q + b * q' < 0 := by nlinarith
      omega
    · -- a > 0, b < 0: both terms have the sign of `e`
      have ha' : (1 : ℝ) ≤ a := by exact_mod_cast ha
      have hb' : (b : ℝ) < 0 := by exact_mod_cast hb
      rcases lt_or_gt_of_ne (show e ≠ 0 by intro h; rw [h] at hsign; simp at hsign) with he | he
      · have : 0 < e' := by nlinarith
        nlinarith [abs_of_neg he]
      · have : e' < 0 := by nlinarith
        rw [abs_of_pos he]; nlinarith
  · rw [hb] at hK hη ⊢
    have ha : 1 ≤ a := by
      by_contra h; push Not at h
      have : a * q ≤ 0 := by nlinarith
      omega
    have ha' : (1 : ℝ) ≤ a := by exact_mod_cast ha
    simp only [Int.cast_zero, zero_mul, add_zero] at hη ⊢
    have he : 0 < e := by nlinarith
    rw [abs_of_pos he]; nlinarith
  · rcases lt_trichotomy a 0 with ha | ha | ha
    · -- a < 0, b > 0
      have ha' : (a : ℝ) ≤ -1 := by exact_mod_cast (show a ≤ -1 by omega)
      have hb' : (0 : ℝ) < b := by exact_mod_cast hb
      rcases lt_or_gt_of_ne (show e ≠ 0 by intro h; rw [h] at hsign; simp at hsign) with he | he
      · have : 0 < e' := by nlinarith
        rw [abs_of_neg he]; nlinarith
      · have : e' < 0 := by nlinarith
        rw [abs_of_pos he]; nlinarith
    · exfalso; rw [ha] at hK
      have : b * q' ≥ q' := by nlinarith
      omega
    · exfalso
      have : a * q + b * q' ≥ q' + 1 := by nlinarith
      omega

/-- `eAbsLo` bounds `|p - q δ|` below once `pairOK` certifies the signs. -/
theorem eAbsLo_le {i : ℕ} (h : pairOK i = true) :
    let A := convs.getD i (0, 0)
    let Bp := convs.getD (i + 1) (0, 0)
    ((eAbsLo A.1 A.2 : ℚ) : ℝ) ≤ |(A.1 : ℝ) - A.2 * δ| ∧
    ((A.1 : ℝ) - A.2 * δ) * ((Bp.1 : ℝ) - Bp.2 * δ) < 0 ∧ 0 < A.2 ∧ 0 < Bp.2 ∧
    (A.1 * Bp.2 - Bp.1 * A.2 = 1 ∨ A.1 * Bp.2 - Bp.1 * A.2 = -1) := by
  intro A Bp
  unfold pairOK at h
  simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨hq, hq'⟩, hdet⟩, hs⟩ := h
  obtain ⟨hδ1, hδ2⟩ := delta_mem
  have hA0 : (0 : ℝ) ≤ A.2 := by exact_mod_cast hq.le
  have hB0 : (0 : ℝ) ≤ Bp.2 := by exact_mod_cast hq'.le
  have lo : ∀ (p q : ℤ), (0 : ℝ) ≤ q → ((eLo p q : ℚ) : ℝ) ≤ (p : ℝ) - q * δ := by
    intro p q hq0; unfold eLo; push_cast
    have := mul_le_mul_of_nonneg_left hδ2 hq0; linarith
  have hi : ∀ (p q : ℤ), (0 : ℝ) ≤ q → (p : ℝ) - q * δ ≤ ((eHi p q : ℚ) : ℝ) := by
    intro p q hq0; unfold eHi; push_cast
    have := mul_le_mul_of_nonneg_left hδ1 hq0; linarith
  refine ⟨?_, ?_, hq, hq', hdet⟩
  · unfold eAbsLo
    split_ifs with h1
    · have h1' : (0 : ℝ) < ((eLo A.1 A.2 : ℚ) : ℝ) := by exact_mod_cast h1
      have := lo A.1 A.2 hA0
      rw [abs_of_pos (by linarith)]; exact this
    · rcases hs with ⟨h2, -⟩ | ⟨h2, -⟩
      · exact absurd h2 h1
      · have h2' : ((eHi A.1 A.2 : ℚ) : ℝ) < 0 := by exact_mod_cast h2
        have := hi A.1 A.2 hA0
        rw [abs_of_neg (by linarith)]; push_cast; linarith
  · rcases hs with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · have h1' : (0 : ℝ) < ((eLo A.1 A.2 : ℚ) : ℝ) := by exact_mod_cast h1
      have h2' : ((eHi Bp.1 Bp.2 : ℚ) : ℝ) < 0 := by exact_mod_cast h2
      have := lo A.1 A.2 hA0; have := hi Bp.1 Bp.2 hB0
      exact mul_neg_of_pos_of_neg (by linarith) (by linarith)
    · have h1' : ((eHi A.1 A.2 : ℚ) : ℝ) < 0 := by exact_mod_cast h1
      have h2' : (0 : ℝ) < ((eLo Bp.1 Bp.2 : ℚ) : ℝ) := by exact_mod_cast h2
      have := hi A.1 A.2 hA0; have := lo Bp.1 Bp.2 hB0
      exact mul_neg_of_neg_of_pos (by linarith) (by linarith)

theorem log_three_gt_one : 1 < Real.log 3 := by
  rw [Real.lt_log_iff_exp_lt (by norm_num)]
  have := Real.exp_one_lt_d9; linarith

theorem log_sq_bound {c0 t : ℝ} (hc : 2 ≤ c0) (ht : 1 ≤ t) : (c0 + Real.log t) ^ 2 ≤ c0 ^ 2 * t := by
  have hs : 1 ≤ Real.sqrt t := by rw [Real.one_le_sqrt]; exact ht
  have hl : Real.log t ≤ 2 * (Real.sqrt t - 1) := by
    have h1 := Real.log_le_sub_one_of_pos (show 0 < Real.sqrt t by linarith)
    rw [Real.log_sqrt (by linarith)] at h1
    linarith
  have hl0 : 0 ≤ Real.log t := Real.log_nonneg ht
  have h2 : c0 + Real.log t ≤ c0 * Real.sqrt t := by nlinarith
  have h3 : (c0 * Real.sqrt t) ^ 2 = c0 ^ 2 * t := by
    rw [mul_pow, Real.sq_sqrt (by linarith)]
  rw [← h3]
  exact pow_le_pow_left₀ (by linarith) h2 2

/-- Lemma 5(i): Laurent's bound rules out `K ≥ Q`. -/
theorem K_lt_Q (D : CycData) (P : ℤ) (hL : LaurentBound) (hP : 0 < P)
    (hΛ : D.Λ = ((P : ℝ) - D.K * δ) * Real.log 2) (hηc : (P : ℝ) - D.K * δ < (crat D.m : ℝ))
    (hlaur : laurentOK D.m = true) : D.K < Qof D.m := by
  unfold laurentOK at hlaur
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hlaur
  obtain ⟨⟨⟨⟨⟨h5Q, h2m⟩, hc10⟩, hcrat⟩, hQ20⟩, hmain⟩ := hlaur
  set Q := Qof D.m
  set nQ := Nat.log2 (5 * Q) + 1
  set nM := Nat.log2 (2 * D.m) + 1
  set c0 : ℚ := (nQ : ℚ) * L2HI + 38 / 100
  by_contra hKQ
  push Not at hKQ
  obtain ⟨hl2lo, hl2hi, hl32, hlpos⟩ := log_two_gt_LN2LO
  obtain ⟨h69, hLL, -⟩ := consts2
  have h69' : (69 / 100 : ℝ) ≤ (LN2LO : ℝ) := by
    have := (Rat.cast_le (K := ℝ)).mpr h69; push_cast at this; exact this
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hlog3 := log_three_gt_one
  have hQ : (0 : ℝ) < Q := by exact_mod_cast (show 0 < Q by omega)
  have hKr : (Q : ℝ) ≤ D.K := by exact_mod_cast hKQ
  have hQ20' : (20 : ℝ) ≤ Q := by exact_mod_cast hQ20
  have hK20 : (20 : ℝ) ≤ D.K := by linarith
  set t : ℝ := D.K / Q
  have ht : 1 ≤ t := by rw [le_div_iff₀ hQ]; linarith
  have hKt : (D.K : ℝ) = Q * t := by simp only [t]; field_simp
  -- Laurent
  have hδl : δ * Real.log 2 = Real.log 3 := by
    unfold δ Real.logb; field_simp
  have hPnat : ((P.toNat : ℕ) : ℝ) = P := by
    have := Int.toNat_of_nonneg hP.le; exact_mod_cast this
  have hb1 : 0 < P.toNat := by omega
  have hb2r : (0 : ℝ) < D.K := by linarith
  have hb2 : 0 < D.K := by exact_mod_cast hb2r
  have hLa := hL P.toNat D.K hb1 hb2
  rw [hPnat] at hLa
  have habs : |(D.K : ℝ) * Real.log 3 - P * Real.log 2| = D.Λ := by
    rw [hΛ, ← hδl]
    have : (D.K : ℝ) * (δ * Real.log 2) - P * Real.log 2 = -(((P : ℝ) - D.K * δ) * Real.log 2) := by ring
    rw [this, abs_neg, abs_of_pos (by rw [← hΛ]; exact D.hΛpos)]
  rw [habs] at hLa
  -- bound the max
  have hcrat1 : (crat D.m : ℝ) < 1 := by exact_mod_cast hcrat
  have hPlt : (P : ℝ) < D.K * δ + 1 := by linarith
  have hb' : (P : ℝ) / Real.log 3 + D.K ≤ 2.5 * D.K := by
    have e1 : (P : ℝ) / Real.log 3 ≤ (D.K * δ + 1) / Real.log 3 :=
      div_le_div_of_nonneg_right hPlt.le (by linarith)
    have e2 : ((D.K : ℝ) * δ + 1) / Real.log 3 = D.K / Real.log 2 + 1 / Real.log 3 := by
      rw [← hδl]; have hd := delta_pos.ne'; have hl := hlog2.ne'; field_simp
    have e3 : (D.K : ℝ) / Real.log 2 ≤ D.K / (69 / 100) :=
      div_le_div_of_nonneg_left (by linarith) (by norm_num) (by linarith)
    have e4 : 1 / Real.log 3 ≤ 1 := by rw [div_le_one (by linarith)]; linarith
    linarith
  have hb'pos : (0 : ℝ) < (P : ℝ) / Real.log 3 + D.K := by
    have : (0 : ℝ) < P := by exact_mod_cast hP
    positivity
  have hlogb' : Real.log ((P : ℝ) / Real.log 3 + D.K) ≤ (nQ : ℝ) * L2HI + Real.log t := by
    have e1 := Real.log_le_log hb'pos hb'
    have e2 : Real.log (2.5 * (D.K : ℝ)) = Real.log (2.5 * Q) + Real.log t := by
      rw [hKt, ← mul_assoc, Real.log_mul (by positivity) (by linarith)]
    have e3 : Real.log (2.5 * (Q : ℝ)) ≤ nQ * Real.log 2 := by
      rw [← Real.log_pow]
      apply Real.log_le_log (by positivity)
      have : (5 * Q : ℕ) < 2 ^ nQ := h5Q
      have : (5 * (Q : ℝ)) < 2 ^ nQ := by exact_mod_cast this
      linarith
    have e4 : (nQ : ℝ) * Real.log 2 ≤ nQ * L2HI := mul_le_mul_of_nonneg_left hl2hi (by positivity)
    linarith
  have hc0r : ((c0 : ℚ) : ℝ) = (nQ : ℝ) * L2HI + 38 / 100 := by simp only [c0]; push_cast; ring
  have hc10' : (10 : ℝ) ≤ ((c0 : ℚ) : ℝ) := by exact_mod_cast hc10
  have hlt0 : 0 ≤ Real.log t := Real.log_nonneg ht
  have hM : max (Real.log ((P : ℝ) / Real.log 3 + D.K) + 0.38) 10 ≤ ((c0 : ℚ) : ℝ) + Real.log t := by
    apply max_le
    · rw [hc0r]; norm_num; linarith
    · linarith
  have hM0 : 0 ≤ max (Real.log ((P : ℝ) / Real.log 3 + D.K) + 0.38) 10 := le_trans (by norm_num) (le_max_right _ _)
  have hM2 : (max (Real.log ((P : ℝ) / Real.log 3 + D.K) + 0.38) 10) ^ 2 ≤ ((c0 : ℚ) : ℝ) ^ 2 * t :=
    le_trans (pow_le_pow_left₀ hM0 hM 2) (log_sq_bound (by linarith) ht)
  have hlog3hi : Real.log 3 ≤ (L2HI : ℝ) + L32HI := by rw [log3_eq]; linarith
  have hnegl : -Real.log D.Λ ≤ 25.2 * ((L2HI : ℝ) + L32HI) * (((c0 : ℚ) : ℝ) ^ 2 * t) := by
    have : 25.2 * Real.log 3 * (max (Real.log ((P : ℝ) / Real.log 3 + D.K) + 0.38) 10) ^ 2 ≤
        25.2 * ((L2HI : ℝ) + L32HI) * (((c0 : ℚ) : ℝ) ^ 2 * t) := by
      apply mul_le_mul (mul_le_mul_of_nonneg_left hlog3hi (by norm_num)) hM2 (by positivity)
      have : (0 : ℝ) ≤ L2HI := by linarith
      have : (0 : ℝ) ≤ L32HI := le_trans (Real.log_nonneg (by norm_num)) hl32
      positivity
    linarith
  -- x(n_0) < log2 (2m/Λ)
  have hn0 := n0_lt_m_div D
  have hn1 : (1 : ℝ) ≤ D.n 0 := by exact_mod_cast D.n_pos 0
  have hmpos : (0 : ℝ) < D.m := by exact_mod_cast D.hm
  have hx0 : x (D.n 0) < (Real.log (2 * D.m) - Real.log D.Λ) / Real.log 2 := by
    unfold x Real.logb
    rw [div_lt_div_iff_of_pos_right hlog2, ← Real.log_div (by positivity) D.hΛpos.ne']
    apply Real.log_lt_log (by positivity)
    have : (D.m : ℝ) / D.Λ ≥ 1 := by linarith
    have e : 2 * (D.m : ℝ) / D.Λ = 2 * (D.m / D.Λ) := by ring
    rw [e]; linarith
  have hlogm : Real.log (2 * D.m) < nM * Real.log 2 := by
    rw [← Real.log_pow]
    apply Real.log_lt_log (by positivity)
    have : (2 * D.m : ℕ) < 2 ^ nM := h2m
    exact_mod_cast this
  set R : ℝ := ((nM : ℝ) * L2HI + 25.2 * ((L2HI : ℝ) + L32HI) * ((c0 : ℚ) : ℝ) ^ 2) / LN2LO
  have hxR : x (D.n 0) < t * R := by
    refine lt_of_lt_of_le hx0 ?_
    have hnum : Real.log (2 * D.m) - Real.log D.Λ ≤ t * ((nM : ℝ) * L2HI +
        25.2 * ((L2HI : ℝ) + L32HI) * ((c0 : ℚ) : ℝ) ^ 2) := by
      have : (nM : ℝ) * Real.log 2 ≤ t * (nM * L2HI) := by
        have h1 := mul_le_mul_of_nonneg_left hl2hi (show (0:ℝ) ≤ nM by positivity)
        have hL0 : (0 : ℝ) ≤ L2HI := by linarith
        have h2 : (nM : ℝ) * L2HI ≤ t * (nM * L2HI) :=
          le_mul_of_one_le_left (mul_nonneg (by positivity) hL0) ht
        linarith
      nlinarith
    have hnum0 : 0 ≤ t * ((nM : ℝ) * L2HI + 25.2 * ((L2HI : ℝ) + L32HI) * ((c0 : ℚ) : ℝ) ^ 2) := by
      have : (0 : ℝ) ≤ L32HI := le_trans (Real.log_nonneg (by norm_num)) hl32
      have : (0 : ℝ) ≤ L2HI := by linarith
      positivity
    calc (Real.log (2 * D.m) - Real.log D.Λ) / Real.log 2
        ≤ t * ((nM : ℝ) * L2HI + 25.2 * ((L2HI : ℝ) + L32HI) * ((c0 : ℚ) : ℝ) ^ 2) / Real.log 2 :=
          div_le_div_of_nonneg_right hnum hlog2.le
      _ ≤ t * ((nM : ℝ) * L2HI + 25.2 * ((L2HI : ℝ) + L32HI) * ((c0 : ℚ) : ℝ) ^ 2) / LN2LO :=
          div_le_div_of_nonneg_left hnum0 hlpos hl2lo
      _ = t * R := by simp only [R]; ring
  have hmain' : ((geomHi D.m : ℚ) : ℝ) * R ≤ Q := by
    have := hmain
    have h' : (((geomHi D.m * ((nM : ℚ) * L2HI + 252 / 10 * (L2HI + L32HI) * c0 * c0) / LN2LO : ℚ)) : ℝ) ≤
        ((Q : ℕ) : ℝ) := by exact_mod_cast this
    have e : (((geomHi D.m * ((nM : ℚ) * L2HI + 252 / 10 * (L2HI + L32HI) * c0 * c0) / LN2LO : ℚ)) : ℝ) =
        ((geomHi D.m : ℚ) : ℝ) * R := by simp only [R]; push_cast; ring
    rw [e] at h'; exact h'
  have hg := geomHi_pos D.m D.hm
  have hKg := K_le_geom D
  have : (D.K : ℝ) < Q * t := by
    calc (D.K : ℝ) ≤ x (D.n 0) * ((geomHi D.m : ℚ) : ℝ) := hKg
      _ < t * R * ((geomHi D.m : ℚ) : ℝ) := mul_lt_mul_of_pos_right hxR hg
      _ = t * (((geomHi D.m : ℚ) : ℝ) * R) := by ring
      _ ≤ t * Q := mul_le_mul_of_nonneg_left hmain' (by linarith)
      _ = Q * t := by ring
  linarith

theorem eAbsLo_pos {i : ℕ} (h : pairOK i = true) :
    0 < eAbsLo (convs.getD i (0, 0)).1 (convs.getD i (0, 0)).2 := by
  unfold pairOK at h
  simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at h
  unfold eAbsLo
  split_ifs with h1
  · exact h1
  · rcases h.2 with h2 | h2
    · exact absurd h2.1 h1
    · linarith [h2.1]

theorem eta_ge_conv (D : CycData) (P : ℤ) (hP : 0 < P)
    (hη0 : 0 < (P : ℝ) - D.K * δ) (hK1 : 1 ≤ D.K) (hKQ : D.K < Qof D.m)
    (hc : ceilOK D.m = true) :
    (((eAbsLo (convs.getD (qIndex (Qof D.m)) (0, 0)).1
        (convs.getD (qIndex (Qof D.m)) (0, 0)).2 : ℚ)) : ℝ) ≤ (P : ℝ) - D.K * δ := by
  unfold ceilOK at hc
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hc
  obtain ⟨⟨hp, _⟩, hlt⟩ := hc
  obtain ⟨h1, h2, h3, h4, h5⟩ := eAbsLo_le hp
  refine le_trans h1 ?_
  have hKq : ((D.K : ℕ) : ℤ) < (convs.getD (qIndex (Qof D.m) + 1) (0, 0)).2 := by
    have : ((D.K : ℕ) : ℤ) < ((Qof D.m : ℕ) : ℤ) := by exact_mod_cast hKQ
    omega
  have := eta_ge (K := (D.K : ℤ)) (P := P) h5 h3 (by exact_mod_cast hK1) hKq h2 (by push_cast; exact hη0)
  push_cast at this
  exact this

theorem K_lt_ceilU (D : CycData) (P : ℤ) (hL : LaurentBound) (hP : 0 < P)
    (hΛ : D.Λ = ((P : ℝ) - D.K * δ) * Real.log 2) (hη0 : 0 < (P : ℝ) - D.K * δ)
    (hηc : (P : ℝ) - D.K * δ < (crat D.m : ℝ)) (hK1 : 1 ≤ D.K)
    (hlaur : laurentOK D.m = true) (hc : ceilOK D.m = true) : D.K < ceilU D.m := by
  have hKQ := K_lt_Q D P hL hP hΛ hηc hlaur
  have hη := eta_ge_conv D P hP hη0 hK1 hKQ hc
  have hp : pairOK (qIndex (Qof D.m)) = true := by
    unfold ceilOK at hc; simp only [Bool.and_eq_true, decide_eq_true_eq] at hc; exact hc.1.1
  set A := convs.getD (qIndex (Qof D.m)) (0, 0) with hA
  have hpos : (0 : ℝ) < ((eAbsLo A.1 A.2 : ℚ) : ℝ) := by exact_mod_cast eAbsLo_pos hp
  obtain ⟨hl2, -, -, hl0⟩ := log_two_gt_LN2LO
  set e := ((eAbsLo A.1 A.2 : ℚ) : ℝ)
  set l := ((LN2LO : ℚ) : ℝ)
  have hlam : e * l ≤ D.Λ := by
    rw [hΛ]
    calc e * l ≤ ((P : ℝ) - D.K * δ) * l := mul_le_mul_of_nonneg_right hη hl0.le
      _ ≤ _ := mul_le_mul_of_nonneg_left hl2 hη0.le
  have hel : 0 < e * l := mul_pos hpos hl0
  have hn0 : (D.n 0 : ℝ) < ((hiU D.m : ℚ) : ℝ) := by
    have e1 : ((hiU D.m : ℚ) : ℝ) = (D.m : ℝ) / (e * l) := by
      show (((D.m : ℚ) / (eAbsLo A.1 A.2 * LN2LO) : ℚ) : ℝ) = _
      push_cast; rfl
    rw [e1]
    calc (D.n 0 : ℝ) < D.m / D.Λ := n0_lt_m_div D
      _ ≤ D.m / (e * l) := div_le_div_of_nonneg_left (by positivity) hel hlam
  have hH := ceil_toNat_ge hn0
  set H := (Rat.ceil (hiU D.m)).toNat + 1 with hHdef
  have hH' : D.n 0 + 1 ≤ H := by omega
  have hX : H ^ 1024 < 2 ^ (Nat.log2 (H ^ 1024) + 1) := Nat.lt_log2_self
  have hx := lt_of_le_of_lt (x_le_logb hH') (logb_lt_of_pow_lt (by omega) hX)
  have hg := geomHi_pos D.m D.hm
  have hK := K_le_geom D
  have hlt : (D.K : ℝ) < ((((((Nat.log2 (H ^ 1024) + 1 : ℕ) : ℚ) / 1024) * geomHi D.m : ℚ)) : ℝ) := by
    push_cast
    calc (D.K : ℝ) ≤ x (D.n 0) * ((geomHi D.m : ℚ) : ℝ) := hK
      _ < _ := mul_lt_mul_of_pos_right (by push_cast at hx; exact hx) hg
  have := ceil_toNat_ge hlt
  show D.K < (Rat.ceil ((((Nat.log2 (H ^ 1024) + 1 : Nat) : Rat) / 1024) * geomHi D.m)).toNat
  omega

end Collatz.Sound
