/-
Equilibrium among tied labelled graphs weighs every shape by the inverse of its symmetry count.
Lean 4 kernel verification (core library only).
Companion prose proof: mathematics/proofs/tied_shapes_weigh_inverse_symmetry.md
-/

namespace Emergence.ShapeCounting

/-! ## Finite groups acting on states -/

/-- A finite set of invertible operations on `X`, listed without repetition, for example a group. Associativity and a
neutral element are not needed below. Relabelings form a true group. -/
structure FiniteAction (P X : Type) where
  elems : List P
  nodup : elems.Nodup
  complete : ∀ g, g ∈ elems
  mul : P → P → P
  inv : P → P
  act : P → X → X
  inv_mul_cancel : ∀ g h, mul (inv g) (mul g h) = h
  mul_inv_cancel : ∀ g h, mul g (mul (inv g) h) = h
  act_mul : ∀ g h x, act (mul g h) x = act g (act h x)
  act_inv_act : ∀ g x, act (inv g) (act g x) = x

open Classical in
/-- Number of group elements that fix `x`. -/
noncomputable def autCount {P X : Type} (Γ : FiniteAction P X) (x : X) : Nat :=
  Γ.elems.countP fun g => decide (Γ.act g x = x)

/-- `y` arises from `x` by a group element. -/
def SameShape {P X : Type} (Γ : FiniteAction P X) (x y : X) : Prop := ∃ g, Γ.act g x = y

/-- The list `A` contains with every state all states of the same shape. -/
def ClosedUnder {P X : Type} (Γ : FiniteAction P X) (A : List X) : Prop :=
  ∀ g x, x ∈ A → Γ.act g x ∈ A

open Classical in
/-- The members of `A` with the shape of `x`. -/
noncomputable def shapeClass {P X : Type} (Γ : FiniteAction P X) (A : List X) (x : X) : List X :=
  A.filter fun y => decide (SameShape Γ x y)

open Classical in
theorem sum_indicator {X : Type} (z : X) : ∀ A : List X, A.Nodup → z ∈ A →
    (A.map fun y => if z = y then 1 else 0).sum = 1
  | [], _, h => by cases h
  | a :: A, hn, h => by
    rw [List.nodup_cons] at hn
    by_cases hza : z = a
    · subst hza
      have h0 : ∀ B : List X, z ∉ B → (B.map fun y => if z = y then 1 else 0).sum = 0 := by
        intro B
        induction B with
        | nil => intro _; rfl
        | cons b B ih =>
          intro hB
          rw [List.mem_cons, not_or] at hB
          simp [hB.1, ih hB.2]
      simp [h0 A hn.1]
    · have hA : z ∈ A := by
        cases h with
        | head => exact absurd rfl hza
        | tail _ h => exact h
      simp [hza, sum_indicator z A hn.2 hA]

theorem sum_map_add {X : Type} (f g : X → Nat) : ∀ A : List X,
    (A.map fun y => f y + g y).sum = (A.map f).sum + (A.map g).sum
  | [] => rfl
  | a :: A => by
    simp only [List.map_cons, List.sum_cons, sum_map_add f g A]
    omega

open Classical in
/-- Sorting group elements by where they send `x` counts each of them once. -/
theorem sum_fibers {P X : Type} (f : P → X) (A : List X) (hA : A.Nodup) :
    ∀ L : List P, (∀ g, g ∈ L → f g ∈ A) →
      (A.map fun y => L.countP fun g => decide (f g = y)).sum = L.length
  | [], _ => by
    have : ∀ B : List X, (B.map fun _ => 0).sum = 0 := by
      intro B
      induction B with
      | nil => rfl
      | cons b B ih => simp [ih]
    simpa using this A
  | g :: L, h => by
    have ih := sum_fibers f A hA L (fun k hk => h k (List.mem_cons_of_mem _ hk))
    have h1 := sum_indicator (f g) A hA (h g List.mem_cons_self)
    simp only [List.countP_cons, List.length_cons, decide_eq_true_eq]
    rw [sum_map_add, ih, h1]

theorem translate_perm {P X : Type} (Γ : FiniteAction P X) (g : P) :
    (Γ.elems.map (Γ.mul g)).Perm Γ.elems := by
  have hinj : ∀ a b, Γ.mul g a = Γ.mul g b → a = b := by
    intro a b hab
    have := congrArg (Γ.mul (Γ.inv g)) hab
    rwa [Γ.inv_mul_cancel, Γ.inv_mul_cancel] at this
  apply (List.perm_ext_iff_of_nodup ?_ Γ.nodup).mpr
  · intro a
    refine ⟨fun _ => Γ.complete a, fun _ => ?_⟩
    exact List.mem_map.mpr ⟨Γ.mul (Γ.inv g) a, Γ.complete _, Γ.mul_inv_cancel g a⟩
  · exact List.Pairwise.map _ (fun a b hab h => hab (hinj a b h)) Γ.nodup

open Classical in
/-- Every state of the shape of `x` is reached from `x` by equally many group elements. -/
theorem fiber_count {P X : Type} (Γ : FiniteAction P X) (x y : X) :
    (Γ.elems.countP fun g => decide (Γ.act g x = y)) =
      if SameShape Γ x y then autCount Γ x else 0 := by
  by_cases h : SameShape Γ x y
  · obtain ⟨g, rfl⟩ := h
    have hs : SameShape Γ x (Γ.act g x) := ⟨g, rfl⟩
    rw [ite_eq_left hs, ← (translate_perm Γ g).countP_eq, List.countP_map]
    unfold autCount
    congr 1
    funext k
    simp only [Function.comp, Γ.act_mul, decide_eq_decide]
    constructor
    · intro e
      have := congrArg (Γ.act (Γ.inv g)) e
      rwa [Γ.act_inv_act, Γ.act_inv_act] at this
    · intro e
      rw [e]
  · rw [ite_eq_right h, List.countP_eq_zero]
    intro g _ hg
    exact h ⟨g, by simpa using hg⟩

open Classical in
/-- **Orbit counting.** The number of members of `A` with the shape of `x`, times the number of
symmetries of `x`, is the order of the group. -/
theorem class_size_mul_aut {P X : Type} (Γ : FiniteAction P X) (A : List X) (hA : A.Nodup)
    (hc : ClosedUnder Γ A) (x : X) (hx : x ∈ A) :
    (shapeClass Γ A x).length * autCount Γ x = Γ.elems.length := by
  have h := sum_fibers (fun g => Γ.act g x) A hA Γ.elems (fun g _ => hc g x hx)
  have e : (fun y => Γ.elems.countP fun g => decide (Γ.act g x = y)) =
      fun y => if SameShape Γ x y then autCount Γ x else 0 := funext (fiber_count Γ x)
  rw [e] at h
  rw [← h]
  have : ∀ B : List X, (B.filter fun y => decide (SameShape Γ x y)).length * autCount Γ x =
      (B.map fun y => if SameShape Γ x y then autCount Γ x else 0).sum := by
    intro B
    induction B with
    | nil => simp
    | cons b B ih =>
      by_cases hb : SameShape Γ x b
      · simp [hb, ← ih, Nat.add_mul, Nat.add_comm]
      · simp [hb, ← ih]
  exact this A

/-! ## Weighted sums over lists -/

/-- Sum of `f` over a list of states. -/
def total {X : Type} (L : List X) (f : X → Rat) : Rat := (L.map f).sum

theorem total_cons {X : Type} (a : X) (L : List X) (f : X → Rat) :
    total (a :: L) f = f a + total L f := by simp [total]

theorem total_const {X : Type} (f : X → Rat) (c : Rat) : ∀ L : List X, (∀ x, x ∈ L → f x = c) →
    total L f = (L.length : Rat) * c
  | [], _ => by simp [total]
  | a :: L, h => by
    rw [total_cons, h a List.mem_cons_self,
      total_const f c L (fun x hx => h x (List.mem_cons_of_mem _ hx)), List.length_cons]
    have : ((L.length + 1 : Nat) : Rat) = (L.length : Rat) + 1 := by simp
    rw [this]
    grind

theorem total_congr {X : Type} (f g : X → Rat) : ∀ L : List X, (∀ x, x ∈ L → f x = g x) →
    total L f = total L g
  | [], _ => rfl
  | a :: L, h => by
    rw [total_cons, total_cons, h a List.mem_cons_self,
      total_congr f g L (fun x hx => h x (List.mem_cons_of_mem _ hx))]

theorem total_mul_left {X : Type} (c : Rat) (f : X → Rat) : ∀ L : List X,
    total L (fun x => c * f x) = c * total L f
  | [] => by simp [total]
  | a :: L => by
    rw [total_cons, total_cons, total_mul_left c f L]
    grind

theorem total_sub {X : Type} (f g : X → Rat) : ∀ L : List X,
    total L (fun x => f x - g x) = total L f - total L g
  | [] => by
    simp only [total, List.map_nil, List.sum_nil]
    grind
  | a :: L => by
    rw [total_cons, total_cons, total_cons, total_sub f g L]
    grind

theorem total_nonneg {X : Type} (f : X → Rat) : ∀ L : List X, (∀ x, x ∈ L → 0 ≤ f x) →
    0 ≤ total L f
  | [], _ => by simp [total]
  | a :: L, h => by
    rw [total_cons]
    have h1 := h a List.mem_cons_self
    have h2 := total_nonneg f L (fun x hx => h x (List.mem_cons_of_mem _ hx))
    grind

theorem zero_of_total_zero {X : Type} (f : X → Rat) : ∀ L : List X, (∀ x, x ∈ L → 0 ≤ f x) →
    total L f = 0 → ∀ x, x ∈ L → f x = 0
  | [], _, _, x, hx => by cases hx
  | a :: L, h, h0, x, hx => by
    rw [total_cons] at h0
    have h1 := h a List.mem_cons_self
    have hr : ∀ x, x ∈ L → 0 ≤ f x := fun x hx => h x (List.mem_cons_of_mem _ hx)
    have h2 := total_nonneg f L hr
    cases hx with
    | head => grind
    | tail _ hx => exact zero_of_total_zero f L hr (by grind) x hx

theorem exists_max {X : Type} (f : X → Rat) : ∀ L : List X, L ≠ [] →
    ∃ m, m ∈ L ∧ ∀ x, x ∈ L → f x ≤ f m
  | [], h => absurd rfl h
  | a :: L, _ => by
    by_cases hL : L = []
    · subst hL
      refine ⟨a, List.mem_cons_self, fun x hx => ?_⟩
      cases hx with
      | head => grind
      | tail _ hx => cases hx
    · obtain ⟨m, hm, hmax⟩ := exists_max f L hL
      by_cases ha : f m ≤ f a
      · refine ⟨a, List.mem_cons_self, fun x hx => ?_⟩
        cases hx with
        | head => grind
        | tail _ hx => have := hmax x hx; grind
      · refine ⟨m, List.mem_cons_of_mem _ hm, fun x hx => ?_⟩
        cases hx with
        | head => grind
        | tail _ hx => exact hmax x hx

/-! ## Reversible chains -/

/-- `z` can be reached from `x` through transitions of positive probability inside `Ω`. -/
inductive Reaches {X : Type} (Ω : List X) (p : X → X → Rat) (x : X) : X → Prop
  | refl : Reaches Ω p x x
  | step {y z : X} : Reaches Ω p x y → z ∈ Ω → 0 < p y z → Reaches Ω p x z

/-- A Markov chain on the finite list `Ω` that obeys detailed balance for the weight `w`. -/
structure ReversibleChain {X : Type} (Ω : List X) (w : X → Rat) (p : X → X → Rat) : Prop where
  weight_pos : ∀ x, x ∈ Ω → 0 < w x
  nonneg : ∀ x y, x ∈ Ω → y ∈ Ω → 0 ≤ p x y
  row_sum : ∀ x, x ∈ Ω → total Ω (p x) = 1
  balance : ∀ x y, x ∈ Ω → y ∈ Ω → w x * p x y = w y * p y x
  connected : ∀ x y, x ∈ Ω → y ∈ Ω → Reaches Ω p x y

/-- One tick of the chain leaves the distribution `μ` unchanged. -/
def Stationary {X : Type} (Ω : List X) (p : X → X → Rat) (μ : X → Rat) : Prop :=
  ∀ y, y ∈ Ω → total Ω (fun x => μ x * p x y) = μ y

/-- Detailed balance makes the weight itself stationary. -/
theorem weight_stationary {X : Type} (Ω : List X) (w : X → Rat) (p : X → X → Rat)
    (hp : ReversibleChain Ω w p) : Stationary Ω p w := by
  intro y hy
  rw [total_congr _ (fun x => w y * p y x) Ω (fun x hx => hp.balance x y hx hy), total_mul_left,
    hp.row_sum y hy]
  grind

/-- **Equilibrium is unique.** A stationary distribution of a connected chain with detailed balance
is a multiple of the weight. -/
theorem stationary_is_weight {X : Type} (Ω : List X) (w : X → Rat) (p : X → X → Rat)
    (hp : ReversibleChain Ω w p) (μ : X → Rat) (hμ : Stationary Ω p μ) :
    ∃ c, ∀ x, x ∈ Ω → μ x = c * w x := by
  by_cases hΩ : Ω = []
  · subst hΩ
    exact ⟨0, fun x hx => by cases hx⟩
  let f : X → Rat := fun x => μ x * (w x)⁻¹
  have hw : ∀ x, x ∈ Ω → w x * (w x)⁻¹ = 1 := by
    intro x hx
    apply Rat.mul_inv_cancel
    have := hp.weight_pos x hx
    grind
  -- The ratio of the two distributions is the average of its values after one tick.
  have harm : ∀ y, y ∈ Ω → total Ω (fun x => p y x * f x) = f y := by
    intro y hy
    have e : ∀ x, x ∈ Ω → p y x * f x = (w y)⁻¹ * (μ x * p x y) := by
      intro x hx
      have h1 := hp.balance x y hx hy
      have h2 := hw x hx
      have h3 := hw y hy
      show p y x * (μ x * (w x)⁻¹) = (w y)⁻¹ * (μ x * p x y)
      have h4 : p y x = (w y)⁻¹ * (w x * p x y) := by
        rw [h1, ← Rat.mul_assoc, Rat.mul_comm (w y)⁻¹ (w y), h3, Rat.one_mul]
      calc p y x * (μ x * (w x)⁻¹)
          = (w y)⁻¹ * (w x * p x y) * (μ x * (w x)⁻¹) := by rw [← h4]
        _ = (w y)⁻¹ * (μ x * p x y) * (w x * (w x)⁻¹) := by grind
        _ = (w y)⁻¹ * (μ x * p x y) := by rw [h2, Rat.mul_one]
    rw [total_congr _ _ Ω e, total_mul_left, hμ y hy]
    exact Rat.mul_comm _ _
  obtain ⟨m, hm, hmax⟩ := exists_max f Ω hΩ
  -- A state with the largest ratio passes it on to every state it can reach.
  have spread : ∀ y, Reaches Ω p m y → y ∈ Ω ∧ f y = f m := by
    intro y hy
    induction hy with
    | refl => exact ⟨hm, rfl⟩
    | @step y z _ hz hpos ih =>
      obtain ⟨hyΩ, hfy⟩ := ih
      refine ⟨hz, ?_⟩
      have h0 : total Ω (fun x => p y x * f m - p y x * f x) = 0 := by
        rw [total_sub, harm y hyΩ]
        have : total Ω (fun x => p y x * f m) = f m := by
          rw [total_congr _ (fun x => f m * p y x) Ω (fun x _ => Rat.mul_comm _ _), total_mul_left,
            hp.row_sum y hyΩ, Rat.mul_one]
        rw [this, hfy]
        grind
      have hterm : ∀ x, x ∈ Ω → 0 ≤ p y x * f m - p y x * f x := by
        intro x hx
        have h1 := hp.nonneg y x hyΩ hx
        have h2 := hmax x hx
        have h3 : 0 ≤ p y x * (f m - f x) := Rat.mul_nonneg h1 (by grind)
        grind
      have hz0 := zero_of_total_zero _ Ω hterm h0 z hz
      have hfac : p y z * (f m - f z) = 0 := by grind
      have hne : p y z ≠ 0 := by grind
      rcases Rat.mul_eq_zero.mp hfac with h | h
      · exact absurd h hne
      · grind
  refine ⟨f m, fun x hx => ?_⟩
  have := (spread x (hp.connected m x hm hx)).2
  rw [← this]
  show μ x = μ x * (w x)⁻¹ * w x
  have h2 := hw x hx
  rw [Rat.mul_assoc, Rat.mul_comm (w x)⁻¹ (w x), h2, Rat.mul_one]

/-- Such chains exist for every positive weight: jump to `y` with probability proportional to `w y`. -/
theorem heat_bath_chain {X : Type} (Ω : List X) (w : X → Rat) (hw : ∀ x, x ∈ Ω → 0 < w x) :
    ReversibleChain Ω w (fun _ y => w y * (total Ω w)⁻¹) := by
  have hpos : ∀ x, x ∈ Ω → 0 < total Ω w := by
    intro x hx
    have h0 := total_nonneg w Ω (fun y hy => by have := hw y hy; grind)
    have hne : total Ω w ≠ 0 := by
      intro h
      have := zero_of_total_zero w Ω (fun y hy => by have := hw y hy; grind) h x hx
      have := hw x hx
      grind
    grind
  refine ⟨hw, ?_, ?_, ?_, ?_⟩
  · intro x y hx hy
    have h1 := hw y hy
    have h2 := Rat.inv_pos.mpr (hpos x hx)
    exact Rat.mul_nonneg (by grind) (by grind)
  · intro x hx
    rw [total_congr _ (fun y => (total Ω w)⁻¹ * w y) Ω (fun y _ => Rat.mul_comm _ _), total_mul_left]
    apply Rat.inv_mul_cancel
    have := hpos x hx
    grind
  · intro x y _ _
    grind
  · intro x y hx hy
    exact Reaches.step Reaches.refl hy (Rat.mul_pos (hw y hy) (Rat.inv_pos.mpr (hpos x hx)))

/-! ## The weight of a shape -/

/-- The total weight of all states in `A` with the shape of `x`. -/
noncomputable def shapeWeight {P X : Type} (Γ : FiniteAction P X) (A : List X) (μ : X → Rat) (x : X) : Rat :=
  total (shapeClass Γ A x) μ

/-- **Shape weights in equilibrium.** The weight `w` depends on the shape only. In equilibrium the
shape of `x` has total weight `c · |Γ| · w x / |Aut x|` with one constant `c` for all shapes. -/
theorem equilibrium_shape_weight {P X : Type} (Γ : FiniteAction P X) (Ω : List X) (hΩ : Ω.Nodup)
    (hc : ClosedUnder Γ Ω) (w : X → Rat) (hw : ∀ g x, w (Γ.act g x) = w x) (p : X → X → Rat)
    (hp : ReversibleChain Ω w p) (μ : X → Rat) (hμ : Stationary Ω p μ) :
    ∃ c, ∀ x, x ∈ Ω →
      shapeWeight Γ Ω μ x * (autCount Γ x : Rat) = c * (Γ.elems.length : Rat) * w x := by
  obtain ⟨c, hcw⟩ := stationary_is_weight Ω w p hp μ hμ
  refine ⟨c, fun x hx => ?_⟩
  have hconst : ∀ y, y ∈ shapeClass Γ Ω x → μ y = c * w x := by
    intro y hy
    unfold shapeClass at hy
    rw [List.mem_filter] at hy
    obtain ⟨g, hg⟩ : SameShape Γ x y := by simpa using hy.2
    rw [hcw y hy.1, ← hg, hw]
  have h1 := class_size_mul_aut Γ Ω hΩ hc x hx
  have h2 : ((shapeClass Γ Ω x).length : Rat) * (autCount Γ x : Rat) = (Γ.elems.length : Rat) := by
    rw [← h1, Rat.natCast_mul]
  unfold shapeWeight
  rw [total_const μ _ _ hconst, ← h2]
  grind

/-- **Shape weights among ties.** Condition equilibrium on a set `A` of states with one common weight
that contains all relabelings of its members. The shape of `x` then has conditional probability
`|Γ| / (|A| · |Aut x|)`, which is written here without division. -/
theorem tied_shape_weight {P X : Type} (Γ : FiniteAction P X) (Ω A : List X) (hA : A.Nodup)
    (hsub : ∀ x, x ∈ A → x ∈ Ω) (hc : ClosedUnder Γ A) (w : X → Rat) (p : X → X → Rat)
    (hp : ReversibleChain Ω w p) (μ : X → Rat) (hμ : Stationary Ω p μ)
    (e : Rat) (htie : ∀ x, x ∈ A → w x = e) (x : X) (hx : x ∈ A) :
    shapeWeight Γ A μ x * ((A.length : Rat) * (autCount Γ x : Rat)) =
      (Γ.elems.length : Rat) * total A μ := by
  obtain ⟨c, hcw⟩ := stationary_is_weight Ω w p hp μ hμ
  have hconst : ∀ y, y ∈ A → μ y = c * e := fun y hy => by rw [hcw y (hsub y hy), htie y hy]
  have hclass : ∀ y, y ∈ shapeClass Γ A x → μ y = c * e := by
    intro y hy
    unfold shapeClass at hy
    rw [List.mem_filter] at hy
    exact hconst y hy.1
  have h1 := class_size_mul_aut Γ A hA hc x hx
  have h2 : ((shapeClass Γ A x).length : Rat) * (autCount Γ x : Rat) = (Γ.elems.length : Rat) := by
    rw [← h1, Rat.natCast_mul]
  unfold shapeWeight
  rw [total_const μ _ _ hclass, total_const μ _ _ hconst, ← h2]
  grind

/-! ## Labelled graphs and their relabelings -/

/-- All functions from `Fin n` to the entries of a list. -/
def allFunctions {α : Type} (L : List α) : (n : Nat) → List (Fin n → α)
  | 0 => [fun i => i.elim0]
  | n + 1 => L.flatMap fun a => (allFunctions L n).map fun f => fun i => Fin.cases a f i

theorem mem_allFunctions {α : Type} (L : List α) (hL : ∀ a, a ∈ L) : ∀ (n : Nat) (f : Fin n → α),
    f ∈ allFunctions L n
  | 0, f => by
    have : f = fun i => i.elim0 := funext fun i => i.elim0
    simp [allFunctions, this]
  | n + 1, f => by
    simp only [allFunctions, List.mem_flatMap, List.mem_map]
    refine ⟨f 0, hL _, fun i => f i.succ, mem_allFunctions L hL n _, ?_⟩
    funext i
    refine Fin.cases ?_ (fun j => ?_) i <;> rfl

theorem allFunctions_nodup {α : Type} (L : List α) (hL : L.Nodup) : ∀ n : Nat,
    (allFunctions L n).Nodup
  | 0 => by simp [allFunctions]
  | n + 1 => by
    unfold allFunctions List.Nodup
    rw [List.pairwise_flatMap]
    refine ⟨?_, ?_⟩
    · intro a _
      refine List.Pairwise.map _ ?_ (allFunctions_nodup L hL n)
      intro f g hfg h
      apply hfg
      funext i
      exact congrFun h i.succ
    · refine List.Pairwise.imp ?_ hL
      intro a b hab u hu v hv huv
      obtain ⟨f, _, rfl⟩ := List.mem_map.mp hu
      obtain ⟨g, _, rfl⟩ := List.mem_map.mp hv
      exact hab (congrFun huv 0)

/-- A relabeling of `n` vertices: a map together with its inverse. -/
structure Relabeling (n : Nat) where
  to : Fin n → Fin n
  inv : Fin n → Fin n
  left : ∀ i, inv (to i) = i
  right : ∀ i, to (inv i) = i

theorem Relabeling.ext' {n : Nat} (g h : Relabeling n) (e : g.to = h.to) : g = h := by
  cases g with
  | mk a b l r =>
  cases h with
  | mk a' b' l' r' =>
    simp only at e
    subst e
    have : b = b' := by
      funext i
      rw [← l (b' i), r' i]
    subst this
    rfl

open Classical in
/-- A map is a relabeling when some map inverts it. -/
noncomputable def asRelabeling {n : Nat} (f : Fin n → Fin n) : Option (Relabeling n) :=
  if h : ∃ g : Relabeling n, g.to = f then some (Classical.choose h) else none

theorem asRelabeling_eq_some {n : Nat} (f : Fin n → Fin n) (g : Relabeling n) :
    asRelabeling f = some g ↔ g.to = f := by
  unfold asRelabeling
  constructor
  · intro h
    split at h
    · rename_i hex
      rw [← Option.some.inj h]
      exact Classical.choose_spec hex
    · cases h
  · intro h
    have hex : ∃ g : Relabeling n, g.to = f := ⟨g, h⟩
    rw [dite_eq_left hex]
    exact congrArg some (Relabeling.ext' _ _ ((Classical.choose_spec hex).trans h.symm))

/-- The list of all relabelings of `n` vertices. -/
noncomputable def allRelabelings (n : Nat) : List (Relabeling n) :=
  (allFunctions (List.finRange n) n).filterMap asRelabeling

theorem mem_allRelabelings {n : Nat} (g : Relabeling n) : g ∈ allRelabelings n :=
  List.mem_filterMap.mpr ⟨g.to, mem_allFunctions _ (List.mem_finRange) n _,
    (asRelabeling_eq_some _ _).mpr rfl⟩

theorem allRelabelings_nodup (n : Nat) : (allRelabelings n).Nodup := by
  unfold allRelabelings List.Nodup
  rw [List.pairwise_filterMap]
  refine List.Pairwise.imp ?_ (allFunctions_nodup _ (List.nodup_finRange n) n)
  intro f f' hff g hg g' hg' e
  rw [asRelabeling_eq_some] at hg hg'
  exact hff (by rw [← hg, ← hg', e])

/-- The relabelings form a finite group that acts on the labels themselves. -/
noncomputable def onLabels (n : Nat) : FiniteAction (Relabeling n) (Fin n) where
  elems := allRelabelings n
  nodup := allRelabelings_nodup n
  complete := mem_allRelabelings
  mul g h := ⟨fun i => g.to (h.to i), fun i => h.inv (g.inv i),
    fun i => by rw [g.left, h.left], fun i => by rw [h.right, g.right]⟩
  inv g := ⟨g.inv, g.to, g.right, g.left⟩
  act g := g.to
  inv_mul_cancel g h := Relabeling.ext' _ _ (funext fun i => g.left _)
  mul_inv_cancel g h := Relabeling.ext' _ _ (funext fun i => g.right _)
  act_mul _ _ _ := rfl
  act_inv_act g i := g.left i

/-- Exchange the labels `0` and `j`. -/
def swapZero {n : Nat} (j : Fin (n + 1)) : Relabeling (n + 1) :=
  have h : ∀ i : Fin (n + 1), (fun i => if i = 0 then j else if i = j then 0 else i)
      ((fun i => if i = 0 then j else if i = j then 0 else i) i) = i := by
    intro i
    by_cases h0 : i = 0
    · by_cases hj : j = 0 <;> simp [h0, hj]
    · by_cases hij : i = j <;> simp [h0, hij]
  ⟨fun i => if i = 0 then j else if i = j then 0 else i,
   fun i => if i = 0 then j else if i = j then 0 else i, h, h⟩

/-- Let a relabeling act on the labels `1, …, n` and keep `0`. -/
def extend {n : Nat} (g : Relabeling n) : Relabeling (n + 1) where
  to := Fin.cases 0 fun i => (g.to i).succ
  inv := Fin.cases 0 fun i => (g.inv i).succ
  left i := by
    refine Fin.cases rfl (fun j => ?_) i
    simp [g.left]
  right i := by
    refine Fin.cases rfl (fun j => ?_) i
    simp [g.right]

theorem exists_extend {n : Nat} (g : Relabeling (n + 1)) (h : g.to 0 = 0) :
    ∃ k : Relabeling n, extend k = g := by
  have h' : g.inv 0 = 0 := by
    have := g.left 0
    rwa [h] at this
  have h1 : ∀ i : Fin n, g.to i.succ ≠ 0 := by
    intro i e
    have := g.left i.succ
    rw [e, h'] at this
    exact Fin.succ_ne_zero i this.symm
  have h2 : ∀ i : Fin n, g.inv i.succ ≠ 0 := by
    intro i e
    have := g.right i.succ
    rw [e, h] at this
    exact Fin.succ_ne_zero i this.symm
  refine ⟨⟨fun i => (g.to i.succ).pred (h1 i), fun i => (g.inv i.succ).pred (h2 i), ?_, ?_⟩, ?_⟩
  · intro i
    simp [g.left]
  · intro i
    simp [g.right]
  · apply Relabeling.ext'
    funext i
    refine Fin.cases h.symm (fun j => ?_) i
    simp [extend]

/-- `n! = 1 · 2 ⋯ n`. -/
def factorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * factorial n

/-- **There are `n!` relabelings.** -/
theorem relabelings_count : ∀ n : Nat, (allRelabelings n).length = factorial n
  | 0 => by
    have hmem : ∀ g : Relabeling 0, g = ⟨id, id, fun _ => rfl, fun _ => rfl⟩ :=
      fun g => Relabeling.ext' _ _ (funext fun i => i.elim0)
    have h : (allRelabelings 0).Perm [⟨id, id, fun _ => rfl, fun _ => rfl⟩] := by
      apply (List.perm_ext_iff_of_nodup (allRelabelings_nodup 0) (by simp)).mpr
      intro g
      exact ⟨fun _ => by rw [hmem g]; exact List.mem_cons_self, fun _ => mem_allRelabelings g⟩
    exact h.length_eq
  | n + 1 => by
    have horb := class_size_mul_aut (onLabels (n + 1)) (List.finRange (n + 1))
      (List.nodup_finRange _) (fun _ _ _ => List.mem_finRange _) 0 (List.mem_finRange _)
    have hall : (shapeClass (onLabels (n + 1)) (List.finRange (n + 1)) 0).length = n + 1 := by
      unfold shapeClass
      rw [List.filter_eq_self.mpr, List.length_finRange]
      intro j _
      have : SameShape (onLabels (n + 1)) 0 j := ⟨swapZero j, by simp [onLabels, swapZero]⟩
      simpa using this
    have hstab : autCount (onLabels (n + 1)) 0 = (allRelabelings n).length := by
      unfold autCount
      rw [List.countP_eq_length_filter, ← List.length_map (as := allRelabelings n) (f := extend)]
      apply List.Perm.length_eq
      apply (List.perm_ext_iff_of_nodup ((allRelabelings_nodup _).filter _) ?_).mpr
      · intro g
        simp only [List.mem_filter, List.mem_map, decide_eq_true_eq]
        constructor
        · rintro ⟨_, hg⟩
          obtain ⟨k, hk⟩ := exists_extend g hg
          exact ⟨k, mem_allRelabelings k, hk⟩
        · rintro ⟨k, _, rfl⟩
          exact ⟨mem_allRelabelings _, rfl⟩
      · refine List.Pairwise.map _ ?_ (allRelabelings_nodup n)
        intro a b hab h
        apply hab
        apply Relabeling.ext'
        funext i
        have := congrFun (congrArg Relabeling.to h) i.succ
        simpa [extend] using this
    rw [hall, hstab, relabelings_count n] at horb
    exact horb.symm

/-- A simple graph on the labelled vertices `0, …, n-1`. -/
structure LabelledGraph (n : Nat) where
  adj : Fin n → Fin n → Bool
  symm : ∀ i j, adj i j = adj j i
  loopless : ∀ i, adj i i = false

theorem LabelledGraph.ext' {n : Nat} (G H : LabelledGraph n) (e : G.adj = H.adj) : G = H := by
  cases G
  cases H
  simp only at e
  subst e
  rfl

/-- Vertex `i` of `G` becomes vertex `g i` of the relabeled graph. -/
def relabel {n : Nat} (g : Relabeling n) (G : LabelledGraph n) : LabelledGraph n where
  adj i j := G.adj (g.inv i) (g.inv j)
  symm _ _ := G.symm _ _
  loopless _ := G.loopless _

/-- The group of all relabelings, acting on labelled graphs. -/
noncomputable def relabelings (n : Nat) : FiniteAction (Relabeling n) (LabelledGraph n) where
  elems := allRelabelings n
  nodup := allRelabelings_nodup n
  complete := mem_allRelabelings
  mul g h := ⟨fun i => g.to (h.to i), fun i => h.inv (g.inv i),
    fun i => by rw [g.left, h.left], fun i => by rw [h.right, g.right]⟩
  inv g := ⟨g.inv, g.to, g.right, g.left⟩
  act := relabel
  inv_mul_cancel g h := Relabeling.ext' _ _ (funext fun i => g.left _)
  mul_inv_cancel g h := Relabeling.ext' _ _ (funext fun i => g.right _)
  act_mul g h G := rfl
  act_inv_act g G := LabelledGraph.ext' _ _ (by
    funext i j
    simp only [relabel, g.left])

/-- Two labelled graphs have the same shape exactly when they are isomorphic. -/
theorem sameShape_iff_isomorphic {n : Nat} (G H : LabelledGraph n) :
    SameShape (relabelings n) G H ↔
      ∃ g : Relabeling n, ∀ i j, G.adj i j = H.adj (g.to i) (g.to j) := by
  constructor
  · rintro ⟨g, rfl⟩
    refine ⟨g, fun i j => ?_⟩
    show G.adj i j = G.adj (g.inv (g.to i)) (g.inv (g.to j))
    rw [g.left, g.left]
  · rintro ⟨g, h⟩
    refine ⟨g, LabelledGraph.ext' _ _ ?_⟩
    funext i j
    show G.adj (g.inv i) (g.inv j) = H.adj i j
    rw [h, g.right, g.right]

/-- **Tied graphs weigh the inverse of their symmetry.** A connected Markov chain on labelled graphs
with `n` vertices obeys detailed balance for the weight `b (E G)`, where the energy `E` may take values of any kind. Only the tie `htie` is used, so label-independence is not a separate hypothesis. The weights are rational. Take a set `A` of its states with one common energy that contains all relabelings of its
members. In equilibrium conditioned on `A`, the isomorphism class of `G` has probability
`n! / (|A| · |Aut G|)`. -/
theorem tied_graphs_weigh_inverse_symmetry (n : Nat) (Ω A : List (LabelledGraph n)) (hA : A.Nodup)
    (hsub : ∀ G, G ∈ A → G ∈ Ω) (hc : ∀ g G, G ∈ A → relabel g G ∈ A)
    {Energy : Type} (E : LabelledGraph n → Energy) (b : Energy → Rat) (p : LabelledGraph n → LabelledGraph n → Rat)
    (hp : ReversibleChain Ω (fun G => b (E G)) p)
    (μ : LabelledGraph n → Rat) (hμ : Stationary Ω p μ)
    (e : Energy) (htie : ∀ G, G ∈ A → E G = e) (G : LabelledGraph n) (hG : G ∈ A) :
    shapeWeight (relabelings n) A μ G * ((A.length : Rat) * (autCount (relabelings n) G : Rat)) =
      (factorial n : Rat) * total A μ := by
  rw [← relabelings_count n]
  exact tied_shape_weight (relabelings n) Ω A hA hsub hc _ p hp μ hμ (b e)
    (fun x hx => by rw [htie x hx]) G hG

theorem factorial_pos : ∀ n : Nat, 0 < factorial n
  | 0 => Nat.one_pos
  | n + 1 => Nat.mul_pos (Nat.succ_pos n) (factorial_pos n)

/-- **Conditional probability of a tied shape.** If `Ω` lists no state twice, `μ` with total mass one is a
stationary distribution. Then the set `A` of ties has positive probability, and given `A` the isomorphism class of `G` has
probability exactly `n! / (|A| · |Aut G|)`. -/
theorem tied_graphs_conditional_probability (n : Nat) (Ω A : List (LabelledGraph n)) (hA : A.Nodup)
    (hsub : ∀ G, G ∈ A → G ∈ Ω) (hc : ∀ g G, G ∈ A → relabel g G ∈ A)
    {Energy : Type} (E : LabelledGraph n → Energy) (b : Energy → Rat)
    (p : LabelledGraph n → LabelledGraph n → Rat)
    (hp : ReversibleChain Ω (fun G => b (E G)) p)
    (μ : LabelledGraph n → Rat) (hμ : Stationary Ω p μ) (hone : total Ω μ = 1)
    (e : Energy) (htie : ∀ G, G ∈ A → E G = e) (G : LabelledGraph n) (hG : G ∈ A) :
    0 < total A μ ∧
    shapeWeight (relabelings n) A μ G / total A μ =
      (factorial n : Rat) / ((A.length : Rat) * (autCount (relabelings n) G : Rat)) := by
  have hmain := tied_graphs_weigh_inverse_symmetry n Ω A hA hsub hc E b p hp μ hμ e htie G hG
  obtain ⟨c, hcw⟩ := stationary_is_weight Ω _ p hp μ hμ
  have hwΩ : 0 ≤ total Ω (fun G => b (E G)) :=
    total_nonneg _ Ω (fun x hx => by have := hp.weight_pos x hx; grind)
  have hcpos : 0 < c := by
    have h1 : c * total Ω (fun G => b (E G)) = 1 := by
      rw [← total_mul_left, ← hone]
      exact (total_congr _ _ Ω hcw).symm
    apply Classical.byContradiction
    intro hneg
    have h2 : 0 ≤ (-c) * total Ω (fun G => b (E G)) := Rat.mul_nonneg (by grind) hwΩ
    grind
  have hlen : 0 < (A.length : Rat) := by
    have : 0 < A.length := List.length_pos_of_mem hG
    exact_mod_cast this
  have hbe : 0 < b e := by
    have := hp.weight_pos G (hsub G hG)
    rwa [htie G hG] at this
  have htot : total A μ = (A.length : Rat) * (c * b e) :=
    total_const μ _ A (fun H hH => by rw [hcw H (hsub H hH), htie H hH])
  have hpos : 0 < total A μ := by
    rw [htot]
    exact Rat.mul_pos hlen (Rat.mul_pos hcpos hbe)
  have haut : 0 < (autCount (relabelings n) G : Rat) := by
    have h1 := class_size_mul_aut (relabelings n) A hA hc G hG
    have h2 : (relabelings n).elems.length = factorial n := relabelings_count n
    rw [h2] at h1
    have h3 : 0 < autCount (relabelings n) G := by
      apply Nat.pos_of_ne_zero
      intro h0
      rw [h0, Nat.mul_zero] at h1
      have := factorial_pos n
      omega
    exact_mod_cast h3
  refine ⟨hpos, ?_⟩
  have hden : 0 < (A.length : Rat) * (autCount (relabelings n) G : Rat) := Rat.mul_pos hlen haut
  rw [Rat.div_def, Rat.div_def]
  have h1 : total A μ * (total A μ)⁻¹ = 1 := Rat.mul_inv_cancel _ (by grind)
  have h2 := Rat.mul_inv_cancel ((A.length : Rat) * (autCount (relabelings n) G : Rat)) (by grind)
  calc shapeWeight (relabelings n) A μ G * (total A μ)⁻¹
      = shapeWeight (relabelings n) A μ G * (total A μ)⁻¹ *
          (((A.length : Rat) * (autCount (relabelings n) G : Rat)) *
            ((A.length : Rat) * (autCount (relabelings n) G : Rat))⁻¹) := by rw [h2, Rat.mul_one]
    _ = (shapeWeight (relabelings n) A μ G * ((A.length : Rat) * (autCount (relabelings n) G : Rat))) *
          (total A μ)⁻¹ * ((A.length : Rat) * (autCount (relabelings n) G : Rat))⁻¹ := by
        generalize ((A.length : Rat) * (autCount (relabelings n) G : Rat)) = d
        generalize d⁻¹ = d'
        generalize (total A μ)⁻¹ = m'
        grind
    _ = (factorial n : Rat) * (total A μ * (total A μ)⁻¹) *
          ((A.length : Rat) * (autCount (relabelings n) G : Rat))⁻¹ := by
        rw [hmain]
        generalize ((A.length : Rat) * (autCount (relabelings n) G : Rat))⁻¹ = d'
        generalize (total A μ)⁻¹ = m'
        grind
    _ = _ := by rw [h1, Rat.mul_one]

/-- Two tied shapes compare by the inverse ratio of their symmetry counts. -/
theorem tied_graphs_ratio (n : Nat) (Ω A : List (LabelledGraph n)) (hA : A.Nodup)
    (hsub : ∀ G, G ∈ A → G ∈ Ω) (hc : ∀ g G, G ∈ A → relabel g G ∈ A)
    {Energy : Type} (E : LabelledGraph n → Energy) (b : Energy → Rat) (p : LabelledGraph n → LabelledGraph n → Rat)
    (hp : ReversibleChain Ω (fun G => b (E G)) p)
    (μ : LabelledGraph n → Rat) (hμ : Stationary Ω p μ)
    (e : Energy) (htie : ∀ G, G ∈ A → E G = e) (G H : LabelledGraph n) (hG : G ∈ A) (hH : H ∈ A) :
    shapeWeight (relabelings n) A μ G * (autCount (relabelings n) G : Rat) =
      shapeWeight (relabelings n) A μ H * (autCount (relabelings n) H : Rat) := by
  have h1 := tied_graphs_weigh_inverse_symmetry n Ω A hA hsub hc E b p hp μ hμ e htie G hG
  have h2 := tied_graphs_weigh_inverse_symmetry n Ω A hA hsub hc E b p hp μ hμ e htie H hH
  have hlen : (A.length : Rat) ≠ 0 := by
    intro h
    have h0 : A.length = 0 := by exact_mod_cast h
    rw [List.length_eq_zero_iff] at h0
    rw [h0] at hG
    cases hG
  have h3 : (A.length : Rat) * (shapeWeight (relabelings n) A μ G * (autCount (relabelings n) G : Rat) -
      shapeWeight (relabelings n) A μ H * (autCount (relabelings n) H : Rat)) = 0 := by grind
  rcases Rat.mul_eq_zero.mp h3 with h | h
  · exact absurd h hlen
  · grind

end Emergence.ShapeCounting
