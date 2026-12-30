import Collatz.Cycle
import Collatz.Table
import Collatz.Table3

/-!
# Main theorem: no cycle with at most 129 local minima

Inputs, as in the notes (§1):
* (B) `BarinaVerified`: every `0 < n < 2^71` reaches 1 (Barina 2025).
* (L) `LaurentBound`: Laurent's 2008 lower bound for `|b2 log 3 - b1 log 2|`.
* (C) `TableCorrect` and `Table3Correct`: every point of `table` is an upper bound for `M`,
  and every point of `table3` one for `M3`.

The proof of `main` combines Lemmas 4, 5, 8, 9 and 10 with the exact check done by
`proof/verify_cycles3.py` (through its fast driver `proof/verify_cycles3_fast.py`). To formalize it, the checker has to be ported to Lean (integer
arithmetic only) as a `Bool`-valued function `check : ℕ → Bool`, proved sound
(`check m = true → no m-cycle`), and run with `native_decide` for each `m ≤ 129`.

Status: compiles; `main` is `sorry`.
-/

namespace Collatz

/-- Input (C): each tabulated value bounds `M` from above. -/
def TableCorrect : Prop := ∀ p ∈ table, M p.1 ≤ p.2

/-- Input (C), three climbs: each tabulated value bounds `M3` from above. -/
def Table3Correct : Prop := ∀ p ∈ table3, M3 p.1 ≤ p.2

/-- The trivial cycle is excluded by `Cycle.avoids_one`: for the shortcut map it is `1 → 2 → 1`. -/
example : T 1 = 2 ∧ T 2 = 1 := by decide

/-- **Main theorem.** Under (B), (L) and (C), every `T`-cycle other than `1 → 2 → 1`
has at least 130 local minima. -/
theorem main (hB : BarinaVerified) (hL : LaurentBound) (hC : TableCorrect)
    (hC3 : Table3Correct) (c : Cycle) : 130 ≤ c.numMinima := by
  sorry

/-- Corollary in Hercher's terms: there is no Collatz `m`-cycle with `m ≤ 129`. -/
theorem no_small_cycle (hB : BarinaVerified) (hL : LaurentBound) (hC : TableCorrect)
    (hC3 : Table3Correct) (c : Cycle) : ¬ c.numMinima ≤ 129 := by
  have := main hB hL hC hC3 c
  omega

end Collatz
