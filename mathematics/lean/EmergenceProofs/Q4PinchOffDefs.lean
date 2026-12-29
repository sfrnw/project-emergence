/-
  Shared exact rational energy definitions for Theorem 27:
  Three-Point Convexity Obstruction to Linear 1-Ball Curvature Coupling
  and Positive-Curvature Einstein-Hilbert Stabilization.

  Author: Aleksandr Safronov, in collaboration with AI.
  Imported by both the frozen Challenge file (Q4PinchOffChallenge.lean)
  and the verified Solution file (Q4PinchOffNoGo.lean) for `lake comparator`.
-/

namespace EmergenceProofs.Q4PinchOffNoGo

/-- Exact discrete Einstein-Hilbert + positive-curvature + normalized 1-ball energy
    (relative to the flat Ricci-zero bipartite 4-regular vacuum). -/
def stateEnergy (gamma alphaPos B t k2 sumKPos phiR phiRNbr : Rat) : Rat :=
  gamma * k2 + alphaPos * sumKPos - B * ((1 - t) * phiR + t * phiRNbr)

/-- Exact invariants of the three 4-regular bipartite zero-congestion witnesses:
    A = c/3 (d12 = 4 shared-saddle), B = b/0 (d12 = 1 dimer), C = Q4 disjoint flat torus. -/
def energySaddle (gamma alphaPos B t : Rat) : Rat :=
  stateEnergy gamma alphaPos B t 1 (5 / 2) 2 (1 / 4)

def energyDimer (gamma alphaPos B t : Rat) : Rat :=
  stateEnergy gamma alphaPos B t (5 / 4) (5 / 2) 2 (1 / 2)

def energyQ4 (gamma alphaPos B t : Rat) : Rat :=
  stateEnergy gamma alphaPos B t 2 8 2 2

/-- Per-edge gravitational energy with positive-curvature stiffness. -/
def edgeGravityEnergy (gamma alphaPos k : Rat) : Rat :=
  gamma * (k * k) + alphaPos * (if 0 < k then k else 0)

end EmergenceProofs.Q4PinchOffNoGo
