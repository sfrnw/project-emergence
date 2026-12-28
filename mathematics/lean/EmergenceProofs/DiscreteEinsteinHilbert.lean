/-
Theorem 23 (Strictly Local Discrete Einstein-Hilbert Matter-Curvature Back-Reaction):
Lean 4 kernel verification of the exact Kawasaki energy delta, exact quadratic-completion
curvature-mediated binding identity, binary cross-term identity, and quadratic
non-collapse vertex lower bound (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md
-/

namespace Emergence.DiscreteEinsteinHilbert

/-- Every integer square is nonnegative: x * x >= 0. -/
theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have hneg : 0 ≤ -x := by omega
    have hprod : 0 ≤ (-x) * (-x) := Int.mul_nonneg hneg hneg
    rw [Int.neg_mul_neg] at hprod
    exact hprod

/-- Theorem 23 Part 1 (Exact 1-Hop Kawasaki Energy Delta):
    Swapping matter occupancies phi_u <-> phi_v at fixed curvature (R_u, R_v) changes
    -g * (phi_u * R_u + phi_v * R_v) by exact -g * (phi_v - phi_u) * (R_u - R_v). -/
theorem kawasaki_energy_delta_exact (g phi_u phi_v R_u R_v : Int) :
    (-g * (phi_v * R_u + phi_u * R_v)) - (-g * (phi_u * R_u + phi_v * R_v)) =
      -g * (phi_v - phi_u) * (R_u - R_v) := by
  grind

/-- Theorem 23 Part 2 (Exact Quadratic-Completion Curvature-Mediated Binding Identity):
    Scaled by 4 * gamma to stay in exact integers:
      4 * gamma * (gamma * kappa^2 - g * (phi_u + phi_v) * kappa)
      = (2 * gamma * kappa - g * (phi_u + phi_v))^2 - g^2 * (phi_u + phi_v)^2. -/
theorem quadratic_completion_binding_identity (gamma g kappa phi_u phi_v : Int) :
    4 * gamma * (gamma * kappa * kappa - g * (phi_u + phi_v) * kappa) =
      (2 * gamma * kappa - g * (phi_u + phi_v)) * (2 * gamma * kappa - g * (phi_u + phi_v)) -
      g * g * ((phi_u + phi_v) * (phi_u + phi_v)) := by
  grind

/-- Binary cross-term identity for phi_u, phi_v ∈ {0, 1}: (phi_u + phi_v)^2 = phi_u + phi_v + 2*phi_u*phi_v. -/
theorem binary_sum_sq (a b : Bool) :
    let xa : Int := if a then 1 else 0
    let xb : Int := if b then 1 else 0
    (xa + xb) * (xa + xb) = xa + xb + 2 * xa * xb := by
  cases a <;> cases b <;> decide

/-- Theorem 23 Part 4 (Quadratic Non-Collapse Vertex Lower Bound):
    For every integer degree d and lam, a:
      4 * lam * (lam * (d - 4)^2 - a * d) >= -(16 * lam * a + a^2). -/
theorem quadratic_non_collapse_vertex_bound (lam a d : Int) :
    -(16 * lam * a + a * a) ≤ 4 * lam * (lam * (d - 4) * (d - 4) - a * d) := by
  have hsq : 0 ≤ (2 * lam * (d - 4) - a) * (2 * lam * (d - 4) - a) :=
    int_sq_nonneg (2 * lam * (d - 4) - a)
  have hid :
      4 * lam * (lam * (d - 4) * (d - 4) - a * d) + (16 * lam * a + a * a) =
      (2 * lam * (d - 4) - a) * (2 * lam * (d - 4) - a) := by
    grind
  omega

end Emergence.DiscreteEinsteinHilbert
