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

example (s : State (Int × Int)) : Nonempty s ↔ ∃ v, s.prev v = true ∨ s.now v = true := Iff.rfl
example (h : Int × Int → Int) (q : Int × Int → Bool) (a : Int) : Top h q a ↔
    (∀ v, q v = true → h v ≤ a) ∧ ∃ v, q v = true ∧ h v = a := Iff.rfl
example (x₀ x₁ y₀ y₁ : Int) (s : State (Int × Int)) : InBox x₀ x₁ y₀ y₁ s ↔
    ∀ x y : Int, s.prev (x, y) = true ∨ s.now (x, y) = true →
      x₀ ≤ x ∧ x ≤ x₁ ∧ y₀ ≤ y ∧ y ≤ y₁ := Iff.rfl
example {V : Type} (R : (V → Bool) → V → Bool) (s : State V) (t : Nat) :
    run R s 0 = s ∧ run R s (t + 1) = step R (run R s t) := ⟨rfl, rfl⟩
example (d : Nat) (u v : Fin d → Int) : u ∈ (cube d).nbr v ↔
    ∃ i c, (c = 1 ∨ c = -1) ∧ u = fun j => if j = i then v j + c else v j := mem_cubeNbr u v
example (x : Int) : line.nbr x = [x + 1, x - 1] := rfl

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

example : ∀ (F : Bool → Nat → Bool), F false 0 = false → F false 1 = false →
    ∀ (s : State (Int × Int)) (x₀ x₁ y₀ y₁ : Int), InBox x₀ x₁ y₀ y₁ s →
    ∀ t : Nat, InBox x₀ x₁ y₀ y₁ (run (counting grid F) s t) :=
  @grid_confined

example : ∀ (F : Bool → Nat → Bool), F false 0 = false → F false 1 = false →
    ∀ (s : State (Int × Int)) (x₀ y₀ : Int) (m k : Nat), InBox x₀ (x₀ + m - 1) y₀ (y₀ + k - 1) s →
    ∃ T, 0 < T ∧ T ≤ 4 ^ (m * k) ∧ run (counting grid F) s T = s :=
  @grid_periodic

example : ∀ (t : Nat) (x : Int),
    let s : State Int := ⟨fun x => decide (x = 0), fun x => decide (x = 1)⟩
    parity false 0 = false ∧ (run (counting line parity) s t).prev x = decide (x = t) ∧
    (run (counting line parity) s t).now x = decide (x = t + 1) :=
  @line_has_traveler

end Travelers

section Dominoes
open Emergence.SecondOrderTravelers Emergence.DominoRuns

example (live : Bool) (c : Nat) : table23567 live c =
    (!live && (c == 2 || c == 3 || c == 5 || c == 6 || c == 7)) := rfl
example {V : Type} (N : V → List V) (F : Bool → Nat → Bool) (q : V → Bool) (v : V) :
    countingOver N F q v = F (q v) ((N v).countP q) := rfl
example {V : Type} [DecidableEq V] (a b v : V) : pair a b v = decide (v = a ∨ v = b) := rfl
example {V : Type} [DecidableEq V] (G : Graph V) (u v : V) : u ∈ closeList G v ↔
    u ≠ v ∧ (u ∈ G.nbr v ∨ 2 ≤ (G.nbr u).countP (fun w => decide (w ∈ G.nbr v))) :=
  mem_closeList G u v
example (u v : Int × Int) : u ∈ closeList grid v ↔ u ∈ moore v := close_on_grid u v
example (F : Bool → Nat → Bool) : DominoTable F ↔ F false 0 = false ∧
    F false 1 = false ∧ F false 2 = true ∧ F true 0 = false ∧ F true 1 = false :=
  ⟨fun h => ⟨h.1, h.2, h.3, h.4, h.5⟩, fun h => ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2⟩⟩
example {V : Type} (G : Graph V) (a b c d : V) : Square G a b c d ↔ b ∈ G.nbr a ∧ c ∈ G.nbr a ∧
    d ∈ G.nbr b ∧ d ∈ G.nbr c ∧ c ≠ b ∧ d ≠ a :=
  ⟨fun h => ⟨h.1, h.2, h.3, h.4, h.5, h.6⟩,
   fun h => ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2.1, h.2.2.2.2.2⟩⟩
example {V : Type} [DecidableEq V] (G : Graph V) (am bm a b ap bp : V) :
    GridLike G am bm a b ap bp ↔ Square G a b am bm ∧ Square G a b ap bp ∧ am ≠ ap ∧ bm ≠ bp ∧
      (∀ c d, Square G a b c d → (c = am ∧ d = bm) ∨ (c = ap ∧ d = bp)) ∧
      (∀ v, ¬ (v ∈ G.nbr a ∧ v ∈ G.nbr b)) ∧
      (∀ v, v ∉ G.nbr a → v ∉ G.nbr b → ¬ (2 ≤ shared G a v ∧ 2 ≤ shared G b v)) :=
  ⟨fun h => ⟨h.1, h.2, h.3, h.4, h.5, h.6, h.7⟩, fun h => ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1,
    h.2.2.2.2.1, h.2.2.2.2.2.1, h.2.2.2.2.2.2⟩⟩
example {V : Type} (G : Graph V) : Bipartite G ↔
    ∃ color : V → Bool, ∀ u v, u ∈ G.nbr v → color u ≠ color v := Iff.rfl
example {V : Type} (G : Graph V) : RingTest G ↔
    (∀ u v w p q, v ∈ G.nbr u → w ∈ G.nbr u → v ≠ w → p ≠ u → q ≠ u →
      p ∈ G.nbr v → p ∈ G.nbr w → q ∈ G.nbr v → q ∈ G.nbr w → p = q) ∧
    (∀ u v, v ∈ G.nbr u → ∃ w w', w ≠ w' ∧ ∀ z, (z = w ∨ z = w') ↔
      (z ∈ G.nbr u ∧ z ≠ v ∧ ∃ p, p ≠ u ∧ p ∈ G.nbr v ∧ p ∈ G.nbr z)) := Iff.rfl

example : ∀ {V : Type} [DecidableEq V] (N : V → List V), (∀ v, (N v).Nodup) → (∀ v, v ∉ N v) →
    ∀ F : Bool → Nat → Bool, DominoTable F → ∀ am bm a b ap bp : V, a ≠ b →
    (step (countingOver N F) ⟨pair am bm, pair a b⟩ = ⟨pair a b, pair ap bp⟩ ↔
      ∀ v, (a ∈ N v ∧ b ∈ N v) ↔ ¬ ((v = am ∨ v = bm) ↔ (v = ap ∨ v = bp))) :=
  @pair_step_iff

example : ∀ {V : Type} [DecidableEq V] (G : Graph V), Bipartite G →
    (∀ a b, b ∈ G.nbr a → ∃ c d c' d', Square G a b c d ∧ Square G a b c' d' ∧ c ≠ c' ∧ d ≠ d' ∧
      ∀ x y, Square G a b x y → (x = c ∧ y = d) ∨ (x = c' ∧ y = d')) →
    ∀ F : Bool → Nat → Bool, DominoTable F → ∀ a₀ b₀ a₁ b₁ : V, Square G a₁ b₁ a₀ b₀ →
    ∃ a b : Nat → V, a 0 = a₀ ∧ b 0 = b₀ ∧ a 1 = a₁ ∧ b 1 = b₁ ∧
      (∀ t, GridLike G (a t) (b t) (a (t + 1)) (b (t + 1)) (a (t + 2)) (b (t + 2))) ∧
      ∀ t, run (countingOver (closeList G) F) ⟨pair a₀ b₀, pair a₁ b₁⟩ t =
        ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ :=
  @every_domino_runs_forever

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

example : ∀ {S : Type} (Φ : S → S → S), (∀ q p, Φ q (Φ q p) = p) →
    ∀ x : Int → S, (∀ t, x (t + 1) = Φ (x t) (x (t - 1))) →
    ∀ m : Int, (∀ t, x (2 * m + 1 - t) = x t) ↔ x (m + 1) = x m :=
  @mirror_between_ticks_iff

example : ∀ {V : Type} (R : (V → Bool) → V → Bool) (x : Int → V → Bool),
    (∀ t, x (t + 1) = fun v => xor (R (x t) v) (x (t - 1) v)) →
    ∀ m : Int, (∀ t, x (2 * m - t) = x t) ↔ ∀ v, R (x m) v = false :=
  @xor_mirror_at_tick_iff

example : ∀ {S : Type} (x : Int → S) (n n' : Int), (∀ t, x (n - t) = x t) →
    ((∀ t, x (n' - t) = x t) ↔ ∀ t, x (t + (n' - n)) = x t) :=
  @second_mirror_iff_period

example : ∀ (F : Bool → Nat → Bool), F false 0 = false → F false 1 = true →
    ∀ q : Int × Int → Bool, FiniteSupport q →
    ((∀ v, counting grid F q v = false) ↔ ∀ v, q v = false) :=
  @grid_silent_iff_empty

example : ∀ (F : Bool → Nat → Bool), F false 0 = false → F false 1 = true →
    ∀ x : Int → Int × Int → Bool, (∀ t, x (t + 1) = fun v => xor (counting grid F (x t) v) (x (t - 1) v)) →
    FiniteSupport (x 0) ∧ FiniteSupport (x 1) → (∃ v, x 0 v = true ∨ x 1 v = true) →
    ∀ n n' : Int, (∀ t, x (n - t) = x t) → (∀ t, x (n' - t) = x t) → n = n' :=
  @grid_mirror_unique

end Reversal

section Shapes
open Emergence.ShapeCounting

example {n : Nat} (g : Relabeling n) (G : LabelledGraph n) (i j : Fin n) :
    (relabel g G).adj i j = G.adj (g.inv i) (g.inv j) := rfl
example {n : Nat} (G H : LabelledGraph n) : SameShape (relabelings n) G H ↔
    ∃ g : Relabeling n, ∀ i j, G.adj i j = H.adj (g.to i) (g.to j) := sameShape_iff_isomorphic G H
example {n : Nat} (g : Relabeling n) : g ∈ (relabelings n).elems := mem_allRelabelings g
example (n : Nat) : (relabelings n).elems.Nodup ∧ (relabelings n).elems.length = factorial n :=
  ⟨allRelabelings_nodup n, relabelings_count n⟩
open Classical in
example {n : Nat} (G : LabelledGraph n) : autCount (relabelings n) G =
    (relabelings n).elems.countP (fun g => decide (relabel g G = G)) := rfl
open Classical in
example {n : Nat} (A : List (LabelledGraph n)) (μ : LabelledGraph n → Rat) (G : LabelledGraph n) :
    shapeWeight (relabelings n) A μ G =
      ((A.filter fun H => decide (SameShape (relabelings n) G H)).map μ).sum := rfl
example {X : Type} (Ω : List X) (p : X → X → Rat) (μ : X → Rat) : Stationary Ω p μ ↔
    ∀ y, y ∈ Ω → (Ω.map fun x => μ x * p x y).sum = μ y := Iff.rfl
example {X : Type} (Ω : List X) (w : X → Rat) (p : X → X → Rat) : ReversibleChain Ω w p ↔
    (∀ x, x ∈ Ω → 0 < w x) ∧ (∀ x y, x ∈ Ω → y ∈ Ω → 0 ≤ p x y) ∧
    (∀ x, x ∈ Ω → (Ω.map (p x)).sum = 1) ∧
    (∀ x y, x ∈ Ω → y ∈ Ω → w x * p x y = w y * p y x) ∧
    (∀ x y, x ∈ Ω → y ∈ Ω → Reaches Ω p x y) :=
  ⟨fun h => ⟨h.1, h.2, h.3, h.4, h.5⟩, fun h => ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2⟩⟩
example {X : Type} (Ω : List X) (w : X → Rat) (h : ∀ x, x ∈ Ω → 0 < w x) :
    ReversibleChain Ω w (fun _ y => w y * (total Ω w)⁻¹) := heat_bath_chain Ω w h

example : ∀ (n : Nat) (Ω A : List (LabelledGraph n)), A.Nodup → (∀ G, G ∈ A → G ∈ Ω) →
    (∀ g G, G ∈ A → relabel g G ∈ A) →
    ∀ {Energy : Type} (E : LabelledGraph n → Energy) (b : Energy → Rat)
      (p : LabelledGraph n → LabelledGraph n → Rat),
    ReversibleChain Ω (fun G => b (E G)) p →
    ∀ μ : LabelledGraph n → Rat, Stationary Ω p μ → (Ω.map μ).sum = 1 →
    ∀ e : Energy, (∀ G, G ∈ A → E G = e) → ∀ G : LabelledGraph n, G ∈ A →
    0 < total A μ ∧ shapeWeight (relabelings n) A μ G / total A μ =
      (factorial n : Rat) / ((A.length : Rat) * (autCount (relabelings n) G : Rat)) :=
  @tied_graphs_conditional_probability

example : ∀ {P X : Type} (Γ : FiniteAction P X) (Ω : List X), Ω.Nodup →
    (∀ g x, x ∈ Ω → Γ.act g x ∈ Ω) → ∀ w : X → Rat, (∀ g x, w (Γ.act g x) = w x) →
    ∀ p : X → X → Rat, ReversibleChain Ω w p → ∀ μ : X → Rat, Stationary Ω p μ →
    ∃ c, ∀ x, x ∈ Ω →
      shapeWeight Γ Ω μ x * (autCount Γ x : Rat) = c * (Γ.elems.length : Rat) * w x :=
  @equilibrium_shape_weight

example : ∀ (n : Nat) (Ω A : List (LabelledGraph n)), A.Nodup → (∀ G, G ∈ A → G ∈ Ω) →
    (∀ g G, G ∈ A → relabel g G ∈ A) →
    ∀ {Energy : Type} (E : LabelledGraph n → Energy) (b : Energy → Rat) (p : LabelledGraph n → LabelledGraph n → Rat),
    ReversibleChain Ω (fun G => b (E G)) p →
    ∀ μ : LabelledGraph n → Rat, Stationary Ω p μ →
    ∀ e : Energy, (∀ G, G ∈ A → E G = e) → ∀ G : LabelledGraph n, G ∈ A →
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
#print axioms Emergence.ShapeCounting.tied_graphs_conditional_probability
#print axioms Emergence.ShapeCounting.tied_graphs_ratio
