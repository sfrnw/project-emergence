/-
Theorem 21 (Coordinate-Free Reversible Dynamics ISPG & CF-Q2R: Exact Bijectivity,
Involution Time-Reversal Symmetry, Conservation Laws, and Exact Period-6 Half-Step Q2R Breather).
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md
-/

namespace Emergence.CoordinateFreeReversibility

/-- 4-port local state at an active degree-4 vertex: opposite pairs are (a, a') and (b, b'). -/
abbrev Port4 := Bool × Bool × Bool × Bool

def b2n (b : Bool) : Nat := if b then 1 else 0

def portMass (s : Port4) : Nat :=
  let (a, a', b, b') := s
  b2n a + b2n a' + b2n b + b2n b'

/-- ISPG local elastic collision involution K_v:
    - Head-on opposite pair (1,1,0,0) <-> (0,0,1,1) scatters 90 degrees,
    - All other 14 states transport straight through (a <-> a', b <-> b'). -/
def ispgLocalK (s : Port4) : Port4 :=
  let (a, a', b, b') := s
  if portMass s == 2 && a == a' then
    (!a, !a', !b, !b')
  else
    (a', a, b', b)

/-- Theorem 21 Part 1 (ISPG Local Involution): K_v^2 = id on all 16 local states. -/
theorem ispgLocalK_involutive (s : Port4) : ispgLocalK (ispgLocalK s) = s := by
  rcases s with ⟨a, a', b, b'⟩
  cases a <;> cases a' <;> cases b <;> cases b' <;> decide

/-- Theorem 21 Part 1 (ISPG Exact Local Particle-Number Conservation). -/
theorem ispgLocalK_conserves_mass (s : Port4) : portMass (ispgLocalK s) = portMass s := by
  rcases s with ⟨a, a', b, b'⟩
  cases a <;> cases a' <;> cases b <;> cases b' <;> decide

/-- General time-reversal symmetry for any composition T_+ = R ∘ K of two involutions:
    T_- = K ∘ R is the exact two-sided inverse AND R (T_+^t (R x)) = T_-^t x for all t ∈ N. -/
def iter {α : Type} (f : α → α) : Nat → α → α
  | 0, x => x
  | t + 1, x => iter f t (f x)

theorem involution_pair_inverse_left {α : Type} (R K : α → α)
    (hR : ∀ x, R (R x) = x) (hK : ∀ x, K (K x) = x) (x : α) :
    K (R (R (K x))) = x := by
  rw [hR, hK]

theorem involution_pair_inverse_right {α : Type} (R K : α → α)
    (hR : ∀ x, R (R x) = x) (hK : ∀ x, K (K x) = x) (x : α) :
    R (K (K (R x))) = x := by
  rw [hK, hR]

theorem involution_pair_time_reversal {α : Type} (R K : α → α)
    (hR : ∀ x, R (R x) = x) (t : Nat) :
    ∀ x, R (iter (fun y => R (K y)) t (R x)) = iter (fun y => K (R y)) t x := by
  induction t with
  | zero =>
    intro x
    simp [iter, hR]
  | succ t ih =>
    intro x
    simp only [iter]
    have hstep : R (K (R x)) = R (K (R x)) := rfl
    rw [ih (K (R x))]

/-- Theorem 21 Part 1 (CF-Q2R Sublattice Involution):
    Updating all vertices in sublattice V_c (flipping v ∈ V_c iff its neighborhood sum = 2)
    depends ONLY on neighbors in the opposite sublattice, hence F_{V_c}^2 = id identically! -/
theorem cf_q2r_sublattice_involutive {V : Type}
    (inSub : V → Bool) (nbrSum : (V → Bool) → V → Nat)
    (hbip : ∀ σ τ v, inSub v = true →
      (∀ u, inSub u = false → σ u = τ u) → nbrSum σ v = nbrSum τ v) :
    let F : (V → Bool) → (V → Bool) := fun σ v =>
      if inSub v = true ∧ nbrSum σ v = 2 then !(σ v) else σ v
    ∀ σ v, F (F σ) v = σ v := by
  intro F σ v
  have hopp : ∀ u, inSub u = false → F σ u = σ u := by
    intro u hu
    simp [F, hu]
  by_cases hv : inSub v = true
  · have hsum : nbrSum (F σ) v = nbrSum σ v := hbip (F σ) σ v hv hopp
    simp only [F, hv, hsum, true_and]
    by_cases h2 : nbrSum σ v = 2
    · simp [h2]
    · simp [h2]
  · simp [F, hv]

/-- Theorem 21 Part 4(3) (Exact Period-6 Half-Step / Period-3 Full-Tick CF-Q2R Square Breather):
    Model a 4-cycle Q = {0, 1, 2, 3} embedded in any congestion-free bipartite flat 2D surface:
      - Q vertices: 0, 2 ∈ V_0 and 1, 3 ∈ V_1 (with edges 0-1, 1-2, 2-3, 3-0 inside Q,
        and 2 external neighbors each in the flat bulk, all initially 0).
      - Every bulk vertex outside Q has at most 1 neighbor inside Q (by (A^2)_{uw} <= 2,
        zero K_{2,3} congestion!). Thus while all bulk spins are 0, every bulk vertex has
        neighbor sum <= 1 != 2 and NEVER flips (strictly zero leakage)!
    We verify by exact kernel reduction that the 4-spin restriction (s0, s1, s2, s3) under
    alternating F_{V0} and F_{V1} executes the exact 6-half-step cycle U^3(1_Q) = 1_Q! -/
abbrev Q4 := Bool × Bool × Bool × Bool

def q2rV0 (q : Q4) : Q4 :=
  let (s0, s1, s2, s3) := q
  let n0 := b2n s1 + b2n s3
  let n2 := b2n s1 + b2n s3
  (if n0 == 2 then !s0 else s0, s1, if n2 == 2 then !s2 else s2, s3)

def q2rV1 (q : Q4) : Q4 :=
  let (s0, s1, s2, s3) := q
  let n1 := b2n s0 + b2n s2
  let n3 := b2n s0 + b2n s2
  (s0, if n1 == 2 then !s1 else s1, s2, if n3 == 2 then !s3 else s3)

def q2rFullTick (q : Q4) : Q4 := q2rV1 (q2rV0 q)

/-- Exact 6-half-step (3-full-tick) breather cycle on any congestion-free flat 2D surface:
    1_Q -> {v1,v3} -> {v1,v3} -> 1_Q -> {v0,v2} -> {v0,v2} -> 1_Q, with U^3(1_Q) = 1_Q
    and U^1(1_Q) ≠ 1_Q, U^2(1_Q) ≠ 1_Q (exact minimal full-tick period = 3)! -/
theorem cf_q2r_square_breather_exact_period6 :
    let q0 : Q4 := (true, true, true, true)
    let h1 := q2rV0 q0
    let h2 := q2rV1 h1
    let h3 := q2rV0 h2
    let h4 := q2rV1 h3
    let h5 := q2rV0 h4
    let h6 := q2rV1 h5
    h1 = (false, true, false, true) ∧
    h2 = (false, true, false, true) ∧
    h3 = (true, true, true, true) ∧
    h4 = (true, false, true, false) ∧
    h5 = (true, false, true, false) ∧
    h6 = (true, true, true, true) ∧
    q2rFullTick q0 ≠ q0 ∧
    q2rFullTick (q2rFullTick q0) ≠ q0 ∧
    q2rFullTick (q2rFullTick (q2rFullTick q0)) = q0 := by
  decide

end Emergence.CoordinateFreeReversibility
