/-
  Verified Lean 4.37.1 Solution for Theorem 29 (Connected-Sector Q4-Handle Obstruction):
  Connected Hypercube Handles, Tighter Stabilization Windows, and Additive Separation
  of Positive-Curvature Stiffness and Neighbor Averaging.

  Author: Aleksandr Safronov, in collaboration with AI.
  Self-contained Lean 4.37.1 module (zero sorry, zero native_decide, standard axioms only),
  verified against frozen challenge challenges/ConnectedQ4HandleChallenge.lean.in.
-/

import EmergenceProofs.ConnectedQ4HandleDefs
import EmergenceProofs.Q4PinchOffNoGo

namespace EmergenceProofs.ConnectedQ4Handle

open EmergenceProofs.Q4PinchOffNoGo

theorem connected_q4_convex_identity_dimer (gamma B t : Rat) :
    (6 / 7 : Rat) * energySaddle gamma 0 B t + (1 / 7 : Rat) * energyConnectedQ4 gamma 0 B t =
      energyDimer gamma 0 B t - (1 / 14 : Rat) * gamma := by
  unfold energySaddle energyDimer energyConnectedQ4 stateEnergy
  grind

theorem connected_q4_no_go_dimer
    (gamma B t : Rat) (hgamma : 0 < gamma) :
    energySaddle gamma 0 B t < energyDimer gamma 0 B t ∨
      energyConnectedQ4 gamma 0 B t < energyDimer gamma 0 B t := by
  have hid := connected_q4_convex_identity_dimer gamma B t
  grind

theorem connected_q4_convex_identity_dimer_alt (gamma B t : Rat) :
    (11 / 14 : Rat) * energySaddle gamma 0 B t + (3 / 14 : Rat) * energyConnectedQ4 gamma 0 B t =
      energyDimerAlt gamma 0 B t - (5 / 14 : Rat) * gamma := by
  unfold energySaddle energyDimerAlt energyConnectedQ4 stateEnergy
  grind

theorem connected_q4_no_go_dimer_alt
    (gamma B t : Rat) (hgamma : 0 < gamma) :
    energySaddle gamma 0 B t < energyDimerAlt gamma 0 B t ∨
      energyConnectedQ4 gamma 0 B t < energyDimerAlt gamma 0 B t := by
  have hid := connected_q4_convex_identity_dimer_alt gamma B t
  grind

theorem connected_handle_beats_disconnected_q4 (gamma alphaPos B t : Rat) :
    energyConnectedQ4 gamma alphaPos B t - energyQ4 gamma alphaPos B t =
      (1 / 4 : Rat) * gamma - (5 / 2 : Rat) * alphaPos := by
  unfold energyConnectedQ4 energyQ4 stateEnergy
  grind

theorem connected_handle_vs_dimer_gap (gamma alphaPos B t : Rat) :
    energyConnectedQ4 gamma alphaPos B t - energyDimer gamma alphaPos B t =
      gamma + 3 * alphaPos - (3 / 2 : Rat) * (B * t) := by
  unfold energyConnectedQ4 energyDimer stateEnergy
  grind

theorem connected_window_iff (gamma alphaPos B t : Rat) :
    (energyDimer gamma alphaPos B t < energySaddle gamma alphaPos B t ∧
      energyDimer gamma alphaPos B t < energyConnectedQ4 gamma alphaPos B t) ↔
    (gamma < B * t ∧ B * t < (2 / 3 : Rat) * gamma + 2 * alphaPos) := by
  have h1 := dimer_vs_saddle_gap gamma alphaPos B t
  have h2 := connected_handle_vs_dimer_gap gamma alphaPos B t
  grind

theorem paper_xiii_witness_violates_connected_handle :
    energyConnectedQ4 5 3 16 (2 / 3) = -(17 / 4) ∧
      energyConnectedQ4 5 3 16 (2 / 3) < energyDimer 5 3 16 (2 / 3) := by
  unfold energyConnectedQ4 energyDimer stateEnergy
  grind

theorem interior_connected_witness_exact :
    energyDimer 5 3 16 (1 / 2) = -(25 / 4) ∧
    energyDimerAlt 5 3 16 (1 / 2) = -(49 / 8) ∧
    energySaddle 5 3 16 (1 / 2) = -(11 / 2) ∧
    energyConnectedQ4 5 3 16 (1 / 2) = -(17 / 4) ∧
    energyQ4 5 3 16 (1 / 2) = 2 := by
  unfold energyDimer energyDimerAlt energySaddle energyConnectedQ4 energyQ4 stateEnergy
  grind

theorem factorial_energy_separation (gamma alphaPos B t : Rat) :
    energySaddle gamma alphaPos B t - energyDimerAlt gamma alphaPos B t =
      -(5 / 8 : Rat) * gamma + (1 / 4 : Rat) * alphaPos + (3 / 8 : Rat) * (B * t) := by
  unfold energySaddle energyDimerAlt stateEnergy
  grind

end EmergenceProofs.ConnectedQ4Handle
