import Collatz.GoSound

/-!
# Soundness of `round`, `ruleOut` and `fastRule` (Lemmas 8 and 9)

`CycData` packages what a cycle with `m` local minima gives: the minima `n j`, `K`, `Λ`.
-/

open CheckCore Finset

set_option maxRecDepth 100000

attribute [local irreducible] CheckCore.tabM CheckCore.tabM3 CheckCore.tableM CheckCore.tableM3
  CheckCore.DLO CheckCore.DHI CheckCore.LN2LO CheckCore.DH

namespace Collatz.Sound

/-- What the checker uses about an `m`-cycle. -/
structure CycData where
  m : ℕ
  K : ℕ
  n : ℕ → ℕ
  Λ : ℝ
  hm : 1 ≤ m
  hn0 : ∀ j, n 0 ≤ n j
  hLO : LO ≤ n 0
  hK : (K : ℝ) ≤ ∑ j ∈ range m, x (n j)
  hΛ : Λ < ∑ j ∈ range m, 1 / (n j : ℝ)
  hΛpos : 0 < Λ
  chain : ChainHyp (fun j => x (n j))

variable (D : CycData)

theorem CycData.n_pos (j : ℕ) : 0 < D.n j := by
  have := D.hn0 j; have := D.hLO; unfold LO at *; omega

theorem x_nonneg (k : ℕ) : 0 ≤ x k := by
  unfold x; apply Real.logb_nonneg (by norm_num); have : (0:ℝ) ≤ k := by positivity
  linarith

/-- `x n ≤ logb 2 H` whenever `n + 1 ≤ H`. -/
theorem x_le_logb {k H : ℕ} (h : k + 1 ≤ H) : x k ≤ Real.logb 2 H := by
  unfold x
  apply Real.logb_le_logb_of_le (by norm_num) (by positivity)
  exact_mod_cast h

/-- `logb 2 H < X / 1024` when `H^1024 < 2^X`. -/
theorem logb_lt_of_pow_lt {H X : ℕ} (hH : 1 ≤ H) (h : H ^ 1024 < 2 ^ X) :
    Real.logb 2 H < (X : ℝ) / 1024 := by
  have hH' : (0 : ℝ) < H := by exact_mod_cast hH
  have h' : ((H : ℝ)) ^ 1024 < (2 : ℝ) ^ X := by exact_mod_cast h
  have := Real.logb_lt_logb (b := 2) (by norm_num) (by positivity) h'
  rw [Real.logb_pow, Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at this
  push_cast at this
  linarith

theorem x0of_sound {k H : ℕ} (h : k + 1 ≤ H) : x k < (x0of H : ℝ) / 2 ^ 64 := by
  have hH : 1 ≤ H := by omega
  have hp : H ^ 1024 < 2 ^ (Nat.log2 (H ^ 1024) + 1) := Nat.lt_log2_self
  have := logb_lt_of_pow_lt hH hp
  have e : ((x0of H : ℤ) : ℝ) / 2 ^ 64 = ((Nat.log2 (H ^ 1024) + 1 : ℕ) : ℝ) / 1024 := by
    unfold x0of; push_cast; ring
  rw [e]
  exact lt_of_le_of_lt (x_le_logb h) this

/-- The main chain bounds every `x(n_j)`, and the first one strictly. -/
theorem chain_sound {X0 : ℤ} (h0 : x (D.n 0) < (X0 : ℝ) / 2 ^ 64) :
    (∀ i < D.m, x (D.n i) ≤ ((chain X0 D.m).getD i 0 : ℝ) / 2 ^ 64) ∧
    (D.K : ℝ) < ((chain X0 D.m).sum : ℝ) / 2 ^ 64 := by
  have hG : Good (fun j => x (D.n j)) 0 none none X0 := ⟨h0.le, by simp, by simp⟩
  constructor
  · intro i hi
    rcases i with _ | i
    · simpa [chain] using h0.le
    · have := go_sound D.chain (D.m - 1) hG i (by omega)
      simp only [chain, List.getD_cons_succ]
      simpa [Nat.add_comm] using this
  · have hs := go_sum_sound D.chain (D.m - 1) hG
    have e : D.m = (D.m - 1) + 1 := by have := D.hm; omega
    have hK := D.hK
    rw [e, Finset.sum_range_succ'] at hK
    simp only [chain, List.sum_cons]
    rw [Int.cast_add, add_div]
    have : ∑ i ∈ range (D.m - 1), x (D.n (i + 1)) = ∑ i ∈ range (D.m - 1), x (D.n (0 + 1 + i)) := by
      apply Finset.sum_congr rfl; intro i _; congr 2; ring
    rw [this] at hK
    linarith

theorem getD_toArray (l : List ℤ) (i : ℕ) : l.toArray.getD i 0 = l.getD i 0 := by
  simp only [Array.getD, List.getD, List.size_toArray, List.getElem_toArray]
  split_ifs with h
  · rw [List.getElem?_eq_getElem h]; rfl
  · rw [List.getElem?_eq_none (by omega)]; rfl

/-- Soundness of `target`: a positive result `t` means `x(n_J) > t`. -/
theorem target_sound {X0 : ℤ} (h0 : x (D.n 0) < (X0 : ℝ) / 2 ^ 64) {J : ℕ} (hJ1 : 1 ≤ J)
    (hJm : J < D.m) {S : ℤ} (hS : S = ∑ j ∈ range J, (chain X0 D.m).getD j 0)
    {t : ℕ} (ht : target (chain X0 D.m).toArray J D.m (D.K * ONE - S) = t) (ht1 : 1 ≤ t) :
    (t : ℝ) < x (D.n J) := by
  set G := (chain X0 D.m).toArray
  set need := (D.K : ℤ) * ONE - S
  -- the bisection only returns values with tailSum < need
  have key : tailSum G J D.m (t * ONE) < need := by
    unfold target at ht
    split_ifs at ht with h1 h2
    · omega
    · rw [← ht]; exact h2
    · push Not at h1
      have inv : ∀ fuel (lo hi : ℕ), (lo = 0 ∨ tailSum G J D.m (lo * ONE) < need) →
          (bis G J D.m need lo hi fuel = 0 ∨
            tailSum G J D.m (bis G J D.m need lo hi fuel * ONE) < need) := by
        intro fuel
        induction fuel with
        | zero => intro lo hi h; simpa [bis] using h
        | succ f ih =>
          intro lo hi h
          unfold bis
          split_ifs with c1 c2
          · exact ih _ _ (Or.inr c2)
          · exact ih _ _ h
          · exact h
      rcases inv 10 0 200 (Or.inl rfl) with h | h
      · rw [ht] at h; omega
      · rwa [ht] at h
  by_contra hle
  push Not at hle
  -- restart the chain at `n_J` with `x(n_J) ≤ t`
  have hcs := (chain_sound D h0).1
  have hGd : ∀ i, i < D.m → G.getD i 0 = (chain X0 D.m).getD i 0 := fun i _ => getD_toArray _ _
  have hG : Good (fun j => x (D.n j)) J (if 2 ≤ J then some (G.getD (J - 2) 0) else none)
      (some (G.getD (J - 1) 0)) (t * ONE) := by
    refine ⟨?_, ?_, ?_⟩
    · have : ((t * ONE : ℤ) : ℝ) / 2 ^ 64 = t := by push_cast [ONE]; ring
      rw [this]; exact hle
    · intro v hv; cases hv
      refine ⟨hJ1, ?_⟩
      rw [hGd _ (by omega)]; exact hcs _ (by omega)
    · intro v hv
      split_ifs at hv with h2
      · cases hv; refine ⟨h2, ?_⟩
        rw [hGd _ (by omega)]; exact hcs _ (by omega)
  have htail := go_sum_sound D.chain (D.m - 1 - J) hG
  -- K ≤ Σ_{j<J} + Σ_{j ≥ J}
  have hK := D.hK
  have split : ∑ j ∈ range D.m, x (D.n j) =
      ∑ j ∈ range J, x (D.n j) + (x (D.n J) + ∑ i ∈ range (D.m - 1 - J), x (D.n (J + 1 + i))) := by
    have e : D.m = J + (1 + (D.m - 1 - J)) := by omega
    conv_lhs => rw [e, Finset.sum_range_add, Finset.sum_range_add, Finset.sum_range_one]
    simp only [Nat.add_zero]
    congr 2
    apply Finset.sum_congr rfl; intro i _; congr 2; ring
  have hpre : ∑ j ∈ range J, x (D.n j) ≤ (S : ℝ) / 2 ^ 64 := by
    rw [hS]; push_cast; rw [Finset.sum_div]
    exact Finset.sum_le_sum (fun j hj => hcs j (by have := Finset.mem_range.mp hj; omega))
  set T : ℤ := (go (if 2 ≤ J then some (G.getD (J - 2) 0) else none) (some (G.getD (J - 1) 0))
    (t * ONE) (D.m - 1 - J)).sum with hT
  have hkey : (t : ℤ) * ONE + T < D.K * ONE - S := by
    have := key; unfold tailSum at this; simpa [List.sum_cons, hT] using this
  have hkey' : (t : ℝ) * 2 ^ 64 + T < D.K * 2 ^ 64 - S := by
    have : (((t : ℤ) * ONE + T : ℤ) : ℝ) < ((D.K * ONE - S : ℤ) : ℝ) := by exact_mod_cast hkey
    push_cast [ONE] at this; linarith
  have h64 : (0:ℝ) < 2 ^ 64 := by positivity
  have hT' : ∑ i ∈ range (D.m - 1 - J), x (D.n (J + 1 + i)) ≤ (T : ℝ) / 2 ^ 64 := htail
  rw [split] at hK
  have : (D.K : ℝ) * 2 ^ 64 ≤ S + t * 2 ^ 64 + T := by
    have e1 := (le_div_iff₀ h64).mp hpre
    have e2 := (le_div_iff₀ h64).mp hT'
    nlinarith
  linarith

theorem sum_split_first (f : ℕ → ℝ) {m : ℕ} (hm : 1 ≤ m) :
    ∑ j ∈ range m, f j = f 0 + ∑ i ∈ Ico 1 m, f i := by
  rw [Finset.range_eq_Ico, Finset.sum_eq_sum_Ico_succ_bot (by omega)]

/-- The loop of Lemma 9: `Σ_{1 ≤ i < m} 1/n_i ≤ A/n_0 + E` at the end. -/
theorem roundLoop_sound {X0 : ℤ} (h0 : x (D.n 0) < (X0 : ℝ) / 2 ^ 64) :
    ∀ (fuel J : ℕ) (S : ℤ) (A : ℕ) (E : ℚ), J + fuel = D.m + 1 → 1 ≤ J → J ≤ D.m →
      S = ∑ j ∈ range (J - 1), (chain X0 D.m).getD j 0 →
      ∑ i ∈ Ico 1 J, 1 / (D.n i : ℝ) ≤ (A : ℝ) / (D.n 0 : ℝ) + (E : ℝ) →
      ∑ i ∈ Ico 1 D.m, 1 / (D.n i : ℝ) ≤
        ((roundLoop D.m D.K (chain X0 D.m).toArray J S A E fuel).1 : ℝ) / (D.n 0 : ℝ) +
        ((roundLoop D.m D.K (chain X0 D.m).toArray J S A E fuel).2 : ℝ) := by
  intro fuel
  induction fuel with
  | zero => intro J S A E h1 h2 h3; omega
  | succ f ih =>
    intro J S A E hf hJ1 hJm hS hsum
    have hn0 : (0 : ℝ) < D.n 0 := by exact_mod_cast D.n_pos 0
    rw [roundLoop]
    by_cases hJ : J < D.m
    · rw [if_pos hJ]
      have hS' : S + (chain X0 D.m).toArray.getD (J - 1) 0 = ∑ j ∈ range J, (chain X0 D.m).getD j 0 := by
        rw [getD_toArray, hS]
        have e : J = (J - 1) + 1 := by omega
        conv_rhs => rw [e, Finset.sum_range_succ]
      have hstep : ∑ i ∈ Ico 1 (J + 1), 1 / (D.n i : ℝ) =
          ∑ i ∈ Ico 1 J, 1 / (D.n i : ℝ) + 1 / (D.n J : ℝ) := Finset.sum_Ico_succ_top hJ1 _
      split_ifs with ht
      · apply ih _ _ _ _ (by omega) (by omega) (by omega) (by simpa using hS')
        rw [hstep]
        have : 1 / (D.n J : ℝ) ≤ 1 / (D.n 0 : ℝ) :=
          one_div_le_one_div_of_le hn0 (by exact_mod_cast D.hn0 J)
        push_cast; rw [add_div]; linarith
      · set t := target (chain X0 D.m).toArray J D.m (D.K * ONE - (S + (chain X0 D.m).toArray.getD (J - 1) 0))
        have hlt := target_sound D h0 hJ1 hJ hS' (t := t) rfl (by omega)
        have hpow : (2 : ℝ) ^ t ≤ D.n J := by
          unfold x at hlt
          rw [Real.lt_logb_iff_rpow_lt (by norm_num) (by positivity), Real.rpow_natCast] at hlt
          have : (2 : ℕ) ^ t < D.n J + 1 := by exact_mod_cast hlt
          exact_mod_cast (show 2 ^ t ≤ D.n J by omega)
        apply ih _ _ _ _ (by omega) (by omega) (by omega) (by simpa using hS')
        rw [hstep]
        have : 1 / (D.n J : ℝ) ≤ 1 / (2 : ℝ) ^ t := one_div_le_one_div_of_le (by positivity) hpow
        push_cast; linarith
    · rw [if_neg hJ]
      have : J = D.m := by omega
      subst this
      simpa using hsum

theorem ceil_toNat_ge {q : ℚ} {k : ℕ} (h : (k : ℝ) < (q : ℝ)) : k + 1 ≤ (Rat.ceil q).toNat := by
  have hq : (k : ℚ) < q := by exact_mod_cast h
  have : ((k : ℤ) : ℚ) < q := by exact_mod_cast hq
  have h2 : (k : ℤ) < Rat.ceil q := Rat.lt_ceil_iff.mpr this
  omega

/-- Soundness of one round. -/
theorem round_sound {lam hi : ℚ} (hlam : (lam : ℝ) ≤ D.Λ) (hhi : (D.n 0 : ℝ) < hi) :
    ∀ r, CheckCore.round D.m D.K lam hi = r → match r with
      | none => False
      | some hi2 => (D.n 0 : ℝ) < hi2 := by
  intro r hr
  have hH := ceil_toNat_ge hhi
  have h0 := x0of_sound hH
  obtain ⟨-, hKlt⟩ := chain_sound D h0
  have hn0 : (0 : ℝ) < D.n 0 := by exact_mod_cast D.n_pos 0
  unfold CheckCore.round at hr
  simp only at hr
  split_ifs at hr with c1 c2 c3
  · -- chain sum
    have : (((chain (x0of (Rat.ceil hi).toNat) D.m).sum : ℤ) : ℝ) ≤ ((D.K * ONE : ℤ) : ℝ) := by
      exact_mod_cast c1
    have e : ((D.K * ONE : ℤ) : ℝ) = (D.K : ℝ) * 2 ^ 64 := by push_cast [ONE]; ring
    rw [e] at this
    have h64 : (0:ℝ) < 2 ^ 64 := by positivity
    have := (lt_div_iff₀ h64).mp hKlt
    subst hr; simp only; linarith
  · subst hr; exact hhi
  · -- smallest member below LO
    subst hr; simp only
    set rr := roundLoop D.m D.K (chain (x0of (Rat.ceil hi).toNat) D.m).toArray 1 0 0 0 D.m
    have hL := roundLoop_sound D h0 D.m 1 0 0 0 (by ring) le_rfl D.hm (by simp) (by simp)
    have hΛ := D.hΛ
    rw [sum_split_first _ D.hm] at hΛ
    have hlt : (lam : ℝ) - rr.2 > 0 := by
      have : ¬ (lam ≤ rr.2) := c2
      have : rr.2 < lam := lt_of_not_ge this
      have : (rr.2 : ℝ) < lam := by exact_mod_cast this
      linarith
    have key : (D.n 0 : ℝ) < (1 + rr.1) / ((lam : ℝ) - rr.2) := by
      rw [lt_div_iff₀ hlt]
      have e : (D.n 0 : ℝ) * (D.Λ - rr.2) < 1 + rr.1 := by
        have : D.Λ - rr.2 < 1 / (D.n 0 : ℝ) + (rr.1 : ℝ) / (D.n 0 : ℝ) := by linarith
        calc (D.n 0 : ℝ) * (D.Λ - rr.2) < (D.n 0 : ℝ) * (1 / (D.n 0 : ℝ) + (rr.1 : ℝ) / (D.n 0 : ℝ)) :=
              mul_lt_mul_of_pos_left this hn0
          _ = 1 + rr.1 := by field_simp
      nlinarith
    have : ((1 + rr.1 : ℚ) / (lam - rr.2) : ℚ) ≤ (LO : ℚ) := c3
    have : ((((1 + rr.1 : ℚ) / (lam - rr.2) : ℚ)) : ℝ) ≤ ((LO : ℕ) : ℝ) := by exact_mod_cast this
    push_cast at this
    have hLO : ((LO : ℕ) : ℝ) ≤ D.n 0 := by exact_mod_cast D.hLO
    linarith
  · subst hr; simp only
    set rr := roundLoop D.m D.K (chain (x0of (Rat.ceil hi).toNat) D.m).toArray 1 0 0 0 D.m
    have hL := roundLoop_sound D h0 D.m 1 0 0 0 (by ring) le_rfl D.hm (by simp) (by simp)
    have hΛ := D.hΛ
    rw [sum_split_first _ D.hm] at hΛ
    have hlt : (lam : ℝ) - rr.2 > 0 := by
      have : ¬ (lam ≤ rr.2) := c2
      have : rr.2 < lam := lt_of_not_ge this
      have : (rr.2 : ℝ) < lam := by exact_mod_cast this
      linarith
    have key : (D.n 0 : ℝ) < (1 + rr.1) / ((lam : ℝ) - rr.2) := by
      rw [lt_div_iff₀ hlt]
      have e : (D.n 0 : ℝ) * (D.Λ - rr.2) < 1 + rr.1 := by
        have : D.Λ - rr.2 < 1 / (D.n 0 : ℝ) + (rr.1 : ℝ) / (D.n 0 : ℝ) := by linarith
        calc (D.n 0 : ℝ) * (D.Λ - rr.2) < (D.n 0 : ℝ) * (1 / (D.n 0 : ℝ) + (rr.1 : ℝ) / (D.n 0 : ℝ)) :=
              mul_lt_mul_of_pos_left this hn0
          _ = 1 + rr.1 := by field_simp
      nlinarith
    push_cast
    exact lt_min hhi key

theorem n0_lt_m_div : (D.n 0 : ℝ) < D.m / D.Λ := by
  have hn0 : (0 : ℝ) < D.n 0 := by exact_mod_cast D.n_pos 0
  have h1 : ∑ j ∈ range D.m, 1 / (D.n j : ℝ) ≤ D.m / (D.n 0 : ℝ) := by
    calc ∑ j ∈ range D.m, 1 / (D.n j : ℝ) ≤ ∑ j ∈ range D.m, 1 / (D.n 0 : ℝ) := by
          apply Finset.sum_le_sum; intro j _
          exact one_div_le_one_div_of_le hn0 (by exact_mod_cast D.hn0 j)
      _ = D.m / (D.n 0 : ℝ) := by rw [Finset.sum_const, Finset.card_range, nsmul_eq_mul]; ring
  have hΛ := lt_of_lt_of_le D.hΛ h1
  rw [lt_div_iff₀ D.hΛpos]; rw [lt_div_iff₀ hn0] at hΛ; linarith

theorem ruleLoop_sound {lam : ℚ} (hlam : (lam : ℝ) ≤ D.Λ) :
    ∀ fuel (hi : ℚ), (D.n 0 : ℝ) < hi → ruleLoop D.m D.K lam hi fuel = true → False := by
  intro fuel
  induction fuel with
  | zero => intro hi _ h; simp [ruleLoop] at h
  | succ f ih =>
    intro hi hhi h
    rw [ruleLoop] at h
    have hr := round_sound D hlam hhi _ rfl
    split at h
    · rename_i heq; rw [heq] at hr; exact hr
    · rename_i hi2 heq
      rw [heq] at hr
      split_ifs at h
      · exact ih hi2 hr h

/-- Soundness of `ruleOut`: it never rules out a candidate that a cycle realises. -/
theorem ruleOut_sound {e : ℚ} (he : ((e * LN2LO : ℚ) : ℝ) ≤ D.Λ) (h : ruleOut D.m D.K e = true) :
    False := by
  unfold ruleOut at h
  split_ifs at h with c
  have hpos : (0 : ℝ) < ((e * LN2LO : ℚ) : ℝ) := by
    have : (0 : ℚ) < e * LN2LO := lt_of_not_ge c
    exact_mod_cast this
  apply ruleLoop_sound D he 20 _ _ h
  have := n0_lt_m_div D
  have h2 : (D.m : ℝ) / D.Λ ≤ D.m / ((e * LN2LO : ℚ) : ℝ) :=
    div_le_div_of_nonneg_left (by positivity) hpos he
  push_cast at h2 ⊢
  linarith

theorem pow_le_ceil_mul (a b : ℕ) (hb : 0 < b) : a ≤ (a + b - 1) / b * b := by
  have h1 := Nat.div_add_mod (a + b - 1) b
  have h2 := Nat.mod_lt (a + b - 1) hb
  have : b * ((a + b - 1) / b) = (a + b - 1) / b * b := Nat.mul_comm _ _
  omega

theorem powUp_sound : ∀ (k h s X : ℕ), X ≤ h * 2 ^ s →
    X ^ (2 ^ k) ≤ (powUp h s k).1 * 2 ^ (powUp h s k).2 := by
  intro k
  induction k with
  | zero => intro h s X hX; simpa [powUp] using hX
  | succ k ih =>
    intro h s X hX
    have hsq : X ^ 2 ≤ h * h * 2 ^ (2 * s) := by
      calc X ^ 2 ≤ (h * 2 ^ s) ^ 2 := Nat.pow_le_pow_left hX 2
        _ = h * h * 2 ^ (2 * s) := by ring
    have e : X ^ 2 ^ (k + 1) = (X ^ 2) ^ 2 ^ k := by rw [← pow_mul, ← pow_succ']
    rw [e, powUp]
    dsimp only
    split_ifs with ht
    · apply ih
      set t := Nat.log2 (h * h) + 1 - 192
      have := pow_le_ceil_mul (h * h) (2 ^ t) (by positivity)
      calc X ^ 2 ≤ h * h * 2 ^ (2 * s) := hsq
        _ ≤ (h * h + 2 ^ t - 1) / 2 ^ t * 2 ^ t * 2 ^ (2 * s) := Nat.mul_le_mul_right _ this
        _ = _ := by rw [pow_add]; ring
    · exact ih _ _ _ hsq

theorem x0up_sound (H : ℕ) : H ^ 1024 < 2 ^ x0up H := by
  have h := powUp_sound 10 H 0 H (by simp)
  unfold x0up
  simp only
  have h2 : (powUp H 0 10).1 < 2 ^ (Nat.log2 (powUp H 0 10).1 + 1) := Nat.lt_log2_self
  calc H ^ 1024 = H ^ (2 ^ 10) := by norm_num
    _ ≤ (powUp H 0 10).1 * 2 ^ (powUp H 0 10).2 := h
    _ < 2 ^ (Nat.log2 (powUp H 0 10).1 + 1) * 2 ^ (powUp H 0 10).2 :=
        Nat.mul_lt_mul_of_pos_right h2 (by positivity)
    _ = _ := by rw [← pow_add]

theorem memo_get (m lo n i : ℕ) : (mkMemo m lo n).get i = chainSum m i := by
  unfold Memo.get mkMemo
  simp only
  split_ifs with h
  · simp only [Array.getElem_ofFn]; congr 1; omega
  · rfl

set_option trustEvalAsAxioms true in
theorem ln2N_eq : (ln2N : ℚ) = LN2LO * 2 ^ 200 ∧ 0 < ln2N := by native_decide

/-- Soundness of the fast path. -/
theorem fastRule_sound {lo n : ℕ} {e : ℤ}
    (he : (((e : ℚ) / 2 ^ 300 * LN2LO : ℚ) : ℝ) ≤ D.Λ)
    (h : fastRule (mkMemo D.m lo n) D.K e = true) : False := by
  unfold fastRule at h
  split_ifs at h with c
  have he0 : (0 : ℝ) < e := by exact_mod_cast lt_of_not_ge c
  obtain ⟨hl1, hl2⟩ := ln2N_eq
  have hl2' : (0 : ℝ) < ln2N := by exact_mod_cast hl2
  have hl1' : ((LN2LO : ℚ) : ℝ) = (ln2N : ℝ) / 2 ^ 200 := by
    have : ((ln2N : ℚ) : ℝ) = ((LN2LO * 2 ^ 200 : ℚ) : ℝ) := by rw [hl1]
    push_cast at this; rw [this]; field_simp
  set H := (ceilDiv ((mkMemo D.m lo n).m * 2 ^ 500) (e * ln2N)).toNat
  have hm : (mkMemo D.m lo n).m = D.m := rfl
  -- n_0 < m / lam = m 2^500 / (e ln2N) ≤ ceilDiv
  have hlam : (((e : ℚ) / 2 ^ 300 * LN2LO : ℚ) : ℝ) = (e : ℝ) * ln2N / 2 ^ 500 := by
    rw [Rat.cast_mul, Rat.cast_div, Rat.cast_intCast, hl1', Rat.cast_pow, Rat.cast_ofNat]
    field_simp
  rw [hlam] at he
  have hpos : (0 : ℝ) < (e : ℝ) * ln2N / 2 ^ 500 := by positivity
  have h1 := n0_lt_m_div D
  have h2 : (D.m : ℝ) / D.Λ ≤ D.m / ((e : ℝ) * ln2N / 2 ^ 500) :=
    div_le_div_of_nonneg_left (by positivity) hpos he
  have he0' : (0 : ℤ) < e := lt_of_not_ge c
  have hc := ceilDiv_ge ((D.m : ℤ) * 2 ^ 500) (e * ln2N) (mul_pos he0' hl2)
  have e3 : ((((D.m : ℤ) * 2 ^ 500 : ℤ) : ℝ) / ((e * ln2N : ℤ) : ℝ)) = D.m / ((e : ℝ) * ln2N / 2 ^ 500) := by
    push_cast; field_simp
  rw [e3] at hc
  have hlt : (D.n 0 : ℝ) < (ceilDiv ((D.m : ℤ) * 2 ^ 500) (e * ln2N) : ℝ) := by linarith
  have hH : D.n 0 + 1 ≤ H := by
    have : (D.n 0 : ℤ) < ceilDiv ((D.m : ℤ) * 2 ^ 500) (e * ln2N) := by exact_mod_cast hlt
    simp only [H, hm]; omega
  -- x(n_0) < x0up H / 1024
  have hx := lt_of_le_of_lt (x_le_logb hH) (logb_lt_of_pow_lt (by omega) (x0up_sound H))
  have h0 : x (D.n 0) < (((x0up H * 2 ^ 54 : ℕ) : ℤ) : ℝ) / 2 ^ 64 := by
    have : ((((x0up H * 2 ^ 54 : ℕ) : ℤ) : ℝ)) / 2 ^ 64 = (x0up H : ℝ) / 1024 := by push_cast; ring
    rw [this]; exact hx
  obtain ⟨-, hK⟩ := chain_sound D h0
  simp only at h
  rw [memo_get] at h
  unfold chainSum at h
  have h' : ((chain ((x0up H * 2 ^ 54 : ℕ) : ℤ) D.m).sum : ℝ) ≤ ((D.K * ONE : ℤ) : ℝ) := by
    exact_mod_cast of_decide_eq_true h
  have e4 : ((D.K * ONE : ℤ) : ℝ) = (D.K : ℝ) * 2 ^ 64 := by push_cast [ONE]; ring
  rw [e4] at h'
  have h64 : (0:ℝ) < 2 ^ 64 := by positivity
  have := (lt_div_iff₀ h64).mp hK
  linarith

end Collatz.Sound
