/-
Proposed Theorem #27 (Companion to EXP-070): Curvature-Canceling lambda-Scale H-REMD —
Exact Curvature/Congestion Cancellation, Strict Asymmetric |M| -> 0 Pumping Inequality,
Thermal-Defect Pumping Margin, Scale-Invariant Non-Melting Degree-4 Preservation, and
Frustration-H-REMD Zero-Bias Contrast.

Proves in Lean 4.37.1 kernel (zero sorry, zero native_decide, zero custom axioms):
1. `lambda_scale_hremd_curvature_cancellation`: Both gamma*H_curv and eta*H_cong cancel
   identically from the adjacent-replica swap log-weight, which equals
   b*(l0 - l1)*(H_ws(X0) - H_ws(X1)) and is strictly antisymmetric under X0 <-> X1.
2. `lambda_scale_ratio_invariant_vertex_bound`: For every lambda > 0, 0 < alpha,
   6*alpha < J < 8*alpha, and every degree d : Nat:
     lambda * Delta * |d - 4| <= lambda * 2*(f(d) - f(4)).
3. `lambda_scale_unique_deg4_minimizer`: For every lambda > 0, 0 < alpha, 6*alpha < J < 8*alpha,
   and every d : Nat: lambda * 2*(f(d) - f(4)) = 0 <-> d = 4 (non-melting degree-4 minimum!).
4. `lambda_scale_general_magnetization_gap`: Scaled universal non-bipartite magnetization
   energy gap for any lambda > 0.
5. `lambda_scale_asymmetric_downward_pumping`: For any b > 0, l0 > l1, cold imbalanced
   state X0 (|M0| > 0) and warm ground-balanced state X1 (H_ws(X1) = N*f(4)), the forward
   downward swap exponent is strictly positive (>= 4*b*(l0 - l1)*Delta*|M0| > 0 in doubled
   units) while the reverse upward swap exponent is strictly negative (<= -4*b*(l0 - l1)*Delta*|M0| < 0).
6. `lambda_scale_thermal_defect_pumping_margin`: Generalized strict downward pumping when
   the warm balanced state carries thermal wedge excess 2*eps < 4*Delta*|M0|.
7. `frust_hremd_zero_bipartite_pumping_contrast`: Direct contrast proving Frustration-H-REMD
   has identically 0 swap log-weight between any two bipartite states (eF0 = eF1 = 0),
   strictly dominated by lambda-Scale H-REMD's strictly positive downward pumping whenever |M0| > 0.
-/

import EmergenceProofs.MagnetizationEnergyGap

namespace Emergence.LambdaScaleHremdPumping

open Emergence.BipartiteMagnetizationBound
open Emergence.MagnetizationEnergyGap

/-- Part 1: Exact Curvature & Congestion Cancellation and Swap Antisymmetry.
    For H_k(X) = l_k * eWS(X) + g * eCurv(X) + eta * eCong(X) at common inverse temperature b:
      b * ((H_0(X0) + H_1(X1)) - (H_0(X1) + H_1(X0))) = b * (l0 - l1) * (eWS0 - eWS1),
    with exact antisymmetry under X0 <-> X1 and complete cancellation of g*eCurv + eta*eCong. -/
theorem lambda_scale_hremd_curvature_cancellation
    (b l0 l1 g eta eWS0 eWS1 eCurv0 eCurv1 eCong0 eCong1 : Int) :
    let H := fun (l eWS eCurv eCong : Int) => l * eWS + g * eCurv + eta * eCong
    b * ((H l0 eWS0 eCurv0 eCong0 + H l1 eWS1 eCurv1 eCong1) -
         (H l0 eWS1 eCurv1 eCong1 + H l1 eWS0 eCurv0 eCong0)) =
      b * (l0 - l1) * (eWS0 - eWS1) ∧
    b * ((H l0 eWS1 eCurv1 eCong1 + H l1 eWS0 eCurv0 eCong0) -
         (H l0 eWS0 eCurv0 eCong0 + H l1 eWS1 eCurv1 eCong1)) =
      -(b * (l0 - l1) * (eWS0 - eWS1)) := by
  constructor <;> grind

/-- Part 3a: Scale-Invariant Vertexwise Discrete-Convex Lower Bound.
    For every lam > 0, 0 < alpha, 6*alpha < J < 8*alpha, and every degree d : Nat:
      lam * Delta * |d - 4| <= lam * twoWedgeExcess alpha J d. -/
theorem lambda_scale_ratio_invariant_vertex_bound
    (lam alpha J : Int) (d : Nat)
    (hLam : 0 < lam) (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha) :
    lam * (deltaGap alpha J * (absDiff d 4 : Int)) ≤ lam * twoWedgeExcess alpha J d := by
  have hBase := vertex_wedge_excess_lower_bound alpha J d hAlpha hLow hHigh
  exact Int.mul_le_mul_of_nonneg_left hBase (by omega)

/-- Part 3b: Scale-Invariant Unique Degree-4 Minimizer Across All lam > 0 (Non-Melting).
    For every lam > 0, 0 < alpha, 6*alpha < J < 8*alpha, and every d : Nat:
      lam * twoWedgeExcess alpha J d = 0 <-> d = 4. -/
theorem lambda_scale_unique_deg4_minimizer
    (lam alpha J : Int) (d : Nat)
    (hLam : 0 < lam) (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha) :
    lam * twoWedgeExcess alpha J d = 0 ↔ d = 4 := by
  constructor
  · intro hZero
    have hBound := lambda_scale_ratio_invariant_vertex_bound lam alpha J d hLam hAlpha hLow hHigh
    have hDpos : 0 < deltaGap alpha J := by unfold deltaGap; split <;> omega
    have hAbsLe : lam * (deltaGap alpha J * (absDiff d 4 : Int)) ≤ 0 := by omega
    have hLamDpos : 0 < lam * deltaGap alpha J := Int.mul_pos hLam hDpos
    have hProd : (lam * deltaGap alpha J) * (absDiff d 4 : Int) ≤ 0 := by
      have hAssoc : (lam * deltaGap alpha J) * (absDiff d 4 : Int) =
          lam * (deltaGap alpha J * (absDiff d 4 : Int)) := by grind
      omega
    have hAbsZero : absDiff d 4 = 0 := by
      by_cases hEq0 : absDiff d 4 = 0
      · exact hEq0
      · have hGt : 0 < (lam * deltaGap alpha J) * (absDiff d 4 : Int) :=
          Int.mul_pos hLamDpos (by omega)
        omega
    unfold absDiff at hAbsZero
    split at hAbsZero <;> omega
  · intro hEq
    subst hEq
    rw [twoWedgeExcess_factored]
    grind

/-- Part 3c: Scaled Universal Non-Bipartite Magnetization Energy Gap for Any lam > 0. -/
theorem lambda_scale_general_magnetization_gap
    (lam alpha J : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (hLam : 0 < lam) (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha)
    (hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (hHandM : sumDeg dMinus = ePM + 2 * eMM) :
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((ePP : Int) + (eMM : Int))
    lam * (4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int))) ≤ lam * totalExcess2 := by
  intro totalExcess2
  have ⟨h1, h2, h3, h4⟩ :=
    general_graph_magnetization_energy_gap alpha J dPlus dMinus ePM ePP eMM hAlpha hLow hHigh hHandP hHandM
  have hnn : 0 ≤ lam := by omega
  exact ⟨Int.mul_le_mul_of_nonneg_left h1 hnn,
         Int.mul_le_mul_of_nonneg_left h2 hnn,
         Int.mul_le_mul_of_nonneg_left h3 hnn,
         Int.mul_le_mul_of_nonneg_left h4 hnn⟩

/-- Part 2a: Exact Asymmetric Downward |M| -> 0 Pumping Inequality.
    For inverse temperature b > 0, replica scales l0 > l1, cold state X0 with degree lists
    (dPlus, dMinus) and frustrated edges (ePP, eMM), and warm ground-balanced state X1
    (excess2 = 0), the doubled forward swap exponent b*(l0 - l1)*totalExcess2 satisfies:
      - Forward (X1 enters colder replica 0): >= 4*b*(l0 - l1)*Delta*|M0| + b*(l0 - l1)*(4*J - 2*Delta)*(ePP + eMM)
                                              >= 4*b*(l0 - l1)*Delta*|M0| > 0  (whenever |M0| > 0);
      - Reverse (X0 re-enters colder replica 0): <= -4*b*(l0 - l1)*Delta*|M0| < 0  (whenever |M0| > 0). -/
theorem lambda_scale_asymmetric_downward_pumping
    (b l0 l1 alpha J : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (hB : 0 < b) (hLam : l1 < l0)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha)
    (hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (hHandM : sumDeg dMinus = ePM + 2 * eMM)
    (hImbal : dPlus.length ≠ dMinus.length) :
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((ePP : Int) + (eMM : Int))
    let absM : Int :=
      if dMinus.length ≤ dPlus.length
      then (dPlus.length : Int) - (dMinus.length : Int)
      else (dMinus.length : Int) - (dPlus.length : Int)
    let dSwap2 := b * (l0 - l1) * totalExcess2
    4 * b * (l0 - l1) * deltaGap alpha J * absM +
      b * (l0 - l1) * (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) ≤ dSwap2 ∧
    0 < 4 * b * (l0 - l1) * deltaGap alpha J * absM ∧
    4 * b * (l0 - l1) * deltaGap alpha J * absM ≤ dSwap2 ∧
    -dSwap2 ≤ -(4 * b * (l0 - l1) * deltaGap alpha J * absM) ∧
    -dSwap2 < 0 := by
  intro totalExcess2 absM dSwap2
  have ⟨h1, h2, h3, h4⟩ :=
    general_graph_magnetization_energy_gap alpha J dPlus dMinus ePM ePP eMM hAlpha hLow hHigh hHandP hHandM
  have hBLpos : 0 < b * (l0 - l1) := Int.mul_pos hB (by omega)
  have hDpos : 0 < deltaGap alpha J := by unfold deltaGap; split <;> omega
  have hAbsMpos : 0 < absM := by
    dsimp only [absM]; split <;> omega
  have hFull : 4 * deltaGap alpha J * absM +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) ≤ totalExcess2 := by
    dsimp only [absM]; split <;> omega
  have hMag : 4 * deltaGap alpha J * absM ≤ totalExcess2 := by
    dsimp only [absM]; split <;> omega
  have hMulFull := Int.mul_le_mul_of_nonneg_left hFull (by omega : 0 ≤ b * (l0 - l1))
  have hMulMag := Int.mul_le_mul_of_nonneg_left hMag (by omega : 0 ≤ b * (l0 - l1))
  have hRing1 : b * (l0 - l1) * (4 * deltaGap alpha J * absM +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int))) =
      4 * b * (l0 - l1) * deltaGap alpha J * absM +
      b * (l0 - l1) * (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) := by grind
  have hRing2 : b * (l0 - l1) * (4 * deltaGap alpha J * absM) =
      4 * b * (l0 - l1) * deltaGap alpha J * absM := by grind
  have hStrictPos : 0 < 4 * b * (l0 - l1) * deltaGap alpha J * absM := by
    have hp1 : 0 < 4 * (b * (l0 - l1)) := by omega
    have hp2 : 0 < (4 * (b * (l0 - l1))) * deltaGap alpha J := Int.mul_pos hp1 hDpos
    have hp3 : 0 < ((4 * (b * (l0 - l1))) * deltaGap alpha J) * absM := Int.mul_pos hp2 hAbsMpos
    have hEq : ((4 * (b * (l0 - l1))) * deltaGap alpha J) * absM =
        4 * b * (l0 - l1) * deltaGap alpha J * absM := by grind
    omega
  refine ⟨?_, hStrictPos, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · omega

/-- Part 2b: Generalized Thermal-Defect Pumping Margin.
    Even when the warm balanced state X1 has nonzero thermal wedge excess twoEps >= 0,
    strict downward pumping into the colder replica persists whenever twoEps < 4*Delta*|M0|:
      b*(l0 - l1)*(totalExcess2 - twoEps) >= b*(l0 - l1)*(4*Delta*|M0| - twoEps) > 0. -/
theorem lambda_scale_thermal_defect_pumping_margin
    (b l0 l1 alpha J twoEps : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (hB : 0 < b) (hLam : l1 < l0)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha)
    (hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (hHandM : sumDeg dMinus = ePM + 2 * eMM)
    (hMargin :
      twoEps < 4 * deltaGap alpha J *
        (if dMinus.length ≤ dPlus.length
         then (dPlus.length : Int) - (dMinus.length : Int)
         else (dMinus.length : Int) - (dPlus.length : Int))) :
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((ePP : Int) + (eMM : Int))
    let absM : Int :=
      if dMinus.length ≤ dPlus.length
      then (dPlus.length : Int) - (dMinus.length : Int)
      else (dMinus.length : Int) - (dPlus.length : Int)
    0 < b * (l0 - l1) * (4 * deltaGap alpha J * absM - twoEps) ∧
    b * (l0 - l1) * (4 * deltaGap alpha J * absM - twoEps) ≤
      b * (l0 - l1) * (totalExcess2 - twoEps) ∧
    0 < b * (l0 - l1) * (totalExcess2 - twoEps) := by
  intro totalExcess2 absM
  have ⟨_, _, h3, h4⟩ :=
    general_graph_magnetization_energy_gap alpha J dPlus dMinus ePM ePP eMM hAlpha hLow hHigh hHandP hHandM
  have hMag : 4 * deltaGap alpha J * absM ≤ totalExcess2 := by
    dsimp only [absM]; split <;> omega
  have hBLpos : 0 < b * (l0 - l1) := Int.mul_pos hB (by omega)
  have hGapPos : 0 < 4 * deltaGap alpha J * absM - twoEps := by
    dsimp only [absM]; omega
  have hPos : 0 < b * (l0 - l1) * (4 * deltaGap alpha J * absM - twoEps) :=
    Int.mul_pos hBLpos hGapPos
  have hLe : b * (l0 - l1) * (4 * deltaGap alpha J * absM - twoEps) ≤
      b * (l0 - l1) * (totalExcess2 - twoEps) :=
    Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
  exact ⟨hPos, hLe, by omega⟩

/-- Part 2c: Direct Contrast Theorem — Frustration-H-REMD Zero-Bias Bipartite Deadlock
    vs lambda-Scale H-REMD Strict Asymmetric Pumping.
    Between ANY two bipartite states (eF0 = eF1 = 0), Frustration-H-REMD's swap exponent
    is identically 0 in both directions (zero bias), whereas lambda-Scale H-REMD's forward
    downward swap exponent is strictly > 0 whenever |M0| > 0! -/
theorem frust_hremd_zero_bipartite_pumping_contrast
    (b l0 l1 alpha J mE0 mE1 eBase0 eBase1 : Int)
    (dPlus dMinus : List Nat) (ePM : Nat)
    (hB : 0 < b) (hLam : l1 < l0)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha)
    (hHandP : sumDeg dPlus = ePM + 2 * 0)
    (hHandM : sumDeg dMinus = ePM + 2 * 0)
    (hImbal : dPlus.length ≠ dMinus.length) :
    let Hfrust := fun (l mE eBase eF : Int) => J * l * (2 * eF - mE) - (1 - l) * J * mE + eBase
    let dFrust :=
      b * ((Hfrust l0 mE0 eBase0 0 + Hfrust l1 mE1 eBase1 0) -
           (Hfrust l0 mE1 eBase1 0 + Hfrust l1 mE0 eBase0 0))
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((0 : Int) + (0 : Int))
    let dScale2 := b * (l0 - l1) * totalExcess2
    dFrust = 0 ∧ dFrust < dScale2 := by
  intro Hfrust dFrust totalExcess2 dScale2
  have hFrustZero : dFrust = 0 := by
    dsimp only [dFrust, Hfrust]
    grind
  have ⟨_, hPos, hGe, _, _⟩ :=
    lambda_scale_asymmetric_downward_pumping b l0 l1 alpha J dPlus dMinus ePM 0 0
      hB hLam hAlpha hLow hHigh hHandP hHandM hImbal
  have hEqS :
      dScale2 = b * (l0 - l1) *
        (sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
         4 * J * (((0 : Nat) : Int) + ((0 : Nat) : Int))) := by
    dsimp only [dScale2, totalExcess2]
    grind
  have hGt : 0 < dScale2 := by omega
  exact ⟨hFrustZero, by omega⟩

end Emergence.LambdaScaleHremdPumping
