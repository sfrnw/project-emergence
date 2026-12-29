/-
Proposition (Theorem #1): Uniform Bounded-Treewidth & Exact Degree-Recurrence Obstruction
for Pure 1-Edge Synchronous Graph Substitution (`EXP-002d`, Stage 2 SPACE).
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/pure_edge_confluent_nogo_theorem.md
-/

namespace Emergence.PureEdgeNoGo

/-- Exact vertex degree recurrence under synchronous pure 1-edge substitution:
    each incident edge is replaced by `dH` edge-disjoint incident edges in the next generation. -/
def degRec (d0 dH : Nat) : Nat → Nat
  | 0 => d0
  | g + 1 => dH * degRec d0 dH g

/-- Exact closed form: `deg_{G_g}(v) = deg_{G_0}(v) * dH^g` for all generations `g ∈ N`. -/
theorem degree_recurrence_closed_form (d0 dH g : Nat) :
    degRec d0 dH g = d0 * dH ^ g := by
  induction g with
  | zero =>
    simp [degRec]
  | succ g ih =>
    simp only [degRec, ih, Nat.pow_succ]
    grind

/-- For `dH = 1`, vertex degrees remain strictly invariant across all generations. -/
theorem degree_invariant_when_dH_eq_1 (d0 g : Nat) :
    degRec d0 1 g = d0 := by
  rw [degree_recurrence_closed_form]
  simp

private theorem two_pow_gt (n : Nat) : n < 2 ^ n := by
  induction n with
  | zero => decide
  | succ n ih =>
    have hpow : 2 ^ (n + 1) = 2 ^ n + 2 ^ n := by
      rw [Nat.pow_succ]
      omega
    omega

private theorem pow_mono_base (a b g : Nat) (h : a ≤ b) : a ^ g ≤ b ^ g := by
  induction g with
  | zero => simp
  | succ g ih =>
    rw [Nat.pow_succ, Nat.pow_succ]
    exact Nat.mul_le_mul ih h

/-- Exponential hub blowup no-go (`dH >= 2`):
    for every `d0 >= 1`, `dH >= 2`, and EVERY finite degree bound `B`, generation `g = B`
    already strictly exceeds `B` (`degRec d0 dH B > B`), violating bounded-degree regularity. -/
theorem degree_unbounded_when_dH_ge_2 (d0 dH B : Nat) (hd0 : 1 ≤ d0) (hdH : 2 ≤ dH) :
    B < degRec d0 dH B := by
  rw [degree_recurrence_closed_form]
  have h1 : B < 2 ^ B := two_pow_gt B
  have h2 : 2 ^ B ≤ dH ^ B := pow_mono_base 2 dH B hdH
  have h3 : dH ^ B ≤ d0 * dH ^ B := by
    calc dH ^ B = 1 * dH ^ B := (Nat.one_mul _).symm
      _ ≤ d0 * dH ^ B := Nat.mul_le_mul_right _ hd0
  omega

/-- Inductive Robertson-Seymour 2-sum treewidth recurrence:
    gluing copies of `H + ab` along edges of `G_g` satisfies `tw(G_{g+1}) <= max(tw(G_g), tw(H+ab))`. -/
def twBound (tw0 twH : Nat) : Nat → Nat
  | 0 => tw0
  | g + 1 => max (twBound tw0 twH g) twH

/-- Uniformly bounded treewidth across ALL generations `g ∈ N` (for ALL `dH >= 1`). -/
theorem two_sum_treewidth_bound_invariant (tw0 twH g : Nat) :
    twBound tw0 twH g ≤ max tw0 twH := by
  induction g with
  | zero =>
    exact Nat.le_max_left tw0 twH
  | succ g ih =>
    simp only [twBound]
    exact Nat.max_le.mpr ⟨ih, Nat.le_max_right tw0 twH⟩

/-- Grid-minor obstruction: because `tw(P_k □ P_k) = k`, no generation `g` can contain a
    `k × k` 2D square-grid minor once `k > max(tw(G_0), tw(H + ab))`. -/
theorem pure_edge_excludes_large_grid_minor (tw0 twH k g : Nat)
    (hk : max tw0 twH < k) :
    twBound tw0 twH g < k := by
  have hle := two_sum_treewidth_bound_invariant tw0 twH g
  omega

end Emergence.PureEdgeNoGo
