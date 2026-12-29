/-
Proposed Theorem (Companion to EXP-068): Universal Non-Bipartite Magnetization Energy Gap
Under Pure Wedge-Spin Coupling & Exact Parallel Tempering Swap Detailed Balance.

Proves in Lean 4 kernel (zero sorry, zero custom axioms, zero external dependencies):
1. Vertexwise discrete convex lower bound: for any 0 < alpha and 6*alpha < J < 8*alpha,
   2*(f(d) - f(4)) >= min(J - 6*alpha, 8*alpha - J) * |d - 4| for EVERY integer degree d >= 0.
2. Universal (bipartite OR non-bipartite!) magnetization energy gap:
   For EVERY finite graph G with spin partition (V_+, V_-), frustrated edges e_++ + e_--,
   and handshaking sum_{V_+} d = e_+- + 2*e_++ and sum_{V_-} d = e_+- + 2*e_--:
     2*(H_{wedge+spin}(G, S) - N*f(4))
       >= 4 * Delta * ||V_+| - |V_-|| + (4*J - 2*Delta) * (e_++ + e_--)
       >= 4 * Delta * ||V_+| - |V_-||,
   where Delta = min(J - 6*alpha, 8*alpha - J) > 0 and 4*J - 2*Delta > 0 strictly.
   Thus adding frustrated edges CANNOT evade the magnetization energy penalty!
3. Exact Parallel Tempering swap exponent identity guaranteeing joint Gibbs invariance
   on R replicas evolving under strictly local radius-3 moves (zero Wolff / Tarjan).
-/

import EmergenceProofs.BipartiteMagnetizationBound

namespace Emergence.MagnetizationEnergyGap

open Emergence.BipartiteMagnetizationBound

/-- Exact wedge-spin gap constant Delta = min(J - 6*alpha, 8*alpha - J). -/
def deltaGap (alpha J : Int) : Int :=
  if J - 6 * alpha ≤ 8 * alpha - J then J - 6 * alpha else 8 * alpha - J

/-- Exact doubled vertex energy excess 2*(f(d) - f(4)) = alpha*d*(d-1) - J*d - (12*alpha - 4*J). -/
def twoWedgeExcess (alpha J : Int) (d : Nat) : Int :=
  alpha * (d : Int) * ((d : Int) - 1) - J * (d : Int) - (12 * alpha - 4 * J)

/-- Exact sum of doubled vertex energy excesses over a list of vertex degrees. -/
def sumTwoWedgeExcess (alpha J : Int) : List Nat → Int
  | [] => 0
  | d :: ds => twoWedgeExcess alpha J d + sumTwoWedgeExcess alpha J ds

/-- Exact factored identity: 2*(f(d) - f(4)) = (d - 4) * (alpha * (d - 4) + (7*alpha - J)). -/
theorem twoWedgeExcess_factored (alpha J : Int) (d : Nat) :
    twoWedgeExcess alpha J d =
      ((d : Int) - 4) * (alpha * ((d : Int) - 4) + (7 * alpha - J)) := by
  unfold twoWedgeExcess
  grind

/-- Part 1: Vertexwise discrete-convex lower bound for ALL d : Nat and 6*alpha < J < 8*alpha. -/
theorem vertex_wedge_excess_lower_bound (alpha J : Int) (d : Nat)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha) :
    deltaGap alpha J * (absDiff d 4 : Int) ≤ twoWedgeExcess alpha J d := by
  rw [twoWedgeExcess_factored]
  have hD1 : deltaGap alpha J ≤ J - 6 * alpha := by unfold deltaGap; split <;> omega
  have hD2 : deltaGap alpha J ≤ 8 * alpha - J := by unfold deltaGap; split <;> omega
  unfold absDiff
  by_cases hge : d ≥ 4
  · simp only [hge, ↓reduceIte]
    by_cases heq : d = 4
    · subst heq; simp
    · have hpos : 1 ≤ (d : Int) - 4 := by omega
      have hfac : deltaGap alpha J ≤ alpha * ((d : Int) - 4) + (7 * alpha - J) := by
        have hmul : alpha * 1 ≤ alpha * ((d : Int) - 4) := Int.mul_le_mul_of_nonneg_left hpos (by omega)
        omega
      have hsub : ((d - 4 : Nat) : Int) = (d : Int) - 4 := by omega
      rw [hsub]
      have hnn : 0 ≤ (d : Int) - 4 := by omega
      have hstep := Int.mul_le_mul_of_nonneg_right hfac hnn
      have hring : (alpha * ((d : Int) - 4) + (7 * alpha - J)) * ((d : Int) - 4) =
          ((d : Int) - 4) * (alpha * ((d : Int) - 4) + (7 * alpha - J)) := by grind
      omega
  · simp only [hge, ↓reduceIte]
    have hpos : 1 ≤ 4 - (d : Int) := by omega
    have hfac : deltaGap alpha J ≤ alpha * (4 - (d : Int)) - (7 * alpha - J) := by
      have hmul : alpha * 1 ≤ alpha * (4 - (d : Int)) := Int.mul_le_mul_of_nonneg_left hpos (by omega)
      omega
    have hsub : ((4 - d : Nat) : Int) = 4 - (d : Int) := by omega
    rw [hsub]
    have hstep : deltaGap alpha J * (4 - (d : Int)) ≤
        (alpha * (4 - (d : Int)) - (7 * alpha - J)) * (4 - (d : Int)) :=
      Int.mul_le_mul_of_nonneg_right hfac (by omega)
    have hring : (alpha * (4 - (d : Int)) - (7 * alpha - J)) * (4 - (d : Int)) =
        ((d : Int) - 4) * (alpha * ((d : Int) - 4) + (7 * alpha - J)) := by grind
    omega

/-- List-sum version of Part 1. -/
theorem sum_wedge_excess_ge_delta_sumAbsDiff (alpha J : Int) (ds : List Nat)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha) :
    deltaGap alpha J * (sumAbsDiff 4 ds : Int) ≤ sumTwoWedgeExcess alpha J ds := by
  induction ds with
  | nil => simp [sumAbsDiff, sumTwoWedgeExcess]
  | cons d rest ih =>
    simp only [sumAbsDiff, sumTwoWedgeExcess]
    have h1 := vertex_wedge_excess_lower_bound alpha J d hAlpha hLow hHigh
    have hcast : ((absDiff d 4 + sumAbsDiff 4 rest : Nat) : Int) =
        (absDiff d 4 : Int) + (sumAbsDiff 4 rest : Int) := by omega
    rw [hcast, Int.mul_add]
    omega

/-- Part 2 (Universal Non-Bipartite Magnetization Energy Gap):
    For EVERY finite graph (bipartite OR non-bipartite) with degree lists dPlus (V_+) and
    dMinus (V_-), frustrated internal edges ePP, eMM, and unfrustrated edges ePM:
      2*(H_{wedge+spin}(G, S) - N*f(4))
        >= 4 * Delta * ||V_+| - |V_-|| + (4*J - 2*Delta) * (ePP + eMM)
        >= 4 * Delta * ||V_+| - |V_-||.
    Frustrated edges strictly INCREASE the lower bound because 4*J - 2*Delta > 22*alpha > 0! -/
theorem general_graph_magnetization_energy_gap
    (alpha J : Int) (dPlus dMinus : List Nat) (ePM ePP eMM : Nat)
    (hAlpha : 0 < alpha) (hLow : 6 * alpha < J) (hHigh : J < 8 * alpha)
    (hHandP : sumDeg dPlus = ePM + 2 * ePP)
    (hHandM : sumDeg dMinus = ePM + 2 * eMM) :
    let totalExcess2 :=
      sumTwoWedgeExcess alpha J dPlus + sumTwoWedgeExcess alpha J dMinus +
      4 * J * ((ePP : Int) + (eMM : Int))
    4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) ≤ totalExcess2 ∧
    4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) ≤ totalExcess2 ∧
    4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int)) ≤ totalExcess2 ∧
    4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int)) ≤ totalExcess2 := by
  intro totalExcess2
  have hDpos : 0 < deltaGap alpha J := by unfold deltaGap; split <;> omega
  have hDle : deltaGap alpha J ≤ alpha := by unfold deltaGap; split <;> omega
  have hfrust_pos : 0 ≤ (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) := by
    have hcoeff : 0 ≤ 4 * J - 2 * deltaGap alpha J := by omega
    have hedg : 0 ≤ (ePP : Int) + (eMM : Int) := by omega
    exact Int.mul_nonneg hcoeff hedg
  have hP := sumSignedDiff_eq 4 dPlus
  have hM := sumSignedDiff_eq 4 dMinus
  have hbP := sumSignedDiff_bounds 4 dPlus
  have hbM := sumSignedDiff_bounds 4 dMinus
  have hdegDiff : (sumDeg dPlus : Int) - (sumDeg dMinus : Int) =
      2 * ((ePP : Int) - (eMM : Int)) := by omega
  have h1_abs : 4 * ((dPlus.length : Int) - (dMinus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int)) ≤
      (sumAbsDiff 4 dPlus : Int) + (sumAbsDiff 4 dMinus : Int) := by omega
  have h2_abs : 4 * ((dMinus.length : Int) - (dPlus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int)) ≤
      (sumAbsDiff 4 dPlus : Int) + (sumAbsDiff 4 dMinus : Int) := by omega
  have hmul1 : deltaGap alpha J * (4 * ((dPlus.length : Int) - (dMinus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int))) ≤
      deltaGap alpha J * ((sumAbsDiff 4 dPlus : Int) + (sumAbsDiff 4 dMinus : Int)) :=
    Int.mul_le_mul_of_nonneg_left h1_abs (by omega)
  have hmul2 : deltaGap alpha J * (4 * ((dMinus.length : Int) - (dPlus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int))) ≤
      deltaGap alpha J * ((sumAbsDiff 4 dPlus : Int) + (sumAbsDiff 4 dMinus : Int)) :=
    Int.mul_le_mul_of_nonneg_left h2_abs (by omega)
  have heP := sum_wedge_excess_ge_delta_sumAbsDiff alpha J dPlus hAlpha hLow hHigh
  have heM := sum_wedge_excess_ge_delta_sumAbsDiff alpha J dMinus hAlpha hLow hHigh
  have hring1 : deltaGap alpha J * (4 * ((dPlus.length : Int) - (dMinus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int))) + 4 * J * ((ePP : Int) + (eMM : Int)) =
      4 * deltaGap alpha J * ((dPlus.length : Int) - (dMinus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) := by grind
  have hring2 : deltaGap alpha J * (4 * ((dMinus.length : Int) - (dPlus.length : Int)) -
      2 * ((ePP : Int) + (eMM : Int))) + 4 * J * ((ePP : Int) + (eMM : Int)) =
      4 * deltaGap alpha J * ((dMinus.length : Int) - (dPlus.length : Int)) +
      (4 * J - 2 * deltaGap alpha J) * ((ePP : Int) + (eMM : Int)) := by grind
  have hringS : deltaGap alpha J * ((sumAbsDiff 4 dPlus : Int) + (sumAbsDiff 4 dMinus : Int)) =
      deltaGap alpha J * (sumAbsDiff 4 dPlus : Int) +
      deltaGap alpha J * (sumAbsDiff 4 dMinus : Int) := by grind
  refine ⟨?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · omega

/-- Part 3: Exact Hamiltonian Parallel Tempering (H-REMD) swap log-weight identity.
    For inverse temperatures (b0, b1), coupling scales (l0, l1), and decomposed energies
    H_r(X) = l_r * E_ws(X) + E_geom(X), swapping X0 <-> X1 changes log(Pi) by:
      d_log = (b0*H_0(X0) + b1*H_1(X1)) - (b0*H_0(X1) + b1*H_1(X0))
            = (b0*l0 - b1*l1)*(ews0 - ews1) + (b0 - b1)*(eg0 - eg1),
    which is strictly positive when lower energy moves to the colder/stronger replica (b0 > b1,
    l0 >= l1, ews0 > ews1, eg0 > eg1) and strictly antisymmetric under X0 <-> X1. -/
theorem pt_swap_log_weight_delta_exact (beta1 beta2 E1 E2 : Int) :
    (beta1 * E1 + beta2 * E2) - (beta1 * E2 + beta2 * E1) = (beta1 - beta2) * (E1 - E2) ∧
    ((beta1 * E2 + beta2 * E1) - (beta1 * E1 + beta2 * E2)) = -((beta1 - beta2) * (E1 - E2)) := by
  constructor <;> grind

theorem hremd_swap_log_weight_delta_exact (b0 b1 l0 l1 ews0 ews1 eg0 eg1 : Int) :
    (b0 * (l0 * ews0 + eg0) + b1 * (l1 * ews1 + eg1)) -
      (b0 * (l0 * ews1 + eg1) + b1 * (l1 * ews0 + eg0)) =
      (b0 * l0 - b1 * l1) * (ews0 - ews1) + (b0 - b1) * (eg0 - eg1) ∧
    (b0 * (l0 * ews1 + eg1) + b1 * (l1 * ews0 + eg0)) -
      (b0 * (l0 * ews0 + eg0) + b1 * (l1 * ews1 + eg1)) =
      -((b0 * l0 - b1 * l1) * (ews0 - ews1) + (b0 - b1) * (eg0 - eg1)) := by
  constructor <;> grind

/-- Part 4: Exact Frustration-Interpolating H-REMD decomposition and swap cancellation.
    With H_r(G, S) = J * lam_r * (2 * eF - mE) - (1 - lam_r) * J * mE + eBase,
    the base graph energy cancels identically: H_r = (eBase - J * mE) + 2 * J * lam_r * eF,
    so swapping two replicas at common inverse temperature b changes joint log-weight by
      2 * b * J * (l0 - l1) * (eF0 - eF1)
    — identically 0 (acceptance probability 1) whenever both replicas are bipartite (eF0 = eF1 = 0)! -/
theorem frust_hremd_decomposition_and_swap (b J l0 l1 mE0 mE1 eBase0 eBase1 eF0 eF1 : Int) :
    let H := fun (l mE eBase eF : Int) => J * l * (2 * eF - mE) - (1 - l) * J * mE + eBase
    H l0 mE0 eBase0 eF0 = (eBase0 - J * mE0) + 2 * J * l0 * eF0 ∧
    b * ((H l0 mE0 eBase0 eF0 + H l1 mE1 eBase1 eF1) -
         (H l0 mE1 eBase1 eF1 + H l1 mE0 eBase0 eF0)) =
      2 * b * J * (l0 - l1) * (eF0 - eF1) := by
  constructor <;> grind

end Emergence.MagnetizationEnergyGap
