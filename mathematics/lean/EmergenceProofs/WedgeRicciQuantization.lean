/-
Theorem 19 (Dimension-Free Wedge-Ricci Quantization, Complete Mixed-Degree Flatness Classification,
Zero-Target-Degree Dimensional Staircase & Sharp Discharging Jump) + Barrier-Free Wedge Lemma.
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md
-/

namespace Emergence.WedgeRicciQuantization

/-- Exact integer flatness equation for Theorem 19's mixed-degree Ollivier-Ricci formula:
    kappa_OR^{(1/2)}(u, v) = 1/d_u + (1 + M)/d_v - 1 = 0
    <=> d_v + (1 + M) * d_u = d_u * d_v  (for d_u, d_v >= 1). -/
def IsRicciFlat (du dv M : Nat) : Prop :=
  dv + (1 + M) * du = du * dv

/-- Equal-degree flatness: when d_u = d_v = d >= 1, kappa = 0 iff M + 2 = d. -/
theorem flat_equal_degree_iff (d M : Nat) (hd : 1 ≤ d) :
    IsRicciFlat d d M ↔ M + 2 = d := by
  unfold IsRicciFlat
  have hsum : d + (1 + M) * d = d * (M + 2) := by
    calc d + (1 + M) * d = d * 1 + d * (1 + M) := by rw [Nat.mul_one, Nat.mul_comm]
      _ = d * (1 + (1 + M)) := by rw [← Nat.mul_add]
      _ = d * (M + 2) := by congr 1; omega
  constructor
  · intro h
    have h1 : d * (M + 2) = d * d := by omega
    exact Nat.eq_of_mul_eq_mul_left (by omega : 0 < d) h1
  · intro h
    subst h
    omega

/-- Complete classification of strictly mixed-degree flat edges (1 <= d_u < d_v, 0 <= M <= d_u - 1):
    THE UNIQUE INTEGER SOLUTION IN ALL OF N^3 IS (d_u = 2, d_v = 4, M = 1)! -/
theorem flat_mixed_degree_unique_2_4 (du dv M : Nat)
    (hdu : 1 ≤ du) (hlt : du < dv) (hM : M ≤ du - 1) (hflat : IsRicciFlat du dv M) :
    du = 2 ∧ dv = 4 ∧ M = 1 := by
  unfold IsRicciFlat at hflat
  have hmul : du * dv = (du - 1) * dv + dv := by
    calc du * dv = ((du - 1) + 1) * dv := by congr 1; omega
      _ = (du - 1) * dv + 1 * dv := by rw [Nat.add_mul]
      _ = (du - 1) * dv + dv := by rw [Nat.one_mul]
  have h1 : (du - 1) * dv = (1 + M) * du := by omega
  have hdu2 : 2 ≤ du := by
    cases Nat.eq_or_lt_of_le hdu with
    | inl heq =>
      subst heq
      simp at h1
      omega
    | inr hlt2 => exact hlt2
  by_cases h2 : du = 2
  · subst h2
    have hdv : dv = 2 + 2 * M := by omega
    have hM1 : M = 1 := by omega
    omega
  · have hdu3 : 3 ≤ du := by omega
    have hM_le : 1 + M ≤ du := by omega
    have hrhs_le : (1 + M) * du ≤ du * du := Nat.mul_le_mul_right du hM_le
    have hlhs_ge : (du - 1) * (du + 1) ≤ (du - 1) * dv :=
      Nat.mul_le_mul_left (du - 1) (by omega : du + 1 ≤ dv)
    have hdiff : (du - 1) * (du + 1) + 1 = du * du := by
      have hsub : du = (du - 1) + 1 := by omega
      calc (du - 1) * (du + 1) + 1
          = (du - 1) * ((du - 1) + 2) + 1 := by congr 2; omega
        _ = (du - 1) * (du - 1) + (du - 1) * 2 + 1 := by rw [Nat.mul_add]
        _ = ((du - 1) + 1) * ((du - 1) + 1) := by
              rw [Nat.add_mul, Nat.mul_add, Nat.mul_add, Nat.mul_one, Nat.one_mul]
              omega
        _ = du * du := by rw [← hsub]
    have hcases : (1 + M) * du = du * du ∨ (1 + M) * du + 1 = du * du := by omega
    cases hcases with
    | inl heq =>
      have hdv_le : dv ≤ du + 1 := by
        by_cases hle : dv ≤ du + 1
        · exact hle
        · have hge2 : du + 2 ≤ dv := by omega
          have hmul2 : (du - 1) * (du + 2) ≤ (du - 1) * dv := Nat.mul_le_mul_left (du - 1) hge2
          have hexp : (du - 1) * (du + 2) = (du - 1) * (du + 1) + (du - 1) := by
            calc (du - 1) * (du + 2) = (du - 1) * ((du + 1) + 1) := by congr 1
              _ = (du - 1) * (du + 1) + (du - 1) * 1 := by rw [Nat.mul_add]
              _ = (du - 1) * (du + 1) + (du - 1) := by rw [Nat.mul_one]
          omega
      have hdv_eq : dv = du + 1 := by omega
      subst hdv_eq
      omega
    | inr heq1 =>
      have hmod : ((1 + M) * du + 1) % du = (du * du) % du := congrArg (· % du) heq1
      rw [Nat.mul_comm (1 + M) du, Nat.mul_add_mod, Nat.mul_mod_right] at hmod
      have h1mod : 1 % du = 1 := Nat.mod_eq_of_lt (by omega)
      omega

/-- Exact vertex wedge-spin energy (scaled by 2 to stay in exact integers):
    2 * f(d) = alpha * d * (d - 1) - J_abs * d. -/
def scaledVertexEnergy (alpha J_abs d : Int) : Int :=
  alpha * d * (d - 1) - J_abs * d

/-- Theorem 19 Part 3 (Zero-Target-Degree Dimensional Staircase):
    For every dimension D >= 1 and couplings satisfying (4D - 2)*alpha < J_abs < 4D*alpha,
    the unique integer minimizer of the pure wedge-spin energy is the even degree d = 2D
    (with zero explicit target degree in the Hamiltonian). -/
theorem dimensional_staircase_unique_minimizer (D alpha J_abs d : Int)
    (halpha : 0 < alpha)
    (hlo : (4 * D - 2) * alpha < J_abs)
    (hhi : J_abs < 4 * D * alpha)
    (hne : d ≠ 2 * D) :
    scaledVertexEnergy alpha J_abs (2 * D) < scaledVertexEnergy alpha J_abs d := by
  unfold scaledVertexEnergy
  have hpoly : d * (d - 1) - (2 * D) * (2 * D - 1) = (d - 2 * D) * (d + 2 * D - 1) := by
    have hR : (d - 2 * D) * (d + 2 * D - 1) =
              d * d + d * (2 * D) - d - (2 * D) * d - (2 * D) * (2 * D) + 2 * D := by
      rw [Int.sub_mul, Int.mul_sub, Int.mul_add, Int.mul_sub, Int.mul_add, Int.mul_one, Int.mul_one]
      omega
    have hL : d * (d - 1) - (2 * D) * (2 * D - 1) = d * d - d - ((2 * D) * (2 * D) - 2 * D) := by
      rw [Int.mul_sub, Int.mul_sub, Int.mul_one, Int.mul_one]
    have hcomm : d * (2 * D) = (2 * D) * d := Int.mul_comm d (2 * D)
    omega
  have hfac :
      (alpha * d * (d - 1) - J_abs * d) - (alpha * (2 * D) * (2 * D - 1) - J_abs * (2 * D)) =
      (d - 2 * D) * (alpha * (d + 2 * D - 1) - J_abs) := by
    have h1 : alpha * d * (d - 1) - alpha * (2 * D) * (2 * D - 1) =
              alpha * (d - 2 * D) * (d + 2 * D - 1) := by
      calc alpha * d * (d - 1) - alpha * (2 * D) * (2 * D - 1)
          = alpha * (d * (d - 1)) - alpha * ((2 * D) * (2 * D - 1)) := by
              rw [Int.mul_assoc, Int.mul_assoc]
        _ = alpha * (d * (d - 1) - (2 * D) * (2 * D - 1)) := by rw [← Int.mul_sub]
        _ = alpha * ((d - 2 * D) * (d + 2 * D - 1)) := by rw [hpoly]
        _ = alpha * (d - 2 * D) * (d + 2 * D - 1) := by rw [Int.mul_assoc]
    have h2 : J_abs * d - J_abs * (2 * D) = (d - 2 * D) * J_abs := by
      rw [Int.mul_comm J_abs d, Int.mul_comm J_abs (2 * D), ← Int.sub_mul]
    calc (alpha * d * (d - 1) - J_abs * d) - (alpha * (2 * D) * (2 * D - 1) - J_abs * (2 * D))
        = (alpha * d * (d - 1) - alpha * (2 * D) * (2 * D - 1)) - (J_abs * d - J_abs * (2 * D)) := by omega
      _ = alpha * (d - 2 * D) * (d + 2 * D - 1) - (d - 2 * D) * J_abs := by rw [h1, h2]
      _ = (d - 2 * D) * (alpha * (d + 2 * D - 1)) - (d - 2 * D) * J_abs := by
            rw [Int.mul_comm alpha (d - 2 * D), Int.mul_assoc]
      _ = (d - 2 * D) * (alpha * (d + 2 * D - 1) - J_abs) := by rw [← Int.mul_sub]
  by_cases hgt : 2 * D < d
  · have hpos1 : 0 < d - 2 * D := by omega
    have hge : 4 * D ≤ d + 2 * D - 1 := by omega
    have hmul : 4 * D * alpha ≤ (d + 2 * D - 1) * alpha :=
      Int.mul_le_mul_of_nonneg_right hge (by omega)
    have hpos2 : 0 < alpha * (d + 2 * D - 1) - J_abs := by
      rw [Int.mul_comm alpha (d + 2 * D - 1)]
      omega
    have hprod : 0 < (d - 2 * D) * (alpha * (d + 2 * D - 1) - J_abs) :=
      Int.mul_pos hpos1 hpos2
    omega
  · have hlt : d < 2 * D := by omega
    have hneg1 : 0 < 2 * D - d := by omega
    have hle : d + 2 * D - 1 ≤ 4 * D - 2 := by omega
    have hmul : (d + 2 * D - 1) * alpha ≤ (4 * D - 2) * alpha :=
      Int.mul_le_mul_of_nonneg_right hle (by omega)
    have hneg2 : 0 < J_abs - alpha * (d + 2 * D - 1) := by
      rw [Int.mul_comm alpha (d + 2 * D - 1)]
      omega
    have hprod : 0 < (2 * D - d) * (J_abs - alpha * (d + 2 * D - 1)) :=
      Int.mul_pos hneg1 hneg2
    have hsign : (d - 2 * D) * (alpha * (d + 2 * D - 1) - J_abs) =
                 (2 * D - d) * (J_abs - alpha * (d + 2 * D - 1)) := by
      have hA : (d - 2 * D) = -(2 * D - d) := by omega
      have hB : (alpha * (d + 2 * D - 1) - J_abs) = -(J_abs - alpha * (d + 2 * D - 1)) := by omega
      rw [hA, hB, Int.neg_mul_neg]
    omega

/-- Theorem 19 Part 4 (Sharp Discharging Bound for Curvature-Forced d=3 -> d=4 Jump):
    Whenever gamma > 72*(6*alpha - J_abs), the flat d=4 per-vertex energy strictly beats
    the d=3 discharging lower bound (6*alpha - 2*J_abs < 3*alpha - (3/2)*J_abs + gamma/144). -/
theorem curvature_forced_3_to_4_energy_advantage (alpha J_abs gamma : Int)
    (hstrip : 72 * (6 * alpha - J_abs) < gamma) :
    144 * (6 * alpha - 2 * J_abs) < 144 * 3 * alpha - 72 * 3 * J_abs + gamma := by
  omega

/-- Barrier-Free Local Frustrated-Edge Annihilation Under Wedge Cost:
    Deleting any frustrated edge (S_u S_v = +1) between vertices of degrees d_u, d_v >= 2
    strictly lowers spin + wedge energy: dH_spin + dH_wedge = -J_abs - alpha * (d_u + d_v - 2) < 0. -/
theorem wedge_frustrated_edge_deletion_barrier_free (alpha J_abs du dv : Int)
    (halpha : 0 < alpha) (hJ : 0 < J_abs) (hdu : 2 ≤ du) (hdv : 2 ≤ dv) :
    -J_abs - alpha * (du + dv - 2) < 0 := by
  have h2 : 0 < alpha * (du + dv - 2) := Int.mul_pos halpha (by omega)
  omega

end Emergence.WedgeRicciQuantization
