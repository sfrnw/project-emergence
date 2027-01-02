/-
  Shared exact rational energy definitions for Theorem 29:
  Connected-Sector Q4-Handle Obstruction, Strictly Tighter Stabilization Window,
  and Exact 2x2 Factorial Separation of Positive-Curvature Stiffness and Neighbor Averaging.

  Author: Aleksandr Safronov, in collaboration with AI.
  Imported by both the frozen Challenge template (challenges/ConnectedQ4HandleChallenge.lean.in)
  and the verified Solution module (ConnectedQ4Handle.lean).
-/

import EmergenceProofs.Q4PinchOffDefs

namespace EmergenceProofs.ConnectedQ4Handle

open EmergenceProofs.Q4PinchOffNoGo

/-- Exact invariants of the alternative archived connected adjacent dimer D*
    (K = 13/8, P = 9/4, X = 2, Y = 5/8; record coupled_2p_N36_s4). -/
def energyDimerAlt (gamma alphaPos B t : Rat) : Rat :=
  stateEnergy gamma alphaPos B t (13 / 8) (9 / 4) 2 (5 / 8)

/-- Exact invariants of the strictly connected bipartite 4-regular zero-congestion
    Q4-handle C_conn(N) glued to a flat torus T_{N-16} via two bipartite bridge edges,
    with the two particles on the antipodal edge of Q4
    (K = 9/4, P = 11/2, X = 2, Y = 2 for all admissible N >= 36). -/
def energyConnectedQ4 (gamma alphaPos B t : Rat) : Rat :=
  stateEnergy gamma alphaPos B t (9 / 4) (11 / 2) 2 2

end EmergenceProofs.ConnectedQ4Handle
