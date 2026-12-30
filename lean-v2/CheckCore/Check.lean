import CheckCore.Tables

/-!
# The cycle checker, as a Lean program

Integer port of `proof/verify_cycles3.py` (Lemmas 8, 9, 10). Chain values are integers in units of
`2^-64`, rounded up. Soundness is proved in `CheckSound.lean`.
-/

namespace CheckCore

def ONE : Int := 2 ^ 64
def EPS : Int := 2 ^ 4
/-- `δ ≤ DH / 2^128`. -/
def DLO : Rat := (3228625635110068989684518266672256925583904980084612329292259150592278566319105834716494604 : Int) / (2 ^ 300 : Nat)
def DHI : Rat := (3228625635110068989684518266672256925583904980084612329292259150592278566319105834716494605 : Int) / (2 ^ 300 : Nat)
def DH : Int := Rat.ceil (DHI * (2 ^ 128 : Nat))
/-- `LN2LO ≤ log 2` (checked in `Delta.lean`). -/
def LN2LO : Rat := (1113844574712631719546256151097547306333272293549090750737802 : Int) / (2 ^ 200 : Nat)

def ceilDiv (a : Int) (d : Int) : Int := -((-a) / d)

def tabM : Array (Nat × Nat) := tableM.toArray
def tabM3 : Array (Nat × Nat) := tableM3.toArray

/-- Some table point `(N', v)` with `N ≤ N'` (the smallest one, by binary search). -/
def lookup (t : Array (Nat × Nat)) (N : Nat) : Option (Nat × Nat) :=
  let rec go (lo hi : Nat) (fuel : Nat) : Nat :=
    match fuel with
    | 0 => hi
    | fuel + 1 =>
      if lo < hi then
        let mid := (lo + hi) / 2
        if N ≤ (t.getD mid (0, 0)).1 then go lo mid fuel else go (mid + 1) hi fuel
      else hi
  let i := go 0 t.size 64
  match t[i]? with
  | some p => if N ≤ p.1 then some p else none
  | none => none

/-- `Rat.ceil (g / 2^64)` as a natural number (`0` for `g ≤ 0`). -/
def ceilUnits (g : Int) : Nat := (ceilDiv g ONE).toNat

def step1 (g : Int) : Int := ceilDiv (DH * g) (2 ^ 128) - ONE + EPS

def step2 (g : Int) : Option Int :=
  match lookup tabM (ceilUnits g) with
  | some p => some (g + ceilDiv ((DH - 2 ^ 128) * p.2) ONE - 2 * ONE + 2 * EPS)
  | none => none

def step3 (g : Int) : Option Int :=
  match lookup tabM3 (ceilUnits g) with
  | some p => some (g + ceilDiv ((DH - 2 ^ 128) * p.2) ONE - 3 * ONE + 3 * EPS)
  | none => none

def omin (a : Int) : Option Int → Int
  | some b => min a b
  | none => a

/-- Next chain value from the three previous ones (`p3`, `p2` may be absent). -/
def nextVal (p3 p2 : Option Int) (p1 : Int) : Int :=
  omin (omin (step1 p1) (p2.bind step2)) (p3.bind step3)

/-- `k` further chain values. -/
def go (p3 p2 : Option Int) (p1 : Int) : Nat → List Int
  | 0 => []
  | k + 1 => let v := nextVal p3 p2 p1; v :: go p2 (some p1) v k

/-- Main chain `G_0, …, G_(m-1)` from `X0`. -/
def chain (X0 : Int) (m : Nat) : List Int := X0 :: go none none X0 (m - 1)

/-- Tail sum from `J` with `x(n_J) ≤ y`. -/
def tailSum (G : Array Int) (J m : Nat) (y : Int) : Int :=
  (y :: go (if 2 ≤ J then some (G.getD (J - 2) 0) else none) (some (G.getD (J - 1) 0)) y (m - 1 - J)).sum

/-- Bisection step for `target`. -/
def bis (G : Array Int) (J m : Nat) (need : Int) : Nat → Nat → Nat → Nat
  | lo, _, 0 => lo
  | lo, hi, fuel + 1 =>
    if lo + 1 < hi then
      if tailSum G J m ((lo + hi) / 2 * ONE) < need then bis G J m need ((lo + hi) / 2) hi fuel
      else bis G J m need lo ((lo + hi) / 2) fuel
    else lo

/-- Largest `t ≤ 200` (by bisection) with `tailSum (t·2^64) < need`; `0` if none found. -/
def target (G : Array Int) (J m : Nat) (need : Int) : Nat :=
  if need ≤ 0 ∨ need ≤ tailSum G J m 0 then 0
  else if tailSum G J m (200 * ONE) < need then 200
  else bis G J m need 0 200 10

/-- `bitlen (H^1024) * 2^54 ≥ 2^64 log2 H`. -/
def x0of (H : Nat) : Int := ((Nat.log2 (H ^ 1024) + 1) * 2 ^ 54 : Nat)

def LO : Nat := 2 ^ 71 + 1

/-- The loop of Lemma 9 over `J = 1, …, m-1`: counts `A` and sums `E`. -/
def roundLoop (m K : Nat) (G : Array Int) : Nat → Int → Nat → Rat → Nat → Nat × Rat
  | _, _, A, E, 0 => (A, E)
  | J, S, A, E, fuel + 1 =>
    if J < m then
      if target G J m (K * ONE - (S + G.getD (J - 1) 0)) ≤ 71 then
        roundLoop m K G (J + 1) (S + G.getD (J - 1) 0) (A + 1) E fuel
      else
        roundLoop m K G (J + 1) (S + G.getD (J - 1) 0) A
          (E + 1 / 2 ^ target G J m (K * ONE - (S + G.getD (J - 1) 0))) fuel
    else (A, E)

/-- One round of Lemma 9 from `n_0 < hi`: returns `none` if ruled out, else the new bound. -/
def round (m K : Nat) (lam hi : Rat) : Option Rat :=
  let Gl := chain (x0of (Rat.ceil hi).toNat) m
  if Gl.sum ≤ K * ONE then none
  else
    let r := roundLoop m K Gl.toArray 1 0 0 0 m
    if lam ≤ r.2 then some hi
    else if (1 + r.1 : Rat) / (lam - r.2) ≤ LO then none
    else some (min hi ((1 + r.1 : Rat) / (lam - r.2)))

/-- Repeat `round` while the bound for `n_0` drops. -/
def ruleLoop (m K : Nat) (lam : Rat) : Rat → Nat → Bool
  | _, 0 => false
  | hi, fuel + 1 =>
    match round m K lam hi with
    | none => true
    | some hi2 => if hi2 < hi then ruleLoop m K lam hi2 fuel else false

/-- `true` if the candidate `(K, η > etaLo)` is ruled out for `m`. -/
def ruleOut (m K : Nat) (etaLo : Rat) : Bool :=
  if etaLo * LN2LO ≤ 0 then false
  else ruleLoop m K (etaLo * LN2LO) (m / (etaLo * LN2LO)) 20

end CheckCore

namespace CheckCore

/-- Partial quotients shared by all of `[lo, hi]`. -/
def cfPrefix : Rat → Rat → Nat → List Int
  | _, _, 0 => []
  | lo, hi, fuel + 1 =>
    let fl := Rat.floor (lo)
    if fl ≠ Rat.floor (hi) then []
    else if lo - fl = 0 then [fl]
    else fl :: cfPrefix (1 / (hi - fl)) (1 / (lo - fl)) fuel

/-- Convergents `(p_k, q_k)` of `δ`. -/
def convs : Array (Int × Int) :=
  let cf := cfPrefix DLO DHI 300
  let rec build : List Int → Int → Int → Int → Int → List (Int × Int)
    | [], _, _, _, _ => []
    | a :: rest, p0, q0, p1, q1 => (a * p1 + p0, a * q1 + q0) :: build rest p1 q1 (a * p1 + p0) (a * q1 + q0)
  (build cf 0 1 1 0).toArray

/-- Rational enclosure of `e = p - q δ`. -/
def eLo (p q : Int) : Rat := p - q * DHI
def eHi (p q : Int) : Rat := p - q * DLO

/-- The pair `i, i+1` is a basis with errors of opposite certified signs. -/
def pairOK (i : Nat) : Bool :=
  let a := convs.getD i (0, 0)
  let b := convs.getD (i + 1) (0, 0)
  decide (0 < a.2) && decide (0 < b.2) &&
    (decide (a.1 * b.2 - b.1 * a.2 = 1) || decide (a.1 * b.2 - b.1 * a.2 = -1)) &&
    ((decide (0 < eLo a.1 a.2) && decide (eHi b.1 b.2 < 0)) ||
      (decide (eHi a.1 a.2 < 0) && decide (0 < eLo b.1 b.2)))

/-- A lower bound for `|e_i|`. -/
def eAbsLo (p q : Int) : Rat := if 0 < eLo p q then eLo p q else -(eHi p q)
def rabs (x : Rat) : Rat := if x < 0 then -x else x
def eAbsHi (p q : Int) : Rat := max (rabs (eLo p q)) (rabs (eHi p q))

/-- Index `n` with `q_n ≤ Q < q_(n+1)`. -/
def qIndex (Q : Nat) : Nat :=
  ((List.range (convs.size - 1)).find? (fun i =>
    (convs.getD i (0, 0)).2 ≤ Q ∧ (Q : Int) < (convs.getD (i + 1) (0, 0)).2)).getD 0

/-- `Σ_{j<m} D^j ≥ 1 + δ + … + δ^(m-1)`, with `D = Rat.ceil (DHI 2^64) / 2^64`. -/
def DHI64 : Rat := Rat.ceil (DHI * 2 ^ 64) / 2 ^ 64
def geomHi (m : Nat) : Rat := ((List.range m).map (fun j => DHI64 ^ j)).sum

/-- The `Q` of Lemma 5 for `m`. -/
def Qof (m : Nat) : Nat := if m ≤ 122 then 10 ^ 30 else if m ≤ 127 then 10 ^ 31 else 10 ^ 32

/-- The bound `n_0 < hiU m` from `η ≥ η_min` (Lemma 5(ii)). -/
def hiU (m : Nat) : Rat :=
  let a := convs.getD (qIndex (Qof m)) (0, 0)
  (m : Rat) / (eAbsLo a.1 a.2 * LN2LO)

/-- The ceiling `U(m)` of Lemma 5(ii). -/
def ceilU (m : Nat) : Nat :=
  let H := (Rat.ceil (hiU m)).toNat + 1
  (Rat.ceil ((((Nat.log2 (H ^ 1024) + 1 : Nat) : Rat) / 1024) * geomHi m)).toNat

/-- `c(m) = m / ((2^71 + 1) ln 2)`, rounded up. -/
def crat (m : Nat) : Rat := m / (LO * LN2LO)

/-- Upper bound `X` with `H^1024 < 2^X`, by ten squarings truncated upward to 192 bits. -/
def powUp (h s : Nat) : Nat → Nat × Nat
  | 0 => (h, s)
  | i + 1 =>
    let h2 := h * h
    let t := Nat.log2 h2 + 1 - 192
    if 0 < t then powUp ((h2 + 2 ^ t - 1) / 2 ^ t) (2 * s + t) i
    else powUp h2 (2 * s) i

def x0up (H : Nat) : Nat := let (h, s) := powUp H 0 10; Nat.log2 h + 1 + s

/-- Chain sums for `X0 = i * 2^54`, `i ∈ [lo, lo + n)`. -/
structure Memo where
  m : Nat
  lo : Nat
  sums : Array Int

def chainSum (m i : Nat) : Int := (chain ((i * 2 ^ 54 : Nat) : Int) m).sum

def mkMemo (m lo n : Nat) : Memo := ⟨m, lo, Array.ofFn (n := n) (fun j => chainSum m (lo + j))⟩

def Memo.get (M : Memo) (i : Nat) : Int :=
  if h : M.lo ≤ i ∧ i - M.lo < M.sums.size then M.sums[i - M.lo] else chainSum M.m i

/-- Round 0 of Lemma 8 alone, with the upward `x0up` and the memo. -/
def dloN : Int := (DLO * 2 ^ 300).num
def dhiN : Int := (DHI * 2 ^ 300).num
def ln2N : Int := (LN2LO * 2 ^ 200).num

/-- Round 0 of Lemma 8 alone, with `η_lo = e / 2^300`, the upward `x0up` and the memo. -/
def fastRule (M : Memo) (K : Nat) (e : Int) : Bool :=
  if e ≤ 0 then false
  else
    let H := (ceilDiv (M.m * 2 ^ 500) (e * ln2N)).toNat
    decide (M.get (x0up H) ≤ K * ONE)

/-- Test every `b` in `[b, b + n)` for the given `a`. -/
def scanB (M : Memo) (m U : Nat) (c : Rat) (p q p' q' a : Int) : Int → Nat → Bool
  | _, 0 => true
  | b, n + 1 =>
    let K := a * q + b * q'
    let P := a * p + b * p'
    let ok :=
      if 1 ≤ K ∧ K < U then
        let hiN := P * 2 ^ 300 - K * dloN
        let loN := P * 2 ^ 300 - K * dhiN
        if 0 < hiN ∧ loN * c.den < c.num * 2 ^ 300 then
          fastRule M K.toNat loN || ruleOut m K.toNat (loN / 2 ^ 300 : Rat)
        else true
      else true
    ok && scanB M m U c p q p' q' a (b + 1) n

def scanA (M : Memo) (m U : Nat) (c : Rat) (p q p' q' : Int) : Int → Nat → Bool
  | _, 0 => true
  | a, n + 1 =>
    let bLo := ceilDiv (1 - a * q) q'
    let bHi := (U - 1 - a * q) / q'
    (decide (bHi < bLo) || scanB M m U c p q p' q' a bLo (bHi - bLo + 1).toNat) &&
      scanA M m U c p q p' q' (a + 1) n

/-- Bound on `|a|` for the pair `(k, k+1)`. -/
def aBound (U : Nat) (c : Rat) (p' q' : Int) : Int := Rat.ceil ((U : Rat) * eAbsHi p' q' + c * q') + 1

/-- Work estimate for the pair `(k, k+1)`. -/
def work (U : Nat) (c : Rat) (k : Nat) : Rat :=
  let (_, q') := convs.getD (k + 1) (0, 0)
  let (p', _) := convs.getD (k + 1) (0, 0)
  (2 * aBound U c p' q' + 1 : Int) * ((U : Rat) / q' + 2)

def bestPair (U : Nat) (c : Rat) : Nat :=
  ((List.range (convs.size - 2)).filter pairOK).foldl
    (fun best k => if work U c k < work U c best then k else best) 0

/-- Upper bound for `log 2`, and for `log (3/2)` (checked in `Delta.lean`). -/
def L2HI : Rat := LN2LO + 1 / (2 ^ 190 : Nat)
def L32HI : Rat := 1 / 2 * (811 / 1000)

/-- Lemma 5(i) for `m` (Laurent): the rational inequality that rules out `K ≥ Q`. -/
def laurentOK (m : Nat) : Bool :=
  let Q := Qof m
  let nQ := Nat.log2 (5 * Q) + 1
  let nM := Nat.log2 (2 * m) + 1
  let c0 : Rat := nQ * L2HI + 38 / 100
  decide (5 * Q < 2 ^ nQ) && decide (2 * m < 2 ^ nM) && decide ((10 : Rat) ≤ c0) &&
    decide (crat m < 1) && decide (20 ≤ Q) &&
    decide (geomHi m * (nM * L2HI + 252 / 10 * (L2HI + L32HI) * c0 * c0) / LN2LO ≤ Q)

/-- The conditions of Lemma 5(ii) on the convergents used for `U(m)`. -/
def ceilOK (m : Nat) : Bool :=
  let n := qIndex (Qof m)
  pairOK n && decide ((convs.getD n (0, 0)).2 ≤ Qof m) && decide ((Qof m : Int) < (convs.getD (n + 1) (0, 0)).2)

/-- Width of one part when the `a`-range of length `len` is split into `parts`. -/
def partWidth (len parts : Nat) : Nat := (len + parts - 1) / parts

/-- The memo of chain sums for `m`. -/
def memoFor (m : Nat) : Memo :=
  mkMemo m (71 * 1024) (x0up ((Rat.ceil (hiU m)).toNat + 1) + 1 - 71 * 1024)

/-- Check one `m`, with the `a`-range split into `parts` and only part `r` checked. -/
def checkPart (m parts r : Nat) : Bool :=
  let U := ceilU m
  let c := crat m
  let k := bestPair U c
  let a := convs.getD k (0, 0)
  let b := convs.getD (k + 1) (0, 0)
  let B := aBound U c b.1 b.2
  let w := partWidth (2 * B + 1).toNat parts
  laurentOK m && ceilOK m && pairOK k &&
    scanA (memoFor m) m U c a.1 a.2 b.1 b.2 (-B + (r * w : Nat)) w

end CheckCore
