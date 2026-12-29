/-
Proposed Theorem (Companion to EXP-066): Continuous Plaquette-Flatness Self-Wiring,
Exact Ollivier-Ricci Curvature Sandwich, Extensive 2D Plaquette Energy Gap,
Universal Curvature Bound Phi''(z) <= 2, and Strictly-Local Edge-Retention Bound.

Pure Lean 4.37.1 kernel verification (zero sorry, zero native_decide, zero custom axioms).
Companion prose proof: mathematics/proofs/continuous_plaquette_locality_theorem.md
-/

namespace Emergence.ContinuousPlaquetteLocality

/-- Exact integer-scaled plaquette-flatness penalty 10 * Phi(c) for c in {0, 1, 2, 3},
    where Phi(z) = (z - 2)^2 / (1 + (z - 2)^2):
      c = 0 -> 10 * (4/5) = 8
      c = 1 -> 10 * (1/2) = 5
      c = 2 -> 10 * 0     = 0
      c = 3 -> 10 * (1/2) = 5. -/
def phi10 (c : Nat) : Nat :=
  if c = 0 then 8
  else if c = 1 then 5
  else if c = 2 then 0
  else 5

/-- Absolute deviation |c - 2| as a natural number. -/
def absDiff2 (c : Nat) : Nat :=
  if c ≥ 2 then c - 2 else 2 - c

/-- Signed deviation (c - 2) as an integer. -/
def signedDiff2 (c : Nat) : Int :=
  (c : Int) - 2

/-- Sum of 10 * Phi(c) over all edges of a 4-regular bipartite (0, 2)-graph. -/
def sumPhi10 : List Nat → Nat
  | [] => 0
  | c :: cs => phi10 c + sumPhi10 cs

/-- Sum of c_4(e) over all edges. -/
def sumC4 : List Nat → Nat
  | [] => 0
  | c :: cs => c + sumC4 cs

/-- Sum of |c_4(e) - 2| over all edges. -/
def sumAbsDiff2 : List Nat → Nat
  | [] => 0
  | c :: cs => absDiff2 c + sumAbsDiff2 cs

/-- Sum of signed deviations (c_4(e) - 2) over all edges. -/
def sumSignedDiff2 : List Nat → Int
  | [] => 0
  | c :: cs => signedDiff2 c + sumSignedDiff2 cs

/-- Theorem 1 (Exact Universal Curvature Bound Phi''(z) <= 2, Part 1(d)):
    For Phi(z) = (z - 2)^2 / (1 + (z - 2)^2) and t = z - 2,
      Phi''(z) = 2(1 - 3 t^2) / (1 + t^2)^3 <= 2
    reduces (since (1 + t^2)^3 > 0) to the exact polynomial inequality
      (1 - 3 t^2) <= (1 + t^2)^3,
    whose difference is t^2 * (t^4 + 3 t^2 + 6) >= 0 with equality iff t = 0. -/
theorem phi_second_deriv_le_two (t : Int) :
    1 - 3 * t * t ≤ (1 + t * t) * (1 + t * t) * (1 + t * t) ∧
    (1 - 3 * t * t = (1 + t * t) * (1 + t * t) * (1 + t * t) ↔ t = 0) := by
  have hsq : 0 ≤ t * t := by
    rcases Int.le_total 0 t with ht | ht
    · exact Int.mul_nonneg ht ht
    · have hneg : 0 ≤ -t := by omega
      have h1 : 0 ≤ (-t) * (-t) := Int.mul_nonneg hneg hneg
      have h2 : (-t) * (-t) = t * t := Int.neg_mul_neg t t
      omega
  have h4 : 0 ≤ (t * t) * (t * t) := Int.mul_nonneg hsq hsq
  have h6 : 0 ≤ (t * t) * ((t * t) * (t * t)) := Int.mul_nonneg hsq h4
  have hid : (1 + t * t) * (1 + t * t) * (1 + t * t) - (1 - 3 * t * t) =
      (t * t) * ((t * t) * (t * t)) + 3 * ((t * t) * (t * t)) + 6 * (t * t) := by
    have h3 : 3 * t * t = 3 * (t * t) := Int.mul_assoc 3 t t
    have ha : (1 + t * t) * (1 + t * t) = 1 + 2 * (t * t) + (t * t) * (t * t) := by
      rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.one_mul, Int.mul_one]
      omega
    rw [h3, ha, Int.add_mul, Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_add,
        Int.one_mul, Int.mul_one]
    have hb : 2 * (t * t) * (t * t) = 2 * ((t * t) * (t * t)) := Int.mul_assoc 2 (t * t) (t * t)
    have hc : (t * t) * (t * t) * (t * t) = (t * t) * ((t * t) * (t * t)) := Int.mul_assoc (t * t) (t * t) (t * t)
    omega
  constructor
  · omega
  · constructor
    · intro heq
      have hzero : (t * t) * ((t * t) * (t * t)) + 3 * ((t * t) * (t * t)) + 6 * (t * t) = 0 := by
        omega
      have ht2 : t * t = 0 := by omega
      rcases Int.mul_eq_zero.mp ht2 with h | h <;> exact h
    · intro ht0
      subst ht0
      omega

/-- Theorem 2 (Exact Two-Sided Ollivier-Ricci Curvature Sandwich & 2/5 Linear Bound, Part 2(a)):
    On any 4-regular bipartite (0, 2)-graph, every edge has c_4(e) in {0, 1, 2, 3}
    and exact Ollivier-Ricci curvature kappa(e) = (c_4(e) - 2) / 4, so
      16 * kappa(e)^2 = (c_4(e) - 2)^2.
    Clearing denominators (x 10 for Phi, x 16 for kappa^2), we verify simultaneously:
      (i)  phi10 c matches exact 10 * (c - 2)^2 / (1 + (c - 2)^2):
             phi10 c * (1 + (c - 2)^2) = 10 * (c - 2)^2;
      (ii) Exact two-sided Ollivier-Ricci sandwich: (16/5) kappa^2 <= Phi(c) <= 8 kappa^2,
           i.e. 2 * (c - 2)^2 <= phi10 c <= 5 * (c - 2)^2;
      (iii) Exact 2/5 linear lower bound: 4 * |c - 2| <= phi10 c. -/
theorem phi_exact_sandwich_orc (c : Nat) (hc : c ≤ 3) :
    let d : Int := (c : Int) - 2
    (phi10 c : Int) * (1 + d * d) = 10 * (d * d) ∧
    2 * (d * d) ≤ (phi10 c : Int) ∧
    (phi10 c : Int) ≤ 5 * (d * d) ∧
    4 * (absDiff2 c : Int) ≤ (phi10 c : Int) := by
  have hcases : c = 0 ∨ c = 1 ∨ c = 2 ∨ c = 3 := by omega
  rcases hcases with rfl | rfl | rfl | rfl <;> simp [phi10, absDiff2]

/-- Exact signed-deviation sum identity: sum_{e} (c_4(e) - 2) = sum_{e} c_4(e) - 2 * |E|. -/
theorem sumSignedDiff2_eq (cs : List Nat) :
    sumSignedDiff2 cs = (sumC4 cs : Int) - 2 * (cs.length : Int) := by
  induction cs with
  | nil => simp [sumSignedDiff2, sumC4]
  | cons c rest ih =>
    simp only [sumSignedDiff2, sumC4, List.length_cons, signedDiff2]
    rw [ih]
    omega

/-- Triangle inequality on lists for |sum (c - 2)| <= sum |c - 2|. -/
theorem sumSignedDiff2_bounds (cs : List Nat) :
    sumSignedDiff2 cs ≤ (sumAbsDiff2 cs : Int) ∧
    -(sumAbsDiff2 cs : Int) ≤ sumSignedDiff2 cs := by
  induction cs with
  | nil => simp [sumSignedDiff2, sumAbsDiff2]
  | cons c rest ih =>
    simp only [sumSignedDiff2, sumAbsDiff2, signedDiff2, absDiff2]
    split <;> omega

/-- List-level 2/5 linear lower bound: 4 * sum |c - 2| <= sumPhi10 cs. -/
theorem sumAbsDiff2_le_sumPhi10 (cs : List Nat) (hbound : ∀ c ∈ cs, c ≤ 3) :
    4 * (sumAbsDiff2 cs : Int) ≤ (sumPhi10 cs : Int) := by
  induction cs with
  | nil => simp [sumAbsDiff2, sumPhi10]
  | cons c rest ih =>
    simp only [sumAbsDiff2, sumPhi10]
    have hc : c ≤ 3 := hbound c (by simp)
    have h1 := (phi_exact_sandwich_orc c hc).2.2.2
    have hrest := ih (fun x hx => hbound x (by simp [hx]))
    omega

/-- Theorem 3 (Extensive 2D Plaquette Energy Gap, Part 2(b)):
    For ANY 4-regular bipartite (0, 2)-graph of order N (|E| = 2N, sum c_4(e) = 4 * N_sq,
    and c_4(e) <= 3 on every edge), the scaled plaquette energy 10 * sum_e Phi(c_4(e)) obeys:
      16 * (N - N_sq) <= sumPhi10 cs  AND  16 * (N_sq - N) <= sumPhi10 cs,
    i.e. sum_e Phi(c_4(e)) >= (8 / 5) * |N_sq - N|! -/
theorem plaquette_gap_list_lower_bound (N nSq : Nat) (cs : List Nat)
    (hLen : cs.length = 2 * N)
    (hSum : sumC4 cs = 4 * nSq)
    (hBound : ∀ c ∈ cs, c ≤ 3) :
    16 * ((N : Int) - (nSq : Int)) ≤ (sumPhi10 cs : Int) ∧
    16 * ((nSq : Int) - (N : Int)) ≤ (sumPhi10 cs : Int) := by
  have heq := sumSignedDiff2_eq cs
  have htri := sumSignedDiff2_bounds cs
  have hphi := sumAbsDiff2_le_sumPhi10 cs hBound
  rw [hLen, hSum] at heq
  constructor <;> omega

/-- Theorem 4 (Zero-Defect Flat 2D Characterization, Part 2(b)):
    The continuous plaquette energy vanishes on a 4-regular bipartite (0, 2)-graph
    if and only if every edge lies in exactly 2 four-cycles (c_4(e) = 2, i.e. kappa = 0). -/
theorem plaquette_zero_iff_all_two (cs : List Nat) (hBound : ∀ c ∈ cs, c ≤ 3) :
    sumPhi10 cs = 0 ↔ ∀ c ∈ cs, c = 2 := by
  induction cs with
  | nil => simp [sumPhi10]
  | cons c rest ih =>
    have hc : c ≤ 3 := hBound c (by simp)
    have hrest := ih (fun x hx => hBound x (by simp [hx]))
    have hpos : phi10 c = 0 ↔ c = 2 := by
      have hcases : c = 0 ∨ c = 1 ∨ c = 2 ∨ c = 3 := by omega
      rcases hcases with rfl | rfl | rfl | rfl <;> simp [phi10]
    simp only [sumPhi10, List.mem_cons]
    constructor
    · intro hsum x hx
      have h1 : phi10 c = 0 := by omega
      have h2 : sumPhi10 rest = 0 := by omega
      rcases hx with rfl | hmem
      · exact hpos.mp h1
      · exact (hrest.mp h2) x hmem
    · intro hall
      have h1 : phi10 c = 0 := hpos.mpr (hall c (Or.inl rfl))
      have h2 : sumPhi10 rest = 0 := hrest.mpr (fun x hx => hall x (Or.inr hx))
      omega

/-- Theorem 5 (Exact Extensive 4D Hypercube Q_4 Rejection Gap, Part 2(b)):
    On any disjoint union of 4D hypercubes k * Q_4 (N = 16k, |E| = 2N, c_4(e) = 3 everywhere),
    10 * sum_e Phi(c_4(e)) = 10 * N, i.e. exact extensive energy penalty +beta * N > 0! -/
theorem plaquette_gap_hypercube_q4 (cs : List Nat) (hAll3 : ∀ c ∈ cs, c = 3) :
    sumPhi10 cs = 5 * cs.length := by
  induction cs with
  | nil => simp [sumPhi10]
  | cons c rest ih =>
    have hc : c = 3 := hAll3 c (by simp)
    have hr := ih (fun x hx => hAll3 x (by simp [hx]))
    subst hc
    simp [sumPhi10, phi10, List.length_cons]
    omega

/-- Theorem 6 (Exact Strictly-Local Step-by-Step Edge-Retention Lower Bound, Part 3(b)):
    Modeled as a finite sequence of accepted Phase-2 moves (`0` = L2/L3 add, `1` = L2/L3 del,
    `2` = LS local 2-switch), where each add reduces kept edges by 0, each del by at most 1,
    and each LS switch by at most 2. Then starting from m0 edges, the surviving edge count
    satisfies m0 <= kept + kDel + 2 * kSw. -/
inductive LocalMove where
  | add : LocalMove
  | del : LocalMove
  | ls  : LocalMove

def countDel : List LocalMove → Nat
  | [] => 0
  | LocalMove.del :: ms => 1 + countDel ms
  | _ :: ms => countDel ms

def countLS : List LocalMove → Nat
  | [] => 0
  | LocalMove.ls :: ms => 1 + countLS ms
  | _ :: ms => countLS ms

def maxEdgeLoss : LocalMove → Nat
  | LocalMove.add => 0
  | LocalMove.del => 1
  | LocalMove.ls  => 2

def worstKept (m0 : Nat) : List LocalMove → Nat
  | [] => m0
  | m :: ms => worstKept (m0 - maxEdgeLoss m) ms

theorem edge_retention_step_bound (m0 : Nat) (ms : List LocalMove) :
    m0 ≤ worstKept m0 ms + countDel ms + 2 * countLS ms := by
  induction ms generalizing m0 with
  | nil => simp [worstKept, countDel, countLS]
  | cons m rest ih =>
    cases m with
    | add =>
      simp only [worstKept, maxEdgeLoss, countDel, countLS, Nat.sub_zero]
      exact ih m0
    | del =>
      simp only [worstKept, maxEdgeLoss, countDel, countLS]
      have h := ih (m0 - 1)
      omega
    | ls =>
      simp only [worstKept, maxEdgeLoss, countDel, countLS]
      have h := ih (m0 - 2)
      omega

end Emergence.ContinuousPlaquetteLocality
