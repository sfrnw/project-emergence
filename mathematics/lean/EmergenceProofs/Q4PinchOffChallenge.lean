/-
  FROZEN LEAN 4 CHALLENGE FILE for Theorem 27 (EXP-062d).
  Committed strictly before Q4PinchOffNoGo.lean is implemented and judged by `lake comparator`.

  Author: Aleksandr Safronov, in collaboration with AI.
  NOTE: This file is intentionally NOT imported by EmergenceProofs.lean; it serves solely as
  the immutable statement specification for `lake comparator --config comparator_q4.json`.
-/

import EmergenceProofs.Q4PinchOffDefs

namespace EmergenceProofs.Q4PinchOffNoGo

theorem pure_quadratic_convex_identity (gamma B t : Rat) :
    (6 / 7 : Rat) * energySaddle gamma 0 B t + (1 / 7 : Rat) * energyQ4 gamma 0 B t =
      energyDimer gamma 0 B t - (3 / 28 : Rat) * gamma := sorry

theorem pure_quadratic_no_go_either_saddle_or_q4
    (gamma B t : Rat) (hgamma : 0 < gamma) :
    energySaddle gamma 0 B t < energyDimer gamma 0 B t ∨
      energyQ4 gamma 0 B t < energyDimer gamma 0 B t := sorry

theorem flat_vacuum_unique_minimizer
    (gamma alphaPos k : Rat) (hgamma : 0 < gamma) (halp : 0 ≤ alphaPos) :
    0 ≤ edgeGravityEnergy gamma alphaPos k ∧
      (edgeGravityEnergy gamma alphaPos k = 0 ↔ k = 0) := sorry

theorem dimer_vs_saddle_gap (gamma alphaPos B t : Rat) :
    energySaddle gamma alphaPos B t - energyDimer gamma alphaPos B t =
      (1 / 4 : Rat) * (B * t - gamma) := sorry

theorem q4_vs_dimer_gap (gamma alphaPos B t : Rat) :
    energyQ4 gamma alphaPos B t - energyDimer gamma alphaPos B t =
      (3 / 4 : Rat) * gamma + (11 / 2 : Rat) * alphaPos - (3 / 2 : Rat) * (B * t) := sorry

theorem dimer_beats_both_in_window
    (gamma alphaPos B t : Rat)
    (hlow : gamma < B * t)
    (hhigh : B * t < (1 / 2 : Rat) * gamma + (11 / 3 : Rat) * alphaPos) :
    energyDimer gamma alphaPos B t < energySaddle gamma alphaPos B t ∧
      energyDimer gamma alphaPos B t < energyQ4 gamma alphaPos B t := sorry

theorem stabilized_witness_exact :
    energyDimer 5 3 16 (2 / 3) = -(9 / 4) ∧
    energySaddle 5 3 16 (2 / 3) = -(5 / 6) ∧
    energyQ4 5 3 16 (2 / 3) = 2 := sorry

end EmergenceProofs.Q4PinchOffNoGo
