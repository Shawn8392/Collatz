import Mathlib

/-!
# The shortcut Collatz map, climbs, falls and the next local minimum

Definitions and first facts for the proof in `notes/proof_cycles.md`
(ledger tab "Proof: at least 111 minima"). For odd `n` write `n + 1 = a * 2 ^ k` with `a` odd:
`k` is the climb, the peak is `a * 3 ^ k - 1`, the fall `l` is the 2-adic valuation of the peak,
and the next local minimum is `peak / 2 ^ l`.

Status: draft, not yet compiled (no Lean toolchain in the session that wrote it).
-/

namespace Collatz

/-- The shortcut map: `T n = n / 2` for even `n`, `(3 * n + 1) / 2` for odd `n`. -/
def T (n : ℕ) : ℕ := if n % 2 = 0 then n / 2 else (3 * n + 1) / 2

/-- The 2-adic valuation (`v2 0 = 0`). `padicValNat` is computable (via `Nat.maxPowDvdDiv`),
which the evaluation checks in `TwoClimbs.lean` and `Table.lean` need. -/
abbrev v2 (n : ℕ) : ℕ := padicValNat 2 n

theorem v2_eq (n : ℕ) : v2 n = multiplicity 2 n := Nat.padicValNat_def

/-- The climb `k = v2 (n + 1)`: an odd `n` takes exactly `k` odd steps in a row. -/
def climb (n : ℕ) : ℕ := v2 (n + 1)

/-- The odd part `a` of `n + 1`, so that `n + 1 = a * 2 ^ climb n`. -/
def oddPart (n : ℕ) : ℕ := (n + 1) / 2 ^ climb n

/-- The peak `a * 3 ^ k - 1` reached at the end of the climb. -/
def peak (n : ℕ) : ℕ := oddPart n * 3 ^ climb n - 1

/-- The fall `l = v2 (peak n)`. -/
def fall (n : ℕ) : ℕ := v2 (peak n)

/-- The next local minimum `N(n) = peak n / 2 ^ fall n`. -/
def nextMin (n : ℕ) : ℕ := peak n / 2 ^ fall n

/-- `x n = log2 (n + 1)`. -/
noncomputable def x (n : ℕ) : ℝ := Real.logb 2 ((n : ℝ) + 1)

/-- `δ = log2 3`. -/
noncomputable def δ : ℝ := Real.logb 2 3

/-- The error term `ε = 2^-60` of Lemmas 3 and 6 (valid for members above `2^71`). -/
noncomputable def ε : ℝ := (2 : ℝ) ^ (-60 : ℤ)

theorem T_of_even {n : ℕ} (h : n % 2 = 0) : T n = n / 2 := by
  simp [T, h]

theorem T_of_odd {n : ℕ} (h : n % 2 = 1) : T n = (3 * n + 1) / 2 := by
  simp [T, h]

theorem T_pos {n : ℕ} (h : 0 < n) : 0 < T n := by
  unfold T
  split_ifs <;> omega

theorem iterate_T_pos {n : ℕ} (h : 0 < n) : ∀ i, 0 < T^[i] n
  | 0 => h
  | i + 1 => by
    rw [Function.iterate_succ_apply']
    exact T_pos (iterate_T_pos h i)

theorem pow_climb_dvd (n : ℕ) : 2 ^ climb n ∣ n + 1 := by
  unfold climb
  rw [v2_eq]
  exact pow_multiplicity_dvd 2 (n + 1)

theorem succ_eq_oddPart_mul (n : ℕ) : n + 1 = oddPart n * 2 ^ climb n :=
  (Nat.div_mul_cancel (pow_climb_dvd n)).symm

theorem oddPart_odd (n : ℕ) : oddPart n % 2 = 1 := by
  have h1 := succ_eq_oddPart_mul n
  have h2 : ¬ 2 ^ (climb n + 1) ∣ n + 1 := by
    unfold climb
    rw [v2_eq]
    exact pow_succ_multiplicity_not_dvd (by omega)
  by_contra h
  obtain ⟨c, hc⟩ : 2 ∣ oddPart n := Nat.dvd_of_mod_eq_zero (by omega)
  exact h2 ⟨c, by rw [h1, hc, pow_succ]; ring⟩

theorem oddPart_pos (n : ℕ) : 0 < oddPart n := by
  have := oddPart_odd n
  omega

/-- Lemma 2, integer form: `2 ^ k ≤ n + 1`. -/
theorem two_pow_climb_le (n : ℕ) : 2 ^ climb n ≤ n + 1 :=
  Nat.le_of_dvd (Nat.succ_pos n) (pow_climb_dvd n)

/-- Lemma 2: `k ≤ x(n)`. -/
theorem climb_le_x (n : ℕ) : (climb n : ℝ) ≤ x n := by
  have h := two_pow_climb_le n
  unfold x
  rw [Real.le_logb_iff_rpow_le (by norm_num) (by positivity), Real.rpow_natCast]
  exact_mod_cast h

/-- An `n` is odd exactly when its climb is positive. -/
theorem odd_iff_climb_pos {n : ℕ} : n % 2 = 1 ↔ 0 < climb n := by
  constructor
  · intro h
    unfold climb
    rw [v2_eq]
    exact one_le_multiplicity_of_dvd (by omega) (Nat.dvd_of_mod_eq_zero (by omega))
  · intro h
    have h2 : 2 ∣ n + 1 := (dvd_pow_self 2 (Nat.pos_iff_ne_zero.mp h)).trans (pow_climb_dvd n)
    omega

theorem peak_add_one (n : ℕ) : peak n + 1 = oddPart n * 3 ^ climb n := by
  have h : 0 < oddPart n * 3 ^ climb n := Nat.mul_pos (oddPart_pos n) (by positivity)
  unfold peak
  omega

theorem pow_fall_dvd (n : ℕ) : 2 ^ fall n ∣ peak n := by
  unfold fall
  rw [v2_eq]
  exact pow_multiplicity_dvd 2 (peak n)

theorem nextMin_mul (n : ℕ) : nextMin n * 2 ^ fall n = peak n := by
  unfold nextMin
  exact Nat.div_mul_cancel (pow_fall_dvd n)

end Collatz
