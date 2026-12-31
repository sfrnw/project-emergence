import EmergenceProofs.SecondOrderTravelers
import EmergenceProofs.DominoRuns
import EmergenceProofs.HistoryReversal
import EmergenceProofs.ShapeCounting

/- Statement checks for the four modules on reversible counting rules and tied shapes.
   The expected types are kept apart from the proofs. An intentional change to an assumption or a
   conclusion requires a new review of the proof notes. These theorems await that review, so they
   are listed here and not in CheckAxioms.lean. -/

section Travelers
open Emergence.SecondOrderTravelers

-- The vocabulary, spelled out by its defining equations.
example (R : (Int × Int → Bool) → Int × Int → Bool) (p q : Int × Int → Bool) :
    step R ⟨p, q⟩ = ⟨q, fun v => xor (R q v) (p v)⟩ := rfl
example (F : Bool → Nat → Bool) (q : Int × Int → Bool) (x y : Int) :
    counting grid F q (x, y) = F (q (x, y))
      ([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)].countP q) := rfl
example (s : State (Int × Int)) : FinitePattern s ↔
    (∃ L : List (Int × Int), ∀ v, s.prev v = true → v ∈ L) ∧
    (∃ L : List (Int × Int), ∀ v, s.now v = true → v ∈ L) := Iff.rfl

example : ∀ (F : Bool → Nat → Bool), F false 0 = false →
    ∀ s : State (Int × Int), FinitePattern s → Nonempty s →
    ∀ T : Nat, 0 < T → ∀ a b : Int,
    (∀ x y : Int, (run (counting grid F) s T).prev (x + a, y + b) = s.prev (x, y) ∧
      (run (counting grid F) s T).now (x + a, y + b) = s.now (x, y)) →
    F false 1 = false ∧ a = 0 ∧ b = 0 :=
  @no_traveler_under_neighbor_counts

example : ∀ (d : Nat), 2 ≤ d → ∀ (F : Bool → Nat → Bool), F false 0 = false →
    ∀ s : State (Fin d → Int), FinitePattern s → Nonempty s →
    ∀ T : Nat, 0 < T → ∀ a : Fin d → Int,
    Shifted (fun v i => v i + a i) s (run (counting (cube d) F) s T) →
    F false 1 = false ∧ ∀ i, a i = 0 :=
  @no_traveler_in_dimension

example : ∀ (F : Bool → Nat → Bool), F false 0 = false →
    ∀ s : State (Int × Int), FinitePattern s → Nonempty s →
    ((∃ T, 0 < T ∧ run (counting grid F) s T = s) ↔ F false 1 = false) :=
  @repeats_in_place_iff

example : ∀ (F : Bool → Nat → Bool), F false 0 = false → F false 1 = true →
    ∀ s : State (Int × Int), FinitePattern s → Nonempty s →
    ∃ (t₀ : Nat) (e w n o : Int), ∀ k : Nat,
      let q := (run (counting grid F) s (t₀ + k)).now
      Top (fun v => v.1) q (e + k) ∧ Top (fun v => -v.1) q (w + k) ∧
      Top (fun v => v.2) q (n + k) ∧ Top (fun v => -v.2) q (o + k) :=
  @grid_growth

end Travelers

section Dominoes
open Emergence.SecondOrderTravelers Emergence.DominoRuns

example : ∀ (F : Bool → Nat → Bool), DominoTable F → ∀ x y dx dy fx fy : Int,
    ((dx = 1 ∨ dx = -1) ∧ dy = 0 ∧ fx = 0 ∧ (fy = 1 ∨ fy = -1)) ∨
      (dx = 0 ∧ (dy = 1 ∨ dy = -1) ∧ (fx = 1 ∨ fx = -1) ∧ fy = 0) →
    ∀ t : Nat, run (countingOver moore F)
      ⟨pair (x, y) (x + fx, y + fy), pair (x + dx, y + dy) (x + dx + fx, y + dy + fy)⟩ t =
      ⟨pair (x + t * dx, y + t * dy) (x + t * dx + fx, y + t * dy + fy),
       pair (x + (t + 1) * dx, y + (t + 1) * dy) (x + (t + 1) * dx + fx, y + (t + 1) * dy + fy)⟩ :=
  @grid_domino_runs

example : ∀ {V : Type} [DecidableEq V] (G : Graph V) (F : Bool → Nat → Bool), DominoTable F →
    ∀ a b : Nat → V,
    (∀ t, GridLike G (a t) (b t) (a (t + 1)) (b (t + 1)) (a (t + 2)) (b (t + 2))) →
    ∀ t, run (countingOver (closeList G) F) ⟨pair (a 0) (b 0), pair (a 1) (b 1)⟩ t =
      ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ :=
  @domino_runs_along_path

example : ∀ {V : Type} [DecidableEq V] (G : Graph V), Bipartite G → RingTest G →
    ∀ F : Bool → Nat → Bool, DominoTable F → ∀ a₀ b₀ a₁ b₁ : V, Square G a₁ b₁ a₀ b₀ →
    ∃ a b : Nat → V, a 0 = a₀ ∧ b 0 = b₀ ∧ a 1 = a₁ ∧ b 1 = b₁ ∧
      (∀ t, Square G (a (t + 1)) (b (t + 1)) (a t) (b t)) ∧
      ∀ t, run (countingOver (closeList G) F) ⟨pair a₀ b₀, pair a₁ b₁⟩ t =
        ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ :=
  @dominoes_run_on_ring_tested_sheets

example : RingTest grid ∧ Bipartite grid := ⟨grid_ring_test, grid_bipartite⟩

end Dominoes

section Reversal
open Emergence.SecondOrderTravelers Emergence.HistoryReversal

example : ∀ {V : Type} (R : (V → Bool) → V → Bool) (s : State V) (m : Nat),
    (∀ v, R (run R s m).now v = false) → ∀ k, k ≤ m →
    run R s (m + 1 + k) = ⟨(run R s (m - k)).now, (run R s (m - k)).prev⟩ :=
  @run_retraces

example : ∀ {S : Type} (Φ : S → S → S), (∀ q p, Φ q (Φ q p) = p) →
    ∀ x : Int → S, (∀ t, x (t + 1) = Φ (x t) (x (t - 1))) →
    ((∃ s r, x s = x (r + 1) ∧ x (s + 1) = x r) ↔
      (∃ m, Φ (x m) (x (m - 1)) = x (m - 1)) ∨ (∃ m, x (m + 1) = x m)) :=
  @reversed_pair_iff

example : ∀ {S : Type} (Φ : S → S → S), (∀ q p, Φ q (Φ q p) = p) →
    ∀ x : Int → S, (∀ t, x (t + 1) = Φ (x t) (x (t - 1))) →
    ∀ m : Int, (∀ t, x (2 * m - t) = x t) ↔ Φ (x m) (x (m - 1)) = x (m - 1) :=
  @mirror_at_tick_iff

end Reversal

section Shapes
open Emergence.ShapeCounting

example : ∀ (n : Nat) (Ω A : List (LabelledGraph n)), A.Nodup → (∀ G, G ∈ A → G ∈ Ω) →
    (∀ g G, G ∈ A → relabel g G ∈ A) →
    ∀ (E : LabelledGraph n → Int) (b : Int → Rat) (p : LabelledGraph n → LabelledGraph n → Rat),
    ReversibleChain Ω (fun G => b (E G)) p →
    ∀ μ : LabelledGraph n → Rat, Stationary Ω p μ →
    ∀ e : Int, (∀ G, G ∈ A → E G = e) → ∀ G : LabelledGraph n, G ∈ A →
    shapeWeight (relabelings n) A μ G * ((A.length : Rat) * (autCount (relabelings n) G : Rat)) =
      (factorial n : Rat) * total A μ :=
  @tied_graphs_weigh_inverse_symmetry

example : ∀ {X : Type} (Ω : List X) (w : X → Rat) (p : X → X → Rat), ReversibleChain Ω w p →
    ∀ μ : X → Rat, Stationary Ω p μ → ∃ c, ∀ x, x ∈ Ω → μ x = c * w x :=
  @stationary_is_weight

end Shapes

#print axioms Emergence.SecondOrderTravelers.no_return_of_single_birth
#print axioms Emergence.SecondOrderTravelers.return_has_zero_shift
#print axioms Emergence.SecondOrderTravelers.all_sides_grow
#print axioms Emergence.SecondOrderTravelers.no_traveler_under_neighbor_counts
#print axioms Emergence.SecondOrderTravelers.grid_growth
#print axioms Emergence.SecondOrderTravelers.grid_confined
#print axioms Emergence.SecondOrderTravelers.grid_periodic
#print axioms Emergence.SecondOrderTravelers.repeats_in_place_iff
#print axioms Emergence.SecondOrderTravelers.no_traveler_in_dimension
#print axioms Emergence.SecondOrderTravelers.line_has_traveler
#print axioms Emergence.DominoRuns.table23567_ok
#print axioms Emergence.DominoRuns.pair_step_iff
#print axioms Emergence.DominoRuns.domino_runs_in_corridor
#print axioms Emergence.DominoRuns.grid_domino_runs
#print axioms Emergence.DominoRuns.domino_runs_along_path
#print axioms Emergence.DominoRuns.every_domino_runs_forever
#print axioms Emergence.DominoRuns.dominoes_run_on_ring_tested_sheets
#print axioms Emergence.DominoRuns.grid_bipartite
#print axioms Emergence.DominoRuns.grid_ring_test
#print axioms Emergence.DominoRuns.link_rule_on_grid
#print axioms Emergence.HistoryReversal.mirror_at_tick_iff
#print axioms Emergence.HistoryReversal.mirror_between_ticks_iff
#print axioms Emergence.HistoryReversal.reversed_pair_iff
#print axioms Emergence.HistoryReversal.second_mirror_iff_period
#print axioms Emergence.HistoryReversal.xor_mirror_at_tick_iff
#print axioms Emergence.HistoryReversal.history_exists
#print axioms Emergence.HistoryReversal.run_retraces
#print axioms Emergence.HistoryReversal.counting_run_retraces_at_empty
#print axioms Emergence.HistoryReversal.grid_silent_iff_empty
#print axioms Emergence.HistoryReversal.grid_mirror_unique
#print axioms Emergence.ShapeCounting.class_size_mul_aut
#print axioms Emergence.ShapeCounting.stationary_is_weight
#print axioms Emergence.ShapeCounting.heat_bath_chain
#print axioms Emergence.ShapeCounting.equilibrium_shape_weight
#print axioms Emergence.ShapeCounting.tied_shape_weight
#print axioms Emergence.ShapeCounting.relabelings_count
#print axioms Emergence.ShapeCounting.sameShape_iff_isomorphic
#print axioms Emergence.ShapeCounting.tied_graphs_weigh_inverse_symmetry
#print axioms Emergence.ShapeCounting.tied_graphs_ratio
