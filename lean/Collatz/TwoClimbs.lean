import Collatz.Block

/-!
# Two climbs in a row: the table `M N` (Lemmas 6 and 7)

`M N` is the largest `k(n) + k(N(n))` over odd `n < 2^N`. `Mres N` computes the same number by
the residue method of Lemma 7: an odd `n < 2^N` with climb `k0` is `a * 2^k0 - 1` with `a < 2^s`,
`s = max (N - k0) 1`, and the second climb is controlled by `r = (1 - 2^l) * 3^(-k0)` (2-adic).

The table used by the proof goes to `N = 797,738` and was computed in Python
(`blocker_search.py`, `fast_two_rise_max`). Here we check `M = Mres` for small `N` by evaluation;
`Mres_eq_M` (the content of Lemma 7) is stated with `sorry`.

Status: draft, not yet compiled.
-/

namespace Collatz

/-- `M N`: the largest climb sum `k(n) + k(N(n))` over odd `n < 2^N` (brute force). -/
def M (N : ℕ) : ℕ :=
  ((Finset.range (2 ^ N)).filter (fun n => n % 2 = 1)).sup (fun n => climb n + climb (nextMin n))

/-- Lowest set bit of `r` at a position in `[s, B)`; `B` if there is none. -/
def lowBitFrom (r s B : ℕ) : ℕ :=
  ((List.range B).filter (fun i => s ≤ i && r.testBit i)).headD B

/-- `3^(-k0) mod 2^B`. -/
def inv3pow (k0 B : ℕ) : ℕ := ((3 ^ k0 : ZMod (2 ^ B))⁻¹).val

/-- Lemma 7: `M N` from residues. For each climb `k0` and fall `l`, the longest second climb is
`j(k0, l) - l`, where `j` is the lowest 1-bit of `r = (1 - 2^l) * 3^(-k0)` at or above bit `s`. -/
def Mres (N : ℕ) : ℕ :=
  (List.range' 1 N).foldl (fun acc k0 =>
    let B := 2 * N + 2 * k0 + 10
    let s := max (N - k0) 1
    let u := inv3pow k0 B
    (List.range' 1 (N + k0 + 2)).foldl (fun acc l =>
      let r := ((2 ^ B + 1 - 2 ^ l) * u) % 2 ^ B
      let j := lowBitFrom r s B
      if l + 1 ≤ j then max acc (k0 + j - l) else acc) acc) 0

/-- Lemma 7 for all `N` (paper proof in the notes, §4). -/
theorem Mres_eq_M (N : ℕ) (hN : 1 ≤ N) : Mres N = M N := by
  sorry

set_option trustEvalAsAxioms true in
/-- Lemma 7 checked by evaluation for `1 ≤ N ≤ 12` (`2^12` odd starts). -/
theorem Mres_eq_M_small : (List.range' 1 12).all (fun N => Mres N == M N) = true := by
  native_decide

set_option trustEvalAsAxioms true in
/-- The first values (brute force in Python: 2, 3, 4, 5, 7, 8, 8, 10, 10, 11, 13, 18). -/
theorem M_values : (List.range' 1 12).map M = [2, 3, 4, 5, 7, 8, 8, 10, 10, 11, 13, 18] := by
  native_decide

/-- Lemma 6, integer core: for odd `n < 2^N`, `k(n) + k(N(n)) ≤ M N`. -/
theorem climb_add_le_M {N n : ℕ} (hn : n % 2 = 1) (hlt : n < 2 ^ N) :
    climb n + climb (nextMin n) ≤ M N := by
  unfold M
  exact Finset.le_sup (f := fun n => climb n + climb (nextMin n))
    (Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hlt, hn⟩)

/-- `M` is monotone (any odd `n < 2^N` is also `< 2^(N+1)`). -/
theorem M_mono : Monotone M := by
  intro a b hab
  unfold M
  apply Finset.sup_mono
  intro n hn
  simp only [Finset.mem_filter, Finset.mem_range] at hn ⊢
  exact ⟨lt_of_lt_of_le hn.1 (Nat.pow_le_pow_right (by norm_num) hab), hn.2⟩

end Collatz
