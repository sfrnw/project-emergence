/-
  Exact O(N)-Canceling Coupling-Ladder g-H-REMD Swap Cancellation Theorem
  Companion formal verification for EXP-062c (H098a, H098b, H098c) and Theorem 23.

  Self-contained Lean 4 module (zero external dependencies, zero sorrys).
  Proves over arbitrary rational observables `Rat` (exact algebraic ring identity,
  hence valid identically over any ordered field embedding such as ℝ):
    1. `g_hremd_swap_cancellation_exact`: Every O(N) bulk energy term
       (E_spin, E_deg, E_kappa2, E_cong) cancels identically in the g-H-REMD
       Metropolis swap exponent, reducing it exactly to
       beta0 * (g_i - g_j) * (phiR_j - phiR_i).
    2. `g_hremd_swap_detailed_balance_negation`: Reversing the configuration pair
       (X_i, X_j) -> (X_j, X_i) negates the swap exponent identically.
    3. `g_hremd_swap_index_symmetry`: Simultaneous relabeling (i, j) -> (j, i)
       leaves the swap exponent invariant.
    4. `g_hremd_null_arm_zero_exponent` & `g_hremd_flat_torus_zero_exponent`:
       Exact zero-exponent identities for the uncoupled null arm (g_i = g_j = 0)
       and Ricci-flat torus control (phiR_i = phiR_j = 0).
    5. `g_hremd_downhill_well_promotion`: For beta0 > 0, g_i > g_j, and
       phiR_j > phiR_i, the swap exponent is strictly positive.
-/

namespace EmergenceProofs.GHremdCancellation

/-- Bulk geometry energy decomposition of a configuration X = (S, phi, G). -/
structure BulkGeomEnergy where
  eSpin   : Rat
  eDeg    : Rat
  eKappa2 : Rat
  eCong   : Rat
  deriving DecidableEq, Repr

/-- Total O(N) bulk geometric energy H_geom(S, G). -/
def BulkGeomEnergy.total (b : BulkGeomEnergy) : Rat :=
  b.eSpin + b.eDeg + b.eKappa2 + b.eCong

/-- Unified discrete Einstein-Hilbert replica Hamiltonian H_r(S, phi, G) = H_geom(S, G) - g_r * Phi_R(phi, G). -/
def replicaHamiltonian (b : BulkGeomEnergy) (g phiR : Rat) : Rat :=
  b.total - g * phiR

/-- Exact unsimplified Metropolis replica-exchange log-acceptance exponent between replicas i and j:
    Delta_swap = beta0 * ((H_i(X_i) + H_j(X_j)) - (H_i(X_j) + H_j(X_i))). -/
def swapExponentFull
    (beta0 g_i g_j : Rat)
    (b_i b_j : BulkGeomEnergy)
    (phiR_i phiR_j : Rat) : Rat :=
  beta0 * ((replicaHamiltonian b_i g_i phiR_i + replicaHamiltonian b_j g_j phiR_j)
         - (replicaHamiltonian b_j g_i phiR_j + replicaHamiltonian b_i g_j phiR_i))

/-- Reduced O(1) coupling-ladder g-H-REMD swap exponent. -/
def swapExponentReduced (beta0 g_i g_j phiR_i phiR_j : Rat) : Rat :=
  beta0 * (g_i - g_j) * (phiR_j - phiR_i)

/-- **Main Theorem (`g_hremd_swap_cancellation_exact`)**:
    For any two configurations X_i, X_j with arbitrary O(N) bulk spin, degree,
    curvature-squared, and congestion energies (including arbitrary discrete
    defect-sector jumps), all O(N) bulk terms cancel identically in the exact
    Metropolis swap exponent of constant-temperature coupling-ladder g-H-REMD. -/
theorem g_hremd_swap_cancellation_exact
    (beta0 g_i g_j : Rat)
    (b_i b_j : BulkGeomEnergy)
    (phiR_i phiR_j : Rat) :
    swapExponentFull beta0 g_i g_j b_i b_j phiR_i phiR_j =
      swapExponentReduced beta0 g_i g_j phiR_i phiR_j := by
  unfold swapExponentFull swapExponentReduced replicaHamiltonian BulkGeomEnergy.total
  grind

/-- Exact detailed-balance antisymmetry under swapping configurations X_i <-> X_j. -/
theorem g_hremd_swap_detailed_balance_negation
    (beta0 g_i g_j phiR_i phiR_j : Rat) :
    swapExponentReduced beta0 g_i g_j phiR_j phiR_i =
      -(swapExponentReduced beta0 g_i g_j phiR_i phiR_j) := by
  unfold swapExponentReduced
  grind

/-- Exact invariance under simultaneous replica relabeling (i, j) <-> (j, i). -/
theorem g_hremd_swap_index_symmetry
    (beta0 g_i g_j phiR_i phiR_j : Rat) :
    swapExponentReduced beta0 g_j g_i phiR_j phiR_i =
      swapExponentReduced beta0 g_i g_j phiR_i phiR_j := by
  unfold swapExponentReduced
  grind

/-- Uncoupled null arm (g_i = g_j = 0) yields identically zero swap exponent. -/
theorem g_hremd_null_arm_zero_exponent
    (beta0 : Rat) (b_i b_j : BulkGeomEnergy) (phiR_i phiR_j : Rat) :
    swapExponentFull beta0 0 0 b_i b_j phiR_i phiR_j = 0 := by
  rw [g_hremd_swap_cancellation_exact]
  unfold swapExponentReduced
  grind

/-- Frozen Ricci-flat torus (Phi_R(X_i) = Phi_R(X_j) = 0) yields identically zero swap exponent. -/
theorem g_hremd_flat_torus_zero_exponent
    (beta0 g_i g_j : Rat) (b_i b_j : BulkGeomEnergy) :
    swapExponentFull beta0 g_i g_j b_i b_j 0 0 = 0 := by
  rw [g_hremd_swap_cancellation_exact]
  unfold swapExponentReduced
  grind

/-- Downhill well promotion: when beta0 > 0, g_i > g_j, and phiR_j > phiR_i,
    swapping the deeper curvature well X_j into the stronger-coupling replica i
    has strictly positive Metropolis exponent (acceptance probability 1). -/
theorem g_hremd_downhill_well_promotion
    (beta0 g_i g_j phiR_i phiR_j : Rat)
    (hbeta : 0 < beta0)
    (hg : g_j < g_i)
    (hphi : phiR_i < phiR_j) :
    0 < swapExponentReduced beta0 g_i g_j phiR_i phiR_j := by
  unfold swapExponentReduced
  have h1 : 0 < g_i - g_j := by grind
  have h2 : 0 < phiR_j - phiR_i := by grind
  have h3 : 0 < beta0 * (g_i - g_j) := Rat.mul_pos hbeta h1
  exact Rat.mul_pos h3 h2

end EmergenceProofs.GHremdCancellation
