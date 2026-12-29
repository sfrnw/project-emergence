/-
  Verified Lean 4 Solution for Theorem 27 (EXP-062d):
  Three-Point Convexity Obstruction to Linear 1-Ball Curvature Coupling
  and Positive-Curvature Einstein-Hilbert Stabilization.

  Author: Aleksandr Safronov, in collaboration with AI.
  Self-contained Lean 4.37.1 module (zero sorrys, zero custom axioms, verified by
  `lake comparator --config comparator_q4.json` against frozen Q4PinchOffChallenge.lean).
-/

import EmergenceProofs.Q4PinchOffDefs

namespace EmergenceProofs.Q4PinchOffNoGo

/-- Helper: square of any rational is nonnegative. -/
theorem rat_sq_nonneg (k : Rat) : 0 ≤ k * k := by
  by_cases hk : 0 ≤ k
  · exact Rat.mul_nonneg hk hk
  · have hneg : 0 ≤ -k := by grind
    have hmul : 0 ≤ (-k) * (-k) := Rat.mul_nonneg hneg hneg
    grind

/-- Helper: square of any nonzero rational is strictly positive. -/
theorem rat_sq_pos_of_ne_zero (k : Rat) (hk0 : k ≠ 0) : 0 < k * k := by
  by_cases hk : 0 < k
  · exact Rat.mul_pos hk hk
  · have hneg : 0 < -k := by grind
    have hmul : 0 < (-k) * (-k) := Rat.mul_pos hneg hneg
    grind

/-- Exact algebraic convex-combination identity at alpha_+ = 0. -/
theorem pure_quadratic_convex_identity (gamma B t : Rat) :
    (6 / 7 : Rat) * energySaddle gamma 0 B t + (1 / 7 : Rat) * energyQ4 gamma 0 B t =
      energyDimer gamma 0 B t - (3 / 28 : Rat) * gamma := by
  unfold energySaddle energyDimer energyQ4 stateEnergy
  grind

/-- **Main No-Go Theorem (`pure_quadratic_no_go_either_saddle_or_q4`)**:
    With pure quadratic curvature (alpha_+ = 0) and any gamma > 0, no choice of
    linear 1-ball parameters (B, t) can make the localized bipartite dimer strictly
    lower in energy than both the d12 = 4 shared-saddle and the Q4 hypercube pinch-off. -/
theorem pure_quadratic_no_go_either_saddle_or_q4
    (gamma B t : Rat) (hgamma : 0 < gamma) :
    energySaddle gamma 0 B t < energyDimer gamma 0 B t ∨
      energyQ4 gamma 0 B t < energyDimer gamma 0 B t := by
  have hid := pure_quadratic_convex_identity gamma B t
  grind

/-- Flat vacuum stability: for all gamma > 0 and alpha_+ >= 0, every edge has
    nonnegative gravitational energy, strictly positive whenever k != 0. -/
theorem flat_vacuum_unique_minimizer
    (gamma alphaPos k : Rat) (hgamma : 0 < gamma) (halp : 0 ≤ alphaPos) :
    0 ≤ edgeGravityEnergy gamma alphaPos k ∧
      (edgeGravityEnergy gamma alphaPos k = 0 ↔ k = 0) := by
  unfold edgeGravityEnergy
  constructor
  · have h1 : 0 ≤ k * k := rat_sq_nonneg k
    have h2 : 0 ≤ gamma * (k * k) := Rat.mul_nonneg (Rat.le_of_lt hgamma) h1
    by_cases hk : 0 < k
    · simp only [hk, ↓reduceIte]
      have h3 : 0 ≤ alphaPos * k := Rat.mul_nonneg halp (Rat.le_of_lt hk)
      grind
    · simp only [hk, ↓reduceIte]
      grind
  · constructor
    · intro h0
      by_cases hk0 : k = 0
      · exact hk0
      · exfalso
        have hkk : 0 < k * k := rat_sq_pos_of_ne_zero k hk0
        have hterm1 : 0 < gamma * (k * k) := Rat.mul_pos hgamma hkk
        by_cases hk : 0 < k
        · simp only [hk, ↓reduceIte] at h0
          have hterm2 : 0 ≤ alphaPos * k := Rat.mul_nonneg halp (Rat.le_of_lt hk)
          grind
        · simp only [hk, ↓reduceIte] at h0
          grind
    · intro hk0
      subst hk0
      grind

/-- Exact dimer-vs-saddle gap is strictly independent of alpha_+. -/
theorem dimer_vs_saddle_gap (gamma alphaPos B t : Rat) :
    energySaddle gamma alphaPos B t - energyDimer gamma alphaPos B t =
      (1 / 4 : Rat) * (B * t - gamma) := by
  unfold energySaddle energyDimer stateEnergy
  grind

/-- Exact Q4-vs-dimer gap increases linearly with alpha_+ (+11/2 * alpha_+). -/
theorem q4_vs_dimer_gap (gamma alphaPos B t : Rat) :
    energyQ4 gamma alphaPos B t - energyDimer gamma alphaPos B t =
      (3 / 4 : Rat) * gamma + (11 / 2 : Rat) * alphaPos - (3 / 2 : Rat) * (B * t) := by
  unfold energyQ4 energyDimer stateEnergy
  grind

/-- Exact simultaneous stabilization window: whenever gamma < B*t < (1/2)*gamma + (11/3)*alpha_+,
    the localized dimer strictly beats both the d12 = 4 shared-saddle and the Q4 hypercube pinch-off. -/
theorem dimer_beats_both_in_window
    (gamma alphaPos B t : Rat)
    (hlow : gamma < B * t)
    (hhigh : B * t < (1 / 2 : Rat) * gamma + (11 / 3 : Rat) * alphaPos) :
    energyDimer gamma alphaPos B t < energySaddle gamma alphaPos B t ∧
      energyDimer gamma alphaPos B t < energyQ4 gamma alphaPos B t := by
  have h1 := dimer_vs_saddle_gap gamma alphaPos B t
  have h2 := q4_vs_dimer_gap gamma alphaPos B t
  grind

/-- Exact certified stabilization witness at the frozen EXP-062d primary parameters
    (gamma = 5, alpha_+ = 3, B = 16, t = 2/3):
    dimer = -9/4 < 0 (beats flat vacuum), dimer < saddle = -5/6 (margin +17/12),
    and Q4 = +2 > 0 (forbids Q4 hypercube pinch-off altogether, margin +17/4). -/
theorem stabilized_witness_exact :
    energyDimer 5 3 16 (2 / 3) = -(9 / 4) ∧
    energySaddle 5 3 16 (2 / 3) = -(5 / 6) ∧
    energyQ4 5 3 16 (2 / 3) = 2 := by
  unfold energyDimer energySaddle energyQ4 stateEnergy
  grind

end EmergenceProofs.Q4PinchOffNoGo
