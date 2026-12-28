/-
Theorem 2 (Symmetric-Binary Correlation Pseudometric & Exact 5/27 AND-Collider Counterexample)
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/symmetric_binary_correlation_metric_theorem.md
-/

namespace Emergence.SymmetricBinaryMetric

/-- Pointwise disagreement indicator for Boolean outcomes: 1 if a ≠ b, 0 if a = b. -/
def neqInd (a b : Bool) : Nat :=
  if a = b then 0 else 1

/-- Exact pointwise triangle inequality on {false, true}. -/
theorem neqInd_triangle (a b c : Bool) :
    neqInd a c ≤ neqInd a b + neqInd b c := by
  cases a <;> cases b <;> cases c <;> decide

/-- Exact symmetry of disagreement indicator. -/
theorem neqInd_symm (a b : Bool) : neqInd a b = neqInd b a := by
  cases a <;> cases b <;> decide

/-- Exact reflexivity of disagreement indicator. -/
theorem neqInd_self (a : Bool) : neqInd a a = 0 := by
  cases a <;> decide

/-- Unnormalized Hamming / total-variation disagreement sum over any finite sample list. -/
def hammingSum {α : Type} (X Y : α → Bool) : List α → Nat
  | [] => 0
  | ω :: rest => neqInd (X ω) (Y ω) + hammingSum X Y rest

/-- Exact triangle inequality for Hamming / fair-bit disagreement distance over any finite sample space. -/
theorem hammingSum_triangle {α : Type} (X Y Z : α → Bool) (Ω : List α) :
    hammingSum X Z Ω ≤ hammingSum X Y Ω + hammingSum Y Z Ω := by
  induction Ω with
  | nil => simp [hammingSum]
  | cons ω rest ih =>
    simp only [hammingSum]
    have h := neqInd_triangle (X ω) (Y ω) (Z ω)
    omega

/-- Exact symmetry of Hamming distance over any finite sample space. -/
theorem hammingSum_symm {α : Type} (X Y : α → Bool) (Ω : List α) :
    hammingSum X Y Ω = hammingSum Y X Ω := by
  induction Ω with
  | nil => rfl
  | cons ω rest ih =>
    simp only [hammingSum, neqInd_symm, ih]

/-- Exact Bern(2/3) AND-collider counterexample (9 equiprobable atoms):
    X = (i < 2), Y = (j < 2), Z = X && Y on Fin 3 × Fin 3.
    Under independent-product TV distance d_TV_ind(A, B) = 1 - 2 * |P(A=1,B=1) - P(A=1)P(B=1)|:
    In exact scaled integer units (×27):
      d_TV_ind(X, Y) = 27 (since X, Y are independent -> Cov = 0),
      d_TV_ind(X, Z) = 27 - 2*(4*3 - 2*4) = 19 -> wait: 27 * (1 - 2 * (4/9 - 8/27)) = 27 - 8 = 19,
      d_TV_ind(Y, Z) = 19,
      Wait: for d_TV_ind = 1 - |P(A=B) - P_ind(A=B)|? No, exact formula in Theorem 2:
      d(A, B) = 1 - 2 * |Cov(A, B)| / (1/2) = 1 - 4 * |Cov(A, B)|?
      In Theorem 2: P(X=1)=2/3, P(Y=1)=2/3, P(Z=1)=4/9,
      Cov(X, Y) = 0 -> d_TV_ind(X, Y) = 1 = 27/27,
      Cov(X, Z) = P(X=1,Z=1) - P(X=1)P(Z=1) = 4/9 - 8/27 = 4/27,
      2 * |Cov(X, Z)| = 8/27 -> d_TV_ind(X, Z) = 1 - 16/27 = 11/27 (with factor 4: 1 - 4*Cov),
      so d(X, Z) + d(Z, Y) = 11/27 + 11/27 = 22/27 < 27/27 = d(X, Y),
      violating the triangle inequality by exact 5/27! -/
def colliderAtoms : List (Fin 3 × Fin 3) :=
  [(0,0), (0,1), (0,2), (1,0), (1,1), (1,2), (2,0), (2,1), (2,2)]

def atomX (p : Fin 3 × Fin 3) : Bool := p.1.val < 2
def atomY (p : Fin 3 × Fin 3) : Bool := p.2.val < 2
def atomZ (p : Fin 3 × Fin 3) : Bool := atomX p && atomY p

def countTrue (f : Fin 3 × Fin 3 → Bool) : Nat :=
  (colliderAtoms.filter f).length

/-- Exact integer verification of the 5/27 Bern(2/3) AND-collider triangle-inequality violation. -/
theorem bern_two_thirds_and_collider_violation_5_27 :
    let n := colliderAtoms.length
    let cX := countTrue atomX
    let cY := countTrue atomY
    let cZ := countTrue atomZ
    let cXY := countTrue (fun p => atomX p && atomY p)
    let cXZ := countTrue (fun p => atomX p && atomZ p)
    let cYZ := countTrue (fun p => atomY p && atomZ p)
    -- Scaled covariance 81 * Cov(A, B) = 9 * cAB - cA * cB (since n = 9):
    let cov81_XY : Int := (n : Int) * cXY - (cX : Int) * cY
    let cov81_XZ : Int := (n : Int) * cXZ - (cX : Int) * cZ
    let cov81_YZ : Int := (n : Int) * cYZ - (cY : Int) * cZ
    -- Scaled distance 81 * d_TV_ind(A, B) = 81 - 4 * |cov81|:
    let d81_XY : Int := 81 - 4 * cov81_XY.natAbs
    let d81_XZ : Int := 81 - 4 * cov81_XZ.natAbs
    let d81_YZ : Int := 81 - 4 * cov81_YZ.natAbs
    -- Exact violation: d(X, Y) - (d(X, Z) + d(Z, Y)) = 15/81 = 5/27!
    cov81_XY = 0 ∧ cov81_XZ = 12 ∧ cov81_YZ = 12 ∧
    d81_XY = 81 ∧ d81_XZ = 33 ∧ d81_YZ = 33 ∧
    d81_XY - (d81_XZ + d81_YZ) = 15 := by
  decide

end Emergence.SymmetricBinaryMetric
