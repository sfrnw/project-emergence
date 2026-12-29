import EmergenceProofs.LambdaScaleHremdPumping

/- The seven exchange signatures from the pre-data commit de42805.
   Keep the expected types separate from the proofs. An intentional change
   to the assumptions or conclusions requires review against Paper XII.
   This checks the types relative to the imported definitions. -/

open Emergence.BipartiteMagnetizationBound
open Emergence.MagnetizationEnergyGap
open Emergence.LambdaScaleHremdPumping

example : ∀
    (b l0 l1 g eta eWS0 eWS1 eCurv0 eCurv1 eCong0 eCong1 : Int),
    let H := fun (l eWS eCurv eCong : Int) => l * eWS + g * eCurv + eta * eCong
    b * ((H l0 eWS0 eCurv0 eCong0 + H l1 eWS1 eCurv1 eCong1) -
         (H l0 eWS1 eCurv1 eCong1 + H l1 eWS0 eCurv0 eCong0)) =
      b * (l0 - l1) * (eWS0 - eWS1) ∧
    b * ((H l0 eWS1 eCurv1 eCong1 + H l1 eWS0 eCurv0 eCong0) -
         (H l0 eWS0 eCurv0 eCong0 + H l1 eWS1 eCurv1 eCong1)) =
      -(b * (l0 - l1) * (eWS0 - eWS1)) :=
  @lambda_scale_hremd_curvature_cancellation

example : ∀
    (lam alpha J : Int) (d : Nat)
    (_hLam : 0 < lam) (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha),
    lam * (deltaGap alpha J * (absDiff d 4 : Int)) ≤ lam * twoWedgeExcess alpha J d :=
  @lambda_scale_ratio_invariant_vertex_bound

example : ∀
    (lam alpha J : Int) (d : Nat)
    (_hLam : 0 < lam) (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha),
    lam * twoWedgeExcess alpha J d = 0 ↔ d = 4 :=
  @lambda_scale_unique_deg4_minimizer

example : ∀
    (lam alpha J : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (_hLam : 0 < lam) (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha)
    (_hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (_hHandM : sumDeg dMinus = ePM + 2 * eMM),
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((ePP : Int) + (eMM : Int))
    lam * (4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int))) ≤ lam * totalExcess2 ∧
    lam * (4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int))) ≤ lam * totalExcess2 :=
  @lambda_scale_general_magnetization_gap

example : ∀
    (b l0 l1 alpha J : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (_hB : 0 < b) (_hLam : l1 < l0)
    (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha)
    (_hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (_hHandM : sumDeg dMinus = ePM + 2 * eMM)
    (_hImbal : dPlus.length ≠ dMinus.length),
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
    -dSwap2 < 0 :=
  @lambda_scale_asymmetric_downward_pumping

example : ∀
    (b l0 l1 alpha J twoEps : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (_hB : 0 < b) (_hLam : l1 < l0)
    (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha)
    (_hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (_hHandM : sumDeg dMinus = ePM + 2 * eMM)
    (_hMargin :
      twoEps < 4 * deltaGap alpha J *
        (if dMinus.length ≤ dPlus.length
         then (dPlus.length : Int) - (dMinus.length : Int)
         else (dMinus.length : Int) - (dPlus.length : Int))),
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
    0 < b * (l0 - l1) * (totalExcess2 - twoEps) :=
  @lambda_scale_thermal_defect_pumping_margin

example : ∀
    (b l0 l1 alpha J mE0 mE1 eBase0 eBase1 : Int)
    (dPlus dMinus : List Nat) (ePM : Nat)
    (_hB : 0 < b) (_hLam : l1 < l0)
    (_hAlpha : 0 < alpha) (_hLow : 6 * alpha < J) (_hHigh : J < 8 * alpha)
    (_hHandP : sumDeg dPlus = ePM + 2 * 0)
    (_hHandM : sumDeg dMinus = ePM + 2 * 0)
    (_hImbal : dPlus.length ≠ dMinus.length),
    let Hfrust := fun (l mE eBase eF : Int) => J * l * (2 * eF - mE) - (1 - l) * J * mE + eBase
    let dFrust :=
      b * ((Hfrust l0 mE0 eBase0 0 + Hfrust l1 mE1 eBase1 0) -
           (Hfrust l0 mE1 eBase1 0 + Hfrust l1 mE0 eBase0 0))
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((0 : Int) + (0 : Int))
    let dScale2 := b * (l0 - l1) * totalExcess2
    dFrust = 0 ∧ dFrust < dScale2 :=
  @frust_hremd_zero_bipartite_pumping_contrast
